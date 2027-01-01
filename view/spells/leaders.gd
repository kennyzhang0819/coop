extends RefCounted
## What the three commanders call for and what their nodes change about it, docs/commanders.md. See view/fx_spells.gd for the kit;
## what lasts on units and round heroes is in view/fx_leaders.gd.

const S := preload("res://view/fx_spells.gd")
const GREEN := Color(0.42, 0.72, 0.28)
const DROPS := 0.24 # seconds the Standard falls


# --- the Marshal ---

## The Standard comes down and bites into the ground: earth and stones fly, its cloth drops, and the warmth goes out once.
static func cast_p_standard(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	var r: float = s.fx.world.Defs.POWERS.p_standard.r
	var dust: Color = s.dust_tint(g)
	s.lay(S.BURNT, S.EARTH, g, 0.3, 1.4, DROPS, 9.0, 0.0, 0.0, Color(0.25, 0.25, 0.35, 0.6))
	s.stroke(S.SUN, g + Vector3(0, 17, 0), g + Vector3(0, 4, 0), 0.02, 0.34, 0.30, 0.0, 0, 0.16, 0.7)
	s.film(S.DIRT, S.DUST, g, 1.3, 2.0, 0.62, DROPS, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, dust)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), 1.2, 3.4, 0.85, DROPS, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, dust)
	s.lay(S.CRACKS, S.EARTH, g, 1.9, 2.1, 5.0, 9.0, DROPS, s.fx.luck() * TAU)
	s.lay(S.LIGHT, S.SUN, g, 2.5, r, 0.8, 9.0, DROPS + 0.10)
	s.fx.throw_(s.fx.chips, g + Vector3(0, 0.2, 0), 12, Vector3.UP * 0.8, 4.6, 0.15, s.fx.earth(g) * 0.75, 0.0, DROPS)
	s.fx.light(g + Vector3(0, 1, 0), S.color(S.SUN), 3.0, 8.0, 0.4, DROPS)


static func area_standard(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, lasts: float, _delta: float) -> void:
	s.fx.leaders.banner(z, at, r, lasts - left, left)


static func over_standard(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), 0.7, 1.9, 0.7, 0.0, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.fx.sparks(g + Vector3(0, 2.0, 0), Vector3.UP, 8, 2.6, Color(1.0, 0.8, 0.4))


## Hot Landing: the pod comes down in fire, out to two cells.
static func hot_landing(s: S, at: Vector2, wait: float) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.lay(S.LIGHT, S.FIRE, g, 2.0, 2.8, 0.45, 9.0, wait)
	s.lay(S.WAVE, S.FIRE, g, 0.6, 2.1, 0.38, 7.0, wait)
	s.lay(S.BURNT, S.EARTH, g, 1.5, 1.6, 5.0, 9.0, wait, s.fx.luck() * TAU, Color(0.55, 0.5, 0.55, 0.62))
	for i in 7: # tongues that run out over the ground
		var a: float = TAU * (i + 0.5 * s.fx.luck()) / 7.0
		var d := Vector3(cos(a), 0.12, sin(a))
		s.film(S.FLAME, S.FIRE, g + d * 0.9, 0.55, 0.85, 0.50, wait + 0.02 * i, d * 3.0, S.FACE, 0.0, 3.0)
	s.fx.light(g + Vector3(0, 0.6, 0), S.color(S.FIRE), 3.0, 5.0, 0.3, wait)


## Tar Rain: what bursts is black and sticks.
static func tar(s: S, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	var black := Color(0.42, 0.36, 0.40)
	s.stroke(S.SMOKE, g + Vector3(-3.5, 15, -2.5), g, 0.05, 0.30, 0.22, 0.0, 0, 0.13, 0.0, Color(0.6, 0.55, 0.6))
	s.flash(g + Vector3(0, 0.4, 0), e.r * 0.8, S.FIRE, 0.13)
	s.film(S.SPLASH, S.EARTH, g + Vector3(0, 0.3, 0), e.r * 0.9, e.r * 1.35, 0.5, 0.14, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, black)
	s.film(S.BLAST, S.FIRE, g + Vector3(0, 0.4, 0), e.r * 0.45, e.r * 0.65, 0.6, 0.14, Vector3(0, 0.8, 0))
	s.stain(S.EARTH, g, e.r * 0.95, 4.5, s.fx.luck() * TAU, 0.14, Color(0.36, 0.30, 0.36, 0.94))


static func cast_p_barrage(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	var r: float = s.fx.world.Defs.POWERS.p_barrage.r
	s.lay(S.COG, S.SUN, g, r * 1.5, r, 0.6, 26.0, 0.0, 0.0, Color.WHITE, 0.8)


# --- the Shepherd ---

## Honey wells up in the middle and runs out to its edge.
static func cast_p_honey(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	var r: float = s.fx.world.Defs.POWERS.p_honey.r
	s.film(S.SPLASH, S.SUN, g + Vector3(0, 0.5, 0), 1.3, 2.6, 0.6, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(0.98, 0.86, 0.72))
	s.lay(S.LIGHT, S.SUN, g, 2.0, r, 0.7)
	for i in 9:
		var w := i * 2.4
		var p: Vector3 = s.fx.land_at(e.pos + Vector2.from_angle(w) * r * sqrt((i + 0.5) / 9.0) * 0.85)
		s.film(S.SPLASH, S.SUN, p + Vector3(0, 0.15, 0), 0.4, 0.8, 0.45, 0.06 + 0.03 * i, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(0.98, 0.86, 0.72))


## Bees over it: they wander from place to place, hang there, and go on.
static func area_honey(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, lasts: float, delta: float) -> void:
	var k := clampf((lasts - left) * 1.5 - 0.4, 0.0, 1.0) * clampf(left * 1.5, 0.0, 1.0)
	if k <= 0.0:
		return
	for i in 9:
		var t: float = s.fx.now * (0.34 + 0.05 * (i % 4)) + i * 1.7
		var f := smoothstep(0.25, 0.85, fposmod(t, 1.0))
		var p := _bloom_of(z, i, int(floor(t)), r).lerp(_bloom_of(z, i, int(floor(t)) + 1, r), f)
		var q := _bloom_of(z, i, int(floor(t)), r).direction_to(_bloom_of(z, i, int(floor(t)) + 1, r))
		var h: float = 0.75 + 0.9 * sin(PI * f) + 0.10 * sin(s.fx.now * 7.0 + i * 2.0) + 2.5 * (1.0 - k)
		var on: Vector3 = s.fx.land_at(p, h)
		s.body("bee", S.SUN, on, Basis(Vector3.UP, -q.angle()) * Basis(Vector3.BACK, -PI / 2.0) * Basis.from_scale(Vector3.ONE * 0.52), 0.0, 0.04)
		var beat: float = 0.5 + 0.35 * sin(s.fx.now * 55.0 + i)
		for side: float in [-1.0, 1.0]:
			s.body("leaf", S.STEAM, on + Vector3(0, 0.10, 0), Basis(Vector3.UP, -q.angle() + side * 1.9) * Basis(Vector3.BACK, -1.1 + beat).scaled(Vector3.ONE * 0.34), 0.5, 0.25)
	if s.fx.luck() < delta * 5.0: # it spits where a bubble bursts
		var p: Vector3 = at + s.fx.spread(r * 0.75, 0.0)
		for i in 3:
			s.fx.puff(s.fx.Looks.DROP, p, s.fx.spread(1.0, 0.0) + Vector3(0, 2.4, 0), 0.10, 0.06, 0.55, Color(1.0, 0.74, 0.24), 8.0, 0.6)


static func _bloom_of(z: Dictionary, i: int, n: int, r: float) -> Vector2:
	var a := fposmod(sin(i * 12.9 + n * 78.2) * 437.5, 1.0) * TAU
	return z.pos + Vector2.from_angle(a) * r * 0.85 * sqrt(fposmod(sin(i * 39.3 + n * 11.1) * 437.5, 1.0))


static func over_honey(s: S, z: Dictionary) -> void:
	for i in 7:
		s.stain(S.SUN, s.fx.land_at(z.pos + Vector2.from_angle(i * 2.4) * z.r * sqrt(i / 7.0) * 0.6), 0.5 + 0.12 * (i % 3), 2.5, i * 1.3, 0.0, Color(0.85, 0.70, 0.55, 0.9))


## Endless Tide: a den breaks open, for nothing.
static func tide(s: S, den: RefCounted) -> void:
	var g: Vector3 = s.fx.land_at(den.pos)
	s.lay(S.WAVE, S.BONE, g, den.r, den.r + 2.6, 0.6, 9.0)
	for i in 2:
		var p: Vector3 = s.fx.land_at(den.pos + Vector2.from_angle(1.0 + i * 1.3) * (den.r + 0.7))
		s.lay(S.HOLE, S.EARTH, p, 0.5, 0.9, 2.6, 9.0, 0.08 * i)
		s.film(S.DIRT, S.DUST, p, 0.8, 1.3, 0.6, 0.08 * i, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(p))
		s.lay(S.CLAWS, S.BONE, p, 1.2, 1.3, 0.5, 3.0, 0.12 + 0.08 * i, i * 0.7)


## Something Inside: the body opens and two get out.
static func inside(s: S, at: Vector2) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.film(S.SPLASH, S.BILE, g + Vector3(0, 0.6, 0), 0.9, 1.7, 0.55, 0.05)
	s.fx.throw_(s.fx.splints, g + Vector3(0, 0.5, 0), 7, Vector3.UP * 0.6, 3.6, 0.13, Color(0.62, 0.36, 0.18), 0.0, 0.05, 1.5)


## Feast: what fell goes to him, a red band through the air.
static func feast(s: S, from: Vector2, h: RefCounted) -> void:
	var a: Vector3 = s.fx.land_at(from, 0.5)
	s.lob(S.BLOOD, a, s.fx.body_of(h, 0.7), 1.1, 0.16, 0.30, 0.20, 0.15)
	s.film(S.SPLASH, S.BLOOD, s.fx.body_of(h, 0.7), 0.3, 0.7, 0.35, 0.46)


# --- the Gardener ---

## Who would have died is shut in a bud, and the bud opens. `oath`: and it strikes out, three cells far.
static func saved(s: S, u: RefCounted, oath: bool) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0)
	var tall: float = s.fx.units.tall(u)
	var wide: float = u.r * 2.6 + 0.9
	s.stand("bud", S.LEAF, g, Basis(Vector3.UP, u.id).scaled(Vector3(wide, tall * 1.3 + 0.4, wide)), 0.42, 0.0, 0.10, 0.1)
	s.flash(g + Vector3(0, tall * 0.6, 0), u.r + 0.9, S.SUN, 0.34)
	s.lay(S.PETALS, S.SUN, g, u.r + 0.5, u.r + 1.7, 0.75, 9.0, 0.32, 0.0, Color.WHITE, 0.0, u.air)
	s.petals(g + Vector3(0, tall * 0.5, 0), Color(1.0, 0.82, 0.35), 10, 3.2, 0.15, 0.34, 2.4)
	if oath:
		var h: Vector3 = s.fx.land_at(u.pos)
		s.lay(S.CORONA, S.SUN, h, 2.2, 3.1, 0.6, 16.0, 0.34)
		s.fx.light(h + Vector3(0, 1, 0), S.color(S.SUN), 3.0, 6.0, 0.35, 0.34)


static func cast_p_sunbeam(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.lay(S.LIGHT, S.SUN, g, 3.0, 6.0, 0.6)
	s.lay(S.CORONA, S.SUN, g, 3.0, 5.0, 0.9, 20.0, 0.0, 0.0, Color(1, 1, 1, 0.8), 0.5)


## The great ray is sent elsewhere: a small sun waits there, and a dotted way leads to it.
static func beam_goes(s: S, z: Dictionary, at: Vector3, k: float) -> void:
	var far: float = z.pos.distance_to(z.to)
	if far < 0.4:
		return
	var goal: Vector3 = s.fx.land_at(z.to)
	s.lay_now(S.CORONA, S.SUN, goal, (1.5 + 0.2 * sin(s.fx.now * 6.0)) * k, 0.3, 14.0, s.fx.now * 1.2)
	var way: Vector2 = (z.to - z.pos) / far
	var t: float = fposmod(s.fx.now * 1.6, 1.0)
	for i in mini(9, int(far / 1.1)):
		var p: Vector2 = z.to - way * ((i + 1.0 - t) * 1.1 + 1.2)
		if (p - z.pos).dot(way) > 0.5:
			s.stroke_now(S.SUN, s.fx.land_at(p, 0.08), s.fx.land_at(p + way * 0.55, 0.08), 0.03, 0.11, 0, 0.5)
	if s.fx.luck() < 0.3: # and the ground stays burnt behind it
		s.lay(S.BURNT, S.EARTH, at, 2.0, 2.0, 6.0, 9.0, 0.0, s.fx.luck() * TAU, Color(0.8, 0.6, 0.4, 0.45))
