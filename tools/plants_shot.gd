extends SceneTree
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/plants_shot.gd -- pack=0 <out.jpg> <unit,unit,...> [<distance>] [<x>,<y>] [old]
## The Plants on the detailed test map as in a game: each unit three times in its clips, archers beside them, seen from the game's camera
## (34, the default) or nearer (several with / between: 34/12). old shows the models of the game today in their place.

const Hd := preload("res://view/hd.gd")
const Old := preload("res://tools/models_shot.gd")
const OWNERS := [Color("2f7ff0"), Color("d8343a"), Color("8a4fe0")]
const CLIPS := [["idle", 0.1], ["walk", 0.2], ["attack", 0.27], ["idle", 0.6]]

func _init() -> void:
	var args := Array(OS.get_cmdline_user_args()).filter(func(a: String) -> bool: return a != "pack=0")
	var old := "old" in args
	args.erase("old")
	var map: Node = load("res://scenes/art_map.tscn").instantiate()
	root.add_child(map)
	await process_frame
	for c in map.stage.get_children():
		if c.get_script() == map.Units:
			c.visible = false
	var at := Vector2(29, 29)
	if args.size() > 3:
		at = Vector2(float(args[3].get_slice(",", 0)), float(args[3].get_slice(",", 1)))
	var row := 0
	var down := -3.2
	for name: String in args[1].split(","):
		var kind := name.get_slice(":", 0)
		var count := int(name.get_slice(":", 1)) if ":" in name else 4
		var wide: float = Hd.facts[kind].wide if Hd.has(kind) else 2.0
		down += maxf(wide * 0.45, 0.8)
		for i in count:
			var m: Node3D = Old.load_model(kind) if old else Hd.make(kind, OWNERS[(row / 2) % 3], map.look.get("units", 0.86))
			if old:
				Old.paint(m, OWNERS[(row / 2) % 3])
			var p := at + Vector2((i - (count - 1) / 2.0) * maxf(wide * 1.05, 1.3) + 0.4 * (row % 2), down)
			m.position = Vector3(p.x, map.ground.height_at(p) + (3.0 if Hd.has(kind) and Hd.facts[kind].get("air", false) else 0.0), p.y)
			m.rotation.y = deg_to_rad([-50, 10, -20, 215][(i + row) % 4])
			if Hd.has(kind) and not Hd.facts[kind].clips.has("walk"):
				m.rotation.y = 0.0 # halls do not turn
			root.add_child(m)
			var player: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
			var c: Array = CLIPS[(i + row) % 4]
			if player.has_animation(c[0]):
				player.play(c[0])
				player.seek(c[1] * player.get_animation(c[0]).length, true)
				player.pause()
		down += maxf(wide * 0.45, 0.8)
		row += 1
	map.cam.set_process(false)
	var shots: PackedStringArray = args[2].split("/") if args.size() > 2 else PackedStringArray(["34"])
	for i in shots.size():
		map.cam.dist = float(shots[i])
		map.cam.look_at_place(at)
		for k in 2:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(args[0].replace(".jpg", "%s.jpg" % ("" if i == 0 else "_%d" % i)), 0.9)
	quit()
