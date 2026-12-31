extends "res://view/hd/dresser.gd"
## Dresses the mesa: data/land/themes/mesa.json names this script. Rock as beds that rise in tables, sand that climbs up what
## stands in it, stairs, and all pieces of a region in one mesh. Art: art3d/hd/mesa/, written by tools/hd_mesa/build.py.
## See docs/art-maps.md, The mesa.

const Cache := preload("res://view/cache3d.gd")
const Looks := preload("res://view/looks3d.gd")
const Lod := preload("res://view/lod3d.gd")
const Strata := preload("res://view/hd_mesa/land.gd")
const Stand := preload("res://view/hd_mesa/builder.gd")
const Weather := preload("res://view/hd_mesa/air.gd")
const PLAN := "res://data/land/mesa.json"
const SETS: Array[String] = ["cliffs", "ledges", "stones", "walls", "temple", "bones", "yard", "cloth", "green"]

var fires: Array = []

var _yard: ShaderMaterial
var _tinted: ImageTexture


func _steps() -> void:
	_tell("Land", 0.05)
	var t := Time.get_ticks_msec()
	look["sunk"] = Looks.sunk({}, map)
	ground = Ground.new(map, look)
	solid = ground
	t = _note("ground", t)
	land = Strata.new(ground, look)
	_tell("Rock", 0.3)
	var of: Array = [ground.key, "res://view/hd_mesa/land.gd", "res://view/terrain3d.gd", PLAN]
	var kept := Cache.keep("mesa_land", of, land.work)
	land.take(kept)
	t = _note("land", t)
	_tell("Cliffs", 0.5)
	of.append("res://view/hd_mesa/builder.gd")
	for s in SETS:
		of.append("res://art3d/hd/mesa/%s.glb" % s)
	var stood := Cache.keep("mesa_pieces", of, _stand)
	builder = Stand.new(land, 1)
	builder.placed.assign(stood.placed)
	builder.decals_ = stood.decals
	fires = stood.fires
	land.shine(fires, 4.6)
	t = _note("pieces", t)
	_tell("Light", 0.85)
	_show_land(kept.meshes)
	_show_pieces(stood)
	var brink: Array = []
	for l: Dictionary in land.lines.rim:
		for i in range(0, l.line.size(), 9):
			if Rect2(0, 0, map.size[0], map.size[1]).has_point(l.line[i]):
				brink.append(l.line[i])
	air = Weather.new(look, map, fires, brink)
	air.light.sun.shadow_opacity = 0.86
	air.light.env.adjustment_enabled = true
	air.light.env.adjustment_saturation = 0.86
	node.add_child(air)
	land.materials.assign(materials.duplicate())
	materials.append_array(air.materials)
	_note("rest", t)


func _stand() -> Dictionary:
	var b := Stand.new(land, int(look.seed))
	b.listed(look.listed)
	b.edges()
	b.cliffs()
	for d: Array in look.get("decals", []):
		b.decal(int(d[0]), Vector2(d[1], d[2]), Vector2(d[3], d[4]), deg_to_rad(d[5]), d[6] if d.size() > 6 else 1.0)
	b.strew()
	return {"meshes": b.meshes(), "placed": b.placed, "fires": b.fires, "decals": b.decals_}


func _show_land(meshes: Dictionary) -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/mesa_ground.gdshader")
	var skins: Array[Image] = []
	var bumps: Array[Image] = []
	for s in Strata.SKINS:
		skins.append(Kit.image("mesa/ground_" + s))
		bumps.append(Kit.image("mesa/ground_%s_n" % s))
	var skin := Texture2DArray.new()
	skin.create_from_images(skins)
	var bump := Texture2DArray.new()
	bump.create_from_images(bumps)
	m.set_shader_parameter("skin", skin)
	m.set_shader_parameter("bump", bump)
	for i in 3:
		m.set_shader_parameter("lies_%d" % i, ImageTexture.create_from_image(land.weights[i]))
	m.set_shader_parameter("tints", _tints())
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
	m.set_shader_parameter("calm", look.calm)
	m.set_shader_parameter("fine", Weather.Light.Quality.level != "low")
	materials.append(m)
	for key: Vector2i in meshes:
		var i := MeshInstance3D.new()
		i.mesh = meshes[key]
		i.material_override = m
		i.name = "land_%d_%d" % [key.x, key.y]
		i.layers = 2
		node.add_child(i)


## A texel four cells, half of it no change: what the plan's `tints` lay over parts of the map, [x, y, radius, colour].
func _tints() -> ImageTexture:
	if _tinted == null:
		var size := Vector2(ground.w, ground.h) * Ground.STEP
		var i := Image.create(ceili(size.x / 4.0), ceili(size.y / 4.0), false, Image.FORMAT_RGB8)
		for y in i.get_height():
			for x in i.get_width():
				var p := Vector2(x + 0.5, y + 0.5) * 4.0 - Vector2.ONE * Ground.PAD
				var c := Color.WHITE
				for q: Array in look.get("tints", []):
					c = c.lerp(Color(q[3]), 1.0 - smoothstep(q[2] * 0.3, float(q[2]), p.distance_to(Vector2(q[0], q[1]))))
				i.set_pixel(x, y, Color(c.r * 0.5, c.g * 0.5, c.b * 0.5) if look.has("tints") else Color(0.5, 0.5, 0.5))
		_tinted = ImageTexture.create_from_image(i)
	return _tinted


func _show_pieces(stood: Dictionary) -> void:
	var heights: ImageTexture = land.height_picture()
	var skins := {}
	for key: String in stood.meshes:
		var s := key.get_slice("|", 0)
		if not skins.has(s):
			var m := ShaderMaterial.new()
			m.shader = load("res://view/shaders3d/mesa_%s.gdshader" % ("leaf" if s in Stand.FLAT else "piece"))
			m.set_shader_parameter("skin", Kit.texture(s))
			m.set_shader_parameter("bump", Kit.texture(s + "_n"))
			m.set_shader_parameter("sand", Kit.texture("mesa/ground_pan"))
			m.set_shader_parameter("stains", Kit.texture("mesa/ground_red"))
			m.set_shader_parameter("calm", look.calm)
			m.set_shader_parameter("heights", heights)
			m.set_shader_parameter("tints", _tints())
			m.set_shader_parameter("bury", float(s in ["mesa/cliffs", "mesa/ledges"]))
			m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
			m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
			m.set_shader_parameter("cloth", float(s == "mesa/cloth"))
			skins[s] = m
			materials.append(m)
		var i := MeshInstance3D.new()
		i.mesh = stood.meshes[key]
		i.material_override = skins[s]
		i.name = key.validate_node_name()
		if key.ends_with("low"):
			Lod.reach(i, 110.0)
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(i)
	_yard = skins["mesa/yard"]
	_crystal.shader = load("res://view/shaders3d/mesa_ore.gdshader")
	_crystal.set_shader_parameter("flaws", Kit.texture("mesa/ground_rock"))
	materials.append(_crystal)
	_gas.shader = load("res://view/shaders3d/mesa_puff.gdshader")
	_gas.set_shader_parameter("puff", Kit.texture("puff"))
	materials.append(_gas)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://view/shaders3d/mesa_decal.gdshader")
	mat.set_shader_parameter("skin", Kit.texture("mesa/decals"))
	mat.set_shader_parameter("bump", Kit.texture("mesa/decals_n"))
	materials.append(mat)
	for m in builder.decal_nodes(mat):
		node.add_child(m)


## A heap of ore or a vent, for units3d.gd, which takes it away when it is used up.
func resource(ore: bool, id: int, p: Vector2) -> Node3D:
	var m := MeshInstance3D.new()
	m.position = Vector3(p.x, ground.height_at(p), p.y)
	if ore:
		m.mesh = Kit.mesh("ore/ore_" + "abcd"[id * 3 % 4])
		m.material_override = _crystal
		m.rotation.y = PI * float(id % 2) + sin(id * 2.3) * 0.14
		return m
	m.mesh = Kit.mesh("mesa/yard/collar")
	m.material_override = _yard
	m.rotation.y = id * 1.3
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = 10
	for i in 10:
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(0, 0.35, 0)))
		mm.set_instance_custom_data(i, Color(i / 10.0 + id * 0.037, 4.5, 2.8, 1.4))
		mm.set_instance_color(i, Color(0.42, 0.78, 0.52, 0.32))
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.material_override = _gas
	g.custom_aabb = AABB(Vector3(-3, 0, -3), Vector3(6, 6, 6))
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.add_child(g)
	return m
