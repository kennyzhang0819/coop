extends Control
## One hero as one plays him: keys, the skill in hand and its aim on the ground, the camera that goes with him. What stands on the screen is
## stand.gd, which extends this. Everything goes through World.command; the rules are in sim/missions/heroes.gd. docs/heroes.md

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")
const SKILLS := {KEY_Q: "q", KEY_W: "w", KEY_E: "e", KEY_R: "r"}
const BUYS := {KEY_Q: "q", KEY_W: "w", KEY_E: "e", KEY_R: "r", KEY_F: "hero"}

var play: Node
var w: RefCounted
var m: RefCounted
var hud: CanvasLayer
var arm := {} # {skill}: in hand until a left click casts it, never by letting go of a key: the owner wants the click
var follows := true
var parts: Array = [] # what can be pressed, for hud.spot_at: each has `spots`
var light := Color("FF8A5C") # of his aims
var _was := Vector2.INF
var _had := 0
var _led := 0
var _down := false # the right button is held: he goes where the pointer goes


func _init(p: Node) -> void:
	play = p
	hud = p.hud
	w = p.world
	m = w.mission
	name = "Hero"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if not m.h.is_empty():
		light = Color(m.h.colors[2])
	follows = Settings.follow
	Keys.hunts = true
	_screen()
	for part: Control in parts:
		part.mouse_filter = Control.MOUSE_FILTER_IGNORE
		part.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		part.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(part)
	for part: Control in [hud.panel, hud.card, hud.build, hud.goals]:
		part.visible = false
		hud.walls.erase(part)
		part.spots.clear()


## What stands on the screen goes into `parts`.
func _screen() -> void:
	pass


func away() -> void:
	for part: Control in [hud.panel, hud.card, hud.build, hud.goals]:
		part.visible = true
	for part: Control in parts:
		hud.walls.erase(part)
	Keys.hunts = false
	Keys.fixed = false
	queue_free()


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)


# --- keys and buttons ---

## True if it was for the hero. The camera, pings, the menu and the mouse on the minimap stay as they are.
func takes(e: InputEvent) -> bool:
	if e is InputEventMouseButton:
		return _button(e)
	if not e is InputEventKey or not e.pressed:
		return false
	var code: int = e.keycode
	if code == KEY_ESCAPE and not arm.is_empty():
		arm = {}
		return true
	if e.alt_pressed:
		return false
	if e.ctrl_pressed or e.meta_pressed:
		if not BUYS.has(code):
			return false
		if not e.echo:
			buy_next(BUYS[code], 2 if e.shift_pressed else 1)
		return true
	if code == KEY_SPACE:
		if not e.echo:
			to_him()
		return true
	if code >= KEY_0 and code <= KEY_9 or code >= KEY_F1 and code <= KEY_F4 or code == KEY_TAB or code == KEY_BACKSPACE:
		return true # nothing of a base here
	if code < KEY_A or code > KEY_Z:
		return false
	if e.echo:
		return true
	match code:
		KEY_Q, KEY_W, KEY_E, KEY_R:
			_arm({"skill": SKILLS[code]})
		KEY_A:
			arm = {}
			play.orders.take_aim({"t": "amove"})
		KEY_S:
			play.orders.give({"t": "stop"})
		KEY_H:
			play.orders.give({"t": "hold"})
		KEY_F:
			follow_or_not()
	return true


## The next step of a column; at a fork the left one, or with Shift the right one.
func buy_next(col: String, side: int) -> void:
	for n: Dictionary in m.tree(w):
		if n.col == col and n.state in ["can", "poor"] and n.side in [0, side]:
			buy(n.id)
			return


func buy(id: String) -> void:
	play.tell({"c": "node", "k": id})


func follow(on: bool) -> void:
	follows = on
	if on:
		to_him()


func follow_or_not() -> void:
	follow(not follows)


func to_him() -> void:
	var h: RefCounted = m.it(w)
	if h != null:
		play.select.put([h.id])
		_was = Vector2.INF
		follows = follows or not play.select.in_sight(h)
		play.look(h.pos)
		_was = play.board.cam.target


func _arm(a: Dictionary) -> void:
	play.orders.quit_aim()
	if arm == a: # the same key again puts it away
		arm = {}
		return
	var err: String = m.skill_error(w, a.skill)
	if err != "" and err != "Cannot do that now": # in the air from a leap one can take the next in hand
		hud.error(err)
		arm = {}
		return
	arm = a


func _go() -> void:
	if play.tell({"c": "skill", "k": arm.skill, "p": play.board.cam.pick(play.orders.mouse)}) == "": # or it stays in hand
		arm = {}


func _button(e: InputEventMouseButton) -> bool:
	if e.button_index == MOUSE_BUTTON_RIGHT and not e.pressed:
		_down = false
		return false
	if not e.pressed or not e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		return false
	var at: Vector2 = e.position
	if e.button_index == MOUSE_BUTTON_LEFT:
		var q := _spot(at)
		if not q.is_empty():
			if q.has("act"):
				q.act.call()
			return true
		if arm.is_empty():
			return play.orders.aim.is_empty() and not hud.solid(at) # nobody else to select: a click on the land does nothing
		if not hud.solid(at):
			_go()
		return true
	if not arm.is_empty():
		arm = {}
		return true
	if not _spot(at).is_empty():
		return true
	_down = not hud.solid(at) and play.orders.aim.is_empty()
	return false


func _spot(at: Vector2) -> Dictionary:
	for part: Control in parts:
		for q: Dictionary in part.spots:
			if q.r.has_point(at):
				return q
	return {}


# --- each frame ---

func _process(delta: float) -> void:
	if w != play.world:
		return
	var h: RefCounted = m.it(w)
	if h != null and (h.id != _had or play.select.ids != [h.id]):
		if h.id != _had and _had != 0 and follows: # he has risen
			_was = Vector2.INF
		_had = h.id
		play.select.put([h.id])
	if h == null:
		arm = {}
	var now := Time.get_ticks_msec()
	if h != null and now - _led > 90:
		_led = now
		var p: Vector2 = play.board.cam.pick(play.orders.mouse)
		if not m._light.is_empty():
			w.command(0, {"c": "lead", "p": p})
		if _down and not hud.solid(play.orders.mouse) and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
			w.command(0, {"c": "order", "units": [h.id], "o": {"t": "move", "p": p}})
	_camera(h, delta)
	size = hud.view
	for part: Control in parts:
		part.queue_redraw()


func _camera(h: RefCounted, delta: float) -> void:
	var cam: Node = play.board.cam
	if _was != Vector2.INF and cam.target.distance_to(_was) > 0.05:
		follows = false # somebody moved it
	if follows and h != null and play.board.units.by_id.has(h.id):
		var at: Vector3 = play.board.units.by_id[h.id].n.position
		var to: Vector2 = Vector2(at.x, at.z) + Vector2(0, 0.06 * cam.dist)
		if cam.target.distance_to(to) < 30.0:
			cam.target = cam.target.lerp(to, 1.0 - exp(-9.0 * delta))
		else:
			cam.target = to
		cam._place()
	_was = cam.target
	Keys.fixed = follows


## After each tick.
func heard() -> void:
	for e: Dictionary in w.events:
		match e.e:
			"paid":
				if e.ore >= 5.0:
					play.signs.pay(e.pos, roundf(e.ore), 0)
			"over":
				arm = {}
	if ResourceLoader.exists("res://view/stand/show.gd"):
		load("res://view/stand/show.gd").heard(play.board.fx, w)


## Circles on the ground: called by marks3d.gd while it lays its own. His aims are lines in his own light; filled red is danger from enemies.
func mark(on: Node) -> void:
	var h: RefCounted = m.it(w)
	for z: Dictionary in w.zones:
		if z.has("hero"):
			on._circle(z.pos, z.r, 0.12, Color(light, 0.8))
	if h == null or arm.is_empty():
		return
	var p: Vector2 = play.board.cam.pick(play.orders.mouse)
	var s: Dictionary = {}
	for q: Dictionary in m.skills(w):
		if q.k == arm.skill:
			s = q
	var to: Vector2 = h.pos + (p - h.pos).limit_length(s.range)
	match s.shape:
		"leap", "blink", "point", "lead":
			on._reach(h.pos, s.range)
			if s.shape == "leap":
				on._lane(h.pos, to, 0.4, light, 0.8)
			on._circle(to, s.r, 0.13, light)
			on._disc(to, 0.25, light)
		"cone":
			if s.arc >= 360.0:
				on._circle(h.pos, s.range + h.r, 0.13, light)
			else:
				_fan(on, h.pos, (p - h.pos).angle(), deg_to_rad(s.arc / 2.0), s.range + h.r)
		"line":
			on._lane(h.pos, h.pos + (p - h.pos).normalized() * s.range, s.wide / 2.0, light, 0.9)
		"unit":
			on._reach(h.pos, s.range + h.r)
			var prey: RefCounted = m.prey(w, h, p, s.range)
			if prey != null:
				on._circle(prey.pos, prey.r + 0.4, 0.13, light)
		_:
			on._circle(h.pos, s.r, 0.13, light)


func _fan(on: Node, p: Vector2, way: float, half: float, r: float) -> void:
	for i in 16:
		on._line(p + Vector2.from_angle(way - half + half * i / 8.0) * r, p + Vector2.from_angle(way - half + half * (i + 1) / 8.0) * r, 0.13, light)
	for s: float in [-half, half]:
		on._line(p, p + Vector2.from_angle(way + s) * r, 0.1, light)
