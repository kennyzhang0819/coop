extends "res://sim/missions/mission.gd"
## What every mode with one hero has: the hero, at most four skills, and a tree bought with what kills pay. A mode extends this, calls
## super() in _begin, _step, _second and fell, and says where the hero rises (`rise_at`). Numbers: data/heroes.json. docs/heroes.md

const KEYS: Array[String] = ["q", "w", "e", "r"]


func _begin(_w: RefCounted) -> void:
	pass
