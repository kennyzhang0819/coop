extends SceneTree
## godot --headless --path . -s tests/ground_check.gd
## What the HUD lies on, until the owner has chosen: every ground has every frame, the stroke is the usual one, and it changes in a running game.

const Settings := preload("res://view/settings.gd")
const Brush := preload("res://view/hud/brush.gd")
const MORE := ["a_face", "a_face_rim", "a_plate", "a_splash"] # which the stroke does without

var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	board.open("moor")
	board.set_process(false)
	var hud: CanvasLayer = board.play.hud
	ok(Settings.ground == "stroke" and Brush.skin == "", "the stroke, unless one chooses")
	var names: Array = Array(DirAccess.get_files_at("res://art/hud/frames")).map(func(f: String) -> String: return f.get_basename())
	var army: Array = board.play.select.army()
	var was: Rect2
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
	Settings.set_to("ground", "stroke")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
