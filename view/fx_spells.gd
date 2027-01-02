extends RefCounted
## What leaves the body of who casts: flight, impact, areas, and the sign on whom a spell holds. Painted: clear shapes in four flat tones.
## This is the kit, and who hears what; the spells are in view/spells/<faction>.gd: cast_<ability>(s, u, e), done_<ability> when a long cast
## is through, broke_<ability>, held_<ability> each frame while it lasts, zone_<kind> and over_<kind> for an area, area_<kind> each frame.
## docs/effects.md, Spells.

const Pool := preload("res://view/fx_pool.gd")
const Looks := preload("res://view/fx_looks.gd")

# the films of tools/fx_painted/films.py
const FILMS: Array[String] = ["blast", "puff", "flame", "splash", "star", "swirl", "ring", "splat", "orb", "spurt", "cut", "claw", "dirt", "tear"]
const BLAST := 0
const PUFF := 1
const FLAME := 2
const SPLASH := 3
const STAR := 4
const SWIRL := 5
const RING := 6
const SPLAT := 7
const ORB := 8
const SPURT := 9
const CUT := 10
const CLAW := 11
const DIRT := 12
const TEAR := 13
# how a film stands
const FACE := 0.0
const ALONG := 1.0
const FLAT := 2.0
# shapes of spell_ground.gdshader
const WAVE := 0
const RAYS := 1
const CRACKS := 2
const BURNT := 3
const PETALS := 4
const COG := 5
const SLASH := 6
const CLAWS := 7
const LIGHT := 8
const WREATH := 9
const WET := 10
const HOLE := 11
const MAW := 12
const PLATES := 13
const ROOTS := 14
const EYE := 15
const CORONA := 16
const LID := 17
const WEB := 18
const GILLS := 19
# paints of spell_tones.gdshaderinc
const PAINTS: Array[String] = ["blue", "fire", "steam", "bone", "bile", "dust", "leaf", "petal", "sun", "rot", "smoke", "dew", "night", "blood", "earth", "mire", "ice", "coral", "hunger", "gaze", "ivory", "spore", "humus"]
const BLUE := 0
const FIRE := 1
const STEAM := 2
const BONE := 3
const BILE := 4
const DUST := 5
const LEAF := 6
const PETAL := 7
const SUN := 8
const ROT := 9
const SMOKE := 10
const DEW := 11
const NIGHT := 12
const BLOOD := 13
const EARTH := 14
const MIRE := 15
const ICE := 16
const CORAL := 17
const HUNGER := 18 # black, red and ember: the Long Hunger alone
const GAZE := 19 # teal: the Regard
const IVORY := 20
const SPORE := 21 # acid green: Underneath
const HUMUS := 22
const OF_RACE := {"humans": BLUE, "beasts": BONE, "plants": LEAF, "blight": ROT, "neutral": BONE, "stone": BONE}

# What the sim tells in the tick of a cast, a finished cast or an ended area, which the spell draws itself
const TAKES := {
	"blink": ["blink"], "blink_dark": ["blink"], "roar": ["ring"], "fungus": ["fungus"], "nuke": ["nuke"], "yamato": ["beam", "boom"], "yamato_free": ["beam", "boom"],
	"snipe": ["beam"], "slam": ["boom"], "doom": ["boom"], "call_pack": ["ring"], "charge": ["boom"], "trap": ["boom"], "nova": ["boom"], "bile": ["boom"],
	"corrode": ["boom"], "blackout": ["boom"], "jump": ["blink", "boom"], "p_standard": ["ring"], "devour": ["mend"], "gum": ["fungus"], "transfuse": ["mend"], "dominate": ["beam"], "abduct": ["tongue"],
	"plague": ["boom"], "backfire": ["boom"], "recall": ["ring"], "p_field": ["built"],
}

static var _films: Texture2DArray

var fx: Node3D
var air: Pool
var air_now: Pool
var stains: Pool ## films that lie on the land for long
var floor_: Pool
var floor_now: Pool
var strokes: Pool
var strokes_now: Pool
var bodies := {} # mesh -> pool
var who: Array[GDScript] = []
const OUT_OF := {"ring_dock": [Vector3(0, 1.66, -0.14), Vector3(0, 0.69, 0.72)]} # where the ring is, from the foot of the house, and where it looks
var flying := {} # unit -> {from, to, born, life, high}: bodies that the sim has moved at once and one sees go

var _calls := {} # name of a function -> the file that has it
var _mine: Array = [] # [events, place, place] of this tick
var _casts: Array = [] # {u, c, a}: long casts under way
var _zones: Array = []
var _stands: Array = [] # {mesh, paint, at, basis, born, life, grow, glow, sink}
var _veins := {} # unit -> {k, seen, was, then}
var _was := 0 # the tick that was heard last


func _init(f: Node3D) -> void:
	fx = f
	var Bodies: GDScript = load("res://view/spells/bodies.gd")
	var quad := QuadMesh.new()
	var flat := PlaneMesh.new()
	flat.size = Vector2.ONE
	flat.subdivide_width = 7
	flat.subdivide_depth = 7
	floor_ = Pool.new(flat, "spell_ground", 384, false, 1)
	stains = Pool.new(quad, "spell_air", 160, false, 0)
	floor_now = Pool.new(flat, "spell_ground", 192, true, 1)
	strokes = Pool.new(quad, "spell_stroke", 768, false, 5)
	strokes_now = Pool.new(quad, "spell_stroke", 384, true, 5)
	air = Pool.new(quad, "spell_air", 512, false, 4)
	air_now = Pool.new(quad, "spell_air", 128, true, 4)
	for p: Pool in [air, air_now, stains]:
		p.mat.set_shader_parameter("films", films())
	stains.mat.set_shader_parameter("lies", true)
	for n: String in Bodies.ALL:
		bodies[n] = Pool.new(Bodies.get_mesh(n), "spell_body", 96, true, 3 if n in ["ice", "bee", "leaf"] else 0) # ice lets the land through: after what lies there
	for n: String in ["humans", "beasts", "plants", "blight", "states", "leaders", "hunger", "regard", "underneath"]:
		who.append(load("res://view/spells/%s.gd" % n))
	for g in who:
		for m: Dictionary in g.get_script_method_list():
			_calls[m.name] = g


func pools() -> Array:
	return [stains, floor_, floor_now, strokes, strokes_now, air, air_now] + bodies.values()


## Those that lie in the fog of war.
func in_fog() -> Array[ShaderMaterial]:
	return [stains.mat, floor_.mat, floor_now.mat]


static func films() -> Texture2DArray:
	if _films == null:
		var all: Array[Image] = []
		for n in FILMS:
			var i := Image.new()
			i.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://art3d/fx/painted/%s.webp" % n))
			i.convert(Image.FORMAT_RGB8)
			i.generate_mipmaps()
			all.append(i)
		_films = Texture2DArray.new()
		_films.create_from_images(all)
	return _films


# --- the kit ---

## A film. `cold` is the paint of what has burnt out, for a blast and a spurt.
func film(which: int, paint: int, at: Vector3, s0: float, s1: float, life: float, wait := 0.0, way := Vector3.ZERO, stands := FACE, angle := 0.0, drag := 2.0, fall := 0.0, cold := SMOKE, tint := Color.WHITE) -> void:
	air.put(Transform3D(way, Vector3(s0, s1, fall), Vector3(angle, drag, stands), at), Color(fx.now + wait, life, which + 16 * paint + 512 * cold, fx.luck()), tint)


## One picture of a film for one frame: p is how far along it is, seed_ over a half turns it round.
func film_now(which: int, paint: int, at: Vector3, r: float, p: float, seed_ := 0.0, tint := Color.WHITE) -> void:
	air_now.put(Transform3D(Vector3.ZERO, Vector3(r, r, 0), Vector3(0, 2.0, FACE), at), Color(fx.now - p * 100.0, 100.0, which + 16 * paint + 512 * SMOKE, seed_), tint)


## The beat of a blow: for a tenth of a second the brightest thing there is, and its light on the land.
func flash(at: Vector3, r: float, paint: int, wait := 0.0) -> void:
	fx.puff(fx.Looks.GLOW, at, Vector3.ZERO, r * 1.1, r * 1.3, 0.11, color(paint).lerp(Color.WHITE, 0.45), 0, 1, 0, 0, wait)
	film(STAR, paint, at, r * 0.7, r * 0.9, 0.13, wait, Vector3.ZERO, FACE, fx.luck() * TAU)
	var g: Vector3 = fx.land_at(Vector2(at.x, at.z))
	if at.y - g.y < 2.2: # from high up it would be a spot that belongs to nobody
		lay(LIGHT, paint, g, r * 1.9, r * 2.0, 0.30, 9.0, wait)


## A pool of something thick that dries up at its end.
func stain(paint: int, g: Vector3, r: float, life: float, turn := 0.0, wait := 0.0, tint := Color(0.82, 0.82, 0.82, 0.92)) -> void:
	stains.put(Transform3D(Vector3.ZERO, Vector3(r, r, 0), Vector3(turn, 2.0, FLAT), g + Vector3(0, 0.04, 0)), Color(fx.now + wait, life, SPLAT + 16 * paint, fx.luck()), tint)


## Something flat on the land. `r1` is as far as it reaches.
func lay(shape: int, paint: int, at: Vector3, r0: float, r1: float, life: float, parts := 9.0, wait := 0.0, turn := 0.0, tint := Color.WHITE, spin := 0.0, level := false) -> void:
	floor_.put(Transform3D(Vector3(r0, r1, turn), Vector3(parts, float(level), 0), Vector3(spin, 0, 0), at), Color(fx.now + wait, life, shape + 32 * paint, fx.luck()), tint)


## The same for one frame; p is how far along it is.
func lay_now(shape: int, paint: int, at: Vector3, r: float, p: float, parts := 9.0, turn := 0.0, tint := Color.WHITE, seed_ := 0.5, level := false) -> void:
	floor_now.put(Transform3D(Vector3(r, r, turn), Vector3(parts, float(level), 0), Vector3.ZERO, at), Color(fx.now - p * 100.0, 100.0, shape + 32 * paint, seed_), tint)


## A stroke of the brush. kind 0 is plain, 1 rough, 2 a stream, 3 a piece of a longer one; `drawn` the seconds until it has come to its end.
func stroke(paint: int, a: Vector3, b: Vector3, w0: float, w1: float, life: float, wait := 0.0, kind := 0, drawn := 0.0, core := 0.0, tint := Color.WHITE) -> void:
	strokes.put(Transform3D(b - a, Vector3(w0, w1, drawn), Vector3(kind, core, 0), a), Color(fx.now + wait, life, paint, fx.luck()), tint)


func stroke_now(paint: int, a: Vector3, b: Vector3, w0: float, w1: float, kind := 0, core := 0.0, tint := Color.WHITE, seed_ := 0.5) -> void:
	strokes_now.put(Transform3D(b - a, Vector3(w0, w1, 0), Vector3(kind, core, 0), a), Color(fx.now - 1.0, 100.0, paint, seed_), tint)


## Lightning: a broken stroke with a few twigs, thick where it begins.
func bolt(paint: int, a: Vector3, b: Vector3, wide: float, life: float, wait := 0.0, jag := 0.16, twigs := 2) -> void:
	var line := b - a
	var far := line.length()
	var n := clampi(int(far / 0.55) + 2, 4, 11)
	var side := line.cross(fx.cam.basis.z).normalized()
	var was := a
	var w0 := wide
	for i in range(1, n + 1):
		var k: float = (i + (fx.luck() - 0.5) * 0.7) / float(n) if i < n else 1.0
		var p := a + line * k
		if i < n:
			p += side * far * jag * (fx.luck() * 0.95 + 0.05) * (1.0 if (i % 2 == 0) != (fx.luck() < 0.3) else -1.0) / sqrt(n * 0.35)
		var w1: float = wide * (1.0 - 0.72 * k) * fx._rng.randf_range(0.75, 1.15)
		stroke(paint, was, p, w0, w1, life, wait + 0.008 * i, 3, 0.0, 0.5)
		if twigs > 0 and i < n and fx.luck() < 0.5:
			twigs -= 1
			stroke(paint, p, p + line.normalized() * far * 0.13 + (p - was).normalized() * 0.5, w1 * 0.7, 0.005, life * 0.8, wait + 0.008 * i + 0.02, 0, 0.0, 0.2)
		was = p
		w0 = w1


## A stroke along a throw, drawn piece by piece as it flies for `fly` seconds.
func lob(paint: int, a: Vector3, b: Vector3, high: float, wide: float, fly: float, life := 0.16, wait := 0.0, rough := 0) -> void:
	var n := 10
	var was := a
	for i in range(1, n + 1):
		var k := i / float(n)
		var p := a.lerp(b, k) + Vector3(0, 4.0 * k * (1.0 - k) * high, 0)
		stroke(paint, was, p, wide * (0.30 + 0.70 * (k - 1.0 / n)), wide * (0.30 + 0.70 * k), life, wait + fly * (k - 1.0 / n), 1 if rough == 1 else 3, 0.0, 0.2)
		was = p


## A body for one frame.
func body(mesh: String, paint: int, at: Vector3, basis: Basis, glow := 0.0, light := 0.0, tint := Color.WHITE) -> void:
	bodies[mesh].put(Transform3D(basis, at), Color(paint, glow, light, 0), tint)


## One that grows out of the land within `grow` seconds, stands, and sinks back at its end.
func stand(mesh: String, paint: int, at: Vector3, basis: Basis, life: float, wait := 0.0, grow := 0.12, glow := 0.0) -> void:
	if _stands.size() < 160:
		_stands.append({"mesh": mesh, "paint": paint, "at": at, "basis": basis, "born": fx.now + wait, "life": life, "grow": grow, "glow": glow})


## Leans away from the middle: `turn` is where to, `lean` how much, `tall` and `wide` its size.
static func leaning(turn: float, lean: float, tall: float, wide: float) -> Basis:
	return Basis(Vector3.UP, -turn) * Basis(Vector3.BACK, -lean) * Basis.from_scale(Vector3(wide, tall, wide))


## Points that break out of the land in a ring, leaning outwards.
func spikes(mesh: String, paint: int, g: Vector3, r: float, n: int, tall: float, life: float, wait := 0.0, lean := 0.5, wide := 0.9) -> void:
	for i in n:
		var a: float = TAU * (i + 0.6 * (fx.luck() - 0.5)) / n
		var p: Vector3 = fx.land_at(Vector2(g.x + cos(a) * r, g.z + sin(a) * r))
		var big: float = tall * fx._rng.randf_range(0.7, 1.2)
		stand(mesh, paint, p, leaning(a, lean * fx._rng.randf_range(0.7, 1.2), big, big * wide), life * fx._rng.randf_range(0.8, 1.1), wait + 0.05 * fx.luck())


## Petals or leaves that are blown about and sail down.
func petals(at: Vector3, paint: Color, n: int, force: float, size := 0.13, wait := 0.0, fall := 3.0) -> void:
	fx.throw_(fx.leaves, at, n, Vector3.UP * 0.4, force, size, paint, 0.0, wait, 1.0, fall)


## Fire in the painted hand: a blow, the ball, its light on the ground, dust that rolls to `r`, burnt earth.
func burst(at: Vector3, r: float, paint := FIRE, wait := 0.0, cold := SMOKE, marks := true) -> void:
	var g: Vector3 = fx.land_at(Vector2(at.x, at.z))
	var low := at.y - g.y < r * 1.1
	flash(at, r * 1.3, paint, wait)
	film(BLAST, paint, at + Vector3(0, r * 0.15, 0), r * 0.95, r * 1.25, 0.75 + 0.14 * r, wait + 0.03, Vector3(0, 0.5, 0), FACE, 0.0, 2.0, 0.0, cold)
	if low:
		lay(WAVE, paint, g, r * 0.3, r * 1.05, 0.30 + 0.04 * r, 7.0, wait)
		if marks:
			film(RING, DUST, g + Vector3(0, 0.08, 0), r * 0.9, r * 1.25, 0.55 + 0.08 * r, wait + 0.05, Vector3.ZERO, FLAT, fx.luck() * TAU, 2.0, 0.0, SMOKE, dust_tint(g))
			lay(BURNT, EARTH, g, r * 0.8, r * 0.8, 6.0, 9.0, wait + 0.05, fx.luck() * TAU, Color(0.55, 0.5, 0.55, 0.62))
	fx.light(at, color(paint), 2.0 + r, r * 3.0, 0.25, wait)


const LIGHTS := {0: Color(0.45, 0.75, 1.0), 1: Color(1.0, 0.62, 0.3), 3: Color(1.0, 0.85, 0.6), 4: Color(0.7, 0.9, 0.2), 6: Color(0.5, 0.95, 0.4), 7: Color(1.0, 0.55, 0.75), 8: Color(1.0, 0.85, 0.4), 9: Color(0.7, 0.35, 1.0), 11: Color(0.35, 0.95, 0.9), 12: Color(0.55, 0.75, 1.0), 13: Color(1.0, 0.3, 0.2), 16: Color(0.65, 0.9, 1.0), 17: Color(1.0, 0.6, 0.48), 18: Color(1.0, 0.36, 0.20), 19: Color(0.45, 1.0, 0.92), 20: Color(1.0, 0.97, 0.88), 21: Color(0.70, 1.0, 0.25), 22: Color(0.5, 0.8, 0.3)}

static func color(paint: int) -> Color:
	return LIGHTS.get(paint, Color(0.9, 0.85, 0.8))


## Dust takes after the ground it comes from.
func dust_tint(g: Vector3) -> Color:
	return tinted(fx.earth(g))


static func tinted(c: Color) -> Color:
	return Color(clampf(c.r / 0.62, 0.7, 1.25), clampf(c.g / 0.54, 0.7, 1.3), clampf(c.b / 0.44, 0.6, 1.3))


## The body of who was moved at once is seen to go there.
func fly(u: RefCounted, from: Vector2, seconds: float, high: float) -> void:
	flying[u.id] = {"from": from, "born": fx.now, "life": seconds, "high": high}


## What was made in a house with a ring comes out of the ring, small at first, and bends down to where the sim has it. False if there is no such house here.
func come_out(u: RefCounted) -> bool:
	if not u.air:
		return false
	for h: RefCounted in fx.world.units:
		if OUT_OF.has(h.d.art) and h.owner == u.owner and h.pos.distance_to(u.pos) < h.r + 1.6 and h.built >= 1.0:
			var at: Vector3 = fx.land_at(h.pos) + OUT_OF[h.d.art][0]
			flying[u.id] = {"from": h.pos, "born": fx.now, "life": 1.3, "high": 0.0, "ring": at, "fore": OUT_OF[h.d.art][1]}
			fx.puff(fx.Looks.GLOW, at, Vector3.ZERO, 1.1, 0.3, 0.45, Color(1.0, 0.78, 0.40, 0.8))
			for i in 7:
				fx.puff(fx.Looks.PETAL, at + fx.spread(0.5, 0.4), OUT_OF[h.d.art][1] * 1.6 + fx.spread(0.9, 0.6), 0.15, 0.09, 0.9, Color(0.95, 0.90, 0.72), 1.5, 0.8, 4)
			return true
	return false


## As fly(), for who is on his way in the sim as well.
func hop(u: RefCounted, seconds: float, high: float) -> void:
	fly(u, Vector2.INF, seconds, high)


## A stimulant glows under his skin and his haste draws light behind him: told anew each frame while it lasts.
func fire_up(u: RefCounted) -> void:
	if not _veins.has(u.id):
		_veins[u.id] = {"k": 0.0, "was": Vector3.INF, "then": fx.now}
	_veins[u.id]["seen"] = fx.now


func _show_veins() -> void:
	for id: int in _veins.keys():
		var v: Dictionary = _veins[id]
		var o: Variant = fx.units.by_id.get(id)
		if o == null:
			_veins.erase(id)
			continue
		var on: bool = v.seen >= fx.now - 0.001
		var k: float = move_toward(v.k, 1.0 if on else 0.0, (fx.now - v.then) * 4.0)
		if k != v.k:
			for m: MeshInstance3D in o.get("meshes", []):
				m.set_instance_shader_parameter("veins", k)
		v.k = k
		var at: Vector3 = o.n.position + Vector3(0, 0.55, 0)
		if on and v.was != Vector3.INF and at.distance_to(v.was) > 0.01 and at.distance_to(v.was) < 1.2:
			var side: Vector3 = (at - v.was).cross(Vector3.UP).normalized() * 0.17
			for q: Vector3 in [side, -side + Vector3(0, 0.3, 0)]:
				fx.ribbon(fx.LIGHT, v.was + q, at + q, 0.07, v.then, fx.now, 0.30, Color(1.0, 0.56, 0.20))
		v.was = at
		v.then = fx.now
		if not on and k <= 0.0:
			_veins.erase(id)


# --- what is told ---

## Before the events of a tick are drawn: who ended what, and which events belong to a spell.
func hear(w: RefCounted) -> void:
	_mine.clear()
	if w.tick < _was: # another game
		_casts.clear()
		_zones.clear()
		_stands.clear()
		_veins.clear()
		flying.clear()
	_was = w.tick
	for e: Dictionary in w.events:
		if e.e == "cast":
			var u: RefCounted = w.unit(e.u)
			if TAKES.has(e.a):
				_mine.append([TAKES[e.a], e.pos, e.to])
			if u != null and not u.channel.is_empty() and u.channel.a == e.a:
				_casts.append({"u": u, "c": u.channel, "a": e.a, "was": e.pos})
		elif e.e == "power" and TAKES.has(e.k):
			_mine.append([TAKES[e.k], e.pos, e.pos])
	var left: Array = []
	for o: Dictionary in _casts:
		if is_same(o.u.channel, o.c) and o.u.hp > 0.0:
			left.append(o)
			continue
		var done: bool = o.u.hp > 0.0 and w.tick >= int(o.c.end)
		if done and TAKES.has(o.a):
			_mine.append([TAKES[o.a], o.was, o.c.p])
		if fx.sees(o.was) or fx.sees(o.c.p):
			say(("done_" if done else "broke_") + o.a, [self, o.u, {"a": o.a, "u": o.c.u, "p": o.c.p, "was": o.was}])
	_casts = left
	var there: Array = w.zones
	for z: Dictionary in _zones:
		if there.any(func(q: Dictionary) -> bool: return is_same(q, z)):
			continue
		if TAKES.has(z.k):
			_mine.append([TAKES[z.k], z.pos, z.pos])
		if fx.sees(z.pos):
			say("over_" + z.k, [self, z])
	for z: Dictionary in there:
		if not _zones.any(func(q: Dictionary) -> bool: return is_same(q, z)) and fx.sees(z.pos):
			say("zone_" + z.k, [self, z])
	_zones = there.duplicate()


## Whether an event is part of a spell that draws itself.
func mine(e: Dictionary) -> bool:
	for m: Array in _mine:
		if e.e in m[0] and (e.pos.distance_squared_to(m[1]) < 2.5 or e.pos.distance_squared_to(m[2]) < 2.5):
			return true
	return false


func has(name: String) -> bool:
	return _calls.has(name)


## Calls what there is for it, and says whether there was any.
func say(name: String, args: Array) -> bool:
	if not _calls.has(name):
		return false
	_calls[name].callv(name, args)
	return true


var _signs := {} # buff -> what draws it, or an empty Callable: asked for everybody in every frame

func sign_of(buff: String) -> Callable:
	if not _signs.has(buff):
		var name := "state_" + buff
		_signs[buff] = Callable(_calls[name], name) if _calls.has(name) else Callable()
	return _signs[buff]


# --- a frame ---

func show_all(_delta: float) -> void:
	fx.units.acts.show_all(fx)
	_show_veins()
	for id: int in flying.keys():
		var f: Dictionary = flying[id]
		var k: float = (fx.now - f.born) / f.life
		var o: Variant = fx.units.by_id.get(id)
		if k >= 1.0 or o == null:
			if o != null and f.has("size"):
				o.n.scale = f.size
			flying.erase(id)
			continue
		var to: Vector3 = o.n.position
		if f.has("ring"):
			if not f.has("size"):
				f["size"] = o.n.scale
			o.n.scale = f.size * smoothstep(-0.25, 0.55, k)
			var e := smoothstep(0.0, 1.0, k)
			o.n.position = f.ring.lerp(f.ring + f.fore * 1.5, e).lerp((f.ring + f.fore * 1.5).lerp(to, e), e)
			continue
		if f.from == Vector2.INF: # the sim itself takes him there, only the height is missing
			o.n.position.y += 4.0 * k * (1.0 - k) * f.high
			continue
		var from: Vector3 = fx.land_at(f.from)
		from.y = lerpf(from.y, to.y, k)
		o.n.position = from.lerp(to, smoothstep(0.0, 1.0, k)) + Vector3(0, 4.0 * k * (1.0 - k) * f.high, 0)
	var keep: Array = []
	for s: Dictionary in _stands:
		var age: float = fx.now - s.born
		if age >= s.life:
			continue
		keep.append(s)
		if age < 0.0:
			continue
		var up := minf(age / s.grow, 1.0)
		up = 1.0 + 2.2 * pow(up - 1.0, 3.0) + 1.2 * pow(up - 1.0, 2.0) # it shoots a little too far
		var down := smoothstep(s.life, s.life - 0.35, age)
		var b: Basis = s.basis
		body(s.mesh, s.paint, s.at - b.y * (1.0 - down) * 0.9, Basis(b.x * (0.5 + 0.5 * up), b.y * maxf(up, 0.02), b.z * (0.5 + 0.5 * up)), s.glow)
	_stands = keep


func count() -> Dictionary:
	return {"stands": _stands.size(), "flying": flying.size(), "casts": _casts.size(), "veins": _veins.size()}
