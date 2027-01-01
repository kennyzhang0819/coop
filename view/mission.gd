extends RefCounted
## What the player is told of a mission: its goals at the upper left, a train announced in large letters with a mark on the minimap and at the
## edge of the screen, the numbers of the last page. All of it is read from the sim (docs/sim.md, Missions); in the sandbox there is nothing.

const Brush := preload("res://view/hud/brush.gd")

var play: Node
var _was := [] # the goals as they were last handed on
var _shown := false


func _init(p: Node) -> void:
	play = p


func begin() -> void:
	_was = []
	_shown = false


func on() -> bool:
	return play.world != null and play.world.get("goals") is Array and not play.world.goals.is_empty()


## Before every drawing; hands the goals on only when something changed or a time runs.
func update() -> void:
	if not on():
		if _shown:
			play.hud.goals.clear()
			_shown = false
		return
	var w: RefCounted = play.world
	var now: Array = w.goals.map(func(g: Dictionary) -> Array: return [g.state, g.get("now", 0), g.get("until", 0)])
	if _shown and now == _was:
		return
	_was = now
	_shown = true
	play.hud.goals.put(w.goals.map(_goal))


func _goal(g: Dictionary) -> Dictionary:
	var w: RefCounted = play.world
	var out := {"text": g.text, "state": g.state, "bonus": g.get("bonus", false), "bad": g.get("bad", false)}
	if g.get("of", 0) > 0:
		out.progress = "%d/%d" % [g.get("now", 0), g.of]
	if g.get("until", 0) > w.tick:
		out.seconds = (g.until - w.tick) * w.DT
	return out


## The lines of the last page: [[words, number]].
func score() -> Array:
	var all: Variant = play.world.get("score") if play.world != null else null
	return all.map(func(q: Dictionary) -> Array: return [q.text, str(q.value)]) if all is Array else []


## A train is announced before it comes, where and when; that one was stopped or got through is said as it happens.
func heard(e: Dictionary) -> void:
	var hud: CanvasLayer = play.hud
	match e.e:
		"train_coming":
			var s := maxi(0, int(round(e.get("in", 0.0))))
			hud.over.announce("A train is coming", "%s, in %d s" % [side(e.pos), s] if s > 0 else side(e.pos), Brush.icon("train"), Brush.WARN)
			play.ping(e.pos, Brush.WARN, "train", 10.0)
			play.note(e.pos)
		"train_in":
			play.ping(e.pos, Brush.BAD, "train", 8.0)
			play.note(e.pos)
		"train_down":
			hud.over.announce("Train stopped", "", Brush.icon("train"), Brush.GOOD)
			play.note(e.pos)
		"train_through":
			hud.over.announce("A train got through", "", Brush.icon("train"), Brush.BAD)
			play.ping(e.pos, Brush.BAD, "train", 5.0)
		"goal":
			if e.get("state", "") == "done":
				for g: Dictionary in play.world.goals:
					if g.id == e.get("id", ""):
						hud.tell(g.text + ": done", Brush.icon("bell"), Brush.GOOD, e.pos)


## Where on the map that is, in words.
func side(p: Vector2) -> String:
	var q: Vector2 = p / Vector2(play.world.size) - Vector2(0.5, 0.5)
	if absf(q.x) >= absf(q.y):
		return "From the west" if q.x < 0.0 else "From the east"
	return "From the north" if q.y < 0.0 else "From the south"
