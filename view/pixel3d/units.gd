extends Node3D
## Everybody as a sprite, with what view/units3d.gd offers the effects, the marks and the HUD. `by_id` has a bare node each
## that only says where he is and how he is changed; `finish` turns them all into one batch, after the effects had their say.

const Atlas := preload("res://view/pixel3d/atlas.gd")
const Batch := preload("res://view/pixel3d/batch.gd")
const Crowd := preload("res://view/pixel3d/crowd.gd")
const Ground := preload("res://view/ground.gd")
const Views := preload("res://view/pixel3d/views.gd")
const Defs := preload("res://sim/defs.gd")
const Units := preload("res://view/units3d.gd")
const Unit := preload("res://sim/unit.gd")
const OWNERS := Units.OWNERS
const TEAMS: Array[Color] = [Color("2b7bff"), Color("2fd06a"), Color("ff3b28"), Color("8a8a92")]
const LOOKS := {"stasis": 4.0, "mirage": 5.0}
const MANY := 3072
const T := 1.0 / 24.0
const FLY := Units.FLY

var ground: Ground
var tone := 1.0
var left := {}
var hushed := {}
var by_id := {}
var materials: Array[ShaderMaterial] = []
var marks: ShaderMaterial
var heights: ImageTexture
var batch := Batch.new(MANY)
var count := 0
var hover := 0 # who is under the pointer
var up := 1.35 # how much taller a sprite is drawn than it is
var ghost := {} # a building that is being placed: {d, at, ok}
var extra: Array = [] # calls that put more into the batch: eggs, larvae, pods
var thud := Callable() # called when somebody big hits the ground: (place, radius)

static var _kinds := {} # sheet and form -> foot and height of who shows his side
var _mm := Batch.empty(MANY)
var _fallen: Array[Dictionary] = []
var covered := {} # cells behind something tall that stands on the land
var _houses: Array[Vector4] = [] # buildings: where they stand, half as wide and as deep as they hide
var _tick := 0
var _now := 0.0


func _init(g: Ground, tops: ImageTexture) -> void:
	ground = g
	heights = tops
	for i: Node3D in Batch.nodes(_mm, self, true):
		add_child(i)
	if Batch.lines:
		var crowd := Crowd.new(_mm)
		crowd.name = "crowd"
		add_child(crowd)
		for m in materials:
			m.set_shader_parameter("crowd", crowd.get_texture())
			m.set_shader_parameter("crowded", 1.0)


func _exit_tree() -> void:
	for o: Dictionary in by_id.values():
		o.n.free()
	by_id.clear()


func show_all(world: RefCounted, part: float, reveal: bool, delta: float) -> void:
	_tick = world.tick
	_now = world.tick + part
	var here := {}
	for u: Unit in world.units:
		var still: bool = u.structure or u.d.has("resource")
		if u.inside != 0 or u.hidden > 0.0 or not (reveal or u.team == 0 or (world.known_at(u.pos) if still else world.can_see(0, u))):
			continue
		here[u.id] = true
		_one(u, part, delta)
	for id: int in by_id.keys():
		if here.has(id):
			continue
		var o: Dictionary = by_id[id]
		if left.has(id):
			left.erase(id)
		elif world.unit(id) == null and not o.gone and o.f != null:
			_fall(o)
		o.n.free()
		by_id.erase(id)


func _drop(id: int) -> void:
	by_id[id].n.free()
	by_id.erase(id)


func _one(u: Unit, part: float, delta: float) -> void:
	var o: Dictionary = by_id.get(u.id, {})
	if o.is_empty() or o.owner != u.owner or o.art != u.d.art:
		if not o.is_empty():
			o.n.free()
		o = {"n": Node3D.new(), "u": u, "owner": u.owner, "art": u.d.art, "gone": u.d.has("resource") or u.d.has("ghost"), "changed": false, "play": null, "sprite": null, "shown": true, "meshes": [],
			"left": cos(u.face) < 0.0, "way": 0.0, "y": 0.0, "fresh": true, "set": -99.0, "done": -99.0, "pack": false, "hp": u.hp, "ouch": -99.0, "cd": INF, "ready": 0.0, "f": null, "view": "", "turn": 0}
		by_id[u.id] = o
		if u.d.has("resource"):
			var fs: Array = Atlas.sheets["prop/ore" if u.d.resource == "ore" else "prop/vent"]
			o.f = fs[u.id % fs.size()]
			o.kind = u.kind
			o.air = false
			o.n.position = Vector3(u.pos.x, ground.height_at(u.pos), u.pos.y)
			return
		_wear(o, u)
	if u.d.has("resource"):
		return
	if o.kind != u.kind: # folds out or up
		_wear(o, u)
		if _now - o.done > 40.0:
			o.set = _now
			o.pack = u.d.pre == ""
	var p := u.was.lerp(u.pos, part)
	var y := ground.height_at(p) if ground.cell(floori(p.x), floori(p.y)) != 0 or not u.air else float(o.y)
	o.y = y if o.fresh or not u.air else lerpf(o.y, y, 1.0 - exp(-5.0 * delta))
	o.fresh = false
	o.way += u.was.distance_to(u.pos) * delta * 20.0
	_face(o, u)
	o.f = _frame(u, o, _now)
	var n: Node3D = o.n
	n.position = Vector3(p.x, o.y + height_of(o, u, _now - 1.0), p.y)
	if u.hp < o.hp - 0.5 and _now - o.ouch > 12.0:
		o.ouch = _now
	o.hp = u.hp


## To which side he looks, and his sheet for the way he faces.
func _face(o: Dictionary, u: Unit) -> void:
	var c := cos(u.face)
	if absf(c) > 0.12:
		o.left = c < 0.0
	var v := Views.pick(u.d.art, u.face, o.view)
	if v != o.view:
		o.view = v
		var sheet := Views.sheet(u.d.art, u.d.scale, v)
		o.frames = Atlas.sheets[sheet]
		o.clips = Views.clips(u.d.art, u.d.pre, v)
		o.foot = Views.foot(sheet, u.d.pre, u.d.art, v)
	o.turn = Views.turn(o.clips, u.face)


func height_of(_o: Dictionary, u: Unit, tick: float) -> float:
	if not u.channel.is_empty():
		var to: String = Defs.ABILITIES[u.channel.a].get("to", "")
		if to != "" and Defs.UNITS[to].air != u.air:
			var k := clampf((tick - u.channel.from) / maxf(1.0, u.channel.end - u.channel.from), 0.0, 1.0)
			return FLY * smoothstep(0.0, 1.0, 1.0 - k if u.air else k)
	return FLY if u.air else 0.0


# --- what others ask ---

static func falls(_art: String) -> float:
	return 0.6


## In metres of a world where what stands is drawn taller, so that what is put over a head is over it.
func tall(u: RefCounted) -> float:
	var o: Variant = by_id.get(u.id)
	if o == null or not o.has("high"):
		return (u.r * 1.8 + 0.2) * up
	return o.high * T * up


func top_of(u: RefCounted, over: float, _cam: Camera3D) -> Vector3:
	return by_id[u.id].n.position + Vector3(0, tall(u) + over, 0)


func tip_of(id: int) -> Vector3:
	var o: Variant = by_id.get(id)
	if o == null or not o.has("frames"):
		return Vector3.INF
	var u: Unit = o.u
	var tip := Views.tip(u.d.art, u.d.pre, o.view, o.turn)
	var k: float = u.d.scale
	return o.n.position + Vector3((-1.0 if o.left else 1.0) * float(tip[0]) * T * k, maxf(0.1, (o.foot - float(tip[1]) * k) * T * up), u.r * 0.3)


## The body of a unit on the screen: x, y and radius.
func body(u: RefCounted, cam: Camera3D, least: float) -> Vector3:
	var o: Variant = by_id.get(u.id)
	var p: Vector3 = o.n.position if o != null else Vector3(u.pos.x, ground.height_at(u.pos) + (FLY if u.air else 0.0), u.pos.y)
	var at := cam.unproject_position(p + Vector3(0, tall(u) * 0.42, u.r * 0.3))
	var edge := cam.unproject_position(p + Vector3(u.r * 1.15 + 0.12, tall(u) * 0.42, u.r * 0.3))
	return Vector3(at.x, at.y, maxf(at.distance_to(edge), least))


## A building or a patch as it is drawn.
func outline(u: RefCounted, cam: Camera3D) -> PackedVector2Array:
	var o: Variant = by_id.get(u.id)
	var y: float = ground.height_at(u.pos)
	var foot := cam.unproject_position(Vector3(u.pos.x, y, u.pos.y + (_back(u) if u.structure else 0.5)))
	var px: float = cam.texel()
	var f: Array = o.f if o != null and o.f != null else [0, 0, 60, 60, -30, 0]
	var w: float = f[2] * px * 0.45
	return PackedVector2Array([foot + Vector2(-w, 0), foot + Vector2(-w, -f[3] * px * 0.92), foot + Vector2(w, -f[3] * px * 0.92), foot + Vector2(w, 0)])


## Nothing here is made of meshes.
func _dress(_n: Node, _owner: int) -> void:
	pass


# --- which picture ---

func _wear(o: Dictionary, u: Unit) -> void:
	var sheet := Views.sheet(u.d.art, u.d.scale, "side")
	var key: String = sheet + "|" + u.d.pre
	if not _kinds.has(key):
		var idle: Array = Atlas.sheets[sheet][Views.clips(u.d.art, u.d.pre, "side").idle[0][0]]
		_kinds[key] = idle[3] * 0.86
	o.kind = u.kind
	o.air = u.air
	o.big = u.structure
	o.high = _kinds[key]
	o.view = ""


func _frame(u: Unit, o: Dictionary, now: float) -> Array:
	var fs: Array = o.frames
	var a: Dictionary = o.clips
	var fold: Array = a.set
	if not fold.is_empty():
		if not u.channel.is_empty(): # as long as the change takes
			var to: String = Defs.ABILITIES[u.channel.a].get("to", "")
			if to != "" and Defs.UNITS[to].art == u.d.art:
				var k := clampf((now - 1.0 - u.channel.from) / maxf(1.0, u.channel.end - u.channel.from), 0.0, 0.999)
				o.done = now # and none again when it is done
				return fs[fold[0] + int((k if u.d.pre == "" else 1.0 - k) * fold[1])]
		if now - o.set < fold[1] * 2.0:
			var k := int((now - o.set) / 2.0)
			return fs[fold[0] + (fold[1] - 1 - k if o.pack else k)]
	var turn: int = o.turn
	var since := now - u.fire_tick
	if since < 60.0 and u.armed or u.d.has("worker") and since < 14.0:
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
		if u.tgt != 0 and not u.moving:
			if not wind.is_empty() and wait < wind[1] * 1.8:
				return fs[wind[0] + clampi(wind[1] - 1 - int(wait / 1.8), 0, wind[1] - 1)]
			var stand: Array = a.hold[turn] if not a.hold[turn].is_empty() else a.rest[turn]
			if not stand.is_empty():
				return fs[stand[0] + int(now / 3.0) % stand[1]]
	if u.d.has("worker") and since < 14.0 and not u.moving and not a.work[turn].is_empty():
		return fs[a.work[turn][0] + int(now / 2.0) % a.work[turn][1]]
	var cast: Array = a.cast[turn]
	if not cast.is_empty() and now - u.cast_tick < cast[1] * 2.0:
		return fs[cast[0] + clampi(int((now - u.cast_tick) / 2.0), 0, cast[1] - 1)]
	if u.moving:
		var walk: Array = a.run[turn] if not a.run[turn].is_empty() and u.m_speed > 1.4 else a.walk[turn]
		if not walk.is_empty(): # by the way gone, so that feet do not slide
			if u.air:
				return fs[walk[0] + int(now / 2.0) % walk[1]]
			var stride: float = 0.55 + fs[0][2] * T * 0.45
			return fs[walk[0] + int(o.way / stride * walk[1]) % walk[1]]
	var idle: Array = a.idle[turn]
	return fs[idle[0] + int((now + u.id * 7) / 4.0) % idle[1]]


# --- the end ---

## How somebody goes down: he falls over, comes down from the sky, breaks up or sinks into the ground.
func _fall(o: Dictionary) -> void:
	var u: Unit = o.u
	var race: String = u.d.race
	var how := "topple"
	if u.structure:
		how = "sink"
	elif race == "plants" and not o.air:
		how = "wilt"
	elif "mech" in u.d.attrs and not o.air and u.r > 0.6:
		how = "wreck"
	elif o.air:
		how = "drop"
	elif u.r > 0.8:
		how = "giant"
	_fallen.append({"f": o.f, "art": o.art, "at": o.n.position, "ground": o.y, "left": o.left, "team": TEAMS[mini(u.owner, 3)], "foot": o.foot, "r": u.r, "t": _now, "how": how, "mech": "mech" in u.d.attrs, "back": _back(u), "hit": false,
		"fall": Views.death(u.d.art) if u.d.scale == 1.0 else [], "way": -1.0 if race != "beasts" else 1.0, "h": o.high})


const LASTS := {"topple": 52.0, "giant": 80.0, "drop": 60.0, "wreck": 110.0, "wilt": 16.0, "sink": 26.0}


const DEAD := -0.02 # a radius that leaves no mark, but counts as a body: nobody's outline shows through


func _show_fallen() -> void:
	for i in range(_fallen.size() - 1, -1, -1):
		var d: Dictionary = _fallen[i]
		var t: float = _now - d.t
		var life: float = LASTS[d.how]
		if t < 0.0 or t >= life or batch.n > MANY - 60:
			_fallen.remove_at(i)
			continue
		var at: Vector3 = d.at + Vector3(0, 0, d.back)
		var lean := 0.0
		var state := 0.0
		var air := 0.0
		var f: Array = d.f
		var end := clampf((t - life + 12.0) / 12.0, 0.0, 1.0) # it goes at last
		if not d.fall.is_empty(): # he has one drawn
			batch.add(Atlas.sheets[d.fall[0]][d.fall[1] + mini(int(t / 2.0), d.fall[2] - 1)], Vector3(at.x, d.ground, at.z), d.left, Color(0.05, 0.04, 0.07), d.fall[3], DEAD, 0.0, 0.12, 0.35 if t < 1.5 else -maxf(end, 0.0), d.back, (d.at.y - d.ground) * (1.0 - minf(1.0, t * t / 64.0))) # whoever flew comes down in its first four frames
			if t > d.fall[2] * 1.4 and not d.hit:
				d.hit = true
				if d.r > 0.8 and thud.is_valid():
					thud.call(d.at, d.r)
			continue
		match d.how:
			"topple", "giant":
				var slow := 7.0 if d.how == "topple" else 15.0
				var wait := 0.0 if d.how == "topple" else 5.0
				var k := clampf((t - wait) / slow, 0.0, 1.0)
				lean = d.way * snappedf(k * k * 1.5, 0.125)
				if k >= 1.0 and t < wait + slow + 3.0: # bounces off the ground
					lean = d.way * 1.375
				if wait > 0.0 and t < wait:
					at.x += (1.0 if int(t) % 2 == 0 else -1.0) * T
				if k >= 1.0 and not d.hit:
					d.hit = true
					if d.how == "giant" and thud.is_valid():
						thud.call(d.at + Vector3((1.0 if d.left else -1.0) * -d.way * d.h * T * 0.5, 0, 0), d.r)
				if t < 2.0:
					state = 0.35
			"drop":
				var down := Units.falls(d.art) * 20.0
				var k := clampf(t / down, 0.0, 1.0)
				air = (d.at.y - d.ground) * (1.0 - k * k)
				lean = -snappedf(k * 0.75, 0.125) if k < 1.0 else 0.5
				state = (3.0 if d.mech else 0.0) if t > 3.0 else 0.4
				if k >= 1.0:
					at.y = d.ground
					f = _sunk(f, d.h * 0.28)
			"wreck":
				state = 0.5 if t < 2.0 else 3.0
				f = _sunk(f, 0.0 if t < 2.0 else d.h * 0.22)
			"wilt":
				state = 0.3 if t < 2.0 else -clampf((t - 2.0) / 14.0, 0.01, 1.0)
			"sink":
				at.x += (1.0 if int(t) % 2 == 0 else -1.0) * T * (1.0 if t > 4.0 else 0.0)
				f = _sunk(f, d.h * smoothstep(0.1, 1.0, t / life))
				state = 3.0 if t > 12.0 else 0.0
		if end > 0.0 and d.how != "wilt" and d.how != "sink":
			f = _sunk(f, d.h * end * 0.5) if lean == 0.0 else f
			state = -maxf(end, 0.01) if lean != 0.0 else state
		at.y = d.ground
		batch.add(f, at, d.left, Color(0.05, 0.04, 0.07), d.foot, DEAD, lean, 0.12, state, d.back, air)


## A frame without its lowest rows: what stands in the ground by so much.
static func _sunk(f: Array, by: float) -> Array:
	var n := clampf(floorf(by), 0.0, f[3] - 1.0)
	return [f[0], f[1], f[2], f[3] - n, f[4], f[5] + n]


# --- into the batch ---

static func _back(u: Unit) -> float:
	return u.r * (0.5 if u.structure else 0.3)


## Whether a landmark or a building stands before a place, so near that it hides it.
func _behind(at: Vector3) -> bool:
	if covered.has(Vector2i(floori(at.x), floori(at.z))):
		return true
	for g in _houses:
		var d := g.y - at.z
		if d > -0.3 and d < g.w and absf(g.x - at.x) < g.z:
			return true
	return false


func finish() -> void:
	batch.n = 0
	if batch.a.size() != MANY * Batch.FLOATS:
		batch.a.resize(MANY * Batch.FLOATS)
	_houses.clear()
	for o: Dictionary in by_id.values():
		if o.has("high") and o.u.structure:
			_houses.append(Vector4(o.n.position.x, o.n.position.z, o.f[2] * T * 0.42, o.high * T / 0.743 + o.u.r))
	for id: int in by_id:
		if batch.n > MANY - 400:
			break
		var o: Dictionary = by_id[id]
		var n: Node3D = o.n
		var u: Unit = o.u
		if u.d.has("resource"):
			var ore: bool = u.d.resource == "ore"
			batch.add(o.f, n.position + Vector3(0, 0, 0.35 if ore else 0.7), id % 3 == 0, Color(0.02, 0.03, 0.08), 0.0, 0.0, 0.0, 0.3, 6.0 if id == hover else 0.0, 0.2)
			continue
		if not n.visible or n.scale.x < 0.05:
			continue
		var back := _back(u)
		var f: Array = o.f
		var state := 6.0 if id == hover else 0.0
		if _now - o.ouch < 1.2:
			state = 0.25 if u.r < 0.8 else 0.1
		var foot: float = o.foot
		if u.structure and u.built < 1.0:
			state = -2.0 - clampf(0.8 - u.built * 0.8, 0.01, 0.8)
		elif n.scale.x < 0.98:
			state = -2.0 - clampf(0.8 - n.scale.x * 0.8, 0.01, 0.8)
		var tint: Color = TEAMS[mini(u.owner, 3)]
		var look: String = o.get("look", "")
		if LOOKS.has(look):
			state = LOOKS[look]
		elif look != "":
			tint = Color(tint.lerp(Color(1, 0.3, 0.2), 0.6) if look == "seen" else tint, 0.5)
		var over: float = maxf(0.0, n.position.y - o.y) if not u.structure else 0.0
		var at := Vector3(n.position.x, o.y, n.position.z + back)
		if ground.cell(floori(at.x), floori(at.z)) != 0 and not u.air:
			at.y = ground.height_at(Vector2(at.x, at.z))
		if over > 0.5 and u.air:
			over += roundf(sin(_now * 0.12 + id) * 1.6) * T
		var r: float = u.r + (100.0 if u.structure else (200.0 if u.air and over > 0.5 else 0.0))
		if not u.structure and not u.air:
			if u.r < 0.7 and _behind(at):
				r += 20.0
			if hushed.has(id):
				r = -r
		batch.add(f, at, o.left, tint, foot, r, n.rotation.x * 0.6 if u.lifted else 0.0, 0.12 + maxf(u.r * 0.5, 1.0 - u.r * 0.8), state, back, over)
	_show_fallen()
	for c: Callable in extra:
		c.call(batch)
	if not ghost.is_empty():
		var d: Dictionary = ghost.d
		var sheet := Atlas.sheet(d)
		var f: Array = Atlas.sheets[sheet][int((Atlas.info[d.art].anims.get(d.pre + "idle", Atlas.info[d.art].anims.idle))[0])]
		batch.add(f, ghost.at + Vector3(0, 0, d.r * 0.5), false, Color(Color("50ff70") if ghost.ok else Color("ff4030"), 0.5), Atlas.foot(sheet, d.pre), 0.0, 0.0, 0.6, 6.0, 0.0)
	if batch.a.size() > MANY * Batch.FLOATS:
		batch.a.resize(MANY * Batch.FLOATS)
	count = mini(batch.n, MANY)
	_mm.buffer = batch.a
	_mm.visible_instance_count = count
