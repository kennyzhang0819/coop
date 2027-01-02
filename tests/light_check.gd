extends SceneTree
## godot --headless --path . -s tests/light_check.gd
## The light of the day on the painted lands (tools/hd_map/painted/light.py): there for each, without spots or rims, and nowhere twice.

const DIR := "res://art3d/hd/"
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	for name: String in ["moor", "foundry", "mesa"]:
		var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/land/painted/%s.json" % name))
		for which: String in ["c2", "c1", "a"]:
			var i := Image.new()
			ok(i.load_webp_from_buffer(FileAccess.get_file_as_bytes(DIR + plan.ground + "light/%s.webp" % which)) == OK and i.get_size() == Vector2i(256, 256), "%s has the light %s" % [name, which])
			var steep := 0.0 # from a cell to the next, of a whole
			for y in 255:
				for x in 255:
					var c := i.get_pixel(x, y)
					for d: Color in [i.get_pixel(x + 1, y), i.get_pixel(x, y + 1)]:
						steep = maxf(steep, absf(c.get_luminance() - d.get_luminance()) * 2.0)
			ok(steep < 0.06, "  no rim in it: at most %.3f from a cell to the next" % steep)
		var here := DirAccess.get_files_at(DIR + plan.ground)
		ok("shade.webp" in here and not "day.webp" in here and not "light.webp" in here, "  the ground itself holds only shade")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
