extends RefCounted
## What lies under a point of the screen, by the size and height of the models as they stand there.
## He is meant whose model is hit first; where none is, he whose middle is nearest, a hand's breadth off at most.

const Units := preload("res://view/units3d.gd")
const SOLID := 0.5 # so far out from its middle, of 1, a body is meant even where one looks between its legs
const RING := 8

var play: Node
var _boxes := {} # art -> its box at rest
var _walls := {} # mesh -> TriangleMesh


func _init(p: Node) -> void:
	play = p


static func box_of(node: Node3D) -> AABB:
	var all := AABB()
	var any := false
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var b := _within(m, node) * m.mesh.get_aabb()
		all = all.merge(b) if any else b
		any = true
	return all


static func _within(m: Node3D, node: Node3D) -> Transform3D:
	var t := Transform3D()
	var x: Node = m
	while x != node and x is Node3D:
		t = x.transform * t
		x = x.get_parent()
	return t


## Where a body stands and its box in there.
func _stand(u: RefCounted) -> Array:
	var known: Dictionary = play.board.units.by_id.get(u.id, {})
	if not known.is_empty() and known.get("n") is Node3D and not known.n is Sprite3D:
		var key := "%s%s" % [u.d.art, known.get("fine", false)]
		if not _boxes.has(key):
			_boxes[key] = box_of(known.n)
		return [Transform3D(known.n.basis, known.n.position), _boxes[key]]
	var high: float = play.board.units.tall(u)
	return [Transform3D(Basis(), play.select.foot(u)), AABB(Vector3(-u.r, 0, -u.r), Vector3(u.r * 2.0, high, u.r * 2.0))]


## Its outline on the screen, a rounded body in its box, and where its middle is.
func shape(u: RefCounted) -> Dictionary:
	var s := _stand(u)
	var at: Transform3D = s[0]
	var b: AABB = s[1]
	var mid := b.get_center()
	var half := b.size / 2.0
	half = half.max(Vector3(u.r, 0.3, u.r) * 0.8) # thin ones can still be hit
	var cam: Camera3D = play.board.cam
	var pts := PackedVector2Array()
	for layer: Vector2 in [Vector2(0.0, 1.0), Vector2(0.72, 0.72), Vector2(-0.72, 0.72)]:
		for i in RING:
			var way := Vector2.from_angle(TAU * i / RING) * layer.y * 1.05
			pts.append(cam.unproject_position(at * (mid + half * Vector3(way.x, layer.x, way.y))))
	for y: float in [-1.0, 1.0]:
		pts.append(cam.unproject_position(at * (mid + Vector3(0, half.y * y, 0))))
	return {"mid": cam.unproject_position(at * mid), "rim": Geometry2D.convex_hull(pts), "deep": (at * mid - cam.global_position)}


## The middle of a unit on the screen and about how wide it is from there.
func body(u: RefCounted) -> Vector3:
	var s := shape(u)
	var wide := 0.0
	for p: Vector2 in s.rim:
		wide += s.mid.distance_to(p) / s.rim.size()
	return Vector3(s.mid.x, s.mid.y, maxf(wide, play.hud.px(9)))


## How far out from the middle of a shape a point lies: 1 on its rim, a little further for a hand that is not quite there.
func _out(s: Dictionary, p: Vector2) -> float:
	var rim: PackedVector2Array = s.rim
	var most := 0.0
	for i in rim.size() - 1:
		var n := (rim[i + 1] - rim[i]).orthogonal().normalized()
		var off: float = n.dot(rim[i] - s.mid)
		if off < 0.0:
			n = -n
			off = -off
		most = maxf(most, n.dot(p - s.mid) / maxf(off + play.hud.px(2), play.hud.px(9)))
	return most


## How far along a ray its model is hit, or INF.
func _hit(u: RefCounted, from: Vector3, way: Vector3) -> float:
	var known: Dictionary = play.board.units.by_id.get(u.id, {})
	if known.is_empty() or not known.get("n") is Node3D or known.n is Sprite3D:
		return INF
	var low := INF
	var all: Array = known.n.find_children("*", "MeshInstance3D", true, false)
	for m: MeshInstance3D in all:
		if not _walls.has(m.mesh):
			_walls[m.mesh] = m.mesh.generate_triangle_mesh()
		if _walls[m.mesh] == null:
			continue
		var t: Transform3D = Transform3D(known.n.basis, known.n.position) * _within(m, known.n)
		var back := t.affine_inverse()
		var hit: Dictionary = _walls[m.mesh].intersect_ray(back * from, back.basis * way)
		if not hit.is_empty():
			low = minf(low, (t * hit.position - from).dot(way))
	return low


## Who is under a point of the screen, of those who pass `but`. `sure`: not he who is only near it.
func at(screen: Vector2, but := Callable(), sure := false) -> RefCounted:
	var cam: Camera3D = play.board.cam
	var land: Vector2 = cam.pick(screen)
	var from := cam.project_ray_origin(screen)
	var way := cam.project_ray_normal(screen)
	var front: RefCounted = null # the nearest to the eye of those it is well inside of
	var near := INF
	var best: RefCounted = null
	var low := INF
	for u: RefCounted in play.world.units:
		if u.hp <= 0.0 or absf(u.pos.x - land.x) > 7.0 or absf(u.pos.y - land.y) > 9.0 or not play.select.shown(u) or (but.is_valid() and not but.call(u)):
			continue
		var deep := INF
		var out := INF
		if u.d.has("resource"):
			if Geometry2D.is_point_in_polygon(screen, play.select.hull(u)):
				out = 2.0 - u.pos.y * 0.001
		elif u.structure:
			deep = _hit(u, from, way)
			if Rect2(play.world.plot(u.kind, u.pos)).has_point(land):
				out = 3.0
		else:
			var s := shape(u)
			out = _out(s, screen)
			if out > 1.6:
				continue
			deep = _hit(u, from, way) # at rest: close enough to how it moves
			if out > 1.0 and deep == INF:
				continue
			if out < SOLID:
				deep = minf(deep, s.deep.dot(way))
		if deep < near:
			near = deep
			front = u
		if out < low:
			low = out
			best = u
	return front if front != null or sure else best
