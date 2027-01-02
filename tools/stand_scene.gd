extends RefCounted
## A fortress under a swarm, for measuring: 350 enemies kept up, 80 allies, a hero, three gates that break one after the other, and a
## blow that kills dozens at once. Stands on its own, so that it does not wait for the mode itself. tools/stand_bench.gd plays it.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const Unit := preload("res://sim/unit.gd")
const MID := Vector2(64, 68)
const SWARM: Array[String] = ["shambler", "shambler", "runner", "shambler", "shambler", "slinger", "shambler", "runner", "shambler", "bloater", "shambler", "brute"]
const ALLIES: Array[String] = ["archer", "archer", "thornblade", "archer", "howitzer", "archer", "sapper", "glaive_fern"]
const OUT := 22 # from the middle to the wall
const DOORS: Array[Vector2] = [Vector2(0, -1), Vector2(-1, 0), Vector2(1, 0)] # north, west, east
const BREAKS: Array[int] = [500, 900, 1300] # the tick each gate falls at the latest

var w: World
var hero: Unit
var foes: Array[Unit] = []
var allies: Array[Unit] = []
var gates: Array = [[], [], []]
var many := 350
var full := false # so many stand there from the start, or they come on the roads
var told := "" # what happened in this tick, for who measures
var _born := 0
var _r := RandomNumberGenerator.new()


func _init(seed_ := 1, many_ := 350, allies_ := 80) -> void:
	many = many_
	_r.seed = seed_
	var rows: Array = []
	for y in 128:
		var row := ""
		for x in 128:
			var edge := x < 2 or y < 2 or x > 125 or y > 125
			var d := Vector2(x + 0.5, y + 0.5) - MID
			var ring := maxf(absf(d.x), absf(d.y))
			var door := minf(absf(d.x), absf(d.y)) < 3.0 and not (d.y > OUT - 2)
			var rocks := Vector2(fposmod(x * 1.0, 29.0) - 14.0, fposmod(y * 1.0, 31.0) - 15.0).length() < 2.6 and ring > OUT + 7
			row += "0" if edge or rocks or (ring >= OUT and ring < OUT + 2 and not door) else "1"
		rows.append(row)
	w = World.new()
	w.begin({"map": {"size": [128, 128], "rows": rows, "ore": [], "vents": [], "starts": [], "bare": true}, "commanders": ["marshal", "shepherd"], "difficulty": "normal", "seed": seed_, "mission": ""})
	for p: RefCounted in w.players:
		p.hero_back = 1 << 40
	Defs.UNITS.cellar["breach"] = 8.0
	var keep := w.spawn("citadel", 1, MID + Vector2(0.5, 0.5))
	keep.hp_max = 1e6
	keep.hp = 1e6
	for g in DOORS.size():
		for side: int in [-2, 0, 2]:
			var at: Vector2 = MID + DOORS[g] * (OUT + 1.0) + DOORS[g].orthogonal() * side
			var b := w.spawn("cellar", 1, at)
			b.hp_max = 1e6
			b.hp = 1e6
			gates[g].append(b)
	Defs.UNITS.cellar.erase("breach")
	for i in allies_:
		var g := i % 3
		var n := i / 3
		var at := MID + DOORS[g] * (OUT - 3.0 - n / 9 * 1.6) + DOORS[g].orthogonal() * (n % 9 - 4) * 1.5
		var u := w.spawn(ALLIES[i / 3 % ALLIES.size()], 1, w.near_free(at))
		u.hp_max *= 6.0
		u.hp = u.hp_max
		allies.append(u)
	hero = w.spawn("pack_alpha", 0, MID + Vector2(0, -12))
	hero.hp_max = 1e6
	hero.hp = 1e6
	w.step()


func road(g: int) -> Vector2:
	return (MID + DOORS[g] * 52.0 + DOORS[g].orthogonal() * _r.randf_range(-9, 9) + DOORS[g] * _r.randf_range(-6, 4)).clamp(Vector2(4, 4), Vector2(123, 123))


## Before each step.
func drive() -> void:
	var t := w.tick
	told = ""
	foes = foes.filter(func(u: Unit) -> bool: return u.hp > 0.0)
	if t % 10 == 0 and foes.size() < many: # a pack at a time, on one of the roads
		var ids: Array = []
		for i in mini(many - foes.size(), 24 if t > 200 else 60):
			var g: int = (t / 10 + i / 12) % 3
			var u := w.spawn(SWARM[_born % SWARM.size()], 2, w.near_free(road(g)))
			_born += 1
			foes.append(u)
			ids.append(u.id)
		w.command(2, {"c": "order", "units": ids, "o": {"t": "amove", "p": MID + Vector2(0, -4)}})
		told += " %d come" % ids.size()
	for g in 3:
		if t == BREAKS[g]:
			for b: Unit in gates[g]:
				w.kill(b, null)
			told += " gate %d breaks" % g
	if t % 90 == 45: # a skill that kills by the dozen, where most of them stand
		var at := MID + DOORS[t / 90 % 3] * (OUT + 4.0)
		var n := 0
		for u in w.near(at, 5.0, 1):
			w.hurt(u, 5000.0, hero)
			n += 1
		told += " %d die" % n
	if t % 12 == 0: # the player clicks a lot
		var g: int = t / 240 % 3
		var to := MID + DOORS[g] * (OUT - 6.0 if t < BREAKS[g] else OUT + 6.0) + Vector2(_r.randf_range(-5, 5), _r.randf_range(-5, 5))
		w.command(0, {"c": "order", "units": [hero.id], "o": {"t": "amove" if t % 36 == 0 else "move", "p": to}})
