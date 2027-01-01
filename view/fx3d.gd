extends Node3D
## Everything a fight shows. `take` reads the sim's events after each tick, `show_all` draws once a frame. See docs/effects.md.
## Small things are written once into pools and moved by their shader, so a frame costs the same however much goes on.

const Pool := preload("res://view/fx_pool.gd")
const Looks := preload("res://view/fx_looks.gd")
const Ground := preload("res://view/ground.gd")
const Units := preload("res://view/units3d.gd")
const Zones := preload("res://view/zones3d.gd")
const States := preload("res://view/states3d.gd")
const Brood := preload("res://view/brood3d.gd")
const Quality := preload("res://view/quality3d.gd")
const Bars := preload("res://view/bars3d.gd")
const Moss := preload("res://view/moss3d.gd")
const LIGHTS := 8
const THICK := {"low": 0.5, "medium": 0.8, "high": 1.0} # how much of each effect, by the level in quality3d.gd
const LIT := {"low": 0, "medium": 6, "high": 8} # lights at once
const FALLS := 48
const BUSY := 40 # weapons fired in a tick from which on each shows less
const POD := 0.42 # seconds a pod falls
const BIG := 1.3 # shots are bigger than life, or they are lost at the game's distance
const RACES := {"humans": "fire", "beasts": "bile", "plants": "pink", "blight": "rot", "neutral": "steel", "stone": "steel"}

static var shake := "shake=1" in OS.get_cmdline_user_args() ## whether hits move the camera; nothing else does
var now := 0.0
var world: RefCounted
var ground: Ground
var units: Node3D # units3d.gd, or what stands in for it in another style
var cam: Camera3D
var materials: Array[ShaderMaterial] = [] # those that lie in the fog
var bars: Bars
var zones: Zones
var states: States
var moss: Moss
var brood: Brood
var reveal := false
var rich := 1.0 # less when much goes on
var landing := {} # unit -> when its pod is down

var puffs: Pool
var streaks: Pool
var marks: Pool
var chips: Pool
var streaks_now: Pool
var puffs_now: Pool
var marks_now: Pool
var solids: Pool
var crystals: Pool
var shells: Pool

var _rng := RandomNumberGenerator.new()
var _shots: Array = [] # {s: the sim's, from, off, h, t, next, look, tone}
var _beams := {} # who -> {t, until, tone, w}
var _falls: Array = [] # {born, from, to, size, tone, race}
var _later: Array = [] # [when, how much the ground shakes]
var _lights: Array[OmniLight3D] = []
var _lit: Array = [] # per light {born, life, power}
var _ore := {} # places of ore, for what is dug
var _jolt := 0.0
var _every: Array[Pool] = [] # all pools


static var _grain: ImageTexture # kept, as the demo makes new effects whenever the style changes
static var _land: ImageTexture
static var _land_of := 0


func _init(g: Ground, u: Node3D, c: Camera3D) -> void:
	ground = g
	units = u
	cam = c
	_rng.seed = 11
	if _grain == null:
		var noise := FastNoiseLite.new()
		noise.seed = 5
		noise.frequency = 0.022
		noise.fractal_octaves = 4
		var pic := noise.get_seamless_image(256, 256, false, false, 0.2, true)
		pic.generate_mipmaps()
		_grain = ImageTexture.create_from_image(pic)
	var grain := _grain
	if _land_of != g.get_instance_id():
		_land_of = g.get_instance_id()
		_land = ImageTexture.create_from_image(_heights())
	var land := _land
	var land_at := Vector4(-Ground.PAD - Ground.STEP / 2.0, -Ground.PAD - Ground.STEP / 2.0, g.w * Ground.STEP, g.h * Ground.STEP)
	var quad := QuadMesh.new()
	var flat := PlaneMesh.new()
	flat.size = Vector2.ONE
	flat.subdivide_width = 5
	flat.subdivide_depth = 5
	moss = Moss.new(self)
	marks = Pool.new(flat, "fx_mark", 320, false, 1)
	marks_now = Pool.new(flat, "fx_mark", 256, true, 2)
	zones = Zones.new(self)
	solids = Pool.new(_egg(), "fx_solid", 160, true)
	crystals = Pool.new(_gem(), "fx_solid", 160, true)
	chips = Pool.new(_lump(), "fx_chip", 512)
	shells = Pool.new(_ball(), "fx_shell", 256, true, 4)
	streaks = Pool.new(quad, "fx_streak", 512, false, 5)
	streaks_now = Pool.new(quad, "fx_streak", 512, true, 5)
	puffs = Pool.new(quad, "fx_puff", 2560, false, 6)
	puffs_now = Pool.new(quad, "fx_puff", 512, true, 7)
	states = States.new(self)
	bars = Bars.new()
	brood = Brood.new(self)
	add_child(brood)
	add_child(moss)
	for p: Pool in _pools():
		add_child(p)
		p.mat.set_shader_parameter("grain", grain)
		p.mat.set_shader_parameter("heights", land)
		p.mat.set_shader_parameter("heights_at", land_at)
	moss.mat.set_shader_parameter("grain", grain)
	moss.mat.set_shader_parameter("heights", land)
	moss.mat.set_shader_parameter("heights_at", land_at)
	materials = [moss.mat]
	add_child(bars)
	for i in LIGHTS:
		var l := OmniLight3D.new()
		l.shadow_enabled = false
		l.visible = false
		l.light_specular = 0.2
		l.omni_attenuation = 1.3
		_lights.append(l)
		_lit.append({"born": 0.0, "life": 0.0, "power": 0.0})
		add_child(l)


func _pools() -> Array:
	return [marks, marks_now, zones.pool, solids, crystals, chips, shells, streaks, streaks_now, puffs, puffs_now]


func _heights() -> Image:
	var b := PackedFloat32Array()
	b.resize(ground.w * ground.h)
	for i in b.size():
		var y: float = ground.walk[i]
		if ground.open[i] > 0.6:
			y = 0.0
			if ground.rim[i] <= 0.0:
				y = ground.deep
			else:
				for l in range(Ground.LAYERS - 1, 0, -1):
					if ground.field[l][i] > 0.0:
						y = ground.top[l][i]
						break
		b[i] = y
	var pic := Image.create_from_data(ground.w, ground.h, false, Image.FORMAT_RF, b.to_byte_array())
	pic.convert(Image.FORMAT_RH)
	return pic


static func _ball() -> Mesh:
	var m := SphereMesh.new()
	m.radius = 1.0
	m.height = 2.0
	m.radial_segments = 24
	m.rings = 12
	return m


static func _egg() -> Mesh:
	var m := SphereMesh.new()
	m.radius = 0.5
	m.height = 1.25
	m.radial_segments = 12
	m.rings = 7
	return m


static func _gem() -> Mesh:
	return _faces([Vector3(0, 0.8, 0), Vector3(0, -0.45, 0)], [Vector3(0.36, 0.1, 0.1), Vector3(0.1, 0.0, 0.36), Vector3(-0.32, 0.12, 0.2), Vector3(-0.28, 0.05, -0.24), Vector3(0.16, 0.12, -0.34)])


static func _lump() -> Mesh:
	return _faces([Vector3(0.12, 0.26, -0.05), Vector3(-0.1, -0.24, 0.06)], [Vector3(0.42, 0.14, 0.2), Vector3(0.18, -0.12, 0.42), Vector3(-0.36, 0.08, 0.34), Vector3(-0.42, -0.05, -0.2), Vector3(0.05, 0.1, -0.44), Vector3(0.38, -0.1, -0.24)])


## Two points and a ring between them, in flat faces.
static func _faces(ends: Array, ring: Array) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in ring.size():
		var a: Vector3 = ring[i]
		var b: Vector3 = ring[(i + 1) % ring.size()]
		for e: Vector3 in ends:
			var n := (b - a).cross(e - a).normalized()
			var out := n.dot((a + b + e) / 3.0) > 0.0
			s.set_normal(n if out else -n)
			for v: Vector3 in ([a, e, b] if out else [a, b, e]):
				s.add_vertex(v)
	return s.commit()


# --- the small things ---

func puff(shape: int, at: Vector3, way: Vector3, s0: float, s1: float, life: float, tint: Color, fall := 0.0, drag := 1.0, turn := 0.0, stretch := 0.0, wait := 0.0) -> void:
	puffs.put(Transform3D(way, Vector3(s0, s1, fall), Vector3(turn, drag, stretch), at), Color(now + wait, life, shape, _rng.randf()), tint)


func streak(shape: int, a: Vector3, b: Vector3, wide: float, life: float, tint: Color, long := 0.0, wait := 0.0) -> void:
	streaks.put(Transform3D(b - a, Vector3(wide, long, 0), Vector3.ZERO, a), Color(now + wait, life, shape, _rng.randf()), tint)


func mark(shape: int, at: Vector3, r0: float, r1: float, life: float, tint: Color, turn := 0.0, level := false, wait := 0.0) -> void:
	marks.put(Transform3D(Vector3(r0, r1, turn), Vector3(float(level), 0, 0), Vector3.ZERO, at), Color(now + wait, life, shape, _rng.randf()), tint)


func chip(at: Vector3, way: Vector3, size: float, floor_y: float, life: float, tint: Color, long := 1.0, hot := 0.0, wait := 0.0) -> void:
	chips.put(Transform3D(way, Vector3(size, floor_y + size * 0.3, 14.0), Vector3(long, _rng.randf_range(4.0, 13.0), 0), at), Color(now + wait, life, 0, _rng.randf()), Color(tint.r, tint.g, tint.b, hot))


## The same for one frame. `p` is how far along it is, from 0 to 1.
func streak_now(shape: int, a: Vector3, b: Vector3, wide: float, tint: Color, p := 0.3, seed_ := 0.5) -> void:
	streaks_now.put(Transform3D(b - a, Vector3(wide, 0, 0), Vector3.ZERO, a), Color(now - p * 100.0, 100.0, shape, seed_), tint)


func puff_now(shape: int, at: Vector3, size: float, tint: Color, p := 0.0, seed_ := 0.5) -> void:
	puffs_now.put(Transform3D(Vector3.ZERO, Vector3(size, size, 0), Vector3(0, 1, 0), at), Color(now - p * 100.0, 100.0, shape, seed_), tint)


func mark_now(shape: int, at: Vector3, r: float, tint: Color, p := 0.0, turn := 0.0) -> void:
	marks_now.put(Transform3D(Vector3(r, r, turn), Vector3.ZERO, Vector3.ZERO, at), Color(now - p * 100.0, 100.0, shape, 0.5), tint)


func skin_now(kind: int, at: Vector3, size: Vector3, tint: Color, age := 0.0) -> void:
	shells.put(Transform3D(Basis.from_scale(size), at), Color(age, kind, 0.5, 1.0), tint)


func light(at: Vector3, tint: Color, power: float, reach: float, life: float, wait := 0.0) -> void:
	var many: int = LIT[Quality.level]
	if many == 0:
		return
	var best := 0
	for i in many: # the one that is over, or the weakest
		if now >= _lit[i].born + _lit[i].life:
			best = i
			break
		if _lit[i].power < _lit[best].power:
			best = i
	if now < _lit[best].born + _lit[best].life and _lit[best].power > power:
		return
	_lit[best] = {"born": now + wait, "life": life, "power": power}
	_lights[best].position = at + Vector3(0, 0.6, 0)
	_lights[best].light_color = tint
	_lights[best].omni_range = reach


func jolt(at: Vector3, much: float, wait := 0.0) -> void:
	var far: float = Vector2(at.x, at.z).distance_to(cam.target)
	much *= clampf(1.4 - far / 24.0, 0.0, 1.0)
	if much > 0.01 and _later.size() < 32:
		_later.append([now + wait, much])


func some(n: float) -> int:
	return maxi(1, roundi(n * rich))


func spread(flat := 1.0, up := 1.0) -> Vector3:
	var a := _rng.randf() * TAU
	var r := sqrt(_rng.randf()) * flat
	return Vector3(cos(a) * r, _rng.randf() * up, sin(a) * r)


func luck() -> float:
	return _rng.randf()


# --- places ---

func land_at(p: Vector2, over := 0.0) -> Vector3:
	return Vector3(p.x, ground.height_at(p) + over, p.y)


## The middle of a body, or another share of its height.
func body_of(u: RefCounted, share := 0.5) -> Vector3:
	var base := ground.height_at(u.pos) + (Units.FLY if u.air else 0.0)
	var p: Vector2 = u.pos
	if units.by_id.has(u.id):
		var n: Vector3 = units.by_id[u.id].n.position
		base = n.y
		p = Vector2(n.x, n.z)
	return Vector3(p.x, base + units.tall(u) * share, p.y)


## Where its shots leave.
func tip_of(u: RefCounted) -> Vector3:
	var t: Vector3 = units.tip_of(u.id)
	if t != Vector3.INF:
		return t
	var b := body_of(u, 0.55)
	var way: float = world.aim_of(u) if world != null else u.face
	return b + Vector3(cos(way), 0, sin(way)) * (u.r * 0.8)


func sees(p: Vector2) -> bool:
	return (reveal or world.seen_at(p)) and p.distance_to(cam.target) < cam.dist * 1.25 + 10.0


static func race_of(u: RefCounted) -> String:
	return u.d.flesh


# --- what happened in a tick ---

## Once after each step.
func take(w: RefCounted) -> void:
	world = w
	var many := 0
	for e: Dictionary in w.events:
		many += int(e.e == "fire")
	rich = clampf(float(BUSY) / maxf(many * 4.0, 1.0), 0.35, 1.0) * float(THICK[Quality.level])
	for e: Dictionary in w.events:
		if e.e in Looks.EVENTS:
			call("_on_" + e.e, e)
	_follow_shots()


func _on_fire(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if u == null or not (sees(e.pos) or sees(e.to)):
		return
	var t: RefCounted = world.unit(e.t)
	var look := Looks.read(e.w.fx)
	var a := tip_of(u)
	var b := body_of(t) if t != null else land_at(e.to, 0.6)
	var way := (b - a).normalized()
	var rot := race_of(u) == "blight"
	match look.how:
		"p", "s":
			var s: Array = Looks.SHOTS[look.what]
			muzzle(a, way, s[4], _toned(s[1], rot), race_of(u))
		"m":
			_cut(u, t, look.what, b, rot)
		"b":
			var tone := Color("#" + look.what)
			if float(e.w.cd) > 1.0: # a broadside
				for i in 5:
					streak(Looks.BEAM, a + spread(1.2, 0.5) - Vector3(0.3, 0, 0.3), b + spread(0.7, 0.4), 0.16, 0.22, tone, 0.0, i * 0.09)
					puff(Looks.FLASH, b + spread(0.6, 0.4), Vector3.ZERO, 0.4, 0.5, 0.16, tone, 0, 1, 0, 0, i * 0.09)
			else:
				_beams[u.id] = {"t": e.t, "until": world.tick + int(float(e.w.cd) * 20.0) + 3, "tone": tone, "w": 0.1 + 0.05 * u.r}
		"l":
			_line(u, a, b, look.what, e.w)
		"w":
			_sweep(a, b, Color("#" + look.what), float(e.w.sweep[0]))
		"d":
			for i in 2:
				streak(Looks.SPINE, a + spread(0.5, 0.4), b + spread(0.3, 0.3), 0.15, 0.22, Looks.tone("gold"), 1.0, i * 0.1)
				puff(Looks.FLASH, b, Vector3.ZERO, 0.35, 0.45, 0.15, Looks.tone("gold"), 0, 1, 0, 0, 0.2 + i * 0.1)
		"i": # the siege gun
			muzzle(a, way, 3, Looks.tone("fire"), "humans")
			light(a, Looks.tone("fire"), 5.0, 8.0, 0.14)
			streak(Looks.SHELL, a, b, 0.34, 0.13, Looks.tone("fire"), 3.4)
			boom(b - Vector3(0, 0.3, 0), 1, look.tone, 0.11)
			jolt(b, 0.16, 0.11)
		"x":
			boom(body_of(u, 0.3), look.boom, "rot" if rot else look.tone)


func _toned(tone: String, rot: bool) -> Color:
	return Looks.tone("rot" if rot else tone)


func muzzle(a: Vector3, way: Vector3, size: int, tint: Color, race: String) -> void:
	if size == 0:
		return
	var s := [0.0, 0.3, 0.5, 0.85][size] as float
	puff(Looks.FLASH, a + way * s * 0.4, way * 1.5, s, s * 1.15, 0.1 + 0.02 * size, tint, 0, 4)
	if size > 1:
		puff(Looks.GLOW, a, Vector3.ZERO, s * 2.4, s * 2.4, 0.12, tint * Color(1, 1, 1, 0.6))
		for i in some(size * 1.5):
			if race == "humans" or race == "neutral":
				puff(Looks.FIRE if i == 0 else Looks.SMOKE, a, way * (3.0 + i * 1.6) + spread(0.7, 0.8), s * 0.35, s * 0.95, 0.24 if i == 0 else 0.6, tint if i == 0 else Color(0.6, 0.55, 0.5, 0.65), -0.8, 4)
			else:
				puff(Looks.PETAL if race == "plants" else Looks.DROP, a, way * 4.0 + spread(1.8, 1.5), 0.13, 0.1, 0.4, tint, 6.0, 1.5, 6.0)


func _cut(u: RefCounted, t: RefCounted, what: String, b: Vector3, rot: bool) -> void:
	var at := body_of(u, 0.5)
	var gap := Vector2(b.x - at.x, b.z - at.z)
	var r := clampf(gap.length() + 0.15, u.r + 0.4, u.r + 1.7)
	var name := what.get_slice("/", 1)
	var tint: Color = {"steel": Looks.tone("steel"), "cyan": Looks.tone("cyan"), "red": Looks.tone("rot"), "leaf": Looks.tone("green"), "night": Looks.tone("night")}.get(name, Looks.tone("bone"))
	at.y = maxf(at.y, b.y)
	if u.air or (t != null and t.air):
		at.y = b.y
	if what.begins_with("cut_beasts"):
		var big := name in ["gore", "jaws_big"]
		mark(Looks.CLAWS, at, r * (0.65 if big else 0.9), r * (0.85 if big else 1.15), 0.24 if big else 0.18, Color(1.0, 0.82, 0.6) if not big else Color(1.0, 0.7, 0.4), gap.angle() + _rng.randf_range(-0.4, 0.4), true)
		if big:
			mark(Looks.SHOCK, land_at(Vector2(b.x, b.z), 0.0), 0.4, 1.7, 0.3, Color(0.95, 0.8, 0.55, 0.8))
			_dust(b - Vector3(0, b.y - ground.height_at(Vector2(b.x, b.z)), 0), 4, 0.5)
	else:
		mark(Looks.CUT, at, r * 1.05, r * 1.3, 0.22, tint, gap.angle(), true)
		if name == "cyan": # his second blade
			mark(Looks.CUT, at + Vector3(0, 0.15, 0), r * 1.0, r * 1.25, 0.22, tint, gap.angle() + 0.35, true, 0.13)
		elif what.begins_with("slash_l"):
			mark(Looks.SHOCK, land_at(Vector2(b.x, b.z)), 0.3, 1.5, 0.3, tint * Color(1, 1, 1, 0.7))
	if t != null:
		_wound(t, b, 1)


## What comes off a body that is hit.
func _wound(t: RefCounted, b: Vector3, n: int) -> void:
	var race := race_of(t)
	for i in some(n + 1):
		var way := spread(2.6, 3.0) + Vector3(0, 1, 0)
		match race:
			"beasts", "blight":
				puff(Looks.DROP, b, way, 0.12, 0.06, 0.42, Color(0.75, 0.1, 0.08) if race == "beasts" else Color(0.5, 0.16, 0.6), 9.0, 0.8)
			"plants":
				puff(Looks.PETAL, b, way, 0.15, 0.12, 0.5, Color(0.42, 0.75, 0.25), 5.0, 1.5, 5.0)
			_:
				puff(Looks.SPARK, b, way * 1.6, 0.045, 0.03, 0.26, Looks.tone("gold"), 9.0, 1.0, 0.0, 0.7)


func _line(u: RefCounted, a: Vector3, b: Vector3, what: String, w: Dictionary) -> void:
	var way := b - a
	way.y = 0.0
	way = way.normalized()
	match what:
		"fire":
			var blue: bool = world.players[u.owner].up("blue_flame") > 0
			var tint := Color(0.3, 0.55, 1.0) if blue else Looks.tone("fire")
			var far: float = float(w.r) + u.r
			var y := ground.height_at(u.pos)
			if w.has("cone"):
				for i in 5:
					var d := way.rotated(Vector3.UP, (i - 2) * 0.32)
					streak(Looks.JET, a, u_at(u.pos, y + 0.3) + d * far, 0.62, 0.42, tint, 0.0, absf(i - 2) * 0.03)
			else:
				streak(Looks.JET, a, u_at(u.pos, y + 0.35) + way * far, 0.6, 0.5, tint)
				for i in 3:
					puff(Looks.FIRE, u_at(u.pos, y + 0.25) + way * far * (0.45 + i * 0.25), Vector3(0, 0.8, 0), 0.25, 0.6, 0.5, tint, -0.5, 1, 1, 0, 0.12 + i * 0.05)
			mark(Looks.SCORCH, u_at(u.pos, y) + way * far * 0.65, far * 0.35, far * 0.35, 3.0, Color(0.05, 0.03, 0.02, 0.5))
			light(a + way * far * 0.5, tint, 2.5, far, 0.35)
		"spine": # a row of them breaks out of the ground
			var far: float = float(w.r) + u.r
			var n := int(far / 0.75)
			for i in n:
				var p := Vector2(u.pos.x + way.x * (0.6 + i * 0.75), u.pos.y + way.z * (0.6 + i * 0.75))
				var g := land_at(p)
				streak(Looks.SPINE, g - Vector3(0, 0.3, 0), g + Vector3(way.x * 0.45, _rng.randf_range(0.7, 1.15), way.z * 0.45), 0.2, 0.42, Looks.tone("bone"), 0.0, i * 0.03)
				puff(Looks.SMOKE, g, spread(0.8, 1.0), 0.25, 0.6, 0.45, Color(0.5, 0.4, 0.28, 0.6), 0, 2, 0, 0, i * 0.03)
		"tongue":
			streak(Looks.TONGUE, a, b, 0.34, 0.4, Color(0.62, 0.2, 0.7) if race_of(u) == "blight" else Color(0.9, 0.32, 0.4))
			puff(Looks.FLASH, b, Vector3.ZERO, 0.5, 0.6, 0.14, Color(1, 0.8, 0.7), 0, 1, 0, 0, 0.16)


func u_at(p: Vector2, y: float) -> Vector3:
	return Vector3(p.x, y, p.y)


func _sweep(a: Vector3, b: Vector3, tint: Color, wide: float) -> void:
	var across := (b - a).cross(Vector3.UP).normalized() * wide
	for i in 7:
		var c := b + across * (i / 3.0 - 1.0)
		c.y = ground.height_at(Vector2(c.x, c.z)) + 0.15
		streak(Looks.BEAM, a, c, 0.2, 0.1, tint, 0.0, i * 0.045)
		puff(Looks.FIRE, c, Vector3(0, 1.4, 0), 0.22, 0.42, 0.34, tint, 0, 1, 0, 0, i * 0.045)
		mark(Looks.SCORCH, c, 0.42, 0.42, 2.6, Color(0.06, 0.04, 0.02, 0.55), 0, false, i * 0.045)
	light(b, tint, 2.2, 5.0, 0.35)


# --- shots in the air ---

func _follow_shots() -> void:
	var keep: Array = []
	var i := 0
	for s: Dictionary in world.shots:
		while i < _shots.size() and not is_same(_shots[i].s, s): # the sim keeps their order: what it skips is over
			_hit(_shots[i], _shots[i].s.p)
			i += 1
		if i < _shots.size():
			var o: Dictionary = _shots[i]
			if o.t != s.t: # it leaps on
				_hit(o, s.p)
				o.from = Vector3(s.p.x, o.h, s.p.y)
				o.off = Vector3.ZERO
				o.t = s.t
			keep.append(o)
			i += 1
		else:
			keep.append(_new_shot(s))
	while i < _shots.size():
		_hit(_shots[i], _shots[i].s.p)
		i += 1
	_shots = keep


func _new_shot(s: Dictionary) -> Dictionary:
	var a := tip_of(s.u)
	var look := Looks.read(s.fx)
	var o := {"s": s, "from": a, "off": a - Vector3(s.u.pos.x, a.y, s.u.pos.y), "h": a.y, "t": s.t, "next": 0.0, "look": Looks.SHOTS[look.what], "boom": look.boom, "tone": Looks.tone(Looks.SHOTS[look.what][1]), "btone": look.tone}
	if race_of(s.u) == "blight":
		o.tone = Looks.tone("rot")
		o.btone = "rot"
	_aim(o)
	return o


func _aim(o: Dictionary) -> Vector3:
	var t: RefCounted = world.unit(o.t)
	if t != null and t.hp > 0.0:
		o.h = body_of(t).y
	return Vector3(o.s.to.x, o.h, o.s.to.y)


func _show_shots(part: float) -> void:
	for o: Dictionary in _shots:
		var s: Dictionary = o.s
		var q: Vector2 = s.was.lerp(s.p, part)
		if not sees(q):
			continue
		var to := _aim(o)
		var gone := Vector2(o.from.x - o.off.x, o.from.z - o.off.z).distance_to(q)
		var left := q.distance_to(s.to)
		var k := gone / maxf(gone + left, 0.01)
		var at: Vector3 = Vector3(q.x, lerpf(o.from.y, to.y, k), q.y) + o.off * (1.0 - k)
		var way: Vector3 = (to - at).normalized() if left > 0.1 else (to - o.from).normalized()
		if s.arc:
			var hop := minf((gone + left) * 0.28, 2.2)
			at.y += 4.0 * k * (1.0 - k) * hop
			way = (way + Vector3(0, (1.0 - 2.0 * k) * 4.0 * hop / maxf(gone + left, 0.5), 0)).normalized()
		var look: Array = o.look
		var long := minf(look[3], maxf(at.distance_to(o.from), look[2] * 2.0))
		streak_now(look[0], at - way * long * BIG, at + way * look[2] * BIG, look[2] * BIG, o.tone, 0.3, absf(sin(o.from.x * 7.0)))
		if look[6] != "" and now >= o.next:
			o.next = now + 0.045 / rich
			match look[6]:
				"smoke":
					puff(Looks.SMOKE, at - way * 0.5, spread(0.3, 0.3), 0.12, 0.34, 0.55, Color(0.72, 0.68, 0.64, 0.6), -0.3, 2)
				"drip":
					puff(Looks.DROP, at - way * 0.4, spread(0.6, 0.2), 0.12, 0.05, 0.4, o.tone, 5.0, 1)
				"pollen":
					puff(Looks.PETAL, at - way * 0.4, spread(0.7, 0.5), 0.13, 0.08, 0.5, o.tone, 0.6, 2, 5)


func _hit(o: Dictionary, p: Vector2) -> void:
	if sees(p):
		impact(o.look[5], Vector3(p.x, o.h, p.y), o.tone, o.boom, o.btone, world.unit(o.t))


## For what flew and landed within one tick, which `_follow_shots` never saw.
func _on_land(e: Dictionary) -> void:
	for o: Dictionary in _shots:
		if is_same(o.s.p, e.pos) or o.s.p == e.pos:
			return
	if not sees(e.pos):
		return
	var look := Looks.read(e.fx)
	var s: Array = Looks.SHOTS[look.what]
	impact(s[5], land_at(e.pos, 0.7), Looks.tone(s[1]), look.boom, look.tone, null)


func impact(kind: String, at: Vector3, tint: Color, size: int, tone: String, t: RefCounted) -> void:
	if size >= 0:
		boom(at, size, tone)
		return
	match kind:
		"spark":
			puff(Looks.FLASH, at, Vector3.ZERO, 0.26, 0.32, 0.1, tint)
			if t != null:
				_wound(t, at, 1)
		"blast":
			puff(Looks.FLASH, at, Vector3.ZERO, 0.5, 0.65, 0.12, tint)
			for i in some(3):
				puff(Looks.FIRE, at + spread(0.2, 0.2), spread(1.4, 1.6), 0.16, 0.48, _rng.randf_range(0.28, 0.42), tint, -1.0, 3, 1)
			puff(Looks.SMOKE, at, Vector3(0, 1.2, 0), 0.2, 0.6, 0.7, Color(0.42, 0.38, 0.36, 0.6), -0.5, 2)
			for i in some(3):
				puff(Looks.SPARK, at, spread(5.0, 4.0), 0.05, 0.03, 0.3, Looks.tone("gold"), 10.0, 1.0, 0, 0.5)
		"splat":
			for i in some(5):
				puff(Looks.DROP, at, spread(2.6, 2.4), _rng.randf_range(0.1, 0.2), 0.05, _rng.randf_range(0.3, 0.5), tint, 9.0, 1.0)
			puff(Looks.HOOP, at, Vector3.ZERO, 0.15, 0.55, 0.2, tint)
			if luck() < 0.6 * rich:
				var g := land_at(Vector2(at.x, at.z))
				if at.y - g.y < 1.6:
					mark(Looks.PUDDLE, g, 0.3, 0.62, 2.4, tint * Color(0.75, 0.75, 0.75, 0.85), luck() * TAU)
		"bone":
			puff(Looks.FLASH, at, Vector3.ZERO, 0.24, 0.3, 0.09, Looks.tone("bone"))
			for i in some(2):
				puff(Looks.SPLINTER, at, spread(2.4, 2.6), 0.13, 0.1, 0.4, Looks.tone("bone"), 9.0, 1.0, 9.0)
			if t != null:
				_wound(t, at, 1)
		"petal":
			puff(Looks.HOOP, at, Vector3.ZERO, 0.12, 0.5, 0.2, tint)
			for i in some(3):
				puff(Looks.PETAL, at, spread(2.0, 2.0), 0.16, 0.12, 0.5, tint, 2.5, 2.5, 5.0)
		"bloom":
			puff(Looks.FLASH, at, Vector3.ZERO, 0.45, 0.7, 0.16, tint)
			puff(Looks.HOOP, at, Vector3.ZERO, 0.2, 0.9, 0.28, tint)
			for i in some(6):
				puff(Looks.PETAL, at, spread(2.8, 2.6), 0.2, 0.14, 0.62, tint.lerp(Color.WHITE, luck() * 0.3), 2.5, 2.5, 5.0)


# --- bursts ---

## An explosion of size 0, 1 or 2 in a tone.
func boom(at: Vector3, size: int, tone: String, wait := 0.0) -> void:
	var r: float = [0.8, 1.5, 2.8][clampi(size, 0, 2)]
	burst(at, r, tone, wait)


func burst(at: Vector3, r: float, tone: String, wait := 0.0) -> void:
	var g := land_at(Vector2(at.x, at.z))
	var low := at.y - g.y < r * 1.2
	var tint := Looks.tone(tone)
	var n := sqrt(r)
	puff(Looks.FLASH, at, Vector3.ZERO, r * 0.85, r * 1.05, 0.11 + r * 0.02, tint, 0, 1, 0, 0, wait)
	puff(Looks.GLOW, at, Vector3.ZERO, r * 1.4, r * 1.6, 0.22 + r * 0.04, tint * Color(1, 1, 1, 0.5), 0, 1, 0, 0, wait)
	light(at, tint, 2.0 + r * 1.6, r * 3.2, 0.22 + r * 0.08, wait)
	if low and r > 0.9:
		mark(Looks.SHOCK, g, r * 0.35, r * 1.2, 0.24 + r * 0.05, tint.lerp(Color(1, 0.92, 0.8), 0.4), 0, false, wait)
	match tone:
		"fire":
			for i in some(6 * n):
				var o := spread(r * 0.42, r * 0.4)
				puff(Looks.FIRE, at + o, o * 2.4 / n + Vector3(0, 1.2, 0), r * 0.22, r * _rng.randf_range(0.42, 0.62), _rng.randf_range(0.35, 0.6) + r * 0.09, tint, -1.4, 2.5, _rng.randf_range(-1.5, 1.5), 0, wait + luck() * 0.06)
			for i in some(3 * n):
				puff(Looks.SMOKE, at + spread(r * 0.4, r * 0.3), spread(r * 0.5, 1.0) + Vector3(0, 1.1, 0), r * 0.3, r * 0.75, _rng.randf_range(0.8, 1.3) + r * 0.12, Color(0.27, 0.24, 0.23, 0.72), -0.6, 1.6, 0.4, 0, wait + 0.1)
			for i in some(5 * n):
				puff(Looks.SPARK, at, spread(6.0 * n, 6.0 * n) + Vector3(0, 2, 0), 0.06, 0.03, _rng.randf_range(0.35, 0.65), Looks.tone("gold"), 12.0, 0.8, 0, 0.45, wait)
			if low and r > 1.0:
				_debris(at, g.y, some(4 * n), 3.4 * n, Color(0.24, 0.19, 0.15), 0.12 * n, 1.0, wait)
			if low:
				mark(Looks.SCORCH, g, r * 0.85, r * 0.85, 7.0, Color(0.04, 0.03, 0.025, 0.8), luck() * TAU, false, wait + 0.04)
		"leaf", "rot", "bile":
			for i in some(10 * n):
				puff(Looks.DROP, at, spread(3.4 * n, 3.8 * n) + Vector3(0, 1.0, 0), _rng.randf_range(0.12, 0.26) * n, 0.06, _rng.randf_range(0.4, 0.7), tint, 11.0, 0.9, 0, 0, wait)
			for i in some(4 * n):
				puff(Looks.SMOKE, at + spread(r * 0.4, r * 0.2), spread(r * 0.8, 0.8), r * 0.28, r * 0.66, _rng.randf_range(0.6, 1.0), Color(tint.r * 0.7, tint.g * 0.65, tint.b * 0.7, 0.62), -0.5, 2.0, 0.5, 0, wait)
			if low:
				mark(Looks.PUDDLE, g, r * 0.45, r * 0.95, 4.5, Color(tint.r * 0.75, tint.g * 0.75, tint.b * 0.75, 0.9), luck() * TAU, false, wait)
		"gold", "pink":
			for i in some(9 * n):
				puff(Looks.PETAL, at, spread(3.0 * n, 3.0 * n) + Vector3(0, 0.8, 0), 0.26, 0.16, _rng.randf_range(0.6, 1.0), tint.lerp(Color.WHITE, luck() * 0.35), 3.0, 2.0, 5.0, 0, wait)
			if low:
				mark(Looks.SCORCH, g, r * 0.7, r * 0.7, 3.5, Color(0.12, 0.07, 0.03, 0.55), luck() * TAU, false, wait)
		_:
			for i in some(8 * n):
				puff(Looks.SPARK, at, spread(5.0 * n, 4.0 * n), 0.07, 0.04, _rng.randf_range(0.3, 0.55), tint, 2.0, 2.0, 0, 0.4, wait)
			if not low:
				puff(Looks.HOOP, at, Vector3.ZERO, r * 0.3, r * 1.15, 0.32, tint, 0, 1, 0, 0, wait)
			for i in some(3):
				streak(Looks.BOLT, at, at + spread(r * 1.1, r * 0.6), 0.35, 0.24, tint, 0.0, wait + i * 0.05)


func _debris(at: Vector3, floor_y: float, n: int, force: float, tint: Color, size: float, hot := 0.0, wait := 0.0, long := 1.0) -> void:
	for i in n:
		chip(at + spread(0.3, 0.2), spread(force, force * 1.3) + Vector3(0, force * 0.45, 0), size * _rng.randf_range(0.6, 1.5), floor_y, _rng.randf_range(1.6, 2.8), tint * _rng.randf_range(0.75, 1.3), long * _rng.randf_range(0.8, 1.6), hot, wait)


func _dust(g: Vector3, n: int, size: float, wait := 0.0, tint := Color(0.55, 0.46, 0.34, 0.6)) -> void:
	for i in some(n):
		var a := TAU * (i + luck()) / n
		puff(Looks.SMOKE, g + Vector3(cos(a), 0.15, sin(a)) * size * 0.4, Vector3(cos(a), 0.25, sin(a)) * size * 3.0, size * 0.35, size * 0.9, _rng.randf_range(0.5, 0.9), tint, -0.3, 3.0, 0, 0, wait)


func _on_boom(e: Dictionary) -> void:
	if sees(e.pos):
		burst(land_at(e.pos, 0.35), float(e.r), e.tone)
		if e.r > 1.8:
			jolt(land_at(e.pos), 0.12)


func _on_die(e: Dictionary) -> void:
	_beams.erase(e.id)
	if not sees(e.pos):
		return
	var d: Dictionary = world.Defs.UNITS[e.kind]
	var g := land_at(e.pos)
	var at := g + Vector3(0, (Units.FLY if e.air else 0.0) + e.r * 0.8, 0)
	var r: float = e.r
	if d.has("ghost") or states.mirages.has(e.id):
		puff(Looks.HOOP, at, Vector3.ZERO, 0.3, r + 0.6, 0.35, Looks.tone("blue"))
		for i in some(6):
			puff(Looks.PETAL, at, spread(1.5, 2.0), 0.18, 0.1, 0.7, Looks.tone("blue"), -1.0, 2.0, 5)
		return
	if e.structure:
		_collapse(g, r, d.flesh)
		return
	var mech: bool = "mech" in d.attrs
	match d.flesh:
		"humans", "neutral", "stone":
			if mech:
				burst(at, 0.7 + r * 0.9, "fire")
				_debris(at, g.y, some(5 + r * 6), 3.6, Color(0.5, 0.38, 0.2), 0.1 + r * 0.07, 0.8, 0.0, 1.4)
				if r > 0.9:
					jolt(g, 0.14)
			else:
				puff(Looks.FLASH, at, Vector3.ZERO, 0.4, 0.5, 0.1, Looks.tone("fire"))
				_debris(at, g.y, some(4), 2.4, Color(0.55, 0.42, 0.22), 0.09, 0.0, 0.0, 1.5)
				_dust(g, 5, 0.55)
		"beasts", "blight":
			var tint := Color(0.62, 0.1, 0.06) if d.flesh == "beasts" else Color(0.45, 0.13, 0.55)
			for i in some(10 + r * 9):
				puff(Looks.DROP, at + spread(r * 0.6, 0.2), spread(4.0, 3.8) + Vector3(0, 1.6, 0), _rng.randf_range(0.06, 0.13) + r * 0.03, 0.04, _rng.randf_range(0.45, 0.7), tint, 11.0, 0.7)
			_debris(at, g.y, some(3 + r * 4), 2.8, Color(0.8, 0.72, 0.55) if d.flesh == "beasts" else Color(0.42, 0.32, 0.45), 0.08 + r * 0.05, 0.0, 0.0, 2.2)
			mark(Looks.PUDDLE, g, r * 0.5, r * 1.5 + 0.25, 6.0, Color(tint.r * 0.6, tint.g * 0.6, tint.b * 0.6, 0.85), luck() * TAU)
			if d.flesh == "blight":
				puff(Looks.SMOKE, at, Vector3(0, 1.4, 0), r * 0.7, r * 1.6, 0.9, Color(0.36, 0.18, 0.44, 0.6), -0.6, 2)
		"plants":
			puff(Looks.GLOW, at, Vector3(0, 1.2, 0), r * 1.6, r * 2.4, 0.5, Looks.tone("cyan") * Color(1, 1, 1, 0.7))
			puff(Looks.HOOP, at, Vector3.ZERO, r * 0.4, r * 1.6, 0.3, Looks.tone("cyan") * Color(1, 1, 1, 0.55))
			for i in some(9 + r * 8):
				var leaf := luck() < 0.55
				puff(Looks.PETAL, at, spread(2.4, 3.2) + Vector3(0, 0.8, 0), _rng.randf_range(0.16, 0.26), 0.14, _rng.randf_range(0.8, 1.4), Color(0.35, 0.66, 0.2) if leaf else Looks.tone("pink"), 2.2, 2.0, _rng.randf_range(3, 7))
	if e.air:
		var down := Units.falls(d.art)
		_dust(g, 9, 0.5 + r * 0.8, down)
		_debris(g + Vector3(0, 0.3, 0), g.y, some(3 + r * 4), 2.6, Color(0.4, 0.34, 0.3), 0.1 + r * 0.04, 0.3 if mech else 0.0, down)
		mark(Looks.SCORCH, g, r * 0.9, r * 0.9, 5.0, Color(0.05, 0.04, 0.035, 0.6), luck() * TAU, false, down)
		if r > 1.0:
			jolt(g, 0.16, down)
		light(at, Looks.tone(RACES[d.flesh]), 2.5, 5.0, 0.3)


## Somebody is not there any more, and nobody killed him.
func _on_gone(e: Dictionary) -> void:
	_beams.erase(e.id)
	if units.by_id.has(e.id):
		units.left[e.id] = true
	if not sees(e.pos):
		return
	var d: Dictionary = world.Defs.UNITS[e.kind]
	var at := land_at(e.pos, 0.5 + (Units.FLY if d.air else 0.0))
	if d.flesh == "beasts":
		burst(at, 0.7, "bile")
		return
	var tint := Looks.tone("blue" if d.has("ghost") else "cyan")
	puff(Looks.HOOP, at, Vector3.ZERO, d.r + 0.6, 0.2, 0.35, tint)
	for i in some(7):
		puff(Looks.PETAL, at, spread(1.4, 2.0), 0.17, 0.1, 0.7, tint, -1.0, 2.0, 5)


func _collapse(g: Vector3, r: float, race: String) -> void:
	var tone: String = {"humans": "fire", "beasts": "leaf", "plants": "gold", "blight": "rot"}.get(race, "fire")
	var stuff: Color = {"humans": Color(0.36, 0.33, 0.33), "beasts": Color(0.42, 0.3, 0.2), "plants": Color(0.32, 0.38, 0.16), "blight": Color(0.3, 0.2, 0.32)}.get(race, Color(0.35, 0.3, 0.28))
	for i in 4 if r > 1.2 else 2:
		var at := g + spread(r * 0.75, r * 0.8) + Vector3(0, 0.4, 0)
		burst(at, r * 0.5, tone, i * 0.17)
		_debris(at, g.y, 6, 4.0, stuff, 0.16 + r * 0.04, 0.4 if race == "humans" else 0.0, i * 0.17, 1.5)
	burst(g + Vector3(0, 0.8, 0), r * 1.15, tone, 0.75)
	_debris(g + Vector3(0, 1.0, 0), g.y, 18, 4.5, stuff, 0.2 + r * 0.05, 0.4 if race == "humans" else 0.0, 0.75, 1.5)
	_dust(g, 14, r * 0.95, 0.72)
	mark(Looks.CRACKS, g, r * 1.3, r * 1.5, 9.0, Color(0.05, 0.035, 0.03, 0.85), luck() * TAU, false, 0.7)
	jolt(g, 0.18 + r * 0.06, 0.75)


# --- what abilities and powers send ---

func _on_cast(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if u == null or not (sees(e.pos) or sees(e.to)):
		return
	var a := tip_of(u)
	var tint := Looks.tone(Looks.RACE_TONE[race_of(u)])
	puff(Looks.HOOP, body_of(u), Vector3.ZERO, u.r * 0.6, u.r * 1.8, 0.3, tint)
	if not Looks.CASTS.has(e.a):
		return
	var c: Array = Looks.CASTS[e.a]
	var t: RefCounted = world.unit(e.t)
	var b := body_of(t) if t != null else land_at(e.to, 0.3)
	streak(c[0], a, b, c[2], 0.2 if c[3] > 0.0 else 0.6, Looks.tone(c[1]), c[3])


func _on_beam(e: Dictionary) -> void:
	if not (sees(e.pos) or sees(e.to)):
		return
	var a := _over(e.pos)
	var b := _over(e.to)
	var tint := Color("#" + e.color)
	var w := float(e.wide)
	if w <= 2.0: # a thread that heals or feeds shields, sent anew four times a second
		streak(Looks.BEAM, a, b, 0.12, 0.34, tint * Color(1, 1, 1, 0.8))
		if luck() < 0.5:
			puff(Looks.CROSS if e.color == "b8ff9e" else Looks.SPARK, b + spread(0.3, 0.4), Vector3(0, 1.0, 0), 0.13, 0.1, 0.6, tint, 0, 1)
	elif w < 5.0:
		streak(Looks.BEAM, a, b, 0.26, 0.3, tint)
		puff(Looks.FLASH, b, Vector3.ZERO, 0.7, 0.9, 0.18, tint)
		puff(Looks.HOOP, b, Vector3.ZERO, 0.2, 1.1, 0.3, tint)
	else: # the great cannon
		streak(Looks.BEAM, a, b, 0.75, 0.5, tint)
		streak(Looks.BOLT, a, b, 0.9, 0.4, Color(1, 0.8, 0.5))
		puff(Looks.FLASH, a, Vector3.ZERO, 1.3, 1.6, 0.25, tint)
		boom(b, 1, "fire", 0.05)
		light(a, tint, 6.0, 9.0, 0.4)
		jolt(b, 0.3)


## The body that stands at a place, or a little over the ground.
func _over(p: Vector2) -> Vector3:
	for team in 2:
		for u: RefCounted in world.near(p, 0.05, team):
			if u.pos.distance_squared_to(p) < 0.01:
				return body_of(u)
	return land_at(p, 0.8)


func _on_nuke(e: Dictionary) -> void:
	var g := land_at(e.pos)
	var r: float = e.r
	if not sees(e.pos):
		return
	light(g + Vector3(0, 3, 0), Color(1, 0.85, 0.6), 16.0, r * 2.6, 1.6)
	puff(Looks.GLOW, g + Vector3(0, 2, 0), Vector3.ZERO, r * 1.5, r * 1.8, 0.7, Color(1, 0.9, 0.7))
	puff(Looks.FLASH, g + Vector3(0, 1, 0), Vector3.ZERO, r * 0.7, r * 0.9, 0.3, Looks.tone("gold"))
	for i in 3:
		mark(Looks.SHOCK, g, r * 0.2, r * (1.05 - i * 0.12), 0.7 + i * 0.25, Color(1, 0.8, 0.55), 0, false, i * 0.1)
	for i in 26: # a rolling skirt of fire
		var a := TAU * i / 26.0
		var d := Vector3(cos(a), 0, sin(a))
		puff(Looks.FIRE, g + d * r * 0.15 + Vector3(0, 0.5, 0), d * r * 2.0, 0.8, 1.9, _rng.randf_range(0.8, 1.2), Looks.tone("fire"), -0.4, 2.6, _rng.randf_range(-1, 1))
		puff(Looks.SMOKE, g + d * r * 0.35 + Vector3(0, 0.3, 0), d * r * 1.3, 0.8, 1.8, _rng.randf_range(1.6, 2.4), Color(0.6, 0.5, 0.4, 0.75), -0.2, 2.2, 0.3, 0, 0.25)
	for i in 14:
		var o := spread(r * 0.45, 0.6)
		puff(Looks.FIRE, g + o * 0.4 + Vector3(0, 0.5, 0), o * 1.2, 1.0, 2.4, _rng.randf_range(0.9, 1.5), Looks.tone("fire"), -0.5, 2.0, _rng.randf_range(-1, 1))
	for i in 16: # the stem and the cap
		puff(Looks.FIRE, g + spread(0.7, 0.8), Vector3(0, 3.0 + i * 0.55, 0) + spread(0.5, 0), 0.9, 1.6, 1.0 + i * 0.06, Looks.tone("fire"), 0, 0.9, 0.8)
		var a := TAU * i / 16.0
		puff(Looks.FIRE if i % 2 == 0 else Looks.SMOKE, g + Vector3(cos(a) * 0.6, 4.2, sin(a) * 0.6), Vector3(cos(a) * 3.2, 2.6, sin(a) * 3.2), 0.9, 2.2, 2.2, Looks.tone("fire") if i % 2 == 0 else Color(0.3, 0.24, 0.22, 0.85), -0.4, 1.6, 0.6, 0, 0.3)
	_debris(g + Vector3(0, 0.5, 0), g.y, 40, 8.0, Color(0.25, 0.2, 0.16), 0.28, 1.0)
	mark(Looks.SCORCH, g, r * 0.85, r * 0.85, 25.0, Color(0.03, 0.022, 0.02, 0.9))
	mark(Looks.CRACKS, g, r * 0.7, r * 0.8, 20.0, Color(0.03, 0.02, 0.02, 0.8))
	jolt(g, 1.0)


func _on_blink(e: Dictionary) -> void:
	for p: Vector2 in [e.pos, e.to]:
		if sees(p):
			var g := land_at(p, 0.7)
			puff(Looks.HOOP, g, Vector3.ZERO, 1.0 if p == e.pos else 0.2, 0.15 if p == e.pos else 1.2, 0.28, Looks.tone("night"))
			puff(Looks.FLASH, g, Vector3.ZERO, 0.6, 0.8, 0.14, Looks.tone("night"))
			for i in some(7):
				puff(Looks.PETAL, g, spread(1.8, 2.2), 0.18, 0.1, 0.6, Looks.tone("night"), 1.0, 2.0, 6)
	if sees(e.pos) or sees(e.to):
		streak(Looks.TRACER, land_at(e.pos, 0.7), land_at(e.to, 0.7), 0.3, 0.16, Looks.tone("night"), 2.5)


func _on_mend(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var g := land_at(e.pos)
	mark(Looks.SHOCK, g, 0.3, e.r + 0.6, 0.45, Looks.tone("green"))
	for i in some(5 + e.r * 2):
		puff(Looks.CROSS, g + spread(e.r * 0.8, 0.8) + Vector3(0, 0.4, 0), Vector3(0, 1.5, 0), 0.19, 0.15, _rng.randf_range(0.7, 1.1), Looks.tone("green"), 0, 1, 0, 0, luck() * 0.25)


func _on_fungus(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var g := land_at(e.pos)
	burst(g + Vector3(0, 0.4, 0), maxf(1.0, e.r), "bile")
	mark(Looks.PUDDLE, g, e.r * 0.5, e.r * 1.15, 3.4, Color(0.42, 0.5, 0.1, 0.9), luck() * TAU)


func _on_spray(e: Dictionary) -> void:
	if sees(e.pos) or sees(e.to):
		var a := _over(e.pos)
		var b := _over(e.to)
		streak(Looks.STREAM, a, b, 0.42, 0.42, Looks.tone("bile"))
		for i in some(2):
			puff(Looks.DROP, b + spread(1.0, 0.8), spread(1.0, 1.5), 0.15, 0.06, 0.5, Looks.tone("bile"), 8.0, 1)


func _on_tongue(e: Dictionary) -> void:
	if sees(e.pos) or sees(e.to):
		var from := _over(e.pos)
		for u: RefCounted in world.units:
			if u.d.abilities.has("abduct") and u.pos.distance_to(e.pos) < 0.2 and units.tip_of(u.id) != Vector3.INF:
				from = units.tip_of(u.id)
		streak(Looks.TONGUE, from, land_at(e.to, 0.8), 0.2, 0.5, Color(0.86, 0.24, 0.32))
		_dust(land_at(e.to), 6, 0.6)


func _on_ring(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var g := land_at(e.pos)
	var tint := Color("#" + e.color)
	for i in 3:
		mark(Looks.SHOCK, g, 0.3, e.r, 0.55, tint, 0, false, i * 0.14)
	mark(Looks.POOL, g, e.r, e.r, 0.8, tint * Color(1, 1, 1, 0.45))
	for i in some(14):
		puff(Looks.SPARK, g + spread(e.r * 0.9, 0.2), Vector3(0, 2.6, 0), 0.05, 0.04, 0.7, tint, 0, 0.5, 0, 0.3, luck() * 0.3)


func _on_pod(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if u == null or not sees(e.pos):
		return
	var g := land_at(e.pos)
	var race := race_of(u)
	landing[u.id] = now + POD
	var size: float = 0.75 + u.r * 0.75
	if race == "humans" and brood.pod(u.owner, g + Vector3(-7, 26, -5), g, POD):
		pass
	elif _falls.size() < FALLS:
		_falls.append({"born": now, "from": g + Vector3(-7, 26, -5), "to": g + Vector3(0, size * 0.5, 0), "size": size, "race": race, "life": POD})
	mark(Looks.CLOSING, g, size * 1.7, size * 0.6, POD, Looks.tone(Looks.RACE_TONE[race]) * Color(1, 1, 1, 0.7))
	puff(Looks.FLASH, g + Vector3(0, 0.5, 0), Vector3.ZERO, size, size * 1.3, 0.14, Looks.tone("gold"), 0, 1, 0, 0, POD)
	mark(Looks.SHOCK, g, 0.3, size * 1.9, 0.3, Color(1, 0.88, 0.65, 0.7), 0, false, POD)
	mark(Looks.CRACKS, g, size * 1.2, size * 1.35, 4.0, Color(0.06, 0.04, 0.03, 0.8), luck() * TAU, false, POD)
	_dust(g, 9, size * 0.9, POD)
	_debris(g + Vector3(0, 0.6, 0), g.y, some(9), 4.2, _shell_tint(race), 0.24, 0.35, POD, 1.6)
	light(g, Looks.tone("gold"), 2.5, 5.0, 0.25, POD)
	jolt(g, 0.16, POD)


static func _shell_tint(race: String) -> Color:
	return {"humans": Color(0.62, 0.46, 0.2), "beasts": Color(0.66, 0.5, 0.34), "plants": Color(0.35, 0.55, 0.22)}.get(race, Color(0.5, 0.4, 0.45))


func _on_strike(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var g := land_at(e.pos)
	var r: float = e.r
	match e.tone:
		"fire":
			streak(Looks.SHELL, g + Vector3(-4, 17, -3), g, 0.42, 0.17, Looks.tone("fire"), 5.0)
			burst(g + Vector3(0, 0.3, 0), r, "fire", 0.15)
			jolt(g, 0.16, 0.15)
		"gold":
			if r > 1.2: # a strike of the sun; smaller ones are where the first beam wanders
				streak(Looks.PILLAR, g + Vector3(0, 24, 0), g, r * 0.62, 0.5, Color(1.0, 0.8, 0.35))
				burst(g + Vector3(0, 0.3, 0), r, "gold", 0.06)
				jolt(g, 0.22, 0.06)
			else:
				for i in 2:
					puff(Looks.FIRE, g + spread(0.6, 0.3), Vector3(0, 1.6, 0), 0.4, 0.85, 0.6, Looks.tone("gold"), -0.5, 1, 1)
				puff(Looks.PETAL, g, spread(1.5, 3.5), 0.22, 0.12, 0.9, Looks.tone("gold"), 0, 1, 5)
		_:
			for i in 2:
				var p := g + spread(1.3, 0)
				streak(Looks.GLOB, p + Vector3(-1.5, 13, -1), p, 0.34, 0.24, Looks.tone("bile"), 2.6, i * 0.06)
				puff(Looks.HOOP, p + Vector3(0, 0.2, 0), Vector3.ZERO, 0.2, 0.9, 0.25, Looks.tone("bile"), 0, 1, 0, 0, 0.22 + i * 0.06)
				for k in 4:
					puff(Looks.DROP, p, spread(2.4, 3.2) + Vector3(0, 1, 0), 0.17, 0.06, 0.5, Looks.tone("bile"), 10.0, 1, 0, 0, 0.22 + i * 0.06)


func _on_power(e: Dictionary) -> void:
	var g := land_at(e.pos)
	var tint := Units.OWNERS[mini(e.owner, 3)].lerp(Color.WHITE, 0.25)
	if e.k == "p_dewfall":
		for u: RefCounted in world.units:
			if u.team == 0 and not u.structure and not u.d.has("resource") and u.inside == 0 and sees(u.pos):
				streak(Looks.PILLAR, body_of(u, 0.2) + Vector3(0, 7, 0), body_of(u, 0.2), 0.4, 0.55, Looks.tone("cyan"), 0.0, luck() * 0.25)
		return
	if not sees(e.pos):
		return
	var r := float(world.Defs.POWERS[e.k].get("r", 4.0))
	mark(Looks.CLOSING, g, r * 1.8, r * 0.95, 0.5, tint)
	mark(Looks.POOL, g, r, r, 0.6, tint * Color(1, 1, 1, 0.5))
	light(g + Vector3(0, 2, 0), tint, 3.0, r * 2.0, 0.5)
	match e.k:
		"p_gunships", "p_daybreak": # they come in with a tail of light
			var ship: bool = e.k == "p_daybreak"
			for i in 1 if ship else 5:
				var p := Vector3(e.pos.x, g.y + Units.FLY + 0.8, e.pos.y) + Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * sqrt(i) * 0.9
				streak(Looks.TRACER, p + Vector3(-24, 5, 6), p, 1.5 if ship else 0.55, 0.3, Looks.tone("gold" if ship else "fire"), 14.0, i * 0.05)
				puff(Looks.HOOP, p, Vector3.ZERO, 0.5, 4.2 if ship else 1.8, 0.45, Looks.tone("gold"), 0, 1, 0, 0, 0.24 + i * 0.05)
			if ship:
				puff(Looks.FLASH, Vector3(e.pos.x, g.y + Units.FLY + 1.2, e.pos.y), Vector3.ZERO, 3.2, 3.8, 0.35, Looks.tone("gold"), 0, 1, 0, 0, 0.24)
				jolt(g, 0.5, 0.25)
		"p_moss", "p_field":
			var tone := Looks.tone("bile") if e.k == "p_moss" else Looks.tone("cyan")
			streak(Looks.PILLAR, g + Vector3(0, 20, 0), g, 0.9, 0.7, tone)
			for i in 22:
				puff(Looks.PETAL, g + spread(1.0, 0.4), spread(r * 0.9, 4.0), 0.24, 0.14, _rng.randf_range(0.8, 1.4), tone.lerp(Color(0.4, 0.7, 0.3), luck()), 3.0, 1.4, 5)
			for i in 3:
				mark(Looks.SHOCK, g, 0.4, r * 1.2, 0.8, tone, 0, false, i * 0.18)
		"p_repair":
			streak(Looks.PILLAR, g + Vector3(0, 20, 0), g, 1.2, 0.7, Looks.tone("green"))
			for i in 30:
				puff(Looks.CROSS, g + spread(r * 0.95, 0.5), Vector3(0, 1.3, 0), 0.22, 0.17, 1.2, Looks.tone("green"), 0, 0.6, 0, 0, luck() * 0.9)
		"p_stampede":
			for i in 3:
				mark(Looks.SHOCK, g, 0.5, 9.0, 0.9, Looks.tone("fire"), 0, false, i * 0.2)


func _on_raise(e: Dictionary) -> void:
	if sees(e.pos):
		var u: RefCounted = world.unit(e.u)
		var r: float = u.r if u != null else 1.5
		_dust(land_at(e.pos), 12, r * 0.8)


func _on_built(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var d: Dictionary = world.Defs.UNITS[e.kind]
	var g := land_at(e.pos)
	var tint := Looks.tone(Looks.RACE_TONE[d.flesh])
	mark(Looks.SHOCK, g, d.r * 0.8, d.r * 1.8, 0.5, tint.lerp(Color.WHITE, 0.4))
	_dust(g, 12, d.r * 0.85)
	for i in 12:
		puff({"beasts": Looks.DROP, "plants": Looks.PETAL}.get(d.flesh, Looks.SPARK), g + spread(d.r, d.r), spread(2.0, 3.0), 0.16 if d.flesh != "humans" else 0.06, 0.08, 0.8, tint, 4.0, 1.5, 4, 0.4)


func _on_dig(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var at := land_at(e.pos, 0.5)
	if _at_ore(e.pos):
		puff(Looks.FLASH, at + spread(0.3, 0.1), Vector3.ZERO, 0.16, 0.2, 0.09, Looks.tone("cyan"))
		for i in 2:
			puff(Looks.SPLINTER, at, spread(1.6, 2.2) + Vector3(0, 1, 0), 0.09, 0.06, 0.45, Looks.tone("cyan"), 9.0, 1, 8)
	else: # building or mending
		puff(Looks.FLASH, at, Vector3.ZERO, 0.22, 0.28, 0.1, Color(0.8, 0.9, 1.0))
		for i in 4:
			puff(Looks.SPARK, at, spread(2.6, 2.6), 0.045, 0.03, 0.35, Looks.tone("gold"), 9.0, 1, 0, 0.6)


func _at_ore(p: Vector2) -> bool:
	if _ore.is_empty():
		for u: RefCounted in world.units:
			if u.d.has("resource"):
				_ore[u.pos] = true
		_ore[Vector2.INF] = true
	return _ore.has(p)


func _on_trained(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var u: RefCounted = world.unit(e.u)
	if u == null or landing.has(u.id):
		return
	var race := race_of(u)
	var g := land_at(e.pos, 0.3)
	mark(Looks.SHOCK, g, 0.2, u.r + 0.6, 0.35, Looks.tone(Looks.RACE_TONE[race]) * Color(1, 1, 1, 0.7))
	if race == "beasts": # out of its egg
		burst(g, 0.6, "bile")
		_debris(g, g.y - 0.3, 5, 2.2, Color(0.55, 0.42, 0.3), 0.13)


func _on_known(e: Dictionary) -> void:
	if not sees(e.pos):
		return
	var g := land_at(e.pos, 1.0)
	puff(Looks.HOOP, g, Vector3(0, 1.5, 0), 0.6, 2.4, 0.6, Looks.tone("gold"))
	for i in 10:
		puff(Looks.CHEVRON, g + spread(1.4, 0.8), Vector3(0, 2.2, 0), 0.24, 0.2, 1.0, Looks.tone("gold"), 0, 1, 0, 0, luck() * 0.4)


func _on_grow(e: Dictionary) -> void:
	if sees(e.pos):
		var g := land_at(e.pos)
		streak(Looks.PILLAR, g + Vector3(0, 9, 0), g, 0.5, 0.7, Looks.tone("cyan"))
		mark(Looks.SHOCK, g, 1.6, 0.4, 0.5, Looks.tone("cyan"))


func _on_grew(e: Dictionary) -> void:
	if sees(e.pos):
		_on_known(e)
		mark(Looks.SHOCK, land_at(e.pos), 0.4, 2.6, 0.5, Looks.tone("gold"))


func _on_saved(e: Dictionary) -> void:
	if sees(e.pos):
		var g := land_at(e.pos, 0.6)
		puff(Looks.FLASH, g, Vector3.ZERO, 1.0, 1.3, 0.2, Looks.tone("gold"))
		mark(Looks.SHOCK, g, 0.3, 1.6, 0.4, Looks.tone("gold"))
		streak(Looks.PILLAR, g + Vector3(0, 9, 0), g, 0.6, 0.6, Looks.tone("gold"))


func _on_morph(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if u == null or not sees(e.pos):
		return
	var g := land_at(e.pos)
	match race_of(u):
		"beasts" when u.d.pre == "" and not world.Defs.UNITS.has(u.kind + "_set"): # into another beast, not in or out of the ground
			burst(g + Vector3(0, 0.4, 0), 0.6 + u.r * 0.6, "bile")
		"plants":
			puff(Looks.HOOP, body_of(u), Vector3.ZERO, u.r * 0.5, u.r * 1.9, 0.4, Looks.tone("cyan"))
			for i in 8:
				puff(Looks.PETAL, body_of(u), spread(2, 2), 0.17, 0.12, 0.7, Looks.tone("cyan"), 2.0, 2, 5)
		_:
			_dust(g, 9, u.r * 0.9)


# --- a frame ---

func show_all(w: RefCounted, part: float, all: bool, delta: float) -> void:
	world = w
	reveal = all
	now += delta
	if _every.is_empty():
		_every.assign(_pools())
	for p in _every:
		if p.held:
			p.start()
	zones.show_all(part, delta)
	states.show_all(part, delta)
	brood.show_all(w, delta)
	_show_shots(part)
	_show_beams(delta)
	_show_falls()
	for p in _every:
		p.show_now(now)
	bars.show_all(w, units, cam)
	moss.show_all(w, now, delta)
	for i in LIGHTS:
		var l: Dictionary = _lit[i]
		var k: float = (now - l.born) / maxf(l.life, 0.001)
		var on := k >= 0.0 and k < 1.0
		_lights[i].visible = on
		if on:
			_lights[i].light_energy = l.power * (1.0 - k) * (1.0 - k)
	_shake(delta)


func _show_beams(delta: float) -> void:
	for id: int in _beams.keys():
		var o: Dictionary = _beams[id]
		var u: RefCounted = world.unit(id)
		var t: RefCounted = world.unit(o.t)
		if u == null or t == null or world.tick > o.until or u.hp <= 0.0 or t.hp <= 0.0:
			_beams.erase(id)
			continue
		if not (sees(u.pos) or sees(t.pos)):
			continue
		var b := body_of(t)
		streak_now(Looks.BEAM, tip_of(u), b, o.w, o.tone, 0.0, 0.5)
		puff_now(Looks.GLOW, b, 0.75 + 0.15 * sin(now * 40.0), o.tone, 0.0)
		if luck() < delta * 16.0:
			puff(Looks.SPARK, b, spread(3.4, 3.0), 0.05, 0.03, 0.3, o.tone, 6.0, 1.0, 0, 0.6)


func _show_falls() -> void:
	var keep: Array = []
	for f: Dictionary in _falls:
		var k: float = (now - f.born) / f.life
		if k >= 1.0:
			continue
		keep.append(f)
		if k < 0.0:
			continue
		var at: Vector3 = f.from.lerp(f.to, k * k * 0.35 + k * 0.65)
		var up: Vector3 = (f.from - f.to).normalized()
		var side := up.cross(Vector3.FORWARD).normalized()
		solids.put(Transform3D(Basis(side, up, side.cross(up)).scaled(Vector3.ONE * f.size), at), Color(0, 0, 0.5, 0), _shell_tint(f.race))
		_fall_tail(at + up * 6.0, at, f)
	_falls = keep
	for id: int in landing.keys():
		var u: Variant = units.by_id.get(id)
		if now >= landing[id] or u == null:
			landing.erase(id)
			if u != null:
				u.n.visible = true
		else:
			u.n.visible = false


func _fall_tail(a: Vector3, b: Vector3, f: Dictionary) -> void:
	streak_now(Looks.SHELL if f.race == "humans" else Looks.TRACER, a, b, f.size * 0.42, Looks.tone(Looks.RACE_TONE[f.race]))


func _shake(delta: float) -> void:
	var keep: Array = []
	for l: Array in _later:
		if now >= l[0]:
			_jolt = maxf(_jolt, 0.0) + l[1]
		else:
			keep.append(l)
	_later = keep
	_jolt = minf(_jolt, 1.0) * exp(-6.5 * delta)
	if _jolt < 0.004 or not shake:
		_jolt = 0.0
	# the lens moves, not the camera, so nothing that is clicked shifts for good
	cam.h_offset = sin(now * 61.0) * _jolt * 0.32
	cam.v_offset = sin(now * 73.0 + 1.0) * _jolt * 0.32


## What is held of things that end, for the check that nothing piles up.
func count() -> Dictionary:
	return {"shots": _shots.size(), "beams": _beams.size(), "falls": _falls.size(), "later": _later.size(), "landing": landing.size(), "mirages": states.mirages.size(), "left": units.left.size(), "eggs": brood.eggs.size(), "pods": brood.pods.size(), "nodes": get_child_count() + brood.get_child_count()}
