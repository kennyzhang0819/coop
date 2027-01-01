extends SceneTree
## What a tick of the sim costs: godot --headless --path . -s tools/sim_bench.gd -- [battle,goal,...] [ticks=400] [runs=2] [json=out.json] [map=moor] [side=250]
## Every scene is played `runs` times and each tick counts with its fastest, so that the machine's hiccups fall out. docs/speed.md

const Scenes := preload("res://tools/sim_scenes.gd")
const PHASES: Array[String] = ["buckets", "detect", "sight", "grounds", "count", "units", "part", "shots", "zones", "rest"]

var _t := 0
var _now := {}


func mark(phase: String) -> void:
	var t := Time.get_ticks_usec()
	_now[phase] = _now.get(phase, 0) + t - _t
	_t = Time.get_ticks_usec()


func _init() -> void:
	var names := Scenes.ALL.duplicate()
	var ticks := 400
	var runs := 2
	var out := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("ticks="):
			ticks = int(a.substr(6))
		elif a.begins_with("runs="):
			runs = int(a.substr(5))
		elif a.begins_with("map="):
			Scenes.mission = a.substr(4)
		elif a.begins_with("side="):
			Scenes.side_of = int(a.substr(5))
		elif a.begins_with("json="):
			out = a.substr(5)
		else:
			names.assign(a.split(","))
	var all := {}
	print("%-8s %5s %6s %6s %6s |" % ["ms", "units", "mean", "p95", "worst"], "".join(PHASES.map(func(p: String) -> String: return "%8s" % p)), "   print_of")
	for name in names:
		var best := PackedFloat64Array()
		best.resize(ticks)
		best.fill(INF)
		var parts := {}
		var peaks := {}
		var prints := []
		var many := 0
		for r in runs:
			var s := Scenes.new(name)
			for i in 10: # what a scene built at once costs is no part of it
				s.drive()
				s.world.step()
			s.world.probe = mark
			many = 0
			for i in ticks:
				s.drive()
				_now = {}
				var t0 := Time.get_ticks_usec()
				_t = t0
				s.world.step()
				var ms := (Time.get_ticks_usec() - t0) / 1000.0
				many += s.world.units.size()
				if ms < best[i]:
					best[i] = ms
					parts[i] = _now
			prints.append(s.world.print_of())
		var sum := {}
		for i in ticks:
			for p: String in parts[i]:
				sum[p] = sum.get(p, 0.0) + parts[i][p] / 1000.0 / ticks
				peaks[p] = maxf(peaks.get(p, 0.0), parts[i][p] / 1000.0)
		var mean := 0.0
		var at := 0
		for i in ticks:
			mean += best[i] / ticks
			at = i if best[i] > best[at] else at
		var sorted := best.duplicate()
		sorted.sort()
		var row := {"mean": mean, "p95": sorted[int(ticks * 0.95)], "worst": sorted[-1], "worst_tick": at + 11, "units": many / ticks, "phases": sum, "peaks": peaks, "print": prints[0]}
		all[name] = row
		print("%-8s %5d %6.2f %6.2f %6.2f |" % [name, row.units, mean, row.p95, row.worst], "".join(PHASES.map(func(p: String) -> String: return "%8.2f" % sum.get(p, 0.0))), "   ", prints[0], "" if prints.all(func(x: int) -> bool: return x == prints[0]) else "   NOT THE SAME TWICE")
		print("%-34s |" % ("  at worst (tick %d)" % row.worst_tick), "".join(PHASES.map(func(p: String) -> String: return "%8.2f" % (parts[at].get(p, 0) / 1000.0))))
	if out != "":
		FileAccess.open(out, FileAccess.WRITE).store_string(JSON.stringify(all, "\t"))
	quit()
