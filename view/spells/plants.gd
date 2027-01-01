extends RefCounted
## The Plants: leaves, petals, sap and sunlight; blossoms of the night for what is strange. See view/fx_spells.gd.

const S := preload("res://view/fx_spells.gd")
const DARK := Color(0.42, 0.40, 0.92)
const ROSE := Color(1.0, 0.62, 0.78)
const GREEN := Color(0.42, 0.68, 0.24)


# --- the Sporecaller ---

static func cast_storm(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.body_of(u, 1.0)
	s.film(S.SWIRL, S.NIGHT, a, 0.5, 0.9, 0.4)
	s.lob(S.NIGHT, a, s.fx.land_at(e.to, 1.6), 1.2, 0.13, 0.14, 0.12)


static func zone_storm(s: S, z: Dictionary) -> void:
	var paint: int = s.fx.zones.paint_of(z)
	s.lay(S.PETALS if paint == S.NIGHT else S.RAYS, paint, s.fx.land_at(z.pos), z.r * 0.5, z.r * 1.12, 0.45, 9.0)


## It whirls; strokes of light fall on everybody in it in turn, and petals (or splinters of the Blight) go round.
static func area_storm(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, _lasts: float, delta: float) -> void:
	var paint: int = s.fx.zones.paint_of(z)
	if left < 0.25:
		return
	if s.fx.luck() < delta * 9.0:
		var p: Vector3 = at + s.fx.spread(r * 0.85, 0.0)
		for o: RefCounted in s.fx.world.near(z.pos, r, 1 - z.team):
			if s.fx.luck() < 0.35:
				p = s.fx.body_of(o, 0.3)
				break
		s.bolt(paint, p + Vector3(s.fx._rng.randf_range(-0.7, 0.7), 3.3, -0.4), p, 0.17, 0.20, 0.0, 0.20, 2)
		s.film(S.STAR, paint, p + Vector3(0, 0.12, 0), 0.38, 0.62, 0.20, 0.05)
	for i in 2: # bands of wind that carry it round
		var w: float = s.fx.now * (5.0 + i) + i * PI
		var h := 0.5 + 0.8 * i
		var rr := r * (0.90 - 0.18 * i)
		var was := Vector3.INF
		for k in 7:
			var q := at + Vector3(cos(w - k * 0.24) * rr, h, sin(w - k * 0.24) * rr)
			if was != Vector3.INF:
				s.stroke_now(paint, was, q, 0.10 * (1.0 - (k - 1) / 6.5), 0.10 * (1.0 - k / 6.5), 0, 0.6)
			was = q
	if s.fx.luck() < delta * 16.0:
		var w: float = s.fx.luck() * TAU
		var p := at + Vector3(cos(w) * r * 0.8, 0.3, sin(w) * r * 0.8)
		if paint == S.NIGHT:
			s.fx.puff(s.fx.Looks.PETAL, p, Vector3(-sin(w), 0.55, cos(w)) * 2.6, 0.17, 0.11, 0.8, DARK.lerp(ROSE, float(s.fx.luck() < 0.3)), 0.0, 0.8, 4.0)
		else:
			s.fx.puff(s.fx.Looks.SPLINTER, p, Vector3(-sin(w), 0.55, cos(w)) * 2.8, 0.17, 0.09, 0.7, Color(0.74, 0.42, 1.0), 0.0, 0.8, 7.0)


# --- the Bramble Strider and the Nightthorn ---

## A blossom shuts where he was; petals cross over; one opens where he is.
static func cast_blink(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.land_at(e.pos)
	var b: Vector3 = s.fx.land_at(u.pos)
	var big: float = u.r + 0.75
	s.lay(S.PETALS, S.NIGHT, a, big * 1.05, big * 0.35, 0.34, 7.0, 0.0, 0.3, Color.WHITE, 5.0)
	s.film(S.SWIRL, S.NIGHT, a + Vector3(0, 0.6, 0), big * 0.9, big * 0.5, 0.34)
	s.petals(a + Vector3(0, 0.5, 0), DARK, 6, 1.6)
	var lift := Vector3(0, 0.55, 0)
	s.stroke(S.NIGHT, a + lift, b + lift, 0.03, 0.20, 0.24, 0.0, 1, 0.08, 1.0)
	s.stroke(S.PETAL, a + lift * 0.6, b + lift * 1.5, 0.02, 0.07, 0.28, 0.02, 0, 0.08, 0.6)
	s.lay(S.PETALS, S.NIGHT, b, big * 0.6, big * 1.25, 0.50, 7.0, 0.05)
	s.film(S.STAR, S.NIGHT, b + Vector3(0, 0.7, 0), big * 0.8, big * 1.05, 0.20, 0.04)
	s.film(S.SWIRL, S.NIGHT, b + Vector3(0, 0.6, 0), big * 0.6, big * 1.1, 0.42, 0.06)
	s.petals(b + Vector3(0, 0.6, 0), ROSE if u.kind == "bramble" else DARK, 7, 2.2, 0.13, 0.05)
	s.fx.light(b, S.color(S.NIGHT), 2.0, 3.0, 0.25)


static func cast_blink_dark(s: S, u: RefCounted, e: Dictionary) -> void:
	cast_blink(s, u, e)


# --- the Dew Lens ---

## A sunflower opens under it, and rays run into the lens.
static func cast_align(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0) + Vector3(0, 0.03, 0)
	var mid: Vector3 = s.fx.body_of(u, 0.6)
	s.lay(S.PETALS, S.SUN, g, u.r, u.r + 1.25, 0.75, 13.0, 0.0, 0.0, Color.WHITE, 0.0, u.air)
	s.film(S.SWIRL, S.SUN, mid, u.r + 0.2, u.r + 0.7, 0.45)
	for i in 9:
		var a := TAU * i / 9.0
		var d := Vector3(cos(a), 0.35 + 0.3 * (i % 2), sin(a))
		s.stroke(S.SUN, mid + d * (u.r + 1.5), mid + d * u.r * 0.4, 0.02, 0.13, 0.34, 0.03 * i, 0, 0.14, 0.8)
	s.film(S.STAR, S.SUN, mid + s.fx.cam.basis.z * u.r, u.r * 0.7, u.r * 1.3, 0.3, 0.34)
	s.fx.light(mid, S.color(S.SUN), 2.5, 4.0, 0.5)


# --- the Snapvine ---

## A bud that waits under the leaves.
static func area_trap(s: S, _z: Dictionary, at: Vector3, _r: float, _gone: float, left: float, lasts: float, _delta: float) -> void:
	var up := minf(1.0, (lasts - left) / 2.5)
	var sway: float = 0.06 * sin(s.fx.now * 1.7)
	s.body("bud", S.DEW, at, Basis(Vector3.BACK, sway) * Basis(Vector3.UP, s.fx.now * 0.3).scaled(Vector3(0.9, 0.8, 0.9) * (0.4 + 0.6 * up)), 0.15, 0.0)


static func over_trap(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	var r: float = z.r
	s.lay(S.PETALS, S.DEW, g, r * 0.4, r * 1.0, 0.6, 15.0, 0.0, 0.0, Color(1, 1, 1, 0.72))
	s.lay(S.WAVE, S.DEW, g, r * 0.2, r * 1.0, 0.45, 9.0)
	s.film(S.STAR, S.DEW, g + Vector3(0, 0.7, 0), 1.3, 1.9, 0.25)
	s.film(S.SWIRL, S.DEW, g + Vector3(0, 0.8, 0), 1.4, 2.6, 0.55, 0.03)
	s.petals(g + Vector3(0, 0.5, 0), Color(0.55, 0.95, 0.88), 14, 4.2, 0.17)
	s.fx.light(g, S.color(S.DEW), 4.0, r * 1.6, 0.35)


# --- the Canopy Ark ---

static func cast_timewarp(s: S, u: RefCounted, e: Dictionary) -> void:
	s.lob(S.NIGHT, s.fx.tip_of(u), s.fx.land_at(e.to, 0.3), 0.6, 0.16, 0.14, 0.14)


static func zone_warp(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.PETALS, S.NIGHT, g, z.r * 0.3, z.r, 0.5, 12.0, 0.08, 0.0, Color(1, 1, 1, 0.7))
	s.lay(S.WAVE, S.NIGHT, g, z.r * 0.2, z.r, 0.4, 9.0, 0.08)


static func area_warp(s: S, _z: Dictionary, at: Vector3, r: float, _gone: float, _left: float, _lasts: float, delta: float) -> void:
	if s.fx.luck() < delta * 5.0: # petals that hardly fall
		s.fx.puff(s.fx.Looks.PETAL, at + s.fx.spread(r * 0.9, 1.4) + Vector3(0, 0.3, 0), Vector3(0.12, 0.10, 0), 0.15, 0.13, 2.2, DARK.lerp(Color.WHITE, 0.25 * s.fx.luck()), 0.0, 0.3, 0.6)


static func over_warp(s: S, z: Dictionary) -> void:
	s.lay(S.PETALS, S.NIGHT, s.fx.land_at(z.pos), z.r, z.r * 0.3, 0.4, 12.0)


## His own light runs out of him and blossoms.
static func cast_backfire(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t == null:
		return
	var b: Vector3 = s.fx.body_of(t)
	var near: Vector3 = b + s.fx.cam.basis.z * (t.r + 0.2)
	s.bolt(S.PETAL, s.fx.body_of(u, 1.0), b, 0.13, 0.22, 0.0, 0.10, 3)
	s.film(S.STAR, S.PETAL, near, t.r + 0.6, t.r + 1.1, 0.28, 0.05)
	s.film(S.SWIRL, S.NIGHT, near, t.r + 0.9, t.r + 0.3, 0.4, 0.05)
	s.lay(S.PETALS, S.PETAL, s.fx.body_of(t, 0.0) + Vector3(0, 0.03, 0), t.r, t.r + 1.3, 0.6, 9.0, 0.06, 0.0, Color.WHITE, 0.0, t.air)
	s.petals(b, ROSE, 9, 3.0, 0.14, 0.06)
	s.fx.light(b, S.color(S.PETAL), 2.5, 3.5, 0.25)


static func cast_merge(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	s.lay(S.PETALS, S.PETAL, g, 0.6, 1.9, 1.0, 10.0)
	s.film(S.SWIRL, S.NIGHT, g + Vector3(0, 0.8, 0), 0.9, 1.7, 0.7)
	s.petals(g + Vector3(0, 0.6, 0), ROSE, 10, 2.6)


# --- the Bulb Ward ---

static func zone_ward(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.PETALS, S.SUN, g, 0.5, z.r, 0.5, 16.0, 0.0, 0.0, Color(1, 1, 1, 0.65))
	s.lay(S.WAVE, S.SUN, g, 0.5, z.r, 0.4, 9.0)


## Motes of sun that rise along the ring.
static func area_ward(s: S, _z: Dictionary, at: Vector3, r: float, _gone: float, left: float, _lasts: float, delta: float) -> void:
	if left > 0.4 and s.fx.luck() < delta * 9.0:
		var w: float = s.fx.luck() * TAU
		s.stroke(S.SUN, at + Vector3(cos(w) * r * 0.93, 0.1, sin(w) * r * 0.93), at + Vector3(cos(w) * r * 0.88, 1.1, sin(w) * r * 0.88), 0.07, 0.01, 0.6, 0.0, 0, 0.35, 0.6)


static func zone_wall(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.08, 0), z.r * 0.9, z.r * 1.45, 0.7, 0.03, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	for i in 8:
		var p: Vector3 = s.fx.land_at(z.pos + Vector2.from_angle(i * TAU / 8.0) * z.r * 0.9)
		s.film(S.DIRT, S.DUST, p, 0.5, 0.8, 0.5, 0.01 * i, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.petals(g + Vector3(0, 0.6, 0), GREEN, 10, 3.4, 0.15)


## A hedge of thorns, two rows, that bend over each other.
static func area_wall(s: S, z: Dictionary, _at: Vector3, r: float, _gone: float, left: float, lasts: float, _delta: float) -> void:
	var age := lasts - left
	var up := minf(1.0, age * 6.0)
	up = 1.0 + 2.2 * pow(up - 1.0, 3.0) + 1.2 * pow(up - 1.0, 2.0)
	up *= minf(1.0, left * 4.0)
	var n := int(r * 9.0)
	for i in n:
		var w := TAU * i / n
		var out := i % 2 == 0
		var p: Vector3 = s.fx.land_at(z.pos + Vector2.from_angle(w) * (r - (0.12 if out else 0.38)))
		var tall: float = (1.35 + 0.35 * sin(i * 2.7)) * up
		var turn := w + (0.9 if out else -2.0) + 0.3 * sin(i * 1.9)
		s.body("thorn", S.LEAF if out else S.EARTH, p, S.leaning(turn, 0.25 if out else 0.1, maxf(tall, 0.02), 1.15), 0.0, 0.04 * sin(i * 3.1))
	if age > 0.2:
		for i in 6: # a few leaves on it
			var w := TAU * i / 6.0 + 0.4
			var p: Vector3 = s.fx.land_at(z.pos + Vector2.from_angle(w) * (r - 0.2), 0.7 * up)
			s.body("leaf", S.LEAF, p, S.leaning(w, 1.0, 0.55 * maxf(up, 0.02), 0.7), 0.0, 0.1)


static func over_wall(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.fx.throw_(s.fx.splints, g + Vector3(0, 0.5, 0), 10, Vector3.UP * 0.5, 3.4, 0.14, Color(0.36, 0.46, 0.20), 0.0, 0.0, 1.8)
	s.petals(g + Vector3(0, 0.7, 0), GREEN, 8, 2.6, 0.15)


static func cast_mirage(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t == null:
		return
	var b: Vector3 = s.fx.body_of(t)
	s.lob(S.DEW, s.fx.tip_of(u), b, 0.5, 0.11, 0.12, 0.14)
	for i in 3:
		var p: Vector3 = b + (Vector3(cos(i * PI + 0.7), 0, sin(i * PI + 0.7)) * (t.r + 0.5) if i < 2 else Vector3.ZERO)
		if i < 2:
			s.stroke(S.DEW, b, p, 0.05, 0.22, 0.3, 0.1, 1, 0.1, 0.6)
		s.film(S.SWIRL, S.DEW, p, t.r + 0.1, t.r + 0.8, 0.45, 0.1)
		s.lay(S.PETALS, S.DEW, p - Vector3(0, s.fx.units.tall(t) * 0.5 - 0.03, 0), t.r * 0.5, t.r + 0.6, 0.55, 8.0, 0.1, 0.0, Color.WHITE, 0.0, t.air)
	s.petals(b, Color(0.55, 0.95, 0.88), 8, 2.4, 0.13, 0.1)


# --- the Glaive Fern ---

static func cast_shade(s: S, u: RefCounted, e: Dictionary) -> void:
	if u.team != 0:
		return
	var g: Vector3 = s.fx.land_at(u.pos)
	s.lay(S.PETALS, S.DEW, g, 0.4, u.r + 0.9, 0.6, 7.0)
	s.film(S.SWIRL, S.DEW, g + Vector3(0, 0.6, 0), 0.5, 1.0, 0.4)
	s.stroke(S.DEW, g + Vector3(0, 0.5, 0), g + Vector3(0, 0.5, 0) + Vector3(e.to.x - u.pos.x, 0, e.to.y - u.pos.y).limit_length(1.8), 0.02, 0.16, 0.3, 0.0, 1, 0.1, 0.6)


## He leaves a thread to his shade while it runs, and a ring that runs out with its time.
static func state_shaded(s: S, u: RefCounted, at: Vector3, tick: float, _delta: float) -> void:
	var t: RefCounted = s.fx.world.unit(u.buffs.shaded.v)
	var left: float = clampf((u.buffs.shaded.until - tick) / 160.0, 0.0, 1.0)
	s.lay_now(S.WREATH, S.DEW, Vector3(at.x, s.fx.ground.height_at(u.pos), at.z), u.r + 0.2 + 0.5 * left, 0.4, 7.0, s.fx.now * 0.6)
	if t != null and u.team == 0: # a foe's shade does not give itself away
		s.lay_now(S.WREATH, S.DEW, s.fx.land_at(t.pos), t.r + 0.2 + 0.5 * left, 0.4, 7.0, -s.fx.now * 0.6)


# --- the Burstpod ---

## The ball itself: a seed of light that rolls, petals torn from it.
static func area_nova(s: S, z: Dictionary, at: Vector3, _r: float, gone: float, _left: float, _lasts: float, delta: float) -> void:
	var big := 0.75 + 0.35 * gone + 0.06 * sin(s.fx.now * (12.0 + 30.0 * gone))
	s.film(S.ORB, S.DEW, at + Vector3(0, 0.75, 0), big, big, 0.06)
	var way: Vector2 = (z.to - z.pos).limit_length(1.0)
	if s.fx.luck() < delta * 26.0:
		s.fx.puff(s.fx.Looks.PETAL, at + Vector3(0, 0.6, 0) + s.fx.spread(0.5, 0.5), Vector3(-way.x, 0.6, -way.y) * 1.5 + s.fx.spread(0.8, 0.5), 0.16, 0.08, 0.6, Color(0.45, 0.95, 0.85), 0.0, 1.5, 5.0)
	if s.fx.luck() < delta * 14.0:
		s.stroke(S.DEW, at + Vector3(0, 0.3, 0) + s.fx.spread(0.5, 0.8), at + Vector3(-way.x * 1.5, 0.5, -way.y * 1.5) + s.fx.spread(0.5, 0.6), 0.12, 0.01, 0.25, 0.0, 0, 0.0, 0.6)


static func over_nova(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	var r: float = z.r
	s.film(S.STAR, S.DEW, g + Vector3(0, 0.5, 0), r * 1.0, r * 1.35, 0.22)
	s.film(S.BLAST, S.DEW, g + Vector3(0, 0.5, 0), r * 0.95, r * 1.3, 0.55, 0.02, Vector3(0, 0.6, 0), S.FACE, 0.0, 2.0, 0.0, S.LEAF)
	s.lay(S.PETALS, S.DEW, g, r * 0.4, r * 1.2, 0.6, 9.0, 0.03)
	s.lay(S.WAVE, S.DEW, g, r * 0.3, r * 1.05, 0.34, 9.0)
	s.lay(S.BURNT, S.EARTH, g, r * 0.8, r * 0.8, 5.0, 9.0, 0.05, 0.0, Color(0.6, 0.75, 0.7, 0.6))
	s.petals(g + Vector3(0, 0.5, 0), Color(0.5, 0.95, 0.85), 12, 4.4, 0.16)
	s.fx.light(g, S.color(S.DEW), 3.0, 5.0, 0.28)


# --- the Kite Bloom ---

static func cast_lift(s: S, _u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t != null:
		s.lay(S.PETALS, S.NIGHT, s.fx.land_at(t.pos), t.r * 0.5, t.r + 1.1, 0.6, 9.0)
		s.film(S.SWIRL, S.NIGHT, s.fx.body_of(t), t.r + 0.4, t.r + 1.1, 0.5)


static func held_lift(s: S, u: RefCounted, _at: Vector3, _k: float, t: RefCounted, _delta: float) -> void:
	if t == null:
		return
	var a: Vector3 = s.fx.tip_of(u)
	var b: Vector3 = s.fx.body_of(t)
	var side := (b - a).cross(s.fx.cam.basis.z).normalized()
	for n in 2:
		var was := a
		for i in range(1, 8):
			var k := i / 7.0
			var p := a.lerp(b, k) + side * sin(k * 8.0 - s.fx.now * 9.0 + n * PI) * 0.20 * sin(PI * k)
			s.stroke_now(S.NIGHT, was, p, 0.06, 0.06, 3, 0.4)
			was = p


## Bands of wind hold him up; leaves go round.
static func state_lift(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	for n in 3:
		var w: float = s.fx.now * (3.6 + 0.5 * n) + n * 2.1
		var r: float = u.r + 0.30 + 0.12 * n
		var h: float = -0.7 + 0.75 * n
		var was := Vector3.INF
		for k in 7:
			var q := at + Vector3(cos(w - k * 0.28) * r, h - k * 0.05, sin(w - k * 0.28) * r)
			if was != Vector3.INF:
				s.stroke_now(S.NIGHT, was, q, 0.10 * (1.0 - (k - 1) / 6.5), 0.10 * (1.0 - k / 6.5), 3, 0.4)
			was = q
	s.lay_now(S.WREATH, S.NIGHT, s.fx.land_at(u.pos), u.r + 0.5, 0.4, 9.0, s.fx.now * 1.5)
	if s.fx.luck() < delta * 7.0:
		s.fx.puff(s.fx.Looks.PETAL, s.fx.land_at(u.pos) + s.fx.spread(u.r, 0.2), Vector3(0, 2.0, 0), 0.13, 0.09, 0.9, DARK, 0.0, 0.5, 5.0)


# --- the Canopy Ark ---

static func zone_canopy(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.PETALS, S.LEAF, g, 0.6, z.r, 0.5, 26.0, 0.0, 0.0, Color(0.85, 0.85, 0.85, 0.6))
	s.lay(S.WAVE, S.LEAF, g, 0.6, z.r, 0.5, 9.0)
	s.petals(g + Vector3(0, 2.4, 0), GREEN, 20, 4.5, 0.17, 0.0, 1.6)


static func area_canopy(s: S, _z: Dictionary, at: Vector3, r: float, _gone: float, left: float, _lasts: float, delta: float) -> void:
	if left > 1.0 and s.fx.luck() < delta * 8.0:
		s.fx.puff(s.fx.Looks.PETAL, at + s.fx.spread(r * 0.95, 0.8) + Vector3(0, 2.2, 0), Vector3(0.5, -1.1, 0.1), 0.17, 0.14, 1.7, GREEN.lerp(Color(0.75, 0.85, 0.35), s.fx.luck()), 0.0, 0.2, 3.0)


## A great blossom shuts over those who are called, and opens under the Ark.
static func cast_recall(s: S, u: RefCounted, e: Dictionary) -> void:
	var r: float = s.fx.world.Defs.ABILITIES.recall.r
	var g: Vector3 = s.fx.land_at(e.to)
	var h: Vector3 = s.fx.land_at(u.pos)
	s.lay(S.PETALS, S.DEW, g, r, r * 0.35, 0.65, 15.0, 0.0, 0.0, Color.WHITE, 1.6)
	s.lay(S.WAVE, S.DEW, g, r * 0.4, r, 0.5, 11.0)
	s.petals(g + Vector3(0, 0.5, 0), Color(0.55, 0.95, 0.88), 16, 4.0, 0.16)
	s.stroke(S.DEW, g + Vector3(0, 0.4, 0), g + Vector3(0, 8, 0), 0.55, 0.05, 0.45, 0.06, 0, 0.16, 0.5)
	s.stroke(S.DEW, h + Vector3(0, 8, 0), h + Vector3(0, 0.2, 0), 0.05, 0.55, 0.45, 0.16, 0, 0.14, 0.5)
	s.lay(S.PETALS, S.DEW, h, 0.8, 4.0, 0.8, 13.0, 0.22)
	s.film(S.SWIRL, S.DEW, h + Vector3(0, 0.6, 0), 1.6, 2.8, 0.55, 0.2)


# --- what changes its form, and the Gardener ---

static func change_plants(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0) + Vector3(0, 0.03, 0)
	s.lay(S.PETALS, S.DEW, g, u.r + 0.9, u.r + 0.2, 0.6, 9.0, 0.0, 0.0, Color.WHITE, 2.0, u.air)
	s.film(S.SWIRL, S.DEW, s.fx.body_of(u), u.r + 0.2, u.r + 0.7, 0.5)


static func changed_plants(s: S, u: RefCounted) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0) + Vector3(0, 0.03, 0)
	s.lay(S.PETALS, S.DEW, g, u.r * 0.5, u.r + 1.0, 0.7, 9.0, 0.0, 0.0, Color.WHITE, 0.0, u.air)
	s.petals(s.fx.body_of(u), GREEN, 7, 2.2)


static func cast_p_field(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.stroke(S.DEW, g + Vector3(0, 14, 0), g, 0.02, 0.28, 0.25, 0.0, 0, 0.14, 0.6)
	s.lay(S.PETALS, S.DEW, g, 0.6, 3.4, 0.9, 12.0, 0.12)
	s.lay(S.WAVE, S.LEAF, g, 0.5, 6.5, 0.9, 9.0, 0.14)
	s.film(S.DIRT, S.DUST, g, 0.9, 1.3, 0.55, 0.12, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.petals(g + Vector3(0, 0.6, 0), GREEN, 16, 4.6, 0.17, 0.12)


static func cast_p_sunstrike(s: S, _u: Variant, e: Dictionary) -> void:
	s.lay(S.PETALS, S.SUN, s.fx.land_at(e.pos), 0.6, s.fx.world.Defs.POWERS.p_sunstrike.r, 0.7, 15.0)


## A blade of sun comes down, and the ground is scorched in the shape of a flower. Where the great ray wanders it is only embers.
static func strike_gold(s: S, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	if e.r <= 1.2:
		s.film(S.FLAME, S.SUN, g, 0.35, 0.5, 0.7)
		s.fx.sparks(g, Vector3.UP, 2, 3.0, Color(1.0, 0.85, 0.4))
		return
	s.stroke(S.SUN, g + Vector3(0.6, 20, 0), g, 0.30, 0.62, 0.34, 0.0, 0, 0.06, 0.7)
	s.film(S.STAR, S.SUN, g + Vector3(0, 0.4, 0), e.r * 0.9, e.r * 1.2, 0.26, 0.05)
	s.film(S.BLAST, S.SUN, g + Vector3(0, 0.4, 0), e.r * 0.8, e.r * 1.15, 0.55, 0.06, Vector3(0, 0.8, 0), S.FACE, 0.0, 2.0, 0.0, S.BONE)
	s.lay(S.PETALS, S.SUN, g, e.r * 0.3, e.r * 1.1, 0.6, 11.0, 0.05)
	s.lay(S.WAVE, S.SUN, g, e.r * 0.3, e.r, 0.3, 7.0, 0.05)
	s.lay(S.BURNT, S.EARTH, g, e.r * 0.8, e.r * 0.8, 5.0, 9.0, 0.08, s.fx.luck() * TAU, Color(0.8, 0.62, 0.42, 0.7))
	s.fx.light(g, S.color(S.SUN), 3.0, 5.0, 0.3, 0.05)


## A drop falls on each, and a wreath of dew stays.
static func cast_p_dewfall(s: S, _u: Variant, _e: Dictionary) -> void:
	for o: RefCounted in s.fx.world.units:
		if o.team == 0 and not o.structure and not o.d.has("resource") and o.inside == 0 and s.fx.sees(o.pos):
			var b: Vector3 = s.fx.body_of(o, 0.0)
			var wait: float = s.fx.luck() * 0.3
			s.stroke(S.DEW, b + Vector3(0, 7, 0), b + Vector3(0, 0.6, 0), 0.01, 0.17, 0.24, wait, 0, 0.14, 0.4)
			s.film(S.SPLASH, S.DEW, s.fx.body_of(o, 0.6), 0.4, o.r + 0.6, 0.42, wait + 0.13)
			s.lay(S.PETALS, S.DEW, b + Vector3(0, 0.03, 0), o.r * 0.5, o.r + 0.6, 0.6, 8.0, wait + 0.14, 0.0, Color.WHITE, 0.0, o.air)


## The ship's ray walks over the field.
static func area_burn(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, lasts: float, delta: float) -> void:
	if z.tone != "gold":
		if s.fx.luck() < delta * 9.0:
			s.fx.puff(s.fx.Looks.DROP, at + s.fx.spread(r * 0.95), Vector3(0, 1.0, 0), 0.07, 0.15, 0.6, Color(0.70, 0.86, 0.2), 2.0, 1.0)
		return
	var w: float = s.fx.now * 1.3
	var p: Vector3 = s.fx.land_at(z.pos + Vector2(cos(w), sin(w * 1.7)) * r * 0.58)
	var k := minf(1.0, minf((lasts - left) * 4.0, left * 4.0))
	s.stroke_now(S.SUN, p + Vector3(1.0, 26, 0), p, 0.55 * k + 0.02, 0.85 * k + 0.02, 0, 0.5)
	s.stroke_now(S.SUN, p + Vector3(1.0, 26, 0), p, 1.15 * k + 0.02, 1.5 * k + 0.02, 1, 0.0, Color(1, 1, 1, 0.35), 0.5 + 0.1 * sin(s.fx.now * 9.0))
	s.lay_now(S.RAYS, S.SUN, p, 2.4 * k, 0.12, 13.0, s.fx.now * 2.0)
	if s.fx.luck() < delta * 12.0:
		s.film(S.BLAST, S.SUN, p + s.fx.spread(0.9, 0.3), 0.6, 1.1, 0.55, 0.0, Vector3(0, 1.4, 0), S.FACE, 0.0, 2.0, 0.0, S.BONE)
	if s.fx.luck() < delta * 9.0:
		s.lay(S.BURNT, S.EARTH, p, 1.2, 1.2, 5.0, 9.0, 0.1, s.fx.luck() * TAU, Color(0.8, 0.6, 0.4, 0.55))
	if s.fx.luck() < delta * 8.0:
		s.film(S.FLAME, S.FIRE, s.fx.land_at(Vector2(p.x, p.z) + Vector2.from_angle(s.fx.luck() * TAU) * 1.2), 0.35, 0.55, 1.0)
