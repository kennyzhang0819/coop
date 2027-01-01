extends SceneTree
## How bodies behave in a crowd, in numbers: godot --headless --path . -s tools/crowd_bench.gd. docs/speed.md says what they mean.

const World := preload("res://sim/world.gd")
const Scenes := preload("res://tools/sim_scenes.gd")
const Defs := preload("res://sim/defs.gd")
const MIX: Array[String] = ["archer", "wolf", "thornblade", "archer", "quillback", "howitzer", "archer", "wolf", "ironbark", "thornblade", "archer", "rhino"]
const FLY: Array[String] = ["skyhawk", "dew_lens", "bat", "chopper"]


static func fresh(seed_ := 1) -> World:
	var w := World.new()
	w.begin({"mission": "trains", "commanders": ["marshal", "gardener"], "seed": seed_, "squad": false})
	return w


static func crowd(w: World, kinds: Array[String], n: int, at: Vector2, wide: int, gap: float, owner := 0) -> Array:
	var out: Array = []
	for i in n:
		var step := Vector2(i % wide, i / wide) * gap
		var p := at + Vector2(step.x, step.y * signf(Scenes.at(0, 1).y - Scenes.at(0, 0).y))
		var k: String = kinds[i % kinds.size()]
		out.append(w.spawn(k, owner, p if Defs.UNITS[k].air else w.near_free(p)))
	return out


static func order(w: World, them: Array, to: Vector2, how := "move") -> void:
	w.command(them[0].owner, {"c": "order", "units": them.map(func(u: RefCounted) -> int: return u.id), "o": {"t": how, "p": to}})


## How deep bodies stand in one another, as a share of the distance they need: [mean over all bodies of their worst, worst of all].
static func overlap(them: Array) -> Array:
	var sum := 0.0
	var worst := 0.0
	for u: RefCounted in them:
		var mine := 0.0
		for o: RefCounted in them:
			if o != u and o.air == u.air:
				mine = maxf(mine, 1.0 - u.pos.distance_to(o.pos) / (u.r + o.r))
		sum += mine
		worst = maxf(worst, mine)
	return [sum / them.size(), worst]


## Seconds until `share` of them have come within `near` of a point and, if asked, stand.
static func until(w: World, them: Array, to: Vector2, near: float, share: float, most: float, stand := false) -> float:
	for i in Defs.ticks(most):
		w.step()
		var n := 0
		for u: RefCounted in them:
			if u.pos.distance_to(to) < near and not (stand and (u.moving or not u.orders.is_empty())):
				n += 1
		if n >= them.size() * share:
			return (i + 1) * World.DT
	return INF


static func jostle(w: World, them: Array, seconds: float) -> float:
	var way := 0.0
	for i in Defs.ticks(seconds):
		w.step()
		for u: RefCounted in them:
			way += u.was.distance_to(u.pos)
	return way / them.size() / seconds


func settle(name: String, kinds: Array[String], n: int, from: Vector2, to: Vector2) -> void:
	var w := fresh()
	var them := crowd(w, kinds, n, from, 10, 1.7)
	order(w, them, to)
	var there := until(w, them, to, 14.0, 0.95, 40.0, true)
	var deep := overlap(them)
	var stir := jostle(w, them, 4.0)
	var later := overlap(them)
	print("%-28s 95%% stand after %5.1f s, overlap %4.1f%% (worst %4.1f%%), 4 s later %4.1f%% (%4.1f%%), each shifts %.3f cells a second" % [name, there, deep[0] * 100, deep[1] * 100, later[0] * 100, later[1] * 100, stir])


func _init() -> void:
	settle("60 walk to a point", MIX, 60, Scenes.at(42, 48), Scenes.at(80, 55))
	settle("200 walk to a point", MIX, 200, Scenes.at(36, 42), Scenes.at(80, 57))
	settle("40 fly to a point", FLY, 40, Scenes.at(42, 48), Scenes.at(80, 55))
	settle("8 archers", ["archer"], 8, Scenes.at(42, 48), Scenes.at(60, 55))

	var w := fresh()
	var them := crowd(w, MIX, 120, Scenes.at(34, 72), 12, 1.4)
	order(w, them, Scenes.at(75, 57))
	var half := until(w, them, Scenes.at(75, 57), 14.0, 0.5, 60.0)
	print("%-28s half are down after %.1f s, 95%% after %.1f s" % ["120 down the ramps", half, half + until(w, them, Scenes.at(75, 57), 14.0, 0.95, 60.0)])

	w = fresh()
	var a := crowd(w, MIX, 40, Scenes.at(50, 50), 5, 1.4)
	var b := crowd(w, MIX, 40, Scenes.at(76, 50), 5, 1.4, 1)
	order(w, a, Scenes.at(82, 55))
	order(w, b, Scenes.at(50, 55))
	print("%-28s 95%% there after %.1f s" % ["40 through 40", until(w, a + b.filter(func(_u: RefCounted) -> bool: return false), Scenes.at(82, 55), 8.0, 0.95, 40.0)])

	for kind: String in ["wolf", "thornblade"]:
		w = fresh()
		them = crowd(w, [kind], 24, Scenes.at(56, 52), 4, 1.0)
		var foe: RefCounted = w.spawn("brute", 2, Scenes.at(70, 56))
		foe.hp_max = 1e6
		foe.hp = 1e6
		foe.buffs["stun"] = {"until": 99999, "v": 1.0}
		order(w, them, Scenes.at(70, 56), "amove")
		until(w, them, foe.pos, 0.0, 1.0, 8.0)
		var hits := {}
		for i in Defs.ticks(3.0):
			w.step()
			for e: Dictionary in w.events:
				if e.e == "fire":
					hits[e.u] = true
		print("%-28s %d of 24 bite, overlap %.1f%% (worst %.1f%%)" % ["%s round a brute" % kind, hits.size(), overlap(them)[0] * 100, overlap(them)[1] * 100])
	quit()
