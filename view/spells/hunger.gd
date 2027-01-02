extends RefCounted
## The Long Hunger: whatever it does, a mouth opens. Horns stand up in a ring, teeth turn inwards, embers lie far down; black, red, ember, and
## nothing violet. Weight without moving the camera: a shade before the blow, plates of the land thrown up, who stands near leaves the ground for a
## moment, and the body itself gives way. See view/fx_spells.gd and docs/effects.md.

const S := preload("res://view/fx_spells.gd")
const SOIL := Color(0.74, 0.60, 0.56) # its dust is earth from below, dark, whatever grows on top
const TAR := Color(0.46, 0.28, 0.34)
const CLIMBS := 0.85 # seconds until who is called stands on the land


# --- what blows are made of ---

## Horns in a ring that open like a shutter: they stand up leaning in, turned, and fall outwards. Shut again at the end if `shuts`.
static func horns(s: S, g: Vector3, r: float, n: int, tall: float, life: float, wait := 0.0, shuts := false, paint := S.HUNGER) -> void:
	var list: Array = []
	for i in n:
		var a: float = TAU * (i + 0.35 * (s.fx.luck() - 0.5)) / n
		list.append([a, tall * s.fx._rng.randf_range(0.75, 1.2), 0.05 * s.fx.luck(), s.fx.land_at(Vector2(g.x + cos(a) * r, g.z + sin(a) * r))])
	s.fx.during(wait, life, func(age: float, _delta: float) -> void:
		for h: Array in list:
			var t: float = age - h[2]
			if t <= 0.0:
				continue
			var up := minf(t / 0.13, 1.0)
			up = 1.0 + 2.4 * pow(up - 1.0, 3.0) + 1.4 * pow(up - 1.0, 2.0)
			var open := smoothstep(0.04, 0.20, t)
			var down := smoothstep(life, life - 0.28, age)
			var lean: float = lerpf(-0.60, 0.34, open) if not shuts else lerpf(0.62, -0.70, smoothstep(life * 0.30, life * 0.30 + 0.13, age))
			var turn: float = h[0] + (1.0 - open) * 0.9
			var size: float = h[1]
			var b := Basis(Vector3.UP, -turn) * Basis(Vector3.BACK, -lean) * Basis.from_scale(Vector3(size * 0.95, size * maxf(up, 0.02), size * 0.95))
			s.body("horn", paint, h[3] - b.y.normalized() * size * (1.0 - down) * 1.05, b, 0.0, 0.02))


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
static func skirt(s: S, g: Vector3, r: float, wait := 0.0) -> void:
	var dust: Color = SOIL
	s.film(S.RING, S.DUST, g + Vector3(0, 0.12, 0), r * 0.7, r * 1.45, 0.95, wait, Vector3.ZERO, S.FLAT, s.fx.luck() * TAU, 2.0, 0.0, S.SMOKE, dust)
	for i in 12:
		var a: float = TAU * (i + 0.5 * s.fx.luck()) / 12.0
		var d := Vector3(cos(a), 0, sin(a))
		s.film(S.PUFF, S.DUST, g + d * r * 0.5 + Vector3(0, 0.25, 0), r * 0.16, r * 0.34, 0.85, wait + 0.03 * s.fx.luck(), d * r * 3.4, S.FACE, 0.0, 4.2, 0.0, S.SMOKE, dust)


## A gob on its way, with drops behind it, black and red.
static func gob(s: S, a: Vector3, b: Vector3, high: float, size: float, fly: float, wait := 0.0) -> void:
	s.fx.during(wait, fly + 0.10, func(age: float, _delta: float) -> void:
		for i in 4:
			var k: float = (age - i * 0.030) / fly
			if k > 0.0 and k < 1.0:
				var p := a.lerp(b, k * k * 0.5 + k * 0.5) + Vector3(0, 4.0 * k * (1.0 - k) * high, 0)
				s.body("drop", S.HUNGER, p, Basis.from_scale(Vector3.ONE * size * (1.0 - 0.20 * i)), 0.0, -0.06 if i % 2 == 0 else -0.25, Color(0.78, 0.55, 0.60)))


# --- the leap ---

## It gathers itself, and the land feels it go. `air`: seconds until it is down.
static func leaps(s: S, u: RefCounted, from: Vector2, to: Vector2, r: float, air: float) -> void:
	var a: Vector3 = s.fx.land_at(from)
	var b: Vector3 = s.fx.land_at(to)
	var way := b - a
	var turn := atan2(way.z, way.x)
	var high: float = minf(3.4, 1.5 + way.length() * 0.22)
	s.hop(u, air, high)
	skirt(s, a, u.r + 0.7)
	s.lay(S.CLAWS, S.EARTH, a, u.r + 0.7, u.r + 0.7, 3.5, 4.0, 0.0, turn - PI / 2.0)
	plates(s, a - way.normalized() * u.r * 0.6, u.r + 0.3, 4, 0.55, 4.5)
	for i in 9: # dark smoke torn off behind it
		var k := (i + 0.5) / 9.0
		var p: Vector3 = a.lerp(b, k) + Vector3(0, 4.0 * k * (1.0 - k) * high + u.r * 0.6, 0) + s.fx.spread(u.r * 0.4, 0.3)
		s.film(S.PUFF, S.SMOKE, p, u.r * 0.55, u.r * 1.0, 0.50, air * k + 0.04, way * 0.16, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(0.55, 0.48, 0.54))
	s.lay(S.BURNT, S.EARTH, b, r * 0.25, r * 0.95, air + 0.04, 9.0, 0.0, 0.0, Color(0.12, 0.08, 0.10, 0.75)) # its shade comes first
	s.fx.later(air - 0.02, func() -> void: lands(s, u, to, r))


## It is down: the land breaks open as a mouth, horns stand out of it, plates fly, and everybody near is lifted.
static func lands(s: S, u: RefCounted, to: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(to)
	s.fx.puff(s.fx.Looks.GLOW, g + Vector3(0, 0.5, 0), Vector3.ZERO, r * 1.5, r * 1.9, 0.10, Color(1.0, 0.66, 0.44, 0.9))
	s.lay(S.LIGHT, S.HUNGER, g, r * 1.3, r * 1.9, 0.55)
	s.lay(S.CRACKS, S.HUNGER, g, r * 1.05, r * 1.25, 3.6, 13.0, 0.0, s.fx.luck() * TAU)
	s.lay(S.MAW, S.HUNGER, g, r * 0.75, r * 0.98, 2.8, 13.0, 0.02, s.fx.luck() * TAU)
	horns(s, g, r * 0.90, 11, 2.0 * r / 2.5, 1.0, 0.03)
	plates(s, g, r, 11, 1.15 * r / 2.5, 7.0, 0.02)
	skirt(s, g, r, 0.02)
	for i in 6: # earth goes up at the edge
		var d := Vector3(cos(i * 1.05 + 0.4), 0, sin(i * 1.05 + 0.4)) * r * 0.75
		s.film(S.DIRT, S.DUST, g + d, 0.9, 1.5, 0.62, 0.03 + 0.01 * i, d * 0.4, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	s.fx.throw_(s.fx.chips, g + Vector3(0, 0.2, 0), 22, Vector3.UP * 0.8, 7.0, 0.17, Color(0.20, 0.14, 0.13))
	embers(s, g, r * 0.8, 14)
	s.fx.light(g + Vector3(0, 1.0, 0), S.color(S.HUNGER), 5.0, r * 3.0, 0.35)
	press(s, u, 0.34)
	toss(s, to, r * 1.35, 0.95, 1 - u.team)


## Sparks out of the deep: they rise, slow down and go out.
static func embers(s: S, g: Vector3, r: float, n: int, wait := 0.0) -> void:
	for i in n:
		s.fx.puff(s.fx.Looks.SPARK, g + s.fx.spread(r, 0.2), s.fx.spread(1.2, 1.5) + Vector3(0, 2.6, 0), 0.075, 0.03, s.fx._rng.randf_range(0.7, 1.3), Color(1.0, 0.50, 0.28), 0.0, 1.6, 0.0, 0.2, wait + 0.15 * s.fx.luck())


# --- who is called ---

## The land bulges and glows, a small mouth opens, and he hauls himself out of it in two pulls.
static func climbs(s: S, u: RefCounted, wait := 0.0, seconds := CLIMBS) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	var r: float = u.r + 0.55
	var tall: float = s.fx.units.tall(u) * 1.1
	var dust: Color = SOIL
	var turn: float = s.fx.luck() * TAU
	s.lay(S.CRACKS, S.HUNGER, g, r * 0.9, r * 1.35, 2.4, 7.0, wait, turn)
	s.lay(S.LIGHT, S.HUNGER, g, r * 0.9, r * 1.6, 0.5, 9.0, wait + 0.05)
	s.lay(S.MAW, S.HUNGER, g, r * 0.9, r * 1.1, seconds + 0.75, 10.0, wait + 0.10, turn)
	horns(s, g, r * 0.95, 6, 0.50 + 0.28 * u.r, seconds + 0.1, wait + 0.12)
	plates(s, g, r, 4, 0.34 + 0.16 * u.r, 4.2, wait + 0.12)
	s.film(S.DIRT, S.DUST, g, r * 0.9, r * 1.5, 0.6, wait + 0.10, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, dust)
	for i in 2: # each pull throws earth, and his claws leave their marks before him
		var when: float = wait + seconds * [0.42, 0.74][i]
		var fore := Vector3(cos(u.face), 0, sin(u.face))
		s.film(S.DIRT, S.DUST, g + fore * r * 0.5, r * 0.55, r * 0.95, 0.5, when, fore * 1.2, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, dust)
		s.fx.throw_(s.fx.chips, g, 5, Vector3.UP * 0.8, 3.6, 0.10, Color(0.20, 0.14, 0.13), 0.0, when)
	s.lay(S.CLAWS, S.EARTH, g + Vector3(cos(u.face), 0, sin(u.face)) * r * 0.9, r * 0.6, r * 0.6, 3.0, 3.0, wait + seconds * 0.42, u.face - PI / 2.0)
	embers(s, g, r * 0.5, 4, wait + 0.15)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.08, 0), r * 0.8, r * 1.5, 0.6, wait + seconds * 0.9, Vector3.ZERO, S.FLAT, turn, 2.0, 0.0, S.SMOKE, dust)
	s.fx.during(0.0, wait + seconds, func(age: float, _delta: float) -> void:
		var o: Variant = s.fx.units.by_id.get(u.id)
		if o == null:
			return
		var k: float = clampf((age - wait) / seconds, 0.0, 1.0)
		var up: float = 0.22 * smoothstep(0.14, 0.24, k) + 0.38 * smoothstep(0.38, 0.52, k) + 0.40 * smoothstep(0.70, 0.90, k)
		o.n.position.y -= tall * (1.0 - up)
		o.n.rotation.z = 0.16 * sin(k * 15.0) * (1.0 - up) if k < 0.95 else 0.0)
	s.fx.later(wait + seconds, func() -> void: press(s, u, 0.14))


## Many at once: from the middle outwards, one mouth after the other, and the land under all of them shudders first.
static func calls(s: S, at: Vector2, who: Array, r: float) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.lay(S.LIGHT, S.HUNGER, g, r * 0.4, r * 1.2, 0.6)
	s.lay(S.CRACKS, S.HUNGER, g, r * 0.5, r, 2.6, 9.0, 0.0, s.fx.luck() * TAU)
	skirt(s, g, r * 0.6)
	for u: RefCounted in who:
		climbs(s, u, minf(0.35, 0.07 * u.pos.distance_to(at)))


# --- what the hunt tells ---

## The land over who is to come: a mouth that is pushed open from below in three heaves, claws that feel for its edge.
static func opens(s: S, at: Vector2, r: float, wait: float) -> void:
	var g: Vector3 = s.fx.land_at(at)
	var turn: float = s.fx.luck() * TAU
	var seed_: float = s.fx.luck()
	s.lay(S.CRACKS, S.HUNGER, g, r * 0.8, r * 1.3, wait + 1.2, 7.0, 0.0, turn)
	for i in 3:
		var when: float = wait * [0.02, 0.38, 0.72][i]
		s.film(S.DIRT, S.DUST, g, r * (0.45 + 0.2 * i), r * (0.8 + 0.3 * i), 0.6, when, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
		s.fx.throw_(s.fx.chips, g, 3 + i, Vector3.UP * 0.9, 2.6 + i, 0.09, Color(0.20, 0.14, 0.13), 0.0, when)
	plates(s, g, r, 3, 0.34 * r, 3.6, wait * 0.72)
	s.fx.during(0.0, wait + 0.05, func(age: float, _delta: float) -> void:
		var k: float = age / wait
		var up: float = 0.34 * smoothstep(0.0, 0.10, k) + 0.33 * smoothstep(0.38, 0.47, k) + 0.33 * smoothstep(0.72, 0.80, k)
		s.lay_now(S.MAW, S.HUNGER, g, r * (0.45 + 0.60 * up), 0.02 + 0.10 * up, 10.0, turn, Color.WHITE, seed_)
		for i in 6:
			var a: float = TAU * i / 6.0 + turn
			var b := Basis(Vector3.UP, -a) * Basis(Vector3.BACK, 0.45 - 0.75 * up) * Basis.from_scale(Vector3.ONE * r * 0.62 * maxf(up, 0.02))
			s.body("horn", S.HUNGER, g + Vector3(cos(a), 0, sin(a)) * r * (0.45 + 0.50 * up), b, 0.0, 0.02)
		if k > 0.45: # three claws reach over the edge and scrape
			for i in 3:
				var a: float = turn + 0.5 + i * 2.1
				var reach: float = 0.35 + 0.25 * sin(age * 9.0 + i * 2.0) + 0.25 * k
				s.body("fang", S.BONE, g + Vector3(cos(a) * r * 0.25, -0.1, sin(a) * r * 0.25), Basis(Vector3.UP, -a) * Basis(Vector3.BACK, -reach) * Basis.from_scale(Vector3.ONE * r * 0.85), 0.0, -0.08))


## He is there now: out with one pull, and the mouth shuts behind him.
static func risen(s: S, u: RefCounted) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	var r: float = u.r + 0.55
	s.lay(S.LIGHT, S.HUNGER, g, r, r * 1.7, 0.45)
	s.lay(S.MAW, S.HUNGER, g, r * 1.15, r * 1.15, 1.0, 10.0, 0.0, s.fx.luck() * TAU)
	horns(s, g, r * 0.95, 6, 0.50 + 0.28 * u.r, 0.7)
	plates(s, g, r, 3, 0.34 * r, 4.4)
	s.film(S.DIRT, S.DUST, g, r, r * 1.6, 0.6, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.08, 0), r * 0.8, r * 1.6, 0.6, 0.15, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	embers(s, g, r * 0.5, 4)
	_comes_up(s, u, 0.32)


static func _comes_up(s: S, u: RefCounted, seconds: float) -> void:
	var tall: float = s.fx.units.tall(u) * 1.1
	s.fx.during(0.0, seconds, func(age: float, _delta: float) -> void:
		var o: Variant = s.fx.units.by_id.get(u.id)
		if o != null:
			o.n.position.y -= tall * (1.0 - smoothstep(-0.25, 0.9, age / seconds)))
	s.fx.later(seconds, func() -> void: press(s, u, 0.14))


## Who comes up, or bursts, hurts who stands there.
static func bursts(s: S, at: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.film(S.SPLASH, S.HUNGER, g + Vector3(0, 0.5, 0), r * 0.6, r * 1.05, 0.5)
	s.lay(S.WAVE, S.HUNGER, g, r * 0.4, r, 0.35, 7.0)
	horns(s, g, r * 0.75, 7, 0.5 * r, 0.6)
	s.fx.light(g + Vector3(0, 0.6, 0), S.color(S.HUNGER), 2.5, r * 2.0, 0.25)
	toss(s, at, r * 1.1, 0.5, 1)


## Spew: it throws its head from one side to the other, and what comes is black, thick and hot inside.
static func spews(s: S, u: RefCounted, to: Vector2, far: float, arc: float) -> void:
	var mouth: Vector3 = s.fx.body_of(u, 0.7)
	var mid: float = (to - u.pos).angle()
	var half := deg_to_rad(arc / 2.0)
	var n := 11 if arc < 200.0 else 20
	press(s, u, 0.16)
	s.fx.puff(s.fx.Looks.GLOW, mouth + Vector3(cos(mid), 0, sin(mid)) * u.r, Vector3.ZERO, 1.2, 1.7, 0.16, Color(1.0, 0.55, 0.35, 0.9))
	s.fx.light(mouth, S.color(S.HUNGER), 3.0, 7.0, 0.3)
	for i in n:
		var a: float = mid + lerpf(-half, half, (i + 0.5) / n)
		var d := Vector3(cos(a), 0, sin(a))
		var wait: float = 0.16 * i / n
		s.film(S.SPURT, S.SMOKE, mouth + d * (u.r * 0.7 + 1.1), 1.7, 2.9, 0.40, wait, d * far * 2.2, S.ALONG, 0.0, 2.6, 0.0, S.SMOKE, TAR)
		if i % 2 == 0: # hot inside
			s.film(S.SPURT, S.HUNGER, mouth + d * (u.r * 0.7 + 0.8), 0.7, 1.2, 0.26, wait, d * far * 2.2, S.ALONG, 0.0, 2.6, 0.0, S.HUNGER, Color(0.85, 0.5, 0.5))
		for k in 3: # the nearer, the sooner
			var q: float = u.r + (far - 0.7) * (0.28 + 0.33 * k) * s.fx._rng.randf_range(0.88, 1.08)
			var p: Vector3 = s.fx.land_at(u.pos + Vector2(d.x, d.z) * q)
			var fly := 0.07 + 0.08 * k
			s.film(S.SPLASH, S.SMOKE, p + Vector3(0, 0.25, 0), 0.7 + 0.25 * k, 1.3 + 0.35 * k, 0.48, wait + fly, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, TAR)
			s.stain(S.EARTH, p, 0.70 + 0.30 * k, 4.0, a + k, wait + fly, Color(0.34, 0.20, 0.25, 0.95))
			embers(s, p, 0.5, 1, wait + fly)
			if k == 2 and i % 2 == 0:
				s.film(S.DIRT, S.DUST, p, 0.7, 1.1, 0.5, wait + fly, d * 1.2, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	for o: RefCounted in s.fx.world.near(u.pos, far + u.r, 1 - u.team):
		if not o.structure and absf(angle_difference(mid, (o.pos - u.pos).angle())) < half + 0.1:
			s.fx.later(0.14, func() -> void:
				if o.hp > 0.0 and not s.flying.has(o.id) and not o.air and not o.d.has("rail"):
					s.hop(o, 0.24, 0.35 / maxf(1.0, o.r * 1.5)))


## Swallow: under the prey the land shuts like a mouth; what it was goes down the throat, and one sees it go down.
static func swallows(s: S, u: RefCounted, at: Vector2, big := 1.0) -> void:
	var g: Vector3 = s.fx.land_at(at)
	var r := 1.5 * big
	s.lay(S.MAW, S.HUNGER, g, r * 1.0, r * 1.15, 1.1, 11.0, 0.0, s.fx.luck() * TAU)
	horns(s, g, r * 0.95, 9, 2.1 * big, 0.62, 0.0, true)
	s.lay(S.LIGHT, S.HUNGER, g, r * 1.2, r * 1.9, 0.5, 9.0, 0.0, 0.0, Color(1, 1, 1, 0.35))
	s.film(S.DIRT, S.DUST, g, r * 0.8, r * 1.3, 0.55, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	s.film(S.SPLASH, S.HUNGER, g + Vector3(0, 0.9 * big, 0), r * 0.6, r * 1.2, 0.45, 0.24)
	s.fx.sparks(g + Vector3(0, 1.0, 0), Vector3.UP, 8, 4.0, Color(1.0, 0.5, 0.28), 0.24)
	for i in 5: # torn off, into its mouth
		var from: Vector3 = g + s.fx.spread(r * 0.4, 1.2)
		gob(s, from, s.fx.body_of(u, 0.75), 0.3 + 0.22 * i, 0.62 - 0.06 * i, 0.24, 0.24 + 0.03 * i)
	s.fx.later(0.48, func() -> void:
		if u.hp > 0.0:
			press(s, u, -0.20)
			embers(s, s.fx.body_of(u, 0.8), 0.5, 6))


## Famine: for as long as it lasts a mouth as wide as it pulls goes with it, and everything runs inwards.
static func famine(s: S, u: RefCounted, going: Callable, r: float) -> void:
	var g0: Vector3 = s.fx.land_at(u.pos)
	var seed_: float = s.fx.luck()
	skirt(s, g0, r * 0.55)
	plates(s, g0, u.r + 1.2, 9, 1.0, 6.5)
	press(s, u, 0.30)
	toss(s, u.pos, r, 0.5, 1 - u.team)
	var state := {"up": 0.0, "was": 0.0}
	s.fx.during(0.0, 20.0, func(age: float, delta: float) -> void:
		var on: bool = going.call() and u.hp > 0.0
		state.up = move_toward(state.up, 1.0 if on else 0.0, delta * (5.0 if on else 3.0))
		var up: float = state.up
		if up <= 0.0:
			return
		var g: Vector3 = s.fx.land_at(Vector2(s.fx.body_of(u, 0.0).x, s.fx.body_of(u, 0.0).z))
		s.lay_now(S.BURNT, S.EARTH, g, r * 1.08 * up, 0.1, 9.0, -age * 0.25, Color(0.16, 0.08, 0.11, 0.50 * up), seed_)
		s.lay_now(S.MAW, S.HUNGER, g, (u.r + 1.9) * up, 0.10, 15.0, -age * 0.9, Color.WHITE, seed_)
		for i in 18: # its horns stand round the edge and bite inwards, one after the other
			var a: float = TAU * i / 18.0 - age * 0.35
			var bite: float = 0.5 + 0.5 * sin(age * 5.0 - i * TAU / 6.0)
			var size: float = (1.25 + 0.35 * (i % 3)) * up
			var b := Basis(Vector3.UP, -a) * Basis(Vector3.BACK, 0.25 + 0.55 * bite) * Basis.from_scale(Vector3.ONE * maxf(size, 0.02))
			s.body("horn", S.HUNGER, s.fx.land_at(Vector2(g.x + cos(a) * r, g.z + sin(a) * r)) - Vector3(0, 0.1, 0), b, 0.0, 0.02)
		state.was += delta
		while state.was > 0.05 and on: # earth and embers, in a spiral
			state.was -= 0.05
			var a: float = s.fx.luck() * TAU
			var from: Vector3 = g + Vector3(cos(a), 0, sin(a)) * r * s.fx._rng.randf_range(0.6, 0.98) + Vector3(0, 0.3, 0)
			var goal := Vector3(g.x - from.x, 0, g.z - from.z).rotated(Vector3.UP, 0.35)
			s.film(S.PUFF, S.DUST, from, 0.55, 0.25, 0.55, 0.0, goal * 1.9, S.FACE, 0.0, 0.6, 0.0, S.SMOKE, SOIL)
			s.fx.puff(s.fx.Looks.SPARK, from + Vector3(0, 0.3, 0), goal * 2.1, 0.07, 0.04, 0.5, Color(1.0, 0.5, 0.28), 0.0, 0.5, 0.0, 0.5))


## It is larger now: horns break out round it, and light comes from under its skin.
static func grows(s: S, u: RefCounted) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0)
	var r: float = u.r + 1.1
	s.fire_up(u)
	s.fx.during(0.0, 0.7, func(_age: float, _delta: float) -> void: s.fire_up(u))
	s.lay(S.LIGHT, S.HUNGER, g, r * 1.2, r * 2.0, 0.7)
	s.lay(S.MAW, S.HUNGER, g, r, r * 1.25, 1.3, 13.0, 0.0, s.fx.luck() * TAU)
	horns(s, g, r * 1.15, 12, 1.5, 0.9, 0.05)
	skirt(s, g, r, 0.05)
	embers(s, g, r, 16)
	press(s, u, -0.26)


## Its jaws: two rows of red horns shut on the prey, black spray, a clap of ember.
static func bites(s: S, u: RefCounted, b: Vector3, way: Vector3, wait: float) -> void:
	var size: float = s.fx.units.by_id[u.id].n.scale.x if s.fx.units.by_id.has(u.id) else 1.0
	var side := way.cross(Vector3.UP).normalized()
	s.fx.during(maxf(0.0, wait - 0.09), 0.26, func(age: float, _delta: float) -> void:
		var shut := smoothstep(0.0, 0.09, age)
		var gone := smoothstep(0.26, 0.17, age)
		for i in 5:
			var x: float = (i - 2) * 0.38 * size
			for up: float in [1.0, -1.0]:
				var p := b + side * (x + 0.07 * up) + Vector3(0, up * (1.35 - 0.75 * shut) * size, 0)
				var tall: float = (0.92 - 0.10 * absf(i - 2)) * size * gone
				s.body("horn", S.HUNGER, p, Basis(way, PI if up > 0.0 else 0.0) * Basis.from_scale(Vector3.ONE * maxf(tall, 0.01)), 0.0, 0.05))
	s.film(S.SPLASH, S.HUNGER, b, 0.7 * size, 1.4 * size, 0.40, wait, way * 2.0, S.FACE, s.fx.luck() * TAU, 2.0, 0.0, S.SMOKE, Color(0.8, 0.6, 0.6))
	s.film(S.SPURT, S.SMOKE, b + way * 0.5, 0.8 * size, 1.5 * size, 0.32, wait, way * 5.0, S.ALONG, 0.0, 3.0, 0.0, S.SMOKE, TAR)
	s.fx.sparks(b, way, 4, 3.5, Color(1.0, 0.5, 0.28), wait)


## What fell goes into it.
static func fed(s: S, from: Vector2, u: RefCounted, wait := 0.0) -> void:
	var a: Vector3 = s.fx.land_at(from, 0.5)
	var b: Vector3 = s.fx.body_of(u, 0.7)
	var far := a.distance_to(b)
	gob(s, a, b, 0.5 + far * 0.10, 0.46, 0.32, 0.22 + wait)
	s.film(S.SPLASH, S.HUNGER, b, 0.3, 0.65, 0.32, 0.54 + wait)


## Ore that was in the dead: nuggets jump out, hang for a moment and fly to it.
static func pays(s: S, from: Vector2, u: RefCounted, n: int) -> void:
	var a: Vector3 = s.fx.land_at(from, 0.3)
	for i in n:
		var out: Vector3 = a + s.fx.spread(0.9, 0.0) + Vector3(0, 0.9 + 0.4 * s.fx.luck(), 0)
		var spin: float = s.fx.luck() * TAU
		var hang: float = 0.34 + 0.05 * i
		s.fx.during(0.0, hang + 0.34, func(age: float, _delta: float) -> void:
			var p := a.lerp(out, 1.0 - pow(1.0 - minf(1.0, age / 0.22), 3.0))
			var k := clampf((age - hang) / 0.34, 0.0, 1.0)
			if k > 0.0:
				p = p.lerp(s.fx.body_of(u, 0.7), k * k) + Vector3(0, 1.2 * sin(PI * k) * (1.0 - k), 0)
			s.body("rock", S.SUN, p, Basis.from_euler(Vector3(age * 9.0, spin + age * 7.0, 0)).scaled(Vector3.ONE * 0.52 * (1.0 - 0.4 * k)), 0.25, 0.08))
		s.fx.later(hang + 0.33, func() -> void:
			if u.hp > 0.0:
				s.fx.puff(s.fx.Looks.GLOW, s.fx.body_of(u, 0.7), Vector3.ZERO, 0.5, 0.8, 0.14, Color(1.0, 0.80, 0.40, 0.8)))


## It digs itself away: a mouth opens under it, slowly, and it goes down into it. `going`: whether it still does.
static func digs(s: S, u: RefCounted, wait: float, going: Callable) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	var r: float = u.r + 1.3
	var seed_: float = s.fx.luck()
	var state := {"was": 0.0}
	s.fx.during(0.0, wait, func(age: float, delta: float) -> void:
		if not going.call():
			return
		var k: float = age / wait
		s.lay_now(S.MAW, S.HUNGER, g, r * (0.4 + 0.6 * sqrt(k)), 0.02 + 0.10 * k, 13.0, -age * 0.8, Color.WHITE, seed_)
		state.was += delta
		if state.was > 0.16:
			state.was = 0.0
			s.film(S.DIRT, S.DUST, g + s.fx.spread(r * 0.7, 0.0), 0.6, 1.3, 0.5, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
		var o: Variant = s.fx.units.by_id.get(u.id)
		if o != null:
			o.n.position.y -= s.fx.units.tall(u) * 1.1 * (0.15 * k + 0.85 * smoothstep(1.0 - 0.35 / wait, 1.0, k)))


## And comes up at the other end, its company behind it.
static func home(s: S, u: RefCounted, from: Vector2, to: Vector2) -> void:
	var a: Vector3 = s.fx.land_at(from)
	s.lay(S.MAW, S.HUNGER, a, u.r + 1.3, u.r + 1.3, 1.3, 13.0)
	s.film(S.DIRT, S.DUST, a, 1.6, 2.6, 0.7, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	lands(s, u, to, 2.6)
	_comes_up(s, u, 0.30)


# --- its four powers in an ordinary game ---

static func cast_p_call(s: S, _u: Variant, e: Dictionary) -> void: # who comes is drawn by risen()
	var g: Vector3 = s.fx.land_at(e.pos)
	s.lay(S.CRACKS, S.HUNGER, g, 2.0, 4.2, 2.6, 11.0, 0.0, s.fx.luck() * TAU)
	skirt(s, g, 2.4)


static func cast_p_drool(s: S, _u: Variant, e: Dictionary) -> void:
	for i in 9:
		var p: Vector3 = s.fx.land_at(e.pos + Vector2.from_angle(i * 2.4) * 5.0 * sqrt((i + 0.5) / 9.0))
		s.stroke(S.EARTH, p + Vector3(-0.8, 11, -0.6), p, 0.03, 0.26, 0.24, 0.04 * i, 0, 0.14, 0.0, TAR)
		s.film(S.SPLASH, S.SMOKE, p + Vector3(0, 0.25, 0), 0.8, 1.6, 0.5, 0.04 * i + 0.14, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, TAR)


static func cast_p_gorge(s: S, _u: Variant, _e: Dictionary) -> void:
	var h: RefCounted = _it(s)
	if h != null:
		grows(s, h)
		for i in 7:
			var a := TAU * i / 7.0
			gob(s, s.fx.land_at(h.pos + Vector2.from_angle(a) * 4.0, 0.4), s.fx.body_of(h, 0.75), 1.0, 0.55, 0.34, 0.05 * i)


static func cast_p_famine(s: S, _u: Variant, _e: Dictionary) -> void:
	var h: RefCounted = _it(s)
	if h != null: # nothing is dragged here, so the ring stays close
		famine(s, h, func() -> bool: return h.buff("famine"), h.r + 2.6)


static func _it(s: S) -> RefCounted:
	var h: RefCounted = s.fx.world.unit(s.fx.world.players[0].hero)
	return h if h != null and h.hp > 0.0 and s.fx.units.by_id.has(h.id) and s.fx.sees(h.pos) else null


# --- who is under it ---

## Soft: black spittle hangs on him. Who could be swallowed now has a small mouth open under his feet.
static func state_soft(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	var g := Vector3(at.x, s.fx.ground.height_at(Vector2(at.x, at.z)) if not u.air else at.y, at.z)
	var p: RefCounted = s.fx.world.players[0]
	var ready: bool = u.hp < u.hp_max * s.fx.world.swallows(p) and not s.fx.world.firm(u)
	if ready:
		s.lay_now(S.MAW, S.HUNGER, g, u.r + 0.42 + 0.06 * sin(s.fx.now * 7.0), 0.06, 9.0, s.fx.now * 0.8 + u.id, Color.WHITE, fposmod(u.id * 0.37, 1.0), u.air)
	else:
		s.lay_now(S.WET, S.HUNGER, g, u.r + 0.22, 0.4, 7.0, float(u.id), Color(0.45, 0.30, 0.34, 0.95), fposmod(u.id * 0.37, 1.0), u.air)
	if s.fx.luck() < delta * 3.0:
		s.fx.puff(s.fx.Looks.DROP, at + s.fx.spread(u.r, s.fx.units.tall(u) * 0.8), Vector3(0, 0.2, 0), 0.10, 0.06, 0.6, Color(0.20, 0.04, 0.06), 6.0, 1.0)


## Everybody of his bites to heal: an ember smokes off him.
static func state_famine(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	if s.fx.luck() < delta * 4.0:
		s.fx.puff(s.fx.Looks.SPARK, at + s.fx.spread(u.r * 0.7, s.fx.units.tall(u)), Vector3(0, 1.6, 0), 0.07, 0.03, 0.7, Color(1.0, 0.45, 0.25), 0.0, 0.8, 0.0, 0.3)
