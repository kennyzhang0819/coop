extends "res://view/hd_painted/painted.gd"
## The land of the Last Stand, and what a run does to it: houses that the enemy sets alight, fire, smoke and burnt ground where the fortress
## breaks, a sky that goes dark and red, and dawn once it is won. Plan: tools/hd_map/painted/last_gate_plan.py. It only reads the sim.

const THINGS := "painted_gate/things"
const LIT := "painted_gate/lit"
const REACH := 3.6 # cells: an enemy this near to a house sets it alight
const DUSK := [9.5, 19.5] # minutes: from when to when day goes
const RED := Vector3(1.12, 0.70, 0.57)
const DAWN := Vector3(1.16, 1.03, 0.90)
const NIGHT := 0.50

var houses: Array = [] # {name, at, whole, ruin, hurt, fire, sails}
var fires: Array = [] # {node, scorch, smoke, flames, glow, age, burns, smoulders, size}
var _torn := {} # id of a piece of the fortress -> {at, size, stage, fire}
var _won := 0.0 # seconds since
var _tick := 0
var _flame := ShaderMaterial.new()
var _smoke := ShaderMaterial.new()
var _shine := ShaderMaterial.new()
var _burnt := ShaderMaterial.new()
var _panes: ShaderMaterial


func _more() -> void:
	var b: PaintedBuilder = builder
	var skin := b.material(THINGS)
	_panes = b.material(LIT)
	_flame.shader = load("res://view/shaders3d/painted_fire.gdshader")
	_smoke.shader = load("res://view/shaders3d/painted_smoke.gdshader")
	_smoke.render_priority = 2
	_shine.shader = load("res://view/shaders3d/painted_glow.gdshader")
	_shine.set_shader_parameter("lamp", Color(1.0, 0.42, 0.12))
	_shine.set_shader_parameter("flicker", 1.0)
	_burnt.shader = load("res://view/shaders3d/painted_scorch.gdshader")
	_burnt.render_priority = -19
	for m: ShaderMaterial in [_smoke, _burnt]:
		m.set_shader_parameter("clouds", Kit.texture("painted/clouds"))
	(land as PaintedLand).lit(_burnt)
	for m: ShaderMaterial in [skin, _panes, _flame, _smoke, _shine, _burnt]:
		if not m in materials:
			materials.append(m)
	for q: Array in look.get("houses", []):
		_house(q)


func _house(q: Array) -> void:
	var p := Vector2(q[2], q[3])
	var at := Transform3D(Basis(Vector3.UP, deg_to_rad(q[4])).scaled(Vector3.ONE * float(q[5])), Vector3(p.x, 0.0, p.y))
	var d := {"name": q[6], "at": p, "hurt": 0.0, "fire": null, "sails": null, "tall": 2.4}
	for what: String in ["whole", "ruin"]:
		var n := Node3D.new()
		n.transform = at
		n.visible = what == "whole"
		_stand(n, "%s/%s" % [THINGS, q[0] if what == "whole" else q[1]])
		d[what] = n
		node.add_child(n)
	if Kit.has("%s/%s" % [LIT, q[0]]):
		_stand(d.whole, "%s/%s" % [LIT, q[0]], false)
	if q[0] == "windmill":
		var s := _stand(d.whole, THINGS + "/mill_sails")
		s.position = Vector3(0, 5.35, 2.02)
		d.sails = s
		d.tall = 4.0
	elif q[0] == "chapel":
		d.tall = 3.6
	houses.append(d)


func _stand(n: Node3D, piece: String, shade := true) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = Kit.mesh(piece)
	m.material_override = builder.material(piece.get_base_dir())
	m.layers = 4 # as all of the land: the light from behind is for units only
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(m)
	return m


## Something burns here: flames for so many seconds, then it smoulders for so many, and the burnt ground stays. `size` in metres.
func burn(at: Vector2, size: float, tall := 1.2, burns := 30.0, smoulders := 60.0) -> Dictionary:
	var n := Node3D.new()
	n.position = Vector3(at.x, ground.height_at(at), at.y)
	var r := RandomNumberGenerator.new()
	r.seed = hash(at)
	var f := {"node": n, "age": 0.0, "burns": burns, "smoulders": smoulders, "size": size}
	f.scorch = _flat(n, size * 2.5, 0.05, _burnt)
	f.glow = _flat(n, size * 3.4, 0.075, _shine)
	f.flames = _cards(n, _flame, maxi(3, int(size * 1.6)), func(i: int, many: int) -> Transform3D:
		var a := i * 2.4 + r.randf()
		var q := size * 0.36 * sqrt((i + 0.3) / many)
		return Transform3D(Basis().scaled(Vector3.ONE * r.randf_range(0.9, 1.7) * clampf(size / 3.5, 0.6, 1.3)), Vector3(cos(a) * q, tall * r.randf_range(0.0, 0.8), sin(a) * q)))
	f.smoke = _cards(n, _smoke, 9, func(_i: int, _many: int) -> Transform3D: return Transform3D(Basis(), Vector3(r.randf_range(-0.25, 0.25) * size, tall, r.randf_range(-0.2, 0.2) * size)), func(i: int) -> Array:
		return [Color(float(i) / 9.0, 6.5 + 0.3 * (i % 3), 6.0 + size * 0.5, 1.1 + size * 0.42), Color(Color(0.20, 0.18, 0.19).lerp(Color(0.36, 0.33, 0.33), float(i % 4) / 4.0), 0.62)])
	f.smoke.extra_cull_margin = 14.0
	node.add_child(n)
	fires.append(f)
	_look_of(f)
	return f


func _flat(n: Node3D, wide: float, up: float, m: ShaderMaterial) -> MeshInstance3D:
	var q := PlaneMesh.new()
	q.size = Vector2(wide, wide)
	var i := MeshInstance3D.new()
	i.mesh = q
	i.material_override = m
	i.position.y = up
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(i)
	return i


func _cards(n: Node3D, m: ShaderMaterial, many: int, where: Callable, how := Callable()) -> MultiMeshInstance3D:
	var q := MultiMesh.new()
	q.transform_format = MultiMesh.TRANSFORM_3D
	q.use_colors = how.is_valid()
	q.use_custom_data = how.is_valid()
	q.mesh = QuadMesh.new()
	q.instance_count = many
	for i in many:
		q.set_instance_transform(i, where.call(i, many))
		if how.is_valid():
			var c: Array = how.call(i)
			q.set_instance_custom_data(i, c[0])
			q.set_instance_color(i, c[1])
	var out := MultiMeshInstance3D.new()
	out.multimesh = q
	out.material_override = m
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.extra_cull_margin = 3.0
	n.add_child(out)
	return out


## How a fire looks at its age.
func _look_of(f: Dictionary) -> void:
	var up := smoothstep(0.0, 2.5, f.age)
	var fire: float = up * (1.0 - smoothstep(f.burns * 0.75, f.burns, f.age))
	var smoke: float = up * (1.0 - smoothstep(f.burns + f.smoulders * 0.6, f.burns + f.smoulders, f.age)) * lerpf(0.45, 1.0, fire)
	f.flames.visible = fire > 0.02
	f.flames.scale = Vector3.ONE * maxf(fire, 0.02)
	f.glow.visible = fire > 0.02
	f.glow.scale = Vector3.ONE * lerpf(0.5, 1.0, fire)
	f.smoke.visible = smoke > 0.01
	f.smoke.set_instance_shader_parameter("thick", smoke)
	f.scorch.set_instance_shader_parameter("there", smoothstep(0.0, 7.0, f.age))
	f.scorch.set_instance_shader_parameter("hot", 1.0 - smoothstep(f.burns, f.burns + f.smoulders, f.age))


## Called each frame with the world.
func live(w: RefCounted, delta: float) -> void:
	for f: Dictionary in fires:
		if f.age < f.burns + f.smoulders + 1.0:
			f.age += delta
			_look_of(f)
	for h: Dictionary in houses:
		if h.sails != null and h.whole.visible:
			h.sails.rotate_z(delta * 0.5)
		if h.fire != null and h.whole.visible and h.fire.age > 9.0: # it falls in
			h.whole.visible = false
			h.ruin.visible = true
	if w.tick - _tick < 10 and w.tick >= _tick: # twice a second is enough for the rest
		return
	var gone: float = maxf(0.0, (w.tick - _tick) / 20.0)
	_tick = w.tick
	_at_houses(w, gone)
	_at_fort(w)
	if w.state == "won":
		_won += gone


func _at_houses(w: RefCounted, gone: float) -> void:
	for h: Dictionary in houses:
		if h.fire != null:
			continue
		var near := 0
		for u: RefCounted in w.units:
			if u.owner == 2 and u.hp > 0.0 and not u.structure and u.pos.distance_squared_to(h.at) < (REACH + u.r) * (REACH + u.r):
				near += 1
		h.hurt += gone * minf(near, 4.0)
		if h.hurt > 8.0:
			h.fire = burn(h.at, 4.6, h.tall, 40.0, 240.0)


## Pieces of the fortress: smoke when cracked, flames when broken, burnt ground when gone.
func _at_fort(w: RefCounted) -> void:
	var seen := {}
	for u: RefCounted in w._houses:
		if not (u.kind.begins_with("fort_") or u.kind.begins_with("old_")):
			continue
		seen[u.id] = true
		var size := maxf(float(u.d.get("b", 4)), float(u.d.get("bh", u.d.get("b", 4))))
		if not _torn.has(u.id):
			_torn[u.id] = {"at": u.pos, "size": size, "stage": 0}
		var t: Dictionary = _torn[u.id]
		var left: float = u.hp / maxf(1.0, float(u.d.get("hp", 1)))
		if left < 0.34 and t.stage < 1:
			t.stage = 1
			burn(t.at, size * 0.7, 1.6, 45.0, 60.0)
	for id: int in _torn.keys():
		if not seen.has(id):
			var t: Dictionary = _torn[id]
			burn(t.at, t.size * 1.15, 0.5, 25.0, 120.0)
			_torn.erase(id)


## How dark it is, 0 to 1, and what the hour does to every colour: day, from minute 10 on a red dusk, dawn once it is won.
func sky(w: RefCounted) -> Array:
	var k := smoothstep(DUSK[0], DUSK[1], w.tick / 1200.0)
	var dawn := smoothstep(0.0, 9.0, _won)
	var dark := NIGHT * k * (1.0 - dawn)
	_panes.set_shader_parameter("glow", lerpf(0.25, 1.1, maxf(k, dark)))
	return [dark, Vector3.ONE.lerp(RED, k).lerp(DAWN, dawn)]
