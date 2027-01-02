extends SceneTree
## godot --headless --path . -s tests/hd_check.gd [-- <name> ...]: every unit of art3d/units_painted/ and art3d/units_hd/ loads from
## bytes with its clips, pictures and levels of detail, stands as docs/models.md asks and goes round without a jump.

const Hd := preload("res://view/hd.gd")
const FORMS := {"fort_wall": ["crack", "breach", "rise"], "fort_gate": ["crack", "breach", "open", "open1", "open2"], "fort_tower": ["crack", "breach", "attack", "attack_1", "attack_2"], "fort_keep": ["crack", "breach"], "bone_hedge": ["ruin", "rise"], "bone_hedge_2": ["ruin"], "bone_hedge_3": ["ruin"], "tooth_row": ["attack", "rise"], "moth_lamp": ["attack", "rise"], "grave_mortar": ["attack", "act0", "rise"], "pod": ["open"], "howitzer": ["set", "s_idle", "s_attack"], "skyhawk": ["set", "s_idle", "s_walk", "s_attack"], "bloomwood": [], "citadel": []}
const ODD := {"maggot": {"r": 0.26, "speed": 0.3}, "pod": {"r": 0.5, "speed": 0}, "hive_egg": {"b": 1}} # bodies of what is no unit: view/brood3d.gd
const OWN := ["hunger_it"] # wears its commander's two colours and not its owner's; its legs stand far out
const BIG := {"hulk": 25000, "bellbreaker": 25000, "tall_one": 25000, "gravekite": 25000, "swollen_one": 25000, "howler": 25000} # a boss may cost more
var bad := 0

func _init() -> void:
	var units: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/units.json"))
	var names := OS.get_cmdline_user_args()
	if names.is_empty():
		for dir: String in [Hd.PAINTED_DIR, Hd.DIR]:
			for f in DirAccess.get_files_at(dir):
				if f.ends_with(".glb"):
					_want(not f.get_basename() in names, f + " is painted and in HD too")
					names.append(f.get_basename())
	var arts := {}
	for k: String in units: # a commander's own kind borrows a body
		if units[k].has("from"):
			units[k] = units[units[k].from].merged({"art": units[k].from}).merged(units[k], true)
	for k: String in units:
		if not arts.has(units[k].get("art", k)) or k == units[k].get("art", k):
			arts[units[k].get("art", k)] = units[k]
			if units.get(units[k].get("like", ""), {}).get("air", false):
				units[k]["air"] = true
	for odd: String in ODD:
		arts[odd] = ODD[odd]
	for name in names:
		var art := name.trim_suffix("_2").trim_suffix("_3") # looks of one kind
		_want(Hd.has(name), name + ": no .json beside it")
		_want(arts.has(art), name + ": no such unit in data/units.json")
		var t0 := Time.get_ticks_msec()
		var model := Hd.make(name, Color.RED)
		_want(model != null, name + ": does not load")
		if model == null or not arts.has(art) or not Hd.has(name):
			continue
		_one(name, model, Hd.facts[name], arts[art])
		print("%s: %d triangles, loaded in %d ms" % [name, Hd.facts[name].tris, Time.get_ticks_msec() - t0])
		model.free()
	var index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art3d/units/index.json"))
	for art: String in arts: # one body each: painted, or what stands in for it
		_want(Hd.has(art) != index.has(art), art + (": a simple model beside the better one" if Hd.has(art) else ": no model at all"))
	print("%d units of %d baked, %d of them painted, %d wrong" % [names.size(), arts.size(), Array(names).filter(Hd._is_painted).size(), bad])
	quit(1 if bad else 0)

func _want(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		printerr("FAIL ", what)

func _one(name: String, model: Node3D, facts: Dictionary, kind: Dictionary) -> void:
	var house := kind.has("b")
	var meshes := model.find_children("*", "MeshInstance3D", true, false)
	_want(meshes.size() == 1, name + ": one mesh is one draw")
	var m: MeshInstance3D = meshes[0]
	_want(m.mesh.get_surface_count() == 1 and m.skin != null, name + ": one surface, on bones")
	var a: Array = m.mesh.surface_get_arrays(0)
	_want(a[Mesh.ARRAY_TEX_UV] != null and a[Mesh.ARRAY_TANGENT] != null, name + ": no uv or tangents")
	var tris: int = a[Mesh.ARRAY_INDEX].size() / 3
	_want(tris >= 1300 and tris <= (30000 if house else BIG.get(name, 20000)), "%s: %d triangles" % [name, tris])
	var far: Dictionary = bytes_to_var(FileAccess.get_file_as_bytes(Hd._dir(name) + name + ".lod").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)) # headless meshes keep none
	_want(far.lods.size() == (0 if Hd.facts[name].has("stays") else 2) and int(far.points) == a[Mesh.ARRAY_VERTEX].size(), name + ": not two levels of detail, or of another mesh")
	var box := m.mesh.get_aabb()
	_want(absf(box.position.y) < 0.05 or kind.get("air", false) or house, "%s: stands at %.3f" % [name, box.position.y])
	_want(absf(box.get_center().z) < 0.25, name + ": not in the middle")
	var long := maxf(box.size.x, box.size.z)
	var slim := minf(box.size.x, box.size.z)
	if house:
		if kind.has("drill"): # it may lean a little over its flat plot
			_want(long <= float(kind.b) + 0.1 and slim <= 1.6, "%s: %.2f by %.2f on an ore patch" % [name, long, slim])
		else:
			_want(long <= float(kind.b) + 0.05 and slim >= float(kind.get("bh", kind.b)) * 0.8, "%s: %.2f by %.2f on a plot of %d" % [name, long, slim, int(kind.b)])
	else:
		_want(long >= 1.6 * float(kind.r) and long <= 4.2 * float(kind.r), "%s: %.2f long for a radius of %.2f" % [name, long, kind.r])
		_want(slim >= 1.2 * float(kind.r) and slim <= (4.2 if kind.get("air", false) and BIG.has(name) else 3.8 if kind.has("hero") else 3.0) * float(kind.r), "%s: %.2f across for a radius of %.2f" % [name, slim, kind.r])
	var mat: ShaderMaterial = m.get_surface_override_material(0)
	var bytes := 0
	for p: String in ["skin", "bumps", "stuff"]:
		var t: Texture2D = mat.get_shader_parameter(p)
		_want(t != null, "%s: no picture %s" % [name, p])
		if t == null:
			return
		var i := t.get_image()
		_want(i.has_mipmaps() and i.is_compressed(), "%s: %s is not compressed or has no mipmaps" % [name, p])
		bytes += i.get_data().size()
	_want(bytes < (13 if house or BIG.has(name) else 4.5) * 1048576, "%s: %.1f MB of pictures" % [name, bytes / 1048576.0])
	var skin: Image = mat.get_shader_parameter("skin").get_image()
	skin.decompress()
	var team := 0
	for i in 4096:
		team += int(skin.get_pixel((i % 64) * skin.get_width() / 64 + 4, (i / 64) * skin.get_height() / 64 + 4).a > 0.6)
	if name.begins_with("bone_hedge") or Hd.facts[name].has("stays"): # walls of many: the colour hangs on some of them
		pass
	elif kind.has("hero") and name != "pack_alpha": # heroes have colours of their own
		pass
	elif kind.get("src", "-") == "" and not kind.get("race", "") in ["blight", "humans"]: # guards of the camps are nobody's
		_want(team == 0, name + ": wears an owner's colour and has none")
	else:
		_want(team > 40, name + ": nothing in the owner's colour")
	var p: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
	var clips: Array = ["idle", "death"] if house else ["idle", "walk", "attack", "death"]
	if kind.get("speed", 1.0) == 0: # a gun that stands
		clips.erase("walk")
	if not house and not kind.has("w"): # a healer, a carrier
		clips.erase("attack")
	clips = clips + FORMS.get(name, []) + (["work"] if kind.get("worker", false) else [])
	for c: String in clips + facts.clips.keys():
		_want(p.has_animation(c) and facts.clips.has(c), "%s: no clip %s" % [name, c])
		if not p.has_animation(c) or not facts.clips.has(c):
			continue
		var clip := p.get_animation(c)
		_want(absf(clip.length - float(facts.clips[c].seconds)) < 0.04, "%s: %s is %.2f s long" % [name, c, clip.length])
		if c.contains("attack"):
			_want(facts.clips[c].has("hit"), "%s: %s does not say when it hits" % [name, c])
		var fades: Array = facts.clips[c].get("fades", [0.0, 0.1])
		_want(fades.size() == 2 and fades[0] < fades[1] and fades[1] <= clip.length + 1.5, "%s: %s fades from %s" % [name, c, fades])
		if facts.clips[c].loop:
			for t in clip.get_track_count():
				var last := clip.track_get_key_count(t) - 1
				if last < 1:
					continue
				var x: Variant = clip.track_get_key_value(t, 0)
				var y: Variant = clip.track_get_key_value(t, last)
				_want(x.distance_to(y) < 0.02 if x is Vector3 else x.angle_to(y) < 0.05, "%s: %s jumps at %s" % [name, c, clip.track_get_path(t)])
	if kind.get("air", false):
		_want(facts.has("down") and float(facts.down) < float(facts.clips.death.seconds), name + ": does not say when it meets the ground in its death (`down`)")
	if kind.has("w"):
		_want(model.find_children("*", "Skeleton3D", true, false)[0].find_bone("tip") >= 0, name + ": no tip to shoot from")
