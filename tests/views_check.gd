extends SceneTree
## godot --headless --path . -s tests/views_check.gd
## The views of the pixel units (docs/art-views.md): every clip is there and has a picture, and a unit shows the right one.

const Views := preload("res://view/pixel3d/views.gd")
const Atlas := preload("res://view/pixel3d/atlas.gd")
const FACES := {"side": 0, "back": 45, "up": 90, "front": -45, "down": -90}

var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	Atlas.open()
	Views.open()
	var wrong := []
	var frames := 0
	for k: String in Views.index:
		var mine: Dictionary = Views.index[k]
		var old: Dictionary = Atlas.info[k].anims
		var need := {}
		for c: String in old:
			need[c.get_slice("@", 0)] = true
		if not mine.has("side") or not mine.side.anims.has("death") or mine.side.anims.death[1] < 5 or mine.side.anims.death[1] > 8:
			wrong.append(k + " has no fall")
		for v: String in mine:
			var i: Dictionary = mine[v]
			if int(i.get("facing", 999)) != FACES.get(v, -1):
				wrong.append("%s %s faces %s" % [k, v, i.get("facing")])
			var img := Image.load_from_file("res://art/views/%s_%s.png" % [k, v])
			var many := 0
			for c: String in i.anims:
				many = maxi(many, int(i.anims[c][0] + i.anims[c][1]))
				if i.anims[c][1] < 1:
					wrong.append("%s %s %s is empty" % [k, v, c])
			if img == null or img.get_size() != Vector2i(int(i.cell) * many, int(i.cell)):
				wrong.append("%s %s: picture and index differ" % [k, v])
				continue
			for f in many:
				var part := img.get_region(Rect2i(f * int(i.cell), 0, int(i.cell), int(i.cell)))
				var box := part.get_used_rect()
				if box.size.x < 4 or box.size.y < 2 or box.position.x < 0:
					wrong.append("%s %s frame %d is empty" % [k, v, f])
			frames += many
			if v == "side":
				if i.get("whole", false):
					for c: String in ["idle", "walk", "wind", "hit", "work", "death"]:
						if not i.anims.has(c) and not i.anims.has(c + "@0"):
							wrong.append("%s side lacks %s" % [k, c])
				continue
			var turns: int = i.get("turns", [0]).size()
			if i.get("aims", [0]).size() != turns:
				wrong.append("%s %s: %d turns, %d aims" % [k, v, turns, i.aims.size()])
			for c: String in need:
				for t in turns:
					if not i.anims.has(c) and not i.anims.has("%s@%d" % [c, t]):
						wrong.append("%s %s lacks %s" % [k, v, c])
			if absf(img.get_region(Rect2i(0, 0, int(i.cell), int(i.cell))).get_used_rect().end.y - i.cell / 2.0 - i.foot) > 0.2 * i.cell:
				wrong.append("%s %s does not stand on its foot" % [k, v])
	ok(wrong.is_empty(), "%d kinds, %d frames %s" % [Views.index.size(), frames, wrong.slice(0, 8)])
	ok(Views.pick("citadel", -1.0) == "side", "who has no views shows his side")
	if Atlas.sheets.has("archer/back*1"):
		var seen := []
		for way in 8: # the sim's angles go down the screen
			seen.append(Views.pick("archer", way * TAU / 8.0))
		ok(seen == ["side", "front", "down", "front", "side", "back", "up", "back"], "an archer turns %s" % [seen])
		ok(Views.pick("archer", deg_to_rad(-25), "side") == "side" and Views.pick("archer", deg_to_rad(-20), "back") == "back", "nobody flickers at a border")
	else:
		print("      the atlas has no views yet: run tools/pixel3d/atlas.py")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
