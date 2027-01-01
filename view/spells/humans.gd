extends RefCounted
## The Humans: steel, steam, blue light and orange fire. See view/fx_spells.gd.

const S := preload("res://view/fx_spells.gd")


# --- the Hacker ---

## A fork of blue light jumps over and bites.
static func cast_jam(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t == null:
		return
	var a: Vector3 = s.fx.tip_of(u)
	var b: Vector3 = s.fx.body_of(t)
	s.film(S.STAR, S.BLUE, a, 0.25, 0.5, 0.18)
	for i in 3:
		s.bolt(S.BLUE, a, b + s.fx.spread(t.r * 0.5, 0.3), 0.15 - 0.03 * i, 0.22, 0.07 * i, 0.13, 3)
	s.film(S.STAR, S.BLUE, b + s.fx.cam.basis.z * t.r, 0.8 + t.r * 0.5, 1.1 + t.r * 0.5, 0.26, 0.04)
	s.lay(S.COG, S.BLUE, s.fx.body_of(t, 0.0) + Vector3(0, 0.03, 0), t.r + 0.2, t.r + 0.9, 0.45, 12.0, 0.04, 0.0, Color.WHITE, 2.0, t.air)
	s.fx.light(b, S.color(S.BLUE), 3.0, 4.0, 0.25)


# --- the Marksman ---

static func held_snipe(s: S, u: RefCounted, _at: Vector3, k: float, t: RefCounted, _delta: float) -> void:
	if t == null:
		return
	var a: Vector3 = s.fx.tip_of(u)
	var b: Vector3 = s.fx.body_of(t)
	s.stroke_now(S.BLUE, a, b, 0.02 + 0.015 * k, 0.02 + 0.015 * k, 0, 0.5, Color(1, 1, 1, 0.45 + 0.45 * k))
	var p: Vector3 = b + s.fx.cam.basis.z * (t.r + 0.3)
	var x: Vector3 = s.fx.cam.basis.x
	var y: Vector3 = s.fx.cam.basis.y
	for i in 4: # four wedges that close in on him
		var w: float = PI / 4.0 + i * PI / 2.0 + (1.0 - k) * 1.2
		var d := x * cos(w) + y * sin(w)
		s.stroke_now(S.BLUE, p + d * (t.r * 0.55 + 1.35 - 0.85 * k), p + d * (t.r * 0.55 + 0.75 - 0.60 * k), 0.085, 0.015, 0, 0.6)
	s.fx.puff_now(s.fx.Looks.GLOW, a, 0.25 + 0.45 * k, S.color(S.BLUE))


static func done_snipe(s: S, u: RefCounted, c: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(c.u)
	var a: Vector3 = s.fx.tip_of(u)
	var b: Vector3 = s.fx.body_of(t) if t != null else s.fx.land_at(c.p, 0.6)
	var way := (b - a).normalized()
	var r: float = t.r if t != null else 0.5
	s.stroke(S.BLUE, a, b + way * (r + 1.2), 0.06, 0.24, 0.24, 0.0, 0, 0.03, 1.0)
	s.stroke(S.STEAM, a, b, 0.10, 0.06, 0.50, 0.03, 1, 0.0, 0.0, Color(0.85, 0.93, 1.0, 0.8))
	s.film(S.SPURT, S.FIRE, a, 0.55, 0.75, 0.22, 0.0, way * 0.5, S.ALONG)
	s.film(S.STAR, S.BLUE, b - way * r * 0.5 + s.fx.cam.basis.z * (r + 0.6), 0.9 + r * 0.4, 1.3 + r * 0.5, 0.28, 0.02)
	s.film(S.SPURT, S.BLUE, b + way * r * 0.5, 0.75, 1.0, 0.30, 0.03, way * 1.5, S.ALONG, 0.0, 2.0, 0.0, S.STEAM)
	s.fx.light(b, S.color(S.BLUE), 3.0, 4.0, 0.2)
	if t != null:
		s.fx.hurt(t, b, way, 3.0)


## The bomb when it comes. The thread of light from his glass is in states3d.gd.
static func area_nuke(s: S, z: Dictionary, at: Vector3, r: float, gone: float, left: float, _lasts: float, _delta: float) -> void:
	s.lay_now(S.WAVE, s.fx.zones.paint_of(z), at, r * (1.0 - fposmod(gone * 10.0, 1.0)) + 0.3, 0.35, 24.0, 0.0, Color(1, 1, 1, 0.55))
	if left < 0.9:
		var p := at + Vector3(-left * 7.0, left * 26.0, -left * 3.0)
		var up := Vector3(-7.0, 26.0, -3.0).normalized()
		var x := up.cross(Vector3.BACK).normalized()
		s.body("nuke", S.STEAM, p, Basis(x, up, x.cross(up)).scaled(Vector3.ONE * 1.5))
		s.stroke_now(S.FIRE, p + up * 2.2, p + up * 7.0, 0.42, 0.05, 1, 1.0)
		s.lay_now(S.BURNT, S.EARTH, at, 2.2 - 1.4 * left, 0.1, 9.0, 0.0, Color(0.3, 0.3, 0.4, 0.5))


static func done_nuke(s: S, _u: RefCounted, c: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(c.p)
	var r: float = s.fx.world.Defs.ABILITIES.nuke.r
	s.fx.light(g + Vector3(0, 3, 0), Color(1, 0.8, 0.5), 9.0, r * 2.2, 0.9)
	s.flash(g + Vector3(0, 1.2, 0), 6.0, S.FIRE)
	s.lay(S.LIGHT, S.FIRE, g, r * 1.2, r * 1.3, 0.9)
	s.lay(S.BURNT, S.EARTH, g, r * 0.96, r * 0.96, 8.0, 9.0, 0.06, 0.4, Color(0.5, 0.46, 0.52, 0.8))
	s.lay(S.CRACKS, S.FIRE, g, r * 0.78, r * 0.80, 6.0, 13.0, 0.08, 1.0)
	s.lay(S.RAYS, S.FIRE, g, r * 0.3, r * 0.98, 0.42, 26.0)
	for i in 3: # it stops where it no longer hurts
		s.lay(S.WAVE, [S.FIRE, S.SUN, S.DUST][i], g, r * 0.15, r * (1.0 - 0.04 * i), 0.55 + 0.16 * i, 9.0, 0.07 * i)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.12, 0), r * 0.6, r * 1.10, 1.5, 0.12, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	for i in 9: # a skirt of fire
		var a := TAU * i / 9.0
		var d := Vector3(cos(a), 0, sin(a))
		s.film(S.BLAST, S.FIRE, g + d * 1.4 + Vector3(0, 0.4, 0), 1.5, 2.3, 1.0 + 0.3 * s.fx.luck(), 0.04 + 0.05 * s.fx.luck(), d * r * 1.7, S.FACE, 0.0, 2.6)
	s.film(S.BLAST, S.FIRE, g + Vector3(0, 1.8, 0), 4.6, 5.8, 1.1, 0.0, Vector3(0, 1.0, 0))
	for i in 5: # the stem
		s.film(S.BLAST, S.FIRE, g + Vector3(0, 0.8 + i * 0.9, 0), 1.0, 1.6, 1.5 + 0.1 * i, 0.14 + 0.06 * i, Vector3(0, 2.6, 0), S.FACE, 0.0, 1.2)
	for i in 7: # the cap
		var a := TAU * i / 7.0
		s.film(S.BLAST, S.FIRE, g + Vector3(cos(a) * 0.8, 4.6, sin(a) * 0.8), 1.3, 2.3, 2.0 + 0.2 * s.fx.luck(), 0.30 + 0.05 * s.fx.luck(), Vector3(cos(a) * 2.2, 1.7, sin(a) * 2.2), S.FACE, 0.0, 1.1)
	s.fx.throw_(s.fx.chips, g + Vector3(0, 0.5, 0), 26, Vector3.UP, 9.0, 0.24, Color(0.28, 0.22, 0.18), 0.8)
	s.fx.jolt(g, 1.0)


# --- the Cruiser ---

## It draws the light in, until the ball is as large as its bow.
static func held_yamato(s: S, u: RefCounted, _at: Vector3, k: float, t: RefCounted, delta: float) -> void:
	var p: Vector3 = s.fx.units.place_of(u.id, "mouth", s.fx.tip_of(u))
	s.film(S.ORB, S.FIRE, p, 0.1 + 0.85 * k, 0.1 + 0.85 * k, 0.06)
	s.fx.puff_now(s.fx.Looks.GLOW, p, 0.5 + 1.1 * k, S.color(S.FIRE) * Color(1, 1, 1, 0.5))
	if s.fx.luck() < delta * 34.0:
		var off: Vector3 = s.fx.spread(1.0, 0.8).normalized() * (1.3 + 1.1 * s.fx.luck())
		s.stroke(S.FIRE, p + off, p + off * 0.25, 0.015, 0.09, 0.22, 0.0, 0, 0.12, 0.8)
	if t != null:
		var b: Vector3 = s.fx.body_of(t)
		s.stroke_now(S.FIRE, p, b, 0.02, 0.02, 0, 0.5, Color(1, 1, 1, 0.5))
		s.lay_now(S.COG, S.FIRE, s.fx.land_at(t.pos), t.r + 1.5 - 1.1 * k, 0.2, 14.0, s.fx.now * 2.0)


static func held_yamato_free(s: S, u: RefCounted, at: Vector3, k: float, t: RefCounted, delta: float) -> void:
	held_yamato(s, u, at, k, t, delta)


static func done_yamato(s: S, u: RefCounted, c: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(c.u)
	var a: Vector3 = s.fx.units.place_of(u.id, "mouth", s.fx.tip_of(u))
	var b: Vector3 = s.fx.body_of(t) if t != null else s.fx.land_at(c.p, 0.6)
	var way := (b - a).normalized()
	s.film(S.STAR, S.FIRE, a, 1.1, 1.5, 0.22)
	s.stroke(S.FIRE, a, b, 0.34, 0.50, 0.42, 0.0, 0, 0.06, 1.0)
	var side := way.cross(Vector3.UP).normalized()
	var up := side.cross(way).normalized()
	var was := Vector3.INF
	for i in 15: # a ribbon that winds about it
		var k := i / 14.0
		var w := k * 15.0
		var p := a.lerp(b, k) + (side * cos(w) + up * sin(w)) * 0.55
		if was != Vector3.INF and sin(w - 0.5) > -0.55:
			s.stroke(S.SUN, was, p, 0.075, 0.075, 0.34, 0.05 * k + 0.02)
		was = p
	if t != null:
		b = s.fx.skin_of(t, b, way)
	s.lay(S.LIGHT, S.FIRE, s.fx.land_at(Vector2(a.x, a.z)), 3.0, 3.2, 0.3)
	s.burst(b, 1.9, S.FIRE, 0.05)
	s.film(S.BLAST, S.FIRE, b + s.fx.spread(0.7, 0.5), 0.9, 1.3, 0.6, 0.16)
	s.fx.throw_(s.fx.shards, b, 7, way * 0.4 + Vector3.UP * 0.4, 5.0, 0.13, Color(0.45, 0.43, 0.45), 0.6, 0.05)
	s.fx.jolt(b, 0.3)
	if t != null:
		s.fx.hurt(t, b, way, 3.0, 0.05)


static func done_yamato_free(s: S, u: RefCounted, c: Dictionary) -> void:
	done_yamato(s, u, c)


# --- the Raider ---

static func area_charge(s: S, z: Dictionary, at: Vector3, _r: float, gone: float, left: float, lasts: float, delta: float) -> void:
	var beat := 1.0 + 0.10 * gone * sin((lasts - left) * (lasts - left) * 9.0)
	var flown := clampf((lasts - left - 0.15) / 0.34, 0.0, 1.0) # in the clip until it leaves his hand
	var turn := Basis(Vector3.UP, 0.6)
	if flown < 1.0:
		var by: RefCounted = s.fx.world.unit(z.src)
		if flown <= 0.0 or by == null:
			return
		at = s.fx.Humans.bone(s.fx, by, "hand.R", s.fx.body_of(by)).lerp(at, flown) + Vector3(0, 6.0 * flown * (1.0 - flown), 0)
		turn = Basis(Vector3.RIGHT, flown * 9.0)
	s.body("bomb", S.SMOKE, at, turn.scaled(Vector3.ONE * lerpf(0.75, 1.2, flown) * beat))
	var tip := at + Vector3(0, 0.86 * beat, 0)
	s.film(S.STAR, S.FIRE, tip, 0.30, 0.30, 0.08, 0.0, Vector3.ZERO, S.FACE, s.fx.luck() * TAU)
	if s.fx.luck() < delta * 22.0:
		s.fx.sparks(tip, Vector3.UP, 1, 2.4, Color(1.0, 0.8, 0.4))


static func over_charge(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	s.burst(g + Vector3(0, 0.4, 0), z.r, S.FIRE)
	s.lay(S.RAYS, S.FIRE, g, z.r * 0.3, z.r * 1.0, 0.30, 17.0)
	s.fx.throw_(s.fx.chips, g, 9, Vector3.UP * 0.6, 5.0, 0.11, s.fx.earth(g) * 0.75, 0.4)
	s.fx.jolt(g, 0.2)


# --- the Thunderer ---

static func held_barrage(s: S, u: RefCounted, _at: Vector3, _k: float, t: RefCounted, _delta: float) -> void:
	if t != null:
		s.lay_now(S.COG, S.FIRE, s.fx.land_at(t.pos), t.r + 0.55, 0.3, 14.0, s.fx.now * 1.4, Color(1, 1, 1, 0.9))


## One of its shells: from the left and the right barrel in turn, high over the field.
static func shot_barrage(s: S, u: RefCounted, t: RefCounted) -> void:
	var a: Vector3 = s.fx.tip_of(u)
	var n: int = s.fx.world.tick / 4
	if u.channel.get("a", "") == "barrage": # the bell that swings up now
		a = s.fx.units.place_of(u.id, "tip" if (s.fx.world.tick - int(u.channel.from)) / 8 % 2 == 0 else "tip2", a)
	var b: Vector3 = s.fx.body_of(t, 0.5) + s.fx.spread(t.r * 1.1, 0.4) - Vector3(0, 0.2, 0)
	var way := (b - a).normalized()
	s.film(S.SPURT, S.FIRE, a, 0.5, 0.7, 0.26, 0.0, way + Vector3(0, 0.8, 0), S.ALONG)
	s.lob(S.FIRE, a, b, 1.3, 0.10, 0.22, 0.14)
	s.lob(S.STEAM, a, b, 1.3, 0.07, 0.22, 0.45, 0.02, 1)
	b = s.fx.skin_of(t, b, way)
	s.film(S.STAR, S.FIRE, b, 0.55, 0.75, 0.16, 0.22)
	s.film(S.BLAST, S.FIRE, b, 0.55, 0.85, 0.45, 0.23, Vector3(0, 0.6, 0))
	if n % 2 == 0:
		s.fx.hurt(t, b, way, 2.0, 0.23)


## A canister that bursts: steam, and blue light that runs along the plates and eats them.
static func cast_corrode(s: S, u: RefCounted, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.to)
	var r: float = s.fx.world.Defs.ABILITIES.corrode.r
	s.lob(S.BLUE, s.fx.units.place_of(u.id, "flask", s.fx.tip_of(u)), g, 1.2, 0.13, 0.15, 0.12)
	s.film(S.STAR, S.BLUE, g + Vector3(0, 0.4, 0), 0.9, 1.3, 0.22, 0.14)
	s.lay(S.WAVE, S.BLUE, g, r * 0.3, r * 1.02, 0.42, 9.0, 0.14)
	s.lay(S.RAYS, S.BLUE, g, r * 0.3, r * 0.95, 0.40, 19.0, 0.14)
	for i in 7:
		var a := i * 2.4
		var d := Vector3(cos(a), 0.15, sin(a)) * sqrt((i + 0.5) / 7.0)
		s.film(S.PUFF, S.STEAM, g + d * 0.4 + Vector3(0, 0.3, 0), 0.5, 1.0, 0.9, 0.14 + 0.02 * i, d * r * 1.7, S.FACE, 0.0, 2.4)


## A bell of blue light falls shut: shields, energy and cloaks go out in it.
static func cast_blackout(s: S, _u: RefCounted, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.to)
	var r: float = s.fx.world.Defs.ABILITIES.blackout.r
	s.film(S.STAR, S.BLUE, g + Vector3(0, 0.5, 0), r * 0.8, r * 1.1, 0.24, 0.11)
	s.lay(S.COG, S.BLUE, g, r * 0.5, r * 1.02, 0.60, 12.0, 0.11, 0.0, Color.WHITE, 2.0)
	s.lay(S.BURNT, S.EARTH, g, r, r, 1.6, 9.0, 0.14, 0.0, Color(0.35, 0.4, 0.75, 0.6))
	for i in 8:
		var a := TAU * i / 8.0
		var d := Vector3(cos(a), 0, sin(a)) * r
		s.bolt(S.BLUE, g + Vector3(0, 1.7, 0), g + d, 0.085, 0.22, 0.11 + 0.02 * i, 0.22, 1)
	s.fx.light(g, S.color(S.BLUE), 2.5, 4.0, 0.3, 0.1)


## Steam closes round him, and when it is gone so is he.
static func cast_cloak(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0)
	var tall: float = s.fx.units.tall(u)
	s.film(S.SWIRL, S.BLUE, g + Vector3(0, tall * 0.5, 0), u.r + 0.3, u.r + 0.8, 0.45)
	s.lay(S.COG, S.BLUE, g + Vector3(0, 0.03, 0), u.r + 0.9, u.r + 0.2, 0.4, 10.0, 0.0, 0.0, Color.WHITE, 3.0, u.air)
	for i in 4:
		var d: Vector3 = Vector3(cos(i * 1.6), 0, sin(i * 1.6)) * (u.r + 0.1)
		s.film(S.PUFF, S.STEAM, g + d + Vector3(0, tall * 0.35, 0), 0.25 + u.r * 0.3, 0.5 + u.r * 0.5, 0.6, 0.03 * i, Vector3(0, 0.6, 0))


static func cast_cloak_ship(s: S, u: RefCounted, e: Dictionary) -> void:
	cast_cloak(s, u, e)


# --- the Rover ---

static func cast_lock_on(s: S, u: RefCounted, e: Dictionary) -> void:
	var t: RefCounted = s.fx.world.unit(e.t)
	if t != null:
		s.lay(S.COG, S.BLOOD, s.fx.body_of(t, 0.0) + Vector3(0, 0.04, 0), t.r + 2.0, t.r + 0.4, 0.4, 8.0, 0.0, 0.0, Color.WHITE, -3.0, t.air)
		s.stroke(S.BLOOD, s.fx.units.place_of(u.id, "eye", s.fx.tip_of(u)), s.fx.body_of(t), 0.05, 0.03, 0.3, 0.0, 0, 0.1, 0.6)


## Who is locked on bears four red wedges, and a thread leads to the gun.
static func state_locking(s: S, u: RefCounted, _at: Vector3, _tick: float, _delta: float) -> void:
	var t: RefCounted = s.fx.world.unit(u.buffs.locking.v)
	if t == null:
		return
	var b: Vector3 = s.fx.body_of(t) + s.fx.cam.basis.z * (t.r + 0.3)
	if s.fx.world.tick - u.fire_tick > 20: # then his tracers show it
		s.stroke_now(S.BLOOD, s.fx.units.place_of(u.id, "eye", s.fx.tip_of(u)), s.fx.body_of(t), 0.018, 0.03, 0, 0.5, Color(1, 1, 1, 0.55))
	var far: float = t.r * 0.8 + 0.45 + 0.05 * sin(s.fx.now * 8.0)
	for i in 4:
		var w: float = PI / 4.0 + i * PI / 2.0
		var d: Vector3 = s.fx.cam.basis.x * cos(w) + s.fx.cam.basis.y * sin(w)
		s.stroke_now(S.BLOOD, b + d * (far + 0.32), b + d * far, 0.085, 0.015, 0, 0.6)


# --- ships and carts ---

static func cast_boost(s: S, u: RefCounted, _e: Dictionary) -> void:
	var back := Vector3(-cos(u.face), 0, -sin(u.face))
	var p: Vector3 = s.fx.body_of(u) + back * u.r * 0.8
	s.film(S.SPURT, S.BLUE, p, 1.0, 1.4, 0.4, 0.0, back * 2.0, S.ALONG, 0.0, 2.0, 0.0, S.STEAM)
	s.film(S.STAR, S.BLUE, p, 0.6, 0.9, 0.2)
	for i in 4:
		s.film(S.PUFF, S.STEAM, p + back * 0.4 * i, 0.3, 0.75, 0.7, 0.04 * i, back * 2.4)


## Who goes in is drawn up in blue light; who comes out is set down in it.
static func cast_load(s: S, u: RefCounted, e: Dictionary) -> void:
	_hatch(s, u, s.fx.land_at(e.to), true)


static func cast_unload(s: S, u: RefCounted, e: Dictionary) -> void:
	_hatch(s, u, s.fx.land_at(e.to), false)


static func _hatch(s: S, u: RefCounted, g: Vector3, up: bool) -> void:
	var paint: int = {"beasts": S.BILE, "plants": S.DEW}.get(u.d.race, S.BLUE)
	var top: Vector3 = s.fx.body_of(u, 0.3)
	if top.distance_to(g) < 0.8 or u.pos.distance_to(Vector2(g.x, g.z)) < u.r + 0.3:
		g = s.fx.land_at(u.pos + Vector2(0, u.r + 0.9))
	s.lay(S.COG, paint, g, 1.9 if up else 0.5, 0.7 if up else 1.9, 0.6, 12.0, 0.0, 0.0, Color.WHITE, 2.5)
	s.lay(S.LIGHT, paint, g, 2.0, 2.2, 0.6)
	s.stroke(paint, top, g, 0.16, 0.62, 0.5, 0.0, 0, 0.10, -0.6, Color(1, 1, 1, 0.55)) # a cone of light
	for i in 7:
		var d := Vector3(cos(i * TAU / 7.0), 0, sin(i * TAU / 7.0)) * 0.75
		var a := g + d + Vector3(0, 0.1, 0)
		var b := top + d * 0.3
		s.stroke(paint, a if up else b, b if up else a, 0.03, 0.12, 0.42, 0.05 * i, 0, 0.16, 0.8)
	s.film(S.STAR, paint, top if up else g + Vector3(0, 0.3, 0), 0.8, 1.3, 0.24, 0.14)


## The ship winds itself up; where it will be, a cog of light turns ever faster.
static func held_jump(s: S, u: RefCounted, at: Vector3, k: float, _t: RefCounted, delta: float) -> void:
	var c: Dictionary = u.channel
	var big: float = (u.r + 0.6) * k
	s.film(S.ORB, S.BLUE, at + Vector3(0, 0.6, 0), big * 1.1, big * 1.1, 0.06, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(1, 1, 1, 0.35 + 0.35 * k))
	s.lay_now(S.COG, S.BLUE, at, (u.r + 1.4) * (1.3 - 0.3 * k), 0.2, 16.0, s.fx.now * (1.0 + 7.0 * k * k), Color.WHITE, 0.5, true)
	var there: Vector3 = s.fx.land_at(c.p, s.fx.Units.FLY)
	s.lay_now(S.COG, S.BLUE, there, u.r + 1.2, 0.2, 16.0, -s.fx.now * (1.0 + 7.0 * k * k), Color(1, 1, 1, 0.5 + 0.5 * k), 0.5, true)
	if s.fx.luck() < delta * 26.0 * k:
		var off: Vector3 = s.fx.spread(1.0, 0.6).normalized() * (u.r + 1.6)
		s.stroke(S.BLUE, at + off, at + off * 0.3, 0.015, 0.08, 0.2, 0.0, 0, 0.1, 0.8)


static func done_jump(s: S, u: RefCounted, c: Dictionary) -> void:
	for p: Vector2 in [c.was, c.p]:
		var g: Vector3 = s.fx.land_at(p, s.fx.Units.FLY + 0.5)
		s.film(S.STAR, S.BLUE, g, u.r + 1.2, u.r + 2.0, 0.28)
		s.lay(S.WAVE, S.BLUE, g, 0.6, u.r + 2.6, 0.45, 9.0, 0.0, 0.0, Color.WHITE, 0.0, true)
		for i in 7:
			var d := Vector3(cos(i * 0.9), 0.1, sin(i * 0.9))
			s.film(S.PUFF, S.STEAM, g + d * u.r * 0.6, 0.5, 1.0, 0.8, 0.02 * i, d * 3.0)
		s.fx.light(g, S.color(S.BLUE), 3.5, 6.0, 0.3)


## It is set down with a clank, and unfolds.
static func cast_autogun(s: S, u: RefCounted, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.to)
	s.stroke(S.BLUE, s.fx.body_of(u, 0.3), g, 0.06, 0.20, 0.28, 0.0, 0, 0.08, 0.8)
	s.flash(g + Vector3(0, 0.4, 0), 1.3, S.BLUE, 0.07)
	s.lay(S.COG, S.BLUE, g, 0.6, 1.9, 0.7, 12.0, 0.06, 0.0, Color.WHITE, 2.5)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.08, 0), 0.9, 1.8, 0.65, 0.08, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	for i in 4:
		var d := Vector3(cos(i * 1.57 + 0.8), 0.3, sin(i * 1.57 + 0.8))
		s.film(S.PUFF, S.STEAM, g + d * 0.5, 0.35, 0.75, 0.6, 0.1, d * 2.4)
	s.fx.sparks(g + Vector3(0, 0.4, 0), Vector3.UP, 12, 4.2, Color(1.0, 0.8, 0.4), 0.08)


# --- what changes its form ---

## Steam comes out of the joints while it turns over.
static func change_humans(s: S, u: RefCounted, _e: Dictionary) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0)
	var wait: float = (float(u.channel.end) - s.fx.world.tick) / 20.0 if not u.channel.is_empty() else 1.0
	s.lay(S.COG, S.BLUE, g + Vector3(0, 0.03, 0), u.r + 0.25, u.r + 0.45, minf(wait, 1.2), 14.0, 0.0, 0.0, Color(1, 1, 1, 0.9), 1.6, u.air)
	for i in 6:
		var a := TAU * i / 6.0 + 0.3
		var d := Vector3(cos(a), 0.25, sin(a))
		s.film(S.PUFF, S.STEAM, g + d * u.r * 0.8 + Vector3(0, 0.25, 0), 0.16 + 0.1 * u.r, 0.36 + 0.28 * u.r, 0.65, minf(wait, 2.4) * 0.14 * i, d * 1.8)


## It locks: a blow of steam, dust from under it, sparks.
static func changed_humans(s: S, u: RefCounted) -> void:
	var g: Vector3 = s.fx.body_of(u, 0.0)
	s.lay(S.COG, S.BLUE, g + Vector3(0, 0.03, 0), u.r + 0.1, u.r + 0.8, 0.42, 14.0, 0.0, 0.2, Color.WHITE, 2.0, u.air)
	s.fx.sparks(g + Vector3(0, 0.5, 0), Vector3.UP, 6, 3.4, Color(1.0, 0.8, 0.4))
	if not u.air:
		s.film(S.RING, S.DUST, g + Vector3(0, 0.08, 0), u.r + 0.2, u.r + 0.9, 0.6, 0.0, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	for i in 2:
		var side := Vector3(-sin(u.face), 0.3, cos(u.face)) * (1.0 if i == 0 else -1.0)
		s.film(S.PUFF, S.STEAM, g + side * u.r * 0.9 + Vector3(0, 0.35, 0), 0.25, 0.7, 0.6, 0.0, side * 2.6)


# --- the Citadel and the Marshal ---

static func zone_reveal(s: S, z: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(z.pos)
	var paint: int = s.fx.zones.paint_of(z)
	s.lay(S.WAVE, paint, g, 0.5, z.r, 0.9, 9.0)
	if paint == S.BLUE:
		s.stroke(S.BLUE, g + Vector3(0, 22, 0), g, 0.10, 0.5, 0.45, 0.0, 0, 0.10, 0.5)
		s.lay(S.COG, S.BLUE, g, 0.6, 2.4, 0.8, 12.0, 0.1, 0.0, Color.WHITE, 1.5)
	else:
		s.lay(S.EYE, S.DEW, g, 2.4, 2.8, 1.4, 9.0)
		s.lay(S.LIGHT, S.DEW, g, z.r * 0.6, z.r * 0.7, 0.6)


## The Standard comes down and bites into the ground.
static func cast_p_standard(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	var r: float = s.fx.world.Defs.POWERS.p_standard.r
	s.stroke(S.SUN, g + Vector3(0, 16, 0), g, 0.02, 0.28, 0.28, 0.0, 0, 0.1, 0.8)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), 0.6, 2.4, 0.7, 0.1, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.lay(S.WAVE, S.SUN, g, 0.5, r, 0.6, 9.0, 0.1)


## Its pole and its cloth, in the owner's colour, for as long as it stands. Gold crosses rise where it mends.
static func area_standard(s: S, z: Dictionary, at: Vector3, r: float, _gone: float, left: float, lasts: float, delta: float) -> void:
	var up := clampf((lasts - left) * 6.0 - 0.4, 0.0, 1.0) * clampf(left * 2.0, 0.0, 1.0)
	if up <= 0.0:
		return
	var own: Color = s.fx.zones.side(z.owner)
	var tall := 4.2 * up
	var x: Vector3 = s.fx.cam.basis.x
	s.stroke_now(S.EARTH, at, at + Vector3(0, tall, 0), 0.11, 0.09, 0, 0.0)
	s.stroke_now(S.SUN, at + Vector3(0, tall, 0), at + Vector3(0, tall + 0.4, 0), 0.16, 0.02, 0, 0.6)
	for row in 5: # the cloth, in strokes side by side that roll with the wind
		var high := tall - 0.25 - row * 0.3 * up
		var was := at + Vector3(0, high, 0)
		for i in range(1, 7):
			var k := i / 6.0
			var p := at + x * 2.3 * k * up + Vector3(0, high - 0.22 * k * k + sin(s.fx.now * 5.0 - k * 5.0) * 0.17 * k, 0)
			s.stroke_now(S.DUST, was, p, 0.19, 0.19, 3, 0.0, own if row != 2 else Color("ffd24a"), 0.2 + 0.1 * row)
			was = p
	if s.fx.luck() < delta * 7.0:
		s.fx.puff(s.fx.Looks.CROSS, at + s.fx.spread(r * 0.85, 0.3), Vector3(0, 1.2, 0), 0.15, 0.11, 0.9, Color(1.0, 0.85, 0.35), 0, 1)


static func cast_p_barrage(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	var r: float = s.fx.world.Defs.POWERS.p_barrage.r
	s.lay(S.COG, S.SUN, g, r * 1.5, r, 0.6, 26.0, 0.0, 0.0, Color.WHITE, 0.8)


## They come in from behind the Marshal on tails of steam.
static func cast_p_gunships(s: S, _u: Variant, e: Dictionary) -> void:
	_arrive(s, e, 5, 0.9, 0.30)


static func cast_p_daybreak(s: S, _u: Variant, e: Dictionary) -> void:
	_arrive(s, e, 1, 0.0, 0.85)
	var p: Vector3 = s.fx.land_at(e.pos, s.fx.Units.FLY + 0.5)
	s.lay(S.WAVE, S.SUN, p, 1.0, 5.5, 0.6, 9.0, 0.16, 0.0, Color.WHITE, 0.0, true)
	s.lay(S.RAYS, S.SUN, p, 1.0, 5.0, 0.55, 18.0, 0.14, 0.0, Color.WHITE, 0.0, true)
	s.fx.light(p, S.color(S.SUN), 3.0, 8.0, 0.5, 0.15)


static func _arrive(s: S, e: Dictionary, n: int, apart: float, wide: float) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	for i in n:
		var p := g + Vector3(0, s.fx.Units.FLY + 0.6, 0) + Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * sqrt(i) * apart
		var far := p + Vector3(-22, 4, 5)
		s.stroke(S.BLUE, far, p, 0.02, wide, 0.42, 0.03 * i, 0, 0.14, 0.9)
		s.stroke(S.STEAM, far.lerp(p, 0.3), p - Vector3(0.6, 0, 0), 0.05, wide * 0.9, 0.9, 0.05 + 0.03 * i, 1, 0.14)
		s.lay(S.COG, S.BLUE, p - Vector3(0, 0.5, 0), 0.5, 1.6 + wide * 2.5, 0.5, 14.0, 0.14 + 0.03 * i, 0.0, Color.WHITE, 2.0, true)


## A shell of the guns behind the field.
static func strike_fire(s: S, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.lay(S.BURNT, S.EARTH, g, 0.2, 0.7, 0.16, 9.0, 0.0, 0.0, Color(0.25, 0.25, 0.35, 0.6))
	s.stroke(S.FIRE, g + Vector3(-3.5, 15, -2.5), g, 0.03, 0.22, 0.20, 0.0, 0, 0.13, 0.8)
	s.stroke(S.STEAM, g + Vector3(-3.5, 15, -2.5), g + Vector3(-0.3, 1.2, -0.2), 0.03, 0.14, 0.55, 0.05, 1, 0.12)
	s.burst(g + Vector3(0, 0.4, 0), e.r, S.FIRE, 0.13)
	s.fx.throw_(s.fx.chips, g, 5, Vector3.UP * 0.6, 4.5, 0.11, s.fx.earth(g) * 0.75, 0.4, 0.14)
