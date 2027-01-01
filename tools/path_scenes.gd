extends RefCounted
## Scenes of walking and what they come to in numbers, for tools/paths_bench.gd and tests/paths_check.gd. docs/sim.md, How units move.
## Nothing here asks the sim how it finds its ways, so that any version of it can be measured.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const Unit := preload("res://sim/unit.gd")
const Oracle := preload("res://tools/path_oracle.gd")
const SMALL: Array[String] = ["archer", "wolf", "thornblade"]
const MIX: Array[String] = ["archer", "wolf", "thornblade", "archer", "quillback", "howitzer", "archer", "wolf", "ironbark", "thornblade", "archer", "rhino"]
const BIG: Array[String] = ["rhino", "howitzer", "ironbark", "thunderer"]
const FLY: Array[String] = ["skyhawk", "dew_lens", "bat", "chopper"]
const SHORT: Array[String] = ["open1", "open12", "open40", "open100", "big12", "huge9", "tight6", "near40", "corner40", "gap1", "gap12", "gap40", "twogaps", "bridge40", "headon", "lane10", "lake1", "lake40", "base30", "pocket12",
	"inrock12", "wall12", "idle20", "hold20", "melee", "blades", "swarm", "house", "workers", "built", "shut", "gate", "again", "chase", "follow", "flyers", "heap", "heapfly", "free"]
const MAPS := { # from, to
	"foundry": [Vector2(20, 36), Vector2(152, 136)], "moor": [Vector2(33, 36), Vector2(150, 92)], "mesa": [Vector2(64, 33), Vector2(146, 140)],
	"trains": [Vector2(20, 27), Vector2(110, 86)], "nights": [Vector2(40, 64), Vector2(22, 90)], "bell": [Vector2(36, 24), Vector2(104, 100)],
}
const WHAT := {
	"open": "over open land, aslant", "big12": "twelve large ones", "huge9": "three Hulks among Shamblers, over a bridge four wide", "tight6": "large ones whose only way is a hole one cell wide", "near40": "a group told to go three cells on", "corner40": "to the furthest corner of the map",
	"gap": "through a hole one cell wide", "twogaps": "large and small: a narrow hole near by and a wide one further off", "bridge40": "over a bridge four wide",
	"headon": "two groups of twenty meet in a lane five wide", "lane10": "five and five meet in a lane one cell wide", "lake": "round a lake", "base30": "out of a base walled with houses, by its one door", "pocket12": "to a place walled in",
	"inrock12": "to the middle of a lake", "wall12": "to the other side of a long wall", "idle20": "through friends who stand idle", "hold20": "past friends told to hold",
	"melee": "24 wolves round a brute", "blades": "24 thornblades round a brute", "swarm": "wolves and thornblades, 18, sent at a brute", "house": "24 wolves round a house", "workers": "two bases at work, half a minute", "built": "a house is put up in the way",
	"shut": "the near hole is shut while they walk, the far one stays", "gate": "a wall on the way opens while they go round it", "again": "ordered anew every half second", "chase": "an enemy who runs is hunted",
	"follow": "ten follow one who walks a square", "flyers": "40 flyers to a point", "heap": "30 begin on one spot", "heapfly": "30 flyers begin on one spot", "free": "who was walled up in a house or against ore gets out",
}

static var shift := Vector2.ZERO # moves where everybody begins a little, to see what is luck

var name := ""
var w: World
var who: Array = [] # all who are measured
var goal := {} # id -> where it is to come
var near := {} # id -> how near is there
var limit := 30.0
var till := 0.0 # scenes that go on for a set time
var drive := Callable()
var extra := {} # what only this scene says
var _oracle: Oracle


func _init(scene: String) -> void:
	name = scene
	Defs.load_all()
	var at := scene.split("_")
	if at.size() == 2:
		_map(at[0], int(at[1]))
		return
	call("_" + scene.rstrip("0123456789"), int(scene.trim_prefix(scene.rstrip("0123456789"))) if scene != scene.rstrip("0123456789") else 0)


# --- what scenes are made of ---

func land(wide := 80, high := 56, holes: Array = []) -> void:
	var rows: Array = []
	for y in high:
		rows.append("0" + "1".repeat(wide - 2) + "0" if y > 0 and y < high - 1 else "0".repeat(wide))
	for h: Variant in holes:
		for y in high:
			var row: String = rows[y]
			for x in wide:
				var c := Vector2(x + 0.5, y + 0.5)
				if (h is Rect2 and h.has_point(c)) or (h is Vector3 and c.distance_to(Vector2(h.x, h.y)) < h.z):
					row[x] = "0"
			rows[y] = row
	w = World.new()
	w.begin({"map": {"size": [wide, high], "rows": rows, "ore": [], "vents": [], "starts": [], "bare": true}, "commanders": ["marshal", "gardener"], "difficulty": "hard", "seed": 3, "mission": ""})
	for p: RefCounted in w.players:
		p.hero_back = 1 << 40
	w.spawn("cellar", 0, Vector2(2, 2)) # who has no house has lost
	w.zones.append({"k": "eye", "pos": Vector2(40, 28), "r": 0.0, "until": 1 << 40, "from": 0, "team": 0, "owner": 0, "src": 0, "sight": 60.0})
	for i in 10:
		w.step()


func crowd(kinds: Array[String], n: int, at: Vector2, wide: int, gap := 1.6, owner := 0) -> Array:
	var out: Array = []
	for i in n:
		var k: String = kinds[i % kinds.size()]
		var p := at + shift + Vector2(i % wide - (wide - 1) * 0.5, i / wide - (ceili(n / float(wide)) - 1) * 0.5) * gap
		out.append(w.spawn(k, owner, p if Defs.UNITS[k].air else w.near_free(p)))
	return out


## Tells them to go there and counts them; `place`: where they can come at best.
func send(them: Array, to: Vector2, how := "move", place := Vector2.INF) -> void:
	order(them, {"t": how, "p": to})
	var area := 0.0
	for u: Unit in them:
		area += u.r * u.r
	for u: Unit in them:
		if not u in who:
			who.append(u)
		goal[u.id] = place if place != Vector2.INF else to
		near[u.id] = sqrt(area * 2.2) + 1.0 + u.r if them.size() > 1 else 0.5


func order(them: Array, o: Dictionary) -> void:
	w.command(them[0].owner, {"c": "order", "units": them.filter(func(u: Unit) -> bool: return u.hp > 0.0).map(func(u: Unit) -> int: return u.id), "o": o})


func calm(u: Unit) -> Unit:
	u.d = u.d.duplicate()
	u.d["w"] = []
	u.d["armed"] = false
	u.hp_max = 1e6
	u.hp = 1e6
	w._facts(u)
	return u


# --- the scenes ---

func _open(n: int) -> void:
	land()
	send(crowd(MIX, n, Vector2(16, 14), ceili(sqrt(n))), Vector2(60, 37))


func _big(n: int) -> void:
	land()
	send(crowd(BIG, n, Vector2(12, 14), 4, 2.4), Vector2(60, 37))


func _huge(_n: int) -> void:
	land(80, 56, [Rect2(30, 0, 18, 26), Rect2(30, 30, 18, 26)])
	send(crowd(["hulk", "shambler", "brute"], 9, Vector2(20, 24), 3, 3.0, 2), Vector2(60, 34))
	limit = 40.0


## Nobody can come through, so they stand before the wall, and nobody in it.
func _tight(n: int) -> void:
	land(80, 56, [Rect2(38, 0, 2, 30), Rect2(38, 31, 2, 25)])
	send(crowd(BIG, n, Vector2(20, 24), 3, 2.4), Vector2(44, 30.5), "move", Vector2(35, 30.5))
	for u: Unit in who:
		near[u.id] = 6.0


func _near(n: int) -> void:
	land()
	send(crowd(MIX, n, Vector2(30, 28), 7), Vector2(33, 28))


func _corner(n: int) -> void:
	land(80, 56, [Vector3(40, 28, 8)])
	send(crowd(MIX, n, Vector2(14, 12), 7), Vector2(78.5, 54.5), "move", Vector2(76, 52))


func _gap(n: int) -> void:
	land(80, 56, [Rect2(38, 0, 2, 30), Rect2(38, 31, 2, 25)])
	send(crowd(SMALL, n, Vector2(20, 24), ceili(sqrt(n)), 1.2), Vector2(58, 34))


func _twogaps(_n: int) -> void:
	land(80, 56, [Rect2(38, 0, 2, 20), Rect2(38, 21, 2, 24), Rect2(38, 50, 2, 8)])
	send(crowd(SMALL, 6, Vector2(20, 18), 3, 1.2), Vector2(60, 16))
	send(crowd(BIG, 6, Vector2(20, 26), 3, 2.4), Vector2(60, 26))


func _bridge(n: int) -> void:
	land(80, 56, [Rect2(30, 0, 18, 26), Rect2(30, 30, 18, 26)])
	send(crowd(MIX, n, Vector2(15, 20), 6), Vector2(63, 36))


func _headon(_n: int) -> void:
	land(80, 40, [Rect2(26, 0, 28, 18), Rect2(26, 23, 28, 18)])
	var a := crowd(MIX, 20, Vector2(14, 20), 4)
	var b := crowd(MIX, 20, Vector2(66, 20), 4)
	send(a, Vector2(66, 20))
	send(b, Vector2(14, 20))
	limit = 45.0


func _lane(_n: int) -> void:
	land(60, 30, [Rect2(22, 0, 16, 14), Rect2(22, 15, 16, 15)])
	var a := crowd(["archer", "wolf"], 5, Vector2(14, 14), 2, 1.2)
	var b := crowd(["archer", "wolf"], 5, Vector2(46, 14), 2, 1.2)
	send(a, Vector2(46, 14))
	send(b, Vector2(14, 14))


func _lake(n: int) -> void:
	land(80, 56, [Vector3(40, 28, 13)])
	send(crowd(MIX, n, Vector2(16, 24), ceili(sqrt(n))), Vector2(64, 30))


## Houses all round with one door two cells wide, away from where they want to go.
func _base(n: int) -> void:
	land()
	for x in range(14, 34, 2):
		for y: int in [14, 34]:
			w.spawn("cellar", 0, Vector2(x + 1, y + 1))
	for y in range(16, 34, 2):
		w.spawn("cellar", 0, Vector2(33, y + 1))
		if y != 24:
			w.spawn("cellar", 0, Vector2(15, y + 1))
	send(crowd(MIX, n, Vector2(25, 25), 6, 1.4), Vector2(60, 28))
	limit = 40.0


func _pocket(n: int) -> void:
	land()
	for x in range(50, 62, 2):
		for y: int in [20, 30]:
			w.spawn("cellar", 0, Vector2(x + 1, y + 1))
	for y in range(22, 30, 2):
		w.spawn("cellar", 0, Vector2(51, y + 1))
		w.spawn("cellar", 0, Vector2(61, y + 1))
	send(crowd(MIX, n, Vector2(20, 22), 4), Vector2(54, 26), "move", Vector2(48.5, 26))
	for u: Unit in who:
		near[u.id] = 7.0


func _inrock(n: int) -> void:
	land(80, 56, [Vector3(44, 28, 9)])
	send(crowd(MIX, n, Vector2(16, 24), 4), Vector2(42, 28), "move", Vector2(34, 27.5))
	for u: Unit in who:
		near[u.id] = 8.0


func _wall(n: int) -> void:
	land(80, 56, [Rect2(38, 10, 1, 46)])
	send(crowd(MIX, n, Vector2(32, 40), 4), Vector2(44, 40))


func _idle(n: int) -> void:
	land()
	var still := crowd(SMALL, 15, Vector2(40, 28), 3, 1.1)
	extra["still"] = still
	extra["from"] = still.map(func(u: Unit) -> Vector2: return u.pos)
	send(crowd(MIX, n, Vector2(18, 28), 4), Vector2(62, 28))


func _hold(n: int) -> void:
	land()
	var still := crowd(SMALL, 15, Vector2(40, 28), 3, 1.1)
	order(still, {"t": "hold"})
	extra["still"] = still
	extra["from"] = still.map(func(u: Unit) -> Vector2: return u.pos)
	send(crowd(MIX, n, Vector2(18, 28), 4), Vector2(62, 28))


func _melee(_n: int, kind := "wolf") -> void:
	land()
	var foe := calm(w.spawn("brute", 2, Vector2(44, 30)))
	foe.buffs["stun"] = {"until": 99999, "v": 1.0, "by": 0}
	_bite(crowd([kind], 24, Vector2(24, 26), 4, 1.2), foe)


func _blades(_n: int) -> void:
	_melee(0, "thornblade")


func _swarm(_n: int) -> void:
	land()
	var foe := calm(w.spawn("brute", 2, Vector2(44, 30)))
	foe.buffs["stun"] = {"until": 99999, "v": 1.0, "by": 0}
	_bite(crowd(["wolf", "thornblade"], 18, Vector2(32, 28), 4, 1.2), foe, "amove")


func _house(_n: int) -> void:
	land()
	_bite(crowd(["wolf"], 24, Vector2(24, 26), 4, 1.2), calm(w.spawn("cellar", 2, Vector2(44, 30))))


## Ten seconds of it: how many bite in the last three, and how soon twelve did.
func _bite(them: Array, foe: Unit, how := "attack") -> void:
	order(them, {"t": how, "u": foe.id, "p": foe.pos} if how == "amove" else {"t": how, "u": foe.id})
	who = them
	till = 12.0
	var hit := {}
	var late := {}
	drive = func(t: int) -> void:
		for e: Dictionary in w.events:
			if e.e == "fire":
				hit[e.u] = true
				if t > 180:
					late[e.u] = true
		if hit.size() >= 8 and not extra.has("eight"):
			extra["eight"] = t * World.DT
		extra["bite"] = late.size()


func _workers(_n: int) -> void:
	w = World.new()
	w.begin({"mission": "moor", "commanders": ["marshal", "gardener"], "seed": 3})
	for i in 2:
		var hall: Unit = w.nearest_hall(Vector2(w.map.starts[i][0], w.map.starts[i][1]), i)
		for j in 10:
			var u := w.spawn(w.players[i].c.worker, i, w.near_free(hall.pos + Vector2.from_angle(j * 0.6) * (hall.r + 1.5)))
			u.orders = [{"t": "gather", "u": w.nearest_ore(u.pos, i).id, "s": 0}]
	who = w.units.filter(func(u: Unit) -> bool: return u.d.has("worker"))
	till = 30.0
	drive = func(_t: int) -> void: extra["ore"] = w.players[0].mined + w.players[1].mined


func _built(_n: int) -> void:
	land()
	send(crowd(MIX, 12, Vector2(16, 28), 4), Vector2(60, 28))
	drive = func(t: int) -> void:
		if t == 100:
			w.spawn("archer_range", 0, Vector2(38.5, 28.5))


func _shut(_n: int) -> void:
	land(80, 56, [Rect2(38, 0, 2, 26), Rect2(38, 30, 2, 14), Rect2(38, 50, 2, 8)])
	send(crowd(MIX, 12, Vector2(16, 28), 4), Vector2(60, 28))
	drive = func(t: int) -> void:
		if t == 90:
			for y: int in [27, 29]:
				w.spawn("cellar", 0, Vector2(39, y))


func _gate(_n: int) -> void:
	land(80, 56, [Rect2(38, 0, 2, 26), Rect2(38, 30, 2, 20)])
	var gates := [w.spawn("cellar", 0, Vector2(39, 27)), w.spawn("cellar", 0, Vector2(39, 29))]
	send(crowd(MIX, 12, Vector2(16, 28), 4), Vector2(60, 28))
	drive = func(t: int) -> void:
		if t == 60:
			for g: Unit in gates:
				g.hp = 0.0
				g.tag = "dead"


func _again(_n: int) -> void:
	land(80, 56, [Vector3(38, 30, 5)])
	var them := crowd(MIX, 24, Vector2(16, 20), 5)
	send(them, Vector2(60, 36))
	drive = func(t: int) -> void:
		if t % 10 == 0 and t < 200:
			order(them, {"t": "move", "p": Vector2(60, 36) + Vector2.from_angle(t) * 0.5})


func _chase(_n: int) -> void:
	land(80, 56, [Vector3(40, 28, 6)])
	var foe := calm(w.spawn("shambler", 2, Vector2(28, 28)))
	var them := crowd(["wolf"], 12, Vector2(16, 28), 3, 1.2)
	var way := [Vector2(30, 14), Vector2(54, 16), Vector2(56, 40), Vector2(30, 42)]
	foe.pace = 3.6
	order(them, {"t": "attack", "u": foe.id})
	who = them
	till = 15.0
	extra["bites"] = 0
	drive = func(t: int) -> void:
		foe.pace = 3.6
		if foe.orders.is_empty():
			order([foe], {"t": "move", "p": way[t / 60 % 4]})
		extra["bites"] += w.events.filter(func(e: Dictionary) -> bool: return e.e == "fire").size()


func _follow(_n: int) -> void:
	land(80, 56, [Vector3(40, 28, 6)])
	var first: Unit = w.spawn("wolf", 0, Vector2(20, 14))
	var them := crowd(["wolf"], 10, Vector2(15, 14), 3, 1.2)
	order(them, {"t": "follow", "u": first.id})
	for p: Vector2 in [Vector2(60, 14), Vector2(60, 42), Vector2(20, 42), Vector2(20, 20)]:
		w.command(0, {"c": "order", "units": [first.id], "o": {"t": "move", "p": p}, "q": true})
	who = them
	till = 42.0
	var far := []
	drive = func(t: int) -> void:
		if t % 10 == 0 and t > 60:
			for u: Unit in them:
				far.append(u.pos.distance_to(first.pos))
			extra["behind"] = far.reduce(func(a: float, b: float) -> float: return a + b) / far.size()


func _flyers(_n: int) -> void:
	land()
	send(crowd(FLY, 40, Vector2(16, 16), 7, 2.0), Vector2(60, 37))


func _heap(_n: int, fly := false) -> void:
	land()
	for i in 30:
		who.append(w.spawn((FLY if fly else MIX)[i % 4], 0, Vector2(40.5, 28.5) + Vector2(0.01, 0) * i))
	till = 6.0


func _heapfly(_n: int) -> void:
	_heap(0, true)


## Bodies inside a house that was just put up, and tight against ore and rock.
func _free(_n: int) -> void:
	land(80, 56, [Rect2(30, 20, 10, 3)])
	var them := crowd(MIX, 12, Vector2(24, 28), 4, 1.3)
	for x in 4:
		w.spawn("ore", 3, Vector2(31 + x * 2, 23.5))
	them.append_array(crowd(["archer", "rhino", "howitzer"], 6, Vector2(34, 24.4), 6, 1.0))
	w.spawn("cellar", 0, Vector2(24, 28))
	w.spawn("cellar", 0, Vector2(26, 28))
	send(them, Vector2(56, 30))


func _map(m: String, n: int) -> void:
	w = World.new()
	w.begin({"mission": m, "commanders": ["marshal", "gardener"], "seed": 3})
	w.step()
	send(crowd(MIX, n, MAPS[m][0], ceili(sqrt(n)), 1.3), w.near_free(MAPS[m][1]))
	limit = 110.0


# --- playing and counting ---

static func body(u: Unit) -> float:
	return minf(u.r, 0.45) if u.r <= 0.5 else clampf(u.r * 0.85, 0.45, 0.85)


## How deep a body stands in what is blocked, in cells; only as much of it as must keep out of rock counts.
func in_rock(u: Unit) -> float:
	var c := body(u)
	var deep := 0.0
	for y in range(floori(u.pos.y - c), floori(u.pos.y + c) + 1):
		for x in range(floori(u.pos.x - c), floori(u.pos.x + c) + 1):
			if x < 0 or y < 0 or x >= w.size.x or y >= w.size.y or w.blocked[x + y * w.size.x] != 0:
				var d := u.pos.distance_to(u.pos.clamp(Vector2(x, y), Vector2(x + 1, y + 1)))
				deep = maxf(deep, c - d if d > 0.0 else 1.0)
	return deep


func play() -> Dictionary:
	var n := who.size()
	var at := PackedVector2Array()
	var dir := PackedVector2Array()
	var face := PackedFloat32Array()
	var way := PackedFloat32Array()
	var there := PackedFloat32Array() # when it came, for good
	var stood := PackedFloat32Array() # when it last moved
	var mark := PackedVector2Array()
	var fields := {} # goal -> Oracle distance to it
	var far := PackedFloat32Array()
	for u: Unit in who:
		at.append(u.pos)
		dir.append(Vector2.ZERO)
		face.append(u.face)
		way.append(0.0)
		there.append(INF)
		stood.append(0.0)
		mark.append(u.pos)
		far.append(INF)
	var begun := at.duplicate()
	var sums := {"jumps": 0.0, "spins": 0.0, "walk": 0.0, "back": 0.0, "stall": 0.0, "rock": 0.0, "deep": 0.0, "lap": 0.0, "laps": 0, "bend": 0.0}
	var ms := PackedFloat64Array()
	var quiet := 0
	var ticks := Defs.ticks(till if till > 0.0 else limit)
	var t := 0
	var tremble := 0.0
	var calm_from := -1
	var laid := -1
	while t < ticks or calm_from >= 0:
		t += 1
		var clock := Time.get_ticks_usec()
		w.step()
		ms.append((Time.get_ticks_usec() - clock) / 1000.0)
		if drive.is_valid():
			drive.call(t)
		if w.walls != laid: # what is blocked has changed
			laid = w.walls
			fields.clear()
			far.fill(INF)
		var busy := false
		for i in n:
			var u: Unit = who[i]
			var step := u.pos - at[i]
			var long := step.length()
			at[i] = u.pos
			if calm_from >= 0:
				tremble += long
				continue
			way[i] += long
			if u.moving or long > 0.01:
				busy = true
				stood[i] = t * World.DT
			var full := u.pace * World.DT
			if long > full * 0.3:
				sums.walk += World.DT
				var d := step / long
				if dir[i] != Vector2.ZERO:
					var bend := absf(dir[i].angle_to(d))
					sums.bend += bend
					sums.jumps += 1.0 if bend > 0.7 else 0.0
				dir[i] = d
			sums.spins += 1.0 if absf(angle_difference(face[i], u.face)) > 0.9 else 0.0
			face[i] = u.face
			if u.hidden <= 0.0 and not u.air:
				var deep := in_rock(u)
				sums.rock += World.DT if deep > 0.06 else 0.0
				sums.deep = maxf(sums.deep, deep)
			if goal.has(u.id):
				if u.pos.distance_to(goal[u.id]) <= near[u.id]:
					there[i] = minf(there[i], t * World.DT)
				else:
					there[i] = INF
				if t % 10 == (i % 10) and there[i] == INF:
					if u.pos.distance_to(mark[i]) < full * 10 * 0.2:
						sums.stall += 0.5
					mark[i] = u.pos
					if not u.air:
						if not fields.has(goal[u.id]):
							fields[goal[u.id]] = Oracle.field(w, goal[u.id])
						var d := Oracle.at(fields[goal[u.id]], w, u.pos)
						if far[i] != INF and d > far[i] + 0.1:
							sums.back += d - far[i]
						far[i] = d
		if t % 10 == 0 and calm_from < 0:
			sums.lap += overlap()[0]
			sums.laps += 1
		if till <= 0.0 and calm_from < 0:
			quiet = 0 if busy else quiet + 1
			if quiet >= 10 or t >= ticks:
				calm_from = t
		if calm_from >= 0 and t >= calm_from + 60:
			break
	# the shortest way from where each began to where it ended
	_oracle = Oracle.new(w)
	var ratio := 0.0
	var worst := 0.0
	var slow := 0.0
	var some := 0
	var lost := 0
	var last := 0.0
	var times := PackedFloat32Array()
	for i in n if not goal.is_empty() else 0:
		var u: Unit = who[i]
		if there[i] == INF:
			lost += 1
			continue
		times.append(there[i])
		last = maxf(last, stood[i])
		if n > 40 and i % 4 != 0 or begun[i].distance_to(u.pos) < 2.0:
			continue
		var short := begun[i].distance_to(u.pos) if u.air else _oracle.way(begun[i], u.pos, body(u))
		if short == INF:
			continue
		some += 1
		ratio += way[i] / short
		worst = maxf(worst, way[i] / short)
		slow += maxf(stood[i] - 0.05, 0.0) / (short / u.pace)
	times.sort()
	ms.sort()
	var out := {
		"n": n, "lost": lost, "t50": times[times.size() / 2] if not times.is_empty() else 0.0, "t95": times[int(times.size() * 0.95)] if not times.is_empty() else 0.0, "stand": last,
		"late": slow / maxi(some, 1), "way": ratio / maxi(some, 1), "way_most": worst,
		"jumps": sums.jumps / maxf(sums.walk, 0.1), "spins": sums.spins / maxf(sums.walk, 0.1), "bend": sums.bend / maxf(sums.walk, 0.1),
		"back": sums.back / n, "stall": sums.stall / n, "rock": sums.rock / (n * t * World.DT) * 100.0, "deep": sums.deep,
		"lap": sums.lap / maxi(sums.laps, 1) * 100.0, "lap_end": overlap()[0] * 100.0, "lap_most": overlap()[1] * 100.0,
		"tremble": tremble / n / 3.0, "ms": Array(ms).reduce(func(a: float, b: float) -> float: return a + b) / ms.size(), "ms_most": ms[-1],
	}
	if extra.has("still"):
		var gone := 0.0
		for i: int in extra.still.size():
			gone += extra.still[i].pos.distance_to(extra.from[i])
		extra["shoved"] = gone / extra.still.size()
		extra.erase("still")
		extra.erase("from")
	out.merge(extra)
	return out


## How deep each stands in its worst neighbour, as a share of the distance they need: [mean, worst].
func overlap() -> Array:
	var sum := 0.0
	var worst := 0.0
	var n := who.size()
	for u: Unit in who:
		if u.hidden > 0.0 or w._layer[u.slot] in [0, 3]:
			continue
		var mine := 0.0
		for o: Unit in who:
			if o.air == u.air and o != u and absf(o.pos.x - u.pos.x) < 3.0 and w._layer[o.slot] in [1, 2]:
				mine = maxf(mine, 1.0 - u.pos.distance_to(o.pos) / (u.r + o.r))
		sum += mine
		worst = maxf(worst, mine)
	return [sum / n, worst]
