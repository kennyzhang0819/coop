extends RefCounted
## The land of the Last Stand under a swarm, for measuring: three roads, 80 allies who hold walls and gates and fall back, a hero who
## never rests, enemies kept at `many`; gates and walls break by themselves. tools/stand_bench.gd -- land=1 plays it.

const World := preload("res://sim/world.gd")
const Unit := preload("res://sim/unit.gd")
const Stand := preload("res://tools/stand_scene.gd")
const MOUTHS: Array[Vector2] = [Vector2(72, 9), Vector2(8, 54), Vector2(119, 88)]
const SIDES: Array[String] = ["north", "west", "east"]

var w: World
var hero: Unit
var foes: Array[Unit] = []
var many := 350
var told := ""
var _born := 0
var _r := RandomNumberGenerator.new()


func _init(seed_ := 1, many_ := 350, allies := 80) -> void:
	many = many_
	_r.seed = seed_
	w = World.new()
	w.begin({"mission": "last_gate", "commanders": ["marshal"], "seed": seed_})
	for p: RefCounted in w.players:
		p.hero_back = 1 << 40
	for g: Unit in w.fort.pieces: # the gates hold for a while, and then go one after the other
		if g.d.has("way"):
			g.hp_max = 2500.0 + 2500.0 * SIDES.find(w.fort.side_of(g))
			g.hp = g.hp_max
	for side in SIDES:
		w.fort.garrison.muster(w, "archer", allies / 5, side)
		w.fort.garrison.muster(w, "thornblade", allies * 2 / 15, side)
	hero = w.spawn("pack_alpha", 0, Vector2(64, 80))
	hero.hp_max = 1e6
	hero.hp = 1e6
	w.step()


## Before each step.
func drive() -> void:
	var t := w.tick
	told = ""
	for e: Dictionary in w.events:
		if e.e in ["breach", "side_lost", "ring_lost"]:
			told += " %s %s" % [e.e, e.get("side", "")]
	foes = foes.filter(func(u: Unit) -> bool: return u.hp > 0.0)
	if t % 10 == 0 and foes.size() < many:
		for g in 3:
			var ids: Array = []
			for i in mini((many - foes.size() + 2) / 3, 8 if t > 200 else 24):
				var at := MOUTHS[g] + Vector2(_r.randf_range(-5, 5), _r.randf_range(-5, 5))
				var u := w.spawn(Stand.SWARM[_born % Stand.SWARM.size()], 2, w.near_free(at.clamp(Vector2(3, 3), Vector2(125, 125))))
				_born += 1
				foes.append(u)
				ids.append(u.id)
			if not ids.is_empty():
				w.command(2, {"c": "order", "units": ids, "o": {"t": "amove", "p": Vector2(64, 80)}})
				told += " %d come" % ids.size()
	if t % 90 == 45:
		var n := 0
		for u in w.near(hero.pos, 5.0, 1):
			if not u.structure:
				w.hurt(u, 5000.0, hero)
				n += 1
		told += " %d die" % n
	if t % 12 == 0:
		var to: Vector2 = [Vector2(64, 46), Vector2(37, 74), Vector2(91, 74)][t / 300 % 3] + Vector2(_r.randf_range(-6, 6), _r.randf_range(-6, 6))
		w.command(0, {"c": "order", "units": [hero.id], "o": {"t": "amove" if t % 36 == 0 else "move", "p": to}})
