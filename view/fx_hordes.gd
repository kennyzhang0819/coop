extends RefCounted
## Death by the dozen: what a hero's blow does to the bodies of a swarm. Near the middle of the blow they come apart, further out they are
## thrown, and each hero leaves them in his own way: the Hunger in pieces, the Regard as pale ash, Underneath as soil for its caps.
## At most FLY bodies are in the air; the rest are parts that the graphics card moves. docs/effects.md, Hordes.

const S := preload("res://view/fx_spells.gd")
const FLY := 16
const HOLD := 0.06 # seconds that whoever is struck hangs there before he goes; the sim knows nothing of it
const LIES := 1.1
const SINKS := 0.5
const MANNER := {"hunger_it": "maul", "regard": "light", "underneath": "spore"}
const BONE := Color(0.90, 0.84, 0.68)
const ASH := Color(0.95, 0.93, 0.86)
const MEAT := Color(0.52, 0.10, 0.10)
const ROTTEN := Color(0.34, 0.40, 0.22)

var fx: Node3D
var _air: Array = [] # bodies on their way
var _now := 0 # deaths of this tick
var _tick := -1


func _init(f: Node3D) -> void:
	fx = f


func count() -> int:
	return _air.size()


## Which blow of the hero it was: [manner, where the blow came from, how hard], or [] if it was somebody else's.
func manner(e: Dictionary) -> Array:
	var w: RefCounted = fx.world
	var h: RefCounted = w.unit(w.players[0].hero) if not w.players.is_empty() else null
	var by: int = e.get("by", 0)
	for f: Dictionary in w.events:
		if f.e == "gulp" and f.pos.distance_to(e.pos) < 0.1: # his body goes down the throat, view/hunt/it.gd
			return []
		if f.e == "puffed" and f.pos.distance_to(e.pos) <= f.r + e.r + 0.3:
			return ["spore", f.pos, 0.8]
		if f.e == "blow" and f.get("hero", "") != "":
			var far: float = f.to.distance_to(e.pos) - e.r
			match f.hero + f.k:
				"hungerq":
					if far <= f.r + 0.5:
						return ["maul", f.to, 1.25]
				"hungerw", "regardq":
					if by == f.u:
						return ["maul" if f.hero == "hunger" else "light", f.pos, 1.0]
				"regardw":
					if far <= f.r + 0.5:
						return ["light", f.to, 0.7]
				"underneathq", "underneathr":
					if far <= f.r + 0.5:
						return ["spore", f.to, 1.0 if f.k == "q" else 1.3]
	for z: Dictionary in w.zones:
		if z.has("hero") and z.pos.distance_to(e.pos) <= z.r + e.r:
			match z.k:
				"famine":
					return ["maul", e.pos * 2.0 - z.pos, 0.5] # towards the mouth
				"great_light":
					return ["light", z.pos, 0.6]
				"roots", "ring":
					return ["spore", z.pos, 0.4]
				"pool":
					return ["maul", z.pos, 0.4]
	if h != null and by == h.id and MANNER.has(h.kind):
		return [MANNER[h.kind], h.pos, 0.75]
	return []


## Somebody of the swarm has died. True if it is shown here.
func fell(e: Dictionary) -> bool:
	if e.team != 1 or e.structure or fx.Falls.BOSSES.has(e.kind) or fx.world.Defs.UNITS[e.kind].has("rail") or e.r > 1.3:
		return false
	var m := manner(e)
	if m.is_empty():
		return false
	if fx.world.tick != _tick:
		_tick = fx.world.tick
		_now = 0
	_now += 1
	var o: Dictionary = fx.units.by_id.get(e.id, {})
	var from: Vector2 = m[1]
	var out: Vector2 = e.pos - from
	var near := clampf(1.3 - out.length() / 5.0, 0.35, 1.0)
	var way: Vector2 = out.normalized() if out.length() > 0.05 else Vector2.from_angle(fx.luck() * TAU)
	var force: float = m[2] * near / maxf(0.75, e.r * 1.5)
	var at: Vector3 = o.n.position if not o.is_empty() else fx.land_at(e.pos)
	at.y += float(e.r) * 0.9
	var whole: bool = not o.is_empty() and o.shown and not o.get("off", false) and o.n.visible
	var torn: bool = e.r < 0.7 and force > 0.75 and _now % 3 != 0 # every third holds together and flies
	match m[0]:
		"maul":
			_pieces(at, way, force, e.r, torn)
		"light":
			_ashes(at, way, force, e.r)
			torn = true
		"spore":
			_burst(at, way, force, e.r)
			torn = false
	if not whole:
		return o.is_empty()
	if torn:
		fx.later(HOLD, func() -> void: _gone(o))
		fx.units.by_id.erase(e.id)
	elif _air.size() < FLY:
		fx.units.by_id.erase(e.id)
		_throw(o, e, way, force, m[0])
	return true # whoever finds no room in the air dies where he stands


func _gone(o: Dictionary) -> void:
	if is_instance_valid(o.n):
		o.n.queue_free()


# --- the three ways ---

## Pieces, bones and a skull, and it is wet.
func _pieces(at: Vector3, way: Vector2, force: float, r: float, torn: bool) -> void:
	var d := Vector3(way.x, 0.35, way.y)
	var g: Vector3 = fx.land_at(Vector2(at.x, at.z))
	var n := 0.55 + r
	if _now % 2 == 1: # red and dark: the violet of the Blight would be louder than the blow
		fx.spells.film(S.SPLASH, S.BLOOD, at, n * 0.35, n * 0.75, 0.38, HOLD, d * 3.0 * force, S.FACE, fx.luck() * TAU, 2.5, 3.0)
	fx.throw_(fx.bones, at, 4 if torn else 2, d, 6.5 * force + 1.0, 0.30 + 0.12 * r, BONE, 0.0, HOLD)
	fx.throw_(fx.chips, at, 5 if torn else 2, d, 5.5 * force + 1.0, 0.13 + 0.08 * r, ROTTEN if fx.luck() < 0.6 else MEAT, 0.0, HOLD)
	if torn:
		fx.throw_(fx.skulls, at + Vector3(0, r, 0), 1, d, 6.0 * force + 2.0, 0.34 + 0.15 * r, BONE, 0.0, HOLD)
	if _now <= 8 or fx.luck() < 0.35:
		fx.spells.stain(S.BLOOD, g + Vector3(way.x, 0, way.y) * 0.4, n * 0.75, 5.0, fx.luck() * TAU, HOLD + 0.1, Color(0.5, 0.42, 0.46, 0.7))


## He is pale for a moment, and then he is ash that goes the way of the light.
func _ashes(at: Vector3, way: Vector2, force: float, r: float) -> void:
	var d := Vector3(way.x, 0.25, way.y)
	var n := 0.5 + r
	fx.puff(fx.Looks.GLOW, at, Vector3.ZERO, n * 1.1, n * 1.5, 0.14, Color(0.85, 1.0, 0.96, 0.9))
	fx.throw_(fx.leaves, at, 7, d, 4.0 * force + 1.0, 0.13 + 0.06 * r, ASH, 0.0, HOLD, 1.0, 3.0)
	fx.throw_(fx.bones, at, 1, d, 3.0 * force + 1.0, 0.26 + 0.10 * r, ASH, 0.0, HOLD, 1.0, 9.0)
	fx.spells.film(S.PUFF, S.IVORY, at, n * 0.35, n * 0.9, 0.9, HOLD, d * 2.5 * force + Vector3(0, 0.5, 0), S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(1, 1, 1, 0.55))
	if _now <= 8 or fx.luck() < 0.35: # his outline stays on the land
		fx.spells.lay(S.BURNT, S.IVORY, fx.land_at(Vector2(at.x, at.z)), n * 0.5, n * 0.75, 4.0, fx.luck() * 9.0, HOLD, fx.luck() * TAU, Color(1, 1, 1, 0.5))


func _burst(at: Vector3, way: Vector2, force: float, r: float) -> void:
	var d := Vector3(way.x, 0.35, way.y)
	var n := 0.5 + r
	fx.spells.film(S.SPLASH, S.SPORE, at, n * 0.35, n * 0.75, 0.35, HOLD, d * 2.0 * force, S.FACE, fx.luck() * TAU, 2.5, 3.0)
	fx.throw_(fx.chips, at, 3, d, 4.5 * force + 1.0, 0.12 + 0.07 * r, ROTTEN, 0.0, HOLD)
	fx.throw_(fx.bones, at, 1, d, 5.0 * force + 1.0, 0.28 + 0.10 * r, BONE, 0.0, HOLD)


# --- bodies in the air ---

func _throw(o: Dictionary, e: Dictionary, way: Vector2, force: float, how: String) -> void:
	var up: float = 3.0 + 5.0 * force * fx._rng.randf_range(0.8, 1.2)
	var far: float = (2.0 + 4.5 * force) * fx._rng.randf_range(0.8, 1.2)
	var tall: float = maxf(0.5, e.r * 2.0)
	var from: Vector3 = o.n.position
	if o.play != null:
		o.play.active = true
		if o.play.has_animation("death"):
			o.play.speed_scale = 0.7
			o.play.play("death", 0.05)
	_air.append({"o": o, "n": o.n, "from": from, "was": o.n.basis, "way": Vector3(way.x, 0, way.y) * far, "up": up, "mid": tall * 0.5, "axis": Vector3(way.y, 0, -way.x), "turns": TAU * (1.0 if force > 0.6 else 0.5) * (1.0 + fx.luck() * 0.3),
		"flies": up / 9.0, "age": -HOLD, "r": e.r, "how": how, "down": false})


func show_all(delta: float) -> void:
	if _air.is_empty():
		return
	var keep: Array = []
	for q: Dictionary in _air:
		if is_instance_valid(q.n) and _fly(q, delta):
			keep.append(q)
	_air = keep


func _fly(q: Dictionary, delta: float) -> bool:
	q.age += delta
	var n: Node3D = q.n
	var age: float = q.age
	if age <= 0.0:
		return true
	var t: float = minf(age, q.flies)
	var p: Vector3 = q.from + q.way * t
	var land: Vector3 = fx.land_at(Vector2(p.x, p.z))
	if land.y > q.from.y + 0.6: # against a cliff he falls down before it
		q.way = Vector3.ZERO
		p = Vector3(n.position.x, 0, n.position.z)
		q.from = p
		land = fx.land_at(Vector2(p.x, p.z))
	p.y = land.y + maxf(0.0, q.up * t - 9.0 * t * t)
	var k: float = t / q.flies
	n.basis = Basis(q.axis, q.turns * k) * q.was
	var mid: Vector3 = n.basis.orthonormalized() * Vector3(0, q.mid, 0)
	n.position = p + Vector3(0, q.mid * (1.0 - k * 0.4), 0) - mid
	if age < q.flies:
		return true
	if not q.down:
		q.down = true
		fx.spells.film(S.PUFF, S.DUST, land + Vector3(0, 0.15, 0), 0.2 + q.r * 0.3, 0.35 + q.r * 0.6, 0.35, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, Color(0.62, 0.55, 0.50, 0.6))
		if q.how == "spore": # something grows out of him
			var tall: float = 0.55 + q.r * 0.9
			fx.spells.stand("mushroom", S.HUMUS, land - Vector3(0, 0.05, 0), Basis(Vector3.UP, fx.luck() * TAU) * Basis.from_scale(Vector3.ONE * tall), LIES + 0.9, 0.15, 0.25, 0.1)
		else:
			fx.spells.stain(S.BLOOD, land, 0.4 + q.r * 0.8, 4.0, fx.luck() * TAU, 0.0, Color(0.5, 0.42, 0.46, 0.7))
	var after: float = age - q.flies - LIES
	if after > 0.0:
		n.position.y -= after / SINKS * (q.r * 1.5 + 0.3)
	if after > SINKS:
		n.queue_free()
		return false
	return true
