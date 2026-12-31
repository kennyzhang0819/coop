extends MultiMeshInstance3D
## The ground beasts like, from `world.moss_map`: patches of 8 by 8 metres that follow the land, only where there is moss.

const SIDE := 8
const SPREADS := 2.2 # seconds from one look of the sim to the next

var mat := ShaderMaterial.new()
var patches := 0
var _map := PackedByteArray()
var _tex: Array[ImageTexture] = []
var _at := 1.0
var _was: PackedByteArray


func _init(_fx: Node3D) -> void:
	mat.shader = load("res://view/shaders3d/fx_moss.gdshader")
	material_override = mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var p := PlaneMesh.new()
	p.size = Vector2(SIDE, SIDE)
	p.subdivide_width = SIDE * 2 - 1
	p.subdivide_depth = SIDE * 2 - 1
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = p
	custom_aabb = AABB(Vector3(-60, -20, -60), Vector3(420, 80, 420))
	multimesh.custom_aabb = custom_aabb
	visible = false


func show_all(world: RefCounted, now: float, delta: float) -> void:
	if _tex.is_empty():
		_was = world.moss_map.duplicate()
		_map = _was
		for i in 2:
			_tex.append(ImageTexture.create_from_image(_picture(world, _map)))
		_lay(world)
		_hand()
	elif _map != world.moss_map:
		_was = _map
		_map = world.moss_map.duplicate()
		_tex.reverse()
		_tex[1].update(_picture(world, _map))
		_at = 0.0
		_lay(world)
		_hand()
	_at = minf(1.0, _at + delta / SPREADS)
	mat.set_shader_parameter("moss_mix", _at)
	mat.set_shader_parameter("now", now)


func _hand() -> void:
	mat.set_shader_parameter("moss_was", _tex[0])
	mat.set_shader_parameter("moss_now", _tex[1])


func _picture(world: RefCounted, map: PackedByteArray) -> Image:
	var b := PackedByteArray()
	b.resize(map.size())
	var i := map.find(1)
	while i >= 0:
		var end := map.find(0, i)
		if end < 0:
			end = map.size()
		for k in range(i, end):
			b[k] = 255
		i = map.find(1, end) if end < map.size() else -1
	return Image.create_from_data(world.size.x, world.size.y, false, Image.FORMAT_L8, b)


## Patches where there is moss now or was a moment ago, and where its edge reaches.
func _lay(world: RefCounted) -> void:
	var w: int = world.size.x
	var near := {}
	for map: PackedByteArray in [_map, _was]:
		var i := map.find(1)
		while i >= 0: # from each stretch of moss in a row to the next
			var y := i / w
			var end := map.find(0, i)
			if end < 0 or end > (y + 1) * w:
				end = (y + 1) * w
			for cy in range(maxi(0, y - 1) / SIDE, (y + 1) / SIDE + 1):
				for cx in range(maxi(0, i - y * w - 1) / SIDE, (end - y * w) / SIDE + 1):
					near[Vector2i(cx, cy)] = true
			i = map.find(1, end) if end < map.size() else -1
	var list: Array[Vector2i] = []
	for c: Vector2i in near:
		if c.x * SIDE < w and c.y * SIDE < world.size.y:
			list.append(c * SIDE)
	patches = list.size()
	visible = patches > 0
	multimesh.instance_count = patches
	for i in patches:
		multimesh.set_instance_transform(i, Transform3D(Basis(), Vector3(list[i].x + SIDE / 2.0, 0, list[i].y + SIDE / 2.0)))
