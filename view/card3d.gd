extends RefCounted
## What the twelve cells of the grid, four by three, hold for the selection, and what each does.
## A square: {id, pic, k, name, text, act, err (why not, greyed), cost, supply, time, poor, cd (0..1 left), secs, on, badge}.

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
const CELLS := 12
const BACK := 11
# what workers build, in this order; anything else a race builds comes after
const FIRST: Array[String] = ["citadel", "oil_pump", "archer_range", "counting_house", "motor_pool", "drill_yard", "great_den", "bile_pump", "bone_altar", "bloomwood", "sap_tap", "bower", "spore_house", "loom", "ring_dock"]
# not worth a cell: a right click boards and loads
const NO_CELL: Array[String] = ["load"]

var play: Node
var page := "" # of a den: larvae; of a worker: build, late
var _warp_top := {} # bower -> the longest wait seen, for its sweep


func _init(p: Node) -> void:
	play = p


func squares() -> Array:
	var out: Array = []
	out.resize(CELLS)
	out.fill({})
	var us: Array = play.select.some()
	if us.is_empty() or us[0].owner != 0 or us[0].d.has("ghost") or us[0].d.has("rail"):
		return out
	var d: Dictionary = us[0].d
	if d.has("structure"):
		_house(out, us, d)
	else:
		_men(out, us, d)
	Keys.deal(out)
	for i in CELLS:
		if gone(out[i]):
			out[i] = {}
	return out


## What is known leaves its cell empty and its letter to nobody, so that the others stay as they are.
static func gone(s: Dictionary) -> bool:
	return s.get("id", "") == "gone"


static func _gone(k: String) -> Dictionary:
	return {"id": "gone", "k": k}


## The square of a key, or {}.
func by_key(key: String) -> Dictionary:
	for s: Dictionary in squares():
		if not s.is_empty() and s.k == key:
			return s
	return {}


## In the first free cell from there on, then in the lower rows, then anywhere; never where Back is.
func _put(out: Array, from: int, s: Dictionary) -> void:
	for at: int in range(from, BACK) + range(4, BACK) + range(0, 4):
		if out[at].is_empty():
			out[at] = s
			return


func _plain(id: String, icon: String, k: String, name: String, text: String, act: Callable, on := false) -> Dictionary:
	return {"id": id, "pic": Brush.icon(icon), "k": k, "name": name, "text": text, "act": act, "err": "", "on": on}


## One whose key is an action of keys.gd.
func _common(s: Dictionary, cmd: String) -> Dictionary:
	s.cmd = cmd
	return s


func _aim(t: String, icon: String, k: String, name: String, text: String) -> Dictionary:
	return _common(_plain(t, icon, k, name, text, func() -> void: play.orders.take_aim({"t": t}), play.orders.aim.get("t", "") == t), t)


func _back() -> Dictionary:
	return _plain("back", "cancel", "Escape", "Back", "", func() -> void: page = "")


## What only this kind learns, in the bottom row, for all of them at once. The house of research does the work wherever it stands. Returns what is not known yet.
func _own_ups(out: Array, kind: String) -> Array:
	var w: RefCounted = play.world
	var all: Dictionary = w.Defs.UPGRADES
	var open: Array = []
	kind = w.Defs.UNITS[kind].get("base", kind) # a Howitzer that has dug in is one
	for k: String in all:
		var d: Dictionary = all[k]
		if not kind in d.get("for", []) or w.players[0].up(k) >= int(d.get("levels", 1)):
			continue
		open.append(k)
		var school: String = play.orders.school_of(k)
		var s := _to_learn(k, [])
		if gone(s): # under way: how long still
			s = _plain(k, d.icon, d.k, d.name, d.text, func() -> void: pass)
			s.err = "Being researched"
			for b: RefCounted in w.units:
				if b.owner == 0 and b.structure:
					for q: Dictionary in b.queue:
						if q.k == k:
							s.secs = (q.total - q.t)
							s.cd = clampf(1.0 - q.t / q.total, 0.0, 1.0)
		elif play.orders.schools(k).is_empty():
			s.err = "Needs " + w.Defs.UNITS[school].name
		_put(out, 8, s)
	return open


# --- those who walk ---

## What one clicks: attack, stop, hold, and what this one can do. Move and Patrol have only their keys.
func _men(out: Array, us: Array, d: Dictionary) -> void:
	if d.has("worker") and page in ["build", "late"]:
		_plans(out, d.race)
		return
	var stays: bool = d.has("rooted") or d.speed <= 0.0
	var armed: bool = d.armed or play.orders.fights() # he may lead a group of others who shoot
	if armed or not stays and not d.has("worker"):
		out[0] = _aim("amove", "attack", "A", "Attack", "A unit, or everybody on the way to a point.")
	out[1] = _common(_plain("stop", "stop", "S", "Stop", "", func() -> void: play.orders.give({"t": "stop"})), "stop")
	if not stays and armed:
		out[2] = _common(_plain("hold", "hold", "H", "Hold Position", "Units attack only what is in range.", func() -> void: play.orders.give({"t": "hold"})), "hold")
	if d.has("worker"):
		out[4] = _plain("gather", "dig", "G", "Back to Work", "To its patch or pump. Right click on ore or a pump to choose one.", func() -> void: play.orders.give({"t": "gather"}))
		out[8] = _open("build", d.race)
		out[9] = _open("late", d.race)
	var learn := _own_ups(out, us[0].kind)
	for a: String in d.abilities:
		if not a in NO_CELL and not play.world.Defs.ABILITIES[a].get("up", "") in learn: # its own research stands there until it is known
			_put(out, 4, _ability(a, us))
	for s: Dictionary in out:
		if not s.is_empty() and d.get("auto", {}).has(s.id):
			s.auto = us.any(func(u: RefCounted) -> bool: return play.world.auto_of(u)[s.id])
	if play.orders.aim.is_empty() == false:
		out[BACK] = _plain("back", "cancel", "Escape", "Cancel", "", func() -> void: play.orders.quit_aim())
	elif us.any(in_egg):
		out[BACK] = _plain("egg", "cancel", "Escape", "Cancel", "It stays what it was. 75% of the cost comes back.", play.orders.cancel_egg)
	elif us.any(func(u: RefCounted) -> bool: return not u.channel.is_empty() and play.world.spot(u.channel.a).has("channel")):
		out[BACK] = _plain("halt", "cancel", "Escape", "Cancel", "", func() -> void: play.orders.give({"t": "stop"}))


func in_egg(u: RefCounted) -> bool:
	return not u.channel.is_empty() and play.world.spot(u.channel.a).has("grow")


## What a race builds, in the order of FIRST: at once, or `late`, what needs another house first.
func _houses(race: String, late: bool) -> Array:
	var all: Dictionary = play.world.Defs.UNITS
	return (FIRST + all.keys().filter(func(k: String) -> bool: return not k in FIRST)).filter(func(k: String) -> bool:
		var d: Dictionary = all.get(k, {})
		return d.get("race", "") == race and d.has("structure") and d.cost[0] > 0 and not d.has("shelf") and d.has("late") == late)


## The way to one of a worker's two pages, or {} if nothing is on it.
func _open(which: String, race: String) -> Dictionary:
	if _houses(race, which == "late").is_empty():
		return {}
	var s := _plain(which, "building" if which == "build" else "building_late", "B" if which == "build" else "V", "Build" if which == "build" else "Build Advanced",
		"He walks there, begins, and is free again. Shift: several, and the way back to work.", func() -> void: page = which)
	s.first = true
	return s


## What a worker can put up. The first page leads on to the second.
func _plans(out: Array, race: String) -> void:
	var all := _houses(race, page == "late")
	for i in all.size():
		out[i] = _to_build(all[i])
	if page == "build":
		out[9] = _open("late", race)
	out[BACK] = _back()
	if not play.orders.aim.is_empty():
		out[BACK] = _plain("back", "cancel", "Escape", "Cancel", "", func() -> void: play.orders.quit_aim())


func _to_build(k: String) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.d_of(0, k)
	var miss: String = w.lacks(0, d)
	return {"id": k, "pic": Brush.kind(d.art), "k": d.k, "name": d.name, "text": d.text, "cost": d.cost, "time": d.time,
		"err": "Needs " + w.name_of(miss) if miss != "" else "", "poor": w.can_pay(0, d.cost) != "",
		"on": play.orders.aim.get("k", "") == k, "act": func() -> void: play.orders.take_aim({"t": "build", "k": k})}


# --- abilities ---

func _ability(a: String, us: Array) -> Dictionary:
	var w: RefCounted = play.world
	var ab: Dictionary = w.Defs.ABILITIES[a]
	var err := ""
	var wait := INF
	var able := false
	for u: RefCounted in us:
		var e: String = w.cast_error(u, a)
		var left := maxf(0.0, (u.ab_cd.get(a, 0) - w.tick) * w.DT)
		wait = minf(wait, left)
		if e == "":
			able = true
		elif err == "" or e == "Not ready yet":
			err = e
	var s := _plain(a, ab.icon, ab.get("k", ""), ab.name, ab.get("text", ""), func() -> void: play.orders.use(a), play.orders.aim.get("a", "") == a)
	s.err = "" if able else err
	if ab.has("cost"):
		s.cost = ab.cost
	s.energy = ab.get("energy", 0)
	if ab.has("hp"):
		s.life = ab.hp
	s.wait = ab.get("cd", 0)
	if ab.has("range") and ab.range < 100:
		s.range = ab.range
	if wait > 0.0 and wait < INF:
		s.secs = wait
		s.cd = clampf(wait / maxf(0.1, ab.get("cd", wait)), 0.0, 1.0)
	if ab.has("toggle") and us.any(func(u: RefCounted) -> bool: return u.buff("cloak")):
		s.on = true
	return s


# --- houses ---

func _house(out: Array, us: Array, d: Dictionary) -> void:
	var w: RefCounted = play.world
	var done := us.filter(func(u: RefCounted) -> bool: return u.built >= 1.0)
	if done.is_empty():
		out[BACK] = _plain("scrap", "cancel", "Escape", "Cancel", "Stops building it. 75% of the cost comes back.", play.orders.cancel_last)
		return
	if d.has("troops") and page == "larvae":
		var i := 0
		for k: String in d.makes:
			if k != "nurse":
				out[i] = _to_train(k, done)
				i += 1
		out[BACK] = _back()
		return
	if d.get("hall", false):
		_hall(out, done, d)
	else:
		_work(out, done, d)
	if not play.orders.aim.is_empty():
		out[BACK] = _plain("back", "cancel", "Escape", "Cancel", "", func() -> void: play.orders.quit_aim())
	elif us.any(func(u: RefCounted) -> bool: return not u.queue.is_empty()):
		out[BACK] = _plain("cancel", "cancel", "Escape", "Cancel Last", "The whole cost comes back.", play.orders.cancel_last)


## A hall trains workers, and has a few things of its own.
func _hall(out: Array, done: Array, d: Dictionary) -> void:
	var w: RefCounted = play.world
	if d.has("troops"): # a den makes everything, which is a page of its own
		_put(out, 0, _to_train("nurse", done))
		var n := 0
		for u: RefCounted in done:
			n += u.larvae
		var s := _plain("larvae", "lays", "S", "Larvae" if w.hatches(done[0]) else "Beasts", "Each grows into a unit." if w.hatches(done[0]) else "All that hatches here.", func() -> void: page = "larvae")
		if w.hatches(done[0]):
			s.badge = str(n)
		_put(out, 0, s)
		if "hive1" in d.ups:
			_put(out, 4, _to_learn("hive2" if w.players[0].up("hive1") > 0 else "hive1", done))
	else:
		for k: String in d.makes:
			_put(out, 0, _to_train(k, done))
	for a: String in d.abilities:
		_put(out, 4, _ability(a, done))


## Any other house: what it makes, then what it teaches, then what it can do.
func _work(out: Array, done: Array, d: Dictionary) -> void:
	for i in d.makes.size():
		out[i] = _to_train(d.makes[i], done)
	var next: int = ceili(d.makes.size() / 4.0) * 4
	_school(out, next, d.ups.filter(func(k: String) -> bool: return not play.world.Defs.UPGRADES[k].has("for")).map(func(k: String) -> Dictionary: return _to_learn(k, done)))
	_own_ups(out, done[0].kind)
	for a: String in d.abilities:
		if not a in NO_CELL:
			_put(out, 4, _ability(a, done))
	if d.armed:
		out[0] = _aim("amove", "attack", "A", "Attack", "An enemy in range.")


## Each upgrade has a cell of its own. A twelfth stands in the last cell, and when that is needed for Cancel, where something is known or on its way.
func _school(out: Array, from: int, all: Array) -> void:
	var late: Array = []
	for s: Dictionary in all:
		if range(from, BACK).any(func(i: int) -> bool: return out[i].is_empty()):
			_put(out, from, s)
		else:
			late.append(s)
	for s: Dictionary in late:
		var free := range(from, CELLS).filter(func(i: int) -> bool: return gone(out[i]) or out[i].is_empty())
		if not gone(s) and not free.is_empty():
			out[free[0]] = s


func _to_train(k: String, us: Array) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.d_of(0, k)
	var n := 2 if d.has("pair") else 1
	var miss: String = w.lacks(0, d)
	var cost: Array = [d.cost[0] * n, d.cost[1] * n]
	var s := {"id": k, "pic": Brush.kind(d.art), "k": d.k, "name": d.name + (" x2" if n == 2 else ""), "text": d.text, "cost": cost, "supply": d.supply * n, "time": d.time,
		"err": "Needs " + w.name_of(miss) if miss != "" else "", "poor": w.can_pay(0, cost) != "", "on": play.orders.aim.get("k", "") == k,
		"act": func() -> void: play.orders.train(k), "more": "Shift: five at once"}
	if w.grows(us[0]) and not d.has("worker"):
		s.act = func() -> void: play.orders.take_aim({"t": "warp", "k": k})
		s.more = "Grows where you point. Shift: several"
		var ready: int = w.warps_ready(0)
		if ready == 0 and s.err == "":
			var low := INF
			var top := 1.0
			for u: RefCounted in us:
				_warp_top[u.id] = maxf(u.warp_t, _warp_top.get(u.id, 0.0)) if u.warp_t > 0.0 else 0.0
				if u.warp_t < low:
					low = u.warp_t
					top = maxf(1.0, _warp_top[u.id])
			s.err = "No %s is ready" % us[0].d.name
			s.secs = low
			s.cd = low / top
	return s


func _to_learn(k: String, _us: Array) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.Defs.UPGRADES[k]
	var n: int = w.players[0].up(k)
	var most := int(d.get("levels", 1))
	if n >= most or w.players[0].busy_ups.has(k):
		return _gone(d.k)
	var cost: Array = w.up_cost(0, k)
	return {"id": k, "pic": Brush.icon(d.icon), "k": d.k, "name": d.name + (" " + "I".repeat(n + 1) if most > 1 else ""), "text": d.text, "cost": cost, "time": d.time,
		"badge": "I".repeat(n + 1) if most > 1 else "", "err": w.research_error(0, k), "learn": true, "poor": w.can_pay(0, cost) != "", "act": func() -> void: play.orders.research(k)}
