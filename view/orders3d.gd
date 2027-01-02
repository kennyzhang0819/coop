extends Node
## Mouse and keys, as in StarCraft II, turned into World.command. What is being aimed is `aim`.

const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")

var play: Node
var aim := {} # {t: move amove patrol cast build warp power ping, a: ability, k: kind}
var mouse := Vector2.ZERO
var shift := false
var alt := false
var laying := false # the left button is down with a drill in hand
var _over := Vector2.ZERO
var boxing := false # the left button went down on the land
var from := Vector2.ZERO
var lane: Array = [] # patches a drill is being laid on, while the left button is down
var places := [] # what F5 to F8 go back to

var _held := 0 # with quick cast: the key whose ability is in hand until it is let go
var _shuts := false # a press on the HUD that closes the build menu with its end
var _stuck := false # shift kept the aim after a use: it ends with the key
var _click_at := -9999
var _click_id := 0
var _click_kind := ""
var _click_owner := 0
var _click_spot := Vector2.ZERO
var _key_at := -9999
var _key := 0
var _last_hall := 0
var _last_idle := 0
var _ping_key := 0 # held down, and the wheel of pings with it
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
	lane.clear()


## B, whoever is selected: the menu of houses, and away with it again.
func build_page() -> void:
	var open: bool = play.card.page == "build"
	quit()
	if not open:
		play.card.page = "build"


## Everything open is closed: the aim and the page of the card.
func quit() -> void:
	quit_aim()
	if play.card != null:
		play.card.page = ""


func _used() -> void:
	if shift:
		_stuck = true
	else:
		quit_aim()


## Who can do what is aimed: the selection changes while one aims.
func casters() -> Array:
	var a: String = aim.get("a", "")
	return play.select.mine().filter(func(u: RefCounted) -> bool: return a in u.d.abilities)


# --- telling the sim ---

func movers() -> Array:
	return play.select.mine().filter(func(u: RefCounted) -> bool: return not u.structure)


## Whether anybody selected can shoot. If nobody can, an attack walk is a walk, and is shown as one.
func fights() -> bool:
	return play.select.mine().any(func(u: RefCounted) -> bool: return u.d.armed or not u.cargo.is_empty() and u.d.has("bunker"))


func give(o: Dictionary, who: Array = []) -> String:
	var them: Array = who if not who.is_empty() else (movers() if not o.t in ["stop", "attack"] else play.select.mine())
	if them.is_empty():
		return ""
	return play.tell({"c": "order", "units": play.select.ids_of(them), "o": o, "q": shift})


## One into the queue of whichever house is free soonest; with Shift five.
func train(k: String) -> void:
	play.tell({"c": "train", "b": play.select.ids_of(play.select.some()), "k": k, "n": 5 if shift else 1})


## In the house of the group that has the least to do.
## The kind of house where it is learned.
func school_of(k: String) -> String:
	var all: Dictionary = play.world.Defs.UNITS
	for kind: String in all:
		if k in all[kind].get("ups", []) and not all[kind].has("shelf"):
			return kind
	return ""


func schools(k: String) -> Array:
	return play.world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.structure and u.built >= 1.0 and u.hp > 0.0 and k in u.d.ups)


func research(k: String) -> void:
	var them := schools(k)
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
	if d.has("drill"): # the nearest patch that has none, or the one under the pointer
		var best := Vector2.INF
		for u: RefCounted in play.world._nodes:
			if u.d.get("resource", "") == "ore" and u.pos.distance_to(p) < 8.0 and u.pos.distance_to(p) < best.distance_to(p) and play.world.build_error(0, kind, u.pos) == "" and not u.pos in lane:
				best = u.pos
		if best == Vector2.INF and play.world.ore_at(p) != null:
			best = play.world.ore_at(p).pos
		if best != Vector2.INF:
			return best
	var n := Vector2(d.b, d.get("bh", d.b))
	return Vector2(floorf(p.x) + 0.5 if int(n.x) % 2 == 1 else roundf(p.x), floorf(p.y) + 0.5 if int(n.y) % 2 == 1 else roundf(p.y))


func drill_in_hand() -> bool:
	return aim.get("t", "") == "build" and play.world.Defs.UNITS[aim.k].has("drill")


## The pointer goes over ore with the button down: each patch it touches gets a drill.
func _lay(from_: Vector2, to: Vector2) -> void:
	for i in ceili(from_.distance_to(to) / 0.7) + 1:
		var p := from_.move_toward(to, i * 0.7)
		var q := snap(aim.k, p)
		if q.distance_to(p) < 1.5 and not q in lane and play.world.build_error(0, aim.k, q) == "":
			lane.append(q)


## The button goes up: one drill as any house; of several those that can be paid, and the others as ore comes in.
func _laid(p: Vector2) -> void:
	var all := lane.duplicate()
	lane.clear()
	if all.size() < 2:
		fire(null, all[0] if not all.is_empty() else p)
		return
	for q: Vector2 in all:
		play.tell({"c": "build", "k": aim.k, "p": q, "q": true})
	_used()


## The left button with something aimed: at a unit, or a place on the land.
func fire(t: RefCounted, p: Vector2) -> void:
	var w: RefCounted = play.world
	var err := ""
	match aim.t:
		"move":
			err = give({"t": "follow", "u": t.id} if t != null and not t.structure and t.team == 0 else {"t": "move", "p": p})
			play.marks.order(p, true)
		"amove":
			if t != null and fights(): # also one's own and the ally's
				err = give({"t": "attack", "u": t.id})
				if err == "":
					play.marks.flash(t, false)
			else:
				err = give({"t": "amove", "p": p})
				play.marks.order(p, not fights())
		"patrol":
			err = give({"t": "patrol", "p": p})
			play.marks.order(p, true)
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
			err = play.tell({"c": "build", "k": aim.k, "p": snap(aim.k, p)})
		"warp":
			err = play.tell({"c": "warp", "k": aim.k, "p": p})
		"power":
			err = play.tell({"c": "power", "k": aim.k, "p": p.floor() if aim.k == "p_field" else p})
			if err == "":
				play.marks.order(p, true)
		"ping":
			play.words.say(p)
	if err == "":
		_used()


## Where new units go: a place, a house, or one of ours, whom they join wherever he is by then.
func _rally(t: RefCounted, p: Vector2, houses: Array) -> void:
	var them := houses.filter(func(u: RefCounted) -> bool: return u.structure and not u.d.makes.is_empty() and not play.world.grows(u))
	if them.is_empty():
		return
	var mate: bool = t != null and t.team == 0 and not t.ghost
	play.tell({"c": "rally", "b": play.select.ids_of(them), "p": t.pos if mate else p, "u": t.id if mate else 0})
	if mate:
		play.marks.flash(t, true)
	else:
		play.marks.order(p, true)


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
	if t == null:
		give({"t": "move", "p": p}, them)
		play.marks.order(p, true)
		return
	play.marks.flash(t, t.team == 0 or t.d.has("resource"))
	if t.d.has("resource"):
		give({"t": "move", "p": p}, them)
	elif play.select.foe(t):
		if them.any(func(u: RefCounted) -> bool: return play.world.weapon_for(u, t) >= 0):
			give({"t": "attack", "u": t.id}, them)
		else:
			give({"t": "move", "p": t.pos}, them)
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
		if t.d.has("hold") and t.owner == 0 and not u.air and w.room_for(t, u):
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
		elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT and not e.pressed:
			var s: Dictionary = play.hud.spot_at(e.position)
			if s.has("alt"):
				s.alt.call()
		elif e is InputEventKey and e.pressed and not e.echo:
			if play.hud.menu.waits != "":
				play.hud.menu.caught(e)
			elif play.hud.menu.page == "start" and play.hud.menu.start.key(e):
				pass
			elif e.keycode == KEY_ESCAPE or Keys.who(Keys.combo(e)) == "menu":
				play.hud.menu.back()
			elif Keys.who(Keys.combo(e)) == "full":
				play.fullscreen()
		get_viewport().set_input_as_handled()
		return
	if e is InputEventMouseButton:
		_button(e)
	elif e is InputEventMouseMotion:
		if laying and drill_in_hand():
			var to: Vector2 = play.board.cam.pick(mouse)
			_lay(_over, to)
			_over = to
		if _on_map:
			var p: Vector2 = play.hud.minimap.place(mouse, true)
			if e.button_mask & MOUSE_BUTTON_MASK_LEFT and p != Vector2.INF:
				play.look(p)
	elif e is InputEventKey:
		if e.pressed:
			if play.words.held():
				if e.keycode == KEY_ESCAPE:
					play.words.away()
				return
			var was := aim
			_key_down(e)
			if play.words.held():
				_ping_key = e.keycode
			if not e.echo and aim != was:
				_held = e.keycode if Settings.quick and aim.get("t", "") in ["cast", "power"] else 0
		elif e.keycode == _ping_key and play.words.held():
			_ping_key = 0
			play.words.let_go(mouse)
		elif e.keycode == _held:
			_held = 0
			_cast_now()
		elif e.keycode == KEY_SHIFT:
			shift = false
			if _stuck:
				quit_aim()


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
			if play.words.held():
				play.words.let_go(e.position)
			elif laying:
				laying = false
				if drill_in_hand():
					_laid(play.board.cam.pick(e.position))
			elif boxing:
				boxing = false
				_let_go(e)
			else:
				play.hud.press(e.position, false, e)
				if _shuts and play.card.page == "build" and aim.is_empty():
					quit()
			_shuts = false
		return
	if play.words.held(): # the other button puts it away
		play.words.away()
		return
	var spot: Vector2 = play.hud.minimap.place(e.position)
	if left and spot == Vector2.INF and play.card.page == "build" and aim.is_empty() and not play.hud.build.box().has_point(e.position):
		if play.hud.solid(e.position): # only when it is let go: what stands beside the row moves as it closes
			_shuts = true
		else:
			quit()
	if spot != Vector2.INF:
		if not left and not aim.is_empty():
			quit_aim()
		elif not left:
			smart(null, spot)
		elif e.alt_pressed:
			play.words.press(e.position, spot)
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
		play.words.press(e.position, play.board.cam.pick(e.position))
	elif drill_in_hand():
		laying = true
		lane.clear()
		_over = play.board.cam.pick(e.position)
		lane.append(snap(aim.k, _over))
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
		else:
			sel.put(who) # nobody in it: nobody selected, as by a click on empty ground
		return
	var u: RefCounted = sel.at(e.position)
	var now := Time.get_ticks_msec()
	if u == null:
		_click_id = 0
		_click_kind = ""
		if not (e.shift_pressed or e.ctrl_pressed or e.meta_pressed):
			sel.put([])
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
	if code == KEY_ESCAPE:
		if not e.echo:
			_escape()
		return
	var key := Keys.combo(e)
	var what := Keys.who(key)
	var place := Keys.who(key.trim_prefix("Ctrl+")) if cmd else ""
	if place.begins_with("look"):
		places[int(place.trim_prefix("look")) - 1] = play.board.cam.target
		return
	if what != "" and not what in Keys.SOFT and not what in Keys.ON_CARD and not what.begins_with("place"):
		if not e.echo or what == "kind":
			_act(what, e.shift_pressed)
		return
	var s: Dictionary = play.card.by_key(key)
	if not s.is_empty():
		if not e.echo or s.has("supply"): # a key held down goes on training, nothing else
			do(s, e.echo)
	elif what in Keys.SOFT and not e.echo:
		_act(what, false)


func _act(what: String, back: bool) -> void:
	match what:
		"menu":
			play.hud.menu.open(true)
		"full":
			play.fullscreen()
		"pause":
			play.paused = not play.paused
		"makers":
			makers()
		"idle":
			next_idle()
		"army":
			army()
		"kind":
			play.select.next_sub(back)
		"event":
			play.last_event()
		"base":
			next_hall()
		"build":
			build_page()
		"move", "patrol":
			if movers().any(func(u: RefCounted) -> bool: return not u.d.has("rooted") and u.d.speed > 0.0):
				take_aim({"t": what})
		"bowers":
			if not play.select.warpers().is_empty():
				play.select.put(play.select.warpers())
		"ping":
			var spot: Vector2 = play.hud.minimap.place(mouse)
			if spot != Vector2.INF or not play.hud.solid(mouse):
				play.words.press(mouse, spot if spot != Vector2.INF else play.board.cam.pick(mouse))
		_:
			var n := int(what.right(1)) - 1
			if what.begins_with("power") and n < play.me().c.powers.size():
				call_power(play.me().c.powers[n])
			elif what.begins_with("look") and places[n] != null:
				play.board.cam.look_at_place(places[n])


## One house after the other that could make units and makes none.
func next_idle() -> void:
	var all: Array = play.world.units.filter(func(u: RefCounted) -> bool: return play.hud.work_of(u).get("idle", false))
	if all.is_empty():
		play.hud.error("No house is idle")
		return
	var next := all.filter(func(u: RefCounted) -> bool: return u.id > _last_idle)
	var u: RefCounted = next[0] if not next.is_empty() else all[0]
	_last_idle = u.id
	play.select.put([u.id])
	if not play.select.in_sight(u):
		play.look(u.pos)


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
	elif play.card.page == "build":
		quit()
	elif not s.is_empty():
		do(s)
	else:
		play.hud.menu.open(true)


func call_power(k: String) -> void:
	var d: Dictionary = play.world.Defs.POWERS[k]
	if play.world.power_left(0, k) > 0.0:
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


## Every house that makes units.
func makers() -> void:
	var who: Array = play.select.makers()
	if who.is_empty():
		return
	play.select.put(who)
	if _twice(-1):
		play.look(play.select.middle(who))


func army() -> void:
	var who: Array = play.select.army()
	if who.is_empty():
		return
	play.select.put(who)
	if _twice(-2):
		play.look(play.select.middle(who))


func next_hall() -> void:
	var all: Array = play.select.halls()
	if all.is_empty():
		return
	var next := all.filter(func(u: RefCounted) -> bool: return u.id > _last_hall)
	var u: RefCounted = next[0] if not next.is_empty() else all[0]
	_last_hall = u.id
	play.look(u.pos)
