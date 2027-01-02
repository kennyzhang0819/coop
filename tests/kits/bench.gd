extends RefCounted
## What the tests of tests/kits/ stand on: a flat empty field 64 wide, all of it seen, and helpers.
## Every function whose name begins with t_ is a test and gets a field of its own.

const World := preload("res://sim/world.gd")
const Unit := preload("res://sim/unit.gd")
const Defs := preload("res://sim/defs.gd")
const MID := Vector2(32, 32)

var w: World
var kit: Array = [] # pieces of data/kits.json the next field gives to player 0 on top of his own
var said: Array = [] # what went wrong
var checks := 0
var heard: Array = [] # all events since the field was laid


func field(first := "marshal", second := "gardener", difficulty := "hard", nodes: Variant = []) -> void:
	var rows: Array = []
	for y in 64:
		rows.append("1".repeat(64))
	w = World.new()
	w.begin({"map": {"size": [64, 64], "rows": rows, "ore": [], "vents": [], "starts": [], "bare": true}, "commanders": [first, second], "difficulty": difficulty, "seed": 3, "mission": "", "nodes": nodes, "kit": kit, "ore": 150, "oil": 0})
	w.zones.append({"k": "eye", "pos": MID, "r": 0.0, "until": 1 << 40, "from": 0, "team": 0, "owner": 0, "src": 0, "sight": 46.0})
	for p: RefCounted in w.players:
		p.hero_back = 1 << 40
	w.spawn("cellar", 0, Vector2(3, 3)) # who has no house has lost
	w.spawn("cellar", 1, Vector2(61, 3))
	heard.clear()
	run(0.5)


func ok(yes: bool, what: String) -> void:
	checks += 1
	if not yes:
		said.append(what)


func eq(a: Variant, b: Variant, what: String, slack := 0.01) -> void:
	checks += 1
	if (absf(float(a) - float(b)) > slack) if (a is float or a is int) and (b is float or b is int) else a != b:
		said.append("%s: %s, not %s" % [what, a, b])


func run(seconds: float) -> void:
	for u in w.units: # tests change what a unit's data say
		w._facts(u)
	for i in roundi(seconds * 20.0):
		w.step()
		heard.append_array(w.events)


func count(e: String) -> int:
	return heard.filter(func(x: Dictionary) -> bool: return x.e == e).size()


func all(kind: String) -> Array:
	return w.units.filter(func(u: Unit) -> bool: return u.kind == kind and u.hp > 0.0)


func mine(kind: String, x := 0.0, y := 0.0, owner := 0) -> Unit:
	var u := w.spawn(kind, owner, MID + Vector2(x, y))
	u.energy = u.energy_max
	return u


## An enemy; `calm` ones stand still, do not shoot and do not heal.
func foe(kind: String, x := 0.0, y := 0.0, calm := true) -> Unit:
	var u := mine(kind, x, y, 2)
	if calm:
		calm_down(u)
	return u


func calm_down(u: Unit) -> void:
	u.d = u.d.duplicate()
	u.d["w"] = []
	u.d["armed"] = false
	u.d["speed"] = 0.0
	u.d["regen"] = 0.0
	u.d.erase("mend")
	u.d.erase("barrier")


func give(up: String, owner := 0, level := 1) -> void:
	w.players[owner].ups[up] = level


func rich(owner := 0) -> void:
	w.players[owner].ore = 5000.0
	w.players[owner].gas = 5000.0
	w.recount()


func tell(u: Unit, o: Dictionary, queued := false) -> String:
	return w.command(u.owner, {"c": "order", "units": [u.id], "o": o, "q": queued})


func tell_all(us: Array, o: Dictionary, queued := false) -> String:
	return w.command(us[0].owner, {"c": "order", "units": us.map(func(u: Unit) -> int: return u.id), "o": o, "q": queued})


## The same body without a weapon.
func still(u: Unit) -> Unit:
	u.d = u.d.duplicate()
	u.d["armed"] = false
	return u


## Casts at a unit, a place, or nothing.
func cast(u: Unit, a: String, at: Variant = null, queued := false) -> String:
	var o := {"t": "cast", "a": a}
	if at is Vector2:
		o["p"] = at
	elif at != null:
		o["u"] = at.id
	return tell(u, o, queued)
