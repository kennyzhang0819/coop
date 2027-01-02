extends "res://view/hd_painted/painted.gd"
## The land of the Last Stand, and what a run does to it: houses that the enemy sets alight, fire, smoke and burnt ground where the fortress
## breaks, a sky that goes dark and red, and dawn once it is won. Plan: tools/hd_map/painted/last_gate_plan.py. It only reads the sim.

const Breaks := preload("res://view/breaks3d.gd")
const THINGS := "painted_gate/things"
const LIT := "painted_gate/lit"
const REACH := 3.6 # cells: an enemy this near to a house sets it alight
const DUSK := [9.5, 19.5] # minutes: from when to when day goes
const RED := Vector3(1.24, 0.66, 0.50)
const DAY := Vector3(1.15, 1.09, 0.94) # the first minutes are to be the loveliest
const DAWN := Vector3(1.24, 1.06, 0.84)
const NIGHT := 0.56
const MOST := 14 # fires with flames at once: the oldest goes out for a new one
const SCARS := 44 # burnt places that stay
const CHIMNEYS := {"cottage": Vector3(1.25, 4.15, -0.55), "cottage_b": Vector3(-1.25, 4.1, -0.5), "town_a": Vector3(-1.2, 5.15, -0.45), "town_b": Vector3(1.29, 5.15, -0.45), "town_c": Vector3(-1.11, 5.15, -0.45)}

var houses: Array = [] # {name, at, whole, ruin, hurt, fire, sails}
var fires: Array = [] # {node, scorch, smoke, flames, glow, age, burns, smoulders, size}
var _torn := {} # id of a piece of the fortress -> {at, size, stage, fire, face, art}
var _fires_of := {}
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
	_shine.set_shader_parameter("lamp", Color(0.50, 0.30, 0.10)) # amber and weak: a red floor means danger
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
	var d := {"name": q[6], "at": p, "hurt": 0.0, "fire": null, "sails": null, "tall": 1.1}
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
		d.tall = 2.2
	elif q[0] == "chapel":
		d.tall = 1.8
	if CHIMNEYS.has(q[0]): # somebody is at home
		var out: Vector3 = CHIMNEYS[q[0]]
		var many := _cards(d.whole, _smoke, 5, func(_i: int, _many: int) -> Transform3D: return Transform3D(Basis(), out), func(i: int) -> Array:
			return [Color(i / 5.0 + fposmod(p.x * 0.37, 0.2), 8.0, 3.4, 0.85), Color(0.80, 0.79, 0.77, 0.42)])
		many.extra_cull_margin = 8.0
	houses.append(d)


func _stand(n: Node3D, piece: String, shade := true) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = Kit.mesh(piece)
	m.material_override = builder.material(piece.get_base_dir())
	m.layers = 4 # as all of the land: the light from behind is for units only
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(m)
	return m


## Something burns here: flames for so many seconds, then it smoulders for so many, and the burnt ground stays. `size` in metres; `scar`:
## how wide the burnt ground is, 0 for none, as on a wall; `apart`: flames to both sides of a way through, which stays free. Who wants it out
## sooner calls `douse`.
func burn(at: Vector2, size: float, tall := 1.2, burns := 30.0, smoulders := 60.0, scar := 2.3, apart := Vector2.ZERO) -> Dictionary:
	_make_room()
	var n := Node3D.new()
	n.position = Vector3(at.x, 0.0, at.y) # all of this land is level, rock it only is beside it
	var r := RandomNumberGenerator.new()
	r.seed = hash(at)
	var f := {"node": n, "age": 0.0, "burns": burns, "smoulders": smoulders, "size": size, "scorch": null, "thin": 1.0, "at": at, "out": false}
	if scar > 0.0:
		f.scorch = _flat(n, size * scar, 0.05, _burnt)
	f.glow = _flat(n, size * 3.0 + 1.0, 0.075, _shine)
	var wide := 0.36 if scar > 0.0 else 0.16
	f.flames = _cards(n, _flame, maxi(3, int(size * 1.7)), func(i: int, many: int) -> Transform3D:
		var a := i * 2.4 + r.randf()
		var q := size * wide * sqrt((i + 0.3) / many)
		var big := (1.9 if i == 0 else r.randf_range(0.6, 1.4)) * clampf(size / 3.5, 0.55, 1.3)
		return Transform3D(Basis().scaled(Vector3.ONE * big), Vector3(cos(a) * q, tall * (r.randf_range(0.0, 0.8) if scar > 0.0 else 1.0), sin(a) * q) + Vector3(apart.x, 0.0, apart.y) * (1.0 if i % 2 == 0 else -1.0)))
	var many_ := 12 if size > 2.0 else 7
	f.smoke = _cards(n, _smoke, many_, func(_i: int, _many: int) -> Transform3D: return Transform3D(Basis(), Vector3(r.randf_range(-0.22, 0.22) * size, tall + 0.4, r.randf_range(-0.2, 0.2) * size)), func(i: int) -> Array:
		return [Color(float(i) / many_, 7.0 + 0.3 * (i % 3), 6.5 + size * 0.7, 1.0 + size * 0.42), Color(Color(0.10, 0.092, 0.082).lerp(Color(0.25, 0.235, 0.215), float(i * 7 % 5) / 5.0), 0.72)])
	f.smoke.extra_cull_margin = 14.0
	node.add_child(n)
	fires.append(f)
	_look_of(f)
	return f


## No more than so many burn, and no more places stay burnt than one sees.
func _make_room() -> void:
	var lit := fires.filter(func(f: Dictionary) -> bool: return f.age < f.burns and f.scorch != null and not f.out)
	if lit.size() >= MOST:
		douse(lit[0])
	while fires.size() >= SCARS + MOST:
		var old: Dictionary = fires.pop_front()
		old.node.queue_free()


func douse(f: Dictionary) -> void:
	f.out = true
	if f.age < f.burns:
		f.burns = f.age + 2.0
		f.smoulders = minf(f.smoulders, 6.0)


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
	var fire: float = up * (1.0 - smoothstep(f.burns - 8.0, f.burns, f.age))
	var smoke: float = up * (1.0 - smoothstep(f.burns + f.smoulders * 0.6, f.burns + f.smoulders, f.age)) * lerpf(0.45, 1.0, fire) * f.thin
	f.flames.visible = fire > 0.02
	f.flames.scale = Vector3(1.0, 1.0, 1.0) * maxf(fire * lerpf(1.0, 0.72, smoothstep(12.0, 24.0, f.age)), 0.02)
	f.glow.visible = fire > 0.02
	f.glow.scale = Vector3.ONE * lerpf(0.5, 1.0, fire)
	f.smoke.visible = smoke > 0.01
	f.smoke.set_instance_shader_parameter("thick", smoke)
	if f.scorch != null:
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
	_thin(w)
	_at_houses(w, gone)
	_at_fort(w)
	if w.state == "won":
		_won += gone


## Smoke gives way where units are: one must see who fights.
func _thin(w: RefCounted) -> void:
	for f: Dictionary in fires:
		if f.age > f.burns + f.smoulders:
			continue
		var near := 0
		for u: RefCounted in w.units:
			if not u.structure and u.hp > 0.0 and u.pos.distance_squared_to(f.at + Vector2(1.5, -1.0)) < 49.0:
				near += 1
				if near >= 4:
					break
		f.thin = move_toward(f.thin, lerpf(1.0, 0.28, near / 4.0), 0.25)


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


## Pieces of the fortress: smoke where one is cracked, flames where it is broken, both gone when it is mended, burnt ground where it fell.
func _at_fort(w: RefCounted) -> void:
	var seen := {}
	for u: RefCounted in w._houses:
		if not (u.kind.begins_with("fort_") or u.kind.begins_with("old_")) or u.hp <= 0.0:
			continue
		seen[u.id] = true
		if not _torn.has(u.id):
			_torn[u.id] = {"at": u.pos, "size": maxf(float(u.d.b), float(u.d.get("bh", u.d.b))), "stage": 0, "fire": null, "face": u.face, "art": u.d.get("art", u.kind)}
		var t: Dictionary = _torn[u.id]
		var now := Breaks.stage(u)
		if now == t.stage:
			continue
		if t.fire != null:
			douse(t.fire)
			t.fire = null
		t.stage = now
		var points: Array = _points(t.art)
		if now > 0 and points.size() >= now:
			var q: Array = points[now - 1]
			var at: Vector2 = t.at + Vector2(q[0], -q[1]).rotated(t.face - PI / 2.0)
			t.fire = burn(at, 1.0 if now == 1 else 2.2, q[2], 4.0 if now == 1 else 1e6, 1e6 if now == 1 else 20.0, 0.0)
	for id: int in _torn.keys():
		if not seen.has(id):
			var t: Dictionary = _torn[id]
			if t.fire != null:
				douse(t.fire)
			var run := Vector2(0, t.size * 0.42).rotated(t.face) # along the wall: one comes through in the middle
			burn(t.at, t.size * 0.8, 0.1, 22.0, 90.0, 2.0, run)
			_torn.erase(id)


## Where flames belong on a piece, cracked and broken: [right, back, up] from its middle (art3d/units_painted/<art>.json).
func _points(art: String) -> Array:
	if not _fires_of.has(art):
		var path := "res://art3d/units_painted/%s.json" % art
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		_fires_of[art] = d.get("fires", []) if d is Dictionary else []
	return _fires_of[art]


## How dark it is, 0 to 1, what the hour does to every colour, how much daylight units keep (they stay clear): day, from minute 10 on a red dusk, dawn once it is won.
func sky(w: RefCounted) -> Array:
	var k := smoothstep(DUSK[0], DUSK[1], w.tick / 1200.0)
	var dawn := smoothstep(0.0, 9.0, _won)
	var dark := NIGHT * k * (1.0 - dawn)
	_panes.set_shader_parameter("glow", lerpf(0.25, 1.1, maxf(k, dark)))
	return [dark, DAY.lerp(RED, k).lerp(DAWN, dawn), 0.62]
