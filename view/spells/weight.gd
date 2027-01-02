extends RefCounted
## What gives a blow weight without moving the camera, for every hero: the land is thrown up, dust runs out, who stands near leaves the ground,
## the body itself gives way. docs/effects.md, Weight.

const S := preload("res://view/fx_spells.gd")
const SOIL := Color(0.74, 0.60, 0.56) # dust is earth from below, dark, whatever grows on top


## Plates of the land that are thrown up, turn over in the air and fall back.
static func plates(s: S, g: Vector3, r: float, n: int, size: float, force: float, wait := 0.0) -> void:
	var list: Array = []
	var tint := Color(0.92, 0.80, 0.82)
	for i in n:
		var a: float = TAU * (i + 0.6 * s.fx.luck()) / n
		var out := Vector3(cos(a), 0, sin(a))
		var up: float = force * s.fx._rng.randf_range(0.7, 1.15)
		list.append([g + out * r * s.fx._rng.randf_range(0.45, 0.8), out * force * s.fx._rng.randf_range(0.25, 0.5), up, size * s.fx._rng.randf_range(0.6, 1.25), a, s.fx._rng.randf_range(4.0, 8.0), up / 9.0])
	s.fx.during(wait, 2.4, func(age: float, _delta: float) -> void:
		for q: Array in list:
			var t: float = minf(age, q[6])
			var p: Vector3 = q[0] + q[1] * t
			var lie: float = s.fx.land_at(Vector2(p.x, p.z)).y
			p.y = lie + q[2] * t - 9.0 * t * t + 0.05
			var sink := smoothstep(1.7, 2.4, age)
			var still: float = (1.0 - t / q[6]) * q[5] * q[6]
			var b := Basis(Vector3(-sin(q[4]), 0, cos(q[4])), -0.30 - still) * Basis(Vector3.UP, q[4])
			s.body("slab", S.EARTH, p - Vector3(0, sink * q[3] * 0.5, 0), b.scaled(Vector3.ONE * q[3]), 0.0, 0.06, tint))
	for q: Array in list: # where each comes down
		var p: Vector3 = s.fx.land_at(Vector2(q[0].x + q[1].x * q[6], q[0].z + q[1].z * q[6]))
		s.film(S.PUFF, S.DUST, p + Vector3(0, 0.12, 0), q[3] * 0.4, q[3] * 0.9, 0.5, wait + q[6], Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)


## The body gives way under a blow and springs back.
static func press(s: S, u: RefCounted, much: float) -> void:
	if s.fx.pressed.has(u.id) or not s.fx.units.by_id.has(u.id):
		return
	var was: Vector3 = s.fx.units.by_id[u.id].n.scale
	s.fx.pressed[u.id] = was
	var size := func(k: float) -> void:
		var o: Variant = s.fx.units.by_id.get(u.id)
		if o != null and is_instance_valid(o.n):
			o.n.scale = was * Vector3(1.0 + k * 0.7, 1.0 - k, 1.0 + k * 0.7)
	s.fx.during(0.0, 0.42, func(age: float, _delta: float) -> void: size.call(much * exp(-age * 6.5) * cos(age * 19.0)))
	s.fx.later(0.43, func() -> void:
		size.call(0.0)
		s.fx.pressed.erase(u.id))


## Who stands near leaves the ground for a moment, the nearer the higher; his place in the sim stays.
static func toss(s: S, at: Vector2, r: float, high: float, team: int) -> void:
	for o: RefCounted in s.fx.world.near(at, r, team):
		if not o.air and not o.structure and not s.flying.has(o.id) and not o.d.has("rail"):
			var k: float = clampf(1.15 - o.pos.distance_to(at) / r, 0.15, 1.0) / maxf(1.0, o.r * 1.6)
			s.hop(o, 0.26 + 0.14 * k, high * k)


## Dust that runs out low and fast, and hangs.
static func skirt(s: S, g: Vector3, r: float, wait := 0.0, dust := SOIL) -> void:
	s.film(S.RING, S.DUST, g + Vector3(0, 0.12, 0), r * 0.7, r * 1.45, 0.95, wait, Vector3.ZERO, S.FLAT, s.fx.luck() * TAU, 2.0, 0.0, S.SMOKE, dust)
	for i in 12:
		var a: float = TAU * (i + 0.5 * s.fx.luck()) / 12.0
		var d := Vector3(cos(a), 0, sin(a))
		s.film(S.PUFF, S.DUST, g + d * r * 0.5 + Vector3(0, 0.25, 0), r * 0.16, r * 0.34, 0.85, wait + 0.03 * s.fx.luck(), d * r * 3.4, S.FACE, 0.0, 4.2, 0.0, S.SMOKE, dust)


## Sparks out of the deep: they rise, slow down and go out.
static func embers(s: S, g: Vector3, r: float, n: int, wait := 0.0, tint := Color(1.0, 0.50, 0.28)) -> void:
	for i in n:
		s.fx.puff(s.fx.Looks.SPARK, g + s.fx.spread(r, 0.2), s.fx.spread(1.2, 1.5) + Vector3(0, 2.6, 0), 0.075, 0.03, s.fx._rng.randf_range(0.7, 1.3), tint, 0.0, 1.6, 0.0, 0.2, wait + 0.15 * s.fx.luck())


## A gob on its way, with drops behind it, black and red.
static func gob(s: S, a: Vector3, b: Vector3, high: float, size: float, fly: float, wait := 0.0, paint := S.HUNGER, tint := Color(0.78, 0.55, 0.60)) -> void:
	s.fx.during(wait, fly + 0.10, func(age: float, _delta: float) -> void:
		for i in 4:
			var k: float = (age - i * 0.030) / fly
			if k > 0.0 and k < 1.0:
				var p := a.lerp(b, k * k * 0.5 + k * 0.5) + Vector3(0, 4.0 * k * (1.0 - k) * high, 0)
				s.body("drop", paint, p, Basis.from_scale(Vector3.ONE * size * (1.0 - 0.20 * i)), 0.0, -0.06 if i % 2 == 0 else -0.25, tint))


## Out of the land: he comes up within `seconds`.
static func rises(s: S, u: RefCounted, seconds: float) -> void:
	var tall: float = s.fx.units.tall(u) * 1.1
	s.fx.during(0.0, seconds, func(age: float, _delta: float) -> void:
		var o: Variant = s.fx.units.by_id.get(u.id)
		if o != null:
			o.n.position.y -= tall * (1.0 - smoothstep(-0.25, 0.9, age / seconds)))
	s.fx.later(seconds, func() -> void: press(s, u, 0.14))
