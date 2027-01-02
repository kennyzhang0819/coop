extends SceneTree
## godot --headless --path . -s tests/nodes_check.gd [-- me=shepherd]: each commander as at level 1, with two trees of sixteen points laid
## at random, full of mastery, and with all nodes, through 100 s of one fight, with every power as it is ready and everybody who falls made good by foes without end: no script error, nothing that
## grows for ever, no number out of bounds, and the same game twice.

const Bench := preload("res://tests/kits/bench.gd")
const SECONDS := 100
const MID := Bench.MID
const FOES: Array[String] = ["shambler", "shambler", "runner", "slinger", "brute", "ghoul"]
var bad := 0


func _init() -> void:
	var t := Bench.new()
	t.Defs.load_all()
	var want := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("me="):
			want = a.substr(3)
	for me: String in t.Defs.COMMANDERS:
		if want != "" and me != want:
			continue
		var sets := {"level 1": {}, "a tree": _grown(t.Defs, me, 1), "another": _grown(t.Defs, me, 2), "all": "all"}
		for name: String in sets:
			var first := _fight(me, name, sets[name])
			if name == "all":
				ok(first == _fight(me, name, sets[name]), me + ", all: the same game twice")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad else 0)


## Sixteen points laid beside one another, and ninety of mastery.
func _grown(d: GDScript, me: String, seed_: int) -> Dictionary:
	var luck := RandomNumberGenerator.new()
	luck.seed = seed_
	var out := {}
	var has: Array = d.NODES.keys().filter(func(k: String) -> bool: return d.NODES[k].of == me and (d.NODES[k].kind == "centre" or d.NODES[k].has("given")))
	var left := 16
	var more := 90
	while true:
		var next: Array = d.NODES.keys().filter(func(k: String) -> bool:
			return not k in has and d.near_of(k).any(func(o: String) -> bool: return o in has) and (more >= 30 if d.NODES[k].kind == "mastery" else left >= int(d.NODES[k].cost)))
		if next.is_empty():
			return out
		var k: String = next[luck.randi() % next.size()]
		out[k] = int(d.NODES[k].max)
		has.append(k)
		if d.NODES[k].kind == "mastery":
			more -= 30
		else:
			left -= int(d.NODES[k].cost)
	return out


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += int(not yes)


func _fight(me: String, name: String, nodes: Variant) -> int:
	var t := Bench.new()
	t.field(me, "", "normal", nodes)
	var w := t.w
	var p: RefCounted = w.players[0]
	p.hero_back = 0
	p.mate_back = 0
	t.rich()
	var hall := w.spawn(p.c.hall, 0, Vector2(12.5, 32.5))
	hall.hp_max = 1e6
	hall.hp = 1e6
	hall.larvae = 6
	for k: String in p.c.ready.houses:
		var at := w.on_grid(k, Vector2(20, 16))
		while w.place_error(0, k, at, false) != "":
			at.y += 4.0
		w.spawn(k, 0, at)
	for g: Array in p.c.comp:
		for i in int(g[1]):
			w.spawn(g[0], 0, w.near_free(MID + Vector2.from_angle(i * 2.4) * (2.0 + i * 0.5)))
	w.recount()
	var most := 0
	var half := 0 # the most in the first half
	var wrong := {}
	for i in SECONDS * 20:
		if i % 20 == 0:
			var foes := w.units.filter(func(u: RefCounted) -> bool: return u.team == 1).size()
			for j in clampi(24 - foes, 0, 6):
				w.command(2, {"c": "order", "units": [w.spawn(FOES[(i / 20 + j) % FOES.size()], 2, w.near_free(Vector2(56, 20 + j * 4))).id], "o": {"t": "amove", "p": MID}})
			for k: String in p.c.powers:
				if w.power_left(0, k) <= 0.0:
					w.command(0, {"c": "power", "k": k, "p": MID + Vector2(0, (i / 20) % 7 - 3)})
			for b: RefCounted in w._houses.duplicate():
				if b.owner == 0 and not b.d.makes.is_empty():
					w.command(0, {"c": "train", "b": [b.id], "k": "wolf" if me == "shepherd" else b.d.makes[0]})
					w.command(0, {"c": "warp", "k": "thornblade", "p": w.near_free(MID + Vector2(i / 20 % 5, 3))})
			var ours := w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure and not u.worker)
			most = maxi(most, ours.size())
			if i < SECONDS * 10:
				half = most
			for u: RefCounted in ours:
				if not (is_finite(u.hp) and u.hp <= u.hp_max + 0.01 and u.shield <= u.shield_max + 0.01 and u.energy <= u.energy_max + 0.01 and u.level <= 3 and u.spur <= 1.3 and is_finite(u.pos.x)):
					wrong[u.kind] = "%s/%s health, %s/%s shield, %s/%s energy, %s, %s" % [u.hp, u.hp_max, u.shield, u.shield_max, u.energy, u.energy_max, u.level, u.spur]
		w.step()
	ok(wrong.is_empty() and w.zones.size() < 40 and p.coming.size() < 60 and most < 260 and (half < 60 or most < half * 2), "%s, %s: %d of ours at most, %d in the first half, killed %d, lost %d %s" % [me, name, most, half, p.kills, p.lost, wrong if not wrong.is_empty() else ""])
	return w.print_of()
