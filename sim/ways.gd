extends "res://sim/state.gd"
## Ways over the land for bodies of three girths, and what of a body keeps out of rock. docs/sim.md, How units move.

const GIRTHS := 3 # fits through a hole one cell wide, two, three
const KEEP: Array[float] = [0.45, 0.85, 1.45] # how far each keeps from rock on its way
const EFFORT := 4000 # what may be spent on finding ways in one tick, in steps of clear_way
const SEARCH := 8.0 # what a search costs of it for each cell of the distance
const YARD := 60 # a part of the land with fewer places than this is a yard, nobody is left shut in there
const UNKNOWN := -2
const LANES := 6.0 # how far apart a large group passes a corner

var _effort := EFFORT
var _routes := {} # start, goal and girth -> the corners of the way, each followed by the room beside it
var _routes_of := -1
var _rim := PackedByteArray() # per cell: which of its eight neighbours are blocked, 255 if it is itself
# all per girth stands twice: as the land is, and (from GIRTHS on) as if the barriers were open, for the enemy, who breaks them
var _nets: Array[AStarGrid2D] = [] # per girth; the second has its points on the corners of the cells, a body there covers four
var _rows: Array[PackedInt32Array] = [] # free stretches of each row: from, to, from, to
var _rows_open: Array[PackedInt32Array] = [] # the same if the barriers were open
var _spans: Array = [[], [], [], [], [], []] # per girth and row: where the middle of such a body can be
var _parts: Array = [[], [], [], [], [], []] # per girth and row: which part of the land each of those belongs to
var _parts_of := PackedInt32Array([-1, -1, -1, -1, -1, -1])
var _lands: Array = [[], [], [], [], [], []] # per girth: the parts that are more than a yard
var _bar_at := {} # cell -> the barrier there
var _caught: Array[Unit] = [] # a house was put up on them, or shut them in


# --- what is free ---

func _survey() -> void:
	_rim.resize(size.x * size.y)
	_rows.resize(size.y)
	for y in size.y:
		_rows[y] = _stretches(y)
	_bars.clear()
	_bar_at.clear()
	_rows_open.clear()
	_nets = [astar, _net(1), _net(2)]
	_redo(Rect2i(Vector2i.ZERO, size))


func _net(k: int) -> AStarGrid2D:
	var girth := k % GIRTHS
	var g := AStarGrid2D.new()
	g.region = Rect2i(Vector2i.ZERO, size + Vector2i.ONE * (1 if girth == 1 else 0))
	g.cell_size = Vector2.ONE
	g.offset = Vector2.ZERO if girth == 1 else Vector2(0.5, 0.5)
	g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	g.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	g.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	g.update()
	return g


## A barrier was put up, or fell. The first one brings the nets that lead through them.
func _bar(u: Unit, on: bool) -> void:
	var rect := plot(u.kind, u.pos)
	if on and _rows_open.is_empty():
		_rows_open.resize(size.y)
		for y in size.y:
			_rows_open[y] = _stretches(y, true)
		for k in range(GIRTHS, GIRTHS * 2):
			_nets.append(_net(k))
		_mend_nets(Rect2i(Vector2i.ZERO, size), GIRTHS)
	if on:
		_bars.append(u)
	else:
		_bars.erase(u)
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			if on:
				_bar_at[x + y * size.x] = u
			else:
				_bar_at.erase(x + y * size.x)
	for k in range(GIRTHS, GIRTHS * 2):
		var mine := _shade(k, rect)
		if not on:
			_nets[k].fill_weight_scale_region(mine, 1.0)
		for o in [u] if on else _bars:
			var his := _shade(k, plot(o.kind, o.pos))
			if on or his.intersects(mine):
				_nets[k].fill_weight_scale_region(his, maxf(o.breach, 1.0))


## The part of the land a unit stands in or, for a house, beside.
func _land_of(u: Unit) -> int:
	if fort != null:
		return fort.land_of(self, u)
	return _part_of(0, Vector2i(u.pos) if not u.structure else _nearest_in(0, -1, u.pos))


## The points of a net from which a body of that girth would stand in the cells.
func _shade(k: int, rect: Rect2i) -> Rect2i:
	var girth := k % GIRTHS
	return rect if girth == 0 else rect.grow_individual(0, 0, 1, 1) if girth == 1 else rect.grow(1).intersection(Rect2i(Vector2i.ZERO, size))


func _stretches(y: int, open := false) -> PackedInt32Array:
	var out := PackedInt32Array()
	var row := blocked.slice(y * size.x, (y + 1) * size.x)
	if row.has(3):
		for i in row.size():
			if row[i] == 3:
				row[i] = 0 if open else 2
	var x := row.find(0)
	while x >= 0:
		out.append(x)
		var rock := row.find(1, x)
		var house := row.find(2, x)
		x = mini(rock if rock >= 0 else size.x, house if house >= 0 else size.x)
		out.append(x)
		x = row.find(0, x) if x < size.x else -1
	return out


## What is blocked has changed in there.
func _remake(rect: Rect2i, on: bool) -> void:
	rect = rect.intersection(Rect2i(Vector2i.ZERO, size))
	for y in range(rect.position.y, rect.end.y):
		_rows[y] = _stretches(y)
		if not _rows_open.is_empty():
			_rows_open[y] = _stretches(y, true)
	_redo(rect)
	_land.fill(UNKNOWN)
	if on:
		for team in 2:
			for u in near(Vector2(rect.get_center()), rect.size.length() * 0.5 + 6.0, team):
				if not u.flies and not u.structure and u.inside == 0 and not u in _caught and (not free_at(u.pos) or _way_out(u) != u.pos):
					_caught.append(u)


func _redo(rect: Rect2i) -> void:
	var w := size.x
	var all := rect.size == size
	for y in range(maxi(rect.position.y - 1, 0), mini(rect.end.y + 1, size.y)):
		var open := all and y > 0 and y < size.y - 1 and _rows[y] == _rows[y - 1] and _rows[y] == _rows[y + 1] and _rows[y] == PackedInt32Array([0, w])
		for x: int in [0, w - 1] if open else range(maxi(rect.position.x - 1, 0), mini(rect.end.x + 1, w)):
			var i := x + y * w
			if blocked[i] != 0:
				_rim[i] = 255
				continue
			var l := x > 0
			var r := x < w - 1
			var m := 0
			m |= 0 if l and blocked[i - 1] == 0 else 1
			m |= 0 if r and blocked[i + 1] == 0 else 2
			if y > 0:
				m |= 0 if blocked[i - w] == 0 else 4
				m |= 0 if l and blocked[i - w - 1] == 0 else 16
				m |= 0 if r and blocked[i - w + 1] == 0 else 32
			else:
				m |= 52
			if y < size.y - 1:
				m |= 0 if blocked[i + w] == 0 else 8
				m |= 0 if l and blocked[i + w - 1] == 0 else 64
				m |= 0 if r and blocked[i + w + 1] == 0 else 128
			else:
				m |= 200
			_rim[i] = m
	_mend_nets(rect, 0)
	if not _rows_open.is_empty():
		_mend_nets(rect, GIRTHS)


func _mend_nets(rect: Rect2i, first: int) -> void:
	for k in range(first, first + GIRTHS):
		var girth := k % GIRTHS
		var rows := size.y + (1 if girth == 1 else 0)
		if _spans[k].size() != rows:
			_spans[k] = []
			_spans[k].resize(rows)
			_parts_of[k] = -1
		if k == 0: # state.block keeps its net
			for y in range(rect.position.y, rect.end.y):
				_spans[0][y] = _rows[y]
			continue
		var x0 := maxi(rect.position.x - maxi(girth - 1, 0), 0)
		var x1 := mini(rect.end.x + (1 if girth > 0 else 0), size.x + (1 if girth == 1 else 0))
		for y in range(maxi(rect.position.y - maxi(girth - 1, 0), 0), mini(rect.end.y + (1 if girth > 0 else 0), rows)):
			var s: PackedInt32Array = _room(girth, y, _rows if first == 0 else _rows_open)
			_spans[k][y] = s
			_nets[k].fill_solid_region(Rect2i(x0, y, x1 - x0, 1), true)
			for i in range(0, s.size(), 2):
				var a := maxi(s[i], x0)
				var b := mini(s[i + 1], x1)
				if b > a:
					_nets[k].fill_solid_region(Rect2i(a, y, b - a, 1), false)


## Where in a row the middle of a large body can be, from two or three rows of cells.
func _room(k: int, y: int, rows: Array[PackedInt32Array]) -> PackedInt32Array:
	if k == 0:
		return rows[y]
	var from := y - 1
	var to := y + k - 1
	if from < 0 or to >= size.y:
		return PackedInt32Array()
	var s := rows[from]
	for q in range(from + 1, to + 1):
		var o := rows[q]
		if o == s:
			continue
		var both := PackedInt32Array()
		var i := 0
		var j := 0
		while i < s.size() and j < o.size():
			var a := maxi(s[i], o[j])
			var b := mini(s[i + 1], o[j + 1])
			if b > a:
				both.append(a)
				both.append(b)
			if s[i + 1] < o[j + 1]:
				i += 2
			else:
				j += 2
		s = both
	var out := PackedInt32Array()
	for i in range(0, s.size(), 2):
		var a := s[i] + 1
		var b := s[i + 1] + 1 - k
		if b > a:
			out.append(a)
			out.append(b)
	return out


# --- a body and the rock ---

## Where a body goes that stands at `p`, in a free cell, but too near to what is blocked.
func _out(p: Vector2, c: float) -> Vector2:
	var x := int(p.x)
	var y := int(p.y)
	var m := _rim[x + y * size.x]
	if m == 0 or m == 255:
		return p
	var fx := p.x - x
	var fy := p.y - y
	if m & 1 and fx < c:
		fx = 0.5 if m & 2 and 1.0 - c < c else c
	elif m & 2 and 1.0 - fx < c:
		fx = 0.5 if m & 1 and 1.0 - c < c else 1.0 - c
	if m & 4 and fy < c:
		fy = 0.5 if m & 8 and 1.0 - c < c else c
	elif m & 8 and 1.0 - fy < c:
		fy = 0.5 if m & 4 and 1.0 - c < c else 1.0 - c
	if m > 15:
		var gx := 0.0
		var gy := 0.0
		if m & 16 and m & 5 == 0 and fx * fx + fy * fy < c * c:
			pass
		elif m & 32 and m & 6 == 0 and (1.0 - fx) * (1.0 - fx) + fy * fy < c * c:
			gx = 1.0
		elif m & 64 and m & 9 == 0 and fx * fx + (1.0 - fy) * (1.0 - fy) < c * c:
			gy = 1.0
		elif m & 128 and m & 10 == 0 and (1.0 - fx) * (1.0 - fx) + (1.0 - fy) * (1.0 - fy) < c * c:
			gx = 1.0
			gy = 1.0
		else:
			return Vector2(x + fx, y + fy)
		var off := Vector2(fx - gx, fy - gy)
		off *= c / maxf(off.length(), 0.01)
		fx = gx + off.x
		fy = gy + off.y
	return Vector2(x + fx, y + fy)


## Whether a body that keeps `c` from rock can stand at a place.
func _fits(p: Vector2, c: float) -> bool:
	if p.x < 0.0 or p.y < 0.0 or p.x >= size.x or p.y >= size.y:
		return false
	if c > 1.0:
		return not _nets[2].is_point_solid(Vector2i(p))
	var x := int(p.x)
	var y := int(p.y)
	var m := _rim[x + y * size.x]
	if m == 0:
		return true
	if m == 255:
		return false
	var fx := p.x - x
	var fy := p.y - y
	var gx := 1.0 - fx
	var gy := 1.0 - fy
	if (m & 1 and fx < c) or (m & 2 and gx < c) or (m & 4 and fy < c) or (m & 8 and gy < c):
		return false
	c *= c
	return not ((m & 16 and fx * fx + fy * fy < c) or (m & 32 and gx * gx + fy * fy < c) or (m & 64 and fx * fx + gy * gy < c) or (m & 128 and gx * gx + gy * gy < c))


## Whether a body can walk straight from a to b; only the first `far` cells of it are looked at.
func clear_way(a: Vector2, b: Vector2, far := 999.0, c := 0.35) -> bool:
	var to := b - a
	var long := to.length()
	var n := ceili(minf(long, far) * 2.5)
	if n == 0:
		return true
	_effort -= n
	if minf(minf(a.x, b.x), minf(a.y, b.y)) < 0.0 or maxf(a.x, b.x) >= size.x or maxf(a.y, b.y) >= size.y:
		return false
	var step := to / (long * 2.5) if long > far else to / n
	var p := a
	var w := size.x
	if c > 1.0:
		for i in n:
			p += step
			if not _fits(p, c):
				_effort += n - i # only what was looked at is paid for
				return false
		return true
	c -= 0.03
	for i in n:
		p += step
		var m := _rim[int(p.x) + int(p.y) * w]
		if m != 0 and (m == 255 or not _fits(p, c)):
			_effort += n - i
			return false
	return true


# --- which places hang together ---

## Numbers the parts of the land for one girth: two places have the same number if one can walk from one to the other.
func _sort_parts(k: int) -> void:
	if _parts_of[k] == walls:
		return
	_parts_of[k] = walls
	_effort -= 300
	var root := PackedInt32Array()
	var first := PackedInt32Array()
	var rows: Array = _spans[k]
	var before := PackedInt32Array()
	var at := 0 # number of the first stretch in the row before
	for row: PackedInt32Array in rows:
		first.append(root.size())
		var j := 0
		for i in range(0, row.size(), 2):
			var me := root.size()
			root.append(me)
			while j < before.size() and before[j + 1] <= row[i]:
				j += 2
			var q := j
			while q < before.size() and before[q] < row[i + 1]:
				var a := at + q / 2
				while root[a] != a:
					a = root[a]
				var b := me
				while root[b] != b:
					b = root[b]
				if a < b:
					root[b] = a
				else:
					root[a] = b
				q += 2
		at = first[-1]
		before = row
	for i in root.size():
		root[i] = root[root[i]] # roots come before whom they lead
	var out: Array = []
	for y in rows.size():
		out.append(root.slice(first[y], first[y] + rows[y].size() / 2))
	_parts[k] = out
	var wide := {}
	for y in rows.size():
		for i in range(0, rows[y].size(), 2):
			wide[out[y][i / 2]] = wide.get(out[y][i / 2], 0) + rows[y][i + 1] - rows[y][i]
	_lands[k] = wide.keys().filter(func(part: int) -> bool: return wide[part] >= YARD)


func _part_of(k: int, c: Vector2i) -> int:
	_sort_parts(k)
	if c.y < 0 or c.y >= _spans[k].size():
		return -1
	var row: PackedInt32Array = _spans[k][c.y]
	for i in range(0, row.size(), 2):
		if c.x < row[i + 1]:
			return _parts[k][c.y][i / 2] if c.x >= row[i] else -1
	return -1


## The point of a net nearest to a place, of one part of the land or (-1) of any.
func _nearest_in(k: int, part: int, p: Vector2) -> Vector2i:
	_sort_parts(k)
	var off := 0.0 if k % GIRTHS == 1 else 0.5
	var best := Vector2i(-1, -1)
	var low := INF
	var rows: Array = _spans[k]
	var mid := clampi(roundi(p.y - off), 0, rows.size() - 1)
	for ring in rows.size():
		if (ring - 1.0) * (ring - 1.0) > low:
			break
		for y: int in [mid - ring, mid + ring] if ring > 0 else [mid]:
			if y < 0 or y >= rows.size():
				continue
			var row: PackedInt32Array = rows[y]
			for i in range(0, row.size(), 2):
				if part >= 0 and _parts[k][y][i / 2] != part:
					continue
				var x := clampi(roundi(p.x - off), row[i], row[i + 1] - 1)
				var d := Vector2(x + off, y + off).distance_squared_to(p)
				if d < low:
					low = d
					best = Vector2i(x, y)
	return best


## Where a body shut in a yard between houses or rock comes out into the open land, or where it is if it is free to go or far from any way out.
func _way_out(u: Unit) -> Vector2:
	var k := u.girth
	var c := _nearest_in(k, -1, u.pos)
	if c.x < 0 or _part_of(k, c) in _lands[k] and _spot(k, c).distance_to(u.pos) < 1.0:
		return u.pos
	var best := u.pos
	var low := 12.0
	for part: int in _lands[k]:
		var to := _spot(k, _nearest_in(k, part, u.pos))
		if to.distance_to(u.pos) < low:
			low = to.distance_to(u.pos)
			best = to
	return best


func _spot(k: int, c: Vector2i) -> Vector2:
	return Vector2(c) if k % GIRTHS == 1 else Vector2(c.x + 0.5, c.y + 0.5)


## As near as one of that girth who stands at `from` can come to `to`.
func reachable(from: Vector2, to: Vector2, k := 0) -> Vector2:
	var a := _nearest_in(k, -1, from)
	if a.x < 0:
		return from
	var part := _part_of(k, a)
	if _fits(to, KEEP[k % GIRTHS] - 0.03 if k % GIRTHS > 0 else 0.0) and _part_of(k, _nearest_in(k, -1, to)) == part:
		return to
	return _spot(k, _nearest_in(k, part, to))


# --- ways ---

## Finds the way, or false if too many are looking for one in this tick. All who go from about here to there share it.
func _find(u: Unit, dest: Vector2) -> bool:
	if _effort <= 0 and not u.champion: # he never waits for the others
		return false
	var at := u.pos
	var k := u.girth + (GIRTHS if u.team == 1 and not _bars.is_empty() else 0)
	var c := KEEP[u.girth] if u.girth > 0 else u.keep
	var goal := dest
	var o: Dictionary = u.orders[0] if not u.orders.is_empty() else {}
	var grouped: bool = o.has("g") and o.p == dest
	if grouped:
		goal = o.g
	if _routes_of != walls or _routes.size() > 4000:
		_routes.clear()
		_routes_of = walls
	var end := (int(goal.x) + int(goal.y) * size.x) * GIRTHS * 2 + k
	var key := (int(at.x) / 8 + int(at.y) / 8 * 64 + 4096) * 1048576 + end
	u.laid = walls
	u.short = false
	u.bar = 0
	if free_at(dest) and clear_way(at, dest, 999.0, c):
		u.path = PackedVector2Array([dest])
		u.path_i = 0
		u.path_to = dest
		return true
	if _effort <= 0 and not u.champion:
		u.laid = -1
		return false
	var route := _route(key, at, goal, k)
	var n := route.size() / 2
	var from := mini(1, n - 1)
	while from > 0 and not clear_way(at, route[from * 2], 8.0, c):
		from -= 1
	if from == 0 and n > 1 and (at.distance_squared_to(route[0]) > 2.0 or not clear_way(at, route[0], 999.0, c)): # its own way, rather than back to where another began
		if _effort <= 0 and not u.champion:
			u.laid = -1
			return false
		route = _route((int(at.x) + int(at.y) * size.x + 65536) * 1048576 + end, at, goal, k)
		n = route.size() / 2
		from = mini(1, n - 1)
	if grouped:
		o["bent"] = true
	var path := PackedVector2Array()
	var lane := -2.0
	var wide := 0.0
	if grouped and n > 2 and o.has("mid"): # who goes on the left passes every corner on the left of the others
		wide = minf(LANES, o.room * 1.1)
		lane = clampf((at - o.mid).dot((route[2] - o.mid).normalized().orthogonal()) / maxf(o.room, 1.0), -1.0, 1.0)
	for i in range(maxi(from, 0), n):
		var p := route[i * 2]
		var room := route[i * 2 + 1]
		if lane > -2.0 and room != Vector2.ZERO:
			var along := route[i * 2 + 2] - route[i * 2 - 2]
			var side := signf(room.dot(along.orthogonal()))
			p += room.limit_length(wide) * (0.5 + 0.5 * lane * side)
		path.append(p)
	if n > 0:
		var tail := path[-1]
		if tail.distance_squared_to(dest) > 0.0001:
			if grouped and tail.distance_squared_to(goal) < 2.0: # _slots saw to it that one can walk there from the middle
				if path.size() > 1 and path[-2].distance_squared_to(dest) < 144.0 and clear_way(path[-2], dest, 999.0, c):
					path[-1] = dest
				else:
					path.append(dest)
			elif clear_way(tail, dest, 999.0, c):
				path[-1] = dest
			elif not free_at(dest) and land_at(dest) != VOID: # a house: right up to its wall
				path.append(dest)
			else:
				u.short = true
	else:
		u.short = true
		path.append(at)
	u.path = path
	u.path_i = 0
	u.path_to = dest
	u.bar = 0
	if k >= GIRTHS:
		for p in path:
			var b: Unit = _bar_at.get(int(p.x) + int(p.y) * size.x)
			if b != null:
				u.bar = b.id
				break
	return true


## The corners of the way from here to there, the start among them, and beside each how far the ground is open.
func _route(key: int, from: Vector2, goal: Vector2, k: int) -> PackedVector2Array:
	if _routes.has(key):
		return _routes[key]
	_effort -= 40 + int(from.distance_to(goal) * SEARCH)
	var out := PackedVector2Array()
	_routes[key] = out
	var c := KEEP[k % GIRTHS]
	var a := Vector2i(from) if k == 0 and free_at(from) else _nearest_in(k, -1, from)
	if a.x < 0:
		return out
	var b := _end_of(k, _part_of(k, a), goal, from)
	var raw := _nets[k].get_point_path(a, b)
	var n := raw.size()
	if n == 0:
		return out
	var pts := PackedVector2Array([raw[0]])
	var i := 0
	while i < n - 1:
		var j := i + 1 # the furthest one can see from here, more or less
		var over := mini(n, i + 40)
		while over - j > 1:
			var m := (j + over) / 2
			if clear_way(raw[i], raw[m], 999.0, c):
				j = m
			else:
				over = m
		pts.append(raw[j])
		i = j
	if pts[-1].distance_squared_to(goal) < 2.0 and _fits(goal, c - 0.03) and (pts.size() < 2 or clear_way(pts[-2], goal, 999.0, c)):
		pts[-1] = goal
	var before := Vector2.ZERO
	for q in pts.size():
		var room := Vector2.ZERO
		if q > 0 and q < pts.size() - 1:
			var side := (pts[q + 1] - pts[q - 1]).normalized().orthogonal()
			var best := 0.0
			for s: float in [1.0, -1.0]:
				var wide := 0.0
				while wide < LANES and _fits(pts[q] + side * s * (wide + 0.5), c):
					wide += 0.5
				if wide > best:
					best = wide
					room = side * s * wide
			while room != Vector2.ZERO and not (clear_way(pts[q - 1] + before, pts[q] + room, 999.0, c) and clear_way(pts[q] + room, pts[q + 1], 999.0, c)):
				room = room * 0.5 if room.length() > 0.5 else Vector2.ZERO
		out.append(pts[q])
		out.append(room)
		before = room
	_routes[key] = out
	return out


## Where a way to `goal` ends: there, beside the house that stands there on the side one comes from, or as near as one can come.
func _end_of(k: int, part: int, goal: Vector2, from: Vector2) -> Vector2i:
	var c := _nearest_in(k, -1, goal)
	var off := 0.0 if k % GIRTHS == 1 else 0.5
	if not free_at(goal) and inside_map(Vector2i(goal.floor())) and land_at(goal) != VOID:
		var at := Vector2i((goal - Vector2(off, off)).round())
		var low := INF
		for ring in range(1, 6):
			var found := low < INF # one ring more, as the net need not lie even round the house
			for y in range(-ring, ring + 1):
				for x in range(-ring, ring + 1, 1 if absi(y) == ring else ring * 2):
					var q := at + Vector2i(x, y)
					var p := _spot(k, q)
					var d := p.distance_to(from) + p.distance_to(goal)
					if d < low and _part_of(k, q) == part:
						low = d
						c = q
			if found:
				return c
	return c if _part_of(k, c) == part else _nearest_in(k, part, goal)

