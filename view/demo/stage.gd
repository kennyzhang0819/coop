extends RefCounted
## What goes on in the demo: a fresh world with bases, and one scene at a time put on it. Touches the sim only between two
## ticks, from board.gd's _process.

const World := preload("res://sim/world.gd")
const Roster := preload("res://view/demo/roster.gd")
const Defs := World.Defs
const SCENES: Array[String] = ["base", "march", "battle", "parade", "range"]
const TITLES := {"base": "Base", "march": "March", "battle": "Battle", "parade": "Parade", "range": "Range"}
const OPEN := "Open ground"
const SIZES: Array[int] = [20, 60, 120, 200]
const ROW := 3.1 # cells from one kind on parade to the next
const TURN := 12.0 # seconds to turn once round on parade
const COLUMNS := {"Idle": -10.8, "Walk": -5.2, "Attack": 0.5, "Death": 9.7}

var world: World
var scene := "battle"
var armies: Dictionary = Roster.ARMY
var one := "humans" # whose side is ours
var two := "blight"
var many := 60
var endless := true
var shooter := "archer"
var target := "brute"
var shooters := 3
var lasting := true # targets do not run out of health
var place := OPEN # one of places()
var mid := Vector2.ZERO # the widest open place
var room := 0.0 # cells from there to the nearest edge
var turning := true # who stands on parade turns slowly, to be seen from every side
var labels: Array = [] # {p, text, way, head}
var column: Array = [] # ids of who marches

var _ids := [[], []]
var _born := [0, 0]
var _next := 0
var _homes: Array = [] # where a base stands
var _stands: Array = [] # ids of who stands on parade
var _turned := -1
var _walk: Array = [] # {u, a, b}
var _pairs: Array = [] # {u, t, k, p}
var _dying: Array = [] # {kind, p, u, at, owner}
var _way: Array[Vector2] = []
var _leg := 0


static func cells(name: String) -> Dictionary:
	return Defs.read("res://data/maps/%s.json" % name)


func fresh(map: Dictionary) -> World:
	var bare := map.duplicate()
	bare["bare"] = true
	world = World.new()
	world.begin({"mission": "", "map": bare, "commanders": ["marshal", "gardener"], "seed": 4, "ore": 9000.0, "oil": 9000.0})
	world.zones.append({"k": "eye", "pos": Vector2(world.size) / 2.0, "r": 0.0, "until": 1 << 40, "from": 0, "team": 0, "owner": 0, "src": 0, "sight": Vector2(world.size).length() / 2.0 + 2.0})
	world.players[0].ups["stim"] = 1
	_homes.clear()
	var places: Array = []
	for q: Array in map.starts + map.get("expands", []):
		places.append(Vector2(q[0], q[1]))
	var i := 0
	for f: String in ["humans", "plants", "beasts"]:
		if i < places.size():
			_base(f, 1 if i == 1 else 0, places[i])
		i += 1
	world.recount()
	_widest()
	_settle()
	return world


func _base(f: String, owner: int, at: Vector2) -> void:
	var hall := world.spawn(Roster.BASE[f][0], owner, at)
	if f == "beasts":
		world.players[owner].takes("larvae")
	hall.larvae = 3
	hall.born = -30 * World.TICK
	_homes.append({"p": at, "f": f, "owner": owner, "id": hall.id})
	var his: Dictionary = World.Defs.FACTIONS[f]
	for t: RefCounted in world._ore_near(at):
		world._finish(world.raise(owner, his.drill, t.pos))
	for v: RefCounted in world.units.filter(func(u: RefCounted) -> bool: return u.d.get("resource", "") == "gas" and u.pos.distance_to(at) < world.MINES):
		world._finish(world.raise(owner, his.gas, v.pos))


## The place with most room round it, the middle of the map preferred.
func _widest() -> void:
	var w := world.size.x
	var h := world.size.y
	var far := PackedFloat32Array()
	far.resize(w * h)
	var full := {} # cells with ore or a vent on them
	for u in world.units:
		if u.d.has("resource"):
			for y in range(floori(u.pos.y - u.r), floori(u.pos.y + u.r) + 1):
				for x in range(floori(u.pos.x - u.r), floori(u.pos.x + u.r) + 1):
					full[x + y * w] = true
	for i in w * h:
		var x := i % w
		var y := i / w
		var open: bool = x > 0 and y > 0 and x < w - 1 and y < h - 1 and world.blocked[i] == 0 and not full.has(i) and world.land[i] in [World.LOW, World.HIGH] and world.land[i] == world.land[i + 1] and world.land[i] == world.land[i + w]
		far[i] = minf(far[i - 1] + 1.0, minf(far[i - w] + 1.0, minf(far[i - w - 1], far[i - w + 1]) + 1.41)) if open else 0.0
	for i in range(w * h - 1, -1, -1):
		if far[i] > 0.0:
			far[i] = minf(far[i], minf(far[i + 1] + 1.0, minf(far[i + w] + 1.0, minf(far[i + w + 1], far[i + w - 1]) + 1.41)))
	var best := -INF
	for i in w * h:
		var p := Vector2(i % w + 0.5, i / w + 0.5)
		var s := minf(far[i], 13.0) - p.distance_to(Vector2(world.size) / 2.0) * 0.06
		for o: Dictionary in _homes:
			s -= maxf(0.0, 16.0 - p.distance_to(o.p)) * 0.5
		if far[i] > 0.0 and s > best:
			best = s
			mid = p
			room = far[i]
	if place in places().slice(1) and scene == "battle":
		for s: Dictionary in world.map.sights:
			if _title(s.name) == place:
				var at := Vector2(s.cell[0], s.cell[1])
				mid = world.near_free(at)
				best = -INF
				for i in w * h: # both armies need level ground beside it
					var p := Vector2(i % w + 0.5, i / w + 0.5)
					if far[i] <= 0.0 or p.distance_to(at) > 14.0:
						continue
					var score := minf(far[i], 11.0) - p.distance_to(at) * 0.3
					var off := clampf(far[i] - 1.0, 5.0, 11.0)
					for x: float in [-off - 6.0, -off - 3.0, -off, off, off + 3.0, off + 6.0]:
						for y: float in [-5.0, 0.0, 5.0]:
							var q := p + Vector2(x, y)
							score -= float(not world.free_at(q) or world.land_at(q) != world.land_at(p))
					if score > best:
						best = score
						mid = p
				room = maxf(5.0, far[int(mid.x) + int(mid.y) * w])
	else:
		place = OPEN


## The nearest place to p where a body of this kind touches nobody, no ore and no building.
func _clear(kind: String, p: Vector2, apart := 0.2) -> Vector2:
	var d: Dictionary = Defs.UNITS[kind]
	for ring in 24:
		for i in maxi(1, ring * 6):
			var q := p + Vector2.from_angle(PI / 2.0 + TAU * i / maxi(1, ring * 6)) * ring * 0.5
			if world.free_at(q) and not world.units.any(func(u: RefCounted) -> bool: return u.inside == 0 and u.pos.distance_to(q) < u.r + d.r + (0.5 if u.d.has("resource") or u.structure else apart)):
				return q
	return world.near_free(p)


## The hall of the base that is looked at.
func hall() -> int:
	for o: Dictionary in _homes:
		if o.f == one:
			return o.id
	return _homes[0].id if not _homes.is_empty() else 0


# --- the scenes ---

func _settle() -> void:
	labels.clear()
	_ids = [[], []]
	_born = [0, 0]
	_walk.clear()
	_stands.clear()
	_pairs.clear()
	_dying.clear()
	column.clear()
	_next = 0
	match scene:
		"base":
			for o: Dictionary in _homes:
				var kinds: Array = Roster.KINDS[o.f]
				for i in 6:
					var a := PI * 0.5 + (i - 2.5) * 0.35
					var kind: String = kinds[i % kinds.size()]
					world.spawn(kind, o.owner, _clear(kind, o.p + Vector2.from_angle(a) * (8.5 if Defs.UNITS[kind].air else 7.0), 0.7)) # who flies would hide the hall
		"march":
			_march()
		"battle":
			_fill()
		"parade":
			_parade()
		"range":
			_range()


## Where to look, and how many metres of land to see from top to bottom.
func view() -> Array:
	match scene:
		"base":
			for o: Dictionary in _homes:
				if o.f == one:
					return [o.p, 17.0]
			return [_homes[0].p, 17.0]
		"march":
			return [_middle(column), 17.0]
		"parade":
			var over := 2.6 if Defs.UNITS[_in_order()[0]].air else 0.0 # who flies stands higher in the picture
			return [mid + Vector2(0.5, -0.3 - over * 0.6), maxf(18.5, (_deep(_in_order()) + 7.4 + over) * 0.92)]
		"range":
			return [mid, 13.0]
	return [mid, 17.0 if many <= 60 else 21.0]


func sights() -> Array:
	var out: Array = []
	for s: Dictionary in world.map.get("sights", []):
		out.append({"name": _title(s.name), "p": Vector2(s.cell[0], s.cell[1]), "span": float(s.get("span", 14.0)), "yaw": float(s.get("yaw", [-14.0, 0.0, 12.0][out.size() % 3])), "pitch": float(s.get("pitch", 42.0))})
	if out.is_empty():
		for o: Dictionary in _homes:
			out.append({"name": Roster.NAMES[o.f], "p": o.p, "span": 13.0, "yaw": -12.0, "pitch": 40.0})
		out.append({"name": "The open ground", "p": mid, "span": 15.0, "yaw": 15.0, "pitch": 38.0})
		var ramp := _ramp()
		if ramp != Vector2.INF:
			out.append({"name": "The ramp", "p": ramp, "span": 10.0, "yaw": -10.0, "pitch": 36.0})
		for q: Array in world.map.get("bridge", []).slice(0, 1):
			out.append({"name": "The bridge", "p": Vector2(q[0] + q[2] / 2.0, q[1] + q[3] / 2.0), "span": 11.0, "yaw": 20.0, "pitch": 36.0})
	return out


static func _title(s: String) -> String:
	return s.left(1).to_upper() + s.substr(1)


## Where scenes can be put: the widest place, and the sights the map says are good for a fight.
func places() -> Array:
	return [OPEN] + world.map.get("sights", []).filter(func(s: Dictionary) -> bool: return s.get("shot", false)).map(func(s: Dictionary) -> String: return _title(s.name))


func _ramp() -> Vector2:
	var best := Vector2.INF
	for i in world.land.size():
		if world.land[i] == World.RAMP:
			var p := Vector2(i % world.size.x + 0.5, i / world.size.x + 0.5)
			if best == Vector2.INF or p.distance_squared_to(mid) < best.distance_squared_to(mid):
				best = p
	return best


## Each frame, before the ticks.
func step(chosen: Dictionary) -> void:
	if scene == "parade" and turning and world.tick != _turned:
		for id: int in _stands:
			if _is(id):
				world.unit(id).face = wrapf(world.unit(id).face + TAU / (TURN * World.TICK), -PI, PI)
	_turned = world.tick
	if world.tick < _next:
		return
	_next = world.tick + 5
	match scene:
		"battle":
			_battle(chosen)
		"march":
			_go_on()
		"parade", "range":
			_drill()


func _is(id: int) -> bool:
	var u := world.unit(id)
	return u != null and u.hp > 0.0


func _middle(ids: Array) -> Vector2:
	var p := Vector2.ZERO
	var n := 0
	for id: int in ids:
		if _is(id):
			p += world.unit(id).pos
			n += 1
	return p / n if n > 0 else mid


# battle

func _fill() -> void:
	for side in 2:
		_ids[side] = _ids[side].filter(_is)
		var f: String = [one, two][side]
		var foes: Array = armies[two if side == 0 else one]
		var off := clampf(room - 1.0, 5.0, 11.0)
		var wide := clampi(int(room * 1.6 / 1.4), 5, 14)
		while _ids[side].size() < many / 2:
			var i: int = _born[side]
			_born[side] += 1
			var kind: String = armies[f][i % armies[f].size()]
			if kind == "skyhawk" and not foes.any(func(k: String) -> bool: return Defs.UNITS[k].air):
				kind = "skyhawk_set" # it only hits what flies
			var at := mid + Vector2((-1 if side == 0 else 1) * (off + i / wide % 5 * 1.5), (i % wide - (wide - 1) / 2.0) * 1.35)
			var u := world.spawn(kind, side * 2, world.near_free(at))
			_ids[side].append(u.id)


func _battle(chosen: Dictionary) -> void:
	if endless and world.tick % 20 < 5:
		_fill()
	for side in 2:
		var idle: Array = []
		for id: int in _ids[side]:
			var u := world.unit(id)
			if u != null and u.orders.is_empty() and not chosen.has(id) and u.channel.is_empty():
				idle.append(id)
		if not idle.is_empty() and world.tick % 20 < 5:
			world.command(side * 2, {"c": "order", "units": idle, "o": {"t": "amove", "p": mid + Vector2((3.0 if side == 0 else -3.0), 0)}})
		for id: int in _ids[side]: # howitzers dig in where there is something to shoot at
			var u := world.unit(id)
			if u == null or u.d.art != "howitzer" or not u.channel.is_empty() or chosen.has(id) or world.tick - u.born < 20:
				continue
			var near := not world.near(u.pos, 11.0, 1 - u.team).is_empty()
			if near == (u.kind == "howitzer"):
				world.command(side * 2, {"c": "order", "units": [id], "o": {"t": "cast", "a": "siege" if near else "unsiege"}})


func score() -> Array:
	return [_ids[0].filter(_is).size(), _ids[1].filter(_is).size()]


# march

func _march() -> void:
	_way = [mid]
	for q: Array in (world.map.starts + world.map.get("expands", [])):
		var at := Vector2(q[0], q[1])
		var ore: RefCounted = null
		for t: RefCounted in world._ore_near(at):
			if ore == null or t.pos.distance_to(at) < ore.pos.distance_to(at):
				ore = t
		_way.append(_clear("hulk", at + ((at - ore.pos).normalized() * 9.0 if ore != null and ore.pos.distance_to(at) < 16.0 else Vector2(0, 7)))) # not through its ore
	if _way.size() < 3:
		_way.append(world.near_free(_homes[0].p + Vector2(10, 9)))
	_leg = 1
	var army: Array = armies[one]
	for i in 28:
		var kind: String = army[i % army.size()]
		column.append(world.spawn(kind, 0, _clear(kind, _way[0] + Vector2(i / 4 - 3.5, i % 4 - 1.5) * 1.8)).id)
	_send()


func _send() -> void:
	column = column.filter(_is)
	world.command(0, {"c": "order", "units": column, "o": {"t": "move", "p": _way[_leg]}})


func _go_on() -> void:
	column = column.filter(_is)
	if column.is_empty():
		return
	var there := column.filter(func(id: int) -> bool: return world.unit(id).orders.is_empty()).size()
	if there * 3 > column.size() * 2:
		_leg = (_leg + 1) % _way.size()
		_send()


# parade and range

func calm(u: RefCounted) -> void:
	u.d = u.d.duplicate()
	u.d["armed"] = false
	u.d["w"] = []
	world._facts(u)


## Somebody for `kind` to shoot at.
func _dummy_for(u: RefCounted, wish: String, owner: int) -> RefCounted:
	for k: String in [wish, "brute", "moth"]:
		var t := world.spawn(k, owner, mid)
		calm(t)
		t.hp_max = maxf(t.hp_max, 400.0)
		t.hp = t.hp_max
		if u.d.w.any(func(w: Dictionary) -> bool: return ("a" if t.air else "g") in w.t):
			return t
		vanish(t)
	return null


func _apart(u: RefCounted, t: RefCounted, most: float) -> float:
	var far := 0.0
	for w: Dictionary in u.d.w:
		if ("a" if t.air else "g") in w.t:
			far = maxf(far, w.r)
	return u.r + t.r + clampf(far * 0.9, 0.05, most)


## Flyers first: they rise over the row behind.
func _in_order() -> Array:
	var kinds: Array = Roster.KINDS[one]
	return kinds.filter(func(k: String) -> bool: return Defs.UNITS[k].air) + kinds.filter(func(k: String) -> bool: return not Defs.UNITS[k].air)


## Cells to the row behind: who is tall would hide it.
func _gap(k: String) -> float:
	var d: Dictionary = Defs.UNITS[k]
	return ROW + (3.4 if d.get("tall", false) or d.r >= 1.5 else 1.3 if d.r >= 0.7 else 0.0)


func _deep(kinds: Array) -> float:
	return kinds.slice(1).reduce(func(a: float, k: String) -> float: return a + _gap(k), 0.0)


func _parade() -> void:
	var kinds := _in_order()
	var side := 2 if one == "blight" else 0
	var y := mid.y - _deep(kinds) / 2.0
	for c: String in COLUMNS:
		labels.append({"p": Vector2(mid.x + COLUMNS[c], y - 2.3 - (5.2 if Defs.UNITS[kinds[0]].air else 0.0)), "text": c, "way": 0, "head": true})
	for i in kinds.size():
		var k: String = kinds[i]
		y += _gap(k) if i > 0 else 0.0
		labels.append({"p": Vector2(mid.x + COLUMNS.Idle, y + 1.35), "text": Roster.name_of(k, Defs), "way": 0, "head": false})
		var still := world.spawn(k, side, Vector2(mid.x + COLUMNS.Idle, y))
		calm(still)
		_stands.append(still.id)
		if not Defs.UNITS[k].has("rooted"):
			var goes := world.spawn(k, side, Vector2(mid.x + COLUMNS.Walk, y))
			calm(goes)
			_walk.append({"u": goes.id, "a": Vector2(mid.x + COLUMNS.Walk - 1.7, y), "b": Vector2(mid.x + COLUMNS.Walk + 1.7, y), "on": false})
		var at := Vector2(mid.x + COLUMNS.Attack, y)
		var u := world.spawn(k, side, at)
		var t := _dummy_for(u, ("brute" if Defs.UNITS[k].r > 0.8 else "shambler") if side == 0 else "thornblade", 2 - side)
		if t != null:
			_pairs.append({"u": u.id, "t": t.id, "k": k, "tk": t.kind, "p": at, "q": at + Vector2(_apart(u, t, 5.0), 0), "side": side})
			_stand(t, _pairs[-1].q)
		_dying.append({"k": k, "p": Vector2(mid.x + COLUMNS.Death, y), "u": 0, "at": world.tick + i * 9, "side": side})


func _range() -> void:
	var side := 2 if shooter in Roster.KINDS.blight and not target in Roster.KINDS.blight else 0
	for i in shooters:
		var y := mid.y + (i - (shooters - 1) / 2.0) * maxf(1.6, maxf(Defs.UNITS[shooter].r, Defs.UNITS[target].r) * 2.0 + 0.9)
		var u := world.spawn(shooter, side, mid + Vector2(0, y - mid.y))
		var t := _dummy_for(u, target, 2 - side)
		if t == null:
			continue
		var far := _apart(u, t, 9.0)
		var at := Vector2(mid.x - far / 2.0, y)
		_pairs.append({"u": u.id, "t": t.id, "k": shooter, "tk": t.kind, "p": at, "q": at + Vector2(far, 0), "side": side})
		_stand(u, at)
		_stand(t, _pairs[-1].q)
		if t.kind != target and i == 0:
			labels.append({"p": mid + Vector2(0, -4.0), "text": "%s cannot hit %s" % [Roster.name_of(shooter, Defs), Roster.name_of(target, Defs)], "way": 0, "head": true})


func _stand(u: RefCounted, at: Vector2) -> void:
	u.pos = at
	u.was = at
	u.home = at


func _drill() -> void:
	for o: Dictionary in _walk:
		var u := world.unit(o.u)
		if u != null and u.orders.is_empty():
			o.on = not o.on
			world.command(u.owner, {"c": "order", "units": [u.id], "o": {"t": "move", "p": o.b if o.on else o.a}})
	for o: Dictionary in _pairs:
		var t := world.unit(o.t)
		if t == null or t.hp <= 0.0:
			t = world.spawn(o.tk, 2 - o.side, o.q)
			calm(t)
			o.t = t.id
		elif lasting or scene == "parade":
			t.hp = t.hp_max
			t.shield = t.shield_max
		if t.pos.distance_to(o.q) > 0.4 and t.orders.is_empty():
			world.command(t.owner, {"c": "order", "units": [t.id], "o": {"t": "move", "p": o.q}})
		var u := world.unit(o.u)
		if u == null or u.hp <= 0.0:
			u = world.spawn(o.k, o.side, o.p)
			o.u = u.id
		if u.orders.is_empty() and u.channel.is_empty():
			world.command(u.owner, {"c": "order", "units": [u.id], "o": {"t": "attack", "u": o.t}})
	for o: Dictionary in _dying:
		if world.tick < o.at:
			continue
		var u := world.unit(o.u)
		if u != null and u.hp > 0.0:
			world.kill(u, null)
			o.u = 0
			o.at = world.tick + 60
		else:
			u = world.spawn(o.k, o.side, o.p)
			calm(u)
			o.u = u.id
			o.at = world.tick + 25


# --- by hand ---

func put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u := world.spawn(kind, owner, at if Defs.UNITS[kind].air else world.near_free(at))
	return u


## Gone at once, without a death.
func vanish(u: RefCounted) -> void:
	u.inside = -1
	u.hp = 0.0
	u.tag = "dead"


## Leaves the bases and nothing else. Gives back who went.
func clear() -> Array:
	scene = "none"
	labels.clear()
	column.clear()
	var gone: Array = []
	for u in world.units:
		if not u.structure and not u.d.has("resource") and not u.d.has("worker"):
			vanish(u)
			gone.append(u.id)
	world.shots.clear()
	return gone
