extends RefCounted
## What one sees of the hunt's own events: skills, who comes out of the ground, who is eaten, the way home. Kit: view/fx_spells.gd.

const S := preload("res://view/fx_spells.gd")
const Leaders := preload("res://view/spells/leaders.gd")


static func heard(fx: Node3D, w: RefCounted) -> void:
	var fed := 0
	for e: Dictionary in w.events:
		if not e.e in ["skill", "rises", "risen", "gulp", "fed", "digs_home", "home"] or not fx.sees(e.pos):
			continue
		var s: S = fx.spells
		var g: Vector3 = fx.land_at(e.pos)
		var u: RefCounted = w.unit(e.u) if e.has("u") else null
		match e.e:
			"rises": # the ground opens
				var r: float = w.d_of(0, e.kind).r
				s.lay(S.HOLE, S.EARTH, g, r * 0.3, r + 0.7, e.wait + 0.6)
				s.lay(S.CRACKS, S.BLOOD, g, r * 0.5, r + 1.2, e.wait + 0.3, 7.0)
				for i in 4:
					s.film(S.DIRT, S.DUST, g, r * 0.7, r + 0.4, 0.5, i * e.wait / 4.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
			"risen":
				if u != null:
					s.film(S.DIRT, S.DUST, g, u.r, u.r + 1.1, 0.6, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
					s.lay(S.WAVE, S.BLOOD, g, u.r, u.r + 1.4, 0.4, 7.0)
					fx.throw_(fx.chips, g, 7, Vector3.UP * 0.9, 3.4, 0.12, fx.earth(g) * 0.75)
			"gulp":
				if u != null:
					s.film(S.SPLASH, S.BLOOD, g + Vector3(0, 0.6, 0), 0.8, 1.8, 0.45)
					Leaders.feast(s, e.pos, u)
			"fed":
				fed += 1
				if u != null and fed <= 4:
					Leaders.feast(s, e.pos, u)
			"digs_home":
				s.lay(S.HOLE, S.EARTH, g, 0.5, 4.0, e.wait)
				for i in int(e.wait * 3.0) + 1:
					s.film(S.DIRT, S.DUST, g + fx.spread(1.6, 0.0), 0.7, 1.7, 0.5, i * 0.33, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
			"home":
				s.film(S.DIRT, S.DUST, g, 2.0, 4.0, 0.7, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
				var to: Vector3 = fx.land_at(e.to)
				s.film(S.DIRT, S.DUST, to, 2.0, 4.0, 0.7, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(to))
				s.lay(S.WAVE, S.BLOOD, to, 1.0, 5.0, 0.6, 9.0)
			"skill":
				if u != null:
					_skill(s, fx, w, e, u, g)


static func _skill(s: S, fx: Node3D, w: RefCounted, e: Dictionary, u: RefCounted, g: Vector3) -> void:
	match e.k:
		"q":
			var at: Vector3 = fx.land_at(e.to)
			s.lay(S.WAVE, S.BLOOD, at, 0.6, 3.6, 0.45, 9.0, 0.45)
			s.lay(S.CRACKS, S.FIRE, at, 1.0, 3.2, 1.2, 9.0, 0.45)
			s.film(S.DIRT, S.DUST, at, 1.6, 3.4, 0.6, 0.45, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(at))
			s.spikes("fang", S.BLOOD, at, 2.2, 9, 1.4, 0.7, 0.45, 0.6, 1.1)
		"w":
			var way := (e.to - e.pos) as Vector2
			var round_: bool = w.players[0].up("b_ring") > 0
			for i in 15:
				var turn: float = way.angle() + (lerpf(-0.65, 0.65, i / 14.0) if not round_ else TAU * i / 15.0)
				var to: Vector3 = fx.land_at(e.pos + Vector2.from_angle(turn) * (4.5 + 4.0 * fx.luck()), 0.1)
				s.lob(S.BLOOD, fx.body_of(u, 0.7), to, 0.8, 0.22, 0.28, 0.2, 0.02 * (i % 5))
				s.film(S.SPLASH, S.BLOOD, to, 0.5, 1.2, 0.45, 0.28 + 0.02 * (i % 5))
				s.stain(S.BLOOD, to, 0.7, 5.0, turn, 0.3)
		"e":
			var from: Vector3 = fx.land_at(e.to, 0.6)
			s.stroke(S.BLOOD, from, fx.body_of(u, 0.8), 0.5, 0.25, 0.35)
			s.film(S.CLAW, S.BONE, from, 1.0, 1.8, 0.35)
			s.lay(S.CLAWS, S.BLOOD, g, u.r + 0.8, u.r + 1.6, 0.6, 3.0, 0.1)
		"r":
			s.lay(S.RAYS, S.BLOOD, g, 9.0, 1.0, 0.8, 12.0)
			s.lay(S.WAVE, S.FIRE, g, 9.0, 1.0, 0.6, 9.0)
			s.spikes("fang", S.BLOOD, g, u.r + 1.6, 12, 1.8, 1.2, 0.05, 0.6, 1.2)
