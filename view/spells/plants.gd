extends RefCounted
## The Plants: leaves, petals, sap and sunlight; blossoms of the night for what is strange. See view/fx_spells.gd.

const S := preload("res://view/fx_spells.gd")
const ROSE := Color(1.0, 0.62, 0.78)
const GREEN := Color(0.42, 0.68, 0.24)
const CLOUD := [[-0.34, 0.26, 0.62, 0.52], [0.30, 0.30, 0.66, 0.55], [-0.78, 0.0, 0.52, 0.48], [0.80, 0.02, 0.54, 0.48], [0.0, 0.10, 0.74, 0.62], [-0.42, -0.10, 0.56, 0.44], [0.44, -0.10, 0.56, 0.44]]


# --- the Sporecaller ---

static func cast_storm(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.body_of(u, 1.0)
	s.film(S.STAR, S.NIGHT, a, 0.4, 0.7, 0.2)
	s.lob(S.NIGHT, a, s.fx.land_at(e.to, 2.8), 1.2, 0.13, 0.14, 0.12)


static func zone_storm(s: S, z: Dictionary) -> void:
	var paint: int = s.fx.zones.paint_of(z)
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.RAYS if paint == S.ROT else S.WAVE, S.ROT if paint == S.ROT else S.BLUE, g, z.r * 0.5, z.r * 1.05, 0.35, 13.0)


## The Sporecaller's is a thundercloud: dark lumps that hang over the edge and turn, and lightning that strikes within.
## The Hex Warlord's is a whirl of violet with splinters in it.
static func area_storm(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, lasts: float, delta: float) -> void:
	var paint: int = s.fx.zones.paint_of(z)
	var night := paint == S.NIGHT
	var k := minf(1.0, minf((lasts - left) * 6.0, left * 4.0))
	if night:
		for l: Array in CLOUD: # one bank of it, high over the middle: x, height, size, how dark
			var sway: float = s.fx.now * 0.8 + l[0] * 5.0
			var at_: Vector3 = at + s.fx.cam.basis.x * (l[0] + 0.05 * sin(sway)) * r + Vector3(0, 3.1 + l[1] * r + 0.05 * sin(sway * 1.7), 0)
			s.film_now(S.PUFF, S.SMOKE, at_, l[2] * r * 1.12 * k, 0.05, float(l[0] > 0.0), Color(l[3] * 1.0, l[3] * 1.75, l[3] * 2.3, 0.97))
	if left < 0.2:
		return
	_fence(s, z, r * k, S.BLUE if night else S.ROT)
	if s.fx.luck() < delta * (11.0 if night else 7.0):
		var p: Vector3 = at + s.fx.spread(r * 0.85, 0.0)
		for o: RefCounted in s.fx.world.near(z.pos, r, 1 - z.team):
			if s.fx.luck() < 0.35:
				p = s.fx.body_of(o, 0.3)
				break
		var w: float = s.fx.luck() * TAU
		var from := at + Vector3(cos(w) * r * 0.7, 3.0, sin(w) * r * 0.2) if night else p + Vector3(0.4, 3.0, -0.4)
		s.bolt(S.BLUE if night else paint, from, p, 0.17, 0.20, 0.0, 0.17, 2)
		s.film(S.STAR, S.BLUE if night else paint, p + Vector3(0, 0.12, 0), 0.42, 0.66, 0.16, 0.05)
		s.lay(S.LIGHT, S.BLUE if night else paint, s.fx.land_at(Vector2(p.x, p.z)), 1.1, 1.2, 0.20, 9.0, 0.04)
		if s.fx.luck() < 0.4:
			s.fx.light(p, S.color(S.BLUE if night else paint), 2.5, 3.5, 0.12, 0.04)
	if not night and s.fx.luck() < delta * 16.0:
		var w: float = s.fx.luck() * TAU
		var p := at + Vector3(cos(w) * r * 0.8, 0.3, sin(w) * r * 0.8)
		s.fx.puff(s.fx.Looks.SPLINTER, p, Vector3(-sin(w), 0.55, cos(w)) * 2.8, 0.17, 0.09, 0.7, Color(0.74, 0.42, 1.0), 0.0, 0.8, 7.0)


## How far a storm hurts: lightning runs round on the land, and sparks stand up from it. It is drawn on
## the line from the eye to its place but nearer, so that it is where it belongs and no body of a crowd hides it.
static func _fence(s: S, z: Dictionary, r: float, paint: int) -> void:
	var beat := int(s.fx.now * 11.0)
	var n := 26
	var was := Vector3.ZERO
	for i in n + 1:
		var j := i % n
		var wild := fposmod(sin((j + 1) * 12.9898 + beat * 78.233) * 43758.5453, 1.0) # holds still for a beat
		var d := Vector2.from_angle(TAU * j / n) * (r - 0.02 - 0.20 * wild)
		var p: Vector3 = s.fx.land_at(z.pos + d, 0.10)
		var eye: Vector3 = s.fx.cam.global_position
		var near: float = 3.2 / maxf(p.distance_to(eye), 4.0)
		var top := p + Vector3(d.x * 0.03, 0.45 + 0.95 * (wild - 0.45), d.y * 0.03)
		p = p.lerp(eye, near)
		if i > 0:
			s.stroke_now(S.BLOOD if z.team != 0 else paint, was, p, 0.045, 0.045, 3, 0.8)
		if i < n and wild > 0.45:
			s.stroke_now(paint, p, top.lerp(eye, near), 0.06, 0.006, 0, 0.8)
		was = p


# --- the Bramble Strider and the Nightthorn ---

## The air is torn where he was and again where he is; a thread runs between the two.
static func cast_blink(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.land_at(e.pos)
	var b: Vector3 = s.fx.land_at(u.pos)
	var big: float = u.r * 0.9 + 0.85
	var lift := Vector3(0, big * 0.75, 0)
	s.film(S.TEAR, S.NIGHT, a + lift, big * 1.15, big * 0.9, 0.38)
	s.film(S.TEAR, S.NIGHT, b + lift, big * 1.1, big * 1.35, 0.50, 0.04, Vector3.ZERO, S.FACE, 0.12)
	s.stroke(S.NIGHT, a + lift, b + lift, 0.012, 0.085, 0.20, 0.0, 0, 0.06, 1.0)
	s.flash(b + lift, big * 0.9, S.NIGHT, 0.04)
	for i in 6: # splinters of the torn air
		var d: Vector3 = s.fx.spread(1.0, 0.9).normalized()
		s.stroke(S.NIGHT, b + lift + d * 0.3, b + lift + d * (0.9 + 0.5 * s.fx.luck()), 0.06, 0.006, 0.22, 0.05, 0, 0.08)
	s.lay(S.LIGHT, S.NIGHT, a, big * 1.3, big * 1.3, 0.3)


static func cast_blink_dark(s: S, u: RefCounted, e: Dictionary) -> void:
	cast_blink(s, u, e)


# --- the Dew Lens ---

## The sun's face stands about it, and rays run into the lens.
static func cast_align(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0) + Vector3(0, 0.03, 0)
	var mid: Vector3 = s.fx.body_of(u, 0.6)
	s.lay(S.CORONA, S.SUN, g, u.r + 1.7, u.r + 1.8, 0.85, 16.0, 0.0, 0.0, Color.WHITE, 0.7, u.air)
	s.lay(S.LIGHT, S.SUN, s.fx.land_at(u.pos), u.r + 2.4, u.r + 2.6, 0.8)
	for i in 9:
		var a := TAU * i / 9.0
		var d := Vector3(cos(a), 0.35 + 0.3 * (i % 2), sin(a))
		s.stroke(S.SUN, mid + d * (u.r + 1.5), mid + d * u.r * 0.4, 0.02, 0.13, 0.34, 0.03 * i, 0, 0.14, 0.8)
	s.flash(mid + s.fx.cam.basis.z * u.r, u.r * 1.3, S.SUN, 0.34)
	s.fx.light(mid, S.color(S.SUN), 2.5, 4.0, 0.5)


# --- the Snapvine ---

## A shard of ice that waits, half under the ground.
static func area_trap(s: S, _z: Dictionary, at: Vector3, _r: float, _gone: float, left: float, lasts: float, _delta: float) -> void:
	var up := minf(1.0, (lasts - left) / 2.5)
	for i in 3:
		var w: float = i * TAU / 3.0 + 0.4
		s.body("crystal", S.ICE, at + Vector3(cos(w), 0, sin(w)) * 0.12, S.leaning(w, 0.35, (0.75 - 0.12 * i) * up + 0.05, 0.95), 0.3 + 0.15 * sin(s.fx.now * 2.0), 0.0)


static func over_trap(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	var r: float = z.r
	s.flash(g + Vector3(0, 0.6, 0), 2.0, S.ICE)
	s.lay(S.PLATES, S.ICE, g, r * 1.02, r * 1.02, 2.2, 9.0)
	s.lay(S.RAYS, S.ICE, g, r * 0.2, r * 0.98, 0.30, 19.0)
	for i in 3: # it runs outwards in spikes
		s.spikes("crystal", S.ICE, g, r * (0.25 + 0.30 * i), 5 + 5 * i, 1.25 - 0.20 * i, 1.0 + 0.2 * i, 0.05 * i, 0.55, 1.1)
	for i in 10:
		s.fx.puff(s.fx.Looks.SPLINTER, g + Vector3(0, 0.6, 0), s.fx.spread(4.0, 4.0), 0.16, 0.08, 0.6, Color(0.85, 0.97, 1.0), 9.0, 0.8, 6.0)


# --- the Canopy Ark ---

static func cast_timewarp(s: S, u: RefCounted, e: Dictionary) -> void:
	s.lob(S.NIGHT, s.fx.tip_of(u), s.fx.land_at(e.to, 0.3), 0.6, 0.16, 0.14, 0.14)


static func zone_warp(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.LIGHT, S.NIGHT, g, z.r * 0.8, z.r, 0.5, 9.0, 0.08)
	s.lay(S.COG, S.NIGHT, g, z.r * 1.5, z.r, 0.5, 24.0, 0.08, 0.0, Color.WHITE, -3.0)


static func area_warp(s: S, _z: Dictionary, at: Vector3, r: float, _gone: float, _left: float, _lasts: float, delta: float) -> void:
	if s.fx.luck() < delta * 5.0: # motes that hardly rise
		var p: Vector3 = at + s.fx.spread(r * 0.9, 0.5)
		s.stroke(S.NIGHT, p, p + Vector3(0, 0.25, 0), 0.05, 0.02, 2.0, 0.0, 0, 1.5)


static func over_warp(s: S, z: Dictionary) -> void:
	s.lay(S.COG, S.NIGHT, s.fx.land_at(z.pos), z.r, z.r * 0.4, 0.4, 24.0, 0.0, 0.0, Color.WHITE, 8.0)


## His own light runs out of him and blossoms.
static func cast_backfire(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t == null:
		return
	var b: Vector3 = s.fx.body_of(t)
	var near: Vector3 = b + s.fx.cam.basis.z * (t.r + 0.2)
	s.bolt(S.DEW, s.fx.body_of(u, 1.0), b, 0.13, 0.22, 0.0, 0.10, 3)
	s.film(S.STAR, S.DEW, near, t.r + 0.6, t.r + 1.1, 0.28, 0.05)
	s.film(S.SWIRL, S.NIGHT, near, t.r + 0.9, t.r + 0.3, 0.4, 0.05)
	for i in 9: # it is torn out of him to all sides
		var w := TAU * i / 9.0
		var d := Vector3(cos(w), 0.25 + 0.5 * (i % 3), sin(w)).normalized()
		s.bolt(S.DEW, b + d * t.r * 0.4, b + d * (t.r + 1.0), 0.07, 0.24, 0.05 + 0.01 * i, 0.3, 0)
	s.lay(S.LIGHT, S.DEW, s.fx.land_at(t.pos), t.r + 1.6, t.r + 1.8, 0.35, 9.0, 0.05)
	s.fx.light(b, S.color(S.DEW), 2.5, 3.5, 0.25)


static func cast_merge(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	s.lay(S.PETALS, S.PETAL, g, 0.6, 1.9, 1.0, 10.0)
	s.film(S.SWIRL, S.NIGHT, g + Vector3(0, 0.8, 0), 0.9, 1.7, 0.7)
	s.petals(g + Vector3(0, 0.6, 0), ROSE, 10, 2.6)


# --- the Bulb Ward ---

static func zone_ward(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.LIGHT, S.SUN, g, z.r * 0.6, z.r, 0.5)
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
		for j in 5: # as if a mirror were drawn up through him
			var x: Vector3 = s.fx.cam.basis.x * (j - 2) * t.r * 0.45
			s.stroke(S.ICE, p + x - Vector3(0, 0.5, 0), p + x + Vector3(0, 1.5 + t.r - 0.25 * absf(j - 2), 0), 0.03, 0.11, 0.34, 0.08 + 0.03 * j, 0, 0.16, 0.6)
		s.film(S.STAR, S.ICE, p + s.fx.cam.basis.z * t.r, t.r + 0.1, t.r + 0.6, 0.22, 0.12)


# --- the Glaive Fern ---

static func cast_shade(s: S, u: RefCounted, e: Dictionary) -> void:
	if u.team != 0:
		return
	var g: Vector3 = s.fx.land_at(u.pos)
	s.film(S.CUT, S.DEW, g + Vector3(0, 0.5, 0), u.r + 0.7, u.r + 1.1, 0.4, 0.0, Vector3.ZERO, S.FLAT, -(e.to - u.pos).angle())
	s.film(S.SWIRL, S.DEW, g + Vector3(0, 0.6, 0), 0.6, 1.1, 0.4)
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
	s.flash(g + Vector3(0, 0.5, 0), r * 1.3, S.DEW)
	s.film(S.BLAST, S.DEW, g + Vector3(0, 0.5, 0), r * 0.95, r * 1.3, 0.55, 0.02, Vector3(0, 0.6, 0), S.FACE, 0.0, 2.0, 0.0, S.LEAF)
	s.lay(S.RAYS, S.DEW, g, r * 0.3, r * 1.0, 0.34, 15.0)
	s.lay(S.WAVE, S.DEW, g, r * 0.3, r * 1.05, 0.34, 9.0)
	s.lay(S.BURNT, S.EARTH, g, r * 0.8, r * 0.8, 5.0, 9.0, 0.05, 0.0, Color(0.6, 0.75, 0.7, 0.6))
	s.film(S.SPLASH, S.DEW, g + Vector3(0, 0.4, 0), r * 0.8, r * 1.2, 0.5, 0.04)
	s.fx.light(g, S.color(S.DEW), 3.0, 5.0, 0.28)


# --- the Kite Bloom ---

static func cast_lift(s: S, _u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t != null:
		s.lay(S.LIGHT, S.CORAL, s.fx.land_at(t.pos), t.r + 1.2, t.r + 1.4, 0.5)
		s.film(S.SWIRL, S.CORAL, s.fx.body_of(t), t.r + 0.4, t.r + 1.1, 0.5)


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
			s.stroke_now(S.CORAL, was, p, 0.06, 0.06, 3, 0.4)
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
				s.stroke_now(S.CORAL, was, q, 0.10 * (1.0 - (k - 1) / 6.5), 0.10 * (1.0 - k / 6.5), 3, 0.4)
			was = q
	s.lay_now(S.BURNT, S.EARTH, s.fx.land_at(u.pos), u.r + 0.2, 0.1, 9.0, 0.0, Color(0.25, 0.22, 0.22, 0.5))
	if s.fx.luck() < delta * 7.0:
		s.fx.puff(s.fx.Looks.PETAL, s.fx.land_at(u.pos) + s.fx.spread(u.r, 0.2), Vector3(0, 2.0, 0), 0.13, 0.09, 0.9, Color(1.0, 0.93, 0.88), 0.0, 0.5, 5.0)


# --- the Canopy Ark ---

static func zone_canopy(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.lay(S.LIGHT, S.LEAF, g, z.r * 0.6, z.r, 0.5)
	s.lay(S.WAVE, S.LEAF, g, 0.6, z.r, 0.5, 9.0)
	s.petals(g + Vector3(0, 2.4, 0), GREEN, 20, 4.5, 0.17, 0.0, 1.6)


static func area_canopy(s: S, _z: Dictionary, at: Vector3, r: float, _gone: float, left: float, _lasts: float, delta: float) -> void:
	if left > 1.0 and s.fx.luck() < delta * 8.0:
		s.fx.puff(s.fx.Looks.PETAL, at + s.fx.spread(r * 0.95, 0.8) + Vector3(0, 2.2, 0), Vector3(0.5, -1.1, 0.1), 0.17, 0.14, 1.7, GREEN.lerp(Color(0.75, 0.85, 0.35), s.fx.luck()), 0.0, 0.2, 3.0)


## Roots break open under those who are called and take them; under the Ark they break open again and let them out.
static func cast_recall(s: S, u: RefCounted, e: Dictionary) -> void:
	var r: float = s.fx.world.Defs.ABILITIES.recall.r
	var g: Vector3 = s.fx.land_at(e.to)
	var h: Vector3 = s.fx.land_at(u.pos)
	s.lay(S.ROOTS, S.EARTH, g, r, r, 1.7, 7.0)
	s.lay(S.WAVE, S.LEAF, g, r * 0.3, r, 0.5, 11.0)
	s.lay(S.ROOTS, S.EARTH, h, 4.2, 4.2, 1.7, 7.0, 0.16, 1.0)
	s.lay(S.LIGHT, S.LEAF, g, r * 0.7, r * 0.8, 0.5)
	s.lay(S.LIGHT, S.DEW, h, 4.0, 4.4, 0.7, 9.0, 0.16)
	s.spikes("thorn", S.EARTH, g, r * 0.13, 7, 2.3, 1.5, 0.0, 0.5, 0.75) # their ends stand up in the middle
	s.spikes("thorn", S.EARTH, h, 0.5, 6, 1.8, 1.4, 0.16, 0.5, 0.75)
	s.flash(h + Vector3(0, 0.8, 0), 2.2, S.DEW, 0.18)
	s.film(S.DIRT, S.DUST, g, 1.4, 2.0, 0.6, 0.02, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.film(S.DIRT, S.DUST, h, 1.2, 1.7, 0.6, 0.18, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(h))
	s.petals(h + Vector3(0, 0.6, 0), GREEN, 12, 3.4, 0.15, 0.2)


# --- what changes its form, and the Gardener ---

static func change_plants(s: S, u: RefCounted, e: Dictionary) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0) + Vector3(0, 0.03, 0)
	match e.a:
		"watch": # it opens its eye, and shuts it again
			s.lay(S.EYE, S.DEW, g, 1.7, 1.9, 1.3, 9.0, 0.05, 0.0, Color.WHITE, 0.0, u.air)
			s.film(S.STAR, S.DEW, s.fx.body_of(u), 0.6, 0.9, 0.25, 0.3)
		"unwatch":
			s.lay(S.EYE, S.DEW, g, 1.7, 1.2, 0.6, 9.0, 0.0, 0.0, Color.WHITE, 0.0, u.air)
		"phase": # roots go down and hold it
			s.lay(S.ROOTS, S.LEAF, s.fx.land_at(u.pos), 2.8, 2.8, 2.2, 6.0)
			for i in 5:
				var w := TAU * i / 5.0
				s.stroke(S.LEAF, g, s.fx.land_at(u.pos + Vector2.from_angle(w) * 1.2), 0.13, 0.07, 1.0, 0.04 * i, 0, 0.35)
		"unphase":
			s.lay(S.ROOTS, S.LEAF, s.fx.land_at(u.pos), 2.8, 2.2, 0.8, 6.0)
			s.petals(g, GREEN, 7, 2.2)


static func changed_plants(s: S, u: RefCounted) -> void:
	s.film(S.STAR, S.DEW, s.fx.body_of(u) + s.fx.cam.basis.z * u.r, u.r + 0.2, u.r + 0.7, 0.24)
	s.lay(S.LIGHT, S.DEW, s.fx.land_at(u.pos), u.r + 1.4, u.r + 1.6, 0.4)
	s.petals(s.fx.body_of(u), GREEN, 7, 2.2)


static func cast_p_field(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.stroke(S.DEW, g + Vector3(0, 14, 0), g, 0.02, 0.28, 0.25, 0.0, 0, 0.14, 0.6)
	s.lay(S.PETALS, S.DEW, g, 0.6, 3.4, 0.9, 12.0, 0.12)
	s.lay(S.WAVE, S.LEAF, g, 0.5, 6.5, 0.9, 9.0, 0.14)
	s.film(S.DIRT, S.DUST, g, 0.9, 1.3, 0.55, 0.12, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.petals(g + Vector3(0, 0.6, 0), GREEN, 16, 4.6, 0.17, 0.12)


static func cast_p_sunstrike(s: S, _u: Variant, e: Dictionary) -> void:
	s.lay(S.CORONA, S.SUN, s.fx.land_at(e.pos), s.fx.world.Defs.POWERS.p_sunstrike.r, s.fx.world.Defs.POWERS.p_sunstrike.r, 0.9, 20.0, 0.0, 0.0, Color.WHITE, 0.5)


## A blade of sun comes down, and the ground is scorched. Where the great ray wanders it is only embers.
static func strike_gold(s: S, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	if e.r <= 1.2:
		s.film(S.FLAME, S.SUN, g, 0.35, 0.5, 0.7)
		s.fx.sparks(g, Vector3.UP, 2, 3.0, Color(1.0, 0.85, 0.4))
		return
	s.stroke(S.SUN, g + Vector3(0.6, 20, 0), g, 0.30, 0.62, 0.34, 0.0, 0, 0.06, 0.7)
	s.flash(g + Vector3(0, 0.4, 0), e.r * 1.3, S.SUN, 0.05)
	s.film(S.BLAST, S.SUN, g + Vector3(0, 0.4, 0), e.r * 0.8, e.r * 1.15, 0.55, 0.06, Vector3(0, 0.8, 0), S.FACE, 0.0, 2.0, 0.0, S.BONE)
	s.lay(S.RAYS, S.SUN, g, e.r * 0.3, e.r * 1.05, 0.34, 15.0, 0.05)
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
			s.lay(S.LIGHT, S.DEW, s.fx.land_at(o.pos), o.r + 0.9, o.r + 1.1, 0.4, 8.0, wait + 0.13)


## The ship's ray walks over the field.
static func area_burn(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, lasts: float, delta: float) -> void:
	if z.tone != "gold":
		if s.fx.luck() < delta * 9.0:
			s.fx.puff(s.fx.Looks.DROP, at + s.fx.spread(r * 0.95), Vector3(0, 1.0, 0), 0.07, 0.15, 0.6, Color(0.70, 0.86, 0.2), 2.0, 1.0)
		return
	var w: float = s.fx.now * 1.3
	var k := minf(1.0, minf((lasts - left) * 4.0, left * 4.0))
	var goes: bool = z.has("to") and z.pos.distance_to(z.to) > 0.4
	var p: Vector3 = s.fx.land_at(z.pos + Vector2(cos(w), sin(w * 1.7)) * r * (0.2 if goes else 0.58)) # on its way it stays in the middle
	if goes:
		s.say("beam_goes", [s, z, at, k])
	s.stroke_now(S.SUN, p + Vector3(1.0, 26, 0), p, 0.55 * k + 0.02, 0.85 * k + 0.02, 0, 0.5)
	s.stroke_now(S.SUN, p + Vector3(1.0, 26, 0), p, 1.15 * k + 0.02, 1.5 * k + 0.02, 1, 0.0, Color(1, 1, 1, 0.35), 0.5 + 0.1 * sin(s.fx.now * 9.0))
	s.lay_now(S.CORONA, S.SUN, p, 2.6 * k, 0.3, 16.0, s.fx.now * 2.0)
	s.lay_now(S.LIGHT, S.SUN, p, 3.6 * k, 0.15 + 0.1 * sin(s.fx.now * 31.0))
	if s.fx.luck() < delta * 12.0:
		s.film(S.BLAST, S.SUN, p + s.fx.spread(0.9, 0.3), 0.6, 1.1, 0.55, 0.0, Vector3(0, 1.4, 0), S.FACE, 0.0, 2.0, 0.0, S.BONE)
	if s.fx.luck() < delta * 9.0:
		s.lay(S.BURNT, S.EARTH, p, 1.2, 1.2, 5.0, 9.0, 0.1, s.fx.luck() * TAU, Color(0.8, 0.6, 0.4, 0.55))
	if s.fx.luck() < delta * 8.0:
		s.film(S.FLAME, S.FIRE, s.fx.land_at(Vector2(p.x, p.z) + Vector2.from_angle(s.fx.luck() * TAU) * 1.2), 0.35, 0.55, 1.0)
