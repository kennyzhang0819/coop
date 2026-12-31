extends RefCounted
## Who is selected, who is under the pointer, and the control groups. Holds ids only; the sim knows nothing of it.

const Units := preload("res://view/units3d.gd")

var play: Node
var ids: Array[int] = []
var sub := 0 # which of kinds() the command card is for
var hover := 0
var groups := {} # digit -> ids
var changed := 0 # goes up with every change
var has := {} # id -> true, the same as ids

var _as_of := Vector3i(-1, -1, -1) # what the lists below were made for: they are asked for many times a frame
var _them: Array = []
var _kinds: Array = []


func _init(p: Node) -> void:
	play = p


func clear_all() -> void:
	groups.clear()
	hover = 0
	put([])


# --- who ---

func them() -> Array:
	_look()
	return _them


func _look() -> void:
	var now := Vector3i(changed, play.world.tick, play.world.get_instance_id() % 1000003)
	if now == _as_of:
		return
	_as_of = now
	_them = []
	has.clear()
	var found := {}
	for id in ids:
		var u: RefCounted = play.world.unit(id)
		if u != null:
			_them.append(u)
			has[id] = true
			found[u.kind] = true
	_kinds = found.keys()
	var worth := {}
	for k: String in _kinds:
		worth[k] = _worth(k)
	_kinds.sort_custom(func(a: String, b: String) -> bool: return worth[a] > worth[b] if worth[a] != worth[b] else a < b)


## The enemy's, not what belongs to nobody.
static func foe(u: RefCounted) -> bool:
	return u.owner == 2


## Those of the selection the player commands.
func mine() -> Array:
	return them().filter(func(u: RefCounted) -> bool: return u.owner == 0)


static func ids_of(who: Array) -> Array:
	return who.map(func(u: RefCounted) -> int: return u.id)


## The kinds in the selection, the most telling first, as StarCraft II's subgroups.
func kinds() -> Array:
	_look()
	return _kinds


func _worth(kind: String) -> float:
	var d: Dictionary = play.world.Defs.UNITS[kind]
	if d.has("structure"):
		return -100.0 + (40.0 if not d.makes.is_empty() else 0.0) + (10.0 if d.get("hall", false) else 0.0) + d.ups.size()
	if d.has("worker"):
		return -10.0
	var base: Dictionary = play.world.Defs.UNITS[d.get("base", kind)]
	return (1000.0 if d.has("hero") else 0.0) + (400.0 if d.has("energy") else 0.0) + base.cost[0] * 0.1 + base.cost[1] * 0.4 + base.abilities.size() * 5.0 + (0.01 if d.has("base") else 0.0)


func kind() -> String:
	var k := kinds()
	return k[clampi(sub, 0, k.size() - 1)] if not k.is_empty() else ""


## The active subgroup.
func some() -> Array:
	var k := kind()
	return them().filter(func(u: RefCounted) -> bool: return u.kind == k)


## The selection as the panel lists it: by subgroup.
func sorted() -> Array:
	var order := kinds()
	var all := them()
	var out: Array = []
	for k: String in order:
		out.append_array(all.filter(func(u: RefCounted) -> bool: return u.kind == k))
	return out


# --- changing it ---

func put(who: Array) -> void:
	ids.assign(who)
	sub = 0
	changed += 1
	play.orders.quit()


func toggle(id: int) -> void:
	if id in ids:
		put(ids.filter(func(i: int) -> bool: return i != id))
	else:
		add([id])


## Own units only join own units.
func add(more: Array) -> void:
	var was := kind()
	var all: Array = ids.duplicate() if them().all(func(u: RefCounted) -> bool: return u.owner == 0) else []
	for id: int in more:
		if not id in all and (all.is_empty() or play.world.unit(id).owner == 0):
			all.append(id)
	put(all)
	sub = maxi(0, kinds().find(was))


func next_sub(back := false) -> void:
	var n := kinds().size()
	if n > 0:
		sub = posmod(clampi(sub, 0, n - 1) + (-1 if back else 1), n)
		changed += 1
		play.orders.quit()


## Drops who died, went into something or cannot be seen any more.
func prune() -> void:
	var w: RefCounted = play.world
	var was := kind()
	var keep := ids.filter(func(id: int) -> bool:
		var u: RefCounted = w.unit(id)
		return u != null and u.hp > 0.0 and u.inside == 0 and (u.owner == 0 or shown(u)))
	if keep.size() != ids.size():
		ids.assign(keep)
		changed += 1
		var at := kinds().find(was)
		if at < 0:
			play.orders.quit()
		sub = maxi(0, at)
	for g: int in groups:
		groups[g] = groups[g].filter(func(id: int) -> bool: return w.unit(id) != null)


# --- where they are on the screen ---

func shown(u: RefCounted) -> bool:
	if u.inside != 0 or u.hidden > 0.0:
		return false
	var w: RefCounted = play.world
	return u.team == 0 and not u.d.has("resource") or play.board.reveal or (w.known_at(u.pos) if u.structure or u.d.has("resource") else w.can_see(0, u))


func foot(u: RefCounted) -> Vector3:
	var p: Vector2 = u.was.lerp(u.pos, play.board.clock.part())
	return Vector3(p.x, play.board.ground.height_at(p) + (Units.FLY if u.air else 0.0), p.y)


func on_screen(p: Vector3) -> Vector2:
	return play.board.cam.unproject_position(p)


## A box round a building, as it stands on the screen.
func _hull(u: RefCounted) -> PackedVector2Array:
	if play.board.units.has_method("outline"):
		return play.board.units.outline(u, play.board.cam)
	var f := foot(u)
	var h: Vector2 = Vector2(u.r, float(u.d.get("bh", u.d.b)) / 2.0)
	var up: float = 0.9 if u.d.has("resource") else u.r * 1.15
	var pts := PackedVector2Array()
	for x: float in [-h.x, h.x]:
		for z: float in [-h.y, h.y]:
			for y: float in [0.0, up]:
				pts.append(on_screen(f + Vector3(x, y, z)))
	return Geometry2D.convex_hull(pts)


## The body of a unit on the screen: x, y and radius.
func body(u: RefCounted) -> Vector3:
	if play.board.units.has_method("body"):
		return play.board.units.body(u, play.board.cam, play.hud.px(9))
	var f := foot(u) + Vector3(0, u.r * 0.7, 0)
	var at := on_screen(f)
	var edge := on_screen(f + Vector3(u.r + 0.15, 0, 0))
	return Vector3(at.x, at.y, maxf(at.distance_to(edge), play.hud.px(9)))


## Who is under a point of the screen: units before houses, the nearest to the point first.
func at(screen: Vector2, but := Callable()) -> RefCounted:
	var land: Vector2 = play.board.cam.pick(screen)
	var best: RefCounted = null
	var low := INF
	for u: RefCounted in play.world.units:
		if u.hp <= 0.0 or absf(u.pos.x - land.x) > 7.0 or absf(u.pos.y - land.y) > 9.0 or not shown(u) or (but.is_valid() and not but.call(u)):
			continue
		var s := INF
		if u.structure or u.d.has("resource"):
			if Geometry2D.is_point_in_polygon(screen, _hull(u)):
				s = 1000.0 - foot(u).z
		else:
			var b := body(u)
			var off := (screen - Vector2(b.x, b.y)).length() / b.z
			if off <= 1.0:
				s = off
		if s < low:
			low = s
			best = u
	return best


func in_sight(u: RefCounted) -> bool:
	if not shown(u) or play.board.cam.is_position_behind(foot(u)):
		return false
	var b := body(u)
	return Rect2(Vector2.ZERO, play.hud.view).has_point(Vector2(b.x, b.y)) and not play.hud.solid(Vector2(b.x, b.y))


func box(r: Rect2) -> Array:
	var men: Array = []
	var houses: Array = []
	for u: RefCounted in play.world.units:
		if u.owner != 0 or u.hp <= 0.0 or not shown(u) or play.board.cam.is_position_behind(foot(u)):
			continue
		if u.structure:
			var hull := _hull(u)
			var q := Rect2(hull[0], Vector2.ZERO)
			for p in hull:
				q = q.expand(p)
			if r.intersects(q.grow(-q.size.x * 0.12)):
				houses.append(u.id)
		else:
			var b := body(u)
			var near := Vector2(b.x, b.y).clamp(r.position, r.end)
			if near.distance_to(Vector2(b.x, b.y)) <= b.z * 0.8:
				men.append(u.id)
	return men if not men.is_empty() else houses


## Everybody of a kind on the screen.
func alike(u: RefCounted) -> Array:
	return ids_of(play.world.units.filter(func(o: RefCounted) -> bool: return o.kind == u.kind and o.owner == u.owner and o.hp > 0.0 and in_sight(o)))


# --- whole groups of them ---

func army() -> Array:
	return ids_of(play.world.units.filter(func(u: RefCounted) -> bool:
		return u.owner == 0 and not u.structure and u.inside == 0 and u.hp > 0.0 and not u.d.has("worker") and not u.d.has("ghost") and u.d.gives == 0 and not u.kind in ["autogun", "nurse"]))


func idle() -> Array:
	return ids_of(play.world.units.filter(func(u: RefCounted) -> bool:
		return u.owner == 0 and u.d.has("worker") and u.orders.is_empty() and u.inside == 0 and u.hp > 0.0))


func warpers() -> Array:
	return ids_of(play.world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.d.has("warps") and u.built >= 1.0))


func halls() -> Array:
	return play.world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.d.get("hall", false))


func set_group(n: int, more: bool, take: bool) -> void:
	var who := ids_of(mine())
	if who.is_empty():
		return
	if take:
		for g: int in groups:
			groups[g] = groups[g].filter(func(id: int) -> bool: return not id in who)
	if more:
		for id: int in groups.get(n, []):
			if not id in who:
				who.append(id)
	groups[n] = who


func group(n: int) -> Array:
	return groups.get(n, []).filter(func(id: int) -> bool:
		var u: RefCounted = play.world.unit(id)
		return u != null and u.inside == 0 and u.owner == 0)


## Where most of them are: the one nearest to the middle of all.
func middle(who: Array) -> Vector2:
	var mid := Vector2.ZERO
	var us := who.map(func(id: int) -> RefCounted: return play.world.unit(id)).filter(func(u: RefCounted) -> bool: return u != null)
	if us.is_empty():
		return Vector2.INF
	for u: RefCounted in us:
		mid += u.pos / us.size()
	us.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.pos.distance_squared_to(mid) < b.pos.distance_squared_to(mid))
	return us[0].pos
