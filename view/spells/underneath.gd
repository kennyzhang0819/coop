extends RefCounted
## Underneath: threads run under the land, and where they meet a cap comes up that is lit from below. Black green and acid green; slow, soft, and
## never one alone. See view/fx_spells.gd for the kit, docs/effects.md.

const S := preload("res://view/fx_spells.gd")
const W := preload("res://view/spells/weight.gd")
const SOIL := Color(0.52, 0.50, 0.42)
const GLIMMER := Color(0.78, 1.0, 0.30)


# --- what its skills are made of ---

## Strands that run along the land from one place to another, with light going through them.
static func threads(s: S, from: Vector2, to: Vector2, n: int, life: float, wait := 0.0, wide := 0.10) -> void:
	var way := to - from
	var side := way.orthogonal().normalized()
	var steps := clampi(int(way.length() / 0.55), 4, 16)
	for i in n:
		var was: Vector3 = s.fx.land_at(from, 0.05)
		var off: float = (i - (n - 1) * 0.5) * 0.5
		for k in range(1, steps + 1):
			var q := k / float(steps)
			var p: Vector3 = s.fx.land_at(from + way * q + side * (off * sin(PI * q) * 1.6 + 0.20 * sin(q * 11.0 + i * 2.3) * sin(PI * q)), 0.05)
			var when: float = wait + 0.16 * q
			s.stroke(S.HUMUS, was, p, wide * (1.2 - 0.6 * q), wide * (1.2 - 0.6 * (q + 0.1)), life - 0.1 * q, when, 3)
			s.stroke(S.SPORE, was, p, wide * 0.5, wide * 0.5, 0.20, when + 0.02, 3, 0.0, 0.6)
			was = p


## A cap comes out of the land on its stem, sways, and goes back. `tall`: metres.
static func cap(s: S, g: Vector3, tall: float, life: float, wait := 0.0, glow := 0.0) -> void:
	s.stand("mushroom", S.HUMUS, g - Vector3(0, 0.04, 0), Basis(Vector3.UP, s.fx.luck() * TAU) * Basis(Vector3.BACK, 0.16 * (s.fx.luck() - 0.5)) * Basis.from_scale(Vector3(tall, tall, tall) * Vector3(1.05, 1.0, 1.05)), life, wait, 0.20, glow)


## A slow cloud: dark above, and light in its belly.
static func cloud(s: S, g: Vector3, r: float, life: float, wait := 0.0, n := 5) -> void:
	s.lay(S.LIGHT, S.SPORE, g, r * 0.9, r * 1.5, life, 9.0, wait)
	for i in n:
		var a: float = TAU * (i + s.fx.luck()) / n
		var p := g + Vector3(cos(a), 0, sin(a)) * r * 0.45
		s.film(S.PUFF, S.SPORE, p + Vector3(0, 0.25, 0), r * 0.25, r * 0.50, life * 0.8, wait + 0.03 * i, Vector3(cos(a), 0.3, sin(a)) * r * 0.5, S.FACE, 0.0, 1.8, 0.0, S.SMOKE, Color(1, 1, 1, 0.34))
		s.film(S.PUFF, S.HUMUS, p + Vector3(0, 0.75, 0), r * 0.28, r * 0.58, life, wait + 0.05 + 0.03 * i, Vector3(cos(a) * r * 0.5, 0.55, sin(a) * r * 0.5), S.FACE, 0.0, 1.6, 0.0, S.SMOKE, Color(1, 1, 1, 0.40))


static func motes(s: S, g: Vector3, r: float, n: int, wait := 0.0) -> void:
	for i in n:
		s.fx.puff(s.fx.Looks.GLOW, g + s.fx.spread(r, 0.3), Vector3(0, s.fx._rng.randf_range(0.7, 1.6), 0) + s.fx.spread(0.3, 0.0), 0.16, 0.06, s.fx._rng.randf_range(0.9, 1.7), GLIMMER, 0.0, 0.5, 0.0, 0.0, wait + 0.3 * s.fx.luck())


# --- Q: the cap ---

static func throws(s: S, u: RefCounted, to: Vector2, wait: float, fly: float, r: float) -> void:
	var a: Vector3 = s.fx.body_of(u, 0.9)
	var b: Vector3 = s.fx.land_at(to)
	var big := 1.1 + 0.18 * r
	s.lay(S.BURNT, S.EARTH, b, r * 0.2, r * 0.6, wait + fly, 9.0, 0.0, 0.0, Color(0.10, 0.13, 0.08, 0.7))
	threads(s, u.pos, to, 2, 1.2, 0.0, 0.07)
	s.fx.during(wait, fly, func(age: float, _delta: float) -> void:
		var k := age / fly
		var p := a.lerp(b, k) + Vector3(0, 4.0 * k * (1.0 - k) * 3.2, 0)
		s.body("mushroom", S.HUMUS, p, Basis(Vector3.BACK, -7.0 * k) * Basis.from_scale(Vector3.ONE * big), 0.15, 0.03)
		s.fx.puff_now(s.fx.Looks.GLOW, p, big * 0.9, Color(GLIMMER, 0.55))
		if s.fx.luck() < 0.6:
			s.fx.puff(s.fx.Looks.GLOW, p, s.fx.spread(0.5, 0.3), 0.22, 0.08, 0.6, GLIMMER))


## It swells for a moment, and then it is everywhere.
static func cap_bursts(s: S, at: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.fx.puff(s.fx.Looks.GLOW, g + Vector3(0, 0.7, 0), Vector3.ZERO, r * 1.1, r * 1.5, 0.12, Color(0.90, 1.0, 0.55, 0.95))
	s.lay(S.GILLS, S.SPORE, g, r * 0.5, r * 1.05, 0.75, 17.0, 0.0, s.fx.luck() * TAU)
	s.lay(S.WEB, S.HUMUS, g, r * 1.2, r * 1.25, 2.6, 9.0, 0.02)
	s.film(S.SPLASH, S.SPORE, g + Vector3(0, 0.6, 0), r * 0.6, r * 1.05, 0.50, 0.0)
	cloud(s, g, r, 1.5, 0.05)
	W.skirt(s, g, r * 0.7, 0.02, SOIL)
	W.plates(s, g, r * 0.8, 6, 0.24 * r, 6.0)
	for i in 5: # its children stand there for a moment
		var a: float = TAU * (i + 0.4 * s.fx.luck()) / 5.0
		cap(s, s.fx.land_at(at + Vector2.from_angle(a) * r * 0.75), 0.55 + 0.35 * s.fx.luck(), 1.5, 0.10 + 0.05 * i, 0.1)
	motes(s, g, r, 10)
	s.fx.light(g + Vector3(0, 1, 0), S.color(S.SPORE), 4.0, r * 2.6, 0.35)
	W.toss(s, at, r * 1.25, 0.8, 1)


## One that comes down goes on from there, smaller in its bound.
static func hops_on(s: S, from: Vector2, to: Vector2, fly: float) -> void:
	W.gob(s, s.fx.land_at(from, 0.3), s.fx.land_at(to, 0.2), 1.6, 0.8, fly, 0.0, S.SPORE, Color.WHITE)


# --- W: roots ---

static func zone_roots(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	var life: float = (z.until - z.from) / 20.0
	s.lay(S.WEB, S.HUMUS, g, z.r * 1.02, z.r * 1.05, life + 0.5, 9.0)
	s.lay(S.LIGHT, S.SPORE, g, z.r * 0.6, z.r * 1.1, 0.7)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), z.r * 0.5, z.r * 1.1, 0.8, 0.0, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	for i in 16: # strands stand up out of the land, bent over like fingers
		var a := i * 2.4
		var p: Vector3 = s.fx.land_at(z.pos + Vector2.from_angle(a) * z.r * sqrt((i + 0.5) / 16.0))
		s.stand("thorn", S.HUMUS, p, S.leaning(a + PI, 0.5, 0.9 + 0.7 * s.fx.luck(), 0.75), life - 0.1 * s.fx.luck(), 0.10 * s.fx.luck(), 0.16)
	motes(s, g, z.r, 12)
	s.fx.light(g + Vector3(0, 0.8, 0), S.color(S.SPORE), 3.0, z.r * 2.0, 0.35)


## Strands have climbed up his legs and hold him.
static func state_rooted(s: S, u: RefCounted, at: Vector3, _tick: float, _delta: float) -> void:
	var g := Vector3(at.x, s.fx.ground.height_at(Vector2(at.x, at.z)), at.z)
	var high: float = s.fx.units.tall(u) * 0.55
	for i in 3:
		var a: float = i * 2.1 + u.id
		var was: Vector3 = g + Vector3(cos(a), 0, sin(a)) * (u.r + 0.45)
		for k in range(1, 4):
			var w := a + k * 0.9
			var p: Vector3 = g + Vector3(cos(w) * (u.r + 0.45 - 0.13 * k), high * k / 3.0, sin(w) * (u.r + 0.45 - 0.13 * k))
			s.stroke_now(S.HUMUS, was, p, 0.11 - 0.02 * k, 0.09 - 0.02 * k, 3, 0.0, Color(1.1, 1.2, 1.0))
			was = p
	s.lay_now(S.WET, S.SPORE, g, u.r + 0.30, 0.4, 7.0, float(u.id), Color(0.75, 0.85, 0.75, 0.85), fposmod(u.id * 0.37, 1.0))


# --- E: the ring ---

static func zone_ring(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.WEB, S.HUMUS, g, z.r * 1.05, z.r * 1.05, 2.2, 9.0)
	s.lay(S.GILLS, S.SPORE, g, z.r * 0.3, z.r, 0.8, 23.0)
	s.lay(S.LIGHT, S.SPORE, g, z.r * 0.5, z.r * 1.1, 0.8)


## Caps stand in a ring, large and small, one beside the other, and the air in it is full of light specks.
static func area_ring(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, lasts: float, delta: float) -> void:
	var age := lasts - left
	var n := int(r * 2.9)
	for i in n:
		var up := clampf((age - 0.03 * i) / 0.28, 0.0, 1.0)
		up = (1.0 + 2.2 * pow(up - 1.0, 3.0) + 1.2 * pow(up - 1.0, 2.0)) * clampf(left * 2.5 - 0.02 * i, 0.0, 1.0)
		if up <= 0.01:
			continue
		var luck := fposmod(sin(i * 12.9 + z.from) * 437.5, 1.0)
		var a := TAU * i / n
		var p: Vector3 = s.fx.land_at(Vector2(at.x, at.z) + Vector2.from_angle(a) * r * (0.94 + 0.06 * luck))
		var tall: float = (0.65 + 0.75 * luck) * up * (1.0 + 0.04 * sin(s.fx.now * 2.2 + i * 1.7))
		s.body("mushroom", S.HUMUS, p, Basis(Vector3.UP, i * 2.0) * Basis.from_scale(Vector3(tall * 1.1, tall, tall * 1.1)), 0.10, 0.02)
	s.lay_now(S.WEB, S.HUMUS, at, r * 1.02, 0.25 + 0.10 * fposmod(s.fx.now * 0.3, 1.0), 9.0, 0.0, Color(1, 1, 1, 0.45 * clampf(left, 0.0, 1.0)), fposmod(float(z.from) * 0.37, 1.0))
	if left > 0.5 and s.fx.luck() < delta * 16.0:
		motes(s, at, r * 0.95, 1)


# --- R: the great fruiting ---

static func fruits(s: S, at: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.lay(S.WEB, S.HUMUS, g, r * 1.4, r * 1.45, 4.0, 9.0)
	s.lay(S.GILLS, S.SPORE, g, r * 0.3, r * 1.1, 1.1, 27.0, 0.08)
	s.lay(S.LIGHT, S.SPORE, g, r * 0.8, r * 1.6, 1.4)
	cap(s, g, 3.4, 1.0, 0.04, 0.15)
	for i in 11:
		var a := i * 2.4
		var q := sqrt((i + 1.0) / 11.0)
		cap(s, s.fx.land_at(at + Vector2.from_angle(a) * r * q), lerpf(1.7, 0.9, q) * s.fx._rng.randf_range(0.8, 1.2), 1.6, 0.08 + 0.25 * q, 0.1)
	cloud(s, g, r * 1.0, 1.8, 0.12, 6)
	W.skirt(s, g, r * 0.6, 0.05, SOIL)
	W.plates(s, g, r, 7, 0.9, 7.5, 0.04)
	motes(s, g, r * 1.1, 26)
	s.fx.light(g + Vector3(0, 2.0, 0), S.color(S.SPORE), 6.0, r * 2.6, 0.9)
	W.toss(s, at, r * 1.1, 0.9, 1)


# --- its Puffs ---

## One pushes up.
static func sprouts(s: S, u: RefCounted) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	s.film(S.DIRT, S.DUST, g, 0.3, 0.55, 0.35, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, SOIL)
	s.lay(S.WEB, S.HUMUS, g, 1.2, 1.3, 1.4, 9.0)
	s.lay(S.LIGHT, S.SPORE, g, 0.8, 1.3, 0.6)
	W.rises(s, u, 0.30)


## One goes off: small, for there are many.
static func puffed(s: S, at: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.film(S.SPLASH, S.SPORE, g + Vector3(0, 0.4, 0), r * 0.5, r * 0.95, 0.42)
	s.lay(S.GILLS, S.SPORE, g, r * 0.4, r, 0.45, 11.0, 0.0, s.fx.luck() * TAU)
	s.film(S.PUFF, S.HUMUS, g + Vector3(0, 0.6, 0), r * 0.4, r * 0.8, 1.0, 0.05, Vector3(0, 0.6, 0), S.FACE, 0.0, 1.5, 0.0, S.SMOKE, Color(1, 1, 1, 0.7))
