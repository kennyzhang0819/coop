extends "res://view/hd/dresser.gd"
## The moor by day, painted by hand as it were: docs/painted.md. Art in art3d/hd/painted/, plan in data/land/painted/moor.json.

const PaintedLand := preload("res://view/hd_painted/land.gd")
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
	_sunny()
	var a := PaintedAir.new(look)
	air = a
	node.add_child(a)
	_resources()
	var art: String = theme.get("art", "painted/")
	for k: String in [art + "rocks", art + "stones", "painted/ore", "painted/seep", "painted/oil"]: # made now, so that fog reaches what a unit brings along later
		b.material(k)
	materials = l.materials + b.materials + a.materials
	materials.append_array([_crystal, _gas])
	_water()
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


## The painted shade as one small picture of the map, for units to stand in (view/shaders3d/painted_light.gdshaderinc).
func _sunny() -> void:
	var i := Kit.image(theme.get("art", "painted/") + "open").duplicate() as Image
	if i.is_compressed(): # from the second start on (Kit.image)
		i.decompress()
	i.clear_mipmaps()
	i.convert(Image.FORMAT_L8)
	look["open_map"] = ImageTexture.create_from_image(i)
	look["open_box"] = Vector4(-8, -16, 184, 176) # as tools/hd_map/painted/ground.py has it


func _water() -> void:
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
	var p := PlaneMesh.new()
	p.size = Vector2(ground.size) + Vector2.ONE * Ground.PAD * 2.0
	var i := MeshInstance3D.new()
	i.mesh = p
	i.name = "water"
	i.material_override = m
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.position = Vector3(ground.size.x / 2.0, look.water, ground.size.y / 2.0)
	node.add_child(i)
	materials.append(m)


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
