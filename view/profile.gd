extends RefCounted
## What each commander has learned from mission to mission, kept in user://profile.cfg: experience, and the nodes his points were laid on.
## Levels and what a mission is worth: data/levels.json; the nodes: data/nodes.json. In checks, which have no screen, nothing is read
## or written (`file` and `keeps` are for tests/profile_check.gd). See docs/commanders.md.

const Defs := preload("res://sim/defs.gd")
const Settings := preload("res://view/settings.gd")

static var file := "user://profile.cfg"
static var keeps := DisplayServer.get_name() != "headless"
static var _all := {} # commander -> {xp, nodes}


## Forgets what it knows and reads the file again.
static func load_all() -> void:
	Defs.load_all()
	_all = {}
	var c := ConfigFile.new()
	if keeps:
		c.load(file)
	for me: String in Defs.COMMANDERS:
		var xp_: Variant = c.get_value(me, "xp", 0)
		_all[me] = {"xp": maxi(0, int(xp_)) if xp_ is int or xp_ is float else 0, "nodes": []}
		var was: Variant = c.get_value(me, "nodes", [])
		if was is Array: # a file of an older game may name what is no more, or cost more by now: what still fits is kept, in order
			for go in 4:
				for id: Variant in was:
					if id is String and why_not(me, id) == "":
						_all[me].nodes.append(id)


static func _of(me: String) -> Dictionary:
	if _all.is_empty():
		load_all()
	return _all.get(me, {"xp": 0, "nodes": []}) # a faction without a commander learns nothing


static func _keep(me: String) -> void:
	if not keeps:
		return
	var c := ConfigFile.new()
	c.load(file)
	c.set_value(me, "xp", _all[me].xp)
	c.set_value(me, "nodes", _all[me].nodes)
	c.save(file)


static func xp(me: String) -> int:
	return _of(me).xp


static func level(me: String) -> int:
	var n := 0
	var has_ := xp(me)
	for from: float in Defs.LEVELS.levels:
		if has_ >= from:
			n += 1
	return n


## [where this level begins, where the next does]; twice the same at the last.
static func xp_span(me: String) -> Array:
	var n := level(me)
	var all: Array = Defs.LEVELS.levels
	return [int(all[n - 1]), int(all[mini(n, all.size() - 1)])]


static func points_left(me: String) -> int:
	return _of(me).nodes.reduce(func(a: int, id: String) -> int: return a - int(Defs.NODES[id].cost), level(me))


static func has(me: String, id: String) -> bool:
	return id in _of(me).nodes


## Why a node cannot be taken, or "".
static func why_not(me: String, id: String) -> String:
	var n: Dictionary = Defs.NODES.get(id, {})
	if n.get("of", "") != me:
		return "Not his"
	if has(me, id):
		return "Already taken"
	for q: String in n.needs:
		if not has(me, q):
			return "Needs " + Defs.NODES[q].name
	var left := points_left(me)
	if left < int(n.cost):
		return "No points left" if left <= 0 else "Needs %d points" % int(n.cost)
	return ""


static func take(me: String, id: String) -> String:
	var why := why_not(me, id)
	if why == "":
		_of(me).nodes.append(id)
		_keep(me)
	return why


## Gives a point back, and with it those of all nodes that stand on that one.
static func give_back(me: String, id: String) -> void:
	if not has(me, id):
		return
	_of(me).nodes.erase(id)
	for o: String in _of(me).nodes.duplicate():
		if id in Defs.NODES[o].needs:
			give_back(me, o)
	_keep(me)


static func clear(me: String) -> void:
	_of(me).nodes.clear()
	_keep(me)


## What goes into the game with him: World.begin({"nodes": ...}).
static func nodes(me: String) -> Array:
	if Settings.all_nodes:
		Defs.load_all()
		return Defs.NODES.keys().filter(func(id: String) -> bool: return Defs.NODES[id].of == me)
	return _of(me).nodes.duplicate()


## What a mission was worth: all of it for a victory; for a defeat a share, in full only after a while, so that losing fast teaches nothing.
static func worth(won: bool, score: Dictionary) -> int:
	Defs.load_all()
	var l: Dictionary = Defs.LEVELS
	var all: float = l.win[score.difficulty]
	if not won:
		all *= float(l.loss.share) * clampf(float(score.time) / float(l.loss.full_after), 0.0, 1.0)
	return roundi(all) + int(l.bonus) * int(score.get("bonus", 0))


## After a mission: {xp, level_before, level_after}.
static func earned(me: String, won: bool, score: Dictionary) -> Dictionary:
	var out := {"xp": worth(won, score), "level_before": level(me)}
	_of(me).xp += out.xp
	out["level_after"] = level(me)
	_keep(me)
	return out
