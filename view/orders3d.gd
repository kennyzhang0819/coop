extends Node
## Mouse and keys, as in StarCraft II, turned into World.command. What is being aimed is `aim`.

const Settings := preload("res://view/settings.gd")

var play: Node
var aim := {} # {t: move amove patrol gather repair rally cast build warp power ping, a: ability, k: kind}
var mouse := Vector2.ZERO
var shift := false
var alt := false
var boxing := false # the left button went down on the land
var from := Vector2.ZERO
var places := [] # what F5 to F8 go back to

var _held := 0 # with quick cast: the key whose ability is in hand until it is let go
var _stuck := false # shift kept the aim after a use: it ends with the key
var _click_at := -9999
var _click_id := 0
var _click_kind := ""
var _click_owner := 0
var _click_spot := Vector2.ZERO
var _key_at := -9999
var _key := 0
var _last_idle := 0
var _last_hall := 0
var _on_map := false # the left button went down on the minimap


func _init(p: Node) -> void:
	play = p
	places.resize(4)


# --- aiming ---

func take_aim(a: Dictionary) -> void:
	aim = a
	_stuck = false


func quit_aim() -> void:
	aim = {}
	_stuck = false


## Everything open is closed: the aim and the page of the card.
func quit() -> void:
	quit_aim()
	if play.card != null:
		play.card.page = ""


func _used() -> void:
	if shift:
		_stuck = true
	else:
		var built: bool = aim.get("t", "") == "build"
		quit_aim()
		if built:
			play.card.page = ""


## Who can do what is aimed: the selection changes while one aims.
func casters() -> Array:
	var a: String = aim.get("a", "")
	return play.select.mine().filter(func(u: RefCounted) -> bool: return a in u.d.abilities)


# --- telling the sim ---

func movers() -> Array:
	return play.select.mine().filter(func(u: RefCounted) -> bool: return not u.structure)


func give(o: Dictionary, who: Array = []) -> String:
	var them: Array = who if not who.is_empty() else (movers() if not o.t in ["stop", "attack"] else play.select.mine())
	if them.is_empty():
		return ""
	return play.tell({"c": "order", "units": play.select.ids_of(them), "o": o, "q": shift})


func train(k: String) -> void:
	play.tell({"c": "train", "b": play.select.ids_of(play.select.some()), "k": k})


## In the house of the group that has the least to do.
func research(k: String) -> void:
	var them: Array = play.select.some().filter(func(u: RefCounted) -> bool: return u.built >= 1.0)
	if not them.is_empty():
		them.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.queue.size() < b.queue.size() if a.queue.size() != b.queue.size() else a.id < b.id)
		play.tell({"c": "research", "b": them[0].id, "k": k})


func cancel_last() -> void:
	var them: Array = play.select.some().filter(func(u: RefCounted) -> bool: return u.built < 1.0 or not u.queue.is_empty())
	if not them.is_empty():
		them.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.queue.size() > b.queue.size() if a.queue.size() != b.queue.size() else a.id > b.id)
		play.tell({"c": "cancel", "b": them[0].id, "i": -1})


## An ability of the card: at once, or aimed first.
func use(a: String) -> void:
	var ab: Dictionary = play.world.Defs.ABILITIES[a]
	var us: Array = play.select.some()
	if a == "unload" and us[0].structure:
		_cast(a, {"p": us[0].pos})
	elif ab.has("aim"):
		take_aim({"t": "cast", "a": a})
	else:
		_cast(a, {})


## What a unit does by itself is switched: on for all unless all have it on.
func switch_auto(a: String) -> void:
	var us: Array = play.select.mine().filter(func(u: RefCounted) -> bool: return play.world.auto_of(u).has(a))
	var on := not us.all(func(u: RefCounted) -> bool: return play.world.auto_of(u)[a])
	play.tell({"c": "auto", "units": play.select.ids_of(us), "a": a, "on": on})


## A unit in its egg: it stays what it was.
func cancel_egg() -> void:
	for u: RefCounted in play.select.some():
		if play.card.in_egg(u):
			play.tell({"c": "cancel", "b": u.id, "i": -1})
			return


## Whoever in the selection can do the same by another name for it does so too: Archers and Sappers both stim.
func _cast(a: String, at: Dictionary) -> String:
	var all: Dictionary = play.world.Defs.ABILITIES
	var same: Array = []
	for u: RefCounted in play.select.mine():
		for o: String in u.d.abilities:
			if all[o].name == all[a].name and all[o].get("aim", "") == all[a].get("aim", "") and not o in same:
				same.append(o)
	var err := ""
	var done := false
	for o: String in same:
		var them: Array = play.select.mine().filter(func(u: RefCounted) -> bool: return o in u.d.abilities)
		var c := {"t": "cast", "a": o}
		c.merge(at)
		var e: String = play.world.command(0, {"c": "order", "units": play.select.ids_of(them), "o": c, "q": shift})
		done = done or e == ""
		err = e if err == "" else err
	if not done and err == "Not a target for that" and at.has("u"):
		err = play.world.target_error(casters()[0] if not casters().is_empty() else play.select.mine()[0], a, play.world.unit(at.u))
	if not done:
		play.hud.error(err)
		return err
	return ""


## The middle a building takes when the pointer is at p.
func snap(kind: String, p: Vector2) -> Vector2:
	var d: Dictionary = play.world.Defs.UNITS[kind]
	if d.has("gas"):
		for u: RefCounted in play.world.units:
			if u.d.get("resource", "") == "gas" and u.pos.distance_to(p) < 3.0:
				return u.pos
	var n := Vector2(d.b, d.get("bh", d.b))
	return Vector2(floorf(p.x) + 0.5 if int(n.x) % 2 == 1 else roundf(p.x), floorf(p.y) + 0.5 if int(n.y) % 2 == 1 else roundf(p.y))


## The left button with something aimed: at a unit, or a place on the land.
func fire(t: RefCounted, p: Vector2) -> void:
	var w: RefCounted = play.world
	var err := ""
	match aim.t:
		"move":
			err = give({"t": "follow", "u": t.id} if t != null and not t.structure and t.team == 0 else {"t": "move", "p": p})
			play.marks.order(p, true)
		"amove":
			if t != null: # also one's own and the ally's
				err = give({"t": "attack", "u": t.id})
				if err == "":
					play.marks.flash(t, false)
			else:
				err = give({"t": "amove", "p": p})
				play.marks.order(p, false)
		"patrol":
			err = give({"t": "patrol", "p": p})
			play.marks.order(p, true)
		"gather":
			if t == null or not (t.d.has("resource") or t.d.has("gas")) or t.d.get("resource", "") == "gas":
				play.hud.error("Must target ore or a pump")
				return
			err = give({"t": "gather", "u": t.id})
			play.marks.flash(t, true)
		"repair":
			if t == null or t.team != 0 or not (t.structure or t.attr("mech")) or t.d.has("resource"):
				play.hud.error("Must target a structure or a machine")
				return
			err = give({"t": "repair", "u": t.id}) if t.built >= 1.0 else give({"t": "construct", "u": t.id})
			play.marks.flash(t, true)
		"rally":
			_rally(t, p, play.select.some())
		"cast":
			var ab: Dictionary = w.Defs.ABILITIES[aim.a]
			if ab.aim == "point":
				err = _cast(aim.a, {"p": p})
				if err == "":
					play.marks.order(p, true)
			elif t == null:
				play.hud.error("Needs a target")
				return
			else:
				var us := casters()
				if aim.a == "load" and not us.is_empty() and us[0].structure: # it cannot drive up: they come
					err = play.tell({"c": "order", "units": [t.id], "o": {"t": "board", "u": us[0].id}})
				else:
					err = _cast(aim.a, {"u": t.id})
				if err == "":
					play.marks.flash(t, t.team == 0 and ab.aim != "enemy")
		"build":
			var men: Array = play.select.mine().filter(func(u: RefCounted) -> bool: return u.d.has("worker"))
			err = play.tell({"c": "build", "units": play.select.ids_of(men), "k": aim.k, "p": snap(aim.k, p), "q": shift})
		"warp":
			err = play.tell({"c": "warp", "k": aim.k, "p": p})
		"power":
			err = play.tell({"c": "power", "k": aim.k, "p": p.floor() if aim.k == "p_field" else p})
			if err == "":
				play.marks.order(p, true)
		"ping":
			play.ping(p)
	if err == "":
		_used()


func _rally(t: RefCounted, p: Vector2, houses: Array) -> void:
	var them := houses.filter(func(u: RefCounted) -> bool: return u.structure and not u.d.makes.is_empty() and not u.d.has("warps"))
	if them.is_empty():
		return
	var rich: bool = t != null and (t.d.has("resource") or t.d.has("gas"))
	play.tell({"c": "rally", "b": play.select.ids_of(them), "p": t.pos if rich else p, "u": t.id if rich else 0})
	play.marks.order(t.pos if rich else p, true)


## The right button: what makes most sense for each of them.
func smart(t: RefCounted, p: Vector2) -> void:
	var all: Array = play.select.mine()
	if all.is_empty():
		return
	_rally(t, p, all)
	if t != null and play.select.foe(t):
		var guns: Array = all.filter(func(u: RefCounted) -> bool: return u.structure and (u.d.armed or not u.cargo.is_empty()))
		if not guns.is_empty():
			give({"t": "attack", "u": t.id}, guns)
	var them := movers()
	if them.is_empty():
		return
	var men := them.filter(func(u: RefCounted) -> bool: return u.d.has("worker"))
	var rest := them.filter(func(u: RefCounted) -> bool: return not u.d.has("worker"))
	if t == null:
		give({"t": "move", "p": p}, them)
		play.marks.order(p, true)
		return
	play.marks.flash(t, t.team == 0 or t.d.has("resource"))
	var gas: bool = t.d.has("gas") and t.built >= 1.0 and t.owner == 0
	if t.d.has("resource") or gas:
		if t.d.get("resource", "") == "gas":
			give({"t": "move", "p": p}, them)
			return
		if not men.is_empty():
			give({"t": "gather", "u": t.id}, men)
		if not rest.is_empty():
			give({"t": "move", "p": p}, rest)
	elif play.select.foe(t):
		if them.any(func(u: RefCounted) -> bool: return play.world.weapon_for(u, t) >= 0):
			give({"t": "attack", "u": t.id}, them)
		else:
			give({"t": "move", "p": t.pos}, them)
	elif t.structure and t.built < 1.0:
		var smiths := men.filter(func(u: RefCounted) -> bool: return u.kind == "mechanic")
		rest = them.filter(func(u: RefCounted) -> bool: return not u in smiths)
		if not smiths.is_empty():
			give({"t": "construct", "u": t.id}, smiths)
		if not rest.is_empty():
			give({"t": "move", "p": p}, rest)
	else:
		_to_friend(t, p, them)


func _to_friend(t: RefCounted, p: Vector2, them: Array) -> void:
	var w: RefCounted = play.world
	var go := {"t": "move", "p": p} if t.structure else {"t": "follow", "u": t.id}
	var same := {} # what is ordered -> who, so that a crowd is one order and finds room side by side
	for u: RefCounted in them:
		if u == t:
			continue
		var o := go
		if u.d.has("worker") and u.carry > 0 and t.d.get("hall", false) and t.owner == 0:
			o = {"t": "return"}
		elif u.kind == "mechanic" and t.hp < t.hp_max and (t.structure or t.attr("mech")):
			o = {"t": "repair", "u": t.id}
		elif t.d.has("hold") and t.owner == 0 and not u.air and w.room_for(t, u):
			o = {"t": "board", "u": t.id}
		elif "load" in u.d.abilities and w.good_target(u, "load", t):
			o = {"t": "cast", "a": "load", "u": t.id}
		if not same.has(str(o)):
			same[str(o)] = [o, []]
		same[str(o)][1].append(u)
	for q: Array in same.values():
		give(q[0], q[1])


# --- the mouse ---

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventWithModifiers:
		shift = e.shift_pressed
		alt = e.alt_pressed
	if e is InputEventMouse:
		mouse = e.position
	if play.menu_open():
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			play.hud.press(e.position, e.pressed, e)
		elif e is InputEventKey and e.pressed and e.keycode in [KEY_ESCAPE, KEY_F10]:
			play.hud.menu.back()
		get_viewport().set_input_as_handled()
		return
	if e is InputEventMouseButton:
		_button(e)
	elif e is InputEventMouseMotion:
		if _on_map:
			var p: Vector2 = play.hud.minimap.place(mouse, true)
			if e.button_mask & MOUSE_BUTTON_MASK_LEFT and p != Vector2.INF:
				play.look(p)
	elif e is InputEventKey:
		if e.pressed:
			var was := aim
			_key_down(e)
			if not e.echo and aim != was:
				_held = e.keycode if Settings.quick and aim.get("t", "") in ["cast", "power"] else 0
		elif e.keycode == _held:
			_held = 0
			_cast_now()
		elif e.keycode == KEY_SHIFT:
			shift = false
			if _stuck:
				var built: bool = aim.get("t", "") == "build"
				quit_aim()
				if built:
					play.card.page = ""


## Quick cast: the key is let go, and it goes where the pointer is. Whatever put the ability away meanwhile keeps it away.
func _cast_now() -> void:
	if not aim.get("t", "") in ["cast", "power"]:
		return
	var spot: Vector2 = play.hud.minimap.place(mouse)
	if spot != Vector2.INF:
		fire(null, spot)
	elif not play.hud.solid(mouse):
		fire(target(mouse), play.board.cam.pick(mouse))
	if not shift:
		quit_aim()


## Whatever was pressed shows, and can be pressed again, with the next frame.
func _input(e: InputEvent) -> void:
	if e is InputEventKey or e is InputEventMouseButton:
		play.hud.stale()


func _button(e: InputEventMouseButton) -> void:
	var left := e.button_index == MOUSE_BUTTON_LEFT
	if not left and e.button_index != MOUSE_BUTTON_RIGHT:
		return
	if not e.pressed:
		if left:
			_on_map = false
			if boxing:
				boxing = false
				_let_go(e)
			else:
				play.hud.press(e.position, false, e)
		return
	var spot: Vector2 = play.hud.minimap.place(e.position)
	if spot != Vector2.INF:
		if not left and not aim.is_empty():
			quit_aim()
		elif not left:
			smart(null, spot)
		elif e.alt_pressed:
			play.ping(spot)
		elif aim.is_empty() or aim.t == "build":
			_on_map = true
			play.look(spot)
		else:
			fire(null, spot)
		return
	if play.hud.solid(e.position):
		if left:
			play.hud.press(e.position, true, e)
		elif not aim.is_empty():
			quit_aim()
		else:
			var s: Dictionary = play.hud.spot_at(e.position)
			if s.has("alt"):
				s.alt.call()
		return
	if not left:
		if aim.is_empty():
			var t: RefCounted = play.select.at(e.position)
			smart(t, play.board.cam.pick(e.position))
		else:
			quit_aim()
	elif e.alt_pressed and aim.is_empty():
		play.ping(play.board.cam.pick(e.position))
	elif not aim.is_empty():
		fire(target(e.position), play.board.cam.pick(e.position))
	else:
		boxing = true
		from = e.position


## Who is meant when something is aimed: only those it can be done to, so that a crowd does not get in the way.
func target(at: Vector2) -> RefCounted:
	if aim.get("t", "") == "cast":
		var us := casters()
		var a: String = aim.a
		if play.world.Defs.ABILITIES[a].get("aim", "") == "point" or us.is_empty():
			return null
		var good: RefCounted = play.select.at(at, func(t: RefCounted) -> bool: return us.any(func(u: RefCounted) -> bool: return play.world.good_target(u, a, t)))
		if good != null:
			return good
	elif aim.get("t", "") in ["build", "warp", "power", "ping", "patrol"]:
		return null
	elif aim.get("t", "") == "amove":
		return _victim(at)
	return play.select.at(at)


## Whom an attack would go for: a foe before a friend where both are under the pointer, a friend only if he is hit squarely, so that
## an attack walk through one's own army stays one. Nobody means the one he commands alone.
func _victim(at: Vector2) -> RefCounted:
	var sel: RefCounted = play.select
	var us: Array = sel.mine()
	var t: RefCounted = sel.at(at, sel.foe)
	if t != null:
		return t
	return sel.at(at, func(u: RefCounted) -> bool: return not u.d.has("resource") and not u.d.has("ghost") and (us.size() != 1 or u != us[0]), true)


## Whether an attack on it can be ordered.
func can_attack(t: RefCounted) -> bool:
	return play.select.mine().any(func(u: RefCounted) -> bool: return play.world.attack_error(u, t, not shift) == "")


func box() -> Rect2:
	return Rect2(from, mouse - from).abs()


func _let_go(e: InputEventMouseButton) -> void:
	var sel: RefCounted = play.select
	mouse = e.position
	var r := box()
	if r.size.length() > play.hud.px(7):
		var who: Array = sel.box(r)
		if e.shift_pressed:
			if not who.is_empty():
				sel.add(who)
		elif not who.is_empty():
			sel.put(who)
		return
	var u: RefCounted = sel.at(e.position)
	var now := Time.get_ticks_msec()
	if u == null:
		_click_id = 0
		_click_kind = ""
		return
	var twice: bool = now - _click_at < 350 and (u.id == _click_id or u.kind == _click_kind and u.owner == _click_owner and e.position.distance_to(_click_spot) < play.hud.px(8)) # they walk on between the two
	_click_at = now
	_click_id = u.id
	_click_kind = u.kind
	_click_owner = u.owner
	_click_spot = e.position
	if twice or e.ctrl_pressed or e.meta_pressed:
		if e.shift_pressed:
			sel.add(sel.alike(u))
		else:
			sel.put(sel.alike(u))
	elif e.shift_pressed:
		if u.owner == 0:
			sel.toggle(u.id)
	else:
		sel.put([u.id])


# --- the keys ---

func _twice(code: int) -> bool:
	var now := Time.get_ticks_msec()
	var yes := code == _key and now - _key_at < 400
	_key = code
	_key_at = -9999 if yes else now
	return yes


func _key_down(e: InputEventKey) -> void:
	var sel: RefCounted = play.select
	var cmd := e.ctrl_pressed or e.meta_pressed
	var code := e.keycode
	var digit := e.physical_keycode if e.physical_keycode >= KEY_0 and e.physical_keycode <= KEY_9 else code
	if digit >= KEY_0 and digit <= KEY_9:
		if not e.echo:
			_group(digit - KEY_0, cmd, e.shift_pressed, e.alt_pressed)
		return
	if cmd and e.shift_pressed and code >= KEY_F1 and code <= KEY_F6:
		if not e.echo:
			play.board.debug_key(code)
		return
	match code:
		KEY_ESCAPE:
			if not e.echo:
				_escape()
			return
		KEY_F10:
			play.hud.menu.open(true)
			return
		KEY_F11:
			play.fullscreen()
			return
		KEY_F1:
			idle_worker(cmd)
			return
		KEY_F2:
			army()
			return
		KEY_F5, KEY_F6, KEY_F7, KEY_F8:
			if cmd:
				places[code - KEY_F5] = play.board.cam.target
			elif places[code - KEY_F5] != null:
				play.board.cam.look_at_place(places[code - KEY_F5])
			return
		KEY_TAB:
			sel.next_sub(e.shift_pressed)
			return
		KEY_SPACE:
			play.last_event()
			return
		KEY_BACKSPACE:
			next_hall()
			return
		KEY_PAUSE:
			if not e.echo:
				play.paused = not play.paused
			return
	if cmd:
		return
	if e.alt_pressed:
		var i := [KEY_Q, KEY_W, KEY_E, KEY_R].find(code)
		if i >= 0 and i < play.me().c.powers.size() and not e.echo:
			call_power(play.me().c.powers[i])
		return
	var s: Dictionary = play.card.by_key(OS.get_keycode_string(code))
	if not s.is_empty():
		if not e.echo or s.has("supply"): # a key held down goes on training, nothing else
			do(s, e.echo)
	elif code == KEY_W and not e.echo:
		var who: Array = sel.warpers()
		if not who.is_empty():
			sel.put(who)


## Presses a square of the card.
func do(s: Dictionary, quiet := false) -> void:
	play.hud.pressed_key = s.id
	play.hud.pressed_at = Time.get_ticks_msec()
	if s.err != "":
		if not quiet:
			play.hud.error(s.err)
		return
	s.act.call()


func _escape() -> void:
	var s: Dictionary = play.card.by_key("Escape")
	if not aim.is_empty():
		quit_aim()
	elif not s.is_empty():
		do(s)
	elif play.select.ids.is_empty():
		play.hud.menu.open(true)


func call_power(k: String) -> void:
	var d: Dictionary = play.world.Defs.POWERS[k]
	if play.me().power_at.get(k, 0) > play.world.tick:
		play.hud.error("Not ready yet")
	elif d.aim:
		take_aim({"t": "power", "k": k})
	else:
		play.tell({"c": "power", "k": k, "p": Vector2.ZERO})


func _group(n: int, set_it: bool, more: bool, take: bool) -> void:
	var sel: RefCounted = play.select
	if set_it or more or take:
		sel.set_group(n, more and not set_it, take)
		return
	recall(n)


func recall(n: int) -> void:
	var sel: RefCounted = play.select
	var who: Array = sel.group(n)
	if who.is_empty():
		return
	var again := _twice(KEY_0 + n)
	sel.put(who)
	if again:
		play.look(sel.middle(who))


func idle_worker(all := false) -> void:
	var who: Array = play.select.idle()
	if who.is_empty():
		return
	if all:
		play.select.put(who)
		return
	var next: Array = who.filter(func(id: int) -> bool: return id > _last_idle)
	_last_idle = next[0] if not next.is_empty() else who[0]
	play.select.put([_last_idle])
	play.look(play.world.unit(_last_idle).pos)


func army() -> void:
	var who: Array = play.select.army()
	if who.is_empty():
		return
	play.select.put(who)
	if _twice(KEY_F2):
		play.look(play.select.middle(who))


func next_hall() -> void:
	var all: Array = play.select.halls()
	if all.is_empty():
		return
	var next := all.filter(func(u: RefCounted) -> bool: return u.id > _last_hall)
	var u: RefCounted = next[0] if not next.is_empty() else all[0]
	_last_hall = u.id
	play.look(u.pos)
