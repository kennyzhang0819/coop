extends "res://view/art_map.gd"
## The land of art_map.gd without its scene: for a map that has a look file.

const DIR := "res://data/art_maps/"


## The look file of a map, or nothing if there is none or it was made for another map of that name.
static func file_of(name: String, cells: Dictionary) -> Dictionary:
	if name == "small":
		name = "foundry"
	var path := DIR + name + ".look.json"
	if not FileAccess.file_exists(path):
		return {}
	if FileAccess.file_exists(DIR + name + ".json") and read(DIR + name + ".json").size != cells.size:
		return {}
	var its := read(path)
	return its if its.has("listed") else {}


static func make(name: String, cells: Dictionary, smooth: bool) -> Node3D:
	var its := file_of(name, cells)
	if its.is_empty():
		return null
	var n: Node3D = load("res://view/demo/land_hd.gd").new()
	n.map = cells
	n.look = its
	return n if n._try(name, smooth) else null


## As begin() of art_map.gd.
func _try(name: String, smooth: bool) -> bool:
	for k: String in ["bridge", "paths", "tracks"]:
		if not map.has(k):
			map[k] = []
	Kit.smooth = smooth
	stage = self
	look.merge(Looks.ALL.get(name, Looks.ALL.trains))
	look.merge(TONES["smooth" if smooth else "detailed"], true)
	look.merge({"deep": -11.0, "tall": 2.4, "wall": "beds", "paths": map.paths, "worn": [], "units": 1.0,
		"pads": map.starts.map(func(q: Array) -> Vector2: return Vector2(q[0], q[1]))}, true)
	ground = Ground.new(map, look)
	_build()
	return air != null


func env() -> Environment:
	return air.light.env


func _ready() -> void:
	pass


func _unhandled_input(_e: InputEvent) -> void:
	pass
