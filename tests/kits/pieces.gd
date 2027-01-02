extends "res://tests/kits/bench.gd"
## The base kit of the three factions, and each piece that changes it, alone and on a faction it was not made for. data/kits.json

const FOLK := {"humans": ["citadel", "archer_range", "archer"], "beasts": ["great_den", "great_den", "snapper"],
	"plants": ["bloomwood", "bower", "thornblade"]}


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
		var b := settle(q[1], Vector2(8, 0))
		var goal := MID + Vector2(8, 14)
		w.command(0, {"c": "rally", "b": [b.id], "p": goal, "u": 0})
		eq(train(b, q[2], 9), "", "a house trains troops")
		eq(b.queue.size(), 5, "five places")
		run(1)
		eq(b.queue.filter(func(x: Dictionary) -> bool: return x.t > 0.0).size(), 1, "one at a time")
		eq(w.command(0, {"c": "warp", "k": q[2], "p": MID + Vector2(0, 2)}), "Cannot train that", "nothing grows where one points")
		var born := Vector2.INF
		for i in 60:
			run(1)
			if not all(q[2]).is_empty():
				born = all(q[2])[0].pos
				break
		ok(born.distance_to(b.pos) < 4.5, "it comes out of its house")
		run(12)
		ok(all(q[2])[0].pos.distance_to(goal) < 3.0, "and walks to the rally point")
		eq(count("pod") + count("grow"), 0, "no pods, no growing")
		eq(b.larvae, 0, "no larvae")


func t_larvae() -> void:
	for race: String in FOLK:
		lay(race, ["larvae"])
		rich()
		var b := settle(FOLK[race][1])
		eq(train(b, FOLK[race][2]), "No larvae", race + ": each needs a larva")
		run(16)
		eq(b.larvae, 3, "one in 5 s, three at most")
		eq(train(b, FOLK[race][2], 5), "", "all of them")
		run(1)
		eq(b.queue.filter(func(x: Dictionary) -> bool: return x.t > 0.0).size(), 3, "grow side by side")
		w.command(0, {"c": "cancel", "b": b.id, "i": -1})
		ok(b.larvae >= 1, "called off, the larva is back")
		run(45)
		ok(all(FOLK[race][2]).size() >= 2, "and hatch")


func t_warp_in() -> void:
	for race: String in FOLK:
		lay(race, ["warp_in"])
		rich()
		var b := settle(FOLK[race][1])
		var k: String = FOLK[race][2]
		eq(train(b, k), "Pick a place in a field", race + ": nothing is queued")
		eq(w.command(0, {"c": "warp", "k": k, "p": MID + Vector2(20, 0)}), "Must be in a field", "not just anywhere")
		eq(w.command(0, {"c": "warp", "k": k, "p": MID + Vector2(5, 0)}), "", "beside the house")
		ok("is ready" in w.command(0, {"c": "warp", "k": k, "p": MID + Vector2(5, 2)}), "then it rests")
		run(5)
		ok(all(k).size() == 1 and not all(k)[0].buff("egg"), "it stands there")


func t_drop_pods() -> void:
	for race: String in FOLK:
		lay(race, ["drop_pods"])
		rich()
		var b := settle(FOLK[race][1])
		var goal := MID + Vector2(20, 12)
		w.command(0, {"c": "rally", "b": [b.id], "p": goal, "u": 0})
		train(b, FOLK[race][2])
		for i in 60:
			run(1)
			if count("pod") > 0:
				break
		ok(all(FOLK[race][2])[0].pos.distance_to(goal) < 2.0, race + ": it lands at the rally point")


func t_double_shift() -> void:
	for race: String in FOLK:
		lay(race, ["double_shift"])
		rich()
		var b := settle(FOLK[race][1])
		train(b, FOLK[race][2], 4)
		run(1)
		eq(b.queue.filter(func(x: Dictionary) -> bool: return x.t > 0.0).size(), 2, race + ": two at a time")


func t_who_has_what() -> void:
	for q: Array in [["marshal", ["double_shift", "drop_pods"]], ["shepherd", ["larvae"]], ["gardener", ["warp_in"]]]:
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
		var b := settle(FOLK[race][1])
		eq(w.command(0, {"c": "warp", "k": FOLK[race][2], "p": MID + Vector2(5, 0)}), "", race + ": growing goes before larvae")
		run(20)
		eq(all(FOLK[race][2]).size(), 1, "and it stands there")
		ok(b.larvae == 0, "without them")
