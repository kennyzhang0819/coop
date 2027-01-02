extends RefCounted
## The Long Hunger: whatever it does, a mouth opens. Horns stand up in a ring, teeth turn inwards, embers lie far down; black, red, ember, and
## nothing violet. Weight without moving the camera: a shade before the blow, plates of the land thrown up, who stands near leaves the ground for a
## moment, and the body itself gives way. See view/fx_spells.gd and docs/effects.md.

const S := preload("res://view/fx_spells.gd")
const SOIL := Color(0.74, 0.60, 0.56) # its dust is earth from below, dark, whatever grows on top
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
	for i in 9: # dark smoke torn off behind it, and a red thread in it
		var k := (i + 0.5) / 9.0
		var p: Vector3 = a.lerp(b, k) + Vector3(0, 4.0 * k * (1.0 - k) * high + u.r * 0.6, 0) + s.fx.spread(u.r * 0.4, 0.3)
		s.film(S.PUFF, S.SMOKE, p, u.r * 0.55, u.r * 1.0, 0.50, air * k + 0.04, way * 0.16, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(0.55, 0.48, 0.54))
	s.lob(S.BLOOD, a + Vector3(0, u.r * 0.7, 0), b + Vector3(0, u.r * 0.7, 0), high, 0.10, air, 0.16)
	s.lay(S.BURNT, S.EARTH, b, r * 0.25, r * 0.95, air + 0.04, 9.0, 0.0, 0.0, Color(0.12, 0.08, 0.10, 0.75)) # its shade comes first
	s.fx.later(air - 0.02, func() -> void: lands(s, u, to, r))


## It is down: the land breaks open as a mouth, horns stand out of it, plates fly, and everybody near is lifted.
static func lands(s: S, u: RefCounted, to: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(to)
	s.fx.puff(s.fx.Looks.GLOW, g + Vector3(0, 0.5, 0), Vector3.ZERO, r * 1.5, r * 1.9, 0.10, Color(1.0, 0.66, 0.44, 0.9))
	s.lay(S.LIGHT, S.HUNGER, g, r * 1.3, r * 1.9, 0.55)
	s.lay(S.CRACKS, S.HUNGER, g, r * 1.05, r * 1.25, 3.6, 13.0, 0.0, s.fx.luck() * TAU)
	s.lay(S.MAW, S.HUNGER, g, r * 0.75, r * 0.98, 2.8, 13.0, 0.02, s.fx.luck() * TAU)
	horns(s, g, r * 0.90, 11, 2.0 * r / 2.5, 1.25, 0.03)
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


# --- its powers in an ordinary game ---

static func cast_p_call(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.lay(S.CLAWS, S.BLOOD, g, 1.0, 4.5, 0.9, 3.0)
	s.lay(S.WAVE, S.BLOOD, g, 1.0, 5.0, 0.6, 9.0)


static func cast_p_drool(s: S, _u: Variant, e: Dictionary) -> void:
	for i in 9:
		var p: Vector3 = s.fx.land_at(e.pos + Vector2.from_angle(i * 2.4) * 5.0 * sqrt((i + 0.5) / 9.0))
		s.film(S.SPLASH, S.CORAL, p + Vector3(0, 0.2, 0), 0.5, 1.1, 0.5, 0.05 * i)


static func cast_p_gorge(s: S, _u: Variant, _e: Dictionary) -> void:
	_round_it(s, S.LIGHT)


static func cast_p_famine(s: S, _u: Variant, _e: Dictionary) -> void:
	_round_it(s, S.RAYS)


static func _round_it(s: S, shape: int) -> void:
	var h: RefCounted = s.fx.world.unit(s.fx.world.players[0].hero)
	if h == null:
		return
	var g: Vector3 = s.fx.land_at(h.pos)
	s.lay(shape, S.BLOOD, g, 6.0, 1.0, 0.8, 12.0)
	s.spikes("fang", S.BLOOD, g, h.r + 1.4, 9, 1.5, 0.9, 0.1, 0.6, 1.1)
