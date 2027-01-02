extends RefCounted
## The four powers of the Long Hunger in an ordinary game. What the hunt tells is in view/hunt/show.gd. Kit: view/fx_spells.gd.

const S := preload("res://view/fx_spells.gd")


static func cast_p_call(s: S, _u: Variant, e: Dictionary) -> void:
	var g: Vector3 = s.fx.land_at(e.pos)
	s.lay(S.CLAWS, S.BLOOD, g, 1.0, 4.5, 0.9, 3.0)
	s.lay(S.WAVE, S.BLOOD, g, 1.0, 5.0, 0.6, 9.0)


static func cast_p_drool(s: S, _u: Variant, e: Dictionary) -> void:
	for i in 9:
		var p: Vector3 = s.fx.land_at(e.pos + Vector2.from_angle(i * 2.4) * 5.0 * sqrt((i + 0.5) / 9.0))
		s.film(S.SPLASH, S.CORAL, p + Vector3(0, 0.2, 0), 0.5, 1.1, 0.5, 0.05 * i)


static func cast_p_gorge(s: S, _u: Variant, _e: Dictionary) -> void:
	_round(s, S.LIGHT)


static func cast_p_famine(s: S, _u: Variant, _e: Dictionary) -> void:
	_round(s, S.RAYS)


static func _round(s: S, shape: int) -> void:
	var h: RefCounted = s.fx.world.unit(s.fx.world.players[0].hero)
	if h == null:
		return
	var g: Vector3 = s.fx.land_at(h.pos)
	s.lay(shape, S.BLOOD, g, 6.0, 1.0, 0.8, 12.0)
	s.spikes("fang", S.BLOOD, g, h.r + 1.4, 9, 1.5, 0.9, 0.1, 0.6, 1.1)
