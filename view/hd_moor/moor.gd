extends "res://view/hd/dresser.gd"
## Dresses the moor: slate and masonry, black water that shows what stands by it, night. The plan and the theme are read as for
## any map (data/land/); the theme names this file as its `dresser`. See docs/art-maps.md, The moor.

const Cache := preload("res://view/cache3d.gd")
const Looks := preload("res://view/looks3d.gd")
const MoorLand := preload("res://view/hd_moor/land.gd")
const MoorBuilder := preload("res://view/hd_moor/builder.gd")
const MoorAir := preload("res://view/hd_moor/air.gd")

var _pool := ShaderMaterial.new()


func _steps() -> void:
	Kit.smooth = false # it has one look
	look["painted"] = true
	_tell("Land", 0.05)
	var t := Time.get_ticks_msec()
	ground = Ground.new(map, look)
	solid = ground
	t = _note("ground", t)
	_tell("Ground", 0.3)
	var l := MoorLand.new(ground, ground, look, theme)
	var b := MoorBuilder.new(l, theme, int(look.seed))
	land = l
	builder = b
	var fresh := [false]
	var kept := Cache.keep("hd", built_from(ground.key, ["res://view/hd_moor/"]) + Cache.files(Kit.DIR + "moor/", [".glb"]), func() -> Dictionary:
		fresh[0] = true
		_build()
		return {"land": Cache.state(l), "builder": Cache.state(b, ["theme"])})
	if not fresh[0]:
		Cache.restore(l, kept.land)
		Cache.restore(b, kept.builder)
	t = _note("build", t)
	_tell("Scenery", 0.8)
	l.paint()
	node.add_child(l.node)
	b.forms(look.get("forms", []))
	b.decals()
	b.flush()
	node.add_child(b.node)
	t = _note("dress", t)
	var a := MoorAir.new(b, look, l)
	air = a
	node.add_child(a)
	_resources()
	_pool.shader = load("res://view/shaders3d/moor_pool.gdshader")
	_pool.set_shader_parameter("clouds", Kit.texture("moor/clouds"))
	b.material("moor/rocks")
	materials = l.materials + b.materials + a.materials
	materials.append_array([_crystal, _gas, _pool])
	_water()
	_note("rest", t)


## The slow part: numbers and meshes alone, kept from one start to the next.
func _build() -> void:
	var l: MoorLand = land
	var b: MoorBuilder = builder
	l.shape()
	_tell("Ways", 0.5)
	l.way = l._ways()
	l.follow()
	for q: Array in map.ore:
		l.worn.append(Vector3(q[0], q[1], 2.4))
	for q: Array in map.vents:
		l.worn.append(Vector3(q[0], q[1], 3.0))
	for q: Array in map.starts + map.expands:
		l.worn.append(Vector3(q[0], q[1], 7.5))
	for q: Array in look.get("held", []):
		b.held.append(Vector3(q[0], q[1], q[2]))
	b.listed(look.listed)
	_round_resources(b)
	for d: Array in look.get("decals", []):
		b.mark(d[0], Vector2(d[1], d[2]), Vector2(d[3], d[4]), deg_to_rad(d[5]), d[6])
	_tell("Cliffs", 0.6)
	b.edges()
	b.lanterns()
	b.cliffs()
	b._boulders()
	_tell("Growth", 0.7)
	b.reeds()
	b.litter()
	b.ruts()
	l.groves = b.groves
	l.weigh(b.lamps, MoorAir.REACH)


func resource(ore: bool, id: int, p: Vector2) -> Node3D:
	var n := super(ore, id, p)
	if not ore:
		var m := MeshInstance3D.new()
		var disc := PlaneMesh.new()
		disc.size = Vector2(1.7, 1.7)
		m.mesh = disc
		m.material_override = _pool
		m.position.y = 0.52
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(m)
	return n


## Stones where ore breaks out and round a vent.
func _round_resources(b: MoorBuilder) -> void:
	for i in map.ore.size():
		var p := Vector2(map.ore[i][0], map.ore[i][1])
		for k in 2:
			var a: float = i * 2.1 + k * 3.3
			var q := p + Vector2(cos(a) * 0.72, sin(a) * 0.34)
			if k == 0:
				b.mark("shade", p, Vector2(1.6, 1.0), 0.0, 0.8)
				b.mark("stones", p, Vector2(1.5, 0.9), a, 0.8)
			b.put("moor/rocks/" + ["slab", "boulder_c"][k], Transform3D(Basis(Vector3.UP, a * 3.0).scaled(Vector3.ONE * (0.30 + 0.08 * sin(i * 4.0 + k))), Vector3(q.x, ground.height_at(q) + 0.02, q.y)), Color(0.9, 0.95, 1.0, 0.5))
	for v: Array in map.vents:
		var p := Vector2(v[0], v[1])
		b.mark("shade", p, Vector2.ONE * 2.4, 0.0, 0.9)
		b.mark("puddle", p + Vector2(0.4, 0.5), Vector2.ONE * 2.1, p.y, 0.8)
		for i in 7:
			var a: float = i * TAU / 7.0 + p.y
			var d := 1.30 + 0.10 * sin(i * 2.7)
			b.put("moor/rocks/" + ["boulder_a", "slab", "boulder_b", "boulder_c"][i % 4], Transform3D(Basis(Vector3.UP, a * 3.0).scaled(Vector3.ONE * (0.24 + 0.07 * sin(i * 4.1))), Vector3(p.x + cos(a) * d, ground.height_at(p) + 0.05, p.y + sin(a) * d)), Color(0.9, 0.95, 1.0, 0.6))


func _water() -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://view/shaders3d/moor_water.gdshader")
	m.set_shader_parameter("waves", _plain("res://art3d/ground/water_n.webp"))
	m.set_shader_parameter("clouds", Kit.texture("moor/clouds"))
	m.set_shader_parameter("shore", (land as MoorLand).shore)
	m.set_shader_parameter("lies_from", -Vector2.ONE * (Ground.PAD + Ground.STEP / 2.0))
	m.set_shader_parameter("lies_size", Vector2(ground.w, ground.h) * Ground.STEP)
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
