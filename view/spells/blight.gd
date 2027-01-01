extends RefCounted
## The Blight's violet crystal and bile, and the guards of the camps. See view/fx_spells.gd.

const S := preload("res://view/fx_spells.gd")
const Plants := preload("res://view/spells/plants.gd")


# --- the Hex Warlord ---

static func cast_storm_hex(s: S, u: RefCounted, e: Dictionary) -> void:
	var a: Vector3 = s.fx.tip_of(u)
	s.film(S.STAR, S.ROT, a, 0.6, 0.9, 0.25)
	s.lob(S.ROT, a, s.fx.land_at(e.to, 1.6), 1.0, 0.16, 0.14, 0.14)
	s.spikes("crystal", S.ROT, s.fx.land_at(e.to), s.fx.world.Defs.ABILITIES.storm_hex.r * 0.97, 9, 0.9, 2.7, 0.1, 0.35, 0.8)


# --- the Moor Bull ---

## The land trembles and breaks outwards until it reaches as far as he will hurt (the area does that); stones hop.
static func area_slam(s: S, z: Dictionary, at: Vector3, r: float, gone: float, _left: float, _lasts: float, delta: float) -> void:
	if s.fx.luck() < delta * (6.0 + 22.0 * gone):
		var w: float = s.fx.luck() * TAU
		var p: Vector3 = s.fx.land_at(z.pos + Vector2.from_angle(w) * r * sqrt(s.fx.luck()) * gone)
		s.fx.bit(s.fx.chips, p, Vector3(0, 1.6 + 1.5 * gone, 0), 0.08, p.y, 0.5, s.fx.earth(at) * 0.75)


static func done_slam(s: S, u: RefCounted, c: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(c.p)
	for paw: String in ["pawF.L", "pawF.R"]: # his forefeet come down in this moment
		var p: Vector3 = s.fx.units.place_of(u.id, paw, s.fx.body_of(u, 0.0) + Vector3(cos(u.face), 0, sin(u.face)) * u.r)
		p = s.fx.land_at(Vector2(p.x, p.z))
		s.film(S.DIRT, S.DUST, p, 0.8, 1.25, 0.6, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(p))
		s.film(S.RING, S.DUST, p + Vector3(0, 0.1, 0), 0.5, 1.5, 0.6, 0.0, Vector3.ZERO, S.FLAT, s.fx.luck() * TAU, 2.0, 0.0, S.SMOKE, s.dust_tint(p))
		s.fx.throw_(s.fx.chips, p, 7, Vector3.UP * 0.9, 4.2, 0.12, s.fx.earth(p) * 0.7)
	var r: float = s.fx.world.Defs.ABILITIES.slam.r
	s.film(S.STAR, S.BONE, g + Vector3(0, 0.3, 0), r * 0.7, r * 0.9, 0.18)
	s.lay(S.CRACKS, S.FIRE, g, r, r, 3.5, 11.0)
	s.lay(S.WAVE, S.BONE, g, r * 0.3, r * 1.02, 0.32, 7.0)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), r * 0.8, r * 1.22, 0.8, 0.02, Vector3.ZERO, S.FLAT, s.fx.luck() * TAU, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.spikes("rock", S.EARTH, g, r * 0.78, 10, 1.2, 1.4, 0.0, 0.55, 0.85)
	s.spikes("rock", S.EARTH, g, r * 0.35, 5, 0.8, 1.2, 0.0, 0.3, 0.9)
	s.fx.throw_(s.fx.chips, g, 12, Vector3.UP, 5.0, 0.12, s.fx.earth(g) * 0.75)
	s.fx.jolt(g, 0.22)


# --- the Bog Hexer ---

## He calls: pale light winds up round him, and where they will come out the land swells. The longer, the more.
static func held_call_pack(s: S, u: RefCounted, at: Vector3, k: float, _t: RefCounted, delta: float) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	s.lay_now(S.WREATH, S.LEAF, g, u.r + 0.5 + 0.5 * k, 0.4, 11.0, s.fx.now * (0.8 + 2.0 * k))
	s.lay_now(S.WAVE, S.LEAF, g, (u.r + 2.6) * (1.0 - fposmod(s.fx.now * 0.8, 1.0)) + 0.4, 0.35, 9.0, 0.0, Color(1, 1, 1, 0.5 + 0.4 * k))
	for i in 3:
		var p: Vector3 = s.fx.land_at(u.pos + Vector2.from_angle(i * TAU / 3.0) * 2.2)
		s.lay_now(S.WET, S.MIRE, p, 0.35 + 0.75 * k, 0.12, 7.0, i * 1.3)
		if s.fx.luck() < delta * (1.0 + 4.0 * k):
			s.fx.bit(s.fx.chips, p, Vector3(0, 2.0, 0) + s.fx.spread(0.6, 0.0), 0.07, p.y, 0.5, s.fx.earth(p) * 0.7)
	if s.fx.luck() < delta * (4.0 + 6.0 * k):
		var w: float = s.fx.luck() * TAU
		var p2: Vector3 = at + Vector3(cos(w), 0, sin(w)) * (u.r + 1.4)
		s.stroke(S.LEAF, p2 + Vector3(0, 0.2, 0), at + Vector3(0, s.fx.units.tall(u) * 1.1, 0), 0.10, 0.02, 0.45, 0.0, 1, 0.3, 0.6)


static func done_call_pack(s: S, u: RefCounted, _c: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(u.pos)
	s.lay(S.WAVE, S.LEAF, g, 1.0, 4.0, 0.5, 9.0)
	s.film(S.STAR, S.LEAF, s.fx.body_of(u, 1.1), 0.9, 1.4, 0.3)
	for i in 3:
		var p: Vector3 = s.fx.land_at(u.pos + Vector2.from_angle(i * TAU / 3.0) * 2.2)
		s.film(S.SPLASH, S.MIRE, p + Vector3(0, 0.3, 0), 0.8, 1.2, 0.5)
		s.spikes("rock", S.EARTH, p, 0.7, 6, 0.9, 1.1, 0.0, 0.6, 0.7)


static func broke_call_pack(s: S, u: RefCounted, _c: Dictionary) -> void:
	var p: Vector3 = s.fx.body_of(u, 0.9)
	s.film(S.PUFF, S.SMOKE, p, 0.5, 0.9, 0.6, 0.0, Vector3(0, 0.8, 0))
	for i in 5:
		s.fx.puff(s.fx.Looks.SPLINTER, p, s.fx.spread(3.0, 3.0), 0.16, 0.08, 0.6, Color(0.66, 0.95, 0.46), 9.0, 0.8, 6.0)
