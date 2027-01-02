extends SceneTree
## A sketch of a commander as he would stand on the prepare page, in its light: xvfb-run -a -s "-screen 0 1600x900x24" godot --path .
## -s tools/sketch_shot.gd -- pack=0 from=<folder> who=<art> out=<png> [yaw=20] [at=0: moment of the idle, 0 to 1] [mid=2.4] [tall=4: cells seen]
## [size=800,900] [up=4: degrees the eye stands above him]. See-through ground; the page's darkness is laid under it afterwards.

const People := preload("res://view/people3d.gd")


func _init() -> void:
	var said := {"from": "", "who": "", "out": "/tmp/sketch.png", "yaw": "20", "at": "0", "mid": "2.4", "tall": "4", "size": "800,900", "up": "4"}
	for a in OS.get_cmdline_user_args():
		if said.has(a.get_slice("=", 0)):
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
	var p := People.new()
	p.folder = said.from.trim_suffix("/") + "/"
	p.size = Vector2i(int(said.size.get_slice(",", 0)), int(said.size.get_slice(",", 1))) * 2
	p.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	p.yaw = float(said.yaw)
	root.add_child(p)
	p.look([float(said.mid), float(said.tall)])
	if not p.show_one(said.who, Color.WHITE):
		printerr("FAIL no ", said.who)
		quit(1)
		return
	p.play.play("idle")
	p.play.seek(float(said.at) * p.play.get_animation("idle").length * 0.999, true)
	p.play.pause()
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	p.get_texture().get_image().save_png(said.out)
	quit()
