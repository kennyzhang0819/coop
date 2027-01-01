extends SceneTree
## godot --headless --path . -s tests/ground_check.gd
## What the HUD lies on: every ground has every frame, glass is the usual one, and it changes in a running game.

const Settings := preload("res://view/settings.gd")
const Brush := preload("res://view/hud/brush.gd")
const MORE := ["a_face", "a_face_rim", "a_plate", "a_splash"] # which the stroke does without

var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	board.open("moor")
	board.set_process(false)
	var hud: CanvasLayer = board.play.hud
	ok(Settings.ground == "glass" and Brush.skin == "b", "glass, unless one chooses")
	var names: Array = Array(DirAccess.get_files_at("res://art/hud/frames")).map(func(f: String) -> String: return f.get_basename())
	var army: Array = [] # a start has none
	for i in 8:
		army.append(board.world.spawn("archer", 0, board.world.near_free(board.play.select.halls()[0].pos + Vector2(8, i - 4))).id)
	board.world.step()
	var was: Rect2
	# who kept the stroke before gets the glass once, and then keeps what he takes
	var c := ConfigFile.new()
	c.set_value("play", "ground", "stroke")
	c.save("user://ground_check.cfg")
	Settings.file = "user://ground_check.cfg"
	Settings._keeps = true
	Settings.load_all()
	ok(Settings.ground == "glass", "a stroke kept from before gives way")
	Settings.set_to("ground", "oak")
	Settings._take("ground", "glass")
	Settings.load_all()
	ok(Settings.ground == "oak", "what one takes now is kept")
	Settings._keeps = false
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://ground_check.cfg"))
	for g: String in Settings.CHOICES.ground:
		hud.menu.open(true)
		hud.menu._change("ground", g)
		hud.menu.open(false)
		var gone: Array = (names + (MORE if g != "stroke" else [])).filter(func(n: String) -> bool: return Brush.ground(n) == null)
		for who: Array in [[army[0]], army]:
			board.play.select.put(who)
			for i in 3:
				board.play._process(0.05)
				await process_frame
		if g == "stroke":
			was = hud._said
		ok(gone.is_empty() and hud._said == was, "%s: every frame is there, and everything lies where it lay %s" % [g, ", ".join(gone)])
	Settings.set_to("ground", "glass")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
