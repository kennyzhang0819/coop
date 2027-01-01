extends SceneTree
## How units walk, in numbers: godot --headless --path . -s tools/paths_bench.gd -- [open40,lake1,...|short|maps] [json=out.json] [seed=3: all begin a little elsewhere]
## tools/paths_bench.sh plays all of them side by side and can hold them against an earlier run. What the columns mean: docs/sim.md, How units move.

const Scenes := preload("res://tools/path_scenes.gd")
const COLS := [["n", 4, 0], ["lost", 4, 0], ["t50", 6, 1], ["t95", 6, 1], ["stand", 6, 1], ["late", 5, 2], ["way", 6, 3], ["way_most", 6, 2], ["jumps", 6, 2], ["spins", 6, 2], ["bend", 6, 2],
	["back", 6, 2], ["stall", 6, 2], ["rock", 6, 2], ["deep", 5, 2], ["lap", 5, 1], ["lap_end", 5, 1], ["lap_most", 5, 1], ["tremble", 7, 3], ["ms", 6, 2], ["ms_most", 6, 1]]


static func names(what: String) -> Array:
	var maps: Array = []
	for m: String in Scenes.MAPS:
		for n: int in [1, 12, 40, 100]:
			maps.append("%s_%d" % [m, n])
	return Scenes.SHORT if what == "short" else maps if what == "maps" else Scenes.SHORT + maps if what == "all" else Array(what.split(","))


static func row(name: String, r: Dictionary) -> String:
	var s := "%-12s" % name
	for c: Array in COLS:
		s += ("%*.*f" % [c[1] + 1, c[2], r[c[0]]]) if r.has(c[0]) else " ".repeat(c[1] + 1)
	for k: String in r:
		if not COLS.any(func(c: Array) -> bool: return c[0] == k):
			s += "  %s %.2f" % [k, r[k]]
	return s


func _init() -> void:
	var what := "all"
	var out := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("json="):
			out = a.substr(5)
		elif a.begins_with("seed="):
			Scenes.shift = Vector2.from_angle(int(a.substr(5)) * 2.4) * 0.07 * int(a.substr(5))
		elif a == "list":
			pass
		else:
			what = a
	if "list" in OS.get_cmdline_user_args():
		print("\n".join(names("all" if what == "list" else what)))
		quit()
		return
	var head := "%-12s" % ""
	for c: Array in COLS:
		head += ("%" + str(c[1] + 1) + "s") % str(c[0]).left(c[1])
	print(head)
	var all := {}
	for n: String in names(what):
		var r := Scenes.new(n).play()
		all[n] = r
		print(row(n, r))
	if out != "":
		FileAccess.open(out, FileAccess.WRITE).store_string(JSON.stringify(all))
	quit()
