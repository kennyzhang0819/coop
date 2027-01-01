extends RefCounted
## What the fifteen squares of the command card hold for the selection, and what each does.
## A square: {id, pic, k, name, text, act, err (why not, greyed), cost, supply, time, poor, cd (0..1 left), secs, on, badge}.

const Brush := preload("res://view/hud/brush.gd")
const Keys := preload("res://view/keys.gd")
const Houses := preload("res://view/houses.gd")
const BACK := 14
const GONE := {"id": "gone", "k": "Escape"}
# which page of the hall has a house; what is not in here is on the second
const BASIC: Array[String] = ["citadel", "archer_range", "counting_house", "safehouse", "guard_tower",
	"great_den", "brood_pit", "bone_altar", "warren", "puffer_pit", "whip_worm", "drill_nest",
	"bloomwood", "bower", "spore_house", "lattice", "pitcher_pit", "dew_still"]

var play: Node
var page := "" # basic, advanced, larvae
var _warp_top := {} # bower -> the longest wait seen, for its sweep


func _init(p: Node) -> void:
	play = p


func squares() -> Array:
	var out: Array = []
	out.resize(15)
	out.fill({})
	var us: Array = play.select.some()
	if us.is_empty() or us[0].owner != 0 or us[0].d.has("ghost") or us[0].d.has("rail"):
		return out
	var d: Dictionary = us[0].d
	if d.has("structure"):
		_house(out, us, d)
	else:
		_men(out, us, d)
	for i in 15:
		if out[i] == GONE:
			out[i] = {}
	Keys.deal(out)
	return out


## The square of a key, or {}.
func by_key(key: String) -> Dictionary:
	for s: Dictionary in squares():
		if not s.is_empty() and s.k == key:
			return s
	return {}


## In the first free cell from there to the end of the grid, then in the middle row, then anywhere; never where Back is.
func _put(out: Array, from: int, s: Dictionary) -> void:
	for at: int in range(from, BACK) + range(5, BACK) + range(0, 5):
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


# --- those who walk ---

func _men(out: Array, us: Array, d: Dictionary) -> void:
	var stays: bool = d.has("rooted") or d.speed <= 0.0
	if not stays:
		out[0] = _aim("move", "move", "M", "Move", "Units ignore enemies on the way.")
	out[1] = _common(_plain("stop", "stop", "S", "Stop", "", func() -> void: play.orders.give({"t": "stop"})), "stop")
	if not stays:
		out[2] = _common(_plain("hold", "hold", "H", "Hold Position", "Units attack only what is in range.", func() -> void: play.orders.give({"t": "hold"})), "hold")
		out[3] = _aim("patrol", "patrol", "P", "Patrol", "To a point and back, attacking what is near.")
	if d.armed:
		out[4] = _aim("amove", "attack", "A", "Attack", "A unit, or everybody on the way to a point.")
	if d.has("worker"):
		out[5] = _plain("gather", "dig", "G", "Back to Work", "To its patch or pump. Right click on ore or a pump to choose one.", func() -> void: play.orders.give({"t": "gather"}))
	for a: String in d.abilities:
		_put(out, 10, _ability(a, us))
	if d.has("auto") and d.auto.has("heal"):
		_put(out, 10, _plain("heal", "mend", "E", "Heal", "Heals who is hurt nearby.", func() -> void: play.orders.switch_auto("heal")))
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


func _houses(race: String) -> Array:
	var all: Dictionary = play.world.Defs.UNITS
	var out := BASIC.filter(func(k: String) -> bool: return all.has(k) and all[k].race == race)
	for k: String in all:
		var d: Dictionary = all[k]
		if d.race == race and d.has("structure") and d.cost[0] > 0 and not k in out:
			out.append(k)
	return out


func _to_build(k: String) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.Defs.UNITS[k]
	var miss: String = w.lacks(0, d)
	return {"id": k, "pic": Brush.kind(d.art), "k": d.k, "name": d.name, "text": Houses.text_of(w.Defs, k), "cost": d.cost, "time": d.time,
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
	if d.has("larva") and page == "larvae":
		var i := 0
		for k: String in d.makes:
			if k != "nurse":
				out[i] = _to_train(k, done)
				i += 1
		out[BACK] = _back()
		return
	if d.get("hall", false) and page in ["basic", "advanced"]:
		var i := 0
		for k: String in _houses(d.race):
			if (k in BASIC) == (page == "basic"):
				out[i] = _to_build(k)
				i += 1
		out[BACK] = _back()
		return
	if d.get("hall", false):
		out[10] = _common(_plain("basic", "building", "B", "Build", "It rises by itself, near your base.", func() -> void: page = "basic"), "build")
		out[11] = _common(_plain("advanced", "rampart", "V", "Build Advanced", "", func() -> void: page = "advanced"), "advanced")
	var next := 0
	if d.has("larva"):
		var n := 0
		for u: RefCounted in done:
			n += u.larvae
		out[0] = _plain("larvae", "lays", "S", "Larvae", "Each grows into a unit.", func() -> void: page = "larvae")
		out[0].badge = str(n)
		out[1] = _to_train("nurse", done)
		next = 5
	else:
		for k: String in d.makes:
			out[next] = _to_train(k, done)
			next += 1
		if next > 0:
			next = 5 if next <= 5 else 10
	for k: String in d.ups:
		if k == "hive2" and w.players[0].up("hive1") == 0:
			continue
		if k == "hive1" and w.players[0].up("hive1") > 0: # the second stands where the first stood
			continue
		var s := _to_learn(k, done)
		_put(out, next, s if not s.is_empty() else GONE) # what is known leaves its cell empty, and the others stay where they are
	for a: String in d.abilities:
		_put(out, 10, _ability(a, done))
	if d.armed:
		_put(out, 0, _common(_plain("stop", "stop", "S", "Stop", "", func() -> void: play.orders.give({"t": "stop"})), "stop"))
		_put(out, 0, _aim("amove", "attack", "A", "Attack", "An enemy in range."))
	if not play.orders.aim.is_empty():
		out[BACK] = _plain("back", "cancel", "Escape", "Cancel", "", func() -> void: play.orders.quit_aim())
	elif us.any(func(u: RefCounted) -> bool: return not u.queue.is_empty()):
		out[BACK] = _plain("cancel", "cancel", "Escape", "Cancel Last", "The whole cost comes back.", play.orders.cancel_last)


func _to_train(k: String, us: Array) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.Defs.UNITS[k]
	var n := 2 if d.has("pair") else 1
	var miss: String = w.lacks(0, d)
	var cost: Array = [d.cost[0] * n, d.cost[1] * n]
	var s := {"id": k, "pic": Brush.kind(d.art), "k": d.k, "name": d.name + (" x2" if n == 2 else ""), "text": d.text, "cost": cost, "supply": d.supply * n, "time": d.time,
		"err": "Needs " + w.name_of(miss) if miss != "" else "", "poor": w.can_pay(0, cost) != "", "on": play.orders.aim.get("k", "") == k,
		"act": func() -> void: play.orders.train(k), "more": "Shift: five at once"}
	if us[0].d.has("warps"):
		s.act = func() -> void: play.orders.take_aim({"t": "warp", "k": k})
		s.more = "Grows where you point. Shift: several"
		var ready: int = w.warps_ready(0)
		if ready > 0:
			s.badge = str(ready)
		elif s.err == "":
			var low := INF
			var top := 1.0
			for u: RefCounted in us:
				_warp_top[u.id] = maxf(u.warp_t, _warp_top.get(u.id, 0.0)) if u.warp_t > 0.0 else 0.0
				if u.warp_t < low:
					low = u.warp_t
					top = maxf(1.0, _warp_top[u.id])
			s.err = "No Bower is ready"
			s.secs = low
			s.cd = low / top
	return s


func _to_learn(k: String, _us: Array) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.Defs.UPGRADES[k]
	var n: int = w.players[0].up(k)
	var most := int(d.get("levels", 1))
	if n >= most or w.players[0].busy_ups.has(k):
		return {}
	var cost: Array = w.up_cost(0, k)
	return {"id": k, "pic": Brush.icon(d.icon), "k": d.k, "name": d.name + (" " + "I".repeat(n + 1) if most > 1 else ""), "text": d.text, "cost": cost, "time": d.time,
		"badge": "I".repeat(n + 1) if most > 1 else "", "err": w.research_error(0, k), "poor": w.can_pay(0, cost) != "", "act": func() -> void: play.orders.research(k)}
