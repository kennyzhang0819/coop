extends Control
## The hunt as one plays it: its keys and the marks on the ground; what stands on the screen is bar.gd. Everything goes through World.command; the rules are in sim/missions/hunt.gd. Takes the place of the
## command card and the stroke. docs/hunt.md

const Brush := preload("res://view/hud/brush.gd")
const Show := preload("res://view/hunt/show.gd")
const It := preload("res://view/hunt/it.gd")
const SKILLS := {KEY_Q: "q", KEY_W: "w", KEY_E: "e", KEY_R: "r"}
const Bar := preload("res://view/hunt/bar.gd")
const Keys := preload("res://view/keys.gd")
const RED := Color("E01B24")
const EMBER := Color("FF8A5C")

var play: Node
var w: RefCounted
var m: RefCounted
var hud: CanvasLayer
var arm := {} # {skill or call}: in hand, until a left click casts it. Never by letting go of a key: the owner wants the click
var follows := true # the camera goes with the monster
var open := false # the cards lie there
var bar: Bar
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
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar = Bar.new(self)
	add_child(bar)
	Keys.pans = false
	for part: Control in [hud.panel, hud.card, hud.build]:
		part.visible = false
		hud.walls.erase(part)
		part.spots.clear()


func away() -> void:
	for part: Control in [hud.panel, hud.card, hud.build]:
		part.visible = true
	hud.walls.erase(bar)
	Keys.pans = true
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
		for q: Dictionary in bar.spots:
			if q.r.has_point(at) and q.has("act"):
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
	return bar.spots.any(func(q: Dictionary) -> bool: return q.r.has_point(at))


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
	bar.queue_redraw()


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
		_life(on, h)
		if not arm.is_empty(): # only then, or it is in the way of the fight
			on._circle(h.pos, w.eats_from(w.players[0]), 0.07, Color(RED, 0.35))
		if m.famine > w.tick:
			on._circle(h.pos, m.famine_reach(w) + h.r, 0.12, EMBER)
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
			on._circle(h.pos, s.r + h.r, 0.16, EMBER)
		"e":
			on._reach(h.pos, s.range + h.r)
			var prey: RefCounted = m._prey(w, h, p, s.range)
			if prey != null:
				on._circle(prey.pos, prey.r + 0.4, 0.12, EMBER)


## Its life round it on the ground, so that one need not look away from the fight.
func _life(on: Node, h: RefCounted) -> void:
	var part: float = clampf(h.hp / h.hp_max, 0.0, 1.0)
	var r: float = h.r + 0.55
	var n := 40
	for i in n:
		var a: Vector2 = h.pos + Vector2.from_angle(-PI / 2.0 + TAU * i / n) * r
		var b: Vector2 = h.pos + Vector2.from_angle(-PI / 2.0 + TAU * (i + 1) / n) * r
		on._line(a, b, 0.24, Color(0.04, 0.03, 0.04, 0.55))
		if i < part * n:
			on._line(a, b, 0.15, Color(Brush.life(part), 0.95))


func _fan(on: Node, p: Vector2, way: float, half: float, r: float) -> void:
	for i in 16:
		var a := p + Vector2.from_angle(way - half + half * i / 8.0) * r
		var b := p + Vector2.from_angle(way - half + half * (i + 1) / 8.0) * r
		on._tri(on._at(p), on._at(a), on._at(b), Color(EMBER, 0.28))
		on._line(a, b, 0.12, EMBER)
	for s: float in [-half, half]:
		on._line(p, p + Vector2.from_angle(way + s) * r, 0.08, EMBER)
