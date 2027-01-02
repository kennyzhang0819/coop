extends SceneTree
## What hundreds of bodies in the picture cost the processor: godot --headless --path . -s tools/swarm_view.gd -- [foes=350] [allies=80] [frames=120] [map=bell]
## Without a card, so nothing about the card: for that `tools/split3d.gd` or `stress=400` on a real machine. Every body is in view,
## which is worse than any fight. docs/speed.md, A swarm.

const Scene := preload("res://tools/stand_scene.gd")
const MID := Vector2(62, 58)


func _init() -> void:
	var o := {"foes": 350, "allies": 80, "frames": 120, "map": "bell"}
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
		w.command(side, {"c": "order", "units": all.filter(func(u: RefCounted) -> bool: return u.owner == side).map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": MID}})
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
		print("%-16s show_all %.2f ms, limbs and the rest of a frame %.2f ms" % [what, own[o.frames / 2], rest[o.frames / 2]])
	board.free()
	quit()
