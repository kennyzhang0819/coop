extends RefCounted
## What one waits a whole night for: a boss falls, a gate breaks, and what was earned flies to the hero. Called by fx_hd.gd and
## view/stand/show.gd. docs/effects.md, Hordes.

const S := preload("res://view/fx_spells.gd")
const W := preload("res://view/spells/weight.gd")
const BOSSES := {"swollen_one": 1.6, "howler": 1.5, "gravekite": 2.5, "tall_one": 2.8, "bellbreaker": 1.8} # seconds until the body meets the land, in its clip
const STONE := Color(0.60, 0.57, 0.55)
const WOOD := Color(0.42, 0.29, 0.18)
const IRON := Color(0.36, 0.36, 0.40)


## A boss: first the light goes out of him through every seam, then he comes down. His body dies its own clip beside it.
static func boss(s: S, e: Dictionary) -> void:
	var fx: Node3D = s.fx
	var g: Vector3 = fx.land_at(e.pos)
	var r: float = e.r
	var tall: float = r * 2.0
	var mid := g + Vector3(0, tall * 0.7, 0)
	var falls: float = BOSSES[e.kind]
	# the light leaves
	s.flash(mid, r * 2.0, S.ROT)
	fx.light(mid, S.color(S.ROT), 7.0, r * 7.0, 0.5)
	for i in 9:
		var a: float = TAU * i / 9.0 + fx.luck() * 0.4
		var d := Vector3(cos(a), fx._rng.randf_range(0.1, 0.9), sin(a)).normalized()
		s.stroke(S.ROT, mid, mid + d * r * fx._rng.randf_range(2.6, 4.2), 0.30 * r, 0.0, 0.42, 0.05 * i, 1, 0.1, 0.8)
	s.lay(S.RAYS, S.ROT, g, r * 1.5, r * 4.0, 0.8, 13.0)
	for i in 7: # and goes up, in lamps
		fx.puff(fx.Looks.GLOW, mid + fx.spread(r, r * 0.5), fx.spread(0.8, 0.3) + Vector3(0, 2.4, 0), 0.5, 0.15, 1.9, Color(0.75, 0.48, 1.0), 0.0, 0.4, 0.0, 0.0, 0.1 + 0.08 * i)
	# he comes down
	W.skirt(s, g, r * 2.0, falls, Color(0.62, 0.54, 0.56))
	W.plates(s, g, r * 1.5, 7, 0.5 * r, 7.0, falls)
	s.lay(S.CRACKS, S.EARTH, g, r * 2.2, r * 2.4, 6.0, 9.0, falls, 0.0, Color(0.8, 0.8, 0.8))
	s.lay(S.WAVE, S.ROT, g, r, r * 5.0, 0.7, 9.0, falls)
	s.stain(S.ROT, g, r * 2.0, 6.0, fx.luck() * TAU, falls)
	fx.throw_(fx.bones, mid, 14, Vector3.UP * 0.4, 7.0, 0.45 + 0.1 * r, Color(0.90, 0.84, 0.68), 0.0, falls * 0.5)
	fx.later(falls, func() -> void:
		for t in [0, 1]:
			W.toss(s, e.pos, r * 4.5, 0.5, t))
	match e.kind:
		"swollen_one": # all that was in him
			for i in 10:
				var a := TAU * i / 10.0
				W.gob(s, mid, fx.land_at(e.pos + Vector2.from_angle(a) * fx._rng.randf_range(3.0, 5.0)), 2.6, 0.9, 0.6, 0.1 + 0.03 * i, S.BILE, Color.WHITE)
			s.film(S.SPLASH, S.BILE, mid, r * 1.2, r * 2.4, 0.7, 0.1)
		"howler": # his last cry
			for i in 4:
				s.lay(S.WAVE, S.ROT, g, r * 0.8, r * (4.0 + 2.0 * i), 0.55, 9.0, 0.16 * i)
		"gravekite": # cloth and sticks, and it drives a furrow
			fx.throw_(fx.leaves, mid + Vector3(0, 2, 0), 26, Vector3.UP * 0.2, 4.5, 0.34, Color(0.42, 0.32, 0.48), 0.0, 0.1, 1.5, 3.0)
			fx.throw_(fx.splints, mid + Vector3(0, 2, 0), 12, Vector3.UP * 0.3, 5.0, 0.22, WOOD, 0.0, 0.1, 2.0)
		"bellbreaker": # the bell tolls three times, and the land is light
			for i in 3:
				s.lay(S.WAVE, S.ROT if i < 2 else S.SUN, g, r, 11.0 + 3.0 * i, 1.1, 9.0, falls + 0.55 * i)
				s.flash(mid, r * (1.2 + 0.5 * i), S.SUN if i == 2 else S.ROT, falls + 0.55 * i)
			fx.throw_(fx.shards, mid, 24, Vector3.UP * 0.6, 8.0, 0.40, Color(0.72, 0.52, 0.24), 0.5, falls)


## A gate or a piece of wall: planks, iron and stone fly inwards, and then there is a hole with dust in it.
static func breaks(s: S, e: Dictionary, gate: bool) -> void:
	var fx: Node3D = s.fx
	var g: Vector3 = fx.land_at(e.pos)
	var r: float = e.r
	var mid := g + Vector3(0, r * 0.7, 0)
	var way := Vector3(cos(e.face), 0.25, sin(e.face)) if gate else Vector3.UP * 0.3
	s.film(S.STAR, S.BONE, mid, r * 1.2, r * 1.5, 0.10)
	fx.throw_(fx.chips, mid, 16, way, 6.5, 0.30 + 0.06 * r, STONE)
	if gate:
		fx.throw_(fx.splints, mid, 18, way, 8.0, 0.34, WOOD, 0.0, 0.0, 2.2)
		fx.throw_(fx.shards, mid, 8, way, 7.0, 0.24, IRON, 0.2)
	W.skirt(s, g, r * 1.3, 0.05, STONE)
	for i in 7:
		var a := TAU * i / 7.0
		s.film(S.PUFF, S.DUST, g + Vector3(cos(a), 0.5, sin(a)) * r * 0.5, r * 0.4, r * 0.95, 1.7, 0.05 + 0.1 * fx.luck(), Vector3(cos(a) * 0.8, 1.0, sin(a) * 0.8), S.FACE, 0.0, 1.6, 0.0, S.SMOKE, Color(STONE, 0.75))
	W.plates(s, g, r * 0.9, 5, 0.9, 5.0)
	s.lay(S.CRACKS, S.EARTH, g, r * 1.3, r * 1.4, 6.0, 9.0, 0.1, 0.0, Color(0.8, 0.8, 0.8))
	W.toss(s, e.pos, r * 2.2, 0.5, 0)


## It cracks: one sees from afar that it will not hold for long.
static func cracks(s: S, at: Vector2) -> void:
	var g: Vector3 = s.fx.land_at(at)
	s.fx.throw_(s.fx.chips, g + Vector3(0, 1.8, 0), 12, Vector3.UP * 0.2, 4.0, 0.22, STONE)
	s.fx.throw_(s.fx.splints, g + Vector3(0, 1.5, 0), 8, Vector3.UP * 0.2, 4.5, 0.2, WOOD, 0.0, 0.0, 2.0)
	W.skirt(s, g, 1.6, 0.0, STONE)


## What one has earned: specks that spring up where somebody fell, wait, and then are drawn in, faster and faster.
static func essence(s: S, at: Vector2, h: RefCounted, n: int, tint: Color) -> void:
	var fx: Node3D = s.fx
	var g: Vector3 = fx.land_at(at, 0.5)
	for i in n:
		var aside: Vector3 = fx.spread(1.3, 0.0) + Vector3(0, fx._rng.randf_range(1.0, 2.0), 0)
		var takes: float = 0.55 + 0.05 * i + 0.1 * fx.luck()
		var was: Array[Vector3] = [g]
		fx.during(0.02 * i, takes, func(age: float, _delta: float) -> void:
			var k := age / takes
			var to: Vector3 = fx.body_of(h, 0.6)
			var p: Vector3 = g.lerp(to, k * k * k) + aside * sin(PI * minf(1.0, k * 1.15)) if k < 0.87 else was[0].lerp(to, 0.4)
			s.stroke_now(S.SUN, was[0], p, 0.02, 0.13, 1, 0.8, tint)
			fx.puff_now(fx.Looks.GLOW, p, 0.30, tint)
			was[0] = was[0].lerp(p, 0.5))
	fx.later(0.6, func() -> void:
		if h.hp > 0.0:
			fx.puff(fx.Looks.GLOW, fx.body_of(h, 0.5), Vector3.ZERO, 0.9, 1.3, 0.16, Color(tint, 0.5)))
