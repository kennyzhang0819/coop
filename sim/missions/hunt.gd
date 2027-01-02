extends "res://sim/missions/mission.gd"
## The Long Hunt: a run of a quarter of an hour, stronghold by stronghold to a heart, while waves go for the hall. docs/missions.md

var next := 0
var _warned := -1


func _begin(w: RefCounted) -> void:
	say(w, "%s: break the strongholds" % d.name, "start", Vector2.ZERO)


func _fortified(_w: RefCounted) -> void:
	bonus_of = holds.all.size()


## When the next wave sets off, and what it is worth: after the last of the JSON ever more.
func _wave(n: int) -> Array:
	var last: Array = d.waves[-1]
	var over: int = n - d.waves.size() + 1
	return d.waves[n] if over <= 0 else [last[0] + over * int(d.again), last[1] * (1.0 + 0.5 * over)]


func _gate(w: RefCounted) -> Vector2:
	return w.near_free(at(w, d.from[0], d.from[1], d.from[2]))


func _second(w: RefCounted) -> void:
	var s: int = w.tick / TICK
	var q := _wave(next)
	if _warned < next and s >= int(q[0]) - int(d.warn):
		_warned = next
		say(w, "An attack on your hall in %d seconds" % roundi(int(q[0]) - s + march(w, _gate(w))), "assault", _gate(w), true)
		w.emit("goals", Vector2.ZERO)
	if s >= int(q[0]):
		var g: Dictionary = foe.wave(w, float(q[1]) * float(w.diff.budget) / 0.65 * w.waves, s / 60.0, _gate(w))
		g.uid = 10000 + next
		next += 1
		w.emit("goals", Vector2.ZERO)


func held(w: RefCounted, h: Dictionary) -> void:
	bonus = holds.taken()
	w.emit("goals", Vector2.ZERO)
	if h.size == "heart":
		say(w, "The heart is broken", "won", h.at)
		finish(w, "won")


func fell(w: RefCounted, u: RefCounted, tag: String) -> void:
	if tag == "boss":
		bosses.fell(w, u)


func goals(w: RefCounted) -> Array:
	var heart: Dictionary = holds.all[-1]
	return [[
		{"text": "Take the heart", "state": "done" if heart.taken else "open"},
		{"text": "Keep your hall standing", "state": {"won": "done", "lost": "failed"}.get(w.state, "open")},
		{"text": "Take every stronghold", "progress": "%d/%d" % [bonus, bonus_of], "bonus": true, "state": "done" if bonus == bonus_of else "open"}],
		[{"text": "Next attack sets out", "seconds": _wave(next)[0] - w.tick / float(TICK), "bad": true}]]


func _announced(w: RefCounted) -> Array:
	if _warned < next:
		return []
	var hall: RefCounted = w.nearest_hall(_gate(w), 0)
	return [{"id": 10000 + next, "p": _gate(w), "to": hall.pos if hall != null else _gate(w), "strength": clampi(next + 1, 1, 3), "n": 0, "when": maxf(0.0, _wave(next)[0] - w.tick / float(TICK)), "home": true}]


func print_of() -> Array:
	return super() + [next]
