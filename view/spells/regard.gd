extends RefCounted
## The Regard: a lid opens, and what it looks at is ruled by straight lines. Ivory and teal, nothing that curls or smokes; every edge could be
## drawn with a ruler, and it is shut as suddenly as it was opened. See view/fx_spells.gd for the kit, docs/effects.md.

const S := preload("res://view/fx_spells.gd")
const W := preload("res://view/spells/weight.gd")
const ASH := Color(1.0, 0.98, 0.92, 0.38) # where it has looked the land is pale


# --- what its skills are made of ---

## A straight line, there at once.
static func rule(s: S, a: Vector3, b: Vector3, wide: float, life: float, wait := 0.0, paint := S.GAZE) -> void:
	s.stroke(paint, a, b, wide, wide, life, wait, 0, 0.02, 1.0)


## Two ivory lids in the air that face the camera: from a line to an eye and back to a line. `open` from 0 to 1.
static func lids(s: S, at: Vector3, wide: float, tall: float, open: float) -> void:
	var x: Vector3 = s.fx.cam.basis.x
	var y: Vector3 = s.fx.cam.basis.y
	var n := 14
	for side: float in [1.0, -1.0]:
		var was := Vector3.INF
		for i in n + 1:
			var k := 2.0 * i / n - 1.0
			var p := at + x * k * wide + y * side * (0.03 + tall * open * pow(1.0 - k * k, 0.62))
			if was != Vector3.INF:
				s.stroke_now(S.IVORY, was, p, 0.05 + 0.025 * wide, 0.05 + 0.025 * wide, 3)
			was = p
	if open > 0.15: # the slit
		s.stroke_now(S.GAZE, at - y * tall * open * 0.85, at + y * tall * open * 0.85, 0.02, 0.05 + 0.10 * tall, 0, 1.0)
		s.stroke_now(S.GAZE, at + y * tall * open * 0.85, at - y * tall * open * 0.85, 0.02, 0.05 + 0.10 * tall, 0, 1.0)


## The same by itself: opens within `quick`, stays, shuts.
static func lid_opens(s: S, at: Vector3, wide: float, tall: float, life: float, wait := 0.0, quick := 0.07) -> void:
	s.fx.during(wait, life, func(age: float, _delta: float) -> void:
		lids(s, at, wide, tall, smoothstep(0.0, quick, age) * smoothstep(life, life - quick, age)))


## Straight rays over the land, all at once, each of its own length.
static func rays(s: S, g: Vector3, from: float, to: float, n: int, life: float, wait := 0.0) -> void:
	for i in n:
		var a := TAU * i / n
		var d := Vector2.from_angle(a)
		var far: float = to if i % 2 == 0 else lerpf(from, to, 0.62)
		rule(s, s.fx.land_at(Vector2(g.x, g.z) + d * from, 0.08), s.fx.land_at(Vector2(g.x, g.z) + d * far, 0.08), 0.045, life, wait)


static func eye_of(s: S, u: RefCounted, to: Vector3) -> Vector3:
	var mid: Vector3 = s.fx.units.place_of(u.id, "tip", s.fx.body_of(u, 0.62))
	return mid + Vector3(to.x - mid.x, 0, to.z - mid.z).normalized() * 0.2


# --- Q: the beam ---

## Before it: a hair of light to where it will end.
static func aims(s: S, u: RefCounted, to: Vector2, wait: float) -> void:
	var b: Vector3 = s.fx.land_at(to, 0.7)
	var a: Vector3 = eye_of(s, u, b)
	s.fx.during(0.0, wait, func(age: float, _delta: float) -> void:
		var k := age / wait
		s.stroke_now(S.GAZE, a, b, 0.015, 0.015, 0, 1.0)
		lids(s, a, 1.5, 0.75, k * k))


## A band of light with ruled edges: wide at once, and it shuts like a lid. Marks stand along it as on a ruler.
static func beam(s: S, u: RefCounted, to: Vector2, wide: float) -> void:
	var b: Vector3 = s.fx.land_at(to, 0.7)
	var a: Vector3 = eye_of(s, u, b)
	var flat := Vector2(b.x - a.x, b.z - a.z)
	var far := flat.length()
	var way := flat / maxf(far, 0.01)
	var side := Vector3(-way.y, 0, way.x)
	var life := 0.34
	s.fx.during(0.0, life, func(age: float, _delta: float) -> void:
		var k: float = smoothstep(0.0, 0.03, age) * (1.0 - pow(clampf((age - 0.10) / (life - 0.10), 0.0, 1.0), 2.0))
		s.stroke_now(S.GAZE, a, b, wide * 0.95 * k, wide * 0.95 * k, 0, 0.0, Color(1, 1, 1, 0.55))
		s.stroke_now(S.GAZE, a, b, wide * 0.46 * k, wide * 0.46 * k, 0, 1.0)
		lids(s, a, 1.7, 0.95, k))
	for q: float in [-1.0, 1.0]: # its edges, on the land
		var off := side * wide * 0.85 * q
		var p: Vector3 = s.fx.land_at(Vector2(a.x + off.x, a.z + off.z), 0.07)
		rule(s, p, s.fx.land_at(Vector2(b.x + off.x, b.z + off.z), 0.07), 0.05, 0.9, 0.02, S.IVORY)
	var at := Vector2(a.x, a.z)
	for i in range(1, int(far) + 1):
		var p := at + way * i
		var half: float = wide * (1.25 if i % 5 == 0 else 1.02)
		for q: float in [-1.0, 1.0]:
			var o := Vector2(side.x, side.z) * q
			rule(s, s.fx.land_at(p + o * wide * 0.85, 0.07), s.fx.land_at(p + o * half, 0.07), 0.04, 0.9 - 0.02 * i, 0.03 + 0.008 * i, S.IVORY)
		if i % 2 == 0:
			s.lay(S.LIGHT, S.GAZE, s.fx.land_at(p), wide * 1.6, wide * 2.2, 0.35)
			s.lay(S.BURNT, S.IVORY, s.fx.land_at(p), wide * 1.1, wide * 1.1, 3.0, 9.0, 0.05, i * 1.3, ASH)
	var e: Vector3 = b
	rule(s, e - Vector3(0, 0.6, 0), e + Vector3(0, 2.4, 0), 0.07, 0.30, 0.03)
	rule(s, e - side * 1.3, e + side * 1.3, 0.07, 0.30, 0.03)
	s.fx.light(a, S.color(S.GAZE), 4.0, 7.0, 0.25)
	s.fx.light(a.lerp(b, 0.6), S.color(S.GAZE), 4.0, 9.0, 0.25)
	W.press(s, u, 0.14)


# --- W: blink ---

## It shuts itself: the body goes into a line, and the line is gone. Who is near is dazzled.
static func shuts(s: S, from: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(from)
	var at := g + Vector3(0, 1.7, 0)
	s.fx.during(0.0, 0.20, func(age: float, _delta: float) -> void: lids(s, at, 2.1, 1.2, 1.0 - smoothstep(0.0, 0.11, age)))
	s.lay(S.LID, S.GAZE, g, r, r, 0.42, 12.0)
	s.lay(S.LIGHT, S.GAZE, g, r * 0.9, r * 1.1, 0.35)
	rays(s, g, 0.8, r, 16, 0.30)
	s.fx.puff(s.fx.Looks.GLOW, at, Vector3.ZERO, 2.6, 0.4, 0.16, Color(0.75, 1.0, 0.95, 0.9))


## And is there: a line, and it opens.
static func appears(s: S, u: RefCounted, to: Vector2, r: float) -> void:
	var g: Vector3 = s.fx.land_at(to)
	var at := g + Vector3(0, 1.7, 0)
	lid_opens(s, at, 2.4, 1.5, 0.34, 0.0, 0.10)
	s.lay(S.LID, S.GAZE, g, r, r, 0.75, 12.0, 0.03)
	s.lay(S.LIGHT, S.GAZE, g, r * 1.1, r * 1.4, 0.45, 9.0, 0.03)
	rays(s, g, 0.9, r * 1.08, 24, 0.34, 0.03)
	s.fx.puff(s.fx.Looks.GLOW, at, Vector3.ZERO, 3.4, 4.6, 0.13, Color(0.85, 1.0, 0.97, 0.95), 0, 1, 0, 0, 0.02)
	s.fx.light(at, S.color(S.GAZE), 6.0, r * 2.6, 0.30)
	for o: RefCounted in s.fx.world.near(to, r, 1):
		if not o.structure:
			s.film(S.STAR, S.GAZE, s.fx.body_of(o, 0.8), 0.5, 0.8, 0.22, 0.05)
	if s.fx.pressed.has(u.id) or not s.fx.units.by_id.has(u.id):
		return
	var was: Vector3 = s.fx.units.by_id[u.id].n.scale
	s.fx.pressed[u.id] = was
	s.fx.during(0.0, 0.2, func(age: float, _delta: float) -> void: # it unfolds out of a line
		var o: Variant = s.fx.units.by_id.get(u.id)
		if o != null:
			var k := smoothstep(0.0, 0.17, age)
			o.n.scale = was * Vector3(1.0 + 0.5 * (1.0 - k), maxf(k, 0.04), 1.0 + 0.5 * (1.0 - k)))
	s.fx.later(0.2, func() -> void:
		var o: Variant = s.fx.units.by_id.get(u.id)
		if o != null:
			o.n.scale = was
		s.fx.pressed.erase(u.id))


# --- E: stare ---

static func stares(s: S, u: RefCounted, to: Vector2) -> void:
	var b: Vector3 = s.fx.land_at(to, 1.0)
	var a: Vector3 = eye_of(s, u, b)
	lid_opens(s, a, 1.6, 0.9, 0.45)
	for q: float in [-1.0, 1.0]: # two lines that meet in him
		rule(s, a + s.fx.cam.basis.y * 0.8 * q, b, 0.05, 0.40)
	s.lay(S.LIGHT, S.GAZE, s.fx.land_at(to), 1.5, 2.6, 0.5)
	rays(s, s.fx.land_at(to), 0.7, 2.6, 12, 0.35)
	s.fx.light(b, S.color(S.GAZE), 3.5, 5.0, 0.3)


## He is held in a cage of straight lines on an open eye; one bar after the other goes out as the time runs.
static func state_stared(s: S, u: RefCounted, at: Vector3, tick: float, _delta: float) -> void:
	var b: Dictionary = u.buffs.stared
	var left: float = (b.until - tick) / 20.0
	var g := Vector3(at.x, s.fx.ground.height_at(Vector2(at.x, at.z)), at.z)
	var r: float = u.r + 0.75
	var tall: float = s.fx.units.tall(u) + 0.9
	var open: float = clampf(left * 5.0, 0.0, 1.0)
	s.lay_now(S.LID, S.GAZE, g, r * 1.25, 0.12 + 0.70 * clampf(1.0 - left / 4.0, 0.0, 1.0), 10.0, 0.0, Color(1, 1, 1, open), 0.5, u.air)
	var bars := mini(8, ceili(left * 2.0))
	for i in bars:
		var a := TAU * i / 8.0 + PI / 8.0
		var p := g + Vector3(cos(a), 0, sin(a)) * r
		s.stroke_now(S.GAZE, p, p + Vector3(0, tall, 0), 0.055, 0.055, 0, 1.0)
	lids(s, s.fx.units.top_of(u, 0.9), 0.75, 0.36, open)


# --- R: the whole attention ---

static func zone_great_light(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.fx.puff(s.fx.Looks.GLOW, g + Vector3(0, 1, 0), Vector3.ZERO, z.r * 1.8, z.r * 2.4, 0.18, Color(0.85, 1.0, 0.97, 0.9), 0, 1, 0, 0, 0.05)
	rays(s, g, z.r * 0.9, z.r * 1.7, 24, 0.45, 0.06)
	W.skirt(s, g, z.r * 0.8, 0.06)
	W.toss(s, z.pos, z.r * 1.2, 0.5, 1)


## A great eye above, and its light stands on the land like a pillar, with edges. Where it has been the land is pale.
static func area_great_light(s: S, z: Dictionary, at: Vector3, r: float, gone: float, left: float, lasts: float, delta: float) -> void:
	var open: float = smoothstep(0.0, 0.12, lasts - left) * smoothstep(0.0, 0.14, left)
	var x: Vector3 = s.fx.cam.basis.x
	var sky := at + Vector3(0, 24, 0)
	var flick: float = 0.96 + 0.04 * sin(s.fx.now * 47.0)
	s.lay_now(S.LID, S.GAZE, at, r * 1.12, 0.12 + 0.72 * gone, 18.0, 0.0, Color(1, 1, 1, open))
	s.lay_now(S.LIGHT, S.GAZE, at, r * 1.5, 0.05, 9.0, 0.0, Color(1, 1, 1, open))
	s.stroke_now(S.GAZE, sky, at, r * 0.98 * open, r * 0.98 * open, 0, 0.0, Color(1, 1, 1, 0.17 * flick))
	s.stroke_now(S.GAZE, sky, at, r * 0.30 * open * flick, r * 0.30 * open * flick, 0, 0.5, Color(1, 1, 1, 0.22))
	for q: float in [-1.0, 1.0]:
		s.stroke_now(S.GAZE, sky + x * r * q * open, at + x * r * q * open, 0.07, 0.07, 0, 1.0)
	for i in 14: # its crown, over the pillar
		var a: float = TAU * i / 14.0 + s.fx.now * 0.15
		var d := Vector3(cos(a), 0, sin(a))
		var size: float = (1.9 if i % 2 == 0 else 1.35) * open
		if size > 0.05:
			s.body("blade", S.IVORY, at + Vector3(0, 5.6, 0) + d * r * 0.75, Basis(Vector3.UP, -a) * Basis(Vector3.BACK, -0.95) * Basis(Vector3.UP, PI / 2.0) * Basis.from_scale(Vector3(size, size, size)), 0.2, 0.08)
	if s.fx.luck() < delta * 9.0:
		s.lay(S.BURNT, S.IVORY, at, r * 0.9, r * 0.9, 3.5, 9.0, 0.0, s.fx.luck() * TAU, Color(1.0, 0.98, 0.92, 0.16))
	for i in s.fx.few(delta * 30.0): # what is in it goes up, straight
		var p: Vector3 = at + s.fx.spread(r * 0.9, 0.0)
		s.stroke(S.GAZE, p, p + Vector3(0, s.fx._rng.randf_range(1.2, 3.0), 0), 0.05, 0.01, 0.34, 0.0, 0, 0.2, 1.0)


static func over_great_light(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	lid_opens(s, g + Vector3(0, 6.6, 0), z.r, z.r * 0.3, 0.24, 0.0, 0.16)
	rays(s, g, z.r * 0.3, z.r, 16, 0.25)


# --- by itself ---

## What lies in its gaze: two lines on the land, no more; who is in it gets no sign of his own, they are hundreds.
static func gaze(s: S, u: RefCounted, r: float, arc: float) -> void:
	var half := deg_to_rad(arc / 2.0)
	for q: float in [-1.0, 1.0]:
		var d := Vector2.from_angle(u.face + half * q)
		var was: Vector3 = s.fx.land_at(u.pos + d * (u.r + 1.0), 0.06)
		for i in range(1, 5):
			var p: Vector3 = s.fx.land_at(u.pos + d * lerpf(u.r + 1.0, r, i / 4.0), 0.06)
			s.stroke_now(S.GAZE, was, p, 0.035, 0.035, 3, 0.0, Color(1, 1, 1, 0.42 - 0.08 * i))
			was = p


static func state_gazed(_s: S, _u: RefCounted, _at: Vector3, _tick: float, _delta: float) -> void:
	pass
