extends SceneTree
## Films a walk on the moor: xvfb-run -a -s "-screen 0 960x540x24" godot --fixed-fps 12 --resolution 960x540 --path . -s tools/paths_clip.gd --
## map=moor <folder>:<headon|turn|melee|idle> [frames=60] [from=<seconds into it>]. Then: ffmpeg -framerate 12 -i <folder>/%03d.jpg out.mp4

const MIX: Array[String] = ["archer", "wolf", "thornblade", "archer", "quillback", "howitzer", "archer", "wolf", "ironbark", "thornblade", "archer", "rhino"]
const LOOK := {"headon": [Vector2(128, 64), 36.0, 5.5], "turn": [Vector2(82, 104), 34.0, 1.5], "melee": [Vector2(92, 36), 22.0, 1.5], "idle": [Vector2(96, 36), 30.0, 1.5]}

var board: Node


func crowd(kinds: Array[String], n: int, at: Vector2, wide: int, gap := 1.5, owner := 0) -> Array:
	var ids: Array = []
	for i in n:
		ids.append(board.world.spawn(kinds[i % kinds.size()], owner, board.world.near_free(at + Vector2(i % wide - wide * 0.5, i / wide - n / wide * 0.5) * gap)).id)
	return ids


func send(ids: Array, o: Dictionary) -> void:
	board.world.command(board.world.unit(ids[0]).owner, {"c": "order", "units": ids, "o": o})


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	board.cam.loose = false
	var frames := 60
	var from := -1.0
	var what := ""
	var folder := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("frames="):
			frames = int(a.substr(7))
		elif a.begins_with("from="):
			from = float(a.substr(5))
		elif ":" in a and not "=" in a:
			what = a.get_slice(":", 1)
			folder = a.get_slice(":", 0)
	DirAccess.make_dir_recursive_absolute(folder)
	match what:
		"headon":
			send(crowd(MIX, 18, Vector2(128, 48), 5), {"t": "move", "p": Vector2(128, 82)})
			send(crowd(MIX, 18, Vector2(128, 82), 5), {"t": "move", "p": Vector2(129, 46)})
		"turn":
			send(crowd(MIX, 40, Vector2(64, 98), 6), {"t": "move", "p": Vector2(92, 118)})
		"melee":
			var foe: RefCounted = board.world.spawn("brute", 2, Vector2(96, 36))
			foe.hp_max = 1e6
			foe.hp = 1e6
			foe.buffs["stun"] = {"until": 99999, "v": 1.0, "by": 0}
			for i in 10:
				board.world.step()
			send(crowd(["wolf", "thornblade"], 18, Vector2(84, 36), 4, 1.2), {"t": "amove", "p": foe.pos})
		"idle":
			crowd(["archer", "wolf", "thornblade"], 15, Vector2(96, 36), 3, 1.1)
			send(crowd(MIX, 16, Vector2(84, 36), 4), {"t": "move", "p": Vector2(110, 36)})
	board.cam.dist = LOOK[what][1]
	board.cam.look_at_place(LOOK[what][0])
	RenderingServer.render_loop_enabled = false
	for i in int((LOOK[what][2] if from < 0.0 else from) * 12.0):
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in frames:
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%03d.jpg" % [folder, i], 0.9)
	quit()
