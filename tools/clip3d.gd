extends SceneTree
## godot --fixed-fps 12 --resolution 960x540 --path . -s tools/clip3d.gd -- map=foundry hd=1 pack=0 <folder> from=<x>,<y>,<distance> to=<x>,<y>,<distance> frames=<from>-<to>/<all> [start=<seconds>]
## A walk of the camera over the 3D board as numbered pictures. Several runs can each take a share of the frames; ffmpeg joins them:
## ffmpeg -framerate 12 -i <folder>/%04d.png -c:v libx264 -crf 24 -pix_fmt yuv420p clip.mp4

const FPS := 12.0


func _init() -> void:
	var folder := ""
	var a := Vector3(0, 0, 0)
	var b := a
	var span := [0, 12, 12]
	var start := 0.0
	for s in OS.get_cmdline_user_args():
		if s.begins_with("from="):
			a = _place(s.substr(5))
		elif s.begins_with("to="):
			b = _place(s.substr(3))
		elif s.begins_with("frames="):
			span = Array(s.substr(7).replace("/", "-").split("-")).map(func(q: String) -> int: return int(q))
		elif s.begins_with("start="):
			start = float(s.substr(6))
		elif s.begins_with("/"):
			folder = s
	var air: GDScript = load("res://view/hd/air.gd")
	air.held = start
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.play.show_all(false)
	board.reveal = true
	board.look_now()
	board.cam.set_process(false)
	RenderingServer.render_loop_enabled = false # undrawn frames still move the time of the shaders on, so every share of the clip fits the next
	for i in span[0]:
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in range(span[0], span[1]):
		var p := a.lerp(b, float(i) / maxf(1.0, span[2] - 1.0))
		air.held = start + i / FPS
		board.cam.loose = false
		board.cam.dist = p.z
		board.cam.look_at_place(Vector2(p.x, p.y))
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%04d.png" % [folder, i])
	quit()


static func _place(s: String) -> Vector3:
	var q := s.split(",")
	return Vector3(float(q[0]), float(q[1]), float(q[2]))
