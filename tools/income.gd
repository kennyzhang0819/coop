extends SceneTree
## What a base brings in a minute: godot --headless --path . -s tools/income.gd [-- map=moor]
## Beside Liquipedia's figures for eight patches and for one geyser: docs/values.md.

const World := preload("res://sim/world.gd")


func _init() -> void:
	var map := "moor"
	for a in OS.get_cmdline_user_args():
		map = a.trim_prefix("map=")
	for n: int in [1, 4, 6, 8]:
		print("%d drills: %4d a minute" % [n, measure(map, n, 0)])
	for n: int in [1, 2]:
		print("%d pumps: %3d a minute" % [n, measure(map, 0, n)])
	quit()


func measure(map: String, ore: int, oil: int) -> int:
	var w := World.new()
	w.begin({"mission": map, "commanders": ["marshal"], "seed": 3, "camps": false, "ready": true})
	var drills: Array = w._houses.filter(func(b: RefCounted) -> bool: return b.d.has("drill"))
	var pumps: Array = w._houses.filter(func(b: RefCounted) -> bool: return b.d.has("gas"))
	for b: RefCounted in drills.slice(ore) + pumps.slice(oil):
		w.gone(b)
	for i in 20 * 10:
		w.step()
	var had: float = w.players[0].mined
	for i in 20 * 120:
		w.step()
	return roundi((w.players[0].mined - had) / 2.0)
