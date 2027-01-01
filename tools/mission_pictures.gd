extends SceneTree
## The pictures on the missions' cards, art/hud/missions/<id>.webp, staged with the game's own maps and models:
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/mission_pictures.gd -- pack=0 map=<its map> <id>
## [out=<png or webp>] [cam=x,height,y,to x,height,y,fov] [many=2]. One a run, since a board has one map. The maps: freight foundry, long_night moor, old_bell and sandbox mesa.

const SIZE := Vector2i(960, 540)
const SKY := """shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled;
uniform vec3 top : source_color; uniform vec3 mid : source_color; uniform vec3 low : source_color; uniform vec3 cloud : source_color; uniform vec3 disc : source_color;
uniform vec3 where = vec3(0.7, 0.75, 0.0); // the moon or the sun: place, and how large
float luck(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float soft(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(luck(i), luck(i + vec2(1, 0)), f.x), mix(luck(i + vec2(0, 1)), luck(i + vec2(1, 1)), f.x), f.y); }
float many(vec2 p) { return soft(p) * 0.55 + soft(p * 2.1 + 7.0) * 0.28 + soft(p * 4.3 + 3.0) * 0.17; }
void fragment() {
	vec2 p = vec2(UV.x, 1.0 - UV.y);
	vec3 c = mix(low, mid, smoothstep(0.0, 0.38, p.y));
	c = mix(c, top, smoothstep(0.30, 1.0, p.y));
	vec2 q = (p - where.xy) * vec2(1.78, 1.0);
	float d = length(q);
	c += disc * 0.42 * exp(-d * 2.6);
	float band = many(vec2(p.x * 7.0, p.y * 15.0 + many(p * 9.0) * 1.6));
	float k = smoothstep(0.50, 0.56, band) * 0.55 + smoothstep(0.62, 0.66, band) * 0.45; // two clean tones, as by a brush
	c = mix(c, cloud + disc * 0.30 * exp(-d * 2.6), k * smoothstep(0.02, 0.25, p.y) * 0.85);
	float body = smoothstep(where.z, where.z * 0.94, d) * (1.0 - 0.75 * k);
	c = mix(c, disc * (1.0 - 0.16 * smoothstep(0.45, 0.6, soft(q * 40.0))), body);
	ALBEDO = c;
}"""

const SMOKE := """shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled, depth_draw_never;
uniform vec3 lit : source_color; uniform vec3 dark : source_color; uniform float seed = 0.0; uniform float much = 0.8; uniform vec2 way = vec2(-0.5, 0.8); uniform float foot = 0.0;
float luck(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float soft(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(luck(i), luck(i + vec2(1, 0)), f.x), mix(luck(i + vec2(0, 1)), luck(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = (UV - 0.5) * vec2(2.0, -2.0);
	float n = soft(p * 3.1 + seed) * 0.6 + soft(p * 6.7 + seed * 2.0) * 0.4;
	float r = length(p) + (n - 0.5) * 0.55;
	float side = dot(normalize(p + vec2(0.001)), normalize(way)) * length(p) + (n - 0.5) * 0.9;
	ALBEDO = mix(dark, lit, smoothstep(0.10, 0.18, side) * 0.55 + smoothstep(0.38, 0.46, side) * 0.45);
	ALPHA = smoothstep(0.72, 0.66, r) * much * mix(1.0, smoothstep(-0.34, 0.10, p.y), foot);
}"""

var board: Node
var camera := Camera3D.new()
var said := {"out": "", "cam": "", "many": "2"}


func _init() -> void:
	RenderingServer.render_loop_enabled = false # only what is saved is drawn
	var id := ""
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			id = a
	load("res://view/units3d.gd").thrifty = false # who stands outside the game's own picture is drawn too
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	RenderingServer.global_shader_parameter_set("paint_how", Vector4(0.16, 0.02, 0.5, 0.0))
	board.add_child(camera)
	if not has_method("_" + id):
		printerr("FAIL no mission ", id)
		quit(1)
		return
	await call("_" + id)
	quit()


## The great bell between its two keepers at evening; from three canyons comes what wants to silence it, and few stand before it.
func _old_bell() -> void:
	await _empty(Vector2(94, 110), 60.0)
	board.world.spawn("old_bell", 0, Vector2(94, 121))
	_crowd([[70, 100, 84, 114], [105, 99, 116, 112], [76, 96, 88, 110], [68, 108, 84, 120], [106, 108, 118, 120]], 120, Vector2(94, 121), 5)
	for q: Array in [["thornblade", 88.4, 123.4, 200], ["archer", 100.0, 124.0, -20], ["ironbark", 101.6, 120.6, -30], ["wolf", 86.6, 121.0, 190], ["howitzer", 99.0, 126.2, -40], ["quillback", 88.6, 126.0, 210]]:
		_stand(q, 0)
	for q: Array in [["hulk", 86.0, 115.4, 50], ["runner", 88.4, 117.2, 60], ["shambler", 89.6, 115.2, 60], ["brute", 83.6, 118.0, 30], ["shambler", 91.2, 112.8, 80], ["ghoul", 86.4, 118.8, 20], ["brute", 101.2, 114.6, 130], ["shambler", 99.2, 115.4, 120], ["runner", 100.4, 117.0, 130], ["shambler", 103.0, 116.6, 150], ["hulk", 104.6, 113.4, 130], ["slinger", 98.0, 113.0, 110]]:
		_stand(q)
	await _still(50)
	_light(Vector3(-0.80, 0.34, 0.10), Vector3(1.30, 0.92, 0.58), Vector3(0.33, 0.235, 0.325))
	_air(Color("c98a58"), 0.0030, 1.10)
	_sky({"top": "5a4560", "mid": "cf7f55", "low": "ffcf86", "cloud": "8f5258", "disc": "fff0c0", "where": Vector3(0.33, 0.52, 0.125)})
	for k in 7:
		_puff(Vector3([70, 77, 84, 107, 114, 121, 64][k], 2.2, [100, 97, 99, 100, 98, 102, 106][k]), 7.5, Color("dca06a"), Color("a06c50"), 0.55, k * 5.1, 1.0)
	_lamp(Vector3(94, 1.6, 126.5), Color("ffb060"), 1.2, 8.0)
	_clip("old_bell", "ring", 0.55)
	for k in 3:
		_ring(Vector3(94, 1.75, 121), 2.4 + 2.3 * k, Color("ffe2a0"), 0.70 - 0.18 * k)
	await _shoot([96.6, 0.9, 129.8, 93.3, 3.6, 118.0, 46.0])


## The last lit house, a handful with a lantern, and all round in the dark what looks back at them.
func _long_night() -> void:
	var at := Vector2(102, 112)
	await _empty(at, 60.0)
	_crowd([[106, 117, 124, 130], [112, 110, 126, 122], [104, 120, 116, 134], [116, 122, 132, 136]], 110, at, 9)
	_house("archer_range", 99.4, 119.0)
	_house("safehouse", 119.5, 135.5)
	for q: Array in [["archer", 101.2, 112.2, 62], ["sapper", 103.3, 112.0, 60], ["howitzer", 105.6, 109.6, 48], ["archer", 99.9, 113.6, 62], ["mechanic", 103.6, 109.4, 50]]:
		_stand(q, 0)
	for q: Array in [["runner", 106.0, 107.0, 165], ["shambler", 108.4, 109.6, 165], ["brute", 111.4, 110.8, 175]]:
		_stand(q)
	await _still(50)
	_light(Vector3(-0.45, 0.40, 0.70), Vector3(0.50, 0.42, 0.48), Vector3(0.175, 0.14, 0.20))
	_air(Color("2c1f2e"), 0.011, 1.55)
	_sky({"top": "120e18", "mid": "3a2038", "low": "b9552f", "cloud": "4a263a", "disc": "ffb070", "where": Vector3(0.72, 0.02, 0.02)})
	_lamp(Vector3(102.2, 2.3, 111.2), Color("ffb65c"), 4.5, 9.0)
	_lamp(Vector3(100.2, 1.8, 114.9), Color("ffa850"), 4.0, 7.0)
	for k in 2:
		_window(Vector3(99.2 - 0.62 * k, 0.88, 117.0), Vector2(0.42, 0.56))
	_lamp(Vector3(119.5, 3.0, 134.0), Color("ff7a30"), 9.0, 14.0)
	for i in 8:
		_puff(Vector3(119.5 - 0.35 * i - 0.05 * i * i, 3.2 + 1.2 * i, 136.0), 3.0 + 0.75 * i, Color("ff9a4a").lerp(Color("5a3a40"), minf(1.0, i * 0.22)), Color("b0401c").lerp(Color("24181f"), minf(1.0, i * 0.3)), 0.95 - 0.06 * i, i * 2.9)
	await _shoot([99.4, 1.8, 104.4, 107.2, 2.7, 117.0, 46.0])


## Somewhere to try things out: a camp in the morning, tools and logs about, the hall still in its scaffold, and nobody in a hurry.
func _sandbox() -> void:
	var at := Vector2(88, 27)
	await _empty(at, 60.0)
	_house("citadel", at.x + 2.8, at.y + 9.0)
	for q: Array in [["mechanic", at.x + 2.4, at.y + 4.9, 75], ["mechanic", at.x - 0.2, at.y + 5.6, 40], ["archer", at.x + 1.9, at.y + 0.5, 195], ["moor_bull", at.x - 7.0, at.y + 9.5, 20], ["autogun", at.x + 7.4, at.y + 5.0, 130]]:
		_stand(q, 0)
	for q: Array in [["painted_props_mesa/things/tent", -4.9, 4.6, 25, 1.15], ["painted/props/campfire", 0.0, 0.0, 0, 1.25], ["painted/lit/wick", 0.0, 0.0, 0, 1.4, 0.15], ["painted/props/bench", -1.9, -0.2, 80, 1.15], ["painted/props/workbench", -1.2, 3.2, 10, 0.95],
		["painted/props/logs", 6.2, 3.6, 20, 1.1], ["painted/props/wheel_lies", 3.3, 1.9, 0, 1.2], ["painted/props/stump", 4.0, 0.2, 0, 1.1], ["painted/props/crates", -5.6, 0.6, -15, 1.2], ["painted/props/sacks", -3.6, -0.7, 0, 1.1], ["painted_props_mesa/things/jars", 6.9, 1.2, 0, 1.0]]:
		_piece(q[0], at + Vector2(q[1], q[2]), q[3], q[4], q[5] if q.size() > 5 else 0.0)
	await _still(50)
	_light(Vector3(-0.75, 0.50, -0.45), Vector3(1.55, 1.30, 0.98), Vector3(0.62, 0.50, 0.52))
	_air(Color("ecd0a6"), 0.003, 1.10)
	_sky({"top": "7f928f", "mid": "cdc7a2", "low": "ffe0a6", "cloud": "f6e6c8", "disc": "fff2cc", "where": Vector3(0.20, 0.62, 0.05)})
	_lamp(Vector3(at.x, 0.7, at.y), Color("ffa04a"), 1.6, 4.0)
	for i in 8:
		_puff(Vector3(at.x - 0.10 * i - 0.02 * i * i, 1.3 + 0.42 * i, at.y), 0.30 + 0.13 * i, Color("fff0d8"), Color("cdbca6"), 0.40 - 0.045 * i, i * 3.1)
	await _shoot([at.x + 1.6, 1.9, at.y - 7.2, at.x + 1.0, 2.0, at.y + 4.0, 46.0])


## A piece of the land's kits, which a map has not got there itself.
func _piece(name: String, at: Vector2, turn: float, size: float, up := 0.0) -> void:
	var n := Node3D.new()
	board.add_child(n)
	board.dresser._piece(n, name, Transform3D(Basis(Vector3.UP, deg_to_rad(turn)).scaled(Vector3.ONE * size), Vector3(at.x, board.ground.height_at(at) + up, at.y)))


func _house(kind: String, x: float, y: float, built := 1.0) -> void:
	var h: RefCounted = board.world.spawn(kind, 0, Vector2(x, y))
	if h != null:
		h.built = built


## Many of the Blight in boxes of the map, each looking toward a place; free cells only.
func _crowd(boxes: Array, many: int, to: Vector2, seed: int) -> void:
	var luck := RandomNumberGenerator.new()
	luck.seed = seed
	for i in many:
		var b: Array = boxes[i % boxes.size()]
		var p := Vector2(luck.randf_range(b[0], b[2]), luck.randf_range(b[1], b[3]))
		if board.ground.cell(floori(p.x), floori(p.y)) == 0:
			continue
		var kind: String = ["shambler", "shambler", "runner", "shambler", "slinger", "brute", "shambler", "ghoul", "runner", "bloater", "shambler", "hulk"][i % 12]
		_stand([kind, p.x, p.y, rad_to_deg((to - p).angle()) + luck.randf_range(-18, 18)])


## One of a kind at a moment of a clip, in seconds.
func _clip(art: String, clip: String, t: float) -> void:
	for u: RefCounted in board.world.units:
		if u.kind != art:
			continue
		var o: Dictionary = board.units.by_id.get(u.id, {})
		if o.get("play") != null and o.play.has_animation(clip):
			o.play.play(clip, 0.0)
			o.play.seek(t, true)
		else:
			printerr("FAIL no clip ", clip)


## A lit window on a wall that looks toward -y.
func _window(at: Vector3, size: Vector2) -> void:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type spatial; render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled; void fragment() { vec2 p = abs(UV - 0.5) * 2.0; float bar = max(step(p.x, 0.09), step(abs(p.y - 0.1), 0.07)); float rim = step(0.84, max(p.x, p.y)); ALBEDO = mix(mix(vec3(1.25, 0.62, 0.17), vec3(1.0, 0.36, 0.07), UV.y), vec3(0.10, 0.045, 0.03), max(bar, rim)); }"
	var mesh := QuadMesh.new()
	mesh.size = size
	mesh.material = m
	var i := MeshInstance3D.new()
	i.mesh = mesh
	board.add_child(i)
	i.position = Vector3(at.x, at.y + board.ground.height_at(Vector2(at.x, at.z)), at.z)


## A ring of light round a place, as sound goes out.
func _ring(at: Vector3, r: float, color: Color, much: float) -> void:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type spatial; render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled, depth_draw_never, blend_add; uniform vec3 c : source_color; uniform float much; void fragment() { float d = length(UV - 0.5) * 2.0; ALBEDO = c; ALPHA = (smoothstep(0.955, 0.965, d) * smoothstep(0.985, 0.975, d) + 0.10 * smoothstep(0.80, 0.96, d) * step(d, 0.965)) * much; }"
	m.set_shader_parameter("c", color)
	m.set_shader_parameter("much", much)
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(r, r) * 2.0
	mesh.material = m
	var i := MeshInstance3D.new()
	i.mesh = mesh
	board.add_child(i)
	i.position = Vector3(at.x, at.y + board.ground.height_at(Vector2(at.x, at.z)), at.z)


## Their clips run, the game does not.
func _still(n: int) -> void:
	var w: RefCounted = board.world
	for i in n:
		board.units.show_all(w, 1.0, true, 0.05)
		for o: Dictionary in board.units.by_id.values():
			if o.get("play") != null:
				o.play.advance(0.05)


func _empty(at: Vector2, far: float) -> void:
	for u: RefCounted in board.world.units.duplicate():
		if u.pos.distance_to(at) < far:
			board.world.gone(u)
	await _steps(2)


## A train of the Blight comes out of its tunnel into the yard, the furnaces behind it, one archer with a lantern at the switch.
func _freight() -> void:
	var w: RefCounted = board.world
	for u: RefCounted in w.units.duplicate():
		if u.pos.distance_to(Vector2(168, 78)) < 40.0:
			w.gone(u)
	for q: Array in [["shambler", 156.0, 74.6, 190], ["shambler", 159.0, 73.6, 170], ["runner", 153.6, 73.4, 200], ["shambler", 160.5, 82.6, 175], ["brute", 164.0, 84.0, 185], ["shambler", 162.5, 81.6, 180]]:
		_stand(q)
	_stand(["archer", 150.6, 78.6, 8], 0)
	await _steps(70)
	var x := 161.0
	for i in 4:
		var t: RefCounted = w.spawn("tank_train" if i == 0 else "train_car", 2, Vector2(160, 84))
		t.pos = Vector2(x + [0.0, 5.3, 10.2, 15.1][i], 78.5)
		t.was = t.pos
		t.face = PI
	await _steps(3)
	_light(Vector3(0.80, 0.52, -0.16), Vector3(0.80, 0.74, 0.64), Vector3(0.20, 0.17, 0.215))
	_air(Color("2a2226"), 0.010, 1.35)
	_sky({"top": "17121d", "mid": "33202f", "low": "a85c34", "cloud": "5a343c", "disc": "f0d8a8", "where": Vector3(0.66, 0.70, 0.135)})
	_lamp(Vector3(155.4, 4.2, 78.5), Color("c48cff"), 2.6, 7.0)
	_lamp(Vector3(150.2, 1.6, 82.6), Color("ffa04a"), 2.2, 6.0)
	var top := Vector3(161.2, 4.3, 78.3)
	for i in 12: # its smoke goes back over the cars, and grows
		_puff(top + Vector3(0.5 * i, 0.52 * i, -0.30 * i - 0.075 * i * i), 1.0 + 0.27 * i, Color("7f5f5e"), Color("2f232c"), 0.95 - 0.065 * i, i * 3.7)
	await _shoot([145.6, 1.10, 82.4, 158.0, 3.0, 77.6, 40.0])


func _puff(at: Vector3, size: float, lit: Color, dark: Color, much: float, seed: float, foot := 0.0) -> void:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = SMOKE
	for q: Array in [["lit", lit], ["dark", dark], ["much", much], ["seed", seed], ["foot", foot]]:
		m.set_shader_parameter(q[0], q[1])
	var mesh := QuadMesh.new()
	mesh.size = Vector2(size, size) * 1.8
	mesh.material = m
	var i := MeshInstance3D.new()
	i.mesh = mesh
	board.add_child(i)
	i.position = Vector3(at.x, at.y + board.ground.height_at(Vector2(at.x, at.z)), at.z)
	_faces.append(i)


var _faces: Array[MeshInstance3D] = []


func _stand(q: Array, owner := 2) -> RefCounted:
	var u: RefCounted = board.world.spawn(q[0], owner, Vector2(q[1], q[2]))
	u.pos = Vector2(q[1], q[2])
	u.was = u.pos
	u.face = deg_to_rad(q[3])
	u.orders = [{"t": "hold"}]
	return u


func _steps(n: int) -> void:
	var w: RefCounted = board.world
	for i in n:
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		for o: Dictionary in board.units.by_id.values():
			if o.get("play") != null:
				o.play.advance(0.05)


## way: to the light; lit, shade: what colours are multiplied with.
func _light(way: Vector3, lit: Vector3, shade: Vector3) -> void:
	var sun: DirectionalLight3D = null
	for l: Node in board.find_children("*", "DirectionalLight3D", true, false):
		if sun == null:
			sun = l
		else:
			(l as DirectionalLight3D).visible = false
	sun.look_at_from_position(way, Vector3.ZERO)
	sun.directional_shadow_max_distance = 70.0
	RenderingServer.global_shader_parameter_set("paint_sun", way.normalized())
	RenderingServer.global_shader_parameter_set("paint_lit", lit)
	RenderingServer.global_shader_parameter_set("paint_shade", shade)


func _air(fog: Color, thick: float, exposure: float) -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = fog
	e.fog_enabled = true
	e.fog_light_color = fog
	e.fog_light_energy = 1.0
	e.fog_density = thick
	e.fog_sky_affect = 0.0
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_exposure = exposure
	e.tonemap_white = 1.6
	e.glow_enabled = true
	e.glow_intensity = 0.7
	e.glow_bloom = 0.04
	e.glow_hdr_threshold = 0.95
	camera.environment = e


func _lamp(at: Vector3, color: Color, power: float, far: float) -> void:
	var o := OmniLight3D.new()
	o.light_color = color
	o.light_energy = power
	o.omni_range = far
	board.add_child(o)
	o.position = Vector3(at.x, at.y + board.ground.height_at(Vector2(at.x, at.z)), at.z)


var _heaven: MeshInstance3D


func _sky(how: Dictionary) -> void:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = SKY
	for k: String in how:
		m.set_shader_parameter(k, how[k] if how[k] is Vector3 else Color(str(how[k])))
	var q := QuadMesh.new()
	q.material = m
	_heaven = MeshInstance3D.new()
	_heaven.mesh = q
	board.add_child(_heaven)


## cam= takes the place of `see`; several, with ; between them, give <out>_0, _1, ... to choose from.
func _shoot(see: Array) -> void:
	if said.cam == "":
		await _one(see, said.out)
		return
	var all: PackedStringArray = said.cam.split(";")
	for i in all.size():
		var c := Array(all[i].split(",")).map(func(q: String) -> float: return float(q))
		await _one(c, said.out if all.size() == 1 else said.out.get_basename() + "_%d.%s" % [i, said.out.get_extension()])


func _one(see: Array, out: String) -> void:
	var h := func(x: float, y: float) -> float: return board.ground.height_at(Vector2(x, y))
	var from := Vector3(see[0], see[1] + h.call(see[0], see[2]), see[2])
	var to := Vector3(see[3], see[4] + h.call(see[3], see[5]), see[5])
	camera.fov = see[6]
	camera.far = 600.0
	camera.look_at_from_position(from, to)
	camera.make_current()
	for i in _faces:
		i.global_basis = camera.global_basis
	if _heaven != null: # stands far behind everything and fills the picture
		var far := 420.0
		var tall := 2.0 * far * tan(deg_to_rad(camera.fov * 0.5))
		(_heaven.mesh as QuadMesh).size = Vector2(tall * 16.0 / 9.0, tall) * 1.02
		_heaven.global_transform = camera.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 0, -far))
	var vp := root
	vp.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	vp.msaa_3d = Viewport.MSAA_4X
	vp.scaling_3d_scale = 1.0
	vp.mesh_lod_threshold = 0.0
	RenderingServer.render_loop_enabled = true
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var im := root.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	if out.ends_with(".webp") or out == "":
		im.resize(SIZE.x, SIZE.y, Image.INTERPOLATE_LANCZOS)
		im.save_webp(out, true, 0.9)
	else:
		im.save_png(out)
