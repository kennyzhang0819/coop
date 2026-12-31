extends RefCounted
## Scenes that load the sim, for tools/sim_bench.gd and tests/speed_check.gd. Only commands and spawn, so any version of the sim runs them.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const Unit := preload("res://sim/unit.gd")
const ALL: Array[String] = ["battle", "goal", "march", "economy", "idle", "waves"]
const WHAT := {
	"battle": "300 units fight without end, two armies of 150, the fallen replaced",
	"goal": "the same battle with two bases of 40 workers behind it",
	"march": "300 units from the high ground down the ramps and through the pass, in five orders",
	"economy": "two bases of 40 workers that train and build up",
	"idle": "300 units stand about on their own side, a few enemies far off",
	"waves": "a defended base, 60 enemies from the far side every 12 seconds, all with a way to look for",
}
const KINDS: Array[String] = ["archer", "wolf", "thornblade", "archer", "quillback", "howitzer", "archer", "wolf", "ironbark", "skyhawk", "thornblade", "archer", "rhino", "wolf", "quillback", "dew_lens"]
const FOES: Array[String] = ["shambler", "runner", "shambler", "slinger", "brute", "shambler", "slinger", "ghoul", "bloater", "runner"]
const MIDS := {"foundry": Vector2(90, 118), "moor": Vector2(150, 74), "mesa": Vector2(80, 118)} # where they meet on the large maps
static var mission := "trains" # the map; on others than trains the places lie as far from the middle of the fight
static var _south := -1.0 # height of the map if it is the mirrored one, else 0


## A place on `trains` as first drawn, high ground in the south; the map was mirrored since, and old versions are measured too.
static func at(x: float, y: float) -> Vector2:
	if MIDS.has(mission):
		return (MIDS[mission] + Vector2(x - 66.0, 57.0 - y)).clamp(Vector2(4, 4), Vector2(172, 156))
	if _south < 0.0:
		var m := Defs.read("res://data/maps/trains.json")
		_south = float(m.size[1]) if m.starts[0][1] < m.size[1] / 2.0 else 0.0
	return Vector2(x, _south - y if _south > 0.0 else y)


var world: World
var name := ""
var _ids := [[], []]
var _born := [0, 0]
var _rng := RandomNumberGenerator.new()


func _init(scene: String, seed_ := 1) -> void:
	name = scene
	_rng.seed = seed_
	world = World.new()
	world.begin({"mission": mission, "commanders": ["marshal", "gardener"], "seed": seed_})
	match scene:
		"battle":
			_strip()
			_fill()
		"goal":
			_base(0)
			_base(1)
			_fill()
		"march":
			for i in 300:
				_put(KINDS[i % KINDS.size()], i % 2, at(34 + i % 20 * 1.25, 70 + i / 20 * 1.25))
		"economy":
			_base(0)
			_base(1)
		"idle":
			for i in 300:
				_put(KINDS[i % KINDS.size()], i % 2, at(34 + i % 20 * 1.25, 70 + i / 20 * 1.25))
			for i in 20:
				world.spawn("shambler", 2, world.near_free(at(20 + i * 5, 26)))
		"waves":
			_base(0)
			_base(1)
			for i in 100:
				_put(KINDS[i % KINDS.size()], i % 2, at(48 + i % 10 * 1.3, 70 + i / 10 * 1.3))


func drive() -> void:
	var t: int = world.tick
	match name:
		"battle":
			if t % 20 == 0:
				_fill()
		"goal":
			if t % 20 == 0:
				_fill()
			if t % 100 == 0:
				_train()
		"march":
			if t % 200 == 20:
				var to: Vector2 = [at(66, 57), at(110, 60), at(66, 30), at(20, 30), at(60, 92)][t / 200 % 5]
				if MIDS.has(mission):
					var q: Array = (world.map.enemy.halls + world.map.objectives)[t / 200 % 5]
					to = Vector2(q[0], q[1])
				for owner in 2:
					order(owner, to, "amove" if t / 200 % 2 == 0 else "move")
		"economy":
			if t % 100 == 0:
				_train()
		"waves":
			if t % 240 == 10:
				var ids: Array = []
				for i in 60:
					ids.append(world.spawn(FOES[i % FOES.size()], 2, world.near_free(_far() + Vector2(i % 10 * 1.2, i / 10 * 1.2))).id)
				world.command(2, {"c": "order", "units": ids, "o": {"t": "amove", "p": Vector2(world.map.starts[t / 240 % 2][0], world.map.starts[t / 240 % 2][1])}})


func _far() -> Vector2:
	return Vector2(world.map.enemy.halls[0][0], world.map.enemy.halls[0][1]) + Vector2(-6, 5) if MIDS.has(mission) else at(96, 24)


func order(owner: int, to: Vector2, how: String) -> void:
	var ids: Array = []
	for u: Unit in world.units:
		if u.owner == owner and not u.structure and not u.d.has("worker"):
			ids.append(u.id)
	world.command(owner, {"c": "order", "units": ids, "o": {"t": how, "p": to}})


func _put(kind: String, owner: int, p: Vector2) -> Unit:
	return world.spawn(kind, owner, p if Defs.UNITS[kind].air else world.near_free(p))


## Takes the starting workers away.
func _strip() -> void:
	for u: Unit in world.units:
		if u.d.has("worker"):
			u.hp = 0.0
			u.tag = "dead"


func _base(owner: int) -> void:
	var p: RefCounted = world.players[owner]
	p.ore = 100000.0
	p.gas = 100000.0
	var hall: Unit = world.nearest_hall(Vector2(world.map.starts[owner][0], world.map.starts[owner][1]), owner)
	for i in 28:
		var w := _put(p.c.worker, owner, hall.pos + Vector2.from_angle(i * 0.224) * (hall.r + 1.5))
		w.orders = [{"t": "gather", "u": world.nearest_ore(w.pos, owner).id, "s": 0}]
	var kinds: Array = {"marshal": ["cellar", "cellar", "cellar", "archer_range", "motor_pool", "guard_tower"], "gardener": ["glass_bud", "loom", "ring_dock", "pitcher_pit", "loom", "pitcher_pit"]}[p.commander]
	for k: String in kinds:
		if not Defs.UNITS.has(k):
			continue
		for i in range(20, 600):
			var c := (hall.pos + Vector2.from_angle(i * 2.4) * (5.0 + i * 0.02)).floor()
			if world.place_error(owner, k, c, false) in ["", "Must stand in a field"]:
				world.spawn(k, owner, c)
				break
	world.recount()


func _train() -> void:
	for u: Unit in world.units:
		if u.structure and u.owner < 2 and u.queue.is_empty() and not u.d.makes.is_empty():
			world.command(u.owner, {"c": "train", "b": [u.id], "k": u.d.makes[0]})


## Brings both armies up to strength and sends them at each other.
func _fill() -> void:
	for side in 2:
		_ids[side] = _ids[side].filter(func(id: int) -> bool: return world.unit(id) != null and world.unit(id).hp > 0.0)
		while _ids[side].size() < 150:
			var i: int = _born[side]
			_born[side] += 1
			var spot := at(66, 57) + Vector2((-1 if side == 0 else 1) * (11.0 + i / 14 % 4 * 1.5), (i % 14 - 6.5) * 1.3)
			_ids[side].append(_put(KINDS[i % KINDS.size()], side * 2, spot).id)
		var idle: Array = _ids[side].filter(func(id: int) -> bool: return world.unit(id).orders.is_empty())
		if not idle.is_empty():
			world.command(side * 2, {"c": "order", "units": idle, "o": {"t": "amove", "p": at(66, 57)}})
