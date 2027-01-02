extends "res://tests/kits/bench.gd"
## The base kit of the three factions, and each piece that changes it, alone and on a faction it was not made for. data/kits.json

const FOLK := {"humans": ["citadel", "mechanic", "archer_range", "archer", "oil_pump"], "beasts": ["great_den", "ore_beetle", "great_den", "snapper", "bile_pump"],
	"plants": ["bloomwood", "root_mole", "bower", "thornblade", "sap_tap"]}


func lay(race: String, more: Array) -> void:
	kit = more
	field(race)
	kit = []


func settle(kind: String, at := Vector2.ZERO) -> Unit:
	var b := w.spawn(kind, 0, MID + at)
	b.born = -2000
	w.recount()
	return b


func train(b: Unit, k: String, n := 1) -> String:
	return w.command(0, {"c": "train", "b": [b.id], "k": k, "n": n})


func t_base_kit() -> void:
	for race: String in FOLK:
		field(race)
		rich()
		var q: Array = FOLK[race]
		ok(w.players[0].kit.is_empty() and w.players[0].c.powers.is_empty() and w.players[0].c.race == race, race + ": no commander, no powers")
		var hall := settle(q[0], Vector2(-8, 0))
		eq(train(hall, q[1], 2), "", "the hall trains workers")
		eq(hall.queue.size(), 2, "from a queue")
		run(13)
		eq(all(q[1]).size(), 1, "one after the other")
		run(13)
		var b := settle(q[2], Vector2(8, 0))
		var goal := MID + Vector2(8, 14)
		w.command(0, {"c": "rally", "b": [b.id], "p": goal, "u": 0})
		eq(train(b, q[3], 9), "", "a house trains troops")
		eq(b.queue.size(), 5, "five places")
		run(1)
		eq(b.queue.filter(func(x: Dictionary) -> bool: return x.t > 0.0).size(), 1, "one at a time")
		eq(w.command(0, {"c": "warp", "k": q[3], "p": MID + Vector2(0, 2)}), "Cannot train that", "nothing grows where one points")
		var born := Vector2.INF
		for i in 60:
			run(1)
			if not all(q[3]).is_empty():
				born = all(q[3])[0].pos
				break
		ok(born.distance_to(b.pos) < 4.5, "it comes out of its house")
		run(12)
		ok(all(q[3])[0].pos.distance_to(goal) < 3.0, "and walks to the rally point")
		eq(count("pod") + count("grow"), 0, "no pods, no growing")
		eq(b.larvae + hall.larvae, 0, "no larvae")


func pump_of(race: String, more: Array) -> Unit:
	lay(race, more)
	settle(FOLK[race][0], Vector2(0, 8))
	w.spawn("vent", 3, MID + Vector2(0.5, 0.5))
	var b := w.raise(0, FOLK[race][4], MID + Vector2(0.5, 0.5))
	b.built = 1.0
	return b


func t_auto_pumps() -> void:
	for race: String in FOLK:
		var b := pump_of(race, [])
		run(20)
		eq(w.players[0].gas, 0.0, race + ": a pump needs workers")
		eq(w.hands(b), [0, 3], "three of them")
		b = pump_of(race, ["auto_pumps"])
		run(40)
		eq(w.players[0].gas, 60.0, race + ": this one works by itself", 4.1)
		eq(b.left, 2250 - int(w.players[0].gas), "out of its vent")
		eq(w.hands(b), [], "it asks for nobody")
		var m := mine(FOLK[race][1], 4, 4)
		eq(w.command(0, {"c": "order", "units": [m.id], "o": {"t": "gather", "u": b.id}}), "It runs by itself", "and takes nobody")
		b.left = 6
		var had: float = w.players[0].gas
		run(10)
		eq(w.players[0].gas - had, 6.0, "to the last drop")
		eq(count("dry"), 1, "then it is dry")


func t_larvae() -> void:
	for race: String in FOLK:
		lay(race, ["larvae"])
		rich()
		var b := settle(FOLK[race][2])
		eq(train(b, FOLK[race][3]), "No larvae", race + ": each needs a larva")
		run(16)
		eq(b.larvae, 3, "one in 5 s, three at most")
		eq(train(b, FOLK[race][3], 5), "", "all of them")
		run(1)
		eq(b.queue.filter(func(x: Dictionary) -> bool: return x.t > 0.0).size(), 3, "grow side by side")
		w.command(0, {"c": "cancel", "b": b.id, "i": -1})
		ok(b.larvae >= 1, "called off, the larva is back")
		run(45)
		ok(all(FOLK[race][3]).size() >= 2, "and hatch")
		var hall: Unit = b if FOLK[race][0] == FOLK[race][2] else settle(FOLK[race][0], Vector2(12, 0))
		run(6)
		eq(train(hall, FOLK[race][1]), "", "workers as well")


func t_warp_in() -> void:
	for race: String in FOLK:
		lay(race, ["warp_in"])
		rich()
		var b := settle(FOLK[race][2])
		var k: String = FOLK[race][3]
		eq(train(b, k), "Pick a place in a field", race + ": nothing is queued")
		eq(w.command(0, {"c": "warp", "k": k, "p": MID + Vector2(20, 0)}), "Must be in a field", "not just anywhere")
		eq(w.command(0, {"c": "warp", "k": k, "p": MID + Vector2(5, 0)}), "", "beside the house")
		ok("is ready" in w.command(0, {"c": "warp", "k": k, "p": MID + Vector2(5, 2)}), "then it rests")
		run(5)
		ok(all(k).size() == 1 and not all(k)[0].buff("egg"), "it stands there")
		var hall: Unit = b if FOLK[race][0] == FOLK[race][2] else settle(FOLK[race][0], Vector2(14, 0))
		eq(w.command(0, {"c": "warp", "k": FOLK[race][1], "p": MID + Vector2(5, 3)}), "Cannot train that", "workers do not grow anywhere")
		eq(train(hall, FOLK[race][1]), "", "they come out of the hall")
		run(13)
		eq(all(FOLK[race][1]).size(), 1, "as ever")


func t_drop_pods() -> void:
	for race: String in FOLK:
		lay(race, ["drop_pods"])
		rich()
		var b := settle(FOLK[race][2])
		var goal := MID + Vector2(20, 12)
		w.command(0, {"c": "rally", "b": [b.id], "p": goal, "u": 0})
		train(b, FOLK[race][3])
		for i in 60:
			run(1)
			if count("pod") > 0:
				break
		ok(all(FOLK[race][3])[0].pos.distance_to(goal) < 2.0, race + ": it lands at the rally point")
		var hall: Unit = b if FOLK[race][0] == FOLK[race][2] else settle(FOLK[race][0], Vector2(-12, 0))
		w.command(0, {"c": "rally", "b": [hall.id], "p": goal, "u": 0})
		train(hall, FOLK[race][1])
		run(13)
		ok(all(FOLK[race][1])[0].pos.distance_to(hall.pos) < 9.5, "a worker walks: %s" % (all(FOLK[race][1])[0].pos - hall.pos))


func t_double_shift() -> void:
	for race: String in FOLK:
		lay(race, ["double_shift"])
		rich()
		var b := settle(FOLK[race][2])
		train(b, FOLK[race][3], 4)
		run(1)
		eq(b.queue.filter(func(x: Dictionary) -> bool: return x.t > 0.0).size(), 2, race + ": two at a time")


func t_who_has_what() -> void:
	for q: Array in [["marshal", ["auto_pumps", "double_shift", "drop_pods"]], ["shepherd", ["larvae"]], ["gardener", ["warp_in"]]]:
		field(q[0])
		var has: Array = w.players[0].kit.keys()
		has.sort()
		eq(has, q[1], q[0])
	for k: String in Defs.KITS:
		ok(FileAccess.file_exists("res://art/hud/icons/%s.webp" % Defs.KITS[k].icon) and Defs.KITS[k].text != "", k + " has words and a picture")


## All pieces at once on everybody: odd, but nothing breaks.
func t_all_at_once() -> void:
	for race: String in FOLK:
		lay(race, Defs.KITS.keys())
		rich()
		var b := settle(FOLK[race][2])
		eq(w.command(0, {"c": "warp", "k": FOLK[race][3], "p": MID + Vector2(5, 0)}), "", race + ": growing goes before larvae")
		run(20)
		eq(all(FOLK[race][3]).size(), 1, "and it stands there")
		ok(b.larvae == 0, "without them")
