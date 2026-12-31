extends SceneTree
## godot --headless --path . -s tests/models_check.gd: every art3d/units/*.glb loads from bytes and keeps the contract
## of docs/models.md.

const Shot := preload("res://tools/models_shot.gd")
const DIR := "res://art3d/units/"
const MORE := {"mechanic": ["work"], "root_mole": ["work"], "pod": ["open"], "orc_warlord": ["cast"], "last_bell": ["ring"],
	"ore_beetle": ["work"], "hive_egg": ["hatch"]}
const ODD := {"pod": {"r": 0.5, "rooted": true}, "pollen_drone": {"r": 0.25, "air": true, "w": []}, "maggot": {"r": 0.26}} # models of what is no unit
const BEASTS := ["wolf", "quillback", "rhino", "great_den", "ore_beetle", "blowfly", "puffer", "snapper", "toad", "croc", "nurse", "sporecap", "nest", "locust",
	"bat", "blightwing", "moth", "mothling", "mosquito", "gazer", "changeling", "sporeling", "pack_alpha", "maggot", "hive_egg",
	"bile_pump", "brood_pit", "bone_altar", "puffer_pit", "warren", "kennel", "milk_den", "flue", "tunnel_worm", "whip_worm", "drill_nest"]
const LOOPS := ["idle", "walk", "s_idle", "s_walk", "work"]
var bad := 0

func _init() -> void:
	var units: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/units.json"))
	var index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "index.json"))
	var seen := 0
	for file in DirAccess.get_files_at(DIR):
		if file.ends_with(".glb"):
			seen += 1
			_one(file.get_basename(), units, index)
	for name: String in BEASTS:
		_want(index.has(name), name + ": no model")
	_want(seen > 0 and seen == index.size(), "index.json has %d models, the folder %d" % [index.size(), seen])
	print("models: %d checked, %d wrong" % [seen, bad])
	quit(1 if bad else 0)

func _want(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		printerr("FAIL ", what)

func _find(units: Dictionary, art: String) -> Dictionary:
	if units.has(art) and typeof(units[art]) == TYPE_DICTIONARY:
		return units[art]
	for id: String in units:
		if typeof(units[id]) == TYPE_DICTIONARY and units[id].get("art", "") == art:
			return units[id]
	return ODD.get(art, {})

## What a kind and its other form have to be able to do.
func _clips(units: Dictionary, name: String, kind: Dictionary) -> Array[String]:
	var out: Array[String] = ["idle", "death"]
	if not kind.has("b") and not kind.get("rooted", false):
		out.append("walk")
	if kind.has("w"):
		out.append("attack")
	for id: String in units:
		var k: Variant = units[id]
		if k is Dictionary and k.get("art", "") == name and k.get("pre", "") == "s_":
			out += ["set", "s_idle"] as Array[String]
			if k.has("w"):
				out.append("s_attack")
			if k.has("speed") and not k.get("rooted", false):
				out.append("s_walk")
	for c: String in MORE.get(name, []):
		out.append(c)
	return out

func _one(name: String, units: Dictionary, index: Dictionary) -> void:
	var kind := _find(units, name)
	_want(not kind.is_empty(), name + ": no such unit in data/units.json")
	var model := Shot.load_model(name)
	_want(model != null, name + ": does not load")
	if model == null or kind.is_empty() or not index.has(name):
		_want(index.has(name), name + ": not in index.json")
		return
	var hall: bool = kind.has("b")
	var players := model.find_children("*", "AnimationPlayer", true, false)
	_want(players.size() == 1, name + ": has no clips")
	if players.size() == 1:
		var p: AnimationPlayer = players[0]
		var clips := _clips(units, name, kind)
		for c: String in clips:
			_want(p.has_animation(c), "%s: no clip %s" % [name, c])
		for c: String in index[name].clips:
			if not p.has_animation(c):
				_want(false, "%s: index.json names a clip %s" % [name, c])
				continue
			var a := p.get_animation(c)
			_want(absf(a.length - float(index[name].clips[c].seconds)) < 0.06, "%s: %s is %.2f s long" % [name, c, a.length])
			_want(a.get_track_count() > 0, "%s: %s moves nothing" % [name, c])
			if c in LOOPS:
				_want(_closes(a), "%s: %s jumps where it starts again" % [name, c])

	var box := AABB()
	var first := true
	var tris := 0
	var mats := {}
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		_want(m.skin != null, name + ": a mesh without bones")
		for i in m.mesh.get_surface_count():
			var got: Array = m.mesh.surface_get_arrays(i)
			var points: PackedVector3Array = got[Mesh.ARRAY_VERTEX]
			_want(got[Mesh.ARRAY_COLOR] != null, name + ": no colours")
			for v in points:
				box = AABB(v, Vector3.ZERO) if first else box.expand(v)
				first = false
			tris += (got[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
			mats[m.mesh.surface_get_material(i).resource_name] = true
	_want(mats.has("team"), name + ": nothing in the team's colour")
	_want(mats.size() <= 3, name + ": more than three materials")
	_want(tris <= (12000 if hall else 6000) and tris >= 700, "%s: %d triangles" % [name, tris])
	_want(absf(box.position.y) < 0.05 or (kind.has("rail") and box.position.y > 0.2 and box.position.y < 0.35) or (kind.get("air", false) and box.position.y > 0 and box.position.y < 0.3) or (hall and box.position.y > -0.4 and box.position.y <= 0),
			"%s: stands at %.2f" % [name, box.position.y])
	var wide := maxf(box.size.x, box.size.z)
	var slim := minf(box.size.x, box.size.z)
	if hall:
		var b: float = kind.b
		_want(wide <= b + 0.05 and slim >= b * 0.85, "%s: %.2f by %.2f on a plot of %d" % [name, wide, slim, int(b)])
	else:
		var r: float = kind.r
		_want(wide >= 1.6 * r and wide <= 4.3 * r, "%s: %.2f long for a radius of %.2f" % [name, wide, r])
		# Bows and wings reach over the body.
		_want(slim >= 1.2 * r and slim <= 3.7 * r, "%s: %.2f across for a radius of %.2f" % [name, slim, r])
	_want(absf(box.get_center().z) < 0.25, name + ": not in the middle")
	model.free()

func _closes(a: Animation) -> bool:
	for t in a.get_track_count():
		var last := a.track_get_key_count(t) - 1
		if last < 1:
			continue
		var x: Variant = a.track_get_key_value(t, 0)
		var y: Variant = a.track_get_key_value(t, last)
		if x is Vector3 and x.distance_to(y) > 0.02 and not str(a.track_get_path(t)).contains("low") and not str(a.track_get_path(t)).contains("high"):
			return false
		if x is Quaternion and x.angle_to(y) > 0.05 and not (str(a.track_get_path(t)).contains("nose") or str(a.track_get_path(t)).contains("tail") or str(a.track_get_path(t)).contains("crystal") or str(a.track_get_path(t)).contains("swirl")):
			return false
	return true
