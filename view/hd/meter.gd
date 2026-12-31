extends Node
## What the art map costs: F5, or crowd=200 at once. seconds=30 prints it and quits, cost=1 prints what each part takes.

const Stress := preload("res://view/stress.gd")
const Quality := preload("res://view/quality3d.gd")
const FRAMES := 90 # a reading of cost=1 is the middle of so many

var scene: Node
var text := Label.new()
var _frames := PackedFloat32Array()
var _gpus := PackedFloat32Array()
var _age := 0.0
var _ends := INF
var _busy := false


func _init(s: Node) -> void:
	scene = s


func _ready() -> void:
	var on := false
	for a in OS.get_cmdline_user_args():
		on = on or a.begins_with("crowd=") or a == "cost=1"
		if a.begins_with("seconds="):
			_ends = float(a.substr(8))
	text.position = Vector2(12, 8)
	text.add_theme_font_size_override("font_size", 20)
	text.add_theme_color_override("font_outline_color", Color.BLACK)
	text.add_theme_constant_override("outline_size", 6)
	text.visible = false
	add_child(text)
	if on:
		_show()
	if "cost=1" in OS.get_cmdline_user_args():
		_busy = true
		_parts()


func _show() -> void:
	text.visible = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func says() -> String:
	var v := get_viewport().get_viewport_rid()
	var last := _frames.slice(maxi(0, _frames.size() - 120))
	var gpu := _gpus.slice(maxi(0, _gpus.size() - 120))
	var ms := maxf(0.01, Stress.part(last, 0.5))
	return "%s look   %d fps   frame %.1f ms, GPU %.1f ms\n%d draw calls, %d thousand triangles, %d MB of land textures\n%s\n%s\n%s" % ["smooth" if scene.Kit.smooth else "detailed", 1000.0 / ms, ms, Stress.part(gpu, 0.5), scene.load_draws(v), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, scene.Kit.bytes / 1048576,
		RenderingServer.get_video_adapter_name(), Quality.says(get_viewport()), Stress.tail(_frames, "the whole run")]


func _process(delta: float) -> void:
	if not text.visible:
		return
	_age += delta
	if _age < 2.0:
		return
	_frames.append(delta * 1000.0)
	_gpus.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	if _frames.size() % 30 == 1 and not _busy:
		text.text = says()
	if _age - 2.0 > _ends and not _busy:
		print(says())
		get_tree().quit()


func _read(most: int) -> float:
	var all := PackedFloat32Array()
	for i in most + 4:
		await get_tree().process_frame
		if i > 3:
			all.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	return Stress.part(all, 0.5)


## Takes one part away at a time.
func _parts() -> void:
	var env: Environment = scene.air.light.env
	var view := get_viewport()
	var frames := FRAMES
	for a in OS.get_cmdline_user_args():
		if a.begins_with("frames="):
			frames = int(a.substr(7))
	var ground: ShaderMaterial = scene.land.materials[0]
	var tests := {
		"shading in corners (SSAO)": [func() -> void: env.ssao_enabled = false, func() -> void: env.ssao_enabled = true, env.ssao_enabled],
		"glow": [func() -> void: env.glow_enabled = false, func() -> void: env.glow_enabled = true, env.glow_enabled],
		"shadow of the sun": [func() -> void: scene.air.light.sun.shadow_enabled = false, func() -> void: scene.air.light.sun.shadow_enabled = true, true],
		"normals of the ground": [func() -> void: ground.set_shader_parameter("fine", false), func() -> void: ground.set_shader_parameter("fine", true), true],
		"marks on the ground": [func() -> void: scene.builder.node.get_node("decals").visible = false, func() -> void: scene.builder.node.get_node("decals").visible = true, true],
		"all pieces": [func() -> void: scene.builder.node.visible = false, func() -> void: scene.builder.node.visible = true, true],
	}
	for name: String in scene.air.parts:
		var nodes: Array = scene.air.parts[name]
		tests[name] = [func() -> void: nodes.map(func(n: Node3D) -> void: n.visible = false), func() -> void: nodes.map(func(n: Node3D) -> void: n.visible = true), true]
	await get_tree().create_timer(1.0).timeout
	var full: float = await _read(frames)
	print("%s look, all of it: %.2f ms of GPU. %s, %s" % ["smooth" if scene.Kit.smooth else "detailed", full, RenderingServer.get_video_adapter_name(), Quality.says(view)])
	for name: String in tests:
		var t: Array = tests[name]
		if not t[2]:
			continue
		t[0].call()
		var less: float = await _read(frames)
		t[1].call()
		print("  %-28s %.2f ms" % [name, full - less])
	get_tree().quit()


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F5:
		if text.visible:
			text.visible = false
		else:
			_show()
