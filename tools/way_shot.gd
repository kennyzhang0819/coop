extends SceneTree
## The whole way of a player in pictures, each as he comes to it: title, the screen before a game, loading, the beginning, the last page with a new level,
## and back: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 -s tools/way_shot.gd -- pack=0 me=marshal game=freight out=/tmp/way
## Writes <out>_1_title.png to <out>_7_learn.png. What one has learned and set (user://profile.cfg, settings.cfg) is put back afterwards.

const Loading := preload("res://view/loading3d.gd")
const Profile := preload("res://view/profile.gd")

var board: Node
var out := "way"


func _init() -> void:
	var me := "marshal"
	var game := "freight"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.substr(4)
		elif a.begins_with("me="):
			me = a.substr(3)
		elif a.begins_with("game="):
			game = a.substr(5)
	var kept := {}
	for f: String in ["user://profile.cfg", "user://settings.cfg"]:
		kept[f] = FileAccess.get_file_as_bytes(f) if FileAccess.file_exists(f) else PackedByteArray()
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	var play: Node = board.play
	var menu: Control = play.hud.menu
	menu.greet()
	await _take("1_title")
	_press("play")
	menu.start._choose("me", me)
	menu.start._choose("game", game)
	await _take("2_page", 1.0)
	var told: Dictionary = board._told_of(game)
	RenderingServer.render_loop_enabled = true
	var l: Node = Loading.over(board, "", board.world.map, {}, told)
	l.say("Cliffs", 0.4)
	root.get_texture().get_image().save_png("%s_3_loading.png" % out)
	l.done()
	await process_frame
	RenderingServer.render_loop_enabled = false
	_press("start")
	board.set_process(false)
	for i in 60:
		board.world.step()
		play.heard()
	await _take("4_begins")
	for i in 1200:
		board.world.step()
		play.heard()
	await _take("5_minute")
	board.world.mission.finish(board.world, "won")
	play.heard()
	await _take("6_won")
	_press("learn")
	await _take("7_learn", 1.0)
	for f: String in kept:
		if kept[f].is_empty():
			DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
		else:
			FileAccess.open(f, FileAccess.WRITE).store_buffer(kept[f])
	quit()


func _press(id: String) -> void:
	var s: Array = board.play.hud.menu.spots.filter(func(o: Dictionary) -> bool: return o.id == id)
	if s.is_empty():
		print("no ", id)
	else:
		s[0].act.call()


func _take(name: String, wait := 0.0) -> void:
	board.play.orders.mouse = Vector2(root.size) * Vector2(0.5, 0.12)
	for i in 4:
		board.look_now()
		board.units.show_all(board.world, 1.0, board.reveal, 0.05)
		board.fx.show_all(board.world, 1.0, board.reveal, 0.05)
		board.play.hud.stale()
		board.play._process(0.05)
		await process_frame
	if wait > 0.0:
		await create_timer(wait).timeout
	RenderingServer.render_loop_enabled = true
	for i in 6:
		board.play._process(0.05)
		await process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	root.get_texture().get_image().save_png("%s_%s.png" % [out, name])
