extends Control
## The hunt as one plays it: its keys, the marks on the ground, a plain bar with the monster, its four skills and five calls, and the
## cards one chooses from. Everything goes through World.command; the rules are in sim/missions/hunt.gd. Takes the place of the
## command card and the stroke. docs/hunt.md

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
const Show := preload("res://view/hunt/show.gd")
const It := preload("res://view/hunt/it.gd")
const SKILLS := {KEY_Q: "q", KEY_W: "w", KEY_E: "e", KEY_R: "r"}
const LETTERS := {"q": "Q", "w": "W", "e": "E", "r": "R"}
const RED := Color("E01B24")
const EMBER := Color("FF8A5C")
const BLACK := Color("17131A")

var play: Node
var w: RefCounted
var m: RefCounted
var hud: CanvasLayer
var arm := {} # {skill or call}: in hand, until a left click casts it. Never by letting go of a key: the owner wants the click
var follows := true # the camera goes with the monster
var open := false # the cards lie there
var spots: Array = [] # {r, act, name, text}
var _was := Vector2.INF # where the camera stood when it was last moved here
var _had := 0 # the hero one had in hand
var _flash := {} # skill or kind -> when it was used
var _asked := 0 # when the last offer came


func _init(p: Node) -> void:
	play = p
	hud = p.hud
	w = p.world
	m = w.mission
	name = "Hunt"
	Keys.hunts = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for part: Control in [hud.panel, hud.card, hud.build]:
		part.visible = false
		hud.walls.erase(part)
		part.spots.clear()


func away() -> void:
	Keys.hunts = false
	for part: Control in [hud.panel, hud.card, hud.build]:
		part.visible = true
	hud.walls.erase(self)
	queue_free()


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)


# --- keys and buttons ---

## True if it was for the hunt. Groups, the camera, pings, the menu and the mouse on the land stay as they are.
func takes(e: InputEvent) -> bool:
	if e is InputEventMouseButton:
		return _button(e)
	if not e is InputEventKey:
		return false
	var code: int = e.keycode
	var digit: int = e.physical_keycode if e.physical_keycode >= KEY_1 and e.physical_keycode <= KEY_5 else code
	if not e.pressed:
		return false
	if code == KEY_ESCAPE and (not arm.is_empty() or open):
		arm = {}
		open = false
		return true
	if e.ctrl_pressed or e.meta_pressed or e.alt_pressed:
		return false
	if digit >= KEY_1 and digit <= KEY_5:
		if e.echo:
			return true
		var i := digit - KEY_1
		if open:
			choose(i)
		else:
			_arm({"call": m.d.troops[i].kind})
		return true
	if code >= KEY_F1 and code <= KEY_F4:
		if not e.echo:
			if code == KEY_F2 and play.select.group(2).is_empty():
				everybody()
			else:
				play.orders.recall(code - KEY_F1 + 1)
		return true
	if code < KEY_A or code > KEY_Z:
		return false
	if e.echo:
		return true
	match code:
		KEY_Q, KEY_W, KEY_E, KEY_R:
			_arm({"skill": SKILLS[code]})
		KEY_A:
			play.orders.take_aim({"t": "amove"})
		KEY_S:
			play.orders.give({"t": "stop"})
		KEY_H:
			play.orders.give({"t": "hold"})
		KEY_D:
			everybody()
		KEY_G:
			play.tell({"c": "heel"})
			hud.tell("All units return to the Hunger", Brush.icon("feeds"), EMBER, Vector2.ZERO)
		KEY_F:
			hero()
		KEY_B:
			play.tell({"c": "home"})
		KEY_C:
			if not m.offers.is_empty():
				open = not open
	return true


func everybody() -> void:
	var all: Array = m.army(w)
	if m.it(w) != null:
		all.append(m.it(w))
	play.select.put(play.select.ids_of(all))


func hero() -> void:
	var h: RefCounted = m.it(w)
	if h != null:
		follows = not follows or play.select.ids != [h.id]
		play.select.put([h.id])
		if follows:
			play.look(h.pos)
			_was = play.board.cam.target


func _arm(a: Dictionary) -> void:
	play.orders.quit_aim()
	if arm == a: # the same key again puts it away
		arm = {}
		return
	var err: String = m.skill_error(w, a.skill) if a.has("skill") else m.summon_error(w, m.troop(a.call))
	if err != "" and err != "Cannot do that now": # in the air from a leap one can take the next in hand
		hud.error(err)
		arm = {}
		return
	arm = a


func _go() -> void:
	var p: Vector2 = play.board.cam.pick(play.orders.mouse)
	var c := {"c": "skill", "k": arm.skill, "p": p} if arm.has("skill") else {"c": "summon", "k": arm.call, "p": p}
	if play.tell(c) == "": # or it stays in hand
		_flash[c.k] = Time.get_ticks_msec()
		arm = {}


func _button(e: InputEventMouseButton) -> bool:
	if not e.pressed or not e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		return false
	var at: Vector2 = e.position
	if e.button_index == MOUSE_BUTTON_LEFT:
		for q: Dictionary in spots:
			if q.r.has_point(at):
				q.act.call()
				return true
	if arm.is_empty():
		return _in_bar(at)
	if e.button_index == MOUSE_BUTTON_RIGHT:
		arm = {}
		return true
	if not hud.solid(at):
		_go()
		return true
	return false


func _in_bar(at: Vector2) -> bool:
	return hud.walls.get(self, []).any(func(r: Rect2) -> bool: return r.has_point(at))


func choose(i: int) -> void:
	if i < m.offers[0].size():
		var k: String = m.offers[0][i]
		if play.tell({"c": "boon", "k": k}) == "":
			hud.tell(m.BOONS[k].name, Brush.icon(m.BOONS[k].icon), EMBER, Vector2.ZERO)
	open = false


# --- each frame ---

func _process(delta: float) -> void:
	if w != play.world:
		return
	var h: RefCounted = m.it(w)
	if h != null and h.id != _had: # it is there, or there again
		_had = h.id
		if play.select.ids.is_empty() or w.tick < 20:
			play.select.put([h.id])
	var cam: Node = play.board.cam
	if _was != Vector2.INF and cam.target.distance_to(_was) > 0.05:
		follows = false # somebody moved it
	if follows and h != null and play.board.units.by_id.has(h.id):
		var at: Vector3 = play.board.units.by_id[h.id].n.position
		var to: Vector2 = Vector2(at.x, at.z) + Vector2(0, 0.06 * cam.dist)
		cam.target = cam.target.lerp(to, 1.0 - exp(-7.0 * delta)) if cam.target.distance_to(to) < 30.0 else to
		cam._place()
	_was = cam.target
	size = hud.view
	queue_redraw()


## After each tick.
func heard() -> void:
	for e: Dictionary in w.events:
		match e.e:
			"paid":
				if e.ore >= 8.0:
					play.signs.pay(e.pos, roundf(e.ore), 0)
			"offer":
				_asked = Time.get_ticks_msec()
			"over":
				arm = {}
				open = false
	It.heard(play.board.fx.units, w)
	Show.heard(play.board.fx, w)


## Circles on the ground: called by marks3d.gd while it lays its own.
func mark(on: Node) -> void:
	var h: RefCounted = m.it(w)
	if h != null:
		if not arm.is_empty(): # only then, or it is in the way of the fight
			on._circle(h.pos, w.eats_from(w.players[0]), 0.07, Color(RED, 0.35))
		if m.famine > w.tick:
			on._area(h.pos, m.famine_reach(w) + h.r, RED, 0.8)
		if not m.way_home.is_empty():
			var part: float = float(w.tick - m.way_home.from) / maxf(1.0, m.way_home.until - m.way_home.from)
			on._circle(h.pos, 4.0, 0.12, EMBER)
			on._disc(h.pos, 4.0 * part, Color(EMBER, 0.35))
	for q: Dictionary in m.rising:
		on._circle(q.at, w.d_of(0, q.kind).r + 0.35, 0.1, EMBER)
	if arm.is_empty() or h == null and arm.has("skill"):
		return
	var p: Vector2 = play.board.cam.pick(play.orders.mouse)
	if arm.has("call"):
		var t: Dictionary = m.troop(arm.call)
		if h != null:
			on._reach(h.pos, float(m.d.reach))
		var hall: RefCounted = m.hall_of(w)
		if hall != null:
			on._reach(hall.pos, float(m.d.hall_reach))
		var at: Vector2 = m.rise_at(w, p)
		for i: int in m.bodies(w, t):
			on._area(at + Vector2.from_angle(i * 2.4) * 1.1 * sqrt(i), w.d_of(0, arm.call).r + 0.2, EMBER, 1.0)
		return
	var s: Dictionary = m.skills(w).filter(func(q: Dictionary) -> bool: return q.k == arm.skill)[0]
	match arm.skill:
		"q":
			var to: Vector2 = h.pos + (p - h.pos).limit_length(s.range)
			on._reach(h.pos, s.range)
			on._lane(h.pos, to, 0.4, EMBER, 1.0)
			on._area(to, s.r, EMBER, 1.0)
		"w":
			if s.arc >= 360.0:
				on._area(h.pos, s.range + h.r, EMBER, 0.8)
			else:
				_fan(on, h.pos, (p - h.pos).angle(), deg_to_rad(s.arc / 2.0), s.range + h.r)
		"r":
			on._area(h.pos, s.r + h.r, RED, 0.8)
		"e":
			on._reach(h.pos, s.range + h.r)
			var prey: RefCounted = m._prey(w, h, p, s.range)
			if prey != null:
				on._area(prey.pos, prey.r + 0.4, RED, 1.0)


func _fan(on: Node, p: Vector2, way: float, half: float, r: float) -> void:
	for i in 16:
		var a := p + Vector2.from_angle(way - half + half * i / 8.0) * r
		var b := p + Vector2.from_angle(way - half + half * (i + 1) / 8.0) * r
		on._tri(on._at(p), on._at(a), on._at(b), Color(EMBER, 0.28))
		on._line(a, b, 0.12, EMBER)
	for s: float in [-half, half]:
		on._line(p, p + Vector2.from_angle(way + s) * r, 0.08, EMBER)


# --- the bar ---

func px(v: float) -> float:
	return hud.px(v)


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	if hud.menu.visible or w != play.world:
		return
	var me: RefCounted = w.players[0]
	var h: RefCounted = m.it(w)
	var big := px(58)
	var small := px(48)
	var gap := px(7)
	var face := px(92)
	var wide := face + gap * 3 + (big + gap) * 4 + gap + (small + gap) * 5 + small
	var box := Rect2(roundf((size.x - wide) / 2.0), size.y - px(98), wide, px(92))
	hud.walls[self] = [box.grow(px(6))]
	draw_rect(box.grow(px(6)), Color(BLACK, 0.80))
	Brush.edge(self, box.grow(px(6)), Color(RED, 0.75), maxf(1.0, px(1.5)))
	# the monster: how large it is, its life, and how far to the next size
	var r := Rect2(box.position, Vector2(face, box.size.y))
	Brush.picture(self, Brush.kind(w.Defs.UNITS[me.c.hero.kind].art), Rect2(r.position, Vector2(face, px(78))), Color.WHITE if h != null else Color(0.35, 0.35, 0.4))
	Brush.text(self, r.position + Vector2(px(5), px(15)), str(me.hero_level), hud.font_px(34), EMBER, -1, true, true)
	if h != null:
		Brush.bar(self, Rect2(r.position.x, r.end.y - px(15), face, px(9)), h.hp / h.hp_max, Brush.life(h.hp / h.hp_max))
		Brush.text(self, Vector2(r.end.x - px(2), r.end.y - px(24)), str(ceili(h.hp)), hud.font_px(14), Brush.CREAM, 1, true, true)
	else:
		Brush.text(self, Rect2(r.position, Vector2(face, px(78))).get_center(), str(ceili(maxf(0.0, (me.hero_back - w.tick) * w.DT))), hud.font_px(36), Brush.CREAM, 0, true, true)
	var needs: int = me.hero_needs()
	Brush.bar(self, Rect2(r.position.x, r.end.y - px(4), face, px(5)), float(me.hero_kills) / needs if needs > 0 else 1.0, RED)
	_spot(r, hero, "The Hunger, size %d" % me.hero_level, "%d of %d to the next size. Kills inside its circle count twice. F: select it and follow it with the camera." % [me.hero_kills, needs])
	# skills
	var x := r.end.x + gap * 2
	for s: Dictionary in m.skills(w):
		var q := Rect2(x, box.end.y - big, big, big)
		_square(q, Brush.icon(s.icon), LETTERS[s.k], s.left / s.cd if s.err != "" else 0.0, s.left if s.err != "" else 0.0, s.err == "", s.k)
		if s.n >= 0:
			Brush.text(self, q.end - Vector2(px(4), px(9)), str(s.n), hud.font_px(17), EMBER, 1, true, true)
		_spot(q, func() -> void: _arm({"skill": s.k}), s.name + ", %d s cooldown" % int(s.cd), s.text)
		x += big + gap
	# calls
	x += gap
	var n := 1
	for t: Dictionary in m.troops(w):
		var q := Rect2(x, box.end.y - small, small, small)
		_square(q, Brush.kind(t.art), str(n), t.left / t.back if t.charges == 0 else 0.0, t.left if t.charges == 0 else 0.0, t.err == "", t.kind)
		var locked: bool = t.err.begins_with("Needs")
		if locked:
			Brush.text(self, q.get_center(), t.err.get_slice("size ", 1), hud.font_px(24), EMBER, 0, true, true)
		else:
			for i: int in t.most:
				draw_circle(Vector2(q.end.x - px(6) - i * px(9), q.position.y + px(6)), px(3.4), BLACK)
				draw_circle(Vector2(q.end.x - px(6) - i * px(9), q.position.y + px(6)), px(2.5), EMBER if i < t.charges else Color(0.35, 0.3, 0.32))
		Brush.text(self, Vector2(q.get_center().x, q.position.y - px(10)), str(t.cost), hud.font_px(15), Brush.BAD if me.ore < t.cost else Brush.GOLD, 0, true, true)
		_spot(q, func() -> void: _arm({"call": t.kind}), "%d %s, %d ore" % [t.n, t.name, t.cost], t.text + ("" if not locked else " " + t.err + "."))
		x += small + gap
		n += 1
	# the way home
	var home := Rect2(x + gap, box.end.y - small, small - gap, small)
	_square(home, Brush.icon("recall"), "B", 0.0, 0.0, h != null, "home")
	_spot(home, func() -> void: play.tell({"c": "home"}), "Recall", "Channel for 5 s, then return to the Maw with all units nearby. At the Maw: go back to where you were.")
	# what was taken
	var y := box.position.y - px(34)
	for i: int in m.taken.size():
		var b: Dictionary = m.BOONS[m.taken[i]]
		var q := Rect2(box.position.x + i * px(27), y, px(24), px(24))
		Brush.picture(self, Brush.icon(b.icon), q)
		_spot(q, func() -> void: pass, b.name, b.text)
	if not m.offers.is_empty() and w.state == "playing":
		_offer(box)
	_tip()


func _square(r: Rect2, pic: String, key: String, part: float, left: float, can: bool, id: String) -> void:
	var on: bool = arm.get("skill", arm.get("call", "")) == id
	draw_rect(r, Color("2a1c20"))
	Brush.picture(self, pic, r.grow(-px(3)), Color.WHITE if can else Color(0.45, 0.42, 0.48))
	if part > 0.0: # the shade goes down as it comes back
		draw_rect(Rect2(r.position, Vector2(r.size.x, r.size.y * clampf(part, 0.0, 1.0))), Color(0, 0, 0, 0.55))
		Brush.text(self, r.get_center(), str(ceili(left)), hud.font_px(22), Brush.CREAM, 0, true, true)
	var used := clampf((Time.get_ticks_msec() - _flash.get(id, -999)) / 250.0, 0.0, 1.0)
	if used < 1.0:
		draw_rect(r, Color(1, 1, 1, 0.5 * (1.0 - used)))
	Brush.edge(self, r, EMBER if on else Color(RED, 0.9 if can else 0.35), maxf(1.0, px(3 if on else 1.5)))
	Brush.text(self, r.position + Vector2(px(4), r.size.y - px(9)), key, hud.font_px(16), Brush.CREAM, -1, true, true)


func _spot(r: Rect2, act: Callable, name_: String, text: String) -> void:
	spots.append({"r": r, "act": act, "name": name_, "text": text})


## A small sign waits over the bar; C or a click lays out the three cards, and the fight goes on behind them.
func _offer(box: Rect2) -> void:
	if not open:
		var beat := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 260.0)
		var q := Rect2(size.x / 2.0 - px(75), box.position.y - px(48), px(150), px(30))
		draw_rect(q, Color(BLACK, 0.88))
		Brush.edge(self, q, RED.lerp(EMBER, beat), px(2.5))
		Brush.text(self, q.get_center(), "C: choose an upgrade" + (" (%d)" % m.offers.size() if m.offers.size() > 1 else ""), hud.font_px(18), EMBER, 0, true)
		_spot(q, func() -> void: open = true, "", "")
		hud.walls[self].append(q)
		return
	var w_ := px(190)
	var high := px(150)
	var three: Array = m.offers[0]
	var x := size.x / 2.0 - (w_ * three.size() + px(14) * (three.size() - 1)) / 2.0
	for i in three.size():
		var b: Dictionary = m.BOONS[three[i]]
		var q := Rect2(x, box.position.y - high - px(48), w_, high)
		var over: bool = q.has_point(play.orders.mouse)
		draw_rect(q, Color(BLACK, 0.94))
		Brush.edge(self, q, EMBER if over else RED, px(3 if over else 2))
		Brush.picture(self, Brush.icon(b.icon), Rect2(q.position + Vector2(px(10), px(10)), Vector2(px(42), px(42))))
		Brush.text(self, q.position + Vector2(w_ - px(12), px(18)), str(i + 1), hud.font_px(22), EMBER, 1, true)
		Brush.fitted(self, q.position + Vector2(px(60), px(32)), b.name, hud.font_px(19), w_ - px(84), Brush.CREAM, -1, true)
		var y := q.position.y + px(70)
		for l in Brush.lines(b.text, hud.font_px(16), w_ - px(24)):
			Brush.text(self, Vector2(q.position.x + px(12), y), l, hud.font_px(16), Brush.CREAM)
			y += px(19)
		var at := i
		_spot(q, func() -> void: choose(at), "", "")
		hud.walls[self].append(q)
		x += w_ + px(14)


func _tip() -> void:
	if not arm.is_empty():
		return
	for q: Dictionary in spots:
		if q.name == "" or not q.r.has_point(play.orders.mouse):
			continue
		var f: int = hud.font_px(16)
		var lines := Brush.lines(q.text, f, px(270))
		var r := Rect2(0, 0, px(294), px(34) + lines.size() * px(19) + px(6))
		r.position = Vector2(clampf(q.r.get_center().x - r.size.x / 2.0, px(6), size.x - r.size.x - px(6)), size.y - px(122) - r.size.y)
		draw_rect(r, Color(BLACK, 0.95))
		Brush.edge(self, r, RED, px(1.5))
		Brush.text(self, r.position + Vector2(px(12), px(19)), q.name, hud.font_px(18), EMBER, -1, true)
		for i in lines.size():
			Brush.text(self, r.position + Vector2(px(12), px(42) + i * px(19)), lines[i], f, Brush.CREAM)
		return
