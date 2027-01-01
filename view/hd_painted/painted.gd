extends "res://view/hd/dresser.gd"
## The moor by day, painted by hand as it were: docs/painted.md. Art in art3d/hd/painted/, plan in data/land/painted/moor.json.

const PaintedLand := preload("res://view/hd_painted/land.gd")
const Stones := preload("res://view/hd_painted/stones.gd")
const PaintedBuilder := preload("res://view/hd_painted/builder.gd")
const PaintedAir := preload("res://view/hd_painted/air.gd")


func _steps() -> void:
	look["painted"] = true
	_tell("Land", 0.05)
	var t := Time.get_ticks_msec()
	ground = Ground.new(map, look)
	solid = ground
	t = _note("ground", t)
	_tell("Ground", 0.3)
	var l := PaintedLand.new(ground, ground, look, theme)
	var b := PaintedBuilder.new(l, theme, int(look.seed))
	land = l
	builder = b
	var fresh := [false]
	var kept := Kept.keep("hd", built_from(ground.key, ["res://view/hd_painted/"]) + Kept.files(Kit.DIR + "painted/", [".glb"]) + Kept.files(Kit.DIR + String(theme.get("art", "painted/")), [".glb"]), func() -> Dictionary:
		fresh[0] = true
		_build()
		return {"land": Kept.state(l), "builder": Kept.state(b, ["theme"])})
	if not fresh[0]:
		Kept.restore(l, kept.land)
		Kept.restore(b, kept.builder)
	t = _note("build", t)
	_tell("Scenery", 0.8)
	l.paint()
	node.add_child(l.node)
	b.flush()
	node.add_child(b.node)
	t = _note("dress", t)
	var near := Stones.new(l.ground_art(), ground)
	near.stand(near.build())
	node.add_child(near.node)
	t = _note("stones", t)
	_sunny()
	var a := PaintedAir.new(look)
	air = a
	node.add_child(a)
	_resources()
	var art: String = theme.get("art", "painted/")
	for k: String in [art + "rocks", art + "stones", "painted/ore", "painted/seep", "painted/oil"]: # made now, so that fog reaches what a unit brings along later
		b.material(k)
	materials = l.materials + b.materials + a.materials + near.materials
	materials.append_array([_gas])
	if look.has("abyss"):
		_abyss(look.abyss)
		for q: Array in look.get("pools", []):
			_pool(Rect2(q[0], q[1], q[2] - q[0], q[3] - q[1]))
	else:
		_pool(Rect2(Vector2.ZERO, Vector2(ground.size)).grow(Ground.PAD))
	_fires(look.get("fires", []))
	_drift("smoke", look.get("smokes", []))
	_drift("spark", look.get("sparks", []))
	if theme.has("layers"):
		_pools(b.lamps)
	for q: Array in look.get("signals", []):
		_signal(q[0], Vector2(q[1], q[2]))
	_lamplight(look.get("lamps", []))
	for i: int in look.get("blight", []).size() if look.has("roots") else 0:
		_den(i, look.blight[i])
	var box := PaintedLand.box_of(ground.size)
	for m: ShaderMaterial in materials:
		m.set_shader_parameter("painted_box", box)
	if theme.has("mist"): # what the land ends in
		for m: ShaderMaterial in materials:
			m.set_shader_parameter("mist_col", Color(String(theme.mist)))
	_note("rest", t)


## Numbers and meshes alone: kept from one start to the next.
func _build() -> void:
	var l: PaintedLand = land
	var b: PaintedBuilder = builder
	l.shape()
	b.listed(look.get("listed", []))
	b.trees(look.get("trees", []))
	b.forest(look.get("forest", []))
	b.edges()
	b.cliffs()
	b.merge()


## The painted shade as one small picture of the map, for units to stand in (view/shaders3d/painted_light.gdshaderinc).
func _sunny() -> void:
	var i := Kit.image((land as PaintedLand).ground_art() + "open").duplicate() as Image
	if i.is_compressed(): # from the second start on (Kit.image)
		i.decompress()
	i.clear_mipmaps()
	i.convert(Image.FORMAT_L8)
	look["open_map"] = ImageTexture.create_from_image(i)
	var box := PaintedLand.box_of(ground.size)
	look["open_box"] = Vector4(box.x, box.y, box.x + box.z, box.y + box.z)


func _plane(named: String, m: ShaderMaterial, box: Rect2, y: float) -> void:
	var p := PlaneMesh.new()
	p.size = box.size
	var i := MeshInstance3D.new()
	i.mesh = p
	i.name = named
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.position = Vector3(box.get_center().x, y, box.get_center().y)
	node.add_child(i)
	materials.append(m)


## Where the land ends: haze far below it.
func _abyss(q: Array) -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_abyss.gdshader")
	m.set_shader_parameter("clouds", Kit.texture("painted/clouds"))
	var tones: Array = theme.get("haze", [])
	for i in tones.size():
		m.set_shader_parameter(["deep_col", "haze_col", "lit_col"][i], Color(String(tones[i])))
	if look.has("course"): # iron runs down there
		m.shader = load("res://view/shaders3d/painted_molten.gdshader")
		for what: String in ["course", "mouths"]:
			var all := PackedVector3Array()
			for v: Array in look[what]:
				all.append(Vector3(v[0], v[1], v[2]))
			all.resize(2 if what == "course" else 16)
			m.set_shader_parameter(what, all)
	_plane("abyss", m, Rect2(q[0], q[1], q[2] - q[0], q[3] - q[1]), PaintedBuilder.HAZE)


## Where fires burn, each [x, y, height, size].
func _fires(all: Array) -> void:
	if all.is_empty():
		return
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_fire.gdshader")
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = QuadMesh.new()
	many.instance_count = all.size()
	for i in all.size():
		var q: Array = all[i]
		many.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * float(q[3])), Vector3(q[0], q[2], q[1])))
	var n := MultiMeshInstance3D.new()
	n.multimesh = many
	n.name = "fires"
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.extra_cull_margin = 2.0
	node.add_child(n)
	materials.append(m)


## Smoke and steam, or sparks: each [x, y, height, how many, seconds, how high, size or reach(, colour, how dense)].
func _drift(what: String, all: Array) -> void:
	var n := 0
	for q: Array in all:
		n += int(q[3])
	if n == 0:
		return
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = QuadMesh.new()
	many.instance_count = n
	n = 0
	for q: Array in all:
		for i in int(q[3]):
			many.set_instance_transform(n, Transform3D(Basis(), Vector3(q[0], q[2] if q[2] != null else (land as PaintedLand).top_at(Vector2(q[0], q[1])), q[1])))
			many.set_instance_custom_data(n, Color(float(i) / float(q[3]) + fposmod(n * 0.137, 0.05), q[4] * (1.0 + 0.1 * sin(n * 1.7) if what == "spark" else 1.0), q[5], q[6]))
			many.set_instance_color(n, Color(Color(String(q[7])) if q.size() > 7 else Color.WHITE, q[8] if q.size() > 8 else 1.0))
			n += 1
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_%s.gdshader" % what)
	m.set_shader_parameter("clouds", Kit.texture("painted/clouds"))
	m.render_priority = 2
	var to := MultiMeshInstance3D.new()
	to.multimesh = many
	to.name = what
	to.material_override = m
	to.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.extra_cull_margin = 12.0
	node.add_child(to)
	materials.append(m)


var signals := {} # name -> {at, on, arm, lamp, pool}


## Lights a signal by a track, or puts it out: "north_in", "north_out", "south_in", "south_out" in the foundry. Trains come in by
## "in". Lit, its arm drops, its lens shines and blinks, and there is light on the ground.
func signal_on(name: String, on: bool) -> void:
	if not signals.has(name):
		return
	var s: Dictionary = signals[name]
	if s.on == on:
		return
	s.on = on
	s.lamp.set_shader_parameter("on", 1.0 if on else 0.0)
	s.pool.visible = on
	if s.arm.is_inside_tree():
		s.arm.create_tween().tween_property(s.arm, "rotation:z", -0.85 if on else 0.0, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		s.arm.rotation.z = -0.85 if on else 0.0


func _signal(name: String, p: Vector2) -> void:
	var art: String = theme.art
	var n := Node3D.new()
	n.name = "signal_" + name
	n.position = Vector3(p.x, 3.3, p.y + 0.12)
	var arm := Node3D.new()
	n.add_child(arm)
	_piece(arm, art + "brick/signal_arm", Transform3D())
	var lamp := ShaderMaterial.new()
	lamp.shader = load("res://view/shaders3d/painted_lamp.gdshader")
	_piece(n, art + "lit/signal_lens", Transform3D(), lamp)
	var glow := ShaderMaterial.new()
	glow.shader = load("res://view/shaders3d/painted_glow.gdshader")
	glow.set_shader_parameter("lamp", Color(1.0, 0.35, 0.16))
	glow.set_shader_parameter("beat", 1.0)
	var q := PlaneMesh.new()
	q.size = Vector2(9.0, 7.0)
	var pool := MeshInstance3D.new()
	pool.mesh = q
	pool.material_override = glow
	pool.position = Vector3(0, -3.24, 2.4)
	pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pool.visible = false
	n.add_child(pool)
	node.add_child(n)
	materials.append_array([lamp, glow])
	signals[name] = {"arm": arm, "lamp": lamp, "pool": pool, "at": p, "on": false}


## The light that windows and lamps throw on the ground before them.
var dens: Array = [] # {at, node, patch, there, on}: the Blight's ground by the map's halls


## Shows the ground of the Blight where its dens stand, and lets it wither where one has fallen: called each frame with where they are.
func show_dens(halls: Array, delta: float) -> void:
	for d: Dictionary in dens:
		var on := halls.any(func(p: Vector2) -> bool: return p.distance_to(d.at) < 4.0)
		var to := 1.0 if on else 0.0
		if d.there == to:
			continue
		d.there = to if on else move_toward(d.there, 0.0, delta / 12.0)
		d.node.visible = d.there > 0.0
		d.patch.set_shader_parameter("there", d.there)
		for r: Node3D in d.roots:
			r.position.y = r.get_meta("up") - (1.0 - d.there) * 0.5


func _den(i: int, q: Array) -> void:
	var at := Vector2(q[0], q[1])
	var up: float = ground.height_at(at)
	var n := Node3D.new()
	n.name = "den_%d" % i
	n.visible = false
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_patch.gdshader")
	m.render_priority = -20 # under rings, zones and marks
	m.set_shader_parameter("skin", Kit.texture("near/blight"))
	m.set_shader_parameter("there", 0.0)
	if theme.has("day"):
		m.set_shader_parameter("day", Kit.texture((land as PaintedLand).ground_art() + "day"))
		m.set_shader_parameter("has_day", 1.0)
	var p := PlaneMesh.new()
	p.size = Vector2(24, 24)
	var patch := MeshInstance3D.new()
	patch.mesh = p
	patch.material_override = m
	patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	patch.position = Vector3(at.x, up + 0.02, at.y)
	n.add_child(patch)
	materials.append(m)
	var roots: Array = []
	for r: Dictionary in look.get("roots", []):
		if int(r.den) == i:
			var k := Node3D.new()
			k.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(r.turn)).scaled(Vector3.ONE * float(r.size)), Vector3(r.at[0], r.at[2], r.at[1]))
			k.set_meta("up", float(r.at[2]))
			_piece(k, r.piece, Transform3D(), (builder as PaintedBuilder).material(String(r.piece).get_base_dir()))
			n.add_child(k)
			roots.append(k)
	node.add_child(n)
	dens.append({"at": at, "node": n, "patch": m, "there": 0.0, "roots": roots})


## Light on the ground round flames: [x, y, how wide, colour, height]. All of one map have one colour.
func _lamplight(all: Array) -> void:
	if all.is_empty():
		return
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_glow.gdshader")
	m.set_shader_parameter("lamp", Color(String(all[0][3])))
	m.set_shader_parameter("flicker", 1.0)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	var q := PlaneMesh.new()
	q.size = Vector2(2.0, 1.6)
	many.mesh = q
	many.instance_count = all.size()
	for i in all.size():
		var l: Array = all[i]
		many.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(l[2], 1.0, l[2])), Vector3(l[0], l[4], l[1])))
	var n := MultiMeshInstance3D.new()
	n.multimesh = many
	n.name = "lamplight"
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(n)
	materials.append(m)


func _pools(all: Array) -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_glow.gdshader")
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	var q := PlaneMesh.new()
	q.size = Vector2(6.0, 5.0)
	all = all.filter(func(p: Vector3) -> bool: return absf(p.y - 1.0) < 0.1) # windows over low ground; a lamp on a post stands over two heights
	many.mesh = q
	many.instance_count = all.size()
	for i in all.size():
		var p: Vector3 = all[i]
		many.set_instance_transform(i, Transform3D(Basis(), Vector3(p.x, 0.05, p.z)))
	var n := MultiMeshInstance3D.new()
	n.multimesh = many
	n.name = "pools"
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(n)
	materials.append(m)


func _pool(box: Rect2) -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_water.gdshader")
	m.set_shader_parameter("clouds", Kit.texture("painted/clouds"))
	m.set_shader_parameter("tiles", (land as PaintedLand).tiles())
	m.set_shader_parameter("shore", (land as PaintedLand).shore)
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
	var stones := PackedVector3Array()
	for q: Array in look.get("stones", []):
		stones.append(Vector3(q[0], q[1], q[2]))
	stones.resize(32)
	m.set_shader_parameter("stones", stones)
	_plane("water", m, box, look.water)


## Ore with stones at its foot, and the seep oil is pumped from: dark, with warm breath.
func resource(ore: bool, id: int, p: Vector2) -> Node3D:
	if not ore:
		var v := super(false, id, p)
		_piece(v, "painted/oil/pool", Transform3D(Basis(Vector3.UP, id * 0.9), Vector3.ZERO))
		return v
	var n := Node3D.new()
	n.position = Vector3(p.x, ground.height_at(p), p.y)
	var turn := Basis(Vector3.UP, PI * float(id % 2) + sin(id * 2.3) * 0.14)
	_piece(n, "painted/ore/ore_" + ["a", "b", "c", "d"][id * 3 % 4], Transform3D(turn, Vector3.ZERO))
	for i in 3:
		var a := i * 2.1 + id
		var s := 0.30 + 0.12 * absf(sin(id * 1.7 + i))
		_piece(n, theme.get("art", "painted/") + "stones/stone_" + ["a", "b", "c"][(i + id) % 3], Transform3D(Basis(Vector3.UP, a * 2.0).scaled(Vector3.ONE * s), Vector3(cos(a) * 0.82, -0.04, sin(a) * 0.42)))
	return n
