extends RefCounted
## What commanders are known by while one plays: the Standard and its beat of warmth, the stripes of veterans, the prints that run round
## Pack Alpha and his growing, drops that bring shields back in a field, and what nodes one can see. Calls: view/spells/leaders.gd. docs/effects.md

const S := preload("res://view/fx_spells.gd")
const Show := preload("res://view/spells/leaders.gd")
const Hunger := preload("res://view/spells/hunger.gd")
const Looks := preload("res://view/fx_looks.gd")
const Unit := preload("res://sim/unit.gd")
const GOLD := Color(1.0, 0.80, 0.34)
const DEW := Color(0.50, 0.93, 0.86)
const BEAT := 3.2 # seconds between two waves of warmth; also in fx_zone.gdshader
const LOOK := 5 # ticks between two looks at everybody
const WON := 0.50 # seconds until a stripe is where it belongs
const TALL := 4.7
const BIG := 0.82 # of the banner

var fx: Node3D
var _tick := -1
var _ranks: Array = [] # [who wears stripes, how high over him]
var _thirsty: Array[Unit] = [] # whose shields come back now
var _alphas: Array[Unit] = []
var _warm: Array = [] # [who stands by a Standard, from where, since when]
var _won := {} # unit -> when he got his last stripe
var _sizes := {} # alpha -> how large he is drawn
var _tarred := {} # unit -> until when
var _gives := {} # field -> how much of its edge is seen
var _open := {} # who stands in a bloom already
var _flags: Array = [] # {z, n, mat, seen}
var _coming := {} # player -> how many of his are on their way back
var _fallen := {} # player -> how many of his wolves fell
var _mine: Array = [] # booms that are drawn here
var took := 0.0 # milliseconds, for tests


func _init(f: Node3D) -> void:
	fx = f


func clear() -> void:
	for q: Dictionary in _flags:
		q.n.queue_free()
	_flags.clear()
	for d: Dictionary in [_won, _sizes, _gives, _tarred, _open, _coming, _fallen]:
		d.clear()
	for l: Array in [_ranks, _thirsty, _alphas, _warm]:
		l.clear()


func count() -> int:
	return _flags.size() + _won.size()


# --- what is told ---

## Before the events of a tick are drawn.
func hear(w: RefCounted) -> void:
	if w.tick < _tick:
		clear()
	_mine.clear()
	for e: Dictionary in w.events:
		match e.e:
			"boom":
				if w.mission != null and w.mission.d.get("mode", "") == "hunt" and _from_the_hunger(w, e):
					_mine.append(e.pos)
					if fx.sees(e.pos):
						Hunger.bursts(fx.spells, e.pos, e.r)
			"pod":
				var u: RefCounted = w.unit(e.u)
				if u != null and u.owner < w.players.size() and w.players[u.owner].up("m_hot") and w.events.any(func(o: Dictionary) -> bool: return o.e == "boom" and o.pos == e.pos):
					_mine.append(e.pos)
					if fx.sees(e.pos):
						Show.hot_landing(fx.spells, e.pos, fx.POD)
			"saved":
				if w.players[w.unit(e.u).owner].up("g_oath"):
					_mine.append(e.pos)
			"landed":
				_leapt(w, e)
			"cast":
				if e.a == "blink":
					_blinked(w, e)
			"fire":
				if fx.fights_as(w.Defs.UNITS[e.kind], e.kind) in ["rhino", "pack_alpha"] and fx.luck() < 0.5:
					_bit(w, e)
			"die":
				_fell(w, e)
	for p: RefCounted in w.players:
		var was: int = _fallen.get(p.id, 0)
		if was == 2 and p.fallen == 0 and p.up("s_tide"):
			for e: Dictionary in w.events:
				if e.e == "die" and e.kind == "wolf" and e.team == 0:
					var den: RefCounted = w.nearest_hall(e.pos, p.id)
					if den != null and fx.sees(den.pos):
						Show.tide(fx.spells, den)
					break
		_fallen[p.id] = p.fallen


## What bursts for it: who came up, who was swallowed, a Shellback that fell. A Bloater of the Blight tells the same and is none of these.
func _from_the_hunger(w: RefCounted, boom: Dictionary) -> bool:
	return w.events.any(func(e: Dictionary) -> bool: return e.pos == boom.pos and (e.e == "risen" or e.e == "skill" or e.e == "die" and e.kind == "hunger_shell"))


## Whether a boom belongs to what is drawn here.
func mine(e: Dictionary) -> bool:
	return e.pos in _mine


func _fell(w: RefCounted, e: Dictionary) -> void:
	_won.erase(e.id)
	_tarred.erase(e.id)
	if not fx.sees(e.pos):
		return
	if e.team == 1:
		for h: Unit in _alphas:
			if h.hp > 0.0 and h.hp < h.hp_max and w.players[h.owner].up("s_feast") and h.pos.distance_to(e.pos) <= 8.0 and fx.units.by_id.has(h.id):
				Show.feast(fx.spells, e.pos, h)
		return
	for p: RefCounted in w.players:
		if p.up("s_last") and e.kind in ["snapper", "rhino", "snapper_set"] and p.commander == "shepherd":
			Show.inside(fx.spells, e.pos)
		var n: int = p.coming.size()
		if n > _coming.get(p.id, 0) and p.coming[-1][1] == e.kind: # he is not left behind: a light goes up and will come back
			var g: Vector3 = fx.land_at(e.pos)
			fx.spells.stroke(S.SUN, g + Vector3(0, 0.5, 0), g + Vector3(0, 6.5, 0), 0.22, 0.03, 1.1, 0.35, 0, 0.7, 0.8)
			fx.spells.film(S.STAR, S.SUN, g + Vector3(0, 0.7, 0), 0.5, 0.8, 0.3, 0.30)
		_coming[p.id] = n


## Spring in His Legs: his claws are out again at once.
func _leapt(w: RefCounted, e: Dictionary) -> void:
	var u: RefCounted = w.unit(e.u)
	if u == null or u.owner >= w.players.size() or not fx.sees(e.pos) or not w.players[u.owner].up("s_spring") or u.ab_cd.has(e.a):
		return
	fx.spells.lay(S.CLAWS, S.SUN, fx.land_at(e.pos), u.r + 1.0, u.r + 1.2, 0.6, 3.0, 0.15)
	fx.puff(Looks.CHEVRON, fx.body_of(u, 1.1), Vector3(0, 1.6, 0), 0.5, 0.4, 0.8, Color(1.0, 0.86, 0.55), 0, 1, 0, 0, 0.15)


## Morning Step: dew in the place he steps to.
func _blinked(w: RefCounted, e: Dictionary) -> void:
	var u: RefCounted = w.unit(e.u)
	if u != null and u.owner < w.players.size() and fx.sees(u.pos) and w.players[u.owner].up("g_blink"):
		var g: Vector3 = fx.land_at(u.pos)
		fx.spells.film(S.SPLASH, S.DEW, g + Vector3(0, 0.7, 0), u.r + 0.3, u.r + 0.9, 0.45, 0.10)
		_drink(u, g, 6)


## Old Blood: what his bite takes runs back to him.
func _bit(w: RefCounted, e: Dictionary) -> void:
	var u: RefCounted = w.unit(e.u)
	if u != null and u.owner < w.players.size() and u.hp < u.hp_max and fx.sees(e.pos) and w.players[u.owner].up("s_blood"):
		fx.spells.lob(S.BLOOD, fx.land_at(e.to, 0.6), fx.body_of(u, 0.7), 0.5, 0.11, 0.22, 0.16, 0.18)


## Who was hit by tar, so that his slowness is black.
func tarred(pos: Vector2, r: float) -> void:
	for o: RefCounted in fx.world.near(pos, r, 1):
		_tarred[o.id] = fx.world.tick + 60


## Whether this strike is one of a Tar Rain.
func is_tar(pos: Vector2) -> bool:
	for z: Dictionary in fx.world.zones:
		if z.k == "rain" and z.get("slow", false) and z.pos.distance_to(pos) <= z.r + 1.0:
			return true
	return false


## What holds his feet: "honey", "briar", "tar", or something else.
func holds(u: RefCounted) -> String:
	if u.team == 0:
		return ""
	if u.buffs.has("soft"): # its spittle shows that already
		return "spittle"
	if _tarred.get(u.id, 0) > fx.world.tick:
		return "tar"
	for z: Dictionary in fx.world.zones:
		if z.k == "honey" and z.pos.distance_squared_to(u.pos) <= (z.r + u.r) * (z.r + u.r):
			return "honey"
	return "briar" if u.buffs.slow.v == 0.65 and fx.world.in_field(u.pos) else ""


## Whether his bloom has begun only now.
func opens(u: RefCounted) -> bool:
	var new := not _open.has(u.id)
	_open[u.id] = int(u.buffs.bloom.until)
	return new


## He is given a stripe, or Pack Alpha grows.
func grew(u: RefCounted) -> void:
	if not fx.units.by_id.has(u.id):
		return
	var g: Vector3 = fx.body_of(u, 0.0)
	var s: S = fx.spells
	if u.d.has("hero") and u.d.scheme == "hunger":
		Hunger.grows(s, u)
		return
	if u.d.has("hero"):
		s.lay(S.LIGHT, S.BONE, g, u.r + 2.0, u.r + 3.0, 0.7)
		s.lay(S.CLAWS, S.BONE, g, u.r + 1.5, u.r + 1.8, 0.8, 3.0)
		s.lay(S.WAVE, S.BONE, g, u.r, u.r + 3.2, 0.6, 9.0, 0.08)
		s.film(S.RING, S.DUST, g + Vector3(0, 0.1, 0), u.r + 0.6, u.r + 2.4, 0.8, 0.08, Vector3.ZERO, S.FLAT, 0.0, 2.0, 0.0, S.SMOKE, s.dust_tint(g))
		s.spikes("fang", S.BONE, g, u.r + 1.0, 7, 1.3, 0.9, 0.04, 0.5, 1.1)
		return
	if fx.world.tick - u.born < 10: # he came with it
		return
	if _won.size() < 12:
		_won[u.id] = fx.now
	s.lay(S.LIGHT, S.SUN, g, u.r + 0.9, u.r + 1.3, 0.45, 9.0, WON * 0.6, 0.0, Color.WHITE, 0.0, u.air)
	s.film(S.STAR, S.SUN, fx.units.top_of(u, 0.45), 0.5, 0.8, 0.20, WON * 0.6)
	fx.sparks(fx.units.top_of(u, 0.3), Vector3.UP, 5, 2.4, GOLD, WON * 0.6)


# --- each frame ---

func show_all(w: RefCounted, delta: float) -> void:
	var then := Time.get_ticks_usec()
	if w.tick < _tick or w.tick >= _tick + LOOK:
		_tick = w.tick
		_look(w)
	var by_id: Dictionary = fx.units.by_id
	for q: Array in _ranks:
		var u: Unit = q[0]
		if u.hp > 0.0 and u.inside == 0 and by_id.has(u.id):
			_stripes(u, by_id[u.id].n.position + Vector3(0, q[1], 0))
	for h: Unit in _alphas:
		if h.hp > 0.0 and fx.units.by_id.has(h.id):
			_alpha(w, h, delta)
	for u: Unit in _thirsty:
		if u.hp > 0.0 and u.shield < u.shield_max and fx.units.by_id.has(u.id):
			var g := _ground(u)
			fx.spells.lay_now(S.LIGHT, S.DEW, g, u.r + 0.75, 0.25, 9.0, 0.0, Color(1, 1, 1, 0.8), 0.5, u.air)
			if fx.luck() < delta * 9.0 * fx.plain:
				_drink(u, g, 1)
	for p: Vector2 in _gives.keys():
		var f: Array = _gives[p]
		f[1] = move_toward(f[1], float(f[2]), delta * 2.0)
		if f[1] <= 0.0:
			_gives.erase(p)
		elif fx.sees(p):
			fx.zones.put(Looks.GIVES, fx.land_at(p), f[0], 0.0, 9.0, 9.0, Color.WHITE, f[1], 0, S.DEW)
	for q: Array in _warm:
		var t := fposmod((w.tick - int(q[2])) / 20.0 / BEAT, 1.0)
		var behind: float = t * 8.8 - q[3]
		if behind > -0.5 and behind < 3.0 and q[0].hp > 0.0 and by_id.has(q[0].id):
			_warmth(q[0], behind)
	for q: Dictionary in _flags.duplicate():
		if q.seen < fx.now - 0.001:
			q.n.queue_free()
			_flags.erase(q)
	took = (Time.get_ticks_usec() - then) / 1000.0


func _look(w: RefCounted) -> void:
	_ranks.clear()
	_thirsty.clear()
	_alphas.clear()
	_warm.clear()
	for f: Vector2 in _gives:
		_gives[f][2] = false
	var middle: Vector2 = fx.cam.target
	var far: float = fx.cam.dist * 1.25 + 4.0
	for u: Unit in w.units:
		if u.owner > 1 or u.structure or u.hp <= 0.0:
			continue
		if u.d.has("hero"):
			_alphas.append(u)
		if u.pos.distance_squared_to(middle) > far * far:
			continue
		if u.level > 0:
			_ranks.append([u, fx.units.tall(u) + 0.42])
		if u.shield < u.shield_max and u.inside == 0 and not u.mirage and w.players[u.owner].commander == "gardener" and _in_his(w, u):
			_thirsty.append(u)
	for z: Dictionary in w.zones:
		if z.k == "standard" and z.pos.distance_to(middle) < far + z.r:
			for o: Unit in w.near(z.pos, z.r, 0):
				if not o.structure:
					_warm.append([o, z.pos, z.from, o.pos.distance_to(z.pos)])
	for id: int in _won.keys():
		if fx.now - _won[id] > WON:
			_won.erase(id)
	for d: Dictionary in [_tarred, _open]:
		for id: int in d.keys():
			if d[id] < w.tick:
				d.erase(id)


func _in_his(w: RefCounted, u: Unit) -> bool:
	for f: Array in w.fields:
		if f[2] == u.owner and f[0].distance_squared_to(u.pos) <= f[1] * f[1]:
			if not _gives.has(f[0]):
				_gives[f[0]] = [f[1], 0.0, true]
			_gives[f[0]][2] = true
			return true
	return false


func _ground(u: RefCounted) -> Vector3:
	var at: Vector3 = fx.units.by_id[u.id].n.position
	return at if u.air else Vector3(at.x, fx.ground.height_at(Vector2(at.x, at.z)), at.z)


## Small and gold over his head; a new one falls there from above.
func _stripes(u: Unit, p: Vector3) -> void:
	var size := 0.25
	if _won.has(u.id):
		var k: float = clampf((fx.now - _won[u.id]) / (WON * 0.6), 0.0, 1.0)
		if k < 1.0:
			p.y += 0.9 * (1.0 - k * k)
			size *= 1.8 - 0.6 * k
		else:
			size *= 1.0 + 0.5 * sin(PI * clampf((fx.now - _won[u.id] - WON * 0.6) / (WON * 0.4), 0.0, 1.0))
	fx.puff_now(Looks.STRIPES, p, size, GOLD, 0.0, u.level * 0.25)


## Drops that leave the ground and go into him.
func _drink(u: RefCounted, g: Vector3, n: int) -> void:
	for i in n:
		var a: float = fx.luck() * TAU
		var d := Vector3(cos(a), 0, sin(a))
		var high: float = fx.units.tall(u) * 0.75
		fx.puff(Looks.DROP, g + d * (u.r + 0.45) + Vector3(0, 0.05, 0), -d * (u.r + 0.2) * 1.5 + Vector3(0, high * 1.9 + 0.5, 0), 0.17, 0.09, 0.62, DEW, 0.0, 1.0, 0.0, 0.5)


## The wave that goes out from the Standard reaches him: for a moment he stands in warm light.
func _warmth(u: Unit, behind: float) -> void:
	var k := smoothstep(-0.5, 0.3, behind) * (1.0 - smoothstep(0.3, 3.0, behind))
	var g := _ground(u)
	fx.spells.lay_now(S.LIGHT, S.SUN, g, u.r + 0.95, 0.1, 9.0, 0.0, Color(1, 1, 1, 0.9 * k), 0.5, u.air)
	if u.hp < u.hp_max and k > 0.9 and fx.luck() < 0.06:
		fx.puff(Looks.CROSS, fx.body_of(u, 0.8), Vector3(0, 1.1, 0), 0.15, 0.11, 0.8, Color(1.0, 0.84, 0.36), 0, 1)


func _alpha(w: RefCounted, h: Unit, delta: float) -> void:
	var p: RefCounted = w.players[h.owner]
	var o: Dictionary = fx.units.by_id[h.id]
	var big: float = p.hero_size()
	var was: float = _sizes.get(h.id, big)
	_sizes[h.id] = move_toward(was, big, delta * 0.12) # he grows while one looks
	if not fx.pressed.has(h.id) and absf(o.n.scale.x - _sizes[h.id]) > 0.001:
		o.n.scale = Vector3.ONE * _sizes[h.id]
	if fx.sees(h.pos) and p.c.has("hero") and not p.c.hero.has("eats"):
		var at: Vector3 = o.n.position
		fx.zones.put(Looks.PAWS, fx.land_at(Vector2(at.x, at.z)), float(w.Defs.RULES.pack.r), 0.0, 9.0, (w.tick - h.born) / 20.0, Color.WHITE, 1.0, int(h.id == p.mate), S.BONE)


# --- the banner ---

func banner(z: Dictionary, at: Vector3, _r: float, age: float, left: float) -> void:
	var q: Dictionary = {}
	for f: Dictionary in _flags:
		if is_same(f.z, z):
			q = f
	if q.is_empty():
		q = {"z": z, "n": MeshInstance3D.new(), "mat": ShaderMaterial.new()}
		q.mat.shader = load("res://view/shaders3d/fx_banner.gdshader")
		q.mat.set_shader_parameter("owner", fx.units.Dyes.owner(z.owner))
		q.n.mesh = _mesh()
		q.n.material_override = q.mat
		fx.add_child(q.n)
		_flags.append(q)
	q["seen"] = fx.now
	var behind := 0.0
	for o: Array in _warm:
		var d: Vector2 = o[0].pos - z.pos
		if absf(d.x) < 1.2 and d.y < -0.5 and d.y > -3.6:
			behind = 1.0
	q["hides"] = move_toward(q.get("hides", 0.0), behind, 0.08)
	q.mat.set_shader_parameter("hides", q.hides)
	var k := clampf(age / Show.DROPS, 0.0, 1.0)
	var after := age - Show.DROPS
	var shiver := 0.10 * exp(-after * 5.0) * sin(after * 38.0) if after > 0.0 else 0.0 # the pole trembles, not the screen
	var down := 1.0 - smoothstep(0.0, 0.7, left)
	q.n.position = at + Vector3(0, 15.0 * (1.0 - k * k) - BIG * TALL * 1.1 * down, 0)
	q.n.scale = Vector3.ONE * BIG
	q.n.rotation = Vector3(0.0, 0.0, 0.05 + shiver)
	var t := clampf(after / 0.45, 0.0, 1.0)
	q.mat.set_shader_parameter("open", clampf(1.0 - pow(1.0 - t, 2.0) * cos(t * 7.0), 0.0, 1.15) if after > 0.0 else 0.0)
	q.mat.set_shader_parameter("now", fx.now)
	q.mat.set_shader_parameter("warm", exp(-4.0 * fposmod(age / BEAT, 1.0)))


static var _flag: ArrayMesh

## Pole, arm, cloth, and the stones it stands between. It looks to the camera, which never turns.
static func _mesh() -> ArrayMesh:
	if _flag != null:
		return _flag
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wood := Color(0.45, 0.28, 0.18)
	var iron := Color(0.40, 0.38, 0.42)
	var gold := Color(1.0, 0.76, 0.28)
	_rod(s, Vector3(0, -1.0, 0), Vector3(0, TALL, 0), 0.13, 0.10, wood)
	for y: float in [0.55, 1.5, TALL - 0.55]:
		_rod(s, Vector3(0, y, 0), Vector3(0, y + 0.16, 0), 0.19, 0.19, gold if y > 2.0 else iron)
	_rod(s, Vector3(0, TALL, 0), Vector3(0, TALL + 0.20, 0), 0.10, 0.24, gold)
	_rod(s, Vector3(0, TALL + 0.20, 0), Vector3(0, TALL + 0.85, 0), 0.24, 0.0, gold)
	_rod(s, Vector3(-1.15, TALL - 0.28, 0.14), Vector3(1.15, TALL - 0.28, 0.14), 0.08, 0.08, wood)
	for x: float in [-1.2, 1.2]:
		_rod(s, Vector3(x - 0.13, TALL - 0.28, 0.14), Vector3(x + 0.13, TALL - 0.28, 0.14), 0.15, 0.15, gold)
	for i in 7:
		var a := TAU * i / 7.0 + 0.3
		var d := Vector3(cos(a), 0, sin(a))
		var big := 0.20 + 0.07 * (i * 5 % 3)
		_rod(s, d * 0.56 + Vector3(0, -0.15, 0), d * 0.46 + Vector3(0, big * 1.1, 0), big * 1.3, big * 0.7, Color(0.44, 0.41, 0.40) * (0.85 + 0.1 * (i % 3)), 5)
	var nx := 8
	var ny := 10
	for i in nx:
		for j in ny:
			for c: Array in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var u := Vector2((i + c[0]) / float(nx), (j + c[1]) / float(ny))
				s.set_color(Color(u.x, u.y, 0))
				s.set_uv(Vector2(1, 0))
				s.set_normal(Vector3.BACK)
				s.add_vertex(Vector3((u.x - 0.5) * 1.9, TALL - 0.30 - u.y * 2.7, 0.20))
	_flag = s.commit()
	return _flag


static func _rod(s: SurfaceTool, a: Vector3, b: Vector3, ra: float, rb: float, c: Color, n := 8) -> void:
	var up := (b - a).normalized()
	var x := up.cross(Vector3.BACK if absf(up.z) < 0.9 else Vector3.RIGHT).normalized()
	var y := up.cross(x)
	for i in n:
		var p: Array[Vector3] = []
		for k in 2:
			var w := TAU * (i + k) / n
			p.append(x * cos(w) + y * sin(w))
		var flat := n < 7
		for q: Array in [[a + p[0] * ra, p[0]], [b + p[0] * rb, p[0]], [b + p[1] * rb, p[1]], [a + p[0] * ra, p[0]], [b + p[1] * rb, p[1]], [a + p[1] * ra, p[1]], [b + p[0] * rb, up], [b, up], [b + p[1] * rb, up]]:
			s.set_color(c)
			s.set_uv(Vector2.ZERO)
			s.set_normal(((p[0] + p[1]) * 0.5 + up * 0.4).normalized() if flat and q[1] != up else q[1])
			s.add_vertex(q[0])
