extends RefCounted
## Loads the baked units from their bytes, <name>.glb, .json, .lod and three pictures: the painted one of art3d/units_painted/, else the
## HD one of art3d/units_hd/ that stands in for it.

const SHADER := preload("res://view/shaders3d/unit_hd.gdshader")
const PAINTED := preload("res://view/shaders3d/unit_painted.gdshader")
const INK := preload("res://view/shaders3d/unit_ink.gdshader")

static var DIR := "res://art3d/units_hd/" # tools look elsewhere
static var PAINTED_DIR := "res://art3d/units_painted/"
static var drafts := "" # a folder of painted ones that go before these: tools/act_shot.gd
static var facts := {} # name -> what its .json says
static var _models := {}
static var _looks := {} # name -> [names]
static var _maps := {}
static var _thin := {}
const HOLE := """	if (hole.w > 0.0 && !IN_SHADOW_PASS) {
		vec3 he = (VIEW_MATRIX * vec4(hole.xyz, 1.0)).xyz;
		float off = length(VERTEX.xy / VERTEX.z - he.xy / he.z) * -he.z;
		vec2 q = floor(mod(FRAGCOORD.xy, 4.0)), a = mod(q, 2.0), b = floor(q * 0.5);
		float dot_at = (4.0 * mod(2.0 * a.x + 3.0 * a.y, 4.0) + mod(2.0 * b.x + 3.0 * b.y, 4.0) + 0.5) / 16.0;
		if (VERTEX.z > he.z + 0.6 && dot_at < hole.w * (1.0 - smoothstep(1.8, 3.6, off))) {
			discard;
		}
	}
"""
static var _paints := {}


static func has(name: String) -> bool:
	if not facts.has(name):
		var path := _dir(name) + name + ".json"
		facts[name] = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else {}
	return not facts[name].is_empty()


static func _is_painted(name: String) -> bool:
	return _is_draft(name) or FileAccess.file_exists(PAINTED_DIR + name + ".json")


static func _is_draft(name: String) -> bool:
	return drafts != "" and FileAccess.file_exists(drafts + name + ".json")


static func _dir(name: String) -> String:
	return drafts if _is_draft(name) else PAINTED_DIR if _is_painted(name) else DIR


## A new one, in its owner's colour.
static func make(name: String, owner: Color, tone := 1.0) -> Node3D:
	if not _models.has(name):
		_models[name] = load_plain(name)
		if _models[name] != null:
			_steps(_models[name])
			_stance(_models[name])
			_lods(name, _models[name])
	if _models[name] == null:
		return null
	var node: Node3D = _models[name].duplicate()
	var mat := paint(name, owner, tone)
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		m.set_surface_override_material(0, mat) # not material_override: that is what cloaks and stasis put over it
	return node


## Some come in several looks: <name>, <name>_2, <name>_3. Which one the n-th of them has.
static func pick(name: String, n: int) -> String:
	if not _looks.has(name):
		_looks[name] = [name, name + "_2", name + "_3"].filter(func(n: String) -> bool: return has(n) and _is_painted(n) == _is_painted(name))
	return _looks[name][n % _looks[name].size()]


## As it is in its file, without levels of detail and paint.
static func load_plain(name: String) -> Node3D:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_buffer(FileAccess.get_file_as_bytes(_dir(name) + name + ".glb"), "", state) != OK:
		return null
	return doc.generate_scene(state)


## The coarser meshes share the points of the full one; Godot takes them by itself once a pixel is large enough.
static func _lods(name: String, model: Node3D) -> void:
	if not FileAccess.file_exists(_dir(name) + name + ".lod"):
		return
	var d: Dictionary = bytes_to_var(FileAccess.get_file_as_bytes(_dir(name) + name + ".lod").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP))
	var m: MeshInstance3D = model.find_children("*", "MeshInstance3D", true, false)[0]
	var old: ArrayMesh = m.mesh
	var arrays := old.surface_get_arrays(0)
	if arrays[Mesh.ARRAY_VERTEX].size() != int(d.points):
		push_warning(name + ": .lod belongs to another mesh")
		return
	if _is_painted(name):
		_outward(arrays)
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], d.lods, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT if _is_painted(name) else 0)
	mesh.surface_set_material(0, old.surface_get_material(0))
	m.mesh = mesh


## Which way the ink line stands off, the same for all points of a place, or it would gape at hard edges. Told in the frame of
## normal and tangent, which bones turn.
static func _outward(arrays: Array) -> void:
	var at: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var out := {}
	for t in range(0, index.size(), 3):
		var a := at[index[t]]
		var b := at[index[t + 1]]
		var c := at[index[t + 2]]
		var face := (c - a).cross(b - a).normalized()
		for q: Array in [[a, b, c], [b, c, a], [c, a, b]]:
			var wide: float = (q[1] - q[0]).angle_to(q[2] - q[0])
			out[q[0]] = out.get(q[0], Vector3.ZERO) + face * wide
	var t4: PackedFloat32Array = arrays[Mesh.ARRAY_TANGENT]
	var ways := PackedFloat32Array()
	for i in at.size():
		var v: Vector3 = (out.get(at[i], n[i]) as Vector3).normalized()
		if v.dot(n[i]) < 0.1:
			v = n[i]
		var t := Vector3(t4[i * 4], t4[i * 4 + 1], t4[i * 4 + 2])
		var b := n[i].cross(t) * t4[i * 4 + 3]
		ways.append_array([v.dot(n[i]), v.dot(t), v.dot(b)])
	arrays[Mesh.ARRAY_CUSTOM0] = ways


## Treads go one link and start again: between the last picture of a link and the first they must not run back.
static func _steps(model: Node3D) -> void:
	for p: AnimationPlayer in model.find_children("*", "AnimationPlayer", true, false):
		for clip in p.get_animation_list():
			var a := p.get_animation(clip)
			for t in a.get_track_count():
				if str(a.track_get_path(t).get_concatenated_subnames()).begins_with("tread"):
					a.track_set_interpolation_type(t, Animation.INTERPOLATION_NEAREST)


## Godot fills a cross-fade up with the bones' rest. Whose rest is no pose of his (the Flamer's is a car) brings a clip `RESET`: how he
## stands is then the rest, which the mesh does not mind, as it is bound by its skin. What a clip left out as being at rest it is told.
static func _stance(model: Node3D) -> void:
	var p: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
	if not p.has_animation("RESET"):
		return
	var s: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	var how := p.get_animation("RESET")
	var types := [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D]
	for t in how.get_track_count():
		var path := how.track_get_path(t)
		var type := how.track_get_type(t)
		var b := s.find_bone(path.get_concatenated_subnames())
		if b < 0 or not type in types:
			continue
		var was := s.get_bone_rest(b)
		for clip in p.get_animation_list():
			var a := p.get_animation(clip)
			if clip != "RESET" and a.find_track(path, type) < 0:
				var n := a.add_track(type)
				a.track_set_path(n, path)
				a.track_insert_key(n, 0.0, [was.origin, was.basis.get_rotation_quaternion(), Vector3.ONE][types.find(type)])
		var to: Variant = how.track_get_key_value(t, 0)
		match type:
			Animation.TYPE_POSITION_3D: was.origin = to
			Animation.TYPE_ROTATION_3D: was.basis = Basis(to).scaled_local(was.basis.get_scale())
			Animation.TYPE_SCALE_3D: was.basis = Basis(was.basis.get_rotation_quaternion()).scaled_local(to)
		s.set_bone_rest(b, was)
	s.reset_bone_poses()


## The same paint for what may stand before a hero: `hole` takes dots out of it round where he is (xyz, in the world) as far as w says.
## A shader of its own, since a shader that can drop a dot is slower for everybody.
static func thinner(s: Shader) -> Shader:
	if not _thin.has(s):
		var t := Shader.new()
		t.code = s.code.replace('#include "', '#include "res://view/shaders3d/') \
			.replace("void vertex() {", "instance uniform vec4 hole : instance_index(12) = vec4(0.0);\n\nvoid vertex() {") \
			.replace("void fragment() {", "void fragment() {\n" + HOLE)
		_thin[s] = t
	return _thin[s]


static func paint(name: String, owner: Color, tone := 1.0) -> ShaderMaterial:
	var key := "%s|%s|%.2f" % [name, owner.to_html(), tone]
	if not _paints.has(key):
		var mat := ShaderMaterial.new()
		var high: bool = has(name) and facts[name].has("stays")
		mat.shader = (thinner(PAINTED) if high else PAINTED) if _is_painted(name) else SHADER
		if _is_painted(name):
			mat.next_pass = ShaderMaterial.new()
			mat.next_pass.shader = thinner(INK) if high else INK
			mat.next_pass.set_shader_parameter("skin", _map(name + "_a"))
			mat.next_pass.set_shader_parameter("owner", owner)
			mat.set_shader_parameter("tall", float(facts[name].height) if has(name) else 2.0)
		mat.set_shader_parameter("skin", _map(name + "_a"))
		mat.set_shader_parameter("bumps", _map(name + "_n"))
		mat.set_shader_parameter("stuff", _map(name + "_m"))
		mat.set_shader_parameter("owner", owner)
		mat.set_shader_parameter("tone", tone)
		_paints[key] = mat
	return _paints[key]


static func _map(file: String) -> ImageTexture: # <name>_<which>
	if not _maps.has(file):
		var i := Image.new()
		if i.load_dds_from_buffer(FileAccess.get_file_as_bytes(_dir(file.left(-2)) + file + ".dds")) != OK:
			return null
		_maps[file] = ImageTexture.create_from_image(i)
	return _maps[file]
