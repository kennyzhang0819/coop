extends RefCounted
## How a train ends: the engine comes off the track, the cars run into it one after the other, each with a clip of its own, and the wreck
## lies for a while before it sinks. What happens when is in the clips (`hits` in their facts); docs/effects.md, The derailing.

const Hd := preload("res://view/hd.gd")
const LIES := 10.0 # seconds the wreck lies once its clip is over
const SINKS := 1.6
const PILE := 5 # cars that have a clip of their own, then from the third again
const TRAIN := 34.0 # cells, no car is further behind its engine

var wrecks: Array = [] # {n, bones, art, clip, born, hits, id}, for the effects
var now := 0.0 # seconds, told by units3d.gd; `born` is in these
var _last := {} # the engine that fell last: {at, way, tick}


## Which clip: an engine falls to one side or the other, a car by its place behind an engine that fell in the same tick, else by what killed it.
func end_of(o: Dictionary, id: int, tick: int, how: String) -> String:
	var at := Vector2(o.n.position.x, o.n.position.z)
	var way := Vector2.from_angle(-o.n.rotation.y)
	if o.play.has_animation("wreck1"):
		if not _last.is_empty() and tick - int(_last.tick) <= 2 and absf((_last.at - at).cross(_last.way)) < 2.0:
			var behind: float = (_last.at - at).dot(_last.way)
			if behind > 0.0 and behind < TRAIN:
				var n := maxi(1, roundi(behind / 4.4))
				return "wreck%d" % (n if n <= PILE else 3 + (n - 3) % (PILE - 2))
		return {"blast": "death2", "burn": "death3"}.get(how, "death")
	_last = {"at": at, "way": way, "tick": tick}
	return "death2" if id % 2 == 1 and o.play.has_animation("death2") else "death"


## Once its clip is chosen: it is kept in the list, lies, sinks and goes.
func lay(o: Dictionary, id: int, clip: String) -> void:
	var facts: Dictionary = Hd.facts[o.art].clips.get(clip, {}) if Hd.has(o.art) else {}
	var all: Array = o.n.find_children("*", "Skeleton3D", true, false)
	var wreck := {"n": o.n, "bones": all[0] if not all.is_empty() else null, "art": o.art, "clip": clip, "born": now, "hits": facts.get("hits", []), "id": id}
	wrecks.append(wreck)
	var t: Tween = o.n.create_tween()
	t.tween_interval(o.play.get_animation(clip).length + LIES)
	t.tween_property(o.n, "position:y", o.n.position.y - 3.0, SINKS).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	t.tween_callback(func() -> void:
		wrecks.erase(wreck)
		o.n.queue_free())


## Where a bone of a wreck is now.
func place(wreck: Dictionary, bone: String) -> Vector3:
	if not is_instance_valid(wreck.n):
		return Vector3.INF
	var s: Skeleton3D = wreck.bones
	var i := s.find_bone(bone) if s != null else -1
	return wreck.n.global_position if i < 0 else (s.global_transform * s.get_bone_global_pose(i)).origin

