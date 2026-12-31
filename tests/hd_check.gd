extends SceneTree
## godot --headless --path . -s tests/hd_check.gd: every unit of art3d/units_hd loads from bytes with its clips and
## pictures, stands as docs/models.md asks and goes round without a jump.

const Hd := preload("res://view/hd.gd")
const CLIPS := {"archer": ["idle", "walk", "attack", "death", "death2"], "howitzer": ["idle", "walk", "attack", "death", "death2", "set", "s_idle", "s_attack"],
	"wolf": ["idle", "walk", "attack", "death", "death2"]}
const MOST := {"archer": 10000, "howitzer": 20000, "wolf": 11500}
var bad := 0

func _init() -> void:
	var units: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/units.json"))
	for name: String in CLIPS:
		_want(Hd.has(name), name + ": not in index.json")
		var t0 := Time.get_ticks_msec()
		var model := Hd.make(name, Color.RED)
		_want(model != null, name + ": does not load")
		if model == null:
			continue
		print("%s: loaded in %d ms" % [name, Time.get_ticks_msec() - t0])
		_one(name, model, Hd.facts[name], units[name])
		model.free()
	print("hd: %d wrong" % bad)
	quit(1 if bad else 0)

func _want(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		printerr("FAIL ", what)

func _one(name: String, model: Node3D, facts: Dictionary, kind: Dictionary) -> void:
	var meshes := model.find_children("*", "MeshInstance3D", true, false)
	_want(meshes.size() == 1, name + ": one mesh is one draw")
	var m: MeshInstance3D = meshes[0]
	_want(m.mesh.get_surface_count() == 1 and m.skin != null, name + ": one surface, on bones")
	var a: Array = m.mesh.surface_get_arrays(0)
	_want(a[Mesh.ARRAY_TEX_UV] != null and a[Mesh.ARRAY_TANGENT] != null, name + ": no uv or tangents")
	var tris: int = a[Mesh.ARRAY_INDEX].size() / 3
	_want(tris >= 5000 and tris <= MOST[name], "%s: %d triangles" % [name, tris])
	var box := m.mesh.get_aabb()
	_want(absf(box.position.y) < 0.03, "%s: stands at %.3f" % [name, box.position.y])
	_want(absf(box.get_center().z) < 0.1, name + ": not in the middle")
	_want(maxf(box.size.x, box.size.z) <= 4.0 * float(kind.r), name + ": too long")
	_want(minf(box.size.x, box.size.z) <= 2.7 * float(kind.r), name + ": too wide")
	var mat: ShaderMaterial = m.get_surface_override_material(0)
	for p: String in ["skin", "bumps", "stuff"]:
		var t: Texture2D = mat.get_shader_parameter(p)
		_want(t != null and t.get_width() == 1024 and t.get_image().has_mipmaps(), "%s: picture %s" % [name, p])
	var skin: Image = mat.get_shader_parameter("skin").get_image()
	var stuff: Image = mat.get_shader_parameter("stuff").get_image()
	var team := 0
	var light := 0
	for i in 4096:
		var x := (i % 64) * 16 + 8
		var y := (i / 64) * 16 + 8
		team += int(skin.get_pixel(x, y).a > 0.7)
		light += int(stuff.get_pixel(x, y).a > 0.5)
	_want(team > 80, name + ": nothing in the owner's colour")
	_want(light > 20, name + ": nothing shines")
	var p: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
	for c: String in CLIPS[name]:
		_want(p.has_animation(c) and facts.clips.has(c), "%s: no clip %s" % [name, c])
		if not p.has_animation(c):
			continue
		var clip := p.get_animation(c)
		_want(absf(clip.length - float(facts.clips[c].seconds)) < 0.04, "%s: %s is %.2f s long" % [name, c, clip.length])
		if facts.clips[c].loop:
			for t in clip.get_track_count():
				var path := str(clip.track_get_path(t))
				var last := clip.track_get_key_count(t) - 1
				if last < 1:
					continue
				var x: Variant = clip.track_get_key_value(t, 0)
				var y: Variant = clip.track_get_key_value(t, last)
				_want(x.distance_to(y) < 0.02 if x is Vector3 else x.angle_to(y) < 0.05, "%s: %s jumps at %s" % [name, c, path])
	var bones: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	_want(bones.find_bone("tip") >= 0, name + ": no tip to shoot from")
