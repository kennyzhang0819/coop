extends SceneTree
## godot --headless --path . -s tests/colour_check.gd
## The player's colour: gold unless chosen, seven to choose from, taken up at once by bodies, map and portraits; the ally never has the same.

const Settings := preload("res://view/settings.gd")
const Dyes := preload("res://view/dyes.gd")
const Units := preload("res://view/units3d.gd")
const Brush := preload("res://view/hud/brush.gd")

var bad := 0
var board: Node


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	board.open("moor")
	board.set_process(false)
	var w: RefCounted = board.world
	var hud: CanvasLayer = board.play.hud
	ok(Settings.colour == "gold" and Dyes.owner(0) == Color("e0a82e"), "gold, unless one chooses")
	ok(Settings.CHOICES.colour == Dyes.CHOICE.keys() and Dyes.CHOICE.size() == 7, "seven to choose from")
	ok(Dyes.CHOICE.values().all(func(c: Color) -> bool: return c.s < 0.2 or c.h < 0.52 or c.h > 0.88), "no blue, no violet")
	board.units.show_all(w, 1.0, true, 0.05)
	var mine: Array = w.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure)
	var foe: int = w.spawn("brute", 2, Vector2(60, 60)).id
	board.units.show_all(w, 1.0, true, 0.05)
	var was: Node3D = board.units.by_id[foe].n
	hud.menu.open(true)
	hud.menu.turn("settings")
	for name: String in ["teal", "crimson", "gold"]:
		await _frames()
		var s: Array = hud.menu.spots.filter(func(q: Dictionary) -> bool: return q.id == "colour_" + name)
		if s.is_empty():
			ok(false, "a swatch for " + name)
			continue
		s[0].act.call()
		board.units.show_all(w, 1.0, true, 0.05)
		var c: Color = Dyes.CHOICE[name]
		ok(Dyes.owner(0) == c and hud.colour_of_owner(0) == c and Brush.own == c, name + ": chosen on the page")
		ok(mine.all(func(u: RefCounted) -> bool: return _wears(u.id, Dyes.of(u.d.art, c))), "everybody wears it at once")
		ok(Dyes.owner(1) != c, "and the ally another")
	ok(board.units.by_id[foe].n == was, "the Blight is left alone")
	# portraits
	var bare: Array = []
	for k: String in w.Defs.UNITS:
		var d: Dictionary = w.Defs.UNITS[k]
		if d.race in ["humans", "beasts", "plants"] and not d.has("hero") and not d.has("bastion") and k != "puff" and not d.has("resource") and not d.has("ghost") and FileAccess.file_exists("res://art/hud/faces/%s.webp" % d.art) and Brush.tex("faces/dye/" + d.art) == null and not d.art in bare:
			bare.append(d.art)
	ok(bare.size() <= 6, "portraits have their cloth apart; without any: %s" % ", ".join(bare))
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func _wears(id: int, c: Color) -> bool:
	for m: MeshInstance3D in board.units.by_id[id].meshes:
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i)
			if mat is ShaderMaterial and mat.get_shader_parameter("owner") != null:
				var has: Variant = mat.get_shader_parameter("owner")
				var got := Color(has.x, has.y, has.z) if has is Vector3 else has as Color
				if not got.is_equal_approx(c):
					return false
	return true


func _frames() -> void:
	for i in 3:
		board.play._process(0.05)
		await process_frame
