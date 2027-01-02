extends SceneTree
## What a frame of the Last Stand costs the processor, part by part, as tools/hero_bot.gd plays it:
## godot --headless --path . -s tools/stand_cost.gd -- mode=stand me=hunger at=3,10,15,19 [frames=240] [still=1] [thick=150]
## thick: from that minute on it waits up to two more for so many enemies, and looks where they stand closest; still: the hero does nothing.
## At each minute some seconds at 60 frames, three to a tick. There is no card here, so nothing about that. docs/speed.md, A swarm.

const Bot := preload("res://tools/hero_bot.gd")
var _cost := {} # part -> ms in this frame


func _took(part: String, t: int) -> int:
	var now := Time.get_ticks_usec()
	_cost[part] = _cost.get(part, 0.0) + (now - t) / 1000.0
	return now


func _init() -> void:
	var o := {"at": "3,10,15,19", "frames": "240", "still": "0", "thick": "0"}
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	Engine.max_fps = 0
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	var mine: Array = [] # who does something each frame; called by hand, each by its clock
	for n: Node in root.find_children("*", "", true, false):
		if n.is_processing() and n.get_script() != null and n.has_method("_process"):
			n.set_process(false)
			if n != board:
				mine.append([n.get_script().resource_path.get_file().trim_suffix(".gd"), n])
	var w: RefCounted = board.world
	var bot := Bot.new()
	bot.still = o.still == "1"
	var many := int(o.thick)
	for at: String in o.at.split(","):
		var till := int(float(at) * 1200.0)
		while many > 0 and w.tick < till + 2400 and w.state == "playing" and (w.tick < till or _foes(w).size() < many):
			if w.tick % 10 == 0:
				bot.think(w)
			w.step()
			if w.tick % 20 == 0:
				board.units.show_all(w, 1.0, true, 1.0)
				await process_frame
		till = maxi(till, w.tick + 60)
		while w.tick < till and w.state == "playing":
			if w.tick % 10 == 0:
				bot.think(w)
			w.step()
			if till - w.tick < 100:
				board.fx.take(w)
				board.play.heard()
			if w.tick % 20 == 0:
				board.units.show_all(w, 1.0, true, 1.0)
				await process_frame
		if w.state != "playing":
			print("%s at %d:%02d" % [w.state, w.tick / 1200, w.tick / 20 % 60])
			break
		if many > 0:
			var best := Vector2(64, 74)
			var most := 0
			for u: RefCounted in _foes(w):
				var n: int = w.near(u.pos, 8.0, 1).size()
				if n > most:
					most = n
					best = u.pos
			board.play.hunt.follows = false
			board.cam.look_at_place(best)
		await _look(board, w, bot, mine, int(o.frames), at)
	board.free()
	quit()


func _foes(w: RefCounted) -> Array:
	return w.units.filter(func(u: RefCounted) -> bool: return u.team == 1 and not u.structure)


func _look(board: Node, w: RefCounted, bot: RefCounted, mine: Array, frames: int, at: String) -> void:
	var all: Array = []
	var dead := 0
	for i in frames + 30:
		_cost = {}
		var died := 0
		var t := Time.get_ticks_usec()
		if i % 3 == 0:
			if w.tick % 10 == 0:
				bot.think(w)
			t = Time.get_ticks_usec()
			w.step()
			t = _took("sim, beside", t)
			died = w.events.filter(func(e: Dictionary) -> bool: return e.e == "die").size()
			t = Time.get_ticks_usec()
			board.fx.take(w)
			t = _took("events", t)
			board.play.heard()
			t = _took("heard", t)
			if w.tick % 6 == 0:
				board.look_now()
				t = _took("fog", t)
		board.units.show_all(w, (i % 3 + 1) / 3.0, false, 1.0 / 60.0)
		t = _took("units", t)
		board.fx.show_all(w, (i % 3 + 1) / 3.0, false, 1.0 / 60.0)
		t = _took("effects", t)
		for q: Array in mine:
			if is_instance_valid(q[1]):
				q[1]._process(1.0 / 60.0)
				t = _took(q[0], t)
		await process_frame
		_took("limbs and the engine", t)
		if i >= 30:
			_cost["died"] = died
			all.append(_cost)
		dead += died
	var sum := func(c: Dictionary) -> float: return c.keys().filter(func(k: String) -> bool: return not k in ["died", "sim, beside"]).reduce(func(s: float, k: String) -> float: return s + c[k], 0.0)
	all.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return sum.call(a) < sum.call(b))
	print("\nminute %s: %d enemies, %d allies, %d bodies in the picture, %d died; half the frames under %.1f ms, 19 of 20 under %.1f, the worst %.1f" % [at, w.units.filter(func(u: RefCounted) -> bool: return u.team == 1 and not u.structure).size(), w.units.filter(func(u: RefCounted) -> bool: return u.owner == 1 and not u.structure).size(), board.units._many, dead, sum.call(all[all.size() / 2]), sum.call(all[all.size() * 19 / 20]), sum.call(all[-1])])
	var mean := {}
	for c: Dictionary in all:
		for k: String in c:
			mean[k] = mean.get(k, 0.0) + c[k] / all.size()
	var keys := mean.keys().filter(func(k: String) -> bool: return k != "died" and mean[k] > 0.03)
	keys.sort_custom(func(a: String, b: String) -> bool: return mean[a] > mean[b])
	print("  mean   ", ", ".join(keys.map(func(k: String) -> String: return "%s %.2f" % [k, mean[k]])))
	for c: Dictionary in [all[-1], all[-2], all[-3]]:
		print("  worst  ", ", ".join(keys.filter(func(k: String) -> bool: return c.get(k, 0.0) > 0.3).map(func(k: String) -> String: return "%s %.1f" % [k, c[k]])), ", %d died" % c.died)
