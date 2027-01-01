extends RefCounted
## Areas of the sim (`world.zones`), and the fields of plants while `fields_shown`. One draw call for all that lies on the ground.

const Pool := preload("res://view/fx_pool.gd")
const Looks := preload("res://view/fx_looks.gd")
const Units := preload("res://view/units3d.gd")
const MANY := 64
const CIRCLES := 48

const HEAVE := 0.3 # seconds until the toad lets go, `hit` of his clip `bile`
var fields_shown := false ## while a plant's building or unit is being placed
var fx: Node3D
var pool: Pool
var _see_fields := 0.0


func _init(f: Node3D) -> void:
	fx = f
	var m := PlaneMesh.new()
	m.size = Vector2.ONE
	m.subdivide_width = 27
	m.subdivide_depth = 27
	pool = Pool.new(m, "fx_zone", MANY, true, 0)


static func side(owner: int) -> Color:
	return Units.OWNERS[mini(owner, 3)].lerp(Color.WHITE, 0.15)


func put(kind: int, at: Vector3, r: float, gone: float, lasts: float, age: float, tint: Color, strong := 1.0, index := 0) -> void:
	pool.put(Transform3D(Vector3(r, gone, lasts), Vector3(index, 0, 0), Vector3.ZERO, at), Color(age, kind, fposmod(at.x * 0.37 + at.z * 0.61, 1.0), strong), tint)


func show_all(part: float, delta: float) -> void:
	var w: RefCounted = fx.world
	var tick: float = w.tick - 1.0 + part
	for z: Dictionary in w.zones:
		if not Looks.ZONES.has(z.k) or not _seen(w, z):
			continue
		var kind: int = Looks.ZONES[z.k]
		var lasts: float = w.Defs.ABILITIES.nuke.channel if z.k == "nuke" else (z.until - z.from) / 20.0
		var left := maxf(0.0, (z.until - tick) / 20.0)
		var gone := clampf(1.0 - left / maxf(lasts, 0.05), 0.0, 1.0)
		var at: Vector3 = fx.land_at(z.pos)
		var tint := side(z.owner)
		var r: float = z.r
		if z.k == "burn" and z.tone == "gold":
			kind = Looks.SUNNY
		elif z.k in ["slam", "charge", "bile"] and z.team != 0:
			kind = Looks.DANGER
			tint = Units.OWNERS[2].lerp(Color.WHITE, 0.15)
		elif z.k == "trap" and z.team != 0 and not fx.reveal:
			continue
		put(kind, at, r, gone, lasts, lasts - left, tint)
		_more(z, at, r, gone, left, lasts, delta, tint)
	_see_fields = move_toward(_see_fields, float(fields_shown), delta * 5.0)
	if _see_fields > 0.0:
		_fields(w)


## What stands over an area.
func _more(z: Dictionary, at: Vector3, r: float, gone: float, left: float, lasts: float, delta: float, tint: Color) -> void:
	match z.k:
		"storm":
			if fx.luck() < delta * 13.0:
				var p: Vector3 = at + fx.spread(r * 0.9)
				p.y = at.y
				fx.streak(Looks.BOLT, p + Vector3(0.4, 3.2, 0), p, 0.5, 0.2, Color(0.66, 0.6, 1.0))
				fx.puff(Looks.FLASH, p + Vector3(0, 0.2, 0), Vector3.ZERO, 0.35, 0.45, 0.12, Color(0.7, 0.7, 1.0))
			if fx.luck() < delta * 12.0:
				fx.puff(Looks.SMOKE, at + fx.spread(r * 0.7) + Vector3(0, 2.0, 0), fx.spread(0.6, 0.1), r * 0.35, r * 0.6, 0.8, Color(0.2, 0.16, 0.36, 0.5), 0, 1, 1)
		"ward":
			fx.skin_now(3, at, Vector3(r, r * 0.72, r), Color(1.0, 0.86, 0.4) * Color(1, 1, 1, minf(1.0, left * 2.0)))
		"canopy":
			fx.skin_now(3, at, Vector3(r, r * 0.6, r), Color(0.45, 0.85, 0.5) * Color(1, 1, 1, minf(0.8, left * 2.0)))
			if fx.luck() < delta * 6.0:
				fx.puff(Looks.PETAL, at + fx.spread(r * 0.9, 1.0) + Vector3(0, 2.0, 0), Vector3(0.4, -0.7, 0), 0.17, 0.14, 1.6, Color(0.4, 0.75, 0.35), 0, 0.3, 3)
		"warp":
			if fx.luck() < delta * 9.0:
				fx.puff(Looks.SPARK, at + fx.spread(r * 0.95), Vector3(0, 0.8, 0), 0.05, 0.05, 1.2, Color(0.6, 0.66, 1.0), 0, 0.2, 0, 0.8)
		"haze": # round a flyer, so up there
			if fx.luck() < delta * 14.0:
				fx.puff(Looks.SMOKE, at + fx.spread(r * 0.8, 0.8) + Vector3(0, Units.FLY, 0), fx.spread(0.4, 0.2), r * 0.25, r * 0.45, 1.1, Color(0.5, 0.62, 0.14, 0.55), 0, 0.5, 0.4)
			if fx.luck() < delta * 8.0:
				fx.puff(Looks.DROP, at + fx.spread(r * 0.8, 0.8) + Vector3(0, Units.FLY, 0), Vector3.ZERO, 0.1, 0.06, 0.6, Looks.tone("bile"), 6.0)
		"murk":
			if fx.luck() < delta * 11.0:
				fx.puff(Looks.SMOKE, at + fx.spread(r * 0.8, 0.5), Vector3(0.2, 0.25, 0), r * 0.35, r * 0.6, 1.6, Color(0.4, 0.42, 0.14, 0.62), 0, 0.5, 0.4)
		"wall":
			var n := int(r * 7.0)
			var up := minf(1.0, minf((lasts - left) * 5.0, left * 4.0))
			for i in n:
				var a := TAU * i / n
				var out := Vector3(cos(a), 0, sin(a))
				var lean := (Vector3.UP + out * (0.25 if i % 2 == 0 else -0.15)).normalized()
				var side_ := lean.cross(Vector3(-sin(a), 0, cos(a))).normalized()
				var tall := (2.1 if i % 2 == 0 else 1.5) * up
				fx.crystals.put(Transform3D(Basis(side_ * 1.2, lean * tall, side_.cross(lean) * 1.2), at + out * (r - 0.25) + Vector3(0, tall * 0.3, 0)), Color(0, 0, 0, 0), Color(0.24, 0.42, 0.2) if i % 2 == 0 else Color(0.4, 0.3, 0.18))
		"trap":
			fx.crystals.put(Transform3D(Basis(Vector3.UP, fx.now * 1.2).scaled(Vector3.ONE * 0.8), at + Vector3(0, 0.55 + 0.1 * sin(fx.now * 2.0), 0)), Color(0, 2, 0, 0), Color(0.3, 0.7, 1.0))
		"charge":
			var flown := clampf(((fx.world.tick - z.from) / 20.0 - 0.15) / 0.34, 0.0, 1.0)
			if flown < 1.0: # still on its way from his hand, in the clip until it leaves it
				var by: RefCounted = fx.world.unit(z.src)
				if flown <= 0.0 or by == null:
					return
				at = fx.Humans.bone(fx, by, "hand.R", fx.body_of(by)).lerp(at, flown) + Vector3(0, 6.0 * flown * (1.0 - flown), 0)
				fx.solids.put(Transform3D(Basis(Vector3.RIGHT, flown * 9.0).scaled(Vector3.ONE * 0.42), at + Vector3(0, 0.2, 0)), Color.BLACK, Color(0.2, 0.17, 0.16))
				fx.puff(Looks.SPARK, at + Vector3(0, 0.3, 0), fx.spread(0.6, 0.6), 0.05, 0.02, 0.25, Looks.tone("gold"), 4, 1, 0, 0.5)
				return
			fx.solids.put(Transform3D(Basis.from_scale(Vector3.ONE * 0.42), at + Vector3(0, 0.2, 0)), Color.BLACK, Color(0.2, 0.17, 0.16))
			if fmod(left * (2.0 + gone * 8.0), 1.0) < 0.5:
				fx.puff_now(Looks.GLOW, at + Vector3(0, 0.5, 0), 0.55, Looks.tone("red"))
			if fx.luck() < delta * 24.0:
				fx.puff(Looks.SPARK, at + Vector3(0, 0.45, 0), fx.spread(1.6, 2.2), 0.04, 0.02, 0.3, Looks.tone("gold"), 6, 1, 0, 0.6)
		"bile": # up from the toad's back and down on the mark
			var from: Vector3 = fx.land_at(z.start, 0.8)
			var thrown := clampf((gone * lasts - HEAVE) / maxf(lasts - HEAVE, 0.1), 0.0, 1.0)
			var p := _lob(from, at, thrown)
			var back := _lob(from, at, maxf(0.0, thrown - 0.035))
			if thrown > 0.02:
				fx.streak_now(Looks.GLOB, p - (p - back).normalized() * 1.5, p, 0.34, Looks.tone("bile"))
		"nova":
			var p := at + Vector3(0, 0.75, 0)
			fx.skin_now(5, p, Vector3.ONE * (0.55 + 0.06 * sin(fx.now * 20.0)), Looks.tone("cyan"))
			fx.puff_now(Looks.GLOW, p, 1.7, Looks.tone("cyan"))
			if fx.luck() < delta * 30.0:
				fx.puff(Looks.PETAL, p, fx.spread(0.8, 0.8), 0.2, 0.08, 0.6, Looks.tone("cyan"), 0, 2, 5)
		"nuke":
			var u: RefCounted = fx.world.unit(z.src)
			if u != null and fx.sees(u.pos):
				fx.streak_now(Looks.AIM, fx.tip_of(u), at + Vector3(0, 0.1, 0), 0.05, Color(1.0, 0.15, 0.1, 0.7))
			if left < 1.1:
				var p := at + Vector3(-left * 5.0, left * 24.0, 0)
				fx.solids.put(Transform3D(Basis(Vector3(0, 0, 1), -0.2).scaled(Vector3(0.9, 1.7, 0.9)), p), Color.BLACK, Color(0.45, 0.4, 0.38))
				fx.streak_now(Looks.SHELL, p + Vector3(-1.0, 6.0, 0), p, 0.5, Looks.tone("fire"))
		"rain":
			if z.tone == "gold" and fx.luck() < delta * 20.0:
				fx.puff(Looks.SPARK, at + fx.spread(r), Vector3(0, 3.0, 0), 0.05, 0.03, 0.5, Looks.tone("gold"), 0, 0.5, 0, 0.5)
		"burn":
			if z.tone == "gold": # the ship's beam wanders over the whole of it
				var a: float = fx.now * 1.4
				var p: Vector3 = at + Vector3(cos(a), 0, sin(a * 1.7)) * r * 0.55
				var k := minf(1.0, minf((lasts - left) * 3.0, left * 3.0))
				fx.streak_now(Looks.PILLAR, p + Vector3(0, 26, 0), p, 1.5 * k + 0.05, Color(1.0, 0.8, 0.35), 0.4)
				fx.puff_now(Looks.GLOW, p + Vector3(0, 0.5, 0), 4.0 * k, Looks.tone("gold"))
				if fx.luck() < delta * 14.0:
					fx.puff(Looks.FIRE, p + fx.spread(1.2, 0.3), Vector3(0, 2.0, 0), 0.5, 1.1, 0.7, Looks.tone("gold"), -0.5, 1, 1)
				if fx.luck() < delta * 8.0:
					fx.mark(Looks.SCORCH, p, 1.5, 1.5, 6.0, Color(0.05, 0.03, 0.02, 0.6), fx.luck() * TAU)
				if fx.luck() < delta * 6.0:
					fx.jolt(at, 0.07)
			elif fx.luck() < delta * 18.0:
				fx.puff(Looks.DROP, at + fx.spread(r * 0.95), Vector3(0, 0.6, 0), 0.08, 0.22, 0.7, Looks.tone("bile"), 0, 1)
		"reveal":
			fx.streak_now(Looks.BEAM, at, at + Vector3(cos(fx.now * 1.1), 0.05, sin(fx.now * 1.1)) * r * 0.97, 0.12, Color(0.55, 0.9, 1.0, 0.55), 0.0)


static func _lob(from: Vector3, to: Vector3, k: float) -> Vector3:
	return from.lerp(to, k) + Vector3(0, 4.0 * k * (1.0 - k) * 11.0, 0)


func _seen(w: RefCounted, z: Dictionary) -> bool:
	if z.pos.distance_to(fx.cam.target) > fx.cam.dist * 1.25 + 10.0 + z.r:
		return false
	if fx.reveal or z.team == 0 or w.seen_at(z.pos):
		return true
	for i in 6:
		if w.seen_at(z.pos + Vector2.from_angle(i * TAU / 6.0) * z.r * 0.8):
			return true
	return false


func _fields(w: RefCounted) -> void:
	var list := PackedVector3Array()
	var owners: Array[int] = []
	for f: Array in w.fields:
		if w.players[f[2]].team == 0 and list.size() < CIRCLES and f[0].distance_to(fx.cam.target) < fx.cam.dist * 1.25 + 14.0:
			list.append(Vector3(f[0].x, f[0].y, f[1]))
			owners.append(f[2])
	pool.mat.set_shader_parameter("circle_n", list.size())
	if list.is_empty():
		return
	for i in list.size():
		put(Looks.FIELD, fx.land_at(Vector2(list[i].x, list[i].y)), list[i].z, 0.0, 9.0, 9.0, Color(0.35, 0.85, 1.0), _see_fields, i)
	list.resize(CIRCLES)
	pool.mat.set_shader_parameter("circles", list)
