extends Node3D
## Everything alive and built in the pixel look, and what flies between them: one MultiMesh, drawn as bodies, as shadows,
## as marks on the ground and as health bars. Only reads the sim.

const Atlas := preload("res://view/pixel3d/atlas.gd")
const Ground := preload("res://view/ground.gd")
const Defs := preload("res://sim/defs.gd")
const TEAMS: Array[Color] = [Color("2b7bff"), Color("2fd06a"), Color("ff3b28"), Color("8a8a92")]
const MANY := 2048
const FLOATS := 20
const T := 1.0 / 24.0
const FLY := 2.6
const FADE := 14.0 # ticks somebody takes to fall apart
const LIGHTS := 14


## Sprites to be drawn at once. What the twenty numbers are is written in sprite.gdshaderinc.
class Batch:
	var a := PackedFloat32Array()
	var n := 0

	func _init(many: int) -> void:
		a.resize(many * FLOATS)

	func add(f: Array, foot: Vector3, left: bool, team: Color, base: float, r: float, hp: float, pull: float, state: float, back: float, air := 0.0) -> void:
		if n * FLOATS >= a.size():
			a.resize(a.size() * 2)
		var i := n * FLOATS
		a[i] = f[2]
		a[i + 1] = f[4]
		a[i + 2] = r
		a[i + 3] = foot.x
		a[i + 4] = f[3]
		a[i + 5] = f[5] + f[3] - base
		a[i + 6] = hp
		a[i + 7] = foot.y
		a[i + 8] = -1.0 if left else 1.0
		a[i + 9] = air
		a[i + 10] = pull
		a[i + 11] = foot.z
		a[i + 12] = team.r
		a[i + 13] = team.g
		a[i + 14] = team.b
		a[i + 15] = team.a
		a[i + 16] = f[0]
		a[i + 17] = f[1]
		a[i + 18] = state
		a[i + 19] = back
		n += 1

	func mesh() -> MultiMesh:
		a.resize(maxi(1, n) * FLOATS)
		var m := Batch.empty(maxi(1, n))
		m.buffer = a
		return m

	static func empty(many: int) -> MultiMesh:
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.use_colors = true
		m.use_custom_data = true
		m.mesh = grid()
		m.instance_count = many
		return m

	static func grid() -> ArrayMesh: # one by one, in four rows of four
		var v := PackedVector3Array()
		var idx := PackedInt32Array()
		for y in 5:
			for x in 5:
				v.append(Vector3(x / 4.0, y / 4.0, 0))
				if x < 4 and y < 4:
					var i := x + y * 5
					idx.append_array([i, i + 5, i + 6, i, i + 6, i + 1])
		var s := []
		s.resize(Mesh.ARRAY_MAX)
		s[Mesh.ARRAY_VERTEX] = v
		s[Mesh.ARRAY_INDEX] = idx
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s)
		return m


var ground: Ground
var materials: Array[ShaderMaterial] = []
var by_id := {}
var count := 0
var marks: ShaderMaterial

var _batch := Batch.new(MANY)
var _mm := Batch.empty(MANY)
static var _clips := {}
var _dead: Array[Dictionary] = []
var _fx: Array[Dictionary] = []
var _beams := MultiMeshInstance3D.new()
var _lines: Array[Dictionary] = []
var _lights: Array[OmniLight3D] = []
var _flash: Array[Dictionary] = []


func _init(g: Ground, heights: ImageTexture) -> void:
	ground = g
	var all := nodes(_mm, self, true)
	for i: Node3D in all:
		add_child(i)
	marks.set_shader_parameter("heights", heights)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = 128
	mm.visible_instance_count = 0
	_beams.multimesh = mm
	_beams.custom_aabb = AABB(Vector3(-50, -5, -50), Vector3(400, 30, 400))
	_beams.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new()
	m.shader = load("res://view/pixel3d/beam.gdshader")
	_beams.material_override = m
	add_child(_beams)
	for i in LIGHTS:
		var l := OmniLight3D.new()
		l.visible = false
		l.omni_range = 4.5
		l.omni_attenuation = 1.2
		add_child(l)
		_lights.append(l)


## A batch as bodies and shadows, and if they `live`, with marks and health.
static func nodes(mm: MultiMesh, owner: Object, live: bool) -> Array:
	Atlas.open()
	var out := []
	for shader: String in (["sprite", "cast", "mark", "bar"] if live else ["sprite", "cast"]):
		var i := MultiMeshInstance3D.new()
		i.multimesh = mm
		var m := ShaderMaterial.new()
		m.shader = load("res://view/pixel3d/%s.gdshader" % shader)
		m.set_shader_parameter("color_map", Atlas.color)
		m.set_shader_parameter("normal_map", Atlas.normal)
		if shader == "sprite" and not live:
			m.set_shader_parameter("sway", 1.0)
		if shader == "bar":
			m.render_priority = 2
		if shader == "mark":
			owner.marks = m
			m.set_shader_parameter("splat_from", -Vector2.ONE * Ground.PAD - Vector2.ONE * Ground.STEP / 2.0)
			m.set_shader_parameter("splat_size", Vector2(owner.ground.w, owner.ground.h) * Ground.STEP)
		i.material_override = m
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if shader == "cast" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if live:
			i.custom_aabb = AABB(Vector3(-50, -10, -50), Vector3(400, 40, 400))
		else:
			i.custom_aabb = _bounds(mm.buffer)
		owner.materials.append(m)
		out.append(i)
	return out


static func _bounds(a: PackedFloat32Array) -> AABB:
	var box := AABB(Vector3(a[3], a[7], a[11]), Vector3.ZERO)
	for i in range(0, a.size(), FLOATS):
		box = box.expand(Vector3(a[i + 3], a[i + 7], a[i + 11]))
	return box.grow(4.5)


func clear() -> void:
	by_id.clear()
	_dead.clear()
	_fx.clear()
	_lines.clear()
	_flash.clear()


## `part` is how far we are between two ticks, `now` the time in ticks.
func show_all(world: RefCounted, part: float, reveal: bool, delta: float) -> void:
	_batch.n = 0
	var now: float = world.tick + part
	if _batch.a.size() != MANY * FLOATS:
		_batch.a.resize(MANY * FLOATS)
	var here := {}
	for u: RefCounted in world.units:
		var still: bool = u.d.has("resource") or u.structure
		if u.inside != 0 or u.hidden > 0.0 or not (reveal or u.team == 0 or (world.known_at(u.pos) if still else world.can_see(0, u))):
			continue
		here[u.id] = true
		_unit(u, world, part, now, delta)
	for id: int in by_id.keys():
		if not here.has(id):
			by_id.erase(id)
	_effects(world, part, now)
	if _batch.a.size() > MANY * FLOATS:
		_batch.a.resize(MANY * FLOATS)
	count = mini(_batch.n, MANY)
	_mm.buffer = _batch.a
	_mm.visible_instance_count = count
	_shine(now)


func _unit(u: RefCounted, world: RefCounted, part: float, now: float, delta: float) -> void:
	if _batch.n > MANY - 400:
		return
	if u.d.has("resource"):
		var ore: bool = u.d.resource == "ore"
		var fs: Array = Atlas.sheets["prop/ore" if ore else "prop/vent"]
		var at := Vector3(u.pos.x, ground.height_at(u.pos), u.pos.y + (0.35 if ore else 0.7))
		_batch.add(fs[u.id % fs.size()], at, u.id % 3 == 0, Color(0.02, 0.03, 0.08), 0.0, 0.0, -1.0, 0.3, 0.0, 0.2)
		return
	var o: Dictionary = by_id.get(u.id, {})
	if o.is_empty():
		o = {"left": cos(u.face) < 0.0, "gone": 0.0, "y": 0.0, "fresh": true, "set": -99.0, "pack": false, "hp": u.hp, "ouch": -99.0, "cd": INF, "ready": 0.0}
		_wear(o, u)
		by_id[u.id] = o
	if o.kind != u.kind: # folds out or up
		_wear(o, u)
		o.set = now
		o.pack = u.d.pre == ""
	var p: Vector2 = u.was.lerp(u.pos, part)
	o.gone += u.was.distance_to(u.pos) * delta * 20.0
	var c := cos(u.face)
	if absf(c) > 0.12:
		o.left = c < 0.0
	var f := _frame(u, o, now)
	var back: float = u.r * (0.5 if u.structure else 0.3)
	var foot := Vector2(p.x, p.y + back)
	var y: float = ground.height_at(foot) if not u.air or ground.cell(floori(p.x), floori(p.y)) != 0 else float(o.y)
	if not u.air and ground.cell(floori(foot.x), floori(foot.y)) == 0:
		y = ground.height_at(p)
	o.y = y if o.fresh or not u.air else lerpf(o.y, y, 1.0 - exp(-5.0 * delta))
	o.fresh = false
	var state := 0.0
	if u.hp < o.hp - 0.5:
		if now - o.ouch > 12.0:
			o.ouch = now
	o.hp = u.hp
	if now - o.ouch < 1.2:
		state = 0.25 if u.r < 0.8 else 0.1
	if u.built < 1.0:
		state = -clampf(0.85 - u.built * 0.85, 0.01, 1.0)
	var tint: Color = TEAMS[mini(u.owner, 3)]
	if u.cloaked:
		tint.a = 0.6
	var share: float = (u.hp + u.shield) / maxf(1.0, u.hp_max + u.shield_max)
	var lift := 0.0
	if u.air:
		lift = FLY + roundf(sin(now * 0.12 + u.id) * 1.6) * T
	elif u.lifted:
		lift = 1.0
	_batch.add(f, Vector3(p.x, o.y, foot.y), o.left, tint, o.foot, u.r + (100.0 if u.structure else (200.0 if u.air else 0.0)), share if share < 0.995 else -1.0, 0.12 + u.r * 0.5, state, back, lift)
	if u.d.has("w") and u.stunned and _batch.n < MANY - 400:
		_put_fx("star_s", 1, int(now / 2.0) % 5, Vector3(p.x, o.y + lift + 1.0, foot.y + 0.1))


## The clips of a kind in one of its forms: name -> for each of five ways to aim [first frame, frames], or nothing.
static func clips(art: String, pre: String) -> Dictionary:
	var key := art + "|" + pre
	if not _clips.has(key):
		var a: Dictionary = Atlas.info[art].anims
		var out := {"set": a.get("set", []).map(func(v: float) -> int: return int(v))}
		for name: String in ["idle", "walk", "wind", "hit", "rest", "hold", "loop"]:
			var ways := []
			for turn in 5:
				var c: Array = a.get(pre + name, a.get("%s%s@%d" % [pre, name, turn], a.idle if name == "idle" else []))
				ways.append(c.map(func(v: float) -> int: return int(v)))
			out[name] = ways
		_clips[key] = out
	return _clips[key]


## Which frame of its sheet somebody shows.
func _frame(u: RefCounted, o: Dictionary, now: float) -> Array:
	var fs: Array = o.frames
	var a: Dictionary = o.clips
	var fold: Array = a.set
	if not fold.is_empty() and now - o.set < fold[1] * 2.0:
		var k := int((now - o.set) / 2.0)
		return fs[fold[0] + (fold[1] - 1 - k if o.pack else k)]
	var turn := 2
	var since: float = now - u.fire_tick
	if since < 60.0 and not u.d.w.is_empty():
		turn = clampi(roundi(asin(sin(u.face)) * 6.0 / PI) + 2, 0, 4)
		var busy: bool = u.tgt != 0 and not u.moving
		var hit: Array = a.hit[turn]
		var wind: Array = a.wind[turn]
		var loop: Array = a.loop[turn]
		if not u.cds.is_empty() and u.cds[0] != o.cd: # it falls by several ticks at once: whoever waits sleeps
			o.cd = u.cds[0]
			o.ready = floorf(now) + u.cds[0] * 20.0 / maxf(0.1, u.m_attack)
		var wait: float = o.ready - now
		if since < 10.0 and not loop.is_empty():
			return fs[loop[0] + int(now / 2.0) % loop[1]]
		if not hit.is_empty() and since < hit[1] * 1.8:
			return fs[hit[0] + clampi(int(since / 1.8), 0, hit[1] - 1)]
		if busy:
			if not wind.is_empty() and wait < wind[1] * 1.8:
				return fs[wind[0] + clampi(wind[1] - 1 - int(wait / 1.8), 0, wind[1] - 1)]
			var stand: Array = a.hold[turn] if not a.hold[turn].is_empty() else a.rest[turn]
			if not stand.is_empty():
				return fs[stand[0] + int(now / 3.0) % stand[1]]
	if u.moving:
		var walk: Array = a.walk[turn]
		if not walk.is_empty(): # by the way gone, so that feet do not slide
			if u.air:
				return fs[walk[0] + int(now / 2.0) % walk[1]]
			var stride: float = 0.55 + fs[0][2] * T * 0.45
			return fs[walk[0] + int(o.gone / stride * walk[1]) % walk[1]]
	var idle: Array = a.idle[turn]
	return fs[idle[0] + int((now + u.id * 7) / 4.0) % idle[1]]


func _wear(o: Dictionary, u: RefCounted) -> void:
	o.kind = u.kind
	o.sheet = Atlas.sheet(u.d)
	o.frames = Atlas.sheets[o.sheet]
	o.clips = clips(u.d.art, u.d.pre)
	o.foot = Atlas.foot(o.sheet, u.d.pre)


# --- what flies, bursts and shines ---

func _put_fx(sheet: String, row: int, frame: int, at: Vector3, left := false) -> void:
	var fs: Array = Atlas.sheets["fx/" + sheet]
	var many: int = Atlas.fx[sheet].frames
	var f: Array = fs[clampi(row * many + clampi(frame, 0, many - 1), 0, fs.size() - 1)]
	if f[2] > 0.0:
		# in the air, or what is under its middle would lie down
		_batch.add(f, at - Vector3(0, 0.02, 0), left, Color.WHITE, 0.0, 0.0, -1.0, 0.9, 2.0, 0.0, 0.02)


func _row(sheet: String, name: String, way := Vector2.ZERO) -> int:
	var i: Dictionary = Atlas.fx[sheet]
	var n: int = maxi(0, i.get("names", []).find(name))
	if i.has("dirs"): # from straight up to straight down, to the right
		return n * 9 + clampi(roundi((atan2(way.y, absf(way.x)) / PI + 0.5) * 8.0), 0, 8)
	return n * int(i.get("variants", 1))


func burst(sheet: String, name: String, at: Vector3, now: float, way := Vector2.ZERO, speed := 1.6) -> void:
	if _fx.size() < 300 and Atlas.sheets.has("fx/" + sheet):
		_fx.append({"s": sheet, "row": _row(sheet, name, way), "at": at, "t": now, "left": way.x < -0.01, "v": speed})


func light(at: Vector3, col: Color, power: float, now: float, ticks: float) -> void:
	if _flash.size() < 60:
		_flash.append({"at": at, "c": col, "p": power, "t": now, "n": ticks})


const GLOW := {"fire": Color("ff9a3c"), "cyan": Color("6ee8ff"), "leaf": Color("9cff6e"), "purple": Color("b88aff"), "gold": Color("ffd24a"), "pink": Color("ff8ad8")}


func _effects(world: RefCounted, part: float, now: float) -> void:
	for s: Dictionary in world.shots:
		var p: Vector2 = s.was.lerp(s.p, part)
		if not world.seen_at(p):
			continue
		var q: PackedStringArray = s.fx.split("/")
		if q.size() < 3 or not Atlas.sheets.has("fx/" + q[1]):
			continue
		var way: Vector2 = s.to - s.p
		var t: RefCounted = world.unit(s.t)
		var y: float = ground.height_at(p) + 0.5 + (FLY if t != null and t.air else 0.0)
		_put_fx(q[1], _row(q[1], q[2], way), int(now) % int(Atlas.fx[q[1]].frames), Vector3(p.x, y, p.y + 0.3), way.x < 0.0)
	for i in range(_dead.size() - 1, -1, -1):
		var d: Dictionary = _dead[i]
		var share: float = (now - d.t) / FADE
		if share >= 1.0 or share < 0.0:
			_dead.remove_at(i)
			continue
		_batch.add(d.f, d.at, d.left, d.team, d.base, 0.0, -1.0, 0.2, 0.4 if share < 0.1 else -share, 0.0, maxf(0.0, d.air - share * d.air))
	for i in range(_fx.size() - 1, -1, -1):
		var f: Dictionary = _fx[i]
		var k := int((now - f.t) / f.v)
		if k >= int(Atlas.fx[f.s].frames) or now < f.t - 1.0:
			_fx.remove_at(i)
			continue
		_put_fx(f.s, f.row, k, f.at, f.left)
	var n := 0
	var mm := _beams.multimesh
	for i in range(_lines.size() - 1, -1, -1):
		var l: Dictionary = _lines[i]
		if now - l.t > l.n or now < l.t - 1.0 or n >= 128:
			_lines.remove_at(i)
			continue
		var way: Vector3 = l.b - l.a
		var long := way.length()
		if long < 0.05:
			continue
		way /= long
		var see := Vector3(0, sin(deg_to_rad(45)), cos(deg_to_rad(45)))
		var side := way.cross(see).normalized()
		mm.set_instance_transform(n, Transform3D(Basis(way * long, side * l.w * T, see), (l.a + l.b) * 0.5))
		mm.set_instance_color(n, Color(l.c.r, l.c.g, l.c.b, clampf(long / 20.0, 0.0, 1.0)))
		n += 1
	mm.visible_instance_count = n


## What happened in the tick just done; to be called once after each.
func hear(world: RefCounted) -> void:
	for e: Dictionary in world.events:
		_hear(e, world, float(world.tick))


func _hear(e: Dictionary, world: RefCounted, now: float) -> void:
	if not world.seen_at(e.pos):
		return
	var y := ground.height_at(e.pos)
	var at := Vector3(e.pos.x, y + 0.5, e.pos.y + 0.3)
	match e.e:
		"fire":
			_fired(e, world, now)
		"land":
			var q: PackedStringArray = e.fx.split("/")
			if q.size() > 3:
				_boom(q[3].split(":")[0], q[3].get_slice(":", 1), at, now)
			else:
				burst("pop", "fire" if q[1] == "shot" else ("leaf" if "plants" in q[1] else "gold"), at, now)
		"boom", "strike":
			_boom("boom_s" if e.r < 1.2 else ("boom_m" if e.r < 2.4 else "boom_l"), e.tone, at, now)
		"nuke":
			burst("nuke_cloud", "fire", at + Vector3(0, 2.2, 0), now, Vector2.ZERO, 3.0)
			light(at + Vector3(0, 2, 0), GLOW.fire, 14.0, now, 40.0)
		"beam":
			var b := Vector3(e.to.x, ground.height_at(e.to) + 0.6, e.to.y + 0.3)
			_lines.append({"a": at, "b": b, "c": Color(e.color), "w": float(e.wide), "t": now, "n": 3.0})
			light(b, Color(e.color), 2.0, now, 4.0)
		"mend", "ring":
			burst("star", "leaf", at, now)
		"blink":
			burst("star", "cyan", at, now)
		"dig":
			burst("star_s", "cyan", at, now)
		"die":
			var o: Dictionary = by_id.get(e.id, {})
			if not o.is_empty():
				var d: Dictionary = Defs.UNITS[e.kind]
				var a: Dictionary = Atlas.info[d.art].anims
				var first := int((a[d.pre + "idle"] if a.has(d.pre + "idle") else a.idle)[0])
				_dead.append({"f": Atlas.sheets[o.sheet][first], "at": Vector3(e.pos.x, y, e.pos.y + e.r * 0.3), "left": o.left, "team": TEAMS[2 if e.team == 1 else 0], "base": Atlas.foot(o.sheet, d.pre), "t": now, "air": FLY if e.air else 0.0})
			if e.structure or e.r > 0.8:
				_boom("boom_l" if e.structure else "boom_m", "fire", at + Vector3(0, FLY if e.air else 0.3, 0), now)
			else:
				burst("puff", "smoke", at, now)


func _boom(sheet: String, tone: String, at: Vector3, now: float) -> void:
	burst(sheet, tone, at, now)
	light(at + Vector3(0, 0.5, 0.4), GLOW.get(tone, GLOW.fire), {"boom_s": 2.5, "boom_m": 4.5, "boom_l": 7.0}.get(sheet, 3.0), now, 9.0)


func _fired(e: Dictionary, world: RefCounted, now: float) -> void:
	var u: RefCounted = world.unit(e.u)
	var o: Dictionary = by_id.get(e.u, {})
	if u == null or o.is_empty():
		return
	var way: Vector2 = e.to - e.pos
	var i: Dictionary = Atlas.info[u.d.art]
	var tip: Array = i.get(u.d.pre + "tip", i.tip)
	if i.has("aims") and u.d.pre == "":
		tip = i.aims[clampi(roundi(rad_to_deg(asin(sin(u.face))) / 30.0) + 2, 0, 4)]
	var base := Atlas.foot(o.sheet, u.d.pre)
	var from := Vector3(u.pos.x + (-1.0 if o.left else 1.0) * float(tip[0]) * T * u.d.scale, o.y + maxf(0.1, (base - float(tip[1]) * u.d.scale) * T * 1.3) + (FLY if u.air else 0.0), u.pos.y + u.r * 0.3 + 0.1)
	var t: RefCounted = world.unit(e.t)
	var to := Vector3(e.to.x, ground.height_at(e.to) + 0.5 + (FLY if t != null and t.air else 0.0), e.to.y + 0.35)
	var fx: String = e.w.fx
	var q := fx.split("/")
	match q[0]:
		"p", "s":
			if q[1] in ["shot", "shot_humans_air", "shot_humans_new"] and not "arrow" in q[2]:
				burst("muzzle_l" if u.r > 0.7 else "muzzle_s", "fire", from, now, way, 1.0)
				light(from, GLOW.fire, 2.2, now, 3.0)
		"b", "w":
			_lines.append({"a": from, "b": to, "c": Color(q[1]), "w": 3.0 + u.r * 2.0, "t": now, "n": 3.0})
			light(to, Color(q[1]), 2.4, now, 4.0)
		"m":
			burst(q[1], q[2], from.lerp(to, 0.65), now, way, 1.0)
		"i", "x":
			_boom(q[1].get_slice(":", 0), q[1].get_slice(":", 1), to, now)
			if q[0] == "i":
				burst("muzzle_l", "fire", from, now, way, 1.0)
				light(from, GLOW.fire, 4.0, now, 4.0)
		"l":
			burst("muzzle_l", "fire" if q[1] == "fire" else "leaf", from, now, way, 1.4)
			light(from.lerp(to, 0.5), GLOW.fire, 2.0, now, 4.0)
		"d":
			burst("pop", "pink", to, now)


func _shine(now: float) -> void:
	_flash = _flash.filter(func(f: Dictionary) -> bool: return now - f.t < f.n and now >= f.t - 1.0)
	for i in LIGHTS:
		var l := _lights[i]
		l.visible = i < _flash.size()
		if l.visible:
			var f: Dictionary = _flash[_flash.size() - 1 - i]
			l.position = f.at
			l.light_color = f.c
			l.light_energy = f.p * (1.0 - clampf((now - f.t) / f.n, 0.0, 1.0))
			l.omni_range = 3.0 + f.p * 0.7
