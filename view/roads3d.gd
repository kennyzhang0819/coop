extends RefCounted
## Trails on the land where people would go: from each start to the other, to the expansions and to where the enemy comes from.


## Points with the width of the trail there, for the `worn` of a map's look.
static func of(world: RefCounted) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var m: Dictionary = world.map
	var ends: Array = [[m.starts[0], m.starts[1]]] if m.starts.size() > 1 else []
	for s: Array in m.starts:
		var near: Array = m.expands.duplicate()
		near.sort_custom(func(a: Array, b: Array) -> bool: return Vector2(a[0] - s[0], a[1] - s[1]).length() < Vector2(b[0] - s[0], b[1] - s[1]).length())
		if not near.is_empty():
			ends.append([s, near[0]])
	for w: Dictionary in m.get("waves", []):
		ends.append([m.starts[clampi(int(w.to), 0, m.starts.size() - 1)], w.from])
	for e: Array in ends:
		var a: Vector2 = world.near_free(Vector2(e[0][0], e[0][1]))
		var b: Vector2 = world.near_free(Vector2(e[1][0], e[1][1]))
		var path: PackedVector2Array = world.astar.get_point_path(Vector2i(a.floor()), Vector2i(b.floor()), true)
		for turn in 14: # nobody walks along a grid
			for i in range(1, path.size() - 1):
				path[i] = (path[i - 1] + path[i + 1]) * 0.25 + path[i] * 0.5
		for i in path.size():
			out.append(Vector3(path[i].x + sin(i * 0.21) * 0.5, path[i].y + sin(i * 0.17 + 2.0) * 0.5, 2.6 + 0.4 * sin(i * 0.13)))
	return out
