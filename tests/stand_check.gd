extends SceneTree
## godot --headless --path . -s tests/stand_check.gd -- part=rules | part=idle
## Last Stand (docs/stand.md): a fortress that stands, enemies who come by the roads, elites and their traits, what is told when a gate
## breaks; with nobody who plays it falls in the time it should.

const World := preload("res://sim/world.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func game(more := {}) -> World:
	var w := World.new()
	w.begin({"game": "stand", "commanders": [], "seed": 1, "difficulty": "normal"}.merged(more, true))
	return w


func run(w: World, seconds: float) -> Array:
	var heard: Array = []
	for i in int(seconds * 20):
		w.step()
		heard.append_array(w.events)
	return heard


func of(heard: Array, e: String) -> Array:
	return heard.filter(func(q: Dictionary) -> bool: return q.e == e)


func _init() -> void:
	await process_frame
	if "part=idle" in OS.get_cmdline_user_args():
		idle()
	else:
		rules()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func rules() -> void:
	var w := game({"with": {"elites": {"first": 9999, "every": [40, 16], "packs": 9999}}})
	var m: RefCounted = w.mission
	var allies := w.units.filter(func(u: RefCounted) -> bool: return u.owner == 1 and not u.structure)
	ok(allies.size() >= 60, "%d allied units in the fortress" % allies.size())
	ok(m.defences(w).map(func(q: Dictionary) -> String: return q.id) == ["north", "west", "east", "keep"] and m.defences(w).all(func(q: Dictionary) -> bool: return q.life == 1.0 and q.state == "whole"), "three gates and the keep, whole")
	ok(m.clock(w).marks.filter(func(q: Dictionary) -> bool: return q.kind == "boss").size() == 5 and m.clock(w).end == 1200.0, "five bosses on the line")
	run(w, 12)
	var them := w.units.filter(func(u: RefCounted) -> bool: return u.owner == 2)
	ok(them.size() >= 10 and them.all(func(u: RefCounted) -> bool: return not u.orders.is_empty() or u.tgt != 0), "%d enemies after twelve seconds, all on their way" % them.size())
	# traits
	var p: Vector2 = m._gate_in(w, "north")
	var made := {}
	for t: String in ["armored", "swift", "exploding", "healer", "shielded", "caller"]:
		var u: RefCounted = w.spawn("shambler", 2, w.near_free(p))
		m.elites.add(w, u, t)
		made[t] = u
	var plain: RefCounted = w.spawn("shambler", 2, w.near_free(p))
	run(w, 0.3)
	ok(made.swift.m_speed > 1.5 and made.armored.m_armor >= 5.0 and made.shielded.shield > 100.0 and made.healer.hp_max > plain.hp_max * 3.0, "swift, armored, shielded, and larger than the others")
	plain.hp = 10.0
	plain.pos = made.healer.pos + Vector2(1, 0)
	run(w, 2)
	ok(plain.hp > 20.0, "a healer heals who is beside it")
	w.kill(made.exploding, null)
	ok(w.zones.any(func(z: Dictionary) -> bool: return z.k == "doom"), "an exploding one marks its circle first")
	# a gate
	m.gate(w, "west").hp *= 0.4
	var heard := run(w, 1.1)
	ok(of(heard, "cracks").size() == 1 and m.defences(w)[1].state == "cracked", "a gate cracks")
	w.kill(m.gate(w, "west"), null)
	heard = run(w, 1.1)
	ok(of(heard, "breaks").size() == 1 and m.defences(w)[1].ring == 2 and m.defences(w)[1].life == 1.0, "a gate breaks, and its bar is the inner one's")
	# the first boss bursts at the gate
	var boss: RefCounted = m._come(w, "swollen_one", "north")
	boss.tag = "boss"
	m.bosses.add(w, boss)["goal"] = "gate"
	m._way[boss.id] = "north"
	boss.pos = w.near_free(m.gate_at(w, "north", 1) + Vector2(0, -3.4))
	run(w, 4)
	ok(m.gate(w, "north") == null or m.sides.north.ring == 2, "the Swollen One bursts at a gate, and it breaks")
	ok(m.stats.bosses == 0, "and that is no boss killed")
	# relief
	var before: int = m.allies.size()
	m._relief(w)
	ok(m.allies.size() == before + 15, "allies come after a boss")
	w.kill(w.unit(m.keep), null)
	ok(w.state == "lost" and m.score.has("stood"), "without the keep it is lost")
	w = game({"commanders": ["regard"]})
	ok(w.units.filter(func(u: RefCounted) -> bool: return u.id == w.players[0].hero).size() == 1 and w.units.filter(func(u: RefCounted) -> bool: return u.kind == "regard").size() == 1, "one hero")
	# what is meant for the hero
	m = w.mission
	var me: RefCounted = m.it(w)
	var most := 0
	for i in 24:
		run(w, 1)
		most = maxi(most, w.near(me.pos, 20.0, 1).size())
	ok(most >= 5, "he is never alone for long: they come out of the ground")
	for u: RefCounted in w.near(me.pos, 60.0, 1):
		w.kill(u, null)
	run(w, 0.1)
	var big: RefCounted = w.spawn("bellbreaker", 2, w.near_free(me.pos + Vector2(9, 3)))
	big.tag = "boss"
	m.bosses.add(w, big)["goal"] = "keep"
	m._way[big.id] = "north"
	run(w, 0.5)
	var red: Array = w.zones.filter(func(z: Dictionary) -> bool: return z.k == "doom" and z.pos.distance_to(me.pos) < 1.0)
	ok(red.size() == 1 and red[0].until - w.tick > 20, "a boss marks where he stands, and there is time to walk out")
	var elite: RefCounted = w.spawn("runner", 2, w.near_free(me.pos + Vector2(-12, 4)))
	m.elites.add(w, elite, "swift")
	run(w, 1.1)
	ok(not elite.orders.is_empty() and elite.orders[0].get("u", 0) == me.id, "a swift elite comes for him")
	var shambler: RefCounted = w.spawn("shambler", 2, w.near_free(me.pos + Vector2(20, 0)))
	var had: float = me.hp
	w.strike(shambler, shambler.d.w[0], me)
	ok(had - me.hp >= me.hp_max * m.bite * float(shambler.d.w[0].d) * 0.8, "each bite takes its share: %.1f of %d" % [had - me.hp, me.hp_max])


func idle() -> void:
	var w := game()
	while w.state == "playing" and w.tick < 1260 * 20:
		w.step()
	var m: RefCounted = w.mission
	var when := {}
	for q: Array in m.told:
		when[q[1]] = q[0]
	print("      ", when)
	ok(w.state == "lost", "with nobody who plays the keep falls")
	var first: int = m.told[0][0]
	ok(first >= 285 and first <= 480, "the first gate breaks at %d:%02d" % [first / 60, first % 60])
	ok(when.get("the outer ring", 0) >= 570 and when.get("the outer ring", 0) <= 840, "the outer ring is lost at minute 10 to 14, by the seed")
	ok(when.get("the keep", 0) >= 900 and when.get("the keep", 0) <= 1200, "the keep at 15 to 20")
	ok(m.stats.most >= 200, "%d enemies at the height" % m.stats.most)
