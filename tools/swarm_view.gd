extends SceneTree
## What hundreds of bodies in the picture cost the processor: godot --headless --path . -s tools/swarm_view.gd -- [foes=350] [allies=80] [frames=120] [map=bell] [fight=1]
## Without a card, so nothing about the card: for that `tools/split3d.gd` or `stress=400` on a real machine. Every body is in view,
## which is worse than any fight. docs/speed.md, A swarm.

const Scene := preload("res://tools/stand_scene.gd")
const MID := Vector2(62, 58)


func _init() -> void:
	var o := {"foes": 350, "allies": 80, "frames": 120, "map": "bell", "fight": 1}
	for a in OS.get_cmdline_user_args():
		var v := a.get_slice("=", 1)
		o[a.get_slice("=", 0)] = int(v) if v.is_valid_int() else v
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open(o.map)
	var w: RefCounted = board.world
	board.reveal = true
	board.cam.look_at_place(MID)
	var all: Array = []
	for i: int in o.foes + o.allies:
		var foe: bool = i < o.foes
		var kind: String = Scene.SWARM[i % Scene.SWARM.size()] if foe else Scene.ALLIES[i % Scene.ALLIES.size()]
		var at := MID + Vector2.from_angle(i * 2.4) * sqrt(i) * 0.75
		var u: RefCounted = w.spawn(kind, 2 if foe else 1, w.near_free(at))
		u.born = -99
		u.hp_max = 1e6
		u.hp = 1e6
		all.append(u)
	for side: int in [1, 2]:
		w.command(side, {"c": "order", "units": all.filter(func(u: RefCounted) -> bool: return u.owner == side).map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove" if o.fight else "move", "p": MID + (Vector2.ZERO if o.fight else Vector2(30, 0))}})
	for i in 40:
		w.step()
	board.units.show_all(w, 1.0, true, 0.05)
	board.units.thrifty = false # whoever is out of the picture costs as if he were in it
	var bones := 0
	var meshes := 0
	var nodes := 0
	for u: RefCounted in all:
		if board.units.by_id.has(u.id):
			var n: Node = board.units.by_id[u.id].n
			nodes += 1 + n.find_children("*", "", true, false).size()
			meshes += n.find_children("*", "MeshInstance3D", true, false).size()
			for b: Skeleton3D in n.find_children("*", "Skeleton3D", true, false):
				bones += b.get_bone_count()
	print("%d bodies: %d nodes, %d meshes, %d bones" % [all.size(), nodes, meshes, bones])
	Engine.max_fps = 0
	for what: String in ["all", "limbs still", "not shown anew"]:
		if what == "limbs still":
			for v: Dictionary in board.units.by_id.values():
				if v.play != null:
					v.play.process_mode = Node.PROCESS_MODE_DISABLED
		var own := PackedFloat64Array()
		var rest := PackedFloat64Array()
		for i: int in o.frames:
			if i % 3 == 0:
				w.step()
			var t0 := Time.get_ticks_usec()
			if what != "not shown anew":
				board.units.show_all(w, (i % 3 + 1) / 3.0, true, 1.0 / 60.0)
			var t1 := Time.get_ticks_usec()
			own.append((t1 - t0) / 1000.0)
			await process_frame
			rest.append((Time.get_ticks_usec() - t1) / 1000.0)
		own.sort()
		rest.sort()
		print("%-16s show_all %.2f ms, limbs and the rest of a frame %.2f ms (the quickest fifth, the machine has moods); the slowest tenth over %.2f and %.2f" % [what, own[o.frames / 5], rest[o.frames / 5], own[o.frames * 9 / 10], rest[o.frames * 9 / 10]])
	board.set_process(false)
	var fx := PackedFloat64Array()
	for i: int in o.frames: # effects and bars, with their events
		if i % 3 == 0:
			w.step()
			board.fx.take(w)
		for u: RefCounted in all.slice(0, all.size() / 2):
			u.hp = u.hp_max * 0.5
		var t0 := Time.get_ticks_usec()
		board.fx.show_all(w, (i % 3 + 1) / 3.0, true, 1.0 / 60.0)
		fx.append((Time.get_ticks_usec() - t0) / 1000.0)
	fx.sort()
	print("effects and bars of half of them: %.2f ms; the slowest tenth over %.2f" % [fx[o.frames / 5], fx[o.frames * 9 / 10]])
	for blow in 3: # a skill that kills sixty at once
		for u: RefCounted in all.slice(blow * 60, blow * 60 + 60):
			w.hurt(u, 1e9, all[-1])
		w.step()
		var told := PackedStringArray()
		for i in 6:
			var t0 := Time.get_ticks_usec()
			if i == 0:
				board.fx.take(w)
			var t1 := Time.get_ticks_usec()
			board.units.show_all(w, 0.3, true, 1.0 / 60.0)
			var t2 := Time.get_ticks_usec()
			board.fx.show_all(w, 0.3, true, 1.0 / 60.0)
			told.append("%.1f + %.1f + %.1f" % [(t1 - t0) / 1000.0, (t2 - t1) / 1000.0, (Time.get_ticks_usec() - t2) / 1000.0])
			await process_frame
		print("60 die, events + units + effects in the next pictures: ", ", ".join(told))
		for i in 20:
			await process_frame
	board.free()
	quit()
