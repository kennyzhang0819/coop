extends RefCounted
## The stones of the ground as flat bodies, and its tufts, each exactly over the one that is drawn in the picture below: sharp however near
## one looks, and gone from far, where the picture is enough. Written by tools/hd_map/painted/bodies.py. See docs/painted.md, From near.

const Kit := preload("res://view/hd/kit.gd")
const WIDE := 16.0 # metres of a region
const FAR := 58.0 # from the camera to its middle; the game stands at 34
const UP := 0.008
const HIGH := 0.030 # marks lie at 0.07 (marks3d.gd)
const DEEP: Array[float] = [0.0, 0.045, 0.165]

var node := Node3D.new()
var materials: Array[ShaderMaterial] = []
var stones := 0
var tufts := 0
var _art: String
var _ground: RefCounted


func _init(art: String, ground: RefCounted) -> void:
	_art = art
	_ground = ground
	node.name = "stones"


## Numbers alone, on all cores: [[first region -> arrays of stones], [region -> arrays of tufts]].
func build() -> Array:
	var path := Kit.DIR + _art + "stones.bin"
	if not FileAccess.file_exists(path):
		return []
	var f := FileAccess.get_file_as_bytes(path)
	var raw := f.slice(4).decompress(f.decode_u32(0), FileAccess.COMPRESSION_DEFLATE)
	var of := {} # region -> where its stones begin in `raw`
	var at := 4
	stones = raw.decode_u32(0)
	for i in stones:
		var key := Vector2i((Vector2(raw.decode_float(at), raw.decode_float(at + 4)) / WIDE).floor())
		if not of.has(key):
			of[key] = PackedInt32Array()
		of[key].append(at)
		at += 24 + raw[at + 20] * 10
	return [_all(of, _stones.bind(raw)), _all(_tuft_places(), _tufts)]


## Height of the floor: where nobody walks (a nook, the strip by a cliff) that of the nearest place where one does.
func _floor(p: Vector2, near := Vector2.INF) -> float:
	if _ground.cell(floori(p.x), floori(p.y)) != 0:
		return _ground.height_at(p)
	if near != Vector2.INF and _ground.cell(floori(near.x), floori(near.y)) != 0:
		return _ground.height_at(near)
	for q in range(1, 9):
		for d: Vector2 in [Vector2(q, 0), Vector2(-q, 0), Vector2(0, q), Vector2(0, -q), Vector2(q, q), Vector2(-q, q), Vector2(q, -q), Vector2(-q, -q)]:
			if _ground.cell(floori(p.x + d.x), floori(p.y + d.y)) != 0:
				return _ground.height_at(p + d)
	return 0.0


func _all(of: Dictionary, make: Callable) -> Dictionary:
	var keys := of.keys()
	var out := []
	out.resize(keys.size())
	if not keys.is_empty():
		WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(func(n: int) -> void: out[n] = make.call(of[keys[n]]), keys.size(), -1, true, "stones"))
	var done := {}
	for n in keys.size():
		done[keys[n]] = out[n]
	return done


func _stones(of: PackedInt32Array, raw: PackedByteArray) -> Array:
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var col := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var idx := PackedInt32Array()
	for at: int in of:
		var mid := Vector2(raw.decode_float(at), raw.decode_float(at + 4))
		var turn := raw.decode_float(at + 8)
		var scale := raw.decode_float(at + 12) * 0.25
		var tone := Color8(raw[at + 16], raw[at + 17], raw[at + 18])
		var sunk := raw[at + 22] == 255
		var lean := Vector2.from_angle(raw[at + 23] / 255.0 * TAU) * (0.0 if sunk else raw[at + 22] / 800.0)
		var metal := raw[at + 19] >= 16 # iron, a tread plate, a board: UV is then where one is on it in metres, UV2.y how large it is
		if metal:
			tone.a = 0.75 - (raw[at + 19] - 16) * 0.25
		var size := raw.decode_float(at + 12) + 2.0 if metal else float(sunk)
		if metal:
			scale = 1.0
		var cell := Vector2.ZERO if metal else Vector2(raw[at + 19] % 4 + 0.5, raw[at + 19] / 4 + 0.5) * 0.25
		var n := raw[at + 20]
		var c := cos(turn) * scale
		var s := sin(turn) * scale
		var first := v.size()
		var thick := raw[at + 24 + 9] / 255.0 * (0.35 if sunk else 1.0)
		var low := UP + raw[at + 21] * 0.001 - (0.004 if sunk else 0.0)
		v.append(Vector3(mid.x, _floor(mid) + low + HIGH * thick, mid.y))
		nn.append(Vector3.UP)
		col.append(tone)
		uv.append(cell)
		uv2.append(Vector2(0.4, size))
		for i in n:
			var p := at + 24 + i * 10
			var a := raw.decode_u16(p) / 65535.0 * TAU
			var out := raw[p + 8] / 255.0 * TAU
			var way := Vector2(cos(a), sin(a))
			for k in 3:
				var q := way * (raw.decode_u16(p + 2 + k * 2) * 0.001)
				var w := mid + q
				v.append(Vector3(w.x, _floor(w, mid) + low + (0.0 if k == 0 else HIGH * thick), w.y))
				nn.append(Vector3(cos(out), 0.0, sin(out)))
				col.append(Color(tone * (1.0 + way.dot(lean) * minf(1.0, q.length() / 0.5)), tone.a))
				uv.append(cell + Vector2(q.x * c + q.y * s, -q.x * s + q.y * c))
				uv2.append(Vector2(DEEP[k], size))
			var i0 := first + 1 + i * 3
			var i1 := first + 1 + (i + 1) % n * 3
			for k in 2:
				idx.append_array([i0 + k, i1 + k, i0 + k + 1, i1 + k, i1 + k + 1, i0 + k + 1])
			idx.append_array([i0 + 2, i1 + 2, first])
	return _arrays(v, nn, col, uv, uv2, idx)


func _tuft_places() -> Dictionary:
	var of := {}
	for r in 4:
		for c in 4:
			var path := Kit.DIR + _art + "tufts_%d%d.bin" % [r, c]
			if not FileAccess.file_exists(path):
				continue
			var q := FileAccess.get_file_as_bytes(path).to_float32_array()
			for i in range(0, q.size(), 9):
				var key := Vector2i((Vector2(q[i], q[i + 1]) / WIDE).floor())
				if not of.has(key):
					of[key] = []
				of[key].append(q.slice(i, i + 9))
				tufts += 1
	return of


## Each a leaf of paper: its foot on the ground, its tips a hand's breadth up, so that it stands clear of stones and sways.
func _tufts(of: Array) -> Array:
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var col := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var idx := PackedInt32Array()
	for q: PackedFloat32Array in of:
		var flower := q[3] > 17.5
		var half := q[2] * (1.15 if flower else 1.45) + 0.02 * float(not flower)
		var cell := Vector2(int(q[3]) % 5 + 0.5, int(q[3]) / 5 + 0.5)
		var flip := -1.0 if q[4] > 0.5 else 1.0
		var y: float = _floor(Vector2(q[0], q[1]))
		var first := v.size()
		for k: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var up := 0.045 if k.y > 0.0 else 0.045 + 0.20 * q[2]
			v.append(Vector3(q[0] + k.x * half, y + up, q[1] + k.y * half + (up - 0.045) * 0.67))
			nn.append(Vector3.UP)
			col.append(Color(q[5], q[6], q[7], q[8]))
			uv.append((cell + Vector2(k.x * flip, k.y) * 0.5) / 5.0)
			uv2.append(Vector2(maxf(0.0, -k.y), q[0] * 0.7 + q[1] * 0.4))
		idx.append_array([first, first + 1, first + 2, first, first + 2, first + 3])
	return _arrays(v, nn, col, uv, uv2, idx)


static func _arrays(v: PackedVector3Array, nn: PackedVector3Array, col: PackedColorArray, uv: PackedVector2Array, uv2: PackedVector2Array, idx: PackedInt32Array) -> Array:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = nn
	a[Mesh.ARRAY_COLOR] = col
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_TEX_UV2] = uv2
	a[Mesh.ARRAY_INDEX] = idx
	return a


func stand(made: Array, land: RefCounted) -> void:
	if made.is_empty():
		return
	for n in 2:
		var m := ShaderMaterial.new()
		m.shader = load("res://view/shaders3d/" + ("painted_stone.gdshader" if n == 0 else "painted_blade.gdshader"))
		m.set_shader_parameter("sheet", Kit.texture("near/stones" if n == 0 else "near/blades"))
		m.set_shader_parameter("shades", Kit.texture(_art + "shade"))
		land.lit(m)
		materials.append(m)
		for key: Vector2i in made[n]:
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, made[n][key])
			var i := MeshInstance3D.new()
			i.mesh = mesh
			i.material_override = m
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			i.visibility_range_end = FAR
			i.visibility_range_end_margin = 3.0
			node.add_child(i)
