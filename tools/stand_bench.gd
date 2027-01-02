extends SceneTree
## What a tick costs under a swarm, and how the swarm behaves: godot --headless --path . -s tools/stand_bench.gd -- [ticks=1700] [many=350] [allies=80] [runs=1] [seed=1] [land=1: the real fortress]
## With runs=2 each tick counts with its faster run, so that the machine's hiccups fall out. docs/speed.md, A swarm.

const Fort := preload("res://tools/fort_scene.gd")
const Scene := preload("res://tools/stand_scene.gd")
const PHASES: Array[String] = ["buckets", "detect", "sight", "grounds", "count", "units", "part", "shots", "zones", "rest"]

var _t := 0
var _now := {}


func mark(phase: String) -> void:
	_now[phase] = _now.get(phase, 0) + Time.get_ticks_usec() - _t
	_t = Time.get_ticks_usec()


func _init() -> void:
	var o := {"ticks": 1700, "many": 350, "allies": 80, "runs": 1, "seed": 1, "land": 0}
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = int(a.get_slice("=", 1))
	var ms := PackedFloat64Array()
	ms.resize(o.ticks)
	ms.fill(INF)
	var parts := {}
	var told := {}
	var units := 0
	var seen := {"walk": 0.0, "jumps": 0.0, "lap": 0.0, "laps": 0}
	for r: int in o.runs:
		var s: RefCounted = (Fort if o.land else Scene).new(o.seed, o.many, o.allies)
		s.w.probe = mark
		var was := {}
		var way := {}
		for i: int in o.ticks:
			s.drive()
			_now = {}
			var t0 := Time.get_ticks_usec()
			_t = t0
			s.w.step()
			var cost := (Time.get_ticks_usec() - t0) / 1000.0
			if cost < ms[i]:
				ms[i] = cost
				parts[i] = _now
			told[i] = s.told
			units = maxi(units, s.w._doers.size())
			if r > 0:
				continue
			for u in s.foes: # do they shake
				var step: Vector2 = u.pos - was.get(u.id, u.pos)
				was[u.id] = u.pos
				if step.length() > 0.02:
					seen.walk += 0.05
					if way.has(u.id) and absf(way[u.id].angle_to(step)) > 0.7:
						seen.jumps += 1.0
					way[u.id] = step
			if i % 50 == 49:
				seen.lap += lap(s.foes)
				seen.laps += 1
	var all := ms.duplicate()
	all.sort()
	var mean := 0.0
	for v in ms:
		mean += v / o.ticks
	print("%d bodies, %d ticks: mean %.2f  half %.2f  p95 %.2f  p99 %.2f  worst %.2f ms; over 12 ms: %d" % [units, o.ticks, mean, all[o.ticks / 2], all[int(o.ticks * 0.95)], all[int(o.ticks * 0.99)], all[-1], Array(ms).filter(func(v: float) -> bool: return v > 12.0).size()])
	print("they turn sharply %.2f times a second, stand in one another by %.1f %%" % [seen.jumps / maxf(seen.walk, 0.1), seen.lap / maxi(seen.laps, 1) * 100.0])
	var sum := {}
	for i: int in o.ticks:
		for p: String in parts[i]:
			sum[p] = sum.get(p, 0.0) + parts[i][p] / 1000.0 / o.ticks
	print("         ", "".join(PHASES.map(func(p: String) -> String: return "%8s" % p)))
	print("mean     ", "".join(PHASES.map(func(p: String) -> String: return "%8.2f" % sum.get(p, 0.0))))
	var order := range(o.ticks)
	order.sort_custom(func(a: int, b: int) -> bool: return ms[a] > ms[b])
	for i: int in order.slice(0, 10):
		print("%5d %5.1f" % [i, ms[i]], "".join(PHASES.map(func(p: String) -> String: return "%8.2f" % (parts[i].get(p, 0) / 1000.0))), told[i])
	quit()


## How deep each stands in its worst neighbour, as a share, mean.
func lap(us: Array) -> float:
	var sum := 0.0
	for u: RefCounted in us:
		var mine := 0.0
		for v: RefCounted in us:
			if v != u and absf(v.pos.x - u.pos.x) < 2.0 and absf(v.pos.y - u.pos.y) < 2.0 and u.air == v.air:
				mine = maxf(mine, 1.0 - u.pos.distance_to(v.pos) / (u.r + v.r))
		sum += mine
	return sum / maxi(us.size(), 1)
