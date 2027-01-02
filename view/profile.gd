extends RefCounted
## What each commander has learned from mission to mission, kept in user://profile.cfg: experience, and how many points lie on which node of
## his tree. Levels 1 to 15 give points for powers, changes and units, the mastery levels after them points for mastery nodes. Numbers:
## data/levels.json; the trees: data/nodes.json. In checks, which have no screen, nothing is read or written (`file` and `keeps` are for
## tests/profile_check.gd). See docs/commanders.md.

const Defs := preload("res://sim/defs.gd")
const Settings := preload("res://view/settings.gd")

static var file := "user://profile.cfg"
static var keeps := DisplayServer.get_name() != "headless"
static var _all := {} # commander -> {xp, nodes: {id: points}}


## Forgets what it knows and reads the file again.
static func load_all() -> void:
	Defs.load_all()
	_all = {}
	var c := ConfigFile.new()
	if keeps:
		c.load(file)
	for me: String in Defs.COMMANDERS:
		var xp_: Variant = c.get_value(me, "xp", 0)
		_all[me] = {"xp": maxi(0, int(xp_)) if xp_ is int or xp_ is float else 0, "nodes": {}}
		_lay(me, c.get_value(me, "nodes", {}))


## Lays points as a file says, and only what may be: it may be of an older game, which kept a list and had other nodes.
static func _lay(me: String, was: Variant) -> void:
	var left := {}
	if was is Array:
		for id: Variant in was:
			left[id] = 1
	elif was is Dictionary:
		left = was.duplicate()
	var more := true
	while more:
		more = false
		for id: Variant in left.keys():
			if id is String and (left[id] is int or left[id] is float) and int(left[id]) > 0 and why_not(me, id) == "":
				_all[me].nodes[id] = mini(int(left[id]), _room(me, id))
				left.erase(id)
				more = true


static func _of(me: String) -> Dictionary:
	if _all.is_empty():
		load_all()
	return _all.get(me, {"xp": 0, "nodes": {}}) # a faction without a commander learns nothing


static func _keep(me: String) -> void:
	if not keeps or not _all.has(me):
		return
	var c := ConfigFile.new()
	c.load(file)
	c.set_value(me, "xp", _all[me].xp)
	c.set_value(me, "nodes", _all[me].nodes)
	c.save(file)


# --- levels ---

static func xp(me: String) -> int:
	return _of(me).xp


static func level(me: String) -> int:
	var has_ := xp(me)
	return Defs.LEVELS.levels.filter(func(from: float) -> bool: return has_ >= from).size()


## 0 to 90, after the last level.
static func mastery_level(me: String) -> int:
	return clampi((xp(me) - int(Defs.LEVELS.levels[-1])) / int(Defs.LEVELS.mastery.each), 0, int(Defs.LEVELS.mastery.most))


## [where this level begins, where the next does], mastery levels too; twice the same at the very last.
static func xp_span(me: String) -> Array:
	var all: Array = Defs.LEVELS.levels
	var n := level(me)
	if n < all.size():
		return [int(all[n - 1]), int(all[n])]
	var m := mastery_level(me)
	var at := int(all[-1]) + m * int(Defs.LEVELS.mastery.each)
	return [at, at + (int(Defs.LEVELS.mastery.each) if m < int(Defs.LEVELS.mastery.most) else 0)]


static func points_left(me: String) -> int:
	return level(me) - 1 + int(Defs.LEVELS.first_points) - _spent(me, false)


static func mastery_left(me: String) -> int:
	return mastery_level(me) - _spent(me, true)


static func _spent(me: String, mastery: bool) -> int:
	var n := 0
	var laid: Dictionary = _of(me).nodes
	for id: String in laid:
		if (Defs.NODES[id].kind == "mastery") == mastery:
			n += int(Defs.NODES[id].cost) * int(laid[id])
	return n


# --- the tree ---

## The centre and the first power are his from the start.
static func given(id: String) -> bool:
	return Defs.NODES[id].kind == "centre" or Defs.NODES[id].has("given")


static func count(me: String, id: String) -> int:
	_of(me)
	if not Defs.NODES.has(id) or Defs.NODES[id].of != me:
		return 0
	return 1 if given(id) else int(_of(me).nodes.get(id, 0))


static func has(me: String, id: String) -> bool:
	return count(me, id) > 0


## Why not one more point there, or "".
static func why_not(me: String, id: String) -> String:
	_of(me)
	var n: Dictionary = Defs.NODES.get(id, {})
	if n.get("of", "") != me:
		return "Not his"
	if count(me, id) >= int(n.max):
		return "Already taken" if int(n.max) == 1 else "All points are in"
	if not has(me, id) and not Defs.near_of(id).any(func(o: String) -> bool: return has(me, o)):
		return "Not connected yet"
	if n.kind == "mastery":
		if mastery_left(me) > 0:
			return ""
		return "Needs 1 mastery point" if level(me) >= Defs.LEVELS.levels.size() else "Opens after level %d" % Defs.LEVELS.levels.size()
	var left := points_left(me)
	if left < int(n.cost):
		return "Needs %d point%s" % [int(n.cost), "" if int(n.cost) == 1 else "s"]
	return ""


## How many more points fit there and are left.
static func _room(me: String, id: String) -> int:
	var n: Dictionary = Defs.NODES[id]
	return mini(int(n.max) - count(me, id), mastery_left(me) if n.kind == "mastery" else points_left(me) / int(n.cost))


## Up to `n` points, as many as there are and as fit; "" also when it is full already.
static func take(me: String, id: String, n := 1) -> String:
	if Defs.NODES.has(id) and Defs.NODES[id].of == me and count(me, id) >= int(Defs.NODES[id].max):
		return ""
	var why := why_not(me, id)
	if why == "":
		_of(me).nodes[id] = count(me, id) + clampi(_room(me, id), 0, n)
		_keep(me)
	return why


## The nodes that would hang on nothing without this one.
static func lost_with(me: String, id: String) -> Array:
	if not has(me, id) or given(id):
		return []
	var held := {}
	var next: Array = Defs.NODES.keys().filter(func(o: String) -> bool: return Defs.NODES[o].of == me and given(o))
	while not next.is_empty():
		var o: String = next.pop_back()
		held[o] = true
		for q: String in Defs.near_of(o):
			if q != id and has(me, q) and not held.has(q):
				next.append(q)
	return _of(me).nodes.keys().filter(func(o: String) -> bool: return o != id and not held.has(o))


## Takes up to `n` points back. With the last of them go the nodes that then hang on nothing.
static func give_back(me: String, id: String, n := 1) -> void:
	if not _of(me).nodes.has(id):
		return
	if count(me, id) > n:
		_of(me).nodes[id] -= n
	else:
		for o: String in lost_with(me, id):
			_of(me).nodes.erase(o)
		_of(me).nodes.erase(id)
	_keep(me)


static func clear(me: String) -> void:
	_of(me).nodes.clear()
	_keep(me)


## What a node says, with the present sum if it is of mastery.
static func text_of(me: String, id: String) -> String:
	var n: Dictionary = Defs.NODES[id]
	if n.kind != "mastery":
		return n.text
	var by := 0.0
	var e: Dictionary = n.each
	if e.has("power"):
		by = e.power.cd
	elif e.has("units"):
		by = e.units.by
	elif e.has("mod"):
		by = e.mod.values()[0]
	return n.text % ("%.1f%%" % absf(by * count(me, id))).replace(".0%", "%")


## What goes into the game with him: World.begin({"nodes": ...}), {id: points}.
static func nodes(me: String) -> Dictionary:
	_of(me)
	var out := {}
	for id: String in Defs.NODES:
		if Defs.NODES[id].of == me:
			var n := int(Defs.NODES[id].max) if Settings.all_nodes else count(me, id)
			if n > 0:
				out[id] = n
	return out


## Nodes as one writes them on a command line: m_kit,m_y_dig:12. "none": only what is given.
static func read(s: String) -> Dictionary:
	var out := {}
	for q in s.split(",", false):
		if q != "none":
			out[q.get_slice(":", 0)] = int(q.get_slice(":", 1)) if ":" in q else 1
	return out


# --- after a mission ---

## What a mission was worth: all of it for a victory; for a defeat a share, in full only after a while, so that losing fast teaches nothing.
static func worth(won: bool, score: Dictionary) -> int:
	Defs.load_all()
	var l: Dictionary = Defs.LEVELS
	var all: float = l.win[score.difficulty]
	if not won:
		all *= float(l.loss.share) * clampf(float(score.time) / float(l.loss.full_after), 0.0, 1.0)
	return roundi(all) + int(l.bonus) * int(score.get("bonus", 0))


## After a mission: {xp, level_before, level_after, mastery_before, mastery_after}.
static func earned(me: String, won: bool, score: Dictionary) -> Dictionary:
	var out := {"xp": worth(won, score), "level_before": level(me), "mastery_before": mastery_level(me)}
	_of(me).xp += out.xp
	out["level_after"] = level(me)
	out["mastery_after"] = mastery_level(me)
	_keep(me)
	return out
