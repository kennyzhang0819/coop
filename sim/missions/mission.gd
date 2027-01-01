extends RefCounted
## What every mission has: its numbers (data/missions/<id>.json), objectives and clocks for the HUD, what it says, how it ends.
## A mission extends this and fills in _begin, _second, fell and goals. It gets the world with every call and keeps none of it, or
## neither would ever be freed.

const Defs := preload("res://sim/defs.gd")
const Foe := preload("res://sim/missions/foe.gd")
const TICK := Defs.TICK

var id := ""
var d := {}
var foe: Foe
var score := {} # from the end on: see finish()
var bonus := 0
var bonus_of := 0


static func make(what: String) -> RefCounted:
	var m: RefCounted = load("res://sim/missions/%s.gd" % what).new()
	m.id = what
	m.d = Defs.read("res://data/missions/%s.json" % what)
	return m


func begin(w: RefCounted) -> void:
	foe = Foe.new(w)
	_begin(w)
	w.emit("goals", Vector2.ZERO)


func step(w: RefCounted) -> void:
	foe.step(w)
	_step(w)
	if w.tick % TICK == 0:
		_second(w)
		if w.state == "playing" and not w._houses.any(func(u: RefCounted) -> bool: return u.owner == 0 and u.hp > 0.0 and u.d.get("hall", false)):
			say(w, "Your last hall has fallen", "hall", Vector2.ZERO, true)
			finish(w, "lost")


## Objectives and clocks as view/hud/goals.gd takes them: [[{text, state, progress, bonus}], [{text, seconds, bad}]]. Asked again at
## every event `goals`.
func goals(_w: RefCounted) -> Array:
	return [[], []]


## What the minimap shows besides what one sees: [{what, p, life}].
func marks(_w: RefCounted) -> Array:
	return []


## Somebody died; `tag` is what the mission called him.
func fell(_w: RefCounted, _t: RefCounted, _tag: String) -> void:
	pass


## All of its state that decides how it goes on, for World.print_of.
func print_of() -> Array:
	return [bonus, foe.groups.size()]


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
