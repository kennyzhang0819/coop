extends SceneTree
## godot --headless --path . -s tests/freeze_check.gd [-- seeds=12] [first=1]
## No tick goes on for ever: fights of everybody against everybody on every map, with casts, houses, orders out of the blue, and
## the dead replaced between two ticks. A thread of its own says where it is stuck, and ends it. To hunt longer: seeds=500.

const World := preload("res://sim/world.gd")
const Defs := preload("res://sim/defs.gd")
const MAPS: Array[String] = ["foundry", "moor", "mesa", "trains", "nights", "bell"]
const TICKS := 300
const MANY := 130
const LONG := 20000 # ms; a tick takes 3, and the machine may be busy

var bad := 0
var _since := 0 # when the tick began
var _where := ""
var _over := false


func _init() -> void:
	var seeds := 12
	var first := 1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("seeds="):
			seeds = int(a.substr(6))
		elif a.begins_with("first="):
			first = int(a.substr(6))
	Defs.load_all()
	var eye := Thread.new()
	eye.start(_watch)
	for i in range(first, first + seeds):
		game(i)
	_over = true
	eye.wait_to_finish()
	print("ok    %d games of %d ticks, and every tick ended" % [seeds, TICKS] if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _watch() -> void:
	while not _over:
		OS.delay_msec(200)
		var t := _since
		if t > 0 and Time.get_ticks_msec() - t > LONG:
			print("FAIL  a tick does not end: ", _where)
			OS.delay_msec(200) # or the line is lost
			OS.kill(OS.get_process_id())


## Whether a list of a bucket leads back into itself: whoever walks it then never comes out.
func rings(w: World) -> bool:
	for s: int in w._head:
		var n := 0
		while s >= 0:
			s = w._next[s]
			n += 1
			if n > w._who.size():
				return true
	return false


func game(seed_: int) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var movers: Array = []
	var houses: Array = []
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		if not d.has("resource") and not d.has("rail"):
			(houses if d.has("structure") else movers).append(k)
	var w := World.new()
	var who: Array = Defs.COMMANDERS.keys()
	w.begin({"mission": MAPS[seed_ % MAPS.size()], "commanders": [who[r.randi() % who.size()], who[r.randi() % who.size()]], "seed": seed_, "ore": 90000, "oil": 90000})
	var edge := Vector2(w.size) - Vector2.ONE * 4.0
	var mid := w.near_free(Vector2(r.randf_range(10, w.size.x - 10), r.randf_range(10, w.size.y - 10)))
	var spot := func(wide: float) -> Vector2: return (mid + Vector2(r.randfn(0, wide), r.randfn(0, wide))).clamp(Vector2.ONE * 4.0, edge)
	for t in TICKS:
		_where = "seed %d, %s, tick %d" % [seed_, MAPS[seed_ % MAPS.size()], w.tick]
		_since = Time.get_ticks_msec()
		var men: Array = w.units.filter(func(u: RefCounted) -> bool: return u.slot >= 0 and not u.structure)
		while men.size() < MANY:
			var k: String = movers[r.randi() % movers.size()]
			var p: Vector2 = spot.call(7.0)
			men.append(w.spawn(k, [0, 1, 2, 2][r.randi() % 4], p if Defs.UNITS[k].air else w.near_free(p)))
		var one: RefCounted = men[r.randi() % men.size()]
		var other: RefCounted = men[r.randi() % men.size()]
		if t % 9 == 0:
			var us: Array = men.filter(func(u: RefCounted) -> bool: return u == one or u.owner == one.owner and r.randf() < 0.4).map(func(u: RefCounted) -> int: return u.id)
			var to: Vector2 = spot.call(12.0) if r.randf() < 0.9 else Vector2(r.randf_range(-3, w.size.x + 3), r.randf_range(-3, w.size.y + 3))
			w.command(one.owner, {"c": "order", "units": us, "o": {"t": ["move", "amove", "amove", "patrol", "hold", "stop", "attack", "follow", "board"][r.randi() % 9], "p": to, "u": other.id}, "q": r.randf() < 0.2})
		elif t % 4 == 0 and not one.d.abilities.is_empty():
			one.energy = one.energy_max
			w.command(one.owner, {"c": "order", "units": [one.id], "o": {"t": "cast", "a": one.d.abilities[r.randi() % one.d.abilities.size()], "p": one.pos + Vector2(r.randfn(0, 5), r.randfn(0, 5)), "u": other.id}})
		if t % 25 == 0:
			w.spawn(houses[r.randi() % houses.size()], r.randi() % 3, spot.call(9.0).floor())
		if t % 13 == 0:
			if r.randf() < 0.5:
				w.kill(one, null)
			else:
				w.gone(one)
		for when: String in ["before", "after"]:
			if when == "after":
				w.step()
			if rings(w):
				print("FAIL  a bucket leads into itself %s the step: %s" % [when, _where])
				bad += 1
				_since = 0
				return
		_since = 0
