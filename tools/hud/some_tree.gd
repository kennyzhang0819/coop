extends RefCounted
## Stands in for data/nodes.json and view/profile.gd: a tree of one commander with every kind of node, for tests/tree_check.gd.

var nodes := {}
var laid := {"c": 1, "p0": 1}
var points := 6
var mastery := 40


func _init(me: String) -> void:
	var powers: Array = load("res://sim/defs.gd").COMMANDERS[me].powers
	_put(me, "c", "centre", Vector2.ZERO, [], "army")
	var icons: Array = ["mend", "rise", "standard", "recall", "hire", "siege", "heavy", "land", "volley", "shield"]
	for i in 4:
		var way := Vector2.from_angle(TAU * i / 4.0 - 0.6)
		_put(me, "p%d" % i, "power", way * 2.3, ["c"], load("res://sim/defs.gd").POWERS[powers[i]].icon)
		nodes["p%d" % i].power_id = powers[i]
		for j in 4:
			var at := (way * (4.0 + 1.5 * (j / 2))).rotated((j % 2 - 0.5) * (0.85 - 0.15 * (j / 2)))
			_put(me, "n%d%d" % [i, j], "change", at, ["p%d" % i if j < 2 else "n%d%d" % [i, j - 2]], icons[(i * 4 + j) % icons.size()])
			nodes["n%d%d" % [i, j]].cost = 2 if j == 3 else 1
		_put(me, "m%d" % i, "mastery", way * 7.4, ["n%d2" % i, "n%d3" % i], "time")
		nodes["m%d" % i].max = 30


func _put(me: String, id: String, kind: String, at: Vector2, near: Array, icon: String) -> void:
	nodes[id] = {"of": me, "name": "Node " + id, "icon": icon, "text": "What it does, in a line.", "kind": kind, "x": at.x, "y": at.y, "near": near, "cost": 1, "max": 1}


func near_of(id: String) -> Array:
	return nodes[id].near + nodes.keys().filter(func(o: String) -> bool: return id in nodes[o].near)


func count(_me: String, id: String) -> int:
	return laid.get(id, 0)


func has(me: String, id: String) -> bool:
	return count(me, id) > 0


func points_left(_me: String) -> int:
	return points


func mastery_left(_me: String) -> int:
	return mastery


func mastery_level(_me: String) -> int:
	return 40


func text_of(_me: String, id: String) -> String:
	return nodes[id].text


func why_not(me: String, id: String) -> String:
	if count(me, id) >= nodes[id].max:
		return ""
	if not near_of(id).any(func(o: String) -> bool: return has(me, o)):
		return "Not connected yet"
	return "" if (mastery if nodes[id].kind == "mastery" else points) >= nodes[id].cost else "No points left"


func take(me: String, id: String, n := 1) -> String:
	var why := why_not(me, id)
	n = mini(n, nodes[id].max - count(me, id))
	if why != "" or n <= 0:
		return why
	if nodes[id].kind == "mastery":
		n = mini(n, mastery)
		mastery -= n
	else:
		points -= nodes[id].cost
	laid[id] = count(me, id) + n
	return ""


func give_back(me: String, id: String, n := 1) -> void:
	if nodes[id].kind in ["centre"] or id == "p0" or not has(me, id):
		return
	if count(me, id) > n:
		laid[id] -= n
		mastery += n
		return
	for o: String in lost_with(me, id) + [id]:
		if nodes[o].kind == "mastery":
			mastery += laid[o]
		else:
			points += nodes[o].cost
		laid.erase(o)


func lost_with(me: String, id: String) -> Array:
	var seen: Array = ["c"]
	for o: String in seen:
		for q: String in near_of(o):
			if q != id and has(me, q) and not q in seen:
				seen.append(q)
	return laid.keys().filter(func(o: String) -> bool: return o != id and not o in seen)


func clear(_me: String) -> void:
	for id: String in laid.keys():
		give_back("", id, 99)
