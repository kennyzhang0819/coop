extends RefCounted
## What the abilities of the Humans look like, beside the clips of who casts them: cast_<ability>(fx, unit, event), called by fx_hd.gd.

const Looks := preload("res://view/fx_looks.gd")

const STEAM := Color(0.86, 0.84, 0.84, 0.62)


## Where a bone of a unit is now, or `other`.
static func bone(fx: Node3D, u: RefCounted, name: String, other: Vector3) -> Vector3:
	var o: Variant = fx.units.by_id.get(u.id)
	if o == null or o.bones == null or o.bones.find_bone(name) < 0:
		return other
	return (o.bones.global_transform * o.bones.get_bone_global_pose(o.bones.find_bone(name))).origin


## The furnace opens: both chimneys blow out steam and sparks as the fist falls.
static func cast_stim_heavy(fx: Node3D, u: RefCounted, _e: Dictionary) -> void:
	fx.later(0.30, func() -> void:
		if fx.world.unit(u.id) == null:
			return
		var back := Vector3(-cos(u.face), 0.0, -sin(u.face))
		for name: String in ["vent", "vent2"]:
			var p := bone(fx, u, name, fx.body_of(u))
			var way := Vector3(0, 1.5, 0) + back * 1.1
			fx.film(fx.MUZZLE, p + Vector3(0, 0.15, 0), 0.34, 0.42, 0.34, Color(1, 1, 1, 0.9), fx.P_FIRE, 0.0, Vector3(0, 1, 0), fx.ALONG)
			for i in 3:
				fx.film(fx.PUFF, p + way * 0.03, 0.14, 0.42 + 0.10 * i, 0.7 + 0.15 * i, STEAM, fx.DUST, 0.06 * i, way * (1.0 - 0.28 * i) + fx.spread(0.35, 0.3), fx.FACE, fx.luck() * TAU, 2.6)
			fx.sparks(p, Vector3.UP, 5, 3.4, Color(1.0, 0.62, 0.22))
		fx.light(fx.body_of(u), Color(1.0, 0.45, 0.2), 2.2, 3.0, 0.3))


## The arrow goes into his breast: a flash of its light there, and it runs out of him again.
static func cast_stim(fx: Node3D, u: RefCounted, _e: Dictionary) -> void:
	fx.later(0.40, func() -> void:
		if fx.world.unit(u.id) == null:
			return
		var way := Vector3(cos(u.face), 0.0, sin(u.face))
		var at: Vector3 = fx.body_of(u) + way * (u.r * 0.55) + Vector3(0, 0.15, 0)
		fx.puff(fx.Looks.FLASH, at, Vector3.ZERO, 0.28, 0.40, 0.14, Color(0.72, 0.96, 1.0))
		fx.sparks(at, way + Vector3(0, 0.8, 0), 8, 2.6, Color(0.45, 0.88, 1.0))
		fx.light(at, Color(0.4, 0.85, 1.0), 2.0, 2.4, 0.25))


## From his open hand: a flash, and the light goes out of all that stands there.
static func cast_blackout(fx: Node3D, u: RefCounted, e: Dictionary) -> void:
	fx.later(0.05, func() -> void:
		var from := bone(fx, u, "hand.L", fx.body_of(u))
		var to: Vector3 = fx.land_at(e.to, 0.5)
		fx.puff(fx.Looks.FLASH, from, Vector3.ZERO, 0.30, 0.45, 0.16, Color(0.72, 0.96, 1.0))
		fx.streak(fx.Looks.BOLT, from, to, 0.30, 0.28, Color(0.45, 0.85, 1.0), 0.0)
		fx.sparks(from, (to - from).normalized(), 7, 3.0, Color(0.55, 0.9, 1.0))
		fx.light(from, Color(0.4, 0.85, 1.0), 2.5, 3.0, 0.2))


static func cast_cloak(fx: Node3D, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = fx.land_at(u.pos, 0.1)
	fx.film(fx.RING, g, 0.5, 1.1, 0.45, Color(0.55, 0.80, 0.95, 0.5), fx.DUST, 0.05, Vector3.ZERO, fx.FLAT, fx.luck() * TAU)


## Locked on, the Rover hits without a shot in the sim, as does the Thunderer's barrage: now from this gun, now from that, too fast to follow.
static func locked(fx: Node3D, u: RefCounted, t: RefCounted, e: Dictionary) -> void:
	var bells: bool = u.channel.get("a", "") == "barrage"
	var beat: int = (fx.world.tick - u.channel.from) / 8 if bells else fx.world.tick / 8
	var a: Vector3 = fx.units.place_of(u.id, "tip" if beat % 2 == 0 else "tip2", fx.tip_of(u))
	var b: Vector3 = fx.body_of(t) + fx.spread(t.r * 0.5, t.r * 0.4)
	var way := (b - a).normalized()
	if bells:
		toll(fx, a, way, 0.8)
	else:
		fx._gun(a, way, 0.5)
	var wide := 0.17 if bells else 0.10
	fx.streak(Looks.BEAM, a, b, wide, 0.10, Color(1.0, 0.72, 0.35))
	var n := clampi(int(a.distance_to(b) * (2.0 if bells else 1.0)), 3, 16)
	for i in n:
		var k := (i + 0.5) / n
		fx.puff(Looks.SMOKE, a.lerp(b, k) + fx.spread(0.05, 0.05), Vector3(0, 0.25, 0), wide, wide * 2.6, 0.42 if bells else 0.26, Color(0.72, 0.68, 0.64, 0.5), 0.0, 1.0, 0.0, 0.0, k * 0.06)
	fx.later(0.07, func() -> void:
		var o: Dictionary = fx._new_shot({"u": u, "fx": e.w.fx, "to": e.to, "p": e.to, "was": e.pos, "t": e.t, "v": 22.0, "arc": false})
		o.h = b.y
		fx._hit(o, e.to))


static func toll(fx: Node3D, a: Vector3, way: Vector3, s: float) -> void:
	fx._gun(a, way, 1.3 * s)
	fx.film(fx.RING, a + way * 0.25, 0.35 * s, 1.5 * s, 0.32, Color(1.0, 0.86, 0.55, 0.5), fx.DUST, 0.0, way * 1.5, fx.FACE, fx.luck() * TAU)


## The Gunship draws the air over itself from snout to tail.
static func cast_cloak_ship(fx: Node3D, u: RefCounted, _e: Dictionary) -> void:
	var ahead := Vector3(cos(u.face), 0.0, sin(u.face))
	for i in 7:
		var p: Vector3 = fx.body_of(u) + ahead * (1.0 - i * 0.32)
		fx.puff(Looks.GLOW, p, ahead * -0.6, 0.50, 0.16, 0.34, Color(0.50, 0.85, 1.0, 0.45), 0.0, 1.0, 0.0, 0.0, 0.05 + i * 0.045)
		if i % 2 == 0:
			fx.puff(Looks.SPARK, p + fx.spread(0.25, 0.2), ahead * -1.4, 0.04, 0.02, 0.45, Color(0.75, 0.97, 1.0), 0.0, 1.0, 0.0, 0.8, 0.05 + i * 0.045)
