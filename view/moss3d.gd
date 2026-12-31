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
		b[i] = 255
		i = map.find(1, i + 1)
	return Image.create_from_data(world.size.x, world.size.y, false, Image.FORMAT_L8, b)


## Patches where there is moss now or was a moment ago, and where its edge reaches.
func _lay(world: RefCounted) -> void:
	var w: int = world.size.x
	var h: int = world.size.y
	var list: Array[Vector2i] = []
	for y in range(0, h, SIDE):
		for x in range(0, w, SIDE):
			var any := false
			for cy in range(maxi(0, y - 1), mini(h, y + SIDE + 1)):
				var row := maxi(0, x - 1) + cy * w
				var end := mini(w, x + SIDE + 1) + cy * w
				var a := _map.find(1, row)
				var b := _was.find(1, row)
				if (a >= 0 and a < end) or (b >= 0 and b < end):
					any = true
					break
			if any:
				list.append(Vector2i(x, y))
	patches = list.size()
	visible = patches > 0
	multimesh.instance_count = patches
	for i in patches:
		multimesh.set_instance_transform(i, Transform3D(Basis(), Vector3(list[i].x + SIDE / 2.0, 0, list[i].y + SIDE / 2.0)))
