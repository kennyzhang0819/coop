extends RefCounted
## Cheaper forms of things for further off, made when they are loaded. Any style may use these; docs/speed-maps.md.

static var _made := {}
static var before := 0 # triangles of what went through here, and of its coarsest forms
static var after := 0


## The same mesh with coarser forms in it, which the engine picks by how large the difference would be on the screen.
## Skins and materials stay. Takes a few milliseconds for a unit; asked twice it gives the first one.
static func mesh(m: Mesh, merge := 25.0, split := 60.0) -> Mesh:
	if m == null or not m is ArrayMesh:
		return m
	var id := m.get_instance_id()
	if _made.has(id):
		return _made[id][1]
	var out := bare(m, merge, split)
	_made[id] = [m, out] # holds on to the first, or its id may come up again
	_made[out.get_instance_id()] = [m, out]
	return out


static func bare(m: ArrayMesh, merge := 25.0, split := 60.0) -> ArrayMesh:
	for s in m.get_surface_count():
		if m.surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES or m.surface_get_array_index_len(s) == 0:
			return m # nothing to work on without an index
	var i := ImporterMesh.from_mesh(m)
	i.generate_lods(merge, split, [])
	for s in m.get_surface_count():
		before += m.surface_get_array_index_len(s) / 3
		var k := i.get_surface_lod_count(s)
		after += (i.get_surface_lod_indices(s, k - 1).size() if k > 0 else m.surface_get_array_index_len(s)) / 3
	var out := i.get_mesh()
	out.custom_aabb = m.custom_aabb
	return out


## Every mesh under a node.
static func under(node: Node) -> void:
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		m.mesh = mesh(m.mesh)


## A mesh whose corners are each listed once a triangle gets an index, so that it can have coarser forms.
static func welded(m: ArrayMesh) -> ArrayMesh:
	var out := ArrayMesh.new()
	for s in m.get_surface_count():
		var t := SurfaceTool.new()
		t.create_from(m, s)
		t.index()
		t.commit(out)
		out.surface_set_material(s, m.surface_get_material(s))
	return out


## Small growth is not worth drawing from high above.
static func reach(node: GeometryInstance3D, far: float) -> void:
	node.visibility_range_end = far
	node.visibility_range_end_margin = far * 0.05


## The part of the land a camera shows, with `room` metres round it for what is tall or throws a shadow into it.
static func seen(cam: Camera3D, room := 6.0) -> Rect2:
	if cam == null:
		return Rect2(-1e6, -1e6, 2e6, 2e6)
	var size := cam.get_viewport().get_visible_rect().size
	var out := Rect2()
	for i in 4:
		var at := size * Vector2(i & 1, i >> 1)
		var o := cam.project_ray_origin(at)
		var d := cam.project_ray_normal(at)
		if d.y > -0.05:
			return Rect2(-1e6, -1e6, 2e6, 2e6)
		var p := o - d * (o.y / d.y)
		out = Rect2(p.x, p.z, 0, 0) if i == 0 else out.expand(Vector2(p.x, p.z))
	return out.grow(room)
