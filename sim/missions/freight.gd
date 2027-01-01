extends "res://sim/missions/mission.gd"
## Night Freight: trains of the Blight cross the map on two tracks. Stop them; who lets too many through has lost. docs/missions.md

var rolling: Array = [] # {id, n, cars: [ids], left: how many are still to come in, dir, mail}
var next := 0 # the next train, in the order of the data
var next_mail := 0
var next_wave := 0
var stopped := 0
var escaped := 0
var dens: Array = [] # [id, where] of the Blight's halls at the start
var _warned_of := -1
var _gathered := 0


func lives(w: RefCounted) -> int:
	return int(d.lives[w.difficulty])


func _begin(w: RefCounted) -> void:
	bonus_of = d.mails.size()
	if not d.has("houses"):
		d["houses"] = _bases(w)
	for q: Array in d.houses:
		var h: RefCounted = w.spawn(q[0], 2, Vector2(q[1], q[2]))
		if q[0] == "blight_hall":
			dens.append([h.id, h.pos])
	foe.halls = foe.standing(w)
	for q: Array in d.posts:
		foe.guard(w, q[2] * float(w.diff.camp), q[3], Vector2(q[0], q[1]))
	say(w, "Night Freight: stop the trains", "start", Vector2.ZERO)


## What the Blight owns: round each hall the map gives it a hut and a shop, and the spines and spores of the map.
func _bases(w: RefCounted) -> Array:
	var e: Dictionary = w.map.enemy
	var out: Array = []
	for h: Array in e.halls:
		out.append_array([["blight_hall", h[0] + 0.5, h[1] + 0.5], ["blight_hut", h[0] + 9.5, h[1] + 3.5], ["blight_shop", h[0] + 8.5, h[1] - 5.5]])
	for q: Array in e.spines:
		out.append(["blight_spine", q[0], q[1]])
	for q: Array in e.spores:
		out.append(["blight_spore", q[0], q[1]])
	return out


## When a wave has to set off to be there at its time: [second, which, share]. Asked every second, as new halls change the way.
func _due(w: RefCounted) -> bool:
	var q: Array = d.waves[next_wave]
	var at: Array = w.map.waves[int(q[1])].from
	return w.tick / TICK >= int(q[0]) - march(w, Vector2(at[0], at[1]))


func _second(w: RefCounted) -> void:
	var s: int = w.tick / TICK
	if next_wave < d.waves.size() and _due(w):
		var q: Array = d.waves[next_wave]
		_send(w, int(q[1]), int(q[0]) / 60.0, q[2] if q.size() > 2 else 1.0)
		next_wave += 1
	if next < d.trains.size():
		var t: Dictionary = d.trains[next]
		if _warned_of < next and s >= int(t.at) - int(d.warn):
			_warned_of = next
			say(w, "A train in %d seconds, on the %s track" % [int(t.at) - s, _side(t.track)], "train", _gate(w, t.track), true)
			w.emit("goals", Vector2.ZERO)
		if s >= int(t.at):
			_start(w, t, next, false)
			next += 1
	if next_mail < d.mails.size() and s >= int(d.mails[next_mail].at):
		_start(w, d.mails[next_mail], next_mail, true)
		next_mail += 1
	for t: Dictionary in rolling.duplicate():
		_watch(w, t)
	if w.state == "playing" and next >= d.trains.size() and rolling.all(func(t: Dictionary) -> bool: return t.mail):
		say(w, "The last train is stopped", "won", Vector2.ZERO)
		finish(w, "won")


## A raid is a share of a wave, for the quiet between two others.
func _send(w: RefCounted, from: int, minute: float, share: float) -> void:
	var q: Array = w.map.waves[from].from
	var at := Vector2(q[0], q[1])
	var points: float = foe.budget(w, minute) * share
	# easier games: most of it goes where the army fights, not to the houses; small raids all of it, and only the first comes whole
	var home: float = float(d.home[w.difficulty]) if next_wave > 0 else 1.0
	if home < 1.0:
		if share < 1.0:
			home = 0.0
		var spot: Array = d.gather[_gathered % d.gather.size()]
		_gathered += 1
		var g: Dictionary = foe.muster(w, Foe.GATHER, foe.buy(w, points * (1.0 - home), minute), at)
		g.at = Vector2(spot[0], spot[1])
		g["waits"] = true
		if home == 0.0:
			say(w, "The Blight gathers at the %s track" % ("upper" if absf(spot[1] - w.map.tracks[0][0][1]) < absf(spot[1] - w.map.tracks[1][0][1]) else "lower"), "wave", g.at, true)
	if home > 0.0:
		foe.wave(w, points * home, minute, at)
		say(w, "%s on your base in about %d seconds" % ["An attack" if share == 1.0 else "A small raid", roundi(march(w, at) / 10.0) * 10], "wave", at, true)


static func _side(track: int) -> String:
	return "upper" if track == 0 else "lower"


## Where a track comes in, just inside the map.
func _gate(w: RefCounted, track: int) -> Vector2:
	return Vector2(w.map.tracks[track][0][0] - 1.5, w.map.tracks[track][0][1])


func _start(w: RefCounted, t: Dictionary, n: int, mail: bool) -> void:
	var more: float = t.get("more", {}).get(w.difficulty, 1.0) # the last ones, where the army is full by then
	var at := _gate(w, t.track) + Vector2(8.5, 0) # in the tunnel, where nobody sees it
	var end := Vector2(w.map.tracks[t.track][1][0] - 7.0, at.y)
	var u := _put(w, "night_mail" if mail else "tank_train", at, {"t": "rail", "p": end, "v": (at.x - end.x) / float(t.get("cross", d.cross))}, t.hp * float(d.hp[w.difficulty]) * more)
	u.tag = "mail" if mail else "train"
	rolling.append({"id": u.id, "n": n, "cars": [], "left": int(t.get("cars", 0)), "at": at, "end": end, "mail": mail})
	if mail:
		say(w, "Bonus: the night mail is on the %s track, and it is fast" % _side(t.track), "mail", at)
	else:
		say(w, "Train %d of %d is rolling on the %s track" % [n + 1, d.trains.size(), _side(t.track)], "rolling", at, true)
		var minute: float = w.tick / float(TICK) / 60.0
		if t.guard > 0:
			foe.escort(w, t.guard * float(w.diff.budget) * more, minute, u, at + Vector2(-11.5, 3))
	w.emit("goals", Vector2.ZERO)


func _put(w: RefCounted, kind: String, at: Vector2, o: Dictionary, hp: float) -> RefCounted:
	var u: RefCounted = w.spawn(kind, 2, at)
	u.pos = at
	u.was = at
	u.home = at
	u.face = (Vector2(o.p) - at).angle()
	u.hp_max = hp
	u.hp = hp
	u.orders = [o]
	return u


func _step(w: RefCounted) -> void:
	if w.tick % 4 != 0:
		return
	for t: Dictionary in rolling: # the cars come in one after the other
		var u: RefCounted = w.unit(t.id)
		var back: float = d.hitch + d.gap * t.cars.size()
		if t.left > 0 and u != null and u.pos.distance_to(t.at) >= back:
			var car := _put(w, "train_car", t.at, {"t": "rail", "p": t.end, "v": u.orders[0].v, "lead": u.id, "gap": back}, u.hp_max * 0.2)
			car.tag = "car"
			t.cars.append(car.id)
			t.left -= 1


func _watch(w: RefCounted, t: Dictionary) -> void:
	var u: RefCounted = w.unit(t.id)
	if u != null and not t.mail:
		foe.join(w, u)
	if u == null or u.hp <= 0.0 or not u.orders.is_empty():
		return
	rolling.erase(t)
	for id: int in [t.id] + t.cars:
		if w.unit(id) != null:
			w.gone(w.unit(id))
	if t.mail:
		say(w, "The night mail got away", "mail", u.pos)
	else:
		escaped += 1
		var left := lives(w) - escaped
		say(w, "A train got through. " + ("%d more and it is over" % left if left > 0 else "That was one too many"), "escaped", u.pos, true)
		if left <= 0:
			finish(w, "lost")
	w.emit("goals", Vector2.ZERO)


func fell(w: RefCounted, u: RefCounted, tag: String) -> void:
	if tag == "car":
		pay(w, d.pays.car)
		return
	if not tag in ["train", "mail"]:
		return
	for t: Dictionary in rolling.duplicate():
		if t.id != u.id:
			continue
		rolling.erase(t)
		for id: int in t.cars: # what is still coupled to it burns with it and pays nothing
			var car: RefCounted = w.unit(id)
			if car != null and car.hp > 0.0:
				car.tag = ""
				w.kill(car, null)
	if tag == "mail":
		bonus += 1
		pay(w, d.pays.mail)
		say(w, "Bonus: the night mail is ours, +%d ore, +%d oil" % d.pays.mail, "mail", u.pos)
	else:
		stopped += 1
		pay(w, d.pays.train)
		say(w, "Train stopped, +%d ore, +%d oil" % d.pays.train, "stopped", u.pos)
	w.emit("goals", Vector2.ZERO)


func goals(w: RefCounted) -> Array:
	var s: float = w.tick / float(TICK)
	var list: Array = [
		{"text": "Stop the trains", "progress": "%d/%d" % [stopped, d.trains.size()], "state": "done" if w.state == "won" else "open"},
		{"text": "Let fewer than %d through" % lives(w), "progress": str(escaped), "state": "failed" if escaped >= lives(w) else "done" if w.state == "won" else "open"},
		{"text": "Catch the night mail", "progress": "%d/%d" % [bonus, bonus_of], "bonus": true, "state": "done" if bonus == bonus_of else "open"}]
	var clocks: Array = []
	if next < d.trains.size():
		clocks.append({"text": "Next train, %s track" % _side(d.trains[next].track), "seconds": d.trains[next].at - s, "bad": true})
	return [list, clocks]


func marks(w: RefCounted) -> Array:
	var out: Array = []
	for t: Dictionary in rolling:
		var u: RefCounted = w.unit(t.id)
		if u != null:
			out.append({"what": "mail" if t.mail else "train", "p": u.pos, "life": u.hp / u.hp_max})
	if next < d.trains.size() and _warned_of == next:
		out.append({"what": "gate", "p": _gate(w, d.trains[next].track), "life": 1.0})
	return out


## The two dens, for the minimap: {id, name, p, kind, alive, active: being fought for, life}.
func strongholds(w: RefCounted) -> Array:
	return dens.map(func(q: Array) -> Dictionary:
		var h: RefCounted = w.unit(q[0])
		var up: bool = h != null and h.hp > 0.0
		return {"id": q[0], "name": "Blight Den", "p": q[1], "kind": "place", "alive": up, "active": up and h.hit_tick > 0 and w.tick - h.hit_tick < 10 * TICK, "life": h.hp / h.hp_max if up else 0.0})


func print_of() -> Array:
	return super() + [next, next_mail, next_wave, stopped, escaped, rolling.size()]
