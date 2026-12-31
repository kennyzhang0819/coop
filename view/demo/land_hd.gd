extends "res://view/art_map.gd"
## The land of art_map.gd without its scene: for a map that has a look file.

const DIR := "res://data/art_maps/"


static func make(name: String, cells: Dictionary) -> Node3D:
	var path := DIR + name + ".look.json"
	if not FileAccess.file_exists(path):
		return null
	var its := read(path)
	if its.is_empty() or not its.has("listed"):
		return null
	var n: Node3D = load("res://view/demo/land_hd.gd").new()
	n.map = cells
	n.look = its
	return n if n._try() else null


func _try() -> bool:
	for k: String in ["bridge", "paths", "tracks"]:
		if not map.has(k):
			map[k] = []
	var more := {"deep": -11.0, "tall": 2.4, "wall": "beds", "tint_low": Color(0.83, 0.81, 0.82), "tint_high": Color(0.78, 0.87, 0.97),
		"pads": map.starts.map(func(q: Array) -> Vector2: return Vector2(q[0], q[1])), "paths": map.paths, "worn": []}
	look.merge(more)
	ground = Ground.new(map, look)
	_build()
	return air != null


func env() -> Environment:
	for w: WorldEnvironment in air.find_children("*", "WorldEnvironment", true, false):
		return w.environment
	return Environment.new()


func _ready() -> void:
	pass


func _process(_delta: float) -> void:
	pass


func _unhandled_input(_e: InputEvent) -> void:
	pass
