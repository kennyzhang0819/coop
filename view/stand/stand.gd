extends Control
## Last Stand as one plays it: one hero, four skills, a tree one buys from while the fight goes on. Here are the keys, the camera and the marks
## on the ground; what stands on the screen is bar.gd, tree.gd and top.gd. Everything goes through World.command. docs/stand.md, docs/hud.md

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")
const Bar := preload("res://view/stand/bar.gd")
const Tree_ := preload("res://view/stand/tree.gd")
const Top := preload("res://view/stand/top.gd")
const It := preload("res://view/hunt/it.gd")
const SKILLS := {KEY_Q: "q", KEY_W: "w", KEY_E: "e", KEY_R: "r"}
const EMBER := Color("ff8a5c")
const SOON := 0.45 # seconds a click may come before its skill is ready
const HELD := 180 # milliseconds until a held button means a way and not a target
const STEER := 90 # milliseconds between two walks while the right button is held

var play: Node
var w: RefCounted
var m: RefCounted
var hud: CanvasLayer
var arm := {} # {skill}: in hand, until a left click casts it
var light := EMBER # of his aims on the ground
var follows := true # the camera goes with the hero
var bar: Bar
var tree: Tree_
var top: Top
var parts: Array = [] # what can be pressed, for hud.spot_at
var _was := Vector2.INF # where the camera stood when it was last moved here
var _had := 0 # the hero one had in hand
var _flash := {} # skill -> when it was used
var _down := false # the right button is held: he goes where the pointer goes
var _led := 0
var _since := 0 # when it went down
var _soon := {} # a skill clicked a moment too early: {c, until}


func _init(p: Node) -> void:
	play = p
	hud = p.hud
	w = p.world
	m = w.mission
	name = "Stand"
	if "h" in m and not m.h.is_empty():
		light = Color(m.h.colors[2])
	Keys.hunts = true
	follows = Settings.follow
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar = Bar.new(self)
	tree = Tree_.new(self)
	top = Top.new(self)
	parts = [tree, bar, top]
	for part: Control in parts:
		part.mouse_filter = Control.MOUSE_FILTER_IGNORE
		part.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		part.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(part)
	for part: Control in [hud.panel, hud.card, hud.build, hud.goals]:
		part.visible = false
		hud.walls.erase(part)
		part.spots.clear()


func away() -> void:
	Keys.hunts = false
	Keys.fixed = false
	for part: Control in [hud.panel, hud.card, hud.build, hud.goals]:
		part.visible = true
	for part: Control in parts:
		hud.walls.erase(part)
	queue_free()


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)


# --- keys and buttons ---

## True if it was for this mode. The menu, pings and the mouse on the land stay as they are.
func takes(e: InputEvent) -> bool:
	if e is InputEventMouseButton:
		return _button(e)
	if not e is InputEventKey or not e.pressed:
		return false
	var code: int = e.keycode
	if code == KEY_ESCAPE and not arm.is_empty():
		arm = {}
		return true
	if e.ctrl_pressed or e.meta_pressed: # the next step of that column
		var col: String = SKILLS.get(code, "hero" if code == KEY_F else "")
		if col == "":
			return false
		if not e.echo:
			tree.buy_next(col, 2 if e.shift_pressed else 1)
		return true
	if e.alt_pressed or code < KEY_A or code > KEY_Z:
		return false
	if e.echo:
		return true
	match code:
		KEY_Q, KEY_W, KEY_E, KEY_R:
			take(SKILLS[code])
		KEY_A:
			arm = {}
			play.orders.take_aim({"t": "amove"})
		KEY_S:
			play.orders.give({"t": "stop"})
		KEY_H:
			play.orders.give({"t": "hold"})
		KEY_F, KEY_SPACE:
			hero()
	return true


## To him, and with him; once more lets the camera go.
func hero() -> void:
	var h: RefCounted = m.it(w)
	follows = not follows
	if h != null:
		play.select.put([h.id])
		if follows:
			play.look(h.pos)
			_was = play.board.cam.target


func take(k: String) -> void:
	play.orders.quit_aim()
	if arm.get("skill", "") == k: # the same key again puts it away
		arm = {}
		return
	var err: String = m.skill_error(w, k)
	if err != "" and err != "Cannot do that now" and not (err == "Not ready yet" and _left(k) < 1.0): # in the air from a leap one can take the next in hand, and just before it is ready
		hud.error(err)
		arm = {}
		return
	arm = {"skill": k}


func _left(k: String) -> float:
	for s: Dictionary in m.skills(w):
		if s.k == k:
			return s.left
	return 99.0


func _go() -> void:
	var c := {"c": "skill", "k": arm.skill, "p": play.board.cam.pick(play.orders.mouse)}
	if m.skill_error(w, arm.skill) == "Cannot do that now" or _left(arm.skill) > 0.0 and _left(arm.skill) < SOON:
		_soon = {"c": c, "until": Time.get_ticks_msec() + SOON * 1000.0 + 100.0}
		arm = {}
		return
	if play.tell(c) == "": # or it stays in hand
		_flash[c.k] = Time.get_ticks_msec()
		arm = {}


func _button(e: InputEventMouseButton) -> bool:
	if e.button_index == MOUSE_BUTTON_RIGHT and not e.pressed:
		_down = false
	if not e.pressed or not e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		return false
	for part: Control in parts:
		for q: Dictionary in part.spots:
			if q.r.has_point(e.position):
				if e.button_index == MOUSE_BUTTON_LEFT and q.has("act"):
					q.act.call()
				return true
	if arm.is_empty():
		if e.button_index == MOUSE_BUTTON_RIGHT:
			_since = Time.get_ticks_msec()
			_down = play.orders.aim.is_empty() and not hud.solid(e.position)
			return false
		return play.orders.aim.is_empty() and not hud.solid(e.position) # there is nobody else to take in hand
	if e.button_index == MOUSE_BUTTON_RIGHT:
		arm = {}
		return true
	if not hud.solid(e.position):
		_go()
		return true
	return false


# --- each frame ---

func _process(delta: float) -> void:
	if w != play.world:
		return
	var h: RefCounted = m.it(w)
	if h != null and h.id != _had: # he is there, or there again
		_had = h.id
		play.select.put([h.id])
	if not _soon.is_empty():
		if Time.get_ticks_msec() > _soon.until:
			_soon = {}
		elif m.skill_error(w, _soon.c.k) == "":
			play.tell(_soon.c)
			_flash[_soon.c.k] = Time.get_ticks_msec()
			_soon = {}
	if h != null and Time.get_ticks_msec() - _led > STEER:
		_led = Time.get_ticks_msec()
		var p: Vector2 = play.board.cam.pick(play.orders.mouse)
		if "_light" in m and not m._light.is_empty():
			w.command(0, {"c": "lead", "p": p})
		if _down and not hud.solid(play.orders.mouse) and Time.get_ticks_msec() - _since > HELD:
			w.command(0, {"c": "order", "units": [h.id], "o": {"t": "move", "p": p}})
	var cam: Node = play.board.cam
	if _was != Vector2.INF and cam.target.distance_to(_was) > 0.05:
		follows = false # somebody moved it
	if follows and h != null and play.board.units.by_id.has(h.id):
		var at: Vector3 = play.board.units.by_id[h.id].n.position
		var to: Vector2 = Vector2(at.x, at.z) + Vector2(0, 0.06 * cam.dist)
		cam.target = cam.target.lerp(to, 1.0 - exp(-10.0 * delta)) if cam.target.distance_to(to) < 30.0 else to
		cam._place()
	_was = cam.target
	Keys.fixed = follows
	size = hud.view
	for part: Control in parts:
		part.queue_redraw()


## After each tick.
func heard() -> void:
	It.heard(play.board.fx, w) # the hero's own clips
	if ResourceLoader.exists("res://view/stand/show.gd"):
		load("res://view/stand/show.gd").heard(play.board.fx, w)
	for e: Dictionary in w.events:
		match e.e:
			"paid":
				if e.ore >= 3.0:
					play.signs.pay(e.pos, roundf(e.ore), 0)
			"cracks", "breaks":
				top.struck(e.id, e.e == "breaks", e.pos)
				play.note(e.pos)
			"over":
				arm = {}


## Lines on the ground, never a field: a flat red field is danger to us. Called by marks3d.gd while it lays its own. What a skill looks like
## in hand is its `shape`: circle where it lands, line, cone, ring round him, unit.
func mark(on: Node) -> void:
	var h: RefCounted = m.it(w)
	if h == null:
		return
	_life(on, h)
	for z: Dictionary in w.zones:
		if z.has("hero"):
			on._circle(z.pos, z.r, 0.12, Color(light, 0.8))
	if arm.is_empty():
		return
	var p: Vector2 = play.board.cam.pick(play.orders.mouse)
	var s: Dictionary = m.skills(w).filter(func(q: Dictionary) -> bool: return q.k == arm.skill)[0]
	var far: float = s.range
	var to: Vector2 = h.pos + (p - h.pos).limit_length(far) if far > 0.0 else h.pos
	match s.get("shape", "circle"):
		"ring", "around":
			on._circle(h.pos, s.r + h.r, 0.14, light)
		"line":
			_row(on, h.pos, (p - h.pos).angle(), far, maxf(0.5, s.get("wide", 1.0) / 2.0))
		"cone":
			if s.arc >= 360.0:
				on._circle(h.pos, far + h.r, 0.14, light)
			else:
				_fan(on, h.pos, (p - h.pos).angle(), deg_to_rad(s.arc / 2.0), far + h.r)
		"unit":
			on._circle(h.pos, far + h.r, 0.07, Color(light, 0.45))
			var t: RefCounted = m.aimed_at(w, s.k, p)
			if t != null:
				on._circle(t.pos, t.r + 0.4, 0.16, light)
		_:
			on._circle(h.pos, far, 0.07, Color(light, 0.45))
			on._circle(to, maxf(0.8, s.r), 0.14, light)


func _row(on: Node, p: Vector2, way: float, far: float, half: float) -> void:
	var a := Vector2.from_angle(way)
	var b := a.orthogonal() * half
	for q: Array in [[p + b, p + b + a * far], [p - b, p - b + a * far], [p + b + a * far, p - b + a * far]]:
		on._line(q[0], q[1], 0.12, light)


func _fan(on: Node, p: Vector2, way: float, half: float, r: float) -> void:
	for i in 16:
		on._line(p + Vector2.from_angle(way - half + half * i / 8.0) * r, p + Vector2.from_angle(way - half + half * (i + 1) / 8.0) * r, 0.12, light)
	for s: float in [-half, half]:
		on._line(p, p + Vector2.from_angle(way + s) * r, 0.08, light)


## His health round him, so that one need not look away from the fight.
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
