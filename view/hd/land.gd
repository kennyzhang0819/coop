extends "res://view/terrain3d.gd"
## The land of a map in the detailed look: floor and upper ground cut out of a Ground, rock heaped up behind where one
## walks, what lies where, and the lines cliffs are built along. See docs/land.md.

const Kit := preload("res://view/hd/kit.gd")
const RISE := 2.2 # of the first step of rock

var real: Ground # with the bridges, which `ground` lacks
var lines := {} # Ground.UPPER, Ground.ROCK, "rim" or "tier" -> outlines
var heap := PackedFloat32Array() # height of the rock at each node, where there is rock
var into := PackedFloat32Array() # how deep in the rock a node lies, below 0 outside
var base := PackedFloat32Array() # of the ground the rock stands on
var cap := PackedFloat32Array() # what rises higher here hides walkable ground behind it
var meshes := {} # name -> a chunk of land
var theme := {}

var _to: Variant


func _init(walked: Ground, solid: Ground, l: Dictionary, t: Dictionary) -> void:
	super(solid, l)
	real = walked
	theme = t
	_heap()


## The cut land and the outlines, without materials: `meshes`, `lines`. Slow, and kept (view/cache3d.gd).
## `behind`: rock behind the pieces of a cliff, so that no gap between them shows through.
func shape(behind := true) -> void:
	var g := ground
	var never := PackedFloat32Array()
	never.resize(g.w * g.h)
	never.fill(-1.0)
	for l in range(Ground.ROCK, Ground.LAYERS):
		_f[l] = never
	var span := CHUNK * 2
	for cy in range(0, g.h - 1, span):
		for cx in range(0, g.w - 1, span):
			var mesh := ArrayMesh.new()
			_caps(mesh, cx, cy, null)
			var key := Vector2i(cx / span, cy / span)
			if behind and _walls.has(key):
				var w: Array = _walls[key]
				w[Mesh.ARRAY_TEX_UV] = null
				var tones: PackedColorArray = w[Mesh.ARRAY_COLOR]
				tones.fill(Color(0.0, 1.0, 0.0))
				w[Mesh.ARRAY_COLOR] = tones
				mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, w)
			_rock(mesh, cx, cy, null)
			if mesh.get_surface_count() > 0:
				meshes["land_%d_%d" % [key.x, key.y]] = Lod.bare(mesh)
	_walls.clear()
	_trace(_f[Ground.UPPER], Ground.UPPER)
	_trace(_f[0], "rim")
	var at := into.duplicate()
	for i in at.size():
		at[i] -= 0.45
	_trace(at, Ground.ROCK)
	for i in at.size():
		at[i] = into[i] - 3.6 + g._noise.get_noise_2dv(g.place(i) * 0.9) * 2.2
	_trace(at, "tier")


## The shape as nodes.
func hang(m: ShaderMaterial) -> void:
	for name: String in meshes:
		var i := MeshInstance3D.new()
		i.mesh = meshes[name]
		i.material_override = m
		i.name = name
		i.layers = 2 # lamps leave it out: theirs is baked
		node.add_child(i)


func _trace(field: PackedFloat32Array, name: Variant) -> void:
	var was := _f[0]
	_f[0] = field
	_to = name
	lines[name] = []
	_cliff(0)
	_f[0] = was


func _hang(_l: int, line: PackedVector2Array, ring: bool) -> void:
	lines[_to].append({"line": line, "ring": ring})


## How the rock rises, never so high that it hides ground one walks on from the camera.
func _heap() -> void:
	var g := ground
	var n := g.w * g.h
	into = g.field[Ground.ROCK].duplicate()
	base.resize(n)
	heap.resize(n)
	cap.resize(n)
	var flats: Array = look.get("flats", [])
	for x in g.w:
		var last := -999.0 # height of a sight line that just clears the last walkable node to the north
		for y in g.h:
			var i := x + y * g.w
			last = real.walk[i] + 0.3 if real.open[i] <= 0.0 else last + Ground.STEP * 1.3
			cap[i] = last if last > -9.0 else 99.0
	for q: Array in flats: # only what lies in the box is touched, so that many boxes cost little
		var lo := _node_of(Vector2(q[0], q[1]))
		var hi := _node_of(Vector2(q[2], q[3]))
		for y in range(lo.y - 6, hi.y + 7):
			for x in range(lo.x - 6, hi.x + 7):
				if x >= 0 and y >= 0 and x < g.w and y < g.h:
					var i := x + y * g.w
					var p := g.place(i)
					into[i] = minf(into[i], maxf(maxf(q[0] - p.x, p.x - q[2]), maxf(q[1] - p.y, p.y - q[3])))
	var rows := _by_rows(func(y: int) -> Array:
		var hs := PackedFloat32Array()
		var bs := PackedFloat32Array()
		var ds := PackedFloat32Array()
		for x in g.w:
			var i := x + y * g.w
			var p := g.place(i)
			var low := Ground.HIGH * smoothstep(-0.8, 0.8, g.field[Ground.UPPER][i])
			var d := minf(into[i], g.rim[i] - 1.5)
			var h := low - 0.4
			if d > 0.0:
				var v := g._noise.get_noise_2d(p.x * 1.3, p.y * 1.3)
				var up := RISE * smoothstep(0.1, 1.5, d) + 2.6 * smoothstep(3.2, 4.8, d + v * 2.2) + maxf(0.0, d - 2.0) * 0.12 + v * 0.7 * smoothstep(0.5, 2.5, d)
				h = low + minf(up * float(look.get("rock_rise", 1.0)), maxf(0.25, cap[i] - low))
			hs.append(h)
			bs.append(low)
			ds.append(d)
		return [hs, bs, ds])
	heap.clear()
	base.clear()
	into.clear()
	for r: Array in rows:
		heap.append_array(r[0])
		base.append_array(r[1])
		into.append_array(r[2])


func _node_of(p: Vector2) -> Vector2i:
	return Vector2i(((p + Vector2.ONE * Ground.PAD) / Ground.STEP).round())


## Runs `f` for every row of nodes on all cores; each gives what it found.
func _by_rows(f: Callable) -> Array:
	var out := []
	out.resize(ground.h)
	var id := WorkerThreadPool.add_group_task(func(y: int) -> void: out[y] = f.call(y), ground.h, -1, true)
	WorkerThreadPool.wait_for_group_task_completion(id)
	return out


## What one sees from above, rock included.
func top_at(p: Vector2) -> float:
	var d := ground.sample(into, p)
	var y := real.height_at(p) if real.cell(floori(p.x), floori(p.y)) != 0 else (Ground.HIGH if ground.sample(ground.field[Ground.UPPER], p) > 0.0 else 0.0)
	if real.cell(floori(p.x), floori(p.y)) == 0 and ground.sample(ground.rim, p) < 0.0:
		return ground.deep
	return maxf(y, ground.sample(heap, p)) if d > 0.0 else y


func _rock(m: ArrayMesh, cx: int, cy: int, mat: Material) -> void:
	var g := ground
	var span := CHUNK * 2
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var col := PackedColorArray()
	var idx := PackedInt32Array()
	var known := {}
	for y in range(maxi(1, cy), mini(cy + span, g.h - 2)):
		for x in range(maxi(1, cx), mini(cx + span, g.w - 2)):
			var i := x + y * g.w
			var q := [i, i + 1, i + g.w + 1, i + g.w]
			if q.all(func(k: int) -> bool: return into[k] <= 0.0):
				continue
			for k: int in q:
				if not known.has(k):
					known[k] = v.size()
					var p := g.place(k)
					v.append(Vector3(p.x, heap[k], p.y))
					nn.append(Vector3(heap[k - 1] - heap[k + 1], Ground.STEP * 2.0, heap[k - g.w] - heap[k + g.w]).normalized())
					col.append(Color(base[k] / Ground.HIGH, 1.0, 0.0))
			for k: int in [0, 1, 2, 0, 2, 3]:
				idx.append(known[q[k]])
	if idx.is_empty():
		return
	tris += idx.size() / 3
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = nn
	a[Mesh.ARRAY_COLOR] = col
	a[Mesh.ARRAY_INDEX] = idx
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.surface_set_material(m.get_surface_count() - 1, mat)
