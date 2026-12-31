extends SceneTree
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . -s tools/blight_shot.gd -- <out.png>[:<distance>] horde=brute:6,basic:30 [old=1] [clip=walk|attack|idle] [at=21,29] [plain=1]
## The Blight coming over the HD map toward three HD Archers and a Howitzer, at the game's camera. old=1 stands today's models in the same places.

const Hd := preload("res://view/hd.gd")
const Old := preload("res://tools/models_shot.gd")
const RED := Color("d8343a")
const BLUE := Color("2f7ff0")
var rounds := 0

func _init() -> void:
	var out := "blight.png"
	var far := 34.0
	var horde: Array = []
	var clip := "walk"
	var old := false
	var at := Vector2(21, 29)
	for a in OS.get_cmdline_user_args():
		var v := a.get_slice("=", 1)
		if ".png" in a or ".jpg" in a:
			out = a.get_slice(":", 0)
			if ":" in a:
				far = float(a.get_slice(":", 1))
		elif a.begins_with("horde="):
			for q in v.split(","):
				for i in int(q.get_slice(":", 1)):
					horde.append(q.get_slice(":", 0))
		elif a.begins_with("clip="):
			clip = v
		elif a.begins_with("at="):
			at = Vector2(float(v.get_slice(",", 0)), float(v.get_slice(",", 1)))
		old = old or a == "old=1"
	var scene: Node = load("res://scenes/art_map.tscn").instantiate()
	RenderingServer.render_loop_enabled = false # nothing is worth drawing until all stands; needs --fixed-fps only if a clip is to play on
	root.add_child(scene)
	await process_frame
	for n: Node in scene.stage.get_children(): # the map's own crowd
		if n.get_script() == scene.Units:
			n.free()
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	Hd.has("archer")
	var taken: Array = []
	for i in horde.size():
		var art: String = horde[i]
		var r: float = {"brute": 0.95, "hulk": 1.8, "runner": 0.55}.get(art, 0.42)
		var p := Vector2.ZERO
		for go in 400: # the nearest free place behind the front
			p = at + Vector2(2.0 - go * 0.03 - rng.randf() * 3.0, rng.randf_range(-4.2, 4.2))
			if taken.all(func(t: Vector3) -> bool: return Vector2(t.x, t.y).distance_to(p) > t.z + r):
				break
		taken.append(Vector3(p.x, p.y, r))
		_put(scene, art, p, rng.randf_range(-0.25, 0.25), RED, old, clip, rng.randf())
	for q: Array in [["archer", 5.0, -2.2, PI], ["archer", 5.6, 0.2, PI], ["archer", 5.0, 1.6, PI], ["howitzer", 8.0, -0.6, PI]]:
		_put(scene, q[0], at + Vector2(q[1], q[2]), q[3], BLUE, false, "attack" if q[0] == "archer" else "idle", rng.randf() * 0.3)
	var cam: Camera3D = scene.cam
	cam.set_process(false)
	cam.dist = far
	cam.look_at_place(at + Vector2(1.5, 0))
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var im := root.get_texture().get_image()
	if out.ends_with(".jpg"):
		im.save_jpg(out, 0.9)
	else:
		im.save_png(out)
	quit()

func _put(scene: Node, art: String, p: Vector2, turn: float, color: Color, old: bool, clip: String, t: float) -> void:
	var m: Node3D
	if old or not Hd.has(art):
		m = Old.load_model(art)
		Old.paint(m, color)
	else:
		m = Hd.make(Hd.pick(art, rounds), color, scene.look.get("units", 0.86))
		rounds += 1
	m.position = Vector3(p.x, scene.ground.height_at(p), p.y)
	m.rotation.y = -turn
	scene.add_child(m)
	var play: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	play.play(clip)
	play.seek(t * play.get_animation(clip).length, true)
	play.pause()
