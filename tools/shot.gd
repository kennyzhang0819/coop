extends SceneTree
## godot --path . -s tools/shot.gd -- <out.png> [seconds of play]: a picture of the board.

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var board: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(board)
	await process_frame
	for i in int(float(args[1] if args.size() > 1 else "20") * 20):
		board.world.step()
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()
