extends SceneTree
## godot --headless --path . -s tests/casts_check.gd
## Who has a clip for an ability plays it when the sim casts it: whole while he stands, over his steps when he walks.

const Defs := preload("res://sim/defs.gd")
const Units := preload("res://view/units3d.gd")
const MID := Vector2(62, 58)
var bad := 0
var board: Node
var w: RefCounted


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	Units.thrifty = false
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("bell")
	w = board.world
	for up: String in Defs.UPGRADES:
		w.players[0].ups[up] = 1
	w.players[0].ore = 9000.0
	w.players[0].gas = 9000.0
	for k: String in Defs.UNITS: # a house of each kind, for what an ability needs
		if Defs.UNITS[k].has("b") and Defs.UNITS[k].get("race", "") in ["humans", "beasts", "plants"]:
			w.spawn(k, 0, Vector2(8, 8))
	for i in 40:
		w.step()
	var tried := 0
	for kind: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[kind]
		if d.has("resource") or d.has("b"):
			continue
		var clips: Dictionary = Units.facts_of(d.art).clips
		for a: String in d.abilities:
			if clips.has(a):
				tried += 1
				var own: String = d.pre + a if clips.has(d.pre + a) else a
				_cast(kind, a, clips[own], own)
	_shooting("bulb", "ward", true)
	_shooting("sporecaller", "storm", false)
	ok(tried >= 2, "%d abilities have clips of their own" % tried)
	board.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _show() -> void:
	w.step()
	board.fx.take(w)
	board.units.show_all(w, 1.0, true, 0.05)


func _order(u: RefCounted, a: String, t: RefCounted) -> String:
	var ab: Dictionary = Defs.ABILITIES[a]
	var o := {"t": "cast", "a": a}
	match ab.get("aim", ""):
		"point": o["p"] = u.pos + Vector2(1.5, 0)
		"enemy", "unit", "own_building": o["u"] = t.id
		"ally": o["u"] = w.spawn("wolf", 0, u.pos + Vector2(1, 0)).id # nobody is his own ally
	return w.command(0, {"c": "order", "units": [u.id], "o": o})


func _cast(kind: String, a: String, facts: Dictionary, clip: String) -> void:
	for walks in ([false, true] if facts.has("upper") else [false]):
		for x: RefCounted in w.units.duplicate(): # whom the one before called up would stand in the way
			if not x.structure and x.pos.distance_to(MID) < 14.0:
				w.gone(x)
				w.units.erase(x)
				w.by_id.erase(x.id)
				board.units._drop(x.id)
		var u: RefCounted = w.spawn(kind, 0, MID)
		u.energy = u.energy_max
		u.orders = [{"t": "hold"}]
		var t: RefCounted = w.spawn({"energy": "sporecaller", "mech_psi": "howitzer"}.get(Defs.ABILITIES[a].get("only", ""), "brute"), 2, MID + Vector2(4, 0)) # whom it may be cast on
		t.energy = t.energy_max
		t.orders = [{"t": "hold"}]
		if a == "plague": # only on a flyer
			t = w.spawn("moth", 2, MID + Vector2(4, 0))
		elif a == "drink":
			t = w.spawn("warren", 0, MID + Vector2(5, 0))
		elif a in ["gum", "caustic"]: # only on a structure
			t = w.spawn("warren", 2, MID + Vector2(5, 0))
		elif a == "unload":
			w.board(u, w.spawn("wolf", 0, MID + Vector2(0, 1)))
		elif a == "tumor": # only where moss grows
			w.spawn("tumor", 0, MID + Vector2(-2, 2))
			for i in 200:
				w.step()
		_show()
		if walks:
			w.command(0, {"c": "order", "units": [u.id], "o": {"t": "move", "p": MID + Vector2(0, 9)}})
			for i in 6:
				_show()
		var why := _order(u, a, t)
		var seen := false
		var over := false
		for i in 40:
			_show()
			var o: Variant = board.units.by_id.get(u.id)
			if o == null:
				break
			seen = seen or o.play.current_animation == clip
			over = over or (o.get("layer") != null and o.layer.clip != null)
			if seen or (walks and over):
				if walks and over and u.moving:
					ok(o.play.current_animation != clip, "%s casts %s walking, and his legs go on" % [kind, a])
				break
		ok(seen or (walks and over), "%s casts %s %s%s" % [kind, a, "walking" if walks else "standing", "" if why == "" else ": " + why])
		for x: RefCounted in [u, t]:
			if w.by_id.has(x.id):
				w.gone(x)
				w.units.erase(x)
				w.by_id.erase(x.id)
			board.units._drop(x.id)


## Who casts in a fight: a beam goes on beside the whole clip, a shot of its own ends it.
func _shooting(kind: String, a: String, whole: bool) -> void:
	var u: RefCounted = w.spawn(kind, 0, MID)
	var t: RefCounted = w.spawn("brute", 2, MID + Vector2(4, 0))
	t.orders = [{"t": "hold"}]
	t.hp = 99999.0
	u.hp = 99999.0
	u.energy = u.energy_max
	_show()
	w.command(0, {"c": "order", "units": [u.id], "o": {"t": "attack", "u": t.id}})
	for i in 60:
		_show()
	_order(u, a, t)
	w.command(0, {"c": "order", "units": [u.id], "o": {"t": "attack", "u": t.id}, "q": true})
	for i in 10:
		_show()
	var o: Dictionary = board.units.by_id[u.id]
	var casts: int = u.cast_tick
	ok(o.get("layer") != null and o.layer.clip != null, "%s casts %s in a fight" % [kind, a])
	o.layer.at = 0.6
	for i in 60:
		if u.fire_tick > casts:
			break
		_show()
	_show()
	ok(u.fire_tick > casts and (o.layer.at == 0.6) == whole, "%s: %s" % [kind, "the beam lets the clip run to its end" if whole else "his next shot ends it"])
	for x: RefCounted in [u, t]:
		w.gone(x)
		w.units.erase(x)
		w.by_id.erase(x.id)
		board.units._drop(x.id)
