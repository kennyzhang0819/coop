extends RefCounted
## How machines burst, by size and matter. The fire stands behind the body or beside it, as the camera sees it, so that the clip of its
## death is seen from the first moment. Called by fx_hd.gd.

const S := preload("res://view/fx_spells.gd")
const TANK := 0.7 # from this radius on it is no small machine


static func burst(fx: Node3D, e: Dictionary, art: String, at: Vector3, g: Vector3, r: float, way: Vector3) -> void:
	if e.air:
		_ship(fx, e, art, at, g, r)
	elif r < TANK:
		_small(fx, at, g, r, way)
	else:
		_tank(fx, at, g, r, way)


## Behind a body that stands on the land: further up the picture, `side` to the left or right.
static func _behind(g: Vector3, r: float, side: float, high := 0.7) -> Vector3:
	return g + Vector3(side * r, r * high, -r * 1.15)


static func _blast(fx: Node3D, at: Vector3, from: float, to: float, life: float, wait: float, way := Vector3(0, 0.8, 0)) -> void:
	var s: S = fx.spells
	fx.puff(fx.Looks.GLOW, at, Vector3.ZERO, to * 0.55, to * 0.75, 0.10, Color(1.0, 0.72, 0.40, 0.8), 0, 1, 0, 0, wait)
	s.film(S.STAR, S.FIRE, at, to * 0.55, to * 0.70, 0.10, wait, Vector3.ZERO, S.FACE, fx.luck() * TAU)
	var g: Vector3 = fx.land_at(Vector2(at.x, at.z))
	if at.y - g.y < 2.2:
		s.lay(S.LIGHT, S.FIRE, g, to * 1.2, to * 1.5, 0.30, 9.0, wait)
	s.film(S.BLAST, S.FIRE, at, from, to, life, wait, way, S.FACE, 0.0, 1.6)
	fx.light(at, Color(1.0, 0.62, 0.30), 1.2 + to, to * 2.6, 0.26, wait)


static func _after(fx: Node3D, g: Vector3, r: float, wait: float, side: float) -> void:
	for i in 2 + int(r * 1.5):
		var p: Vector3 = fx.land_at(Vector2(g.x + side * r * 0.5 + (fx.luck() - 0.5) * r, g.z - r * (0.3 + 0.6 * fx.luck())))
		fx.film(fx.FLAME, p, 0.32 + 0.14 * r, 0.48 + 0.24 * r, fx._rng.randf_range(1.6, 2.8), Color(fx.SOOT, 0.9), fx.P_FIRE, wait + i * 0.12)
	for i in 3:
		fx.film(fx.PUFF + i % 2, g + Vector3(side * r * 0.4, 0.6, -r * 0.9), 0.30 + 0.2 * r, 0.8 + 0.5 * r, 1.6, Color(fx.SOOT, 0.5), fx.P_FIRE, wait + 0.1 + i * 0.4, Vector3(0.35, 1.35, 0), fx.FACE, fx.luck() * TAU, 0.5)
	fx.scar(fx.SCORCHED, g, 0.7 + r * 0.8, 14.0, fx.luck() * TAU, Color.WHITE, 1.0, 0.0, wait)


## A pop at one side, a jet of burning oil out of the tank, wheels and springs.
static func _small(fx: Node3D, at: Vector3, g: Vector3, r: float, way: Vector3) -> void:
	var s: S = fx.spells
	var side := -1.0 if fx.luck() < 0.5 else 1.0
	var p := _behind(g, r, side * 0.9)
	_blast(fx, p, r * 1.0, r * 2.05, 0.62, 0.0, Vector3(side * 0.5, 0.9, 0))
	s.film(S.SPURT, S.FIRE, g + Vector3(-side * r * 0.3, r * 1.0, -r * 0.7), 0.8, 1.45, 0.45, 0.14, Vector3(-side * 0.9, 1.9, -0.2), S.ALONG)
	fx.throw_(fx.shards, at, 6, way * 0.4 + Vector3.UP * 0.5, 4.6, 0.12, Color(0.40, 0.41, 0.45), 0.5)
	fx.throw_(fx.splints, at, 4, Vector3.UP * 0.5, 4.2, 0.09, Color(0.70, 0.54, 0.26), 0.3, 0.05, 1.5)
	fx._burning_piece(p, g.y, 4.2)
	_after(fx, g, r, 0.45, side)


## Fire comes out of every seam, then what was in it goes up behind it.
static func _tank(fx: Node3D, at: Vector3, g: Vector3, r: float, way: Vector3) -> void:
	var s: S = fx.spells
	var side := -1.0 if fx.luck() < 0.5 else 1.0
	for i in 3:
		var d: Vector3 = [Vector3(side, 0.35, -0.1), Vector3(-side, 0.5, -0.3), Vector3(side * 0.3, 1.2, -0.8)][i]
		s.film(S.SPURT, S.FIRE, g + Vector3(0, r * 0.7, 0) + Vector3(d.x, 0.1, d.z * 1.4) * r * 0.85, 0.8 + 0.4 * r, 1.2 + 0.8 * r, 0.36, 0.06 * i, d * 1.6, S.ALONG)
	fx.sparks(at, Vector3.UP * 0.5, 8, 5.0, Color(1.0, 0.74, 0.36))
	_blast(fx, _behind(g, r, side * 0.35, 0.9), r * 1.15, r * 2.35, 1.0, 0.20, Vector3(0, 1.1, 0))
	_blast(fx, _behind(g, r, -side * 0.95, 0.5), r * 0.7, r * 1.45, 0.75, 0.40)
	fx.throw_(fx.shards, at, int(6 + 7 * r), way * 0.4 + Vector3.UP * 0.4, 5.0, 0.13 + r * 0.07, Color(0.40, 0.41, 0.45), 0.55, 0.24)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), r * 0.9, r * 2.3, 0.7, 0.24, Vector3.ZERO, S.FLAT, fx.luck() * TAU, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	for i in 2:
		fx._burning_piece(_behind(g, r, side * 0.35, 0.9), g.y, 4.6 + r)
	_after(fx, g, r, 0.75, side)


## Small bursts run along its hull while it comes down and trails smoke; the large one is where it meets the land.
static func _ship(fx: Node3D, e: Dictionary, art: String, at: Vector3, g: Vector3, r: float) -> void:
	var s: S = fx.spells
	var o: Dictionary = fx.units.by_id.get(e.id, {})
	var node: Variant = o.get("n")
	var down: float = fx.Units.falls(art)
	var far: Vector3 = -fx.cam.basis.z * r * 1.3 + fx.cam.basis.y * r * 0.55
	var where := func() -> Vector3:
		return node.global_position + Vector3(0, r * 0.6, 0) if is_instance_valid(node) else at
	var along: Vector3 = fx.cam.basis.x
	if is_instance_valid(node):
		along = Vector3(cos(node.rotation.y), 0, -sin(node.rotation.y))
	var n := 3 + int(r * 1.6)
	for i in n:
		var place := along * r * (1.5 * i / (n - 1.0) - 0.75) + Vector3(0, 0.15 * (i % 2), 0)
		fx.later(down * 0.78 * i / n, func() -> void:
			_blast(fx, where.call() + place + far, 0.34 + 0.22 * r, 0.65 + 0.55 * r, 0.55, 0.0, Vector3(0, 1.2, 0))
			fx.throw_(fx.shards, where.call() + place, 2, Vector3.UP * 0.3, 3.6, 0.10 + 0.04 * r, Color(0.40, 0.41, 0.45), 0.5))
	var due := [0.0]
	fx.during(0.05, down - 0.05, func(_age: float, delta: float) -> void: # what it leaves in the air
		due[0] -= delta
		if due[0] <= 0.0:
			due[0] = 0.06
			s.film(S.PUFF, S.SMOKE, where.call() + far * 0.7 + fx.spread(r * 0.3, 0.1), 0.18 + 0.10 * r, 0.45 + 0.30 * r, 1.1, 0.0, Vector3(0.3, 0.7, 0)))
	fx.later(down, func() -> void:
		var p: Vector3 = where.call()
		var land: Vector3 = fx.land_at(Vector2(p.x, p.z)) if is_instance_valid(node) else g
		_blast(fx, _behind(land, r, 0.3, 0.8), r * 1.2, r * 2.3, 1.0, 0.0, Vector3(0, 1.1, 0))
		_blast(fx, _behind(land, r, -0.9, 0.5), r * 0.7, r * 1.4, 0.75, 0.14)
		s.film(S.RING, S.DUST, land + Vector3(0, 0.1, 0), r * 0.9, r * 2.4, 0.7, 0.0, Vector3.ZERO, S.FLAT, fx.luck() * TAU, 2.0, 0.0, S.SMOKE, s.dust_tint(land))
		fx._burning_piece(land + Vector3(0, 0.5, 0), land.y, 4.0 + r)
		_after(fx, land, r, 0.3, 0.3))
