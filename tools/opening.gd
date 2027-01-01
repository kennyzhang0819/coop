extends SceneTree
## The first five minutes of each commander, in numbers: godot --headless --path . -s tools/opening.gd [-- me=marshal seed=1]
## Four who play: one who lets every house go on making units and builds the moment the ore is there, one who does so but looks at his
## purse only every ten seconds, as people do, one who stops them until the next house is paid, one who does as the third and farms no camps. The army walks from camp to camp and attacks on the way, no finer play.

const World := preload("res://sim/world.gd")
const Camps := preload("res://sim/camps.gd")
const MAKES := {"archer_range": ["archer", "sapper"], "motor_pool": ["howitzer"], "drill_yard": ["ambulance"], "great_den": ["wolf", "snapper"], "bower": ["thornblade", "glaive_fern"], "loom": ["ironbark"]}
const ORDER := {
	"marshal": ["counting_house", "gun_locker", "drill_yard", "archer_range", "smelter"],
	"shepherd": ["bone_altar", "puffer_pit", "great_den", "drill_nest", "great_den"],
	"gardener": ["spore_house", "loom", "mirror_court", "bower", "ring_dock"]}
var w: World


func _init() -> void:
	var o := {"me": "", "seed": "1", "how": ""}
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	for me: String in ORDER:
		if o.me in ["", me]:
			for how: String in ["greedy", "glances", "saves", "no camps"] if o.how == "" else [o.how]:
				_play(me, how, int(o.seed))
	quit()


func _play(me: String, how: String, seed_: int) -> void:
	w = World.new()
	w.begin({"mission": "moor", "commanders": [me, "marshal"], "seed": seed_})
	var built := PackedStringArray()
	var rows := PackedStringArray()
	var next := 0
	var camps := 0
	var saved := 0 # seconds the houses stood still for a house
	var full := 0 # and how long there was more than 400 ore lying about
	for s in 300:
		var want: String = ORDER[me][next] if next < ORDER[me].size() else ""
		var hold: bool = how in ["saves", "no camps"] and want != "" and s >= 20 and w.lacks(0, w.Defs.UNITS[want]) == ""
		if want != "" and (how != "glances" or s % 10 == 0) and w.can_pay(0, w.Defs.UNITS[want].cost) == "" and w.lacks(0, w.Defs.UNITS[want]) == "" and _build(want):
			built.append("%s %d:%02d" % [w.name_of(want), s / 60, s % 60])
			next += 1
			hold = false
		saved += int(hold)
		full += int(w.players[0].ore > 400.0)
		for b: RefCounted in w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and MAKES.has(u.kind)):
			for k: String in MAKES[b.kind]:
				if (k in b.repeat) == hold:
					w.command(0, {"c": "repeat", "b": [b.id], "k": k, "on": not hold})
		if s % 3 == 0 and how != "no camps":
			_farm()
		for i in 20:
			w.step()
			camps += w.events.filter(func(e: Dictionary) -> bool: return e.e == "cleared").size()
		if s % 60 == 59:
			rows.append("%d/%d army %d" % [w.players[0].ore, w.players[0].gas, w.players[0].supply])
	print("%s, %s: %s\n    each minute ore/oil: %s | camps %d, brought in %d, lost %d, stood still %d s, over 400 ore for %d s" % [me, how, ", ".join(built), "  ".join(rows), camps, w.players[0].mined, w.players[0].lost, saved, full])


func _build(k: String) -> bool:
	var hall: RefCounted = w.nearest_hall(Vector2(w.map.starts[0][0], w.map.starts[0][1]), 0)
	for i in range(30, 900):
		var p: Vector2 = w.on_grid(k, hall.pos + Vector2.from_angle(i * 2.39996) * 0.45 * sqrt(i))
		if w._clear_round(k, p) and w.command(0, {"c": "build", "k": k, "p": p}) == "":
			return true
	return false


func _farm() -> void:
	var us: Array = w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure and not u.ghost and u.d.armed)
	var idle := us.filter(func(u: RefCounted) -> bool: return u.orders.is_empty() and u.tgt == 0)
	if us.is_empty() or idle.size() < us.size() * 0.6:
		return
	var mid := Vector2.ZERO
	for u: RefCounted in us:
		mid += u.pos / us.size()
	var best := {}
	for c: Dictionary in w.camps:
		if c.state != Camps.CLEARED and (c.d.level == 1 or c.d.level == 2 and w.players[0].supply >= 16.0 or w.players[0].supply >= 35.0) and (best.is_empty() or c.at.distance_to(mid) < best.at.distance_to(mid)):
			best = c
	if not best.is_empty():
		w.command(0, {"c": "order", "units": us.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": best.at}})
