extends "res://view/hd/dresser.gd"
## The moor by day, painted by hand as it were: docs/painted.md. map=moor hd=1 paint=1. Same cells as the night moor, art of its
## own in art3d/hd/painted/, plan in data/land/painted/moor.json.

const PaintedLand := preload("res://view/hd_painted/land.gd")
const PaintedBuilder := preload("res://view/hd_painted/builder.gd")
const PaintedAir := preload("res://view/hd_painted/air.gd")


func _steps() -> void:
	Kit.smooth = false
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
	var kept := Kept.keep("hd", built_from(ground.key, ["res://view/hd_moor/", "res://view/hd_painted/"]) + Kept.files(Kit.DIR + "painted/", [".glb"]), func() -> Dictionary:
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
	b.material("painted/rocks")
	materials = l.materials + b.materials + a.materials
	materials.append_array([_crystal, _gas])
	_water()
	_note("rest", t)


## Numbers and meshes alone: kept from one start to the next.
func _build() -> void:
	var l: PaintedLand = land
	var b: PaintedBuilder = builder
	l.shape()
	for q: Array in look.get("held", []):
		b.held.append(Vector3(q[0], q[1], q[2]))
	b.listed(look.get("listed", []))
	b.trees(look.get("trees", []))
	b.edges()
	b.cliffs()


## The painted shade as one small picture of the map, for units to stand in (view/shaders3d/painted_light.gdshaderinc).
func _sunny() -> void:
	var all := Kit.image("painted/open_land").duplicate() as Image
	var corner := Kit.image("painted/open_corner")
	var box: Array = look.land
	corner = corner.duplicate() as Image
	for i: Image in [all, corner]: # from the second start on they come compressed (Kit.image)
		if i.is_compressed():
			i.decompress()
		i.clear_mipmaps()
	all.convert(Image.FORMAT_RGB8)
	corner.convert(Image.FORMAT_RGB8)
	all.blit_rect(corner, Rect2i(Vector2i.ZERO, corner.get_size()), Vector2i(look.corner[0] - box[0], look.corner[1] - box[1]) * 5)
	all.convert(Image.FORMAT_L8)
	look["open_map"] = ImageTexture.create_from_image(all)
	look["open_box"] = Vector4(box[0], box[1], box[2], box[3])


func _water() -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/painted_water.gdshader")
	m.set_shader_parameter("clouds", Kit.texture("moor/clouds"))
	m.set_shader_parameter("shore", (land as PaintedLand).shore)
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
	var stones := PackedVector3Array()
	for q: Array in look.get("stones", []):
		stones.append(Vector3(q[0], q[1], q[2]))
	stones.resize(12)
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
