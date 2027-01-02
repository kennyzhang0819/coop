extends RefCounted
## What an ability or a power would do if one clicked now: who casts, how far he reaches, what shape it has and whom it touches, all by the
## sim's own numbers. marks3d.gd draws it. Nothing in the sim hits along a line or in a cone; what flies hits where it ends.

## Whom an area touches, as `near` is asked for it in sim/casts.gd and sim/powers.gd: foes or friends; what of them it passes over.
const TOUCHES := {
	"blast_charge": ["foe"], "blackout": ["foe"], "nuke": ["foe"], "corrode": ["foe"], "bile": ["foe"], "fungus": ["foe", "house"], "leap": ["foe"],
	"storm": ["foe", "house"], "storm_hex": ["foe", "house"], "nova_ball": ["foe", "air"], "slam": ["foe", "air"], "stasis": ["foe", "house"], "plague": ["foe", "ground"],
	"murk": ["foe", "air"], "timewarp": ["foe"], "wall_in": ["all", "house", "air"], "recall": ["own", "house"], "p_standard": ["friend"], "p_honey": ["friend"], "p_barrage": ["foe"], "p_sunstrike": ["foe"], "p_bile_rain": ["foe"], "p_sunbeam": ["foe"], "p_drool": ["foe", "house"], "hunt_pounce": ["foe"], "pack_leap": ["foe"],
}
## Each of them casts it, not only the nearest: the list in World._tell_cast.
const ALL_CAST: Array[String] = ["blink", "blink_dark", "shade", "burrow", "defend", "unload", "hatch", "bile", "lock_on", "nova_ball", "jump"]
const BALL := 5.95 # cells a second, as the nova flies
const WALKS: Array[String] = ["hatch", "shade"] # somebody goes there on foot

var play: Node


func _init(p: Node) -> void:
	play = p


## {who: the caster or null, reach: how far he can, from, at: where it happens, shape: circle, path, unit or spot, r, state: in, far or no,
## hits: [units], t: the unit meant or null}
func plan(a: Dictionary, p: Vector2, t: RefCounted) -> Dictionary:
	return _power(a.k, p) if a.t == "power" else _cast(a.a, p, t)


func _power(k: String, p: Vector2) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.power_data(0, k)
	var r: float = d.get("r", 0.0)
	return {"who": null, "reach": INF, "from": p, "at": p, "shape": "circle" if r > 0.0 else "spot", "r": r, "t": null,
		"state": "in" if w.power_error(0, k, p) == "" else "no", "hits": _touched(k, p, r)}


func _cast(a: String, p: Vector2, t: RefCounted) -> Dictionary:
	var w: RefCounted = play.world
	var ab: Dictionary = w.Defs.ABILITIES[a]
	var point: bool = ab.aim == "point"
	var u := caster(a, p if point or t == null else t.pos)
	if u == null:
		return {}
	var far: float = w.range_of(u, a)
	var out := {"who": u, "reach": far + u.r if far < 100.0 and not ab.has("free") else INF, "from": u.pos, "at": p, "t": t, "r": float(ab.get("r", 0.0)), "state": "in", "hits": [], "shape": "spot"}
	if not point:
		out.shape = "unit"
		if t == null:
			return out
		out.at = t.pos
		if not play.orders.casters().any(func(c: RefCounted) -> bool: return w.good_target(c, a, t)):
			out.state = "no"
			return out
	else:
		if ab.has("clamp"): # as far as he can that way
			out.at = u.pos + (p - u.pos).limit_length(far)
		elif a == "nova_ball":
			out.at = u.pos + (p - u.pos).limit_length(BALL * float(ab.time))
			out.shape = "path"
		elif a in WALKS:
			out.shape = "path"
		if a == "defend":
			out.r = 5.0
		if out.r > 0.0 and out.shape != "path":
			out.shape = "circle"
		if w.point_error(u, a, p) != "":
			out.state = "no"
	if out.state == "in" and not ab.has("clamp") and u.pos.distance_to(out.at) > out.reach + (t.r if t != null and not point else 0.0):
		out.state = "no" if u.structure or u.d.has("rooted") or u.d.speed <= 0.0 else "far" # who cannot walk does not get there
	out.hits = _touched(a, out.at, out.r, u if a == "recall" else null)
	return out


## Who would cast it: of those who can the nearest, and who has none waiting before who has.
func caster(a: String, at: Vector2) -> RefCounted:
	var w: RefCounted = play.world
	var all: Array = play.orders.casters()
	var able := all.filter(func(u: RefCounted) -> bool: return w.cast_error(u, a) == "")
	if able.is_empty():
		able = all
	var best: RefCounted = null
	var low := INF
	for u: RefCounted in able:
		var d: float = u.pos.distance_to(at) + (0.0 if a in ALL_CAST else w._queued(u, a) * 100.0)
		if d < low or d == low and u.id < best.id:
			low = d
			best = u
	return best


func _touched(k: String, at: Vector2, r: float, but: RefCounted = null) -> Array:
	if not TOUCHES.has(k) or r <= 0.0:
		return []
	var w: RefCounted = play.world
	var how: Array = TOUCHES[k]
	var all: Array = []
	for team: int in {"foe": [1], "all": [0, 1]}.get(how[0], [0]):
		all.append_array(w.near(at, r, team))
	return all.filter(func(u: RefCounted) -> bool:
		if u == but or u.d.has("resource") or not play.select.shown(u):
			return false
		return not (how[0] == "own" and u.owner != 0 or "house" in how and u.structure or "air" in how and u.air or "ground" in how and not u.air))
