extends RefCounted
## Garrisons far from everybody are no bodies at all: they lie folded up as a list, and stand there again before anybody can see them.
## A group of foe.gd sleeps if it has `sleeps`; then it may have no `ids` for a while, and `count` and `worth` say what it is.

const NEAR := 26.0 # cells round its men: farther than anybody sees or shoots
const FAR := 34.0


## Once every half second. True while it lies folded.
static func tend(w: RefCounted, g: Dictionary) -> bool:
	if not g.get("sleeps", false):
		return false
	if g.has("folded"):
		if _anybody(w, g, NEAR):
			_wake(w, g)
			return false
		return true
	if g.angry < 0 and w.tick % 40 < 10 and not _anybody(w, g, FAR):
		return _fold(w, g)
	return false


static func lies(g: Dictionary) -> bool:
	return g.has("folded")


static func count(g: Dictionary) -> int:
	return g.folded.size() if g.has("folded") else g.ids.size()


## More men for a group, awake or not; they come out of a group of their own, which is no more.
static func join(w: RefCounted, groups: Array, g: Dictionary, more: Dictionary) -> void:
	if g.has("folded"):
		_wake(w, g)
	g.ids.append_array(more.ids)
	g.posts.merge(more.posts)
	g.erase("reach")
	groups.erase(more)


static func _anybody(w: RefCounted, g: Dictionary, far: float) -> bool:
	if not g.has("reach"):
		g["reach"] = 2.0
		for p: Vector2 in g.posts.values():
			g.reach = maxf(g.reach, p.distance_to(g.at) + 1.0)
	for u: RefCounted in w._doers:
		if u.team == 0 and u.hp > 0.0 and u.pos.distance_squared_to(g.at) < (far + g.reach) * (far + g.reach):
			return true
	if w.seen_at(g.at): # somebody looks there from afar
		return true
	return g.posts.values().any(func(p: Vector2) -> bool: return w.seen_at(p))


static func _fold(w: RefCounted, g: Dictionary) -> bool:
	var us: Array = g.ids.map(w.unit).filter(func(u: RefCounted) -> bool: return u != null and u.hp > 0.0)
	if us.is_empty() or us.any(func(u: RefCounted) -> bool: return not u.orders.is_empty() or u.tgt != 0 or not u.buffs.is_empty() or not u.channel.is_empty() or w.tick - u.hit_tick < 200):
		return false
	g["folded"] = us.map(func(u: RefCounted) -> Array: return [u.kind, u.pos, u.hp / u.hp_max, u.face])
	g.folded_at = w.tick
	for u: RefCounted in us:
		u.hp = 0.0
		u.tag = "dead" # without a word: nobody died
	g.ids = []
	g.posts = {}
	for i in us.size():
		g.posts[-1 - i] = us[i].pos
	return true


static func _wake(w: RefCounted, g: Dictionary) -> void:
	var healed: float = (w.tick - int(g.folded_at)) / 20.0 * 0.01 # as they mend awake
	g.ids = []
	g.posts = {}
	for q: Array in g.folded:
		var u: RefCounted = w.spawn(q[0], 2, q[1])
		u.hp = u.hp_max * minf(1.0, q[2] + healed)
		u.face = q[3]
		u.born = w.tick - 2000
		g.ids.append(u.id)
		g.posts[u.id] = u.pos
	g.erase("folded")
