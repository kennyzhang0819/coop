extends SceneTree
## godot --headless --path . -s tests/people_check.gd: every commander of art3d/people/ stands up with his clips, goes round without a
## jump, and has his pictures with the cloth apart. His copy of the light finds what it includes.

const People := preload("res://view/people3d.gd")
const DIR := "res://art3d/people/"
const PICTURES := {"": Vector2i(1100, 1400), "_round": Vector2i(256, 256), "_small": Vector2i(128, 128)}
var bad := 0


func _init() -> void:
	var seen := 0
	for f in DirAccess.get_files_at(DIR):
		if f.ends_with(".glb"):
			seen += 1
			await _one(f.get_basename())
	_want(seen > 0, "nobody in " + DIR)
	print("%d commanders, %d wrong" % [seen, bad])
	quit(1 if bad else 0)


func _want(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		printerr("FAIL ", what)


func _one(name: String) -> void:
	var p := People.new()
	root.add_child(p)
	_want(p.show_one(name, Color("e0a82e")), name + " stands up")
	if p.body == null:
		return
	for c: String in ["idle", "chosen"]:
		_want(p.play.has_animation(c), "%s: no clip %s" % [name, c])
	var idle: Animation = p.play.get_animation("idle")
	for t in idle.get_track_count():
		var n := idle.track_get_key_count(t)
		if n > 1:
			var x: Variant = idle.track_get_key_value(t, 0)
			var y: Variant = idle.track_get_key_value(t, n - 1)
			_want(x.distance_to(y) < 0.02 if x is Vector3 else x.angle_to(y) < 0.05, "%s: idle jumps at %s" % [name, idle.track_get_path(t)])
	for s: Shader in [p._paint.shader, p._paint.next_pass.shader]: # the checks compile no shader, so this is how they see one that cannot be
		for l: String in s.code.split("\n"):
			if l.begins_with("#include"):
				var path := l.get_slice("\"", 1)
				_want(path.begins_with("res://") and FileAccess.file_exists(path), "%s: a shader asks for %s, and he would stand there grey" % [name, path])
	p.chosen()
	_want(p.play.current_animation == "chosen", name + " answers when he is chosen")
	p.play.advance(3.0)
	await process_frame
	_want(p.play.current_animation == "idle", name + " goes on breathing afterwards")
	p.dye(Color.RED)
	var box: AABB = (p.body.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh.get_aabb()
	var wide: float = p.seen.window[1] * 1.2 if p.seen.has("window") else 2.0 # the right part of a window of 16:9
	_want(box.end.y > 1.95 and box.end.y < 2.35 and box.size.z < wide, "%s: does not fit the frame, %s" % [name, box])
	if p.seen.has("lamps"):
		_want(p._ember >= 0 and p._lamps.size() == p.seen.lamps.size(), name + " burns")
	for s: Shader in People._shaders.values(): # without a card nobody says that it does not compile
		for line in s.code.split("\n"):
			_want(not line.begins_with("#include") or line.contains("res://"), "%s: a light that is not found: %s" % [name, line])
	for k: String in PICTURES:
		for d: String in ["", "dye/"]:
			var path := "res://art/hud/people/%s%s%s.webp" % [d, name, k]
			var i := Image.new()
			_want(FileAccess.file_exists(path) and i.load_webp_from_buffer(FileAccess.get_file_as_bytes(path)) == OK and i.get_size() == PICTURES[k], path + " is missing or of another size")
	p.queue_free()
