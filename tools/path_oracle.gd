extends RefCounted
## The shortest way for a round body, looked for slowly and apart from the sim, to hold the sim's ways against.

const FINE := 2 # points to a cell

var w: RefCounted
static var _grids := {} # what is blocked and radius -> AStarGrid2D


func _init(world: RefCounted) -> void:
	w = world


func _grid(r: float) -> AStarGrid2D:
	var key := hash([w.blocked, r])
	if _grids.has(key):
		return _grids[key]
	var g := AStarGrid2D.new()
	var wide: int = w.size.x * FINE + 1 # a point in the middle of each cell and one on each edge
	var high: int = w.size.y * FINE + 1
	g.region = Rect2i(0, 0, wide, high)
	g.cell_size = Vector2.ONE / FINE
	g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	g.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	g.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	g.update()
	for y in high:
		for x in wide:
			if not fits(Vector2(x, y) / FINE, r - 0.05):
				g.set_point_solid(Vector2i(x, y), true)
	_grids[key] = g
	return g


func fits(p: Vector2, r: float) -> bool:
	for y in range(floori(p.y - r), floori(p.y + r) + 1):
		for x in range(floori(p.x - r), floori(p.x + r) + 1):
			if x < 0 or y < 0 or x >= w.size.x or y >= w.size.y or w.blocked[x + y * w.size.x] != 0:
				if p.distance_squared_to(p.clamp(Vector2(x, y), Vector2(x + 1, y + 1))) < r * r:
					return false
	return true


func clear(a: Vector2, b: Vector2, r: float) -> bool:
	var n := ceili(a.distance_to(b) * 5.0)
	for i in range(1, n):
		if not fits(a.lerp(b, i / float(n)), r - 0.06):
			return false
	return true


func way(a: Vector2, b: Vector2, r: float) -> float:
	if clear(a, b, r):
		return a.distance_to(b)
	var g := _grid(r)
	var ends: Array[Vector2i] = []
	for p: Vector2 in [a, b]:
		var c := Vector2i((p * FINE).round())
		var best := c
		var low := INF
		for y in range(-3, 4):
			for x in range(-3, 4):
				var q := c + Vector2i(x, y)
				if g.is_in_boundsv(q) and not g.is_point_solid(q) and g.get_point_position(q).distance_to(p) < low:
					low = g.get_point_position(q).distance_to(p)
					best = q
		ends.append(best)
	var raw := g.get_point_path(ends[0], ends[1])
	if raw.is_empty():
		return INF
	raw[0] = a
	raw[-1] = b
	# a string between both ends, pulled taut
	var pts := PackedVector2Array([a])
	var i := 0
	while i < raw.size() - 1:
		var j := i + 1
		for k in range(mini(raw.size() - 1, i + 120), i + 1, -1):
			if (k - i) % 2 == 0 and clear(raw[i], raw[k], r):
				j = k
				break
		pts.append(raw[j])
		i = j
	for again in 6:
		for k in range(pts.size() - 2, 0, -1):
			var mid := (pts[k - 1] + pts[k + 1]) * 0.5
			if clear(pts[k - 1], pts[k + 1], r):
				pts.remove_at(k)
				continue
			var step := 0.5
			while step > 0.02:
				var q := pts[k].lerp(mid, step)
				if clear(pts[k - 1], q, r) and clear(q, pts[k + 1], r):
					pts[k] = q
				step *= 0.5
	var far := 0.0
	for k in pts.size() - 1:
		far += pts[k].distance_to(pts[k + 1])
	return far


## Steps from each cell to a goal, over what is free: for seeing who goes the wrong way.
static func field(world: RefCounted, to: Vector2) -> PackedFloat32Array:
	var wide: int = world.size.x
	var out := PackedFloat32Array()
	out.resize(wide * world.size.y)
	out.fill(INF)
	var from := Vector2i(world.near_free(to).floor())
	var rings: Array = [[from.x + from.y * wide]] # by tenths of a cell
	out[from.x + from.y * wide] = 0.0
	var steps := [[1, 10], [-1, 10], [wide, 10], [-wide, 10], [wide + 1, 14], [wide - 1, 14], [-wide + 1, 14], [-wide - 1, 14]]
	var blocked: PackedByteArray = world.blocked
	var t := 0
	while t < rings.size():
		for c: int in rings[t]:
			if out[c] < t:
				continue
			for s: Array in steps:
				var q: int = c + s[0]
				if q < 0 or q >= out.size() or blocked[q] != 0 or absi(q % wide - c % wide) > 1:
					continue
				var d: int = t + s[1]
				if s[1] == 14 and (blocked[c + (q % wide - c % wide)] != 0 or blocked[q - (q % wide - c % wide)] != 0):
					continue
				if d < out[q]:
					out[q] = d
					while rings.size() <= d:
						rings.append([])
					rings[d].append(q)
		rings[t] = null
		t += 1
	return out


static func at(f: PackedFloat32Array, world: RefCounted, p: Vector2) -> float:
	var q := p - Vector2(0.5, 0.5)
	var c := Vector2i(q.floor())
	var part := q - q.floor()
	var sum := 0.0
	var all := 0.0
	for y in 2:
		for x in 2:
			var s := c + Vector2i(x, y)
			if s.x < 0 or s.y < 0 or s.x >= world.size.x or s.y >= world.size.y:
				continue
			var d := f[s.x + s.y * world.size.x]
			if d < INF:
				var share := maxf((part.x if x == 1 else 1.0 - part.x) * (part.y if y == 1 else 1.0 - part.y), 0.0001)
				sum += d * share
				all += share
	return sum / all / 10.0 if all > 0.0 else INF
