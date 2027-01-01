extends RefCounted
## The sign on whom a spell still holds: state_<buff>(s, unit, where, tick, delta), each frame. Small, at the feet or round the body, in
## the paint of whose magic it is, so that a crowd of them stays a crowd.

const S := preload("res://view/fx_spells.gd")


static func _feet(u: RefCounted, at: Vector3, s: S) -> Vector3:
	return Vector3(at.x, s.fx.ground.height_at(Vector2(at.x, at.z)) if not u.air else at.y, at.z) # who flies wears it up there


## Something turning round his feet while it lasts.
static func _wreath(s: S, u: RefCounted, at: Vector3, shape: int, paint: int, parts: float, wide := 0.30, speed := 0.0, strong := 1.0) -> void:
	s.lay_now(shape, paint, _feet(u, at, s), u.r + wide, 0.4, parts, s.fx.now * speed + u.id, Color(1, 1, 1, strong), fposmod(u.id * 0.37, 1.0), u.air)


## Tongues of fire at his heels.
static func state_stim(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	_wreath(s, u, at, S.FIRES, S.FIRE, 9.0, 0.24, 2.2, 0.95)
	if u.moving and s.fx.luck() < delta * 9.0:
		var back := Vector3(-cos(u.face), 0, -sin(u.face))
		var p: Vector3 = at + back * u.r * 0.5 + s.fx.spread(u.r * 0.6, 0.0) + Vector3(0, 0.25, 0)
		s.stroke(S.FIRE, p, p + back * 0.7, 0.07, 0.01, 0.22, 0.0, 0, 0.0, 1.0)


static func state_rush(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	_wreath(s, u, at, S.WREATH, S.BONE, 7.0, 0.30, 2.4, 0.8)
	if u.moving and s.fx.luck() < delta * 4.0:
		s.film(S.PUFF, S.DUST, _feet(u, at, s) + Vector3(0, 0.15, 0), 0.25, 0.5, 0.45, 0.0, Vector3.ZERO, S.FACE, s.fx.luck(), 2.0, 0.0, S.SMOKE, s.dust_tint(at))


static func state_boost(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	var back := Vector3(-cos(u.face), 0, -sin(u.face))
	var p: Vector3 = at + Vector3(0, s.fx.units.tall(u) * 0.4, 0) + back * u.r * 0.8
	s.stroke_now(S.BLUE, p, p + back * (1.1 + 0.25 * sin(s.fx.now * 40.0)), 0.20, 0.02, 1, 1.0)
	if s.fx.luck() < delta * 16.0:
		s.film(S.PUFF, S.STEAM, p + back * 0.6, 0.22, 0.48, 0.5, 0.0, back * 2.0)


## Three rays of the sun that stand about him, and the beam's light in his petals.
static func state_aligned(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	_wreath(s, u, at, S.WREATH, S.SUN, 12.0, 0.45, 0.9)
	var mid: Vector3 = at + Vector3(0, s.fx.units.tall(u) * 0.55, 0)
	for i in 3:
		var a: float = s.fx.now * 1.6 + i * TAU / 3.0
		var d := Vector3(cos(a), 0.15 * sin(a * 2.0), sin(a))
		s.stroke_now(S.SUN, mid + d * (u.r + 0.42), mid + d * (u.r + 0.12), 0.02, 0.085, 0, 0.8)
	if s.fx.luck() < delta * 3.0:
		s.stroke(S.SUN, mid + s.fx.spread(1.3, 1.2), mid, 0.05, 0.01, 0.3, 0.0, 0, 0.15, 1.0)


## A cage of blue sparks over the machine, and a stopped cog under it.
static func state_jam(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	var tall: float = s.fx.units.tall(u)
	_wreath(s, u, at, S.COG, S.BLUE, 12.0, 0.25, 0.0, 0.8)
	if s.fx.luck() < delta * (6.0 + 3.0 * u.r):
		var a: float = s.fx.luck() * TAU
		var b: float = a + 1.0 + s.fx.luck() * 1.2
		var r: float = u.r * 0.95 + 0.1
		s.bolt(S.BLUE, at + Vector3(cos(a) * r, tall * (0.2 + 0.8 * s.fx.luck()), sin(a) * r), at + Vector3(cos(b) * r, tall * (0.2 + 0.8 * s.fx.luck()), sin(b) * r), 0.075, 0.16, 0.0, 0.25, 1)
	if s.fx.luck() < delta * 1.6:
		s.film(S.PUFF, S.SMOKE, at + Vector3(0, tall * 0.9, 0) + s.fx.spread(u.r * 0.4, 0.0), 0.18, 0.42, 0.8, 0.0, Vector3(0.2, 0.9, 0))


static func state_fungus_hold(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	_wreath(s, u, at, S.WET, S.BILE, 9.0, 0.26)
	if s.fx.luck() < delta * 2.5:
		s.fx.puff(s.fx.Looks.DROP, at + s.fx.spread(u.r, 0.7), Vector3(0, 1.0, 0), 0.09, 0.05, 0.5, Color(0.75, 0.88, 0.2), 6.0, 1.0)


static func state_corrode(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	_wreath(s, u, at, S.WET, S.BLUE, 7.0, 0.22, 0.0, 0.85)
	if s.fx.luck() < delta * 1.8:
		var p: Vector3 = at + s.fx.spread(u.r, s.fx.units.tall(u))
		s.fx.puff(s.fx.Looks.SPLINTER, p, Vector3(0, 1.2, 0) + s.fx.spread(0.8, 0.0), 0.09, 0.05, 0.6, Color(0.62, 0.62, 0.68), 5.0, 1.0, 5.0)


## An eye is open over who can be seen; not over one whom something else holds already.
static func state_shown(s: S, u: RefCounted, _at: Vector3, _tick: float, _delta: float) -> void:
	if not u.buffs.has("fungus_hold"):
		s.fx.puff_now(s.fx.Looks.EYE, s.fx.units.top_of(u, 0.40), 0.21, Color(1.0, 0.45, 0.30))


static func state_control(s: S, u: RefCounted, at: Vector3, _tick: float, _delta: float) -> void:
	_wreath(s, u, at, S.WREATH, S.PETAL, 8.0, 0.34, -1.4)
	s.fx.puff_now(s.fx.Looks.EYE, s.fx.units.top_of(u, 0.55), 0.32, Color(1.0, 0.45, 0.72))


static func state_fear(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	s.fx.puff_now(s.fx.Looks.CHEVRON, s.fx.units.top_of(u, 0.45), 0.26, Color(1.0, 0.86, 0.6), fposmod(s.fx.now, 0.6))
	if s.fx.luck() < delta * 5.0:
		s.film(S.PUFF, S.DUST, _feet(u, at, s) + Vector3(0, 0.12, 0), 0.18, 0.42, 0.4, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(at))


static func state_warp(s: S, u: RefCounted, at: Vector3, _tick: float, _delta: float) -> void:
	_wreath(s, u, at, S.WREATH, S.NIGHT, 6.0, 0.22, 0.25, 0.9)


## A bud of clear ice-blue petals holds him; they open when it is over.
static func state_stasis(s: S, u: RefCounted, at: Vector3, tick: float, _delta: float) -> void:
	var left: float = (u.buffs.stasis.until - tick) / 20.0
	var tall: float = s.fx.units.tall(u) * 1.25 + 0.3
	var wide: float = (u.r + 0.30) * 2.1 * clampf(left * 4.0, 0.0, 1.0)
	s.body("bud", S.DEW, at - Vector3(0, 0.1, 0), Basis(Vector3.UP, u.id * 1.7).scaled(Vector3(wide, tall, wide)), 0.55, 0.05, Color(1, 1, 1, 0.50))
	_wreath(s, u, at, S.WREATH, S.DEW, 9.0, 0.45)


static func state_heal(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	if s.fx.luck() < delta * 3.5:
		s.fx.puff(s.fx.Looks.CROSS, at + s.fx.spread(u.r, s.fx.units.tall(u) * 0.8), Vector3(0, 1.2, 0), 0.15, 0.11, 0.8, Color(0.6, 0.95, 0.4), 0, 0.8)


static func state_slow(s: S, u: RefCounted, at: Vector3, _tick: float, _delta: float) -> void:
	_wreath(s, u, at, S.WET, S.STEAM, 7.0, 0.22, 0.0, 0.7)


static func state_plague(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	if s.fx.luck() < delta * 7.0:
		s.fx.puff(s.fx.Looks.DROP, at + s.fx.spread(u.r, 0.5), Vector3(0, -0.5, 0), 0.10, 0.05, 0.6, Color(0.66, 0.84, 0.16), 6.0, 1.0)
	if s.fx.luck() < delta * 2.0:
		s.film(S.PUFF, S.MIRE, at + s.fx.spread(u.r * 0.6, 0.4), 0.25, 0.5, 0.7, 0.0, Vector3(0, 0.5, 0))


static func state_melt(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	if s.fx.luck() < delta * 5.0:
		s.fx.puff(s.fx.Looks.DROP, at + s.fx.spread(u.r, s.fx.units.tall(u) * 0.8), Vector3(0, 0.4, 0), 0.11, 0.06, 0.6, Color(0.80, 0.16, 0.14), 6.0, 1.0)


## A house that is gummed up: strings hang over it and bubbles come.
static func state_stop_work(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	_wreath(s, u, at, S.WET, S.BILE, 15.0, 0.35)
	s.fx.puff_now(s.fx.Looks.SHACKLE, s.fx.units.top_of(u, 0.5), 0.34, Color(0.75, 0.88, 0.25))
	if s.fx.luck() < delta * 4.0:
		s.film(S.SPLASH, S.BILE, at + s.fx.spread(u.r * 0.8, s.fx.units.tall(u) * 0.8) + s.fx.cam.basis.z * u.r * 0.5, 0.2, 0.45, 0.5)


## Shields from a friend: a wreath at the feet in the colour of who gave it. What strikes them shows by itself.
static func state_dewfall(s: S, u: RefCounted, at: Vector3, _tick: float, _delta: float) -> void:
	if u.extra > 0.0:
		_wreath(s, u, at, S.WREATH, S.DEW, 9.0, 0.30, 0.5)


static func state_barrier(s: S, u: RefCounted, at: Vector3, _tick: float, _delta: float) -> void:
	if u.extra > 0.0:
		_wreath(s, u, at, S.WREATH, S.SUN, 9.0, 0.34, 0.5)


static func state_saved(s: S, u: RefCounted, at: Vector3, _tick: float, delta: float) -> void:
	if u.extra > 0.0:
		_wreath(s, u, at, S.WREATH, S.SUN, 11.0, 0.40, 1.0)
		if s.fx.luck() < delta * 4.0:
			s.fx.puff(s.fx.Looks.PETAL, at + s.fx.spread(u.r, 0.6), Vector3(0, 1.2, 0), 0.12, 0.08, 0.7, Color(1.0, 0.82, 0.35), 0.0, 0.8, 4.0)


## Two brothers of one stone.
static func state_bond(s: S, u: RefCounted, at: Vector3, _tick: float, _delta: float) -> void:
	_wreath(s, u, at, S.COG, S.SUN, 9.0, 0.45, 0.4)
	if not u.d.has("bond"):
		return
	for o: RefCounted in s.fx.world.near(u.pos, float(u.d.bond) + 1.0, u.team): # light from one to the other: a broad band side by side, a thread before it breaks
		if o.kind != u.kind or o.id <= u.id or not o.buff("bond"):
			continue
		var far: float = u.pos.distance_to(o.pos)
		var k := clampf(1.0 - (far - 2.5) / (float(u.d.bond) - 2.5), 0.0, 1.0)
		var b: Vector3 = s.fx.land_at(o.pos)
		for i in 1 + int(round(2.0 * k)): # strands that wind about each other
			var w: float = s.fx.now * 2.6 + i * 2.1
			var h0: float = 1.55 + 0.32 * sin(w)
			var h1: float = 1.55 + 0.32 * sin(w + 2.4)
			var wide: float = 0.06 + 0.13 * k
			s.stroke_now(S.SUN, at + Vector3(0, h0, 0), Vector3(b.x, b.y + h1, b.z), wide, wide, 1, 1.0)
