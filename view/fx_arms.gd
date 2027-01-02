extends RefCounted
## Weapons whose fire hangs on a bone or breaks out of the land, painted with the kit of the spells. Called by fx_hd.gd.

const S := preload("res://view/fx_spells.gd")


## The Burrower's: bones break out of the earth one after the other, as far as they hurt, each through a lip of thrown soil.
static func spines(fx: Node3D, u: RefCounted, b: Vector3, w: Dictionary) -> void:
	var s: S = fx.spells
	var way := Vector2(b.x - u.pos.x, b.z - u.pos.y).normalized()
	var side := way.orthogonal()
	var turn := (way * 0.7 + Vector2(0, -0.8)).angle() # away from the camera too, or one sees them from above only
	var far: float = float(w.r) + u.r
	var n := int(far / 0.62)
	for i in n:
		var k := (i + 1.0) / n
		var g: Vector3 = fx.land_at(u.pos + way * far * k * 0.97 + side * (0.17 if i % 2 == 0 else -0.17))
		var wait := 0.022 * i
		var tall: float = (1.25 + 0.6 * k) * fx._rng.randf_range(0.85, 1.2)
		s.stand("thorn", S.BONE if u.d.scheme == "" else S.BLOOD, g, S.leaning(turn + (0.35 if i % 2 == 0 else -0.35), 0.28, tall, 0.85), 0.62 + 0.15 * fx.luck(), wait, 0.07, 0.12)
		s.film(S.DIRT, S.DUST, g, 0.35, 0.62, 0.42, wait, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
		if i % 2 == 0:
			fx.throw_(fx.chips, g + Vector3(0, 0.1, 0), fx.some(3), Vector3.UP * 0.8, 2.6, 0.075, fx.earth(g) * 0.7, 0.0, wait)
			s.lay(S.BURNT, S.EARTH, g, 0.5, 0.62, 1.6, 7.0, wait, fx.luck() * TAU, Color(1, 1, 1, 0.7))


## The salamander's: fire leaves its mouth where the gun points just then, so that the sweep is seen.
static func flames(fx: Node3D, u: RefCounted, w: Dictionary) -> void:
	var s: S = fx.spells
	var paint: int = S.BLUE if fx.world.players[u.owner].up("blue_flame") > 0 else S.FIRE
	var tint: Color = Color(0.3, 0.55, 1.0) if paint == S.BLUE else fx.Looks.tone("fire")
	var wide := 1.0 if w.has("cone") else 0.7
	var far: float = float(w.r) + u.r
	var due := [0.0]
	fx.during(fx.delay(u), 0.55 if w.has("cone") else 0.4, func(age: float, delta: float) -> void:
		var a: Vector3 = fx.tip_of(u)
		var back: Vector3 = fx.units.place_of(u.id, "gun", fx.body_of(u))
		var way := Vector3(a.x - back.x, 0, a.z - back.z).normalized()
		var reach := maxf(far - Vector2(a.x, a.z).distance_to(u.pos), 0.5)
		var end: Vector3 = fx.land_at(Vector2(a.x + way.x * reach, a.z + way.z * reach), 0.35)
		var grown := 0.35 + 0.65 * minf(age / 0.10, 1.0)
		fx.streak_now(fx.Looks.JET, a, a.lerp(end, grown), 0.52 * wide, tint, 0.30, fposmod(age * 5.0, 1.0))
		s.stroke_now(paint, a, a.lerp(end, 0.45 * grown), 0.04, 0.11 * wide, 1, 0.9, Color.WHITE, fposmod(age * 9.0, 1.0))
		due[0] += delta
		while due[0] > 0.0: # what has left it burns out where it was: so the sweep draws a fan
			due[0] -= 0.06
			fx.streak(fx.Looks.JET, a.lerp(end, 0.25), a.lerp(end, grown), 0.46 * wide, 0.24, tint))
	var mid: Vector3 = fx.land_at(u.pos + Vector2.from_angle(fx.world.aim_of(u)) * far * 0.6)
	s.lay(S.LIGHT, paint, mid, far * 0.5, far * 0.7, 0.6)
	fx.light(mid + Vector3(0, 0.6, 0), S.color(paint), 2.5, far, 0.5)


## The Storm Lotus: a thin spark feels its way to whom it is meant for, and when it has found him the whole cloud strikes down it.
static func feel(fx: Node3D, o: Dictionary) -> void:
	var s: S = fx.spells
	var due := [0.0]
	fx.during(0.0, 1.5, func(_age: float, delta: float) -> void:
		due[0] -= delta
		if due[0] > 0.0 or o.has("struck") or o.prev.is_empty():
			return
		due[0] = 0.045
		s.bolt(S.BLUE, fx.tip_of(o.s.u) if o.s.u.hp > 0.0 else o.from, o.prev[0], 0.06, 0.07, 0.0, 0.12, 1))


static func strike(fx: Node3D, o: Dictionary, at: Vector3, t: RefCounted) -> void:
	var s: S = fx.spells
	o["struck"] = true
	var a: Vector3 = fx.tip_of(o.s.u) if o.s.u.hp > 0.0 else o.from
	s.bolt(S.BLUE, a, at, 0.24, 0.20, 0.0, 0.13, 4)
	s.bolt(S.BLUE, a, at, 0.13, 0.16, 0.08, 0.17, 3)
	s.flash(at, 1.1, S.BLUE)
	s.film(S.STAR, S.BLUE, at, 0.9, 1.3, 0.22, 0.08, Vector3.ZERO, S.FACE, fx.luck() * TAU)
	for i in 4: # it runs off him into the land
		var d: Vector2 = Vector2.from_angle(TAU * (i + fx.luck()) / 4.0) * fx._rng.randf_range(1.0, 1.7)
		s.bolt(S.BLUE, at, fx.land_at(Vector2(at.x, at.z) + d) if t == null or not t.air else at + Vector3(d.x, -0.4, d.y), 0.07, 0.18, 0.03 + 0.03 * i, 0.25, 0)
	if t == null or not t.air:
		s.lay(S.CRACKS, S.BLUE, fx.land_at(Vector2(at.x, at.z)), 0.7, 1.3, 1.6, 7.0, 0.02, fx.luck() * TAU)
	fx.light(at, Color(0.5, 0.78, 1.0), 6.0, 5.0, 0.22)


## The Pollen Mother's: two dandelion seeds that sail over, a tuft of white down above a small brown seed, and come apart where they land.
static func seeds(fx: Node3D, a: Vector3, b: Vector3, t: RefCounted) -> void:
	var s: S = fx.spells
	var side: Vector3 = (b - a).cross(Vector3.UP).normalized()
	for i in 2:
		var from: Vector3 = a + fx.spread(0.6, 0.3)
		var end: Vector3 = fx.spread(0.3, 0.25)
		var bend: float = (fx.luck() - 0.5) * 2.4
		var fly: float = 0.42 + 0.08 * i
		fx.during(0.07 * i, fly, func(age: float, _delta: float) -> void:
			var k := age / fly
			var to: Vector3 = (fx.body_of(t) if t != null and t.hp > 0.0 else b) + end
			var p := from.lerp(to, k) + side * bend * sin(PI * k) + Vector3(0, 0.9 * sin(PI * k), 0)
			var lean: Vector3 = (fx.cam.basis.y * 0.9 - (to - from).normalized() * 0.5).normalized()
			var tuft := p + lean * 0.42
			s.stroke_now(S.EARTH, p - lean * 0.16, p, 0.075, 0.045)
			s.stroke_now(S.STEAM, p, tuft, 0.022, 0.016, 0, 0.8)
			for j in 9: # the down, a fan of fine hairs
				var w := (j - 4) * 0.36
				var hair: Vector3 = lean * cos(w) + fx.cam.basis.x * sin(w)
				s.stroke_now(S.NIGHT, tuft, tuft + hair * 0.40, 0.014, 0.048, 0, 0.9))
		fx.later(0.07 * i + fly, func() -> void:
			var at: Vector3 = (fx.body_of(t) if t != null else b) + end
			s.film(S.STAR, S.NIGHT, at, 0.25, 0.45, 0.16)
			fx.throw_(fx.leaves, at, 3, Vector3.UP * 0.5, 1.4, 0.07, Color(0.95, 0.96, 0.92), 0.0, 0.0, 1.0, 1.6)
			fx.hurt(t, at, (b - a).normalized(), 1.0))
