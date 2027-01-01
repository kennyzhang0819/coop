extends RefCounted
## Trains of the Blight: what trails behind one that rolls, and how a whole train dies. In the sim the engine and all that is coupled to it
## fall in one tick; here it takes two and a half seconds, and the wreck lies ten more. docs/effects.md, Trains.

const S := preload("res://view/fx_spells.gd")
const VIOLET := Color(0.72, 0.42, 1.0)
const CAR := "train_car" # what else has `rail` is an engine
const GOLD := Color(1.0, 0.80, 0.42)
const LOOK := 10 # ticks between two looks at who is near
const REARS := 0.45 # seconds after its death: the engine goes up,
const BURSTS := 1.10 # its boiler goes,
const DOWN := 1.50 # it lies
const FIRST := 0.55 # the first car runs into it,
const NEXT := 0.40 # and each of the others so much later,
const ALL := 1.25 # or sooner, so that the last is hit so long after the first
const LIES := 10.5
const SINKS := 2.0

var fx: Node3D
var s: S
var _near: Array = [] # [unit, entry in units3d.gd, is it the engine, is it the mail, {bone: index}, where smoke left last]
var _mails := {} # ids of night mails seen
var _wrecks: Array = []
var _then := -LOOK
var took := 0 ## microseconds the last frame of it took, for tools/train_shot.gd


func _init(f: Node3D) -> void:
	fx = f


func count() -> int:
	return _wrecks.size()


func show_all(w: RefCounted, delta: float) -> void:
	var t := Time.get_ticks_usec()
	_show(w, delta)
	took = Time.get_ticks_usec() - t


func _show(w: RefCounted, delta: float) -> void:
	s = fx.spells
	if w.tick < _then: # another game
		_mails.clear()
		for q: Dictionary in _wrecks:
			if is_instance_valid(q.n):
				q.n.queue_free()
		_wrecks.clear()
	if w.tick - _then >= LOOK or w.tick < _then:
		_then = w.tick
		_look(w)
	if delta <= 0.0:
		return
	for n: Array in _near:
		if n[0].hp > 0.0 and is_instance_valid(n[1].n) and not n[1].get("off", false):
			_roll(n, delta)
	for q: Dictionary in _wrecks.duplicate():
		if not is_instance_valid(q.n) or not _lie(q, delta):
			_wrecks.erase(q)


func _look(w: RefCounted) -> void:
	var was := {}
	for n: Array in _near:
		was[n[0].id] = n[5]
	_near.clear()
	for u: RefCounted in w.units:
		if not u.railed:
			continue
		if u.tag == "mail":
			_mails[u.id] = true
		if fx.units.by_id.has(u.id) and fx.sees(u.pos):
			_near.append([u, fx.units.by_id[u.id], u.kind != CAR, _mails.has(u.id), _bones_of(fx.units.by_id[u.id]), was.get(u.id, Vector3.INF)])


static func _bones_of(o: Dictionary) -> Dictionary:
	if not o.has("rail_bones"):
		var out := {}
		var all: Array = o.n.find_children("*", "Skeleton3D", true, false)
		if not all.is_empty():
			out["skeleton"] = all[0]
			for i: int in all[0].get_bone_count():
				out[all[0].get_bone_name(i)] = i
		o["rail_bones"] = out
	return o.rail_bones


static func _at(b: Dictionary, name: String, other: Vector3) -> Vector3:
	if not b.has(name) or not is_instance_valid(b.skeleton):
		return other
	return (b.skeleton.global_transform * b.skeleton.get_bone_global_pose(b[name])).origin


# --- on its way ---

## A freight drags a heavy violet pall and its lamp creeps over the ground before it. The night mail is light: white steam laid flat, sparks,
## a golden lamp, and letters that are blown out of its sacks.
func _roll(n: Array, delta: float) -> void:
	var u: RefCounted = n[0]
	var o: Dictionary = n[1]
	var mail: bool = n[3]
	var b: Dictionary = n[4]
	var ahead := Vector3(cos(u.face), 0, sin(u.face))
	var side := Vector3(-ahead.z, 0, ahead.x)
	var at: Vector3 = o.n.position
	var fast: float = (u.pos - u.was).length() * 20.0
	var glow: Color = GOLD if mail else VIOLET
	var paint: int = S.SUN if mail else S.ROT
	if fx.luck() < delta * fast * (9.0 if mail else 7.0) * (1.0 if n[2] else 0.5): # the wheels
		var wheel: String = ["wheelA", "wheelB", "wheelC", "wheelD"][fx._rng.randi() % 4]
		var p: Vector3 = _at(b, wheel, at)
		p = Vector3(p.x, at.y + 0.12, p.z) + side * (0.75 if fx.luck() < 0.7 else -0.75) * signf(side.z)
		for i in 3 if mail else 2:
			fx.puff(fx.Looks.SPARK, p, -ahead * fx._rng.randf_range(1.0, 2.6) + side * fx._rng.randf_range(-0.6, 0.6) + Vector3(0, fx._rng.randf_range(0.7, 2.2), 0), 0.085, 0.030, fx._rng.randf_range(0.25, 0.55), Color(1.0, 0.76, 0.36), 9.0, 0.8, 0.0, 1.4)
	var share: float = u.hp / u.hp_max
	fx.hearths._scorch(o, 0.0 if share >= fx.hearths.HURT else (fx.hearths.HURT - share) * 0.75)
	if share < fx.hearths.HURT: # as the houses of the Blight have it
		fx.hearths._hurt_blight(u, o, share < fx.hearths.BAD, delta * (1.0 if n[2] else 0.5))
		if share < fx.hearths.BAD and n[2] and fx.luck() < delta * 2.2: # the boiler leaks
			s.film(S.SPURT, S.ROT, at + Vector3(0, 1.5, 0) + side * signf(side.z) * 0.8, 0.5, 1.1, 0.35, 0.0, side * signf(side.z) * 1.6 + ahead * fx._rng.randf_range(-1.0, 1.0) + Vector3(0, 1.2, 0), S.ALONG)
	if not n[2]:
		for lamp: String in ["lampL1", "lampL2", "lampR1", "lampR2"]:
			fx.puff_now(fx.Looks.GLOW, _at(b, lamp, at), 0.34 + 0.04 * sin(fx.now * 9.0 + u.id + lamp.hash() % 7), Color(VIOLET, 0.35))
		return
	var bud: Vector3 = _at(b, "bud", at + ahead * 3.0 + Vector3(0, 2.6, 0)) - Vector3(0, 0.55, 0)
	fx.puff_now(fx.Looks.GLOW, bud, 1.10 + 0.08 * sin(fx.now * 7.0), Color(glow, 0.55))
	var far: Vector3 = fx.land_at(Vector2(at.x, at.z) + Vector2(ahead.x, ahead.z) * (6.2 if mail else 5.4), 0.06)
	for i in 3: # what it throws on the way before it, wider and fainter
		s.lay_now(S.LIGHT, paint, fx.land_at(Vector2(far.x, far.z) + Vector2(ahead.x, ahead.z) * (i - 1.0) * 1.9, 0.06), 1.9 + 0.75 * i, 0.15 + 0.18 * i, 9.0, 0.0, Color.WHITE, 0.3 + 0.2 * i)
	s.lay_now(S.LIGHT, paint, fx.land_at(Vector2(bud.x, bud.z), 0.06), 2.0, 0.15, 9.0)
	s.lay_now(S.LIGHT, S.ROT, fx.land_at(Vector2(at.x, at.z) - Vector2(ahead.x, ahead.z) * 0.6, 0.06), 2.2 + 0.1 * sin(fx.now * 13.0), 0.25, 9.0) # the fire under the boiler
	var top: Vector3 = _at(b, "smoke", _at(b, "stalk1", at + Vector3(0, 3.0, 0)))
	if n[5] == Vector3.INF or n[5].distance_to(top) > 4.0:
		n[5] = top
	if n[5].distance_to(top) > (0.50 if mail else 0.42): # so many to the cell, however fast it is: that is what makes a trail
		n[5] = top
		if mail:
			s.film(S.PUFF, S.STEAM, top, 0.32, 0.95, 2.4, 0.0, -ahead * 0.8 + Vector3(0, 0.35, 0) + fx.spread(0.15, 0.1), S.FACE, 0.0, 1.0, 0.0, S.STEAM, Color(1.12, 1.10, 1.04, 0.85))
		else:
			s.film(S.PUFF, S.SMOKE, top, 0.50, 1.75, 5.2, 0.0, -ahead * 1.1 + Vector3(0, 0.85, 0) + fx.spread(0.2, 0.1), S.FACE, 0.0, 0.22, 0.0, S.SMOKE, Color(0.86, 0.66, 1.08, 0.9))
			if fx.luck() < 0.6:
				fx.puff(fx.Looks.SPARK, top, Vector3(0, 1.3, 0) + fx.spread(0.5, 0.3), 0.055, 0.02, 1.1, VIOLET, -0.2, 0.6, 0.0, 0.2)
	if mail and fx.luck() < delta * 9.0: # a letter
		var from: Vector3 = at - ahead * 1.9 + Vector3(0, 2.4, 0) + fx.spread(0.5, 0.2)
		fx.bit(fx.leaves, from, -ahead * 1.2 + fx.spread(1.0, 0.4) + Vector3(0, 1.0, 0), fx._rng.randf_range(0.34, 0.50), fx.land_at(Vector2(from.x, from.z)).y, 3.4, Color(1.0, 0.95, 0.82), 0.8, 0.0, 0.0, 1.6)


# --- the end ---

## Takes the body over from units3d.gd. True if it is drawn here.
func fell(e: Dictionary) -> bool:
	s = fx.spells
	var o: Dictionary = fx.units.by_id.get(e.id, {})
	if o.is_empty() or o.get("play") == null:
		return false
	var engine: bool = e.kind != CAR
	var nth := -1 # how many cars are between it and the engine; -1: alone
	var cars := 0
	if not engine:
		for f: Dictionary in fx.world.events:
			if f.e == "die" and f.kind != CAR and fx.world.Defs.UNITS[f.kind].has("rail") and absf(f.pos.y - e.pos.y) < 1.0 and f.pos.distance_to(e.pos) < 30.0:
				nth = 0
				for g: Dictionary in fx.world.events:
					if g.e == "die" and g.kind == CAR and absf(g.pos.y - e.pos.y) < 1.0 and g.pos.distance_to(f.pos) < 30.0:
						cars += 1
						nth += int(g.pos.distance_to(f.pos) < e.pos.distance_to(f.pos) - 0.1)
	fx.units.by_id.erase(e.id)
	o.n.visible = true
	o.play.active = true
	var dir := Vector3(cos(e.face), 0, sin(e.face))
	_wrecks.append({"o": o, "n": o.n, "b": _bones_of(o), "engine": engine, "mail": _mails.has(e.id), "nth": nth, "age": 0.0, "from": o.n.position, "dir": dir, "yaw": o.n.rotation.y, "side": 1.0 if (nth if nth >= 0 else e.id) % 2 == 0 else -1.0,
		"begins": 0.0 if engine or nth < 0 else FIRST + minf(NEXT, ALL / maxf(cars - 1, 1.0)) * nth, "lies": LIES if engine or nth >= 0 else 4.5, "did": {}, "own": o.play.has_animation("wreck"), "scorched": 0.0})
	return true


## One frame of a wreck; false when it is gone.
func _lie(q: Dictionary, delta: float) -> bool:
	q.age += delta
	var n: Node3D = q.n
	if q.age > q.lies + SINKS:
		n.queue_free()
		return false
	if q.engine:
		_engine(q, delta)
	else:
		_car(q, delta)
	var t: float = q.age - q.begins
	var burning: float = smoothstep(0.9, 1.8, t) * (1.0 - smoothstep(q.lies - 1.5, q.lies, q.age))
	if burning > 0.0 and fx.sees(Vector2(n.position.x, n.position.z)):
		_smoulder(q, burning, delta)
	_soot(q, smoothstep(0.8, 2.2, t), burning)
	n.position.y = q.get("y", n.position.y) - 2.6 * pow(clampf((q.age - q.lies) / SINKS, 0.0, 1.0), 2.0)
	return true


func _once(q: Dictionary, what: String, when: float) -> bool:
	if q.did.has(what) or q.age < when:
		return false
	q.did[what] = true
	return true


func _play(q: Dictionary, clips: Array, from := 0.0) -> void:
	for c: String in clips:
		if q.o.play.has_animation(c):
			q.o.play.speed_scale = 1.0
			q.o.play.get_animation(c).loop_mode = Animation.LOOP_NONE
			q.o.play.play(c, 0.08)
			if from > 0.0:
				q.o.play.seek(from, true)
			return


## The brakes lock, it digs in and rears, its boiler goes up in violet fire, and it crashes down beside the track.
func _engine(q: Dictionary, delta: float) -> void:
	var t: float = q.age
	var n: Node3D = q.n
	var k := clampf(t / 1.15, 0.0, 1.0)
	var at: Vector3 = q.from + q.dir * 1.9 * (1.0 - (1.0 - k) * (1.0 - k))
	if q.own:
		if _once(q, "clip", 0.0):
			_play(q, ["wreck"])
	else: # until there is a clip of its own
		if _once(q, "stop", 0.0):
			q.o.play.speed_scale = 0.0
		if _once(q, "clip", BURSTS - 0.14):
			_play(q, ["death2"])
		var up := smoothstep(REARS, BURSTS - 0.05, t) * (1.0 - smoothstep(BURSTS + 0.05, DOWN, t))
		var dig := smoothstep(0.1, REARS, t) * (1.0 - smoothstep(REARS, REARS + 0.3, t))
		n.rotation = Vector3(0, q.yaw + 0.22 * smoothstep(REARS, DOWN, t), 0.50 * up - 0.09 * dig)
		at.y += 2.8 * sin(0.50 * up) * 0.9
	q["y"] = at.y
	n.position = at
	if t < 1.15: # sparks from every wheel, more at the jaw as it bites into the rail
		for wheel: String in ["wheelA", "wheelB", "wheelC"]:
			for side: float in [-1.0, 1.0]:
				if fx.luck() < delta * 34.0 * (1.0 - 0.6 * k):
					_grind(Vector3(_at(q.b, wheel, at).x, q.from.y + 0.1, at.z + side * 0.72), q.dir, 2)
		if t > 0.2 and t < 0.75 and fx.luck() < delta * 30.0:
			_grind(at + q.dir * 2.7 + Vector3(0, 0.15 - at.y + q.from.y, 0.6 * (fx.luck() * 2.0 - 1.0)), q.dir, 4)
	_lamp(q, delta)
	if _once(q, "burst", BURSTS):
		_boiler(q, at)
	if _once(q, "down", DOWN):
		_crash(at, 2.6)
	if q.mail:
		if _once(q, "letters", BURSTS + 0.05):
			_letters(at + Vector3(0, 2.0, 0), 34, 5.0)
		for i in 3: # its sacks burst where they land
			if _once(q, "sack%d" % i, BURSTS + 0.75 + 0.15 * i):
				_letters(_at(q.b, "stone%d" % i, at), 9, 2.4)


## Its light goes out last; the fire licks out of the hole the boiler tore.
func _lamp(q: Dictionary, delta: float) -> void:
	var bud := _size(q.b, "bud") if q.own else 1.0 - smoothstep(2.0, 2.55, q.age) * 1.0
	if bud > 0.05:
		var p := _at(q.b, "bud", q.n.position + Vector3(0, 2.0, 0))
		fx.puff_now(fx.Looks.GLOW, p, 1.1 * bud, Color(GOLD if q.mail else VIOLET, 0.55))
		s.lay_now(S.LIGHT, S.SUN if q.mail else S.ROT, fx.land_at(Vector2(p.x, p.z), 0.06), 1.9 * bud, 0.15, 9.0)
	var gash := _size(q.b, "gash") if q.b.has("gash") else 0.0
	if gash > 0.05 and q.age > BURSTS and q.age < q.lies:
		var p := _at(q.b, "gash", q.n.position)
		fx.puff_now(fx.Looks.GLOW, p, (1.3 + 0.1 * sin(fx.now * 11.0)) * gash, Color(VIOLET, 0.45))
		if fx.luck() < delta * 5.0 * gash:
			s.film(S.FLAME, S.ROT, p + fx.spread(0.2, 0.05), 0.55 * gash, 0.95 * gash, 0.55, 0.0, Vector3(0.1, 0.6, 0))


func _letters(at: Vector3, n: int, force: float) -> void:
	for i in n:
		var way: Vector3 = fx.spread(force * 0.55, force * 0.2) + Vector3(0, force * fx._rng.randf_range(0.35, 0.9), 0)
		fx.bit(fx.leaves, at + fx.spread(0.4, 0.2), way, fx._rng.randf_range(0.32, 0.48), fx.land_at(Vector2(at.x, at.z)).y, fx._rng.randf_range(4.0, 6.5), Color(1.0, 0.95, 0.82), 0.8, 0.0, 0.0, 2.6)


static func _size(b: Dictionary, name: String) -> float:
	return b.skeleton.get_bone_global_pose(b[name]).basis.get_scale().x if b.has(name) and is_instance_valid(b.skeleton) else 0.0


## Brakes: a few bright strokes and what bounces off.
func _grind(p: Vector3, dir: Vector3, n: int) -> void:
	for i in n:
		var way: Vector3 = dir * fx._rng.randf_range(1.5, 4.5) + fx.spread(1.4, 0.2) + Vector3(0, fx._rng.randf_range(0.6, 2.6), 0)
		s.stroke(S.FIRE, p, p + way * 0.24, 0.070, 0.012, 0.16, 0.0, 0, 0.05, 1.0)
		fx.puff(fx.Looks.SPARK, p, way, 0.095, 0.03, fx._rng.randf_range(0.25, 0.6), Color(1.0, 0.72, 0.32), 10.0, 0.6, 0.0, 1.5)


## Violet fire, behind the body as the camera sees it, so that what flies off is seen before it; and those who were in it go free.
func _boiler(q: Dictionary, at: Vector3) -> void:
	var g := Vector3(at.x, q.from.y, at.z)
	var mid := g + Vector3(0, 2.0, -2.2)
	fx.puff(fx.Looks.GLOW, mid, Vector3.ZERO, 3.2, 4.6, 0.14, Color(0.92, 0.80, 1.0, 0.9))
	s.film(S.STAR, S.ROT, mid, 2.6, 3.6, 0.16, 0.0, Vector3.ZERO, S.FACE, 0.3)
	s.film(S.BLAST, S.ROT, mid, 2.6, 5.4, 1.35, 0.0, Vector3(0, 1.5, -0.4), S.FACE, 0.0, 1.4)
	for i in 4:
		var x: float = [-2.4, 2.2, -1.1, 1.3][i]
		s.film(S.BLAST, S.ROT, g + Vector3(x, 1.0 + 0.5 * (i % 2), -1.7), 1.2, 2.6, 1.0, 0.07 + 0.08 * i, Vector3(x * 0.5, 1.5, -0.3), S.FACE, 0.0, 1.6)
	for i in 5: # out of the seams
		var a := PI + PI * (i + 0.5) / 5.0
		s.film(S.SPURT, S.ROT, g + Vector3(cos(a) * 1.6, 1.4, sin(a) * 1.2), 1.6, 3.2, 0.46, 0.03 * i, Vector3(cos(a) * 2.4, 1.2, sin(a) * 1.2), S.ALONG)
	s.lay(S.LIGHT, S.ROT, g, 4.5, 6.5, 0.8)
	s.film(S.RING, S.DUST, g + Vector3(0, 0.12, 0), 2.4, 5.8, 0.9, 0.03, Vector3.ZERO, S.FLAT, fx.luck() * TAU, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	fx.light(mid, VIOLET, 9.0, 11.0, 0.6)
	fx.throw_(fx.shards, g + Vector3(0, 1.6, 0), 22, Vector3.UP * 0.7, 7.5, 0.24, Color(0.34, 0.30, 0.36), 0.5)
	fx.throw_(fx.splints, g + Vector3(0, 1.6, 0), 12, Vector3.UP * 0.7, 6.5, 0.20, Color(0.48, 0.36, 0.24), 0.2, 0.0, 1.8)
	for i in 4:
		fx._burning_piece(g + Vector3(0, 1.8, -0.6), g.y, 7.0)
	_free(g + Vector3(0, 1.6, 0), 9, 2.2)


## Souls: pale lights that wind upwards and go out.
func _free(at: Vector3, n: int, wide: float) -> void:
	for i in n:
		var a: float = TAU * (i + fx.luck()) / n
		var from := at + Vector3(cos(a), 0, sin(a)) * wide * 0.35
		var high: float = fx._rng.randf_range(2.6, 4.4)
		var turn: float = (1.0 if i % 2 == 0 else -1.0) * fx._rng.randf_range(2.0, 3.6)
		var life: float = fx._rng.randf_range(1.5, 2.4)
		fx.during(0.06 * i, life, func(age: float, _delta: float) -> void:
			var k := age / life
			var was := Vector3.INF
			for j in 7: # its tail
				var m: float = maxf(0.0, k - j * 0.035)
				var r: float = wide * (0.35 + 0.75 * sqrt(m))
				var p: Vector3 = from + Vector3(cos(a + turn * m) * r - cos(a) * wide * 0.35, high * m * (1.3 - 0.3 * m), sin(a + turn * m) * r * 0.7 - sin(a) * wide * 0.35)
				if was != Vector3.INF:
					var wd: float = 0.13 * (1.0 - j / 7.0) * (1.0 - k * k)
					s.stroke_now(S.ROT, was, p, wd, wd * 0.8, 3, 1.0)
				else:
					fx.puff_now(fx.Looks.GLOW, p, 0.42 * (1.0 - k * k), Color(0.86, 0.68, 1.0, 0.8))
				was = p)


func _crash(at: Vector3, r: float) -> void:
	var g: Vector3 = fx.land_at(Vector2(at.x, at.z))
	s.film(S.RING, S.DUST, g + Vector3(0, 0.12, 0), r * 0.8, r * 1.9, 0.9, 0.0, Vector3.ZERO, S.FLAT, fx.luck() * TAU, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	for i in 3:
		s.film(S.DIRT, S.DUST, g + Vector3((i - 1) * r * 0.75, 0, -0.5), r * 0.36, r * 0.55, 0.6, 0.03 * i, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
	s.stain(S.EARTH, g, r * 1.05, 11.0, fx.luck() * TAU, 0.1)
	fx.throw_(fx.chips, g + Vector3(0, 0.3, 0), 10, Vector3.UP * 0.7, 4.5, 0.14, fx.earth(g) * 0.7)


## It rolls on until it runs into the one before it, jumps, slews and goes over, and what it carried flies out.
func _car(q: Dictionary, delta: float) -> void:
	var t: float = q.age - q.begins # from the blow on
	var n: Node3D = q.n
	var at: Vector3
	if q.nth >= 0:
		var k := clampf(q.age / (q.begins + 0.35), 0.0, 1.0)
		at = q.from + q.dir * (1.9 + 0.25 * q.nth) * (1.0 - (1.0 - k) * (1.0 - k))
		if t < 0.0 and fx.luck() < delta * 16.0:
			_grind(Vector3(_at(q.b, ["wheelA", "wheelB", "wheelC", "wheelD"][fx._rng.randi() % 4], at).x, q.from.y + 0.1, at.z + (0.72 if fx.luck() < 0.6 else -0.72)), q.dir, 2)
		if _once(q, "stop", 0.0):
			q.o.play.speed_scale = 0.6
	else:
		at = q.from + q.dir * 0.5 * smoothstep(0.0, 0.8, t)
	var over := smoothstep(0.05, 0.85, t)
	if q.nth < 0 or not q.own: # its clips have all of this in them
		at.z += q.side * (0.55 if q.nth >= 0 else 2.7) * over # off the track: others may come after it
		n.rotation = Vector3(0, q.yaw + (PI if q.side < 0.0 and t >= 0.0 else 0.0) + q.side * 0.26 * over, 0.16 * sin(PI * clampf(t / 0.35, 0.0, 1.0)) if q.nth >= 0 else 0.0)
	else:
		for i in 4: # its coffins spring open where they land
			if q.b.has("box%d" % i) and _once(q, "box%d" % i, q.begins + 1.15 + 0.12 * i):
				var box := _at(q.b, "box%d" % i, at)
				s.film(S.STAR, S.ROT, box + Vector3(0, 0.3, 0), 0.4, 0.7, 0.16)
				_free(box, 1, 0.6)
	q["y"] = at.y
	n.position = at
	if _once(q, "blow", q.begins):
		_play(q, [["wreck", "wreck2", "wreck3"][q.nth % 3], "wreck", "death"] if q.nth >= 0 else [["death", "death2", "death3"][q.o.n.get_instance_id() % 3]])
		if q.nth >= 0:
			var p: Vector3 = at + q.dir * 2.3 + Vector3(0, 0.9, 0)
			s.film(S.STAR, S.FIRE, p, 0.8, 1.2, 0.14, 0.0, Vector3.ZERO, S.FACE, fx.luck() * TAU)
			_grind(p, -q.dir, 8)
	if _once(q, "spill", q.begins + (0.66 if q.nth >= 0 else 0.1)):
		var big := 1.0 if q.nth >= 0 else 0.75
		var g := Vector3(at.x, q.from.y, at.z)
		s.film(S.STAR, S.ROT, g + Vector3(0, 1.2, -1.5), 0.9 * big, 1.3 * big, 0.12)
		s.film(S.BLAST, S.ROT, g + Vector3(0, 1.3, -1.6), 1.2 * big, 2.8 * big, 1.0, 0.0, Vector3(0, 1.2, 0), S.FACE, 0.0, 1.5)
		s.lay(S.LIGHT, S.ROT, g, 2.4 * big, 3.2 * big, 0.5)
		fx.light(g + Vector3(0, 1.5, 0), VIOLET, 4.0, 5.0, 0.35)
		fx.throw_(fx.splints, g + Vector3(0, 1.3, 0), 9, Vector3.UP * 0.8, 5.5, 0.22, Color(0.66, 0.56, 0.42), 0.0, 0.0, 2.0)
		_free(g + Vector3(0, 1.2, 0), 4 if q.nth >= 0 else 2, 1.5)
	if _once(q, "down", q.begins + 0.85):
		_crash(at, 1.9 if q.nth >= 0 else 1.5)


## It glows and burns where it lies.
func _smoulder(q: Dictionary, much: float, delta: float) -> void:
	var at := Vector3(q.n.position.x, q.from.y, q.n.position.z)
	var many := 4 if q.engine else 2
	for i in many:
		var p := at + Vector3((i - (many - 1) / 2.0) * 1.35, 0.35 + 0.3 * (i % 2), -0.55 + 0.25 * sin(i * 2.7))
		if fx.luck() < delta * 3.6 * much:
			s.film(S.FLAME, S.ROT, p + fx.spread(0.2, 0.05), (0.75 if q.engine else 0.55) * much, (1.15 if q.engine else 0.85) * much, 0.62, 0.0, Vector3(0.1, 0.35, 0))
		fx.puff_now(fx.Looks.GLOW, p, (0.8 + 0.08 * sin(fx.now * 11.0 + i * 2.0)) * much, Color(VIOLET, 0.30))
	if fx.luck() < delta * (2.6 if q.engine else 1.1):
		s.film(S.PUFF, S.SMOKE, at + Vector3(fx.spread(1.2, 0.0).x, 1.2, -0.6), 0.5, 1.5, 2.8, 0.0, Vector3(0.5, 1.4, 0), S.FACE, 0.0, 0.5, 0.0, S.SMOKE, Color(0.80, 0.62, 1.0, 0.85 * much))
	s.lay_now(S.LIGHT, S.ROT, at + Vector3(0, 0.06, 0), (3.2 if q.engine else 2.2) + 0.12 * sin(fx.now * 5.0), 0.35, 9.0)


func _soot(q: Dictionary, much: float, glows: float) -> void:
	var coals: float = glows * (0.34 + 0.16 * sin(q.age * 2.3))
	for m: MeshInstance3D in q.o.meshes:
		if absf(q.scorched - much) > 0.02:
			m.set_instance_shader_parameter("charred", much * 0.62)
		m.set_instance_shader_parameter("coals", coals)
	if absf(q.scorched - much) > 0.02:
		q.scorched = much
