extends RefCounted
## What every mission has: its numbers (data/missions/<id>.json), objectives and clocks for the HUD, what it says, how it ends.
## A mission extends this and fills in _begin, _second, fell and goals. It gets the world with every call and keeps none of it, or
## neither would ever be freed.

const Defs := preload("res://sim/defs.gd")
const Foe := preload("res://sim/missions/foe.gd")
const Bosses := preload("res://sim/missions/bosses.gd")
const Holds := preload("res://sim/missions/holds.gd")
const TICK := Defs.TICK

var id := ""
var d := {}
var foe: Foe
var bosses := Bosses.new()
var holds := Holds.new()
var bite := 0.0 # of a hero's health, for each point of an enemy's damage: the least a hit takes from him
var score := {} # from the end on: see finish()
var bonus := 0
var bonus_of := 0
var _later: Array = [] # what is said in a while: [tick, text, k, at, bad, note]


static func make(what: String) -> RefCounted:
	var m: RefCounted = load("res://sim/missions/%s.gd" % what).new()
	m.id = what
	m.d = Defs.read("res://data/missions/%s.json" % what)
	return m


func begin(w: RefCounted) -> void:
	foe = Foe.new(w)
	_begin(w)
	var fixed: Array = d.get("holds", []) if d.get("holds", []) is Array else []
	for q: Dictionary in _of_map(w) if d.get("holds") is String else fixed: # "map": those the map has places for
		var h: Dictionary = holds.add(w, q.name, q.size, int(q.tier), at(w, q.at[0], q.at[1], q.at[2]) if q.at[0] is String else Vector2(q.at[0], q.at[1]), deg_to_rad(float(q.face)) if q.has("face") else INF)
		h.road = q.get("road", "")
		if q.has("boss"):
			holds.give_boss(w, h, q.boss, float(q.get("boss_hp", {}).get(w.difficulty, 1.0)))
	_fortified(w)
	for n: Dictionary in d.get("notes", []):
		_later.append([w.tick + Defs.ticks(n.at), n.text, "note", at(w, n.place[0], n.place[1], n.place[2]) if n.has("place") else Vector2.ZERO, false, n])
	w.emit("goals", Vector2.ZERO)


func step(w: RefCounted) -> void:
	foe.step(w)
	bosses.step(w)
	holds.step(w)
	_step(w)
	for q: Array in _later.duplicate():
		if w.tick >= q[0]:
			_later.erase(q)
			if _still(w, q[5]):
				say(w, q[1], q[2], q[3], q[4])
	if w.tick % TICK == 0:
		_second(w)
		if w.state == "playing" and _homeless(w):
			say(w, "Your last hall has fallen", "hall", Vector2.ZERO, true)
			finish(w, "lost")


## Whether that is the end: where one builds, without a hall.
func _homeless(w: RefCounted) -> bool:
	return not w._houses.any(func(u: RefCounted) -> bool: return u.owner == 0 and u.hp > 0.0 and u.d.get("hall", false))


## Objectives and clocks as view/hud/goals.gd takes them: [[{text, state, progress, bonus}], [{text, seconds, bad}]]. Asked again at
## every event `goals`.
func goals(_w: RefCounted) -> Array:
	return [[], []]


## What the minimap shows besides what one sees: [{what, p, life}].
func marks(_w: RefCounted) -> Array:
	return []


## 0 by day, 1 by night, for the light on the land.
func dark(_w: RefCounted) -> float:
	return 0.0


## Foes on their way, for the minimap: [{id, p, to, strength 1..3, n, when: seconds until they set out, home}]. An id stays from the
## announcement to the last one's fall; who is only announced stands where he will come in.
func attacks(w: RefCounted) -> Array:
	return foe.marching(w) + _announced(w)


func _announced(_w: RefCounted) -> Array:
	return []


## Bosses and strong points: [{id, name, p, kind: "boss" | "place", alive, active, life}].
func strongholds(w: RefCounted) -> Array:
	return bosses.told(w) + holds.told(w)


## A stronghold was taken.
func held(_w: RefCounted, _h: Dictionary) -> void:
	pass


## The strongholds of the map, each with what the mission's `hold_more` {name: {...}} says of it.
func _of_map(w: RefCounted) -> Array:
	return w.map.get("strongholds", []).map(func(q: Dictionary) -> Dictionary: return q.merged(d.get("hold_more", {}).get(q.name, {}), true))


## All strongholds of the JSON (`holds`) stand now.
func _fortified(_w: RefCounted) -> void:
	pass


## An ability the sim leaves to the mission, as the tolls of the bell.
func cast(_w: RefCounted, _u: RefCounted, _a: String) -> void:
	pass


## A place of the map by its name, and so much beside it. So the numbers of a mission hold when the land is changed.
static func at(w: RefCounted, place: String, dx := 0.0, dy := 0.0) -> Vector2:
	for q: Dictionary in w.map.places:
		if q.name == place:
			return Vector2(q.at[0] + dx, q.at[1] + dy)
	push_error("no place named " + place)
	return Vector2(w.size) / 2.0


## Puts up a house of the Blight there, or on the nearest firm ground with room round it.
static func stand(w: RefCounted, kind: String, p: Vector2, owner := 2) -> RefCounted:
	for i in 1600:
		var q: Vector2 = w.on_grid(kind, p + Vector2.from_angle(i * 2.39996) * 0.4 * sqrt(i))
		var r: Rect2i = w.plot(kind, q)
		if not w._clear_round(kind, q):
			continue
		var firm := true
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				firm = firm and w.land[x + y * w.size.x] in [1, 2]
		if firm:
			return w.spawn(kind, owner, q)
	push_error("no room for %s at %s" % [kind, p])
	return null


## Somebody died; `tag` is what the mission called him.
func fell(_w: RefCounted, _t: RefCounted, _tag: String) -> void:
	pass


## All of its state that decides how it goes on, for World.print_of.
func print_of() -> Array:
	return [bonus, foe.groups.size(), bosses.all.size(), holds.print_of()]


## Cells to walk from one place to another, by the land as it is.
func walk(w: RefCounted, from: Vector2, to: Vector2) -> float:
	var p: PackedVector2Array = w.astar.get_point_path(Vector2i(w.near_free(from).floor()), Vector2i(w.near_free(to).floor()))
	var far := 0.0
	for i in p.size() - 1:
		far += p[i].distance_to(p[i + 1])
	return far


## Seconds a wave needs from there to the nearest hall of the player.
func march(w: RefCounted, from: Vector2) -> float:
	var hall: RefCounted = w.nearest_hall(from, 0)
	return walk(w, from, hall.pos) / Foe.PACE if hall != null else 60.0


func say(w: RefCounted, text: String, k: String, at: Vector2, bad := false) -> void:
	w.emit("say", at, {"text": text, "k": k, "bad": bad})


func later(w: RefCounted, seconds: float, text: String, k: String, at_: Vector2, bad := false) -> void:
	_later.append([w.tick + Defs.ticks(seconds), text, k, at_, bad, {}])


## Whether a note of the JSON (`notes`: what a newcomer is told, and when) still says something new.
func _still(_w: RefCounted, _note: Dictionary) -> bool:
	return true


func pay(w: RefCounted, what: Array) -> void:
	w.players[0].ore += what[0]
	w.players[0].gas += what[1]


func finish(w: RefCounted, how: String) -> void:
	w.state = how
	var me: RefCounted = w.players[0]
	score = {"mission": d.name, "difficulty": w.difficulty, "time": w.tick / float(TICK), "killed": me.kills, "lost": me.lost, "mined": int(me.mined), "bonus": bonus, "bonus_of": bonus_of,
		"camps": w.camps.reduce(func(a: int, c: Dictionary) -> int: return a + c.times, 0)}
	w.emit("goals", Vector2.ZERO)
	w.emit("over", Vector2.ZERO)


func _begin(_w: RefCounted) -> void:
	pass


func _step(_w: RefCounted) -> void:
	pass


func _second(_w: RefCounted) -> void:
	pass
