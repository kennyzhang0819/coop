extends SceneTree
## What a base brings in a minute, by workers: godot --headless --path . -s tools/income.gd [-- map=moor_wide]
## Beside Liquipedia's figures for eight patches and for one geyser: docs/values.md.

const World := preload("res://sim/world.gd")


func _init() -> void:
	var map := "moor"
	for a in OS.get_cmdline_user_args():
		map = a.trim_prefix("map=")
	for n: int in [1, 8, 12, 16, 20, 24, 30]:
		print("%2d at ore: %4d a minute" % [n, measure(map, n, 0)])
	for n: int in [1, 2, 3, 4]:
		print("%2d at a pump: %3d a minute" % [n, measure(map, 0, n)])
	quit()


func measure(map: String, ore: int, oil: int) -> int:
	var w := World.new()
	w.begin({"mission": map, "commanders": ["marshal"], "seed": 3, "camps": false})
	var hall: RefCounted = w.nearest_hall(Vector2.ZERO, 0)
	for u: RefCounted in w.units.filter(func(u: RefCounted) -> bool: return u.worker):
		w.gone(u)
	w.step()
	w.man(hall, ore + oil)
	if oil > 0:
		var v: RefCounted = w.units.filter(func(u: RefCounted) -> bool: return u.d.get("resource", "") == "gas" and u.pos.distance_to(hall.pos) < w.MINES)[0]
		var b: RefCounted = w.raise(0, "oil_pump", v.pos)
		b.built = 1.0
		w.command(0, {"c": "order", "units": w.units.filter(func(u: RefCounted) -> bool: return u.worker).map(func(u: RefCounted) -> int: return u.id), "o": {"t": "gather", "u": b.id}})
	for i in 20 * 20:
		w.step()
	var had: float = w.players[0].mined
	for i in 20 * 120:
		w.step()
	return roundi((w.players[0].mined - had) / 2.0)
