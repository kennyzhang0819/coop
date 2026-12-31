extends "res://view/board3d.gd"
## The showcase of the art styles: godot --path . res://scenes/demo.tscn. For whoever looks: docs/demo-guide.md.
## The same world and battle drawn by one look at a time (look.gd); the sandbox's controls and HUD work meanwhile.
## style=hd|pixel|plain map=foundry scene=battle one=humans two=beasts many=200 measure=1

const Stage := preload("res://view/demo/stage.gd")
const Roster := preload("res://view/demo/roster.gd")
const Eye := preload("res://view/demo/eye.gd")
const Panel_ := preload("res://view/demo/panel.gd")
const Meter := preload("res://view/demo/meter.gd")
const STYLES: Array[String] = ["hd", "pixel", "plain"]
const STYLE_NAMES := {"hd": "HD", "pixel": "Pixel", "plain": "Plain", "smooth": "Smooth"}
const NEW: Array[String] = ["foundry", "moor", "mesa"]
const OLD: Array[String] = ["trains", "nights", "bell"]
const SPEEDS: Array[float] = [0.25, 0.5, 1.0]

var style := "hd"
var stage := Stage.new()
var eye := Eye.new()
var panel: Panel_
var meter: Meter
var game_cam: Cam # the 3D looks share it
var looks := {} # name -> look.gd, those built on this map; null if it cannot be
var asked := "hd" # the style last asked for
var faults := {} # style -> why it is not as it should be here
var speed := 1.0
var frozen := false
var bare := false # no HUD, no panel
var placing := {} # {kind, owner}
var follow := true # the camera goes with the march

var _wait: Node
var _maps := {}
var _smooth := {}
var _was := 0
var _pinch := 1.0
var _followed := Vector2.INF
var _spans := {} # style -> [metres seen and place as asked, both as they came out], so that going there and back changes nothing


func _ready() -> void:
	name_of = ""
	game_cam = cam
	for a in OS.get_cmdline_user_args():
		var v := a.get_slice("=", 1)
		match a.get_slice("=", 0):
			"style":
				style = v if STYLE_NAMES.has(v) else style
			"scene":
				stage.scene = v if v in Stage.SCENES else stage.scene
			"one":
				stage.one = v if v in Roster.FACTIONS else stage.one
			"two":
				stage.two = v if v in Roster.FACTIONS else stage.two
			"many":
				stage.many = clampi(int(v), 2, 400)
	if name_of == "":
		name_of = maps()[0]
	panel = Panel_.new(self)
	add_child(panel)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	super()
	if "measure=1" in OS.get_cmdline_user_args():
		meter = Meter.new(self)
		add_child(meter)


## The new maps there are; the old ones stand in for those that are not there yet.
func maps() -> Array:
	var out: Array = []
	for i in NEW.size():
		out.append(NEW[i] if not Stage.cells(NEW[i]).is_empty() else OLD[i])
	if not Stage.cells("yard").is_empty(): # the first piece of HD land, small and the most finished
		out.append("yard")
	return out


## Smooth is the HD land painted anew, for today's models: only where there is such land.
func styles() -> Array:
	var hd: GDScript = load("res://view/demo/look_hd.gd")
	if not _smooth.has(name_of):
		_smooth[name_of] = hd != null and hd.can_instantiate() and hd.has_land(name_of, true)
	return STYLES + (["smooth"] if _smooth[name_of] else [])


# --- a map, a world, a style ---

func open(name: String) -> void:
	if name == "" or Stage.cells(name).is_empty():
		name = maps()[0]
	name_of = name
	_leave_eye()
	for l: Variant in looks.values():
		if l != null:
			l.wake(false) # hands back what it lent the play, such as its marks
			for n: Variant in [l.land, l.bodies, l.cam]:
				if is_instance_valid(n) and n != game_cam:
					n.queue_free()
	looks.clear()
	faults.clear()
	_spans.clear()
	units = null
	fx = null
	cam = game_cam
	if land != null and is_instance_valid(land) and not land.is_queued_for_deletion():
		land.queue_free()
	_maps[name] = Stage.cells(name)
	var before := _wait
	_wait = Loading.over(self, "%s, %s" % [name.capitalize(), STYLE_NAMES[style]], _maps[name], {})
	tell("Bases and armies", 0.02)
	world = stage.fresh(_maps[name])
	clock.take(world)
	_fog.clear()
	for i in 2:
		_fog.append(ImageTexture.create_from_image(_fog_image()))
	show_style(style)
	play.begin()
	show_scene()
	_wait.done()
	_wait = before


## Builds a look the first time it is asked for. One that fails is left out, and the plain one shown.
func look_of(name: String) -> RefCounted:
	if not looks.has(name):
		looks[name] = null
		faults[name] = "its script does not load"
		var script: GDScript = load("res://view/demo/look_%s.gd" % name)
		if script != null and script.can_instantiate():
			var l: RefCounted = script.new(self)
			var holder := Node3D.new()
			holder.name = name
			add_child(holder)
			holder.add_child(l.bodies)
			var wait := Loading.over(self, "%s, %s" % [name_of.capitalize(), STYLE_NAMES[name]], world.map, {})
			var before := _wait
			_wait = wait
			tell("Land", 0.05)
			var made: bool = l.build() == true
			faults[name] = "" if l.broken.is_empty() else "; ".join(l.broken)
			if not made and l.broken.is_empty():
				faults[name] = "it is not there on this map"
			if made:
				if l.land.get_parent() == null:
					holder.add_child(l.land)
				l.reset()
				_know(l)
				l.wake(false)
				looks[name] = l
			else:
				holder.queue_free()
			_wait = before
			wait.done()
	return looks[name]


## How far a look is with its map, for the loading picture.
func tell(what: String, share: float) -> void:
	if _wait != null:
		_wait.say(what, share)


## What is wrong with the style that shows, or that was asked for, to stand on the screen: ["bad" or "note", text] or nothing.
func fault() -> Array:
	var no_smooth := "" if "smooth" in styles() else "Smooth is not on this map"
	if asked == "smooth" and style != "smooth" and no_smooth != "":
		return ["note", "%s, so this is %s" % [no_smooth, STYLE_NAMES[style]]]
	if asked != style:
		return ["bad", "%s cannot be shown: %s" % [STYLE_NAMES[asked], faults.get(asked, "")]]
	if faults.get(style, "") != "":
		return ["bad", "%s is broken: %s" % [STYLE_NAMES[style], faults[style]]]
	if style != "plain" and now() != null and not now().missing.is_empty():
		return ["note", "Not made yet: " + ", ".join(now().missing)]
	return ["note", no_smooth] if no_smooth != "" else []


func now() -> RefCounted:
	return looks.get(style)


## The size of the map and the fog, for its shaders.
func _know(l: RefCounted) -> void:
	for m: ShaderMaterial in l.materials:
		m.set_shader_parameter("land", Vector2(l.ground.size))
		m.set_shader_parameter("void_col", l.shade)


func show_style(name: String) -> void:
	var was: RefCounted = now() if units != null else null
	var at := cam.target
	var level := cam.height
	var s := 0.0
	if was != null:
		s = was.span()
		if _spans.has(style):
			var o: Array = _spans[style]
			s = o[0] if absf(o[2] - s) < 0.05 else s
			at = o[1] if o[3].distance_to(at) < 0.05 else at
	var l := look_of(name)
	if l == null:
		if name != "plain":
			show_style("plain")
			asked = name
		return
	for o: Variant in looks.values(): # the one that shows is woken last: some share their land
		if o != null and o != l:
			o.wake(false)
	style = name
	asked = name
	l.reset()
	_know(l)
	l.wake(true)
	ground = l.ground
	units = l.units
	fx = l.fx
	land = l.land
	fogged.assign(l.materials)
	_set_fog()
	if eye.on:
		l.eye(eye)
	else:
		l.eye_off()
	cam = l.cam
	if s > 0.0 and not eye.on:
		l.set_span(s, stage.scene == "parade" and s > 16.0)
		cam.height = level
		cam.target = at
		cam._place()
		_spans[name] = [s, at, l.span(), cam.target]
	_hands()
	if play.world != null:
		play.marks.begin()
	l.show_all(world, clock.part(), reveal, 0.0)


## Only the camera that shows listens, and all of them move by our clock, not the slowed one.
func _hands() -> void:
	for l: Variant in looks.values():
		if l != null:
			l.cam.set_process(false)
			l.cam.set_process_unhandled_input(false)
	cam.set_process(false)
	cam.set_process_unhandled_input(not eye.on)


## The same scene from its start.
func restart() -> void:
	if stage.scene == "none":
		stage.scene = "battle"
	world = stage.fresh(_maps[name_of])
	clock.take(world)
	show_style(style)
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
	view_at(v[0], v[1], stage.scene == "parade")
	follow = true
	_followed = Vector2.INF
	play.select.put([stage.hall()] if stage.scene == "base" else [])


func view_at(p: Vector2, metres: float, whole := false) -> void:
	now().set_span(metres, whole)
	var s: float = now().span()
	# to the left the panel hides some, below the console
	cam.look_at_place(p + Vector2(-0.17 * s if panel.visible_now() else 0.0, 0.19 * s if play.hud.visible else 0.0))
	_spans[style] = [metres, cam.target, now().span(), cam.target]


# --- time and camera ---

func set_speed(s: float) -> void:
	speed = s
	frozen = false


func bars_wanted() -> bool:
	return Input.is_key_pressed(KEY_ALT)


func free_eye(on: bool) -> void:
	if on == eye.on:
		return
	if on:
		eye.start(cam, now().span())
		now().eye(eye)
	else:
		eye.on = false
		now().eye_off()
	_change_eye()


func tour() -> void:
	if eye.on and not eye.tour.is_empty():
		_leave_eye()
		return
	_leave_eye()
	eye.fly(stage.sights(), cam, now().span())
	now().eye(eye)
	_change_eye()


func _leave_eye() -> void:
	eye.tour = []
	if eye.on:
		free_eye(false)


func _change_eye() -> void:
	var at := eye.target
	cam = now().cam
	if not eye.on:
		cam.height = eye.height
		cam.look_at_place(at)
		cam.set_process(false)
	_hands()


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
	var path := "%s/%s-%s-%s-%s.png" % [dir, name_of, stage.scene, style, Time.get_datetime_string_from_system().replace(":", "").replace("T", "-")]
	var img := get_viewport().get_texture().get_image()
	if img == null or img.save_png(path) != OK:
		panel.say("The picture could not be saved")
		return ""
	panel.say("Saved " + path)
	return path


func clear() -> void:
	for id: int in stage.clear():
		now().forget(id)
	play.select.put([])


func _heard() -> void:
	var l := now()
	if l != null and units != null:
		l.heard(world)
	play.heard()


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
			now().eye(eye)
		else: # the tour is over
			now().eye_off()
			_change_eye()
	else:
		_follow(real)
		cam._process(real)
	now().show_all(world, clock.part(), reveal, delta)
	panel.note(real)


func _follow(real: float) -> void:
	if stage.scene != "march" or not follow or stage.column.is_empty():
		return
	if _followed != Vector2.INF and cam.target.distance_to(_followed) > 0.01:
		follow = false # somebody took the camera
		return
	var to := stage._middle(stage.column) + Vector2(0, 0.19 * now().span())
	cam.target = cam.target.lerp(to, 1.0 - exp(-3.0 * real))
	cam._place()
	_followed = cam.target


func debug_key(code: int) -> void:
	if code == KEY_F4:
		super(code)
	elif code <= KEY_F3:
		open(maps()[code - KEY_F1])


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
			_zoom_by(1.0 + e.delta.y * 0.04)
	elif e is InputEventMagnifyGesture:
		if eye.on:
			eye.zoom(1.0 / maxf(0.1, e.factor))
		else:
			_zoom_by(1.0 / maxf(0.1, e.factor))


## Sprites only come in whole sizes, so there a gesture adds up to the next one.
func _zoom_by(k: float) -> void:
	if style != "pixel":
		cam.want = clampf(cam.want * k, cam.NEAR, cam.FURTHEST)
		return
	_pinch *= k
	if absf(log(_pinch)) > 0.3:
		cam.set_zoom(clampf(roundf(cam.zoom) + (1.0 if _pinch < 1.0 else -1.0), 1.0, 6.0))
		_pinch = 1.0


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
		KEY_F5, KEY_F6, KEY_F7:
			if not again: show_style(STYLES[e.keycode - KEY_F5])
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
		KEY_QUOTELEFT:
			if not again: show_style(styles()[(styles().find(style) + 1) % styles().size()])
			return true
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
