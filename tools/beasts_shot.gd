extends SceneTree
## godot --path . -s tools/beasts_shot.gd -- pack=0 <out.png> <unit> [count] [distance] [clip,...] [old]
## A pack of one HD unit on the HD map beside HD archers, as the game sees it. pack=0 without a graphics card. "old" takes today's models.

const Hd := preload("res://view/hd.gd")
const Old := preload("res://tools/models_shot.gd")
const OWNERS := [Color("d8343a"), Color("2f7ff0")]

func _init() -> void:
	var args := Array(OS.get_cmdline_user_args()).filter(func(a: String) -> bool: return a != "pack=0" and a != "old")
	var old := "old" in OS.get_cmdline_user_args()
	var name: String = args[1]
	var count := int(args[2]) if args.size() > 2 else 10
	var far := float(args[3]) if args.size() > 3 else 34.0
	var clips: PackedStringArray = String(args[4]).split(",") if args.size() > 4 else PackedStringArray(["walk", "walk", "idle", "walk", "attack"])
	var scene: Node = load("res://scenes/art_map.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	for c in scene.find_children("*", "Node3D", true, false): # the crowd it comes with
		if c.has_method("_dress"):
			c.visible = false
	Hd.has(name)
	var gap: float = maxf(Hd.facts[name].wide * 0.92, 1.0)
	var mid := Vector2(22, 18.5)
	for i in count:
		var row := i / 5
		_put(scene, name, mid + Vector2((i % 5 - 2.0 + 0.35 * (row % 2)) * gap, row * gap * 0.85 - 0.6) + Vector2(sin(i * 7.1), cos(i * 3.3)) * 0.14 * gap, -0.35 + sin(i * 2.9) * 0.35, clips[i % clips.size()], fmod(i * 0.37, 1.0), OWNERS[0], old)
	for i in 4:
		_put(scene, "archer", mid + Vector2((i - 1.5) * 1.3, -2.1 - gap * 0.5), 0.6 - i * 0.5, "idle", i * 0.2, OWNERS[1], old)
	var cam: Camera3D = scene.cam
	cam.set_process(false)
	cam.dist = far
	cam.look_at_place(mid)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()

func _put(scene: Node, name: String, p: Vector2, turn: float, clip: String, t: float, owner: Color, old: bool) -> void:
	Hd.has(name)
	var m := Old.load_model(name) if old else Hd.make(name, owner, 0.86)
	scene.add_child(m)
	if old:
		Old.paint(m, owner)
	m.position = Vector3(p.x, scene.ground.height_at(p) + (2.6 if Hd.facts[name].get("air", false) else 0.0), p.y)
	m.rotation.y = -turn
	var a: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	a.play(clip)
	a.seek(t * a.get_animation(clip).length, true)
	a.pause()
