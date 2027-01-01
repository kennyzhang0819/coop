extends "res://view/board3d.gd"
## The showcase: godot --path . res://scenes/demo.tscn. For whoever looks: docs/demo-guide.md.
## Scenes put up on the large maps, to look at units, land and effects; the game's controls and HUD work meanwhile.
## map=moor scene=battle one=humans two=beasts many=200 measure=1

const Stage := preload("res://view/demo/stage.gd")
const Roster := preload("res://view/demo/roster.gd")
const Eye := preload("res://view/demo/eye.gd")
const EyeCam := preload("res://view/demo/eye_cam.gd")
const Panel_ := preload("res://view/demo/panel.gd")
const Meter := preload("res://view/demo/meter.gd")
const SHOWN: Array[String] = ["moor", "foundry", "mesa"]
const FIRST := {"moor": "The north bridge"} # where the battle of a map opens: what is painted best
const SPEEDS: Array[float] = [0.25, 0.5, 1.0]

var stage := Stage.new()
var eye := Eye.new()
var panel: Panel_
var meter: Meter
var speed := 1.0
var frozen := false
var bare := false # no HUD, no panel
var placing := {} # {kind, owner}
var follow := true # the camera goes with the march

var _game: Cam
var _eye_cam := EyeCam.new()
var _maps := {}
var _was := 0
var _followed := Vector2.INF


func _ready() -> void:
	name_of = SHOWN[0]
	_game = cam
	for a in OS.get_cmdline_user_args():
		var v := a.get_slice("=", 1)
		match a.get_slice("=", 0):
			"scene":
				stage.scene = v if v in Stage.SCENES else stage.scene
			"one":
				stage.one = v if v in Roster.FACTIONS else stage.one
			"two":
				stage.two = v if v in Roster.FACTIONS else stage.two
			"many":
				stage.many = clampi(int(v), 2, 400)
	add_child(_eye_cam)
	_eye_cam.set_process(false)
	_eye_cam.set_process_unhandled_input(false)
	panel = Panel_.new(self)
	add_child(panel)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	super()
	_game.set_process(false)
	_game.current = true
	if "measure=1" in OS.get_cmdline_user_args():
		meter = Meter.new(self)
		add_child(meter)


func open(name: String) -> void:
	name_of = name if name in SHOWN else SHOWN[0]
	_leave_eye()
	_maps[name_of] = Stage.cells(name_of)
	stage.place = FIRST.get(name_of, Stage.OPEN)
	var wait := Loading.over(self, Looks.ALL[name_of].get("title", name_of.capitalize()), _maps[name_of], {})
	wait.say("Bases and armies", 0.02)
	world = stage.fresh(_maps[name_of])
	clock.take(world)
	dress()
	_eye_cam.ground = ground
	var arts := {}
	for k: String in Roster.everybody():
		arts[world.Defs.UNITS[k].art] = true
	Units.warm(arts.keys(), func(what: String, part: float) -> void: wait.say(what, 0.85 + 0.12 * part))
	play.begin()
	show_scene()
	wait.done()


## What is wrong here, to stand on the screen.
func fault() -> String:
	if dresser != null and not dresser.builder.missing.is_empty():
		return "%d pieces of the land are missing" % dresser.builder.missing.size()
	return ""


## The same scene from its start.
func restart() -> void:
	if stage.scene == "none":
		stage.scene = "battle"
	world = stage.fresh(_maps[name_of])
	clock.take(world)
	people()
	var at := cam.target
	play.begin()
	if not eye.on:
		cam.look_at_place(at)


func set_scene(s: String) -> void:
	stage.scene = s
	_leave_eye()
	restart()
	show_scene()


func show_scene() -> void:
	_console()
	var v := stage.view()
	view_at(v[0], v[1])
	follow = true
	_followed = Vector2.INF
	play.select.put([stage.hall()] if stage.scene == "base" else [])


## The metres from the bottom of the picture to its top, at the place looked at.
func span() -> float:
	return 2.0 * cam.dist * tan(deg_to_rad(cam.fov / 2.0))


func view_at(p: Vector2, metres: float) -> void:
	cam.want = clampf(metres / (2.0 * tan(deg_to_rad(cam.LENS / 2.0))), cam.NEAR, cam.FURTHEST)
	cam.dist = cam.want
	var s := span()
	# to the left the panel hides some, below the console
	cam.look_at_place(p + Vector2(-0.17 * s if panel.visible_now() else 0.0, 0.19 * s if play.hud.visible else 0.0))


# --- time and camera ---

func set_speed(s: float) -> void:
	speed = s
	frozen = false


func free_eye(on: bool) -> void:
	if on == eye.on:
		return
	if on:
		eye.start(cam, span())
	else:
		eye.on = false
	_change_eye()


func tour() -> void:
	if eye.on and not eye.tour.is_empty():
		_leave_eye()
		return
	_leave_eye()
	eye.fly(stage.sights(), cam, span())
	_change_eye()


func _leave_eye() -> void:
	eye.tour = []
	if eye.on:
		free_eye(false)


## The game's camera or the free one. Both move by our clock, not the slowed one.
func _change_eye() -> void:
	if eye.on:
		_eye_cam.take(eye)
		cam = _eye_cam
	else:
		cam = _game
		cam.height = eye.height
		cam.look_at_place(eye.target)
	cam.current = true
	fx.cam = cam
	_game.set_process(false)
	_game.set_process_unhandled_input(not eye.on)


## On parade there is nothing to command, so the console makes room.
func _console() -> void:
	play.hud.visible = not bare and not stage.scene in ["parade", "range"] and meter == null
	play.marks.visible = play.hud.visible


func set_bare(on: bool) -> void:
	bare = on
	_console()
	placing = {}
	panel.shown(not on)


func picture() -> String:
	var dir := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES)
	dir = (dir if dir != "" and DirAccess.dir_exists_absolute(dir) else OS.get_user_data_dir()) + "/coop-demo"
	DirAccess.make_dir_recursive_absolute(dir)
	var path := "%s/%s-%s-%s.png" % [dir, name_of, stage.scene, Time.get_datetime_string_from_system().replace(":", "").replace("T", "-")]
	var img := get_viewport().get_texture().get_image()
	if img == null or img.save_png(path) != OK:
		panel.say("The picture could not be saved")
		return ""
	panel.say("Saved " + path)
	return path


func clear() -> void:
	for id: int in stage.clear():
		units.left[id] = true
	play.select.put([])


func _process(_delta: float) -> void:
	var t := Time.get_ticks_usec()
	var real := clampf((t - _was) / 1e6, 0.0, 0.1) if _was > 0 else 0.0
	_was = t
	var still: bool = frozen or play.paused
	Engine.time_scale = 0.0 if still else speed
	var delta := 0.0 if still else real * speed
	clock.advance(delta, still)
	if not still:
		stage.step(play.select.has)
	if world.tick / 6 != _fog_tick / 6:
		look_now()
	if eye.on:
		eye.step(real, ground)
		if eye.on:
			_eye_cam.take(eye)
		else: # the tour is over
			_change_eye()
	else:
		_follow(real)
		cam._process(real)
	show_all(clock.part(), delta)
	panel.note(real)


func _follow(real: float) -> void:
	if stage.scene != "march" or not follow or stage.column.is_empty():
		return
	if _followed != Vector2.INF and cam.target.distance_to(_followed) > 0.01:
		follow = false # somebody took the camera
		return
	var to := stage._middle(stage.column) + Vector2(0, 0.19 * span())
	cam.target = cam.target.lerp(to, 1.0 - exp(-3.0 * real))
	cam._place()
	_followed = cam.target


func debug_key(code: int) -> void:
	if code == KEY_F4:
		super(code)
	elif code <= KEY_F3:
		open(SHOWN[code - KEY_F1])


## Before anybody else: the demo's own keys, the panel, what is placed, the free camera.
func _input(e: InputEvent) -> void:
	if play.menu_open() or meter != null:
		return
	if e is InputEventKey:
		if e.pressed and _key(e):
			get_viewport().set_input_as_handled()
	elif e is InputEventMouseButton or e is InputEventMouseMotion:
		if _mouse(e):
			get_viewport().set_input_as_handled()
	elif e is InputEventPanGesture: # two fingers on a trackpad
		if eye.on:
			eye.turn(e.delta * 12.0)
		else:
			cam.want = clampf(cam.want * (1.0 + e.delta.y * 0.04), cam.NEAR, cam.FURTHEST)
	elif e is InputEventMagnifyGesture:
		if eye.on:
			eye.zoom(1.0 / maxf(0.1, e.factor))
		else:
			cam.want = clampf(cam.want / maxf(0.1, e.factor), cam.NEAR, cam.FURTHEST)


func _key(e: InputEventKey) -> bool:
	if e.ctrl_pressed or e.meta_pressed or e.alt_pressed:
		return false
	var again := e.echo
	match e.keycode:
		KEY_F3:
			if not again: tour()
			return true
		KEY_F4:
			if not again: restart()
			return true
		KEY_F8:
			if not again: free_eye(not eye.on)
			return true
		KEY_F9:
			if not again: set_bare(not bare)
			return true
		KEY_F12:
			if not again: picture()
			return true
		KEY_ESCAPE:
			if not placing.is_empty():
				placing = {}
				return true
			if eye.on:
				_leave_eye()
				return true
			if bare:
				set_bare(false)
				return true
	match e.physical_keycode:
		KEY_COMMA, KEY_PERIOD:
			if not again: set_speed(SPEEDS[clampi(SPEEDS.find(speed) + (1 if e.physical_keycode == KEY_PERIOD else -1), 0, 2)])
			return true
		KEY_SLASH:
			if not again: frozen = not frozen
			return true
	if eye.on: # the free camera flies with letters
		if not eye.tour.is_empty() and not again:
			eye.tour = []
			eye.name_now = ""
		return not e.keycode in [KEY_F10, KEY_F11]
	return false


func _mouse(e: InputEventMouse) -> bool:
	if e is InputEventMouseMotion:
		panel.mouse = e.position
		if eye.on and e.button_mask != 0 and panel.held == "":
			eye.turn(e.relative)
		return eye.on
	if panel.visible_now() and (panel.box.has_point(e.position) or panel.held != ""):
		if e.button_index == MOUSE_BUTTON_LEFT:
			panel.press(e.position, e.pressed)
		return true
	if eye.on:
		if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			eye.zoom(0.9 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.11)
		if e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			eye.tour = []
			eye.name_now = ""
		return true
	if not placing.is_empty() and not play.hud.solid(e.position):
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				stage.put(placing.kind, placing.owner, cam.pick(e.position))
			return true
		elif e.button_index == MOUSE_BUTTON_RIGHT:
			if e.pressed:
				placing = {}
			return true
	return false
