extends RefCounted
## The Beasts: bone, claws, spit and dust. See view/fx_spells.gd.

const S := preload("res://view/fx_spells.gd")
const HEAVE := 0.3 # seconds until the toad lets go, `hit` of his clip `bile`


# --- the Pack Alpha ---

## He is seen to jump, and the land breaks where he comes down.
static func cast_leap(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.land_at(e.pos)
	var b: Vector3 = s.fx.land_at(u.buffs.leap.v.to if u.buffs.has("leap") else e.to)
	var air: float = s.fx.world.Defs.ABILITIES.leap.flight
	var r: float = s.fx.world.Defs.ABILITIES.leap.r
	var way := b - a
	s.hop(u, air, minf(2.6, 1.0 + way.length() * 0.2))
	s.film(S.RING, S.DUST, a + Vector3(0, 0.08, 0), 0.7, 1.5, 0.5, 0.0, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(a))
	s.lay(S.CLAWS, S.EARTH, a, 1.1, 1.1, 2.5, 3.0, 0.0, atan2(way.z, way.x) - PI / 2.0)
	var side := way.cross(Vector3.UP).normalized()
	for i in 3: # the air he tears
		var off := side * (i - 1) * 0.5 + Vector3(0, 0.5 + 0.25 * (i % 2), 0)
		s.lob(S.BONE, a + off, b + off, minf(2.6, 1.0 + way.length() * 0.2), 0.14 if i == 1 else 0.09, air, 0.20)
	s.fx.later(air - 0.02, func() -> void:
		s.lay(S.CRACKS, S.BONE, b, r * 0.98, r * 1.0, 3.0, 11.0, 0.0, s.fx.luck() * TAU, Color(1.0, 0.86, 0.66))
		s.lay(S.WAVE, S.BONE, b, r * 0.35, r * 1.02, 0.34, 7.0)
		s.film(S.RING, S.DUST, b + Vector3(0, 0.1, 0), r * 0.8, r * 1.22, 0.75, 0.03, Vector3.ZERO, S.FLAT, s.fx.luck() * TAU, 2.0, 0.0, S.SMOKE, s.dust_tint(b))
		s.spikes("rock", S.EARTH, b, r * 0.72, 9, 1.0, 1.3, 0.0, 0.5, 0.9)
		s.fx.throw_(s.fx.chips, b, 12, Vector3.UP * 0.9, 5.0, 0.12, s.fx.earth(b) * 0.8)
		s.fx.light(b, S.color(S.BONE), 2.5, r * 2.0, 0.2)
		s.fx.jolt(b, 0.2))


## Waves of breath that run as far as they frighten.
static func cast_roar(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	var r: float = s.fx.world.Defs.ABILITIES.roar.r
	var mouth: Vector3 = s.fx.tip_of(u)
	s.film(S.STAR, S.BONE, mouth, 0.7, 1.0, 0.25)
	for i in 3:
		s.lay(S.WAVE, [S.BONE, S.FIRE, S.BONE][i], g, 0.6, r * (1.0 - 0.03 * i), 0.62 + 0.05 * i, 9.0 + 2.0 * i, 0.13 * i)
	s.lay(S.RAYS, S.BONE, g, r * 0.25, r * 0.9, 0.45, 22.0, 0.05, 0.0, Color(1, 1, 1, 0.55))
	for i in 10:
		var a: float = TAU * (i + 0.5 * s.fx.luck()) / 10.0
		var d := Vector3(cos(a), 0, sin(a))
		s.film(S.PUFF, S.DUST, g + d * 1.2 + Vector3(0, 0.25, 0), 0.4, 0.9, 0.75, 0.05, d * r * 1.9, S.FACE, 0.0, 2.6, 0.0, S.SMOKE, s.dust_tint(g))
	s.fx.light(mouth, S.color(S.FIRE), 2.5, 5.0, 0.35)


# --- the Sporecap ---

## Three sacks are lobbed over; where they burst a mat spreads, as wide as it holds, and toadstools stand on it while it does.
static func cast_fungus(s: S, u: RefCounted, e: Dictionary) -> void:
	var ab: Dictionary = s.fx.world.Defs.ABILITIES.fungus
	var g: Vector3 = s.fx.land_at(e.to)
	var a: Vector3 = s.fx.body_of(u, 0.9)
	var r: float = ab.r
	for i in 3:
		s.lob(S.BILE, a, g + Vector3(cos(i * 2.1), 0, sin(i * 2.1)) * r * 0.4, 1.5 + 0.4 * i, 0.17, 0.16, 0.10)
	s.film(S.SPLAT, S.BILE, g + Vector3(0, 0.05, 0), r * 1.18, r * 1.18, float(ab.time) + 0.3, 0.14, Vector3.ZERO, S.FLAT, s.fx.luck() * TAU, 2.0, 0.0, S.SMOKE, Color(0.80, 0.86, 0.80, 0.94))
	s.lay(S.WAVE, S.BILE, g, r * 0.4, r * 1.05, 0.32, 11.0, 0.14)
	for i in 3:
		s.film(S.SPLASH, S.BILE, g + Vector3(cos(i * 2.1), 0.2, sin(i * 2.1)) * r * 0.4, 0.8, 1.15, 0.55, 0.14 + 0.03 * i)
	s.fx.later(0.14, func() -> void:
		for i in 9:
			var w: float = i * 2.4 + 0.3
			var p: Vector3 = s.fx.land_at(e.to + Vector2.from_angle(w) * r * sqrt((i + 0.5) / 9.0) * 0.92)
			var big: float = s.fx._rng.randf_range(0.6, 1.0)
			s.stand("cap", S.BLOOD if i % 3 == 0 else S.SUN, p, S.leaning(w, 0.25, big, big), float(ab.time) - 0.1 * s.fx.luck(), 0.02 * i, 0.16)
		s.fx.light(g, S.color(S.BILE), 2.0, r * 2.0, 0.25))


# --- the jaws ---

## Two rows of fangs shut round whoever it is.
static func cast_devour(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	var b: Vector3 = s.fx.land_at(e.to, 0.5)
	var r: float = t.r if t != null else 0.6
	var way := Vector3(e.to.x - u.pos.x, 0, e.to.y - u.pos.y).normalized()
	var front: Vector3 = s.fx.cam.basis.z * (r + 0.4)
	for i in 2:
		s.film(S.CLAW, S.BONE, b + front, r + 0.75, r + 0.85, 0.32, 0.05 * i, Vector3.ZERO, S.FACE, PI * 0.5 + PI * i + 0.15)
	s.film(S.SPLASH, S.BLOOD, b + front * 0.5, r + 0.5, r + 1.2, 0.5, 0.08, way * 1.2)
	s.stain(S.BLOOD, s.fx.land_at(e.to), r + 0.6, 6.0, 0.0, 0.12)
	s.fx.throw_(s.fx.splints, b, 6, way * 0.5, 3.4, 0.10, Color(0.88, 0.80, 0.62), 0.0, 0.08, 1.8)
	s.lay(S.PETALS, S.LEAF, s.fx.land_at(u.pos), u.r, u.r + 0.8, 0.6, 9.0, 0.16)
	_well(s, u, 7)


## Small green crosses rise from who is healed.
static func _well(s: S, u: RefCounted, n: int) -> void:
	for i in s.fx.some(n):
		s.fx.puff(s.fx.Looks.CROSS, s.fx.body_of(u, 0.3) + s.fx.spread(u.r, 0.7), Vector3(0, 1.5, 0), 0.16, 0.12, 0.8, Color(0.6, 0.95, 0.4), 0, 1, 0, 0, s.fx.luck() * 0.3)


# --- spit and bile ---

## A lump of bile high over the field; its shade tells where.
static func area_bile(s: S, z: Dictionary, at: Vector3, _r: float, gone: float, _left: float, lasts: float, delta: float) -> void:
	gone = clampf((gone * lasts - HEAVE) / maxf(lasts - HEAVE, 0.1), 0.0, 1.0)
	if gone <= 0.0:
		return
	var from: Vector3 = s.fx.land_at(z.start, 0.8)
	var p := _high(from, at, gone)
	var way := (_high(from, at, minf(1.0, gone + 0.02)) - p).normalized()
	s.body("drop", S.BILE, p, Basis.from_scale(Vector3.ONE * (0.62 + 0.05 * sin(s.fx.now * 17.0))), 0.15, 0.0)
	s.stroke_now(S.BILE, p - way * 1.5, p, 0.02, 0.26, 0, 0.2)
	if s.fx.luck() < delta * 12.0:
		s.fx.puff(s.fx.Looks.DROP, p, -way * 1.0, 0.11, 0.05, 0.6, Color(0.62, 0.80, 0.14), 7.0, 0.8)


static func _high(from: Vector3, to: Vector3, k: float) -> Vector3:
	return from.lerp(to, k) + Vector3(0, 4.0 * k * (1.0 - k) * 7.0, 0)


static func cast_bile(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.body_of(u, 1.0)
	s.film(S.SPLASH, S.BILE, a, 0.35, 0.7, 0.4, HEAVE, Vector3(0, 1.5, 0))
	s.film(S.RING, S.DUST, s.fx.land_at(e.pos, 0.08), 0.5, 1.1, 0.5, HEAVE, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(a))


static func over_bile(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.film(S.SPLASH, S.BILE, g + Vector3(0, 0.25, 0), 0.9, 1.35, 0.55)
	s.film(S.STAR, S.BILE, g + Vector3(0, 0.25, 0), 0.6, 0.8, 0.16)
	s.lay(S.WAVE, S.BILE, g, 0.3, 1.0, 0.3, 7.0)
	s.stain(S.BILE, g, 0.95, 4.0, s.fx.luck() * TAU, 0.05)
	for i in s.fx.some(6):
		s.fx.puff(s.fx.Looks.DROP, g + Vector3(0, 0.3, 0), s.fx.spread(3.0, 4.0) + Vector3(0, 1, 0), 0.11, 0.05, 0.6, Color(0.66, 0.84, 0.16), 11.0, 0.8)


## The stream that melts a house: it bends, and the plaster boils where it meets.
static func held_caustic(s: S, u: RefCounted, _at: Vector3, _k: float, t: RefCounted, delta: float) -> void:
	if t == null:
		return
	var a: Vector3 = s.fx.tip_of(u)
	var b: Vector3 = s.fx.body_of(t, 0.55) + (a - s.fx.body_of(t, 0.55)).normalized() * t.r * 0.7
	var was := a
	for i in range(1, 7):
		var k := i / 6.0
		var p := a.lerp(b, k) + Vector3(0, 4.0 * k * (1.0 - k) * 0.55, 0)
		s.stroke_now(S.BILE, was, p, 0.10 + 0.16 * (k - 1.0 / 6.0), 0.10 + 0.16 * k, 2, 0.0, Color.WHITE, 0.3 + 0.1 * i)
		was = p
	if s.fx.luck() < delta * 9.0:
		s.film(S.SPLASH, S.BILE, b + s.fx.spread(0.5, 0.4), 0.4, 0.75, 0.4)
	if s.fx.luck() < delta * 5.0:
		s.film(S.PUFF, S.MIRE, b + Vector3(0, 0.3, 0), 0.3, 0.8, 0.9, 0.0, Vector3(0.2, 1.3, 0))


static func cast_gum(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	var b: Vector3 = s.fx.land_at(e.to, 1.2)
	var r: float = t.r if t != null else 1.5
	for i in 3:
		var p := b + Vector3(cos(i * 2.1), 0.2, sin(i * 2.1)) * r * 0.5
		s.lob(S.BILE, s.fx.tip_of(u), p, 1.2 + 0.3 * i, 0.2, 0.18, 0.12)
		s.film(S.SPLASH, S.BILE, p + s.fx.cam.basis.z * r * 0.6, r * 0.6, r * 1.0, 0.6, 0.16 + 0.03 * i)
	s.stain(S.BILE, s.fx.land_at(e.to), r * 1.5, 20.0, 0.0, 0.18)


# --- the Nurse Bee ---

## Green sap in one long pull, and a flower of health opens under him.
static func cast_transfuse(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t == null:
		return
	var b: Vector3 = s.fx.body_of(t)
	var ends: Array = [s.fx.spread(t.r * 0.4, 0.2), s.fx.spread(t.r * 0.4, 0.2), s.fx.spread(t.r * 0.4, 0.2)]
	s.fx.during(0.08, 0.6, func(age: float, _delta: float) -> void: # she still turns to him: from her mouth as it is now
		var a: Vector3 = s.fx.tip_of(u)
		var to: Vector3 = s.fx.body_of(t)
		for i in 3:
			var head := clampf((age - 0.04 * i) / 0.16, 0.0, 1.0)
			var tail := clampf((age - 0.34 - 0.04 * i) / 0.18, 0.0, 1.0)
			var was := Vector3.INF
			for j in 9:
				var k := lerpf(tail, head, j / 8.0)
				var p := a.lerp(to + ends[i], k) + Vector3(0, 4.0 * k * (1.0 - k) * (0.5 + 0.3 * i), 0)
				if j > 0 and head > tail:
					var wide := 0.16 - 0.03 * i
					s.stroke_now(S.LEAF, was, p, wide * (0.25 + 0.75 * sin(PI * (j - 1) / 8.0)), wide * (0.25 + 0.75 * sin(PI * j / 8.0)), 3, 0.2, Color.WHITE, 0.3 + 0.2 * i)
				was = p)
	s.film(S.SPLASH, S.LEAF, b, 0.5, 0.9 + t.r * 0.3, 0.45, 0.17)
	s.lay(S.PETALS, S.LEAF, s.fx.body_of(t, 0.0) + Vector3(0, 0.03, 0), t.r * 0.5, t.r + 0.9, 0.8, 9.0, 0.17, 0.0, Color.WHITE, 0.0, t.air)
	_well(s, t, 8)


static func cast_tumor(s: S, u: RefCounted, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.to)
	s.lob(S.PETAL, s.fx.body_of(u, 0.2), g, 0.4, 0.14, 0.10, 0.10)
	s.film(S.SPLASH, S.PETAL, g + Vector3(0, 0.2, 0), 0.5, 0.9, 0.5, 0.08)
	s.lay(S.WET, S.MIRE, g, 0.5, 1.9, 1.6, 9.0, 0.08)
	s.lay(S.WAVE, S.LEAF, g, 0.4, 2.2, 0.6, 7.0, 0.1)
	s.spikes("thorn", S.MIRE, g, 0.6, 7, 0.7, 1.4, 0.08, 0.7, 0.8)


static func cast_tumor_spread(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.land_at(e.pos)
	var b: Vector3 = s.fx.land_at(e.to)
	var n := int(a.distance_to(b) / 0.7) + 1
	for i in n: # a root runs there under the moss
		var p := a.lerp(b, i / float(n))
		s.stand("thorn", S.MIRE, p, S.leaning(s.fx.luck() * TAU, 0.6, 0.5, 0.5), 0.9, 0.03 * i, 0.08)
		s.film(S.DIRT, S.DUST, p, 0.25, 0.4, 0.4, 0.03 * i, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(0.7, 0.75, 0.55))
	cast_tumor(s, u, e)


# --- the Sporecap ---

## Something small comes up through the land.
static func cast_sprout(s: S, _u: RefCounted, e: Dictionary) -> void:
	_come_up(s, s.fx.land_at(e.to), 1.5, S.BILE)
	s.spikes("cap", S.SUN, s.fx.land_at(e.to), 0.95, 6, 0.8, 1.1, 0.04, 0.5, 0.9)


static func cast_impostor(s: S, u: RefCounted, e: Dictionary) -> void:
	s.lob(S.PETAL, s.fx.body_of(u, 0.3), s.fx.land_at(e.to), 0.8, 0.24, 0.14, 0.16)
	_come_up(s, s.fx.land_at(e.to), 1.4, S.PETAL)
	s.film(S.PUFF, S.STEAM, s.fx.land_at(e.to, 0.6), 0.8, 1.25, 0.7, 0.12, Vector3(0, 0.5, 0), S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(1.0, 0.85, 0.92))


static func cast_hatch(s: S, u: RefCounted, e: Dictionary) -> void:
	var b: Vector3 = s.fx.body_of(u, 0.9)
	s.film(S.SPLASH, S.BILE, b, 0.7, 1.2, 0.5)
	for i in 2:
		var p: Vector3 = s.fx.land_at(u.pos + Vector2.from_angle((e.to - u.pos).angle() + i - 0.5), 0.6)
		s.lob(S.BILE, b, p, 0.7, 0.14, 0.14, 0.14)
		s.film(S.SPLASH, S.BILE, p, 0.35, 0.65, 0.4, 0.13)


static func _come_up(s: S, g: Vector3, r: float, paint: int) -> void:
	s.film(S.DIRT, S.DUST, g, r * 0.7, r, 0.5, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.film(S.SPLASH, paint, g + Vector3(0, 0.25, 0), r * 0.5, r * 1.0, 0.45, 0.05)
	s.lay(S.HOLE, S.EARTH, g, r * 0.4, r * 0.95, 4.0)


## Threads of spore lead from him to whom he leads.
static func cast_dominate(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t != null:
		var b: Vector3 = s.fx.body_of(t, 0.9)
		s.film(S.STAR, S.PETAL, b + s.fx.cam.basis.z * t.r, 0.6, 0.9 + t.r * 0.4, 0.28, 0.06)
		s.lay(S.EYE, S.PETAL, s.fx.body_of(t, 0.0) + Vector3(0, 0.03, 0), t.r + 1.6, t.r + 1.3, 0.8, 8.0, 0.0, 0.0, Color.WHITE, 0.0, t.air)
		s.film(S.SWIRL, S.PETAL, s.fx.body_of(u, 1.0), 0.5, 0.9, 0.4)


static func held_dominate(s: S, u: RefCounted, _at: Vector3, _k: float, t: RefCounted, delta: float) -> void:
	if t == null:
		return
	var a: Vector3 = s.fx.body_of(u, 1.0)
	var b: Vector3 = s.fx.body_of(t, 0.95)
	var side := (b - a).cross(Vector3.UP).normalized()
	for n in 2:
		var was := a
		for i in range(1, 9):
			var k := i / 8.0
			var p := a.lerp(b, k) + Vector3(0, 4.0 * k * (1.0 - k) * 0.5, 0) + side * sin(k * 9.0 - s.fx.now * 7.0 + n * PI) * 0.22 * sin(PI * k)
			s.stroke_now(S.PETAL, was, p, 0.055, 0.055, 3, 0.4, Color(1, 1, 1, 0.9))
			was = p
	if s.fx.luck() < delta * 5.0:
		s.fx.puff(s.fx.Looks.PETAL, a.lerp(b, s.fx.luck()), s.fx.spread(0.5, 0.5), 0.11, 0.06, 0.7, Color(1.0, 0.55, 0.75), 0.5, 1.0, 3.0)


# --- the Mosquito ---

## The tongue goes out, and he comes with it.
static func cast_abduct(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	var a: Vector3 = s.fx.tip_of(u)
	var b: Vector3 = s.fx.land_at(e.to, 0.6)
	s.stroke(S.BLOOD, a, b, 0.14, 0.24, 0.34, 0.0, 0, 0.06, 0.0, Color(1.0, 0.85, 0.9))
	s.film(S.SPLASH, S.PETAL, b, 0.4, 0.75, 0.35, 0.04)
	s.film(S.RING, S.DUST, s.fx.land_at(e.to, 0.08), 0.6, 1.2, 0.5, 0.05, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(b))
	if t != null:
		s.fly(t, e.to, 0.30, 0.9)
		s.fx.later(0.3, func() -> void: s.film(S.RING, S.DUST, s.fx.land_at(t.pos, 0.08), 0.6, 1.3, 0.5, 0.0, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(b)))


static func cast_murk(s: S, u: RefCounted, e: Dictionary) -> void:
	s.lob(S.MIRE, s.fx.tip_of(u), s.fx.land_at(e.to), 1.0, 0.2, 0.14, 0.14)
	var g: Vector3 = s.fx.land_at(e.to)
	s.film(S.SPLASH, S.MIRE, g + Vector3(0, 0.3, 0), 1.0, 1.9, 0.5, 0.12)
	s.lay(S.WAVE, S.MIRE, g, 0.5, 2.0, 0.4, 7.0, 0.12)


## Lumps of it roll over whoever is inside, lowest at the edge.
static func area_murk(s: S, _z: Dictionary, at: Vector3, r: float, _gone: float, left: float, _lasts: float, delta: float) -> void:
	if left > 0.5 and s.fx.luck() < delta * 17.0:
		var w: float = s.fx.luck() * TAU
		var p: Vector3 = at + Vector3(cos(w), 0, sin(w)) * r * (0.82 if s.fx.luck() < 0.6 else 0.45)
		s.film(S.PUFF, S.MIRE, p + Vector3(0, 0.30, 0), 0.5, 0.85, 1.1, 0.0, Vector3(0.25, 0.22, 0.05), S.FACE, 0.0, 0.5, 0.0, S.SMOKE, Color(1, 1, 1, 0.80))


static func cast_plague(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	var b: Vector3 = s.fx.body_of(t) if t != null else s.fx.land_at(e.to, 3.0)
	s.lob(S.BILE, s.fx.tip_of(u), b, 0.5, 0.2, 0.14, 0.12)
	s.film(S.SPLASH, S.BILE, b, 1.2, 2.2, 0.5, 0.12)
	s.lay(S.WAVE, S.BILE, b - Vector3(0, 0.4, 0), 0.6, 3.0, 0.5, 9.0, 0.12, 0.0, Color.WHITE, 0.0, true)


## A ring of foul cloud goes round the flyer, as far out as it reaches.
static func area_haze(s: S, _z: Dictionary, at: Vector3, r: float, _gone: float, left: float, _lasts: float, delta: float) -> void:
	var up := at + Vector3(0, s.fx.Units.FLY, 0)
	if left > 0.5 and s.fx.luck() < delta * 11.0:
		var w: float = s.fx.luck() * TAU
		var d := Vector3(cos(w), 0, sin(w))
		s.film(S.PUFF, S.MIRE if s.fx.luck() < 0.5 else S.BILE, up + d * r * 0.82, 0.45, 0.85, 1.0, 0.0, Vector3(-d.z, 0.0, d.x) * 2.0, S.FACE, 0.0, 0.6, 0.0, S.SMOKE, Color(1, 1, 1, 0.85))
	if s.fx.luck() < delta * 6.0:
		s.fx.puff(s.fx.Looks.DROP, up + s.fx.spread(r * 0.8, 0.5), Vector3.ZERO, 0.09, 0.05, 0.7, Color(0.66, 0.84, 0.16), 6.0)


## He drinks: red beads run from the house up his beak.
static func held_drink(s: S, u: RefCounted, _at: Vector3, _k: float, t: RefCounted, _delta: float) -> void:
	if t == null:
		return
	var a: Vector3 = s.fx.tip_of(u)
	var b: Vector3 = s.fx.body_of(t, 0.7)
	var was := b
	for i in range(1, 6):
		var p := b.lerp(a, i / 5.0) - Vector3(0, 0.25 * sin(PI * i / 5.0), 0)
		s.stroke_now(S.BLOOD, was, p, 0.045, 0.045, 3)
		was = p
	for i in 4:
		var k := fposmod(s.fx.now * 0.9 + i * 0.25, 1.0)
		s.body("drop", S.BLOOD, b.lerp(a, k) - Vector3(0, 0.25 * sin(PI * k), 0), Basis.from_scale(Vector3.ONE * 0.26 * sin(PI * clampf(k * 1.1, 0.1, 0.95))), 0.2)
	s.lay_now(S.WET, S.BLOOD, s.fx.body_of(u, 0.0), u.r + 0.25, 0.4, 7.0, 0.0, Color(1, 1, 1, 0.8), 0.3, u.air)


# --- what changes its form ---

static func change_beasts(s: S, u: RefCounted, e: Dictionary) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0)
	if s.fx.world.Defs.ABILITIES[e.a].has("grow"): # into the egg
		s.film(S.SPLASH, S.BILE, s.fx.body_of(u), u.r + 0.2, u.r + 0.8, 0.5)
		s.lay(S.WET, S.MIRE, g, u.r, u.r + 0.9, 1.2, 9.0, 0.0, 0.0, Color.WHITE, 0.0, u.air)
		return
	var long: float = (float(u.channel.end) - s.fx.world.tick) / 20.0 if not u.channel.is_empty() else 0.5
	for i in 1 + int(long * 3.0): # he digs, and throws it behind him
		var back := Vector3(-cos(u.face), 0, -sin(u.face))
		s.film(S.DIRT, S.DUST, g + back * u.r * 0.7 + s.fx.spread(u.r * 0.5, 0.0), 0.3 + 0.3 * u.r, 0.5 + 0.45 * u.r, 0.5, i * 0.3, back * 0.8, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))


static func changed_beasts(s: S, u: RefCounted) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0)
	if u.d.has("like") or u.kind in ["snapper", "croc"]: # in or out of the ground
		s.lay(S.HOLE, S.EARTH, g, u.r * 0.7, u.r + 0.45, 5.0)
		s.film(S.DIRT, S.DUST, g, u.r * 0.8, u.r + 0.5, 0.55, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
		s.film(S.RING, S.DUST, g + Vector3(0, 0.08, 0), u.r + 0.2, u.r + 0.9, 0.55, 0.05, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
		s.fx.throw_(s.fx.chips, g, 6, Vector3.UP * 0.8, 3.0, 0.10, s.fx.earth(g) * 0.75)
		return
	s.film(S.SPLASH, S.BILE, s.fx.body_of(u), u.r + 0.5, u.r + 1.2, 0.55) # out of the egg
	s.fx.throw_(s.fx.splints, s.fx.body_of(u), 8, Vector3.UP * 0.5, 3.6, 0.13, Color(0.62, 0.36, 0.18), 0.0, 0.0, 1.5)
	if not u.air:
		s.stain(S.BILE, g, u.r + 0.5, 5.0, 0.0, 0.05)


# --- the Shepherd ---

## They come down on the moss of their own den: a clod of bone and earth each.
static func cast_p_wolves(s: S, _u: Variant, e: Dictionary) -> void:
	s.lay(S.CLAWS, S.BONE, s.fx.land_at(e.pos), 3.6, 3.8, 0.55, 3.0)
	s.lay(S.WAVE, S.BONE, s.fx.land_at(e.pos), 1.0, 4.2, 0.5, 9.0)


static func cast_p_stampede(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	for i in 3:
		s.lay(S.WAVE, [S.BONE, S.FIRE, S.BONE][i], g, 0.6, 9.0, 0.8, 9.0, 0.16 * i)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), 3.0, 6.0, 1.0, 0.1, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))


## The land grows over from the middle.
static func cast_p_moss(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.lay(S.WAVE, S.LEAF, g, 0.4, 6.0, 0.8, 9.0)
	s.lay(S.WAVE, S.BILE, g, 0.4, 5.6, 0.95, 9.0, 0.12)
	for i in 14:
		var w := i * 2.4
		var p: Vector3 = s.fx.land_at(e.pos + Vector2.from_angle(w) * 6.0 * sqrt((i + 0.5) / 14.0))
		s.stand("thorn", S.MIRE, p, S.leaning(w, 0.5, 0.8, 0.8), 1.4, 0.05 * i, 0.15)
		s.film(S.SPLASH, S.LEAF, p + Vector3(0, 0.2, 0), 0.4, 0.8, 0.45, 0.05 * i)
	s.petals(g + Vector3(0, 0.4, 0), Color(0.45, 0.62, 0.22), 16, 5.0, 0.16)


static func cast_p_bile_rain(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.lay(S.WAVE, S.BILE, g, 1.0, s.fx.world.Defs.POWERS.p_bile_rain.r, 0.7, 9.0)


## Drops as thick as an arm.
static func strike_leaf(s: S, e: Dictionary) -> void:
	for i in 2:
		var p: Vector3 = s.fx.land_at(e.pos + Vector2.from_angle(s.fx.luck() * TAU) * 1.3 * i)
		var wait := 0.07 * i
		s.stroke(S.BILE, p + Vector3(-1.2, 11, -0.8), p, 0.02, 0.17, 0.20, wait, 0, 0.13, 0.2)
		s.film(S.SPLASH, S.BILE, p + Vector3(0, 0.2, 0), 0.55, 0.9, 0.42, wait + 0.13)
