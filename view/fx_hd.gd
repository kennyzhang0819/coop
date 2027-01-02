extends "res://view/fx3d.gd"
## The same fights with films of fire and smoke, ribbons along the way a thing really took, shots with a body, scars
## with relief, debris. What it does not draw anew falls through to fx3d.gd. docs/effects.md

const Shots := preload("res://view/shots_hd.gd")
const Bodies := preload("res://view/fx_bodies.gd")
const Hd := preload("res://view/hd.gd")
const Spells := preload("res://view/fx_spells.gd")
const Humans := preload("res://view/fx_humans.gd")
const Arms := preload("res://view/fx_arms.gd")
const Trains := preload("res://view/fx_trains.gd")
const Leaders := preload("res://view/fx_leaders.gd")
const Wrecks := preload("res://view/fx_wrecks.gd")
const Hearths := preload("res://view/hearths3d.gd")
const Hordes := preload("res://view/fx_hordes.gd")
const Elites := preload("res://view/fx_elites.gd")
const Falls := preload("res://view/fx_falls.gd")

# what a fight asks for; PAINTED says which painted film answers
const BOOM := 0
const DIRT := 2
const PUFF := 3
const MUZZLE := 5
const FLAME := 6
const RING := 7
const WISP := 8
const SPLASH := 9
const GUSH := 10
const ARC := 11
const NAILS := 12
const SPALL := 13
const STRINGS := 14
const RESIN := 15
# what burns
const P_FIRE := 0
const P_GOLD := 1
const P_CYAN := 2
const P_GREEN := 3
const P_ROT := 4
const P_RED := 5
const P_BONE := 6
const DUST := 7 # smoke and dust with no fire in it
const LIQUID := 8
# how a film stands
const FACE := 0.0
const ALONG := 1.0
const FLAT := 2.0

# film of fx_spells.gd for each of the above
const PAINTED: Array[int] = [Spells.BLAST, Spells.BLAST, Spells.DIRT, Spells.PUFF, Spells.PUFF, Spells.SPURT, Spells.FLAME, Spells.RING, Spells.STAR, Spells.SPLASH, Spells.SPLASH, Spells.CUT, Spells.CLAW, Spells.STAR, Spells.SPLASH, Spells.SPLASH]
const PAINT: Array[int] = [Spells.FIRE, Spells.SUN, Spells.BLUE, Spells.LEAF, Spells.ROT, Spells.BLOOD, Spells.BONE, Spells.DUST]

const LIGHT := 0
const HAZE := 1
const SWOOSH := 2
const RAY := 3

const CRATER := 0
const SCORCHED := 1
const CRACKED := 3
const GOUGES := 4
const BLOOD := 5
const GOO := 7
const BURNT := 8
const POCKS := 9
const FURROW := 10
const LITTER := 11
const BLAST := 12
const SLAB := 13
const ASH := 14
const WET := 15

const BODIES: Array[String] = ["arrow", "shell", "grenade", "missile", "spine", "larva", "pod", "ball", "thorn", "blade", "reed", "lamp", "moon", "wisp", "boulder"]
const RED := Color(0.56, 0.10, 0.07)
const ICHOR := Color(0.44, 0.16, 0.52)
const SAP := Color(0.80, 0.66, 0.24)
const EARTH := Color(0.53, 0.45, 0.38)
const RESIN_TINT := Color(0.86, 0.60, 0.12)
const ICHOR_STAIN := Color(1.0, 0.72, 1.6)
const STAYS := 6.0 # seconds, at most, that a mark lies on the land
const LAG := 0.35 # of its way the first of two missiles is ahead
const SMOKY := Color(0.50, 0.47, 0.46)
const SOOT := Color(0.34, 0.31, 0.30)
const FOE := Color(1.0, 0.26, 0.16) # what the enemy's light leans to

var _blows := {} # unit -> the blows that met him in this tick
var _wide: Array = [] # and those that may have met anybody
var _blows_of := -1
var spells: Spells ## what abilities and powers show beside the body of who casts: view/spells/
var trains := Trains.new(self)
var leaders := Leaders.new(self) ## stripes, Standard, Pack Alpha, fields
var hordes := Hordes.new(self) ## bodies under the blows of a hero
var elites := Elites.new(self)
var hearths := Hearths.new(self) ## smoke and sparks of houses
var ribbons: Pool
var rays: Pool
var shards: Pool
var splints: Pool
var leaves: Pool
var bones: Pool
var skulls: Pool
var bodies := {} # mesh -> pool

var _cause := {} # who was last hit -> {how, way, at}
var _swings: Array = [] # {id, from, until, last, tint, wide}
var _sweeps: Array = [] # rays that wander: {id, a, b, born, life, last, tint}
var _runs := {} # who charges -> where he was
const ENDS := {"wound": [0.40, 1.70], "blight_hall": [0.46, 1.35], "blight_hut": [0.42, 1.50], "blight_shop": [0.42, 1.95], "grub_hole": [0.44, 1.35], "blight_spine": [0.42, 1.25], "blight_spore": [0.42, 1.25]} # when the light of a painted house of the Blight bursts, and when it has come down
var _ripples: Array = [] # blows that run over a shield: {id, born, turn, tint}
var _glare := 0.0 # how many flashes there were just now
var _worn: RefCounted # the land whose colours these are
var _clouds: Array = [] # [where, until]
var _todo: Array = [] # [when, what to do]
var plain := 1.0 ## how large ordinary blows are: half when forty or more fight, so that the spells stand out
var pressed := {} # who is squeezed by a blow just now: hunger.gd sets his size
var _passed := 0.0 # seconds since the last frame
var _during: Array = [] # [from, seconds, what to draw(age, delta)]


func _init(g: Ground, u: Units, c: Camera3D) -> void:
	super(g, u, c)
	materials.append_array(spells.in_fog())


func _pools() -> Array:
	if spells == null:
		spells = Spells.new(self)
	if ribbons == null:
		var quad := QuadMesh.new()
		ribbons = Pool.new(quad, "fxhd_trail", 1536, false, 5)
		ribbons.trails = true
		rays = Pool.new(quad, "fxhd_trail", 96, true, 6)
		shards = Pool.new(Bodies.get_mesh("shard"), "fx_chip", 256)
		splints = Pool.new(Bodies.get_mesh("splint"), "fx_chip", 256)
		leaves = Pool.new(Bodies.get_mesh("leaf"), "fx_chip", 256)
		bones = Pool.new(Bodies.get_mesh("bone"), "fx_chip", 320)
		skulls = Pool.new(Bodies.get_mesh("skull"), "fx_chip", 64)
		for n in BODIES:
			bodies[n] = Pool.new(Bodies.get_mesh(n), "fxhd_body", 96, true)
	var old := super()
	if shells.mat.shader.resource_path.ends_with("fx_shell.gdshader"):
		shells.mat.shader = load("res://view/shaders3d/fxhd_shell.gdshader")
	return old + [ribbons, rays, shards, splints, leaves, bones, skulls] + bodies.values() + spells.pools()


# --- the small things ---

func film(sheet: int, at: Vector3, s0: float, s1: float, life: float, tint: Color, burns := P_FIRE, wait := 0.0, way := Vector3.ZERO, stands := FACE, angle := 0.0, drag := 2.0, fall := 0.0) -> void:
	var paint: int = _liquid(tint) if burns == LIQUID else PAINT[burns]
	var c := Color(1, 1, 1, minf(1.0, tint.a * 1.3 + 0.15))
	if sheet in [DIRT, RING, PUFF, PUFF + 1]:
		paint = Spells.DUST
		if burns == P_FIRE: # smoke, by how light it is
			paint = Spells.SMOKE if tint.v < 0.62 else Spells.STEAM
		elif burns != DUST and sheet != RING: # what goes up from the dead: gas with a breath of their colour
			paint = Spells.SMOKE
			c = Color(1.25, 0.95, 1.5, c.a) if burns == P_ROT else c
		elif burns != DUST:
			paint = PAINT[burns]
		else:
			c = Color(spells.tinted(tint), c.a)
		angle = angle if stands == FLAT else 0.25 * sin(angle) # the light comes from above
	elif burns == LIQUID and paint == Spells.ROT:
		c = Color(0.72, 0.66, 0.74, c.a) # its blood is not as loud as its spells
	elif sheet == BOOM or sheet == BOOM + 1:
		angle *= 0.3
	spells.film(PAINTED[sheet], paint, at, s0, s1, life, wait, way, stands, angle, drag, fall, Spells.SMOKE, c)


## The paint of something thick, by its colour.
static func _liquid(c: Color) -> int:
	if c.b > c.g * 1.25 and c.b > c.r:
		return Spells.ROT
	if c.r > c.g * 2.0:
		return Spells.BLOOD
	if c.b > c.r:
		return Spells.DEW
	return Spells.BILE if c.g > c.r else Spells.SUN


## A piece of a ribbon from a to b, passed at `ta` and `tb`.
func ribbon(kind: int, a: Vector3, b: Vector3, wide: float, ta: float, tb: float, life: float, tint: Color, heat := 0.0, u0 := 0.0, u1 := 1.0, seed_ := 0.5) -> void:
	ribbons.put(Transform3D(b - a, Vector3(wide, u0, u1), Vector3(kind, heat, 0), a), Color(ta, tb, life, seed_), tint)


func ray(a: Vector3, b: Vector3, wide: float, tint: Color, heat: float, seed_ := 0.5) -> void:
	rays.put(Transform3D(b - a, Vector3(wide, 0, a.distance_to(b)), Vector3(RAY, heat, 0), a), Color(now - 0.1, now - 0.1, 1.0, seed_), tint)


## What a fight leaves on the land. `long` is how much longer than wide.
func scar(which: int, g: Vector3, r: float, life: float, turn := 0.0, tint := Color.WHITE, long := 1.0, _wet := 0.0, wait := 0.0) -> void:
	r *= sqrt(long)
	life = minf(life, STAYS) # or a long fight paints the whole field
	var soil := Color(clampf(tint.r, 0.6, 1.4), clampf(tint.g, 0.6, 1.4), clampf(tint.b, 0.6, 1.4), minf(tint.a, 1.0))
	match which:
		BLOOD, BLOOD + 1, GOO, WET:
			spells.stain(Spells.ROT if tint.b > 1.3 else (Spells.BLOOD if which != GOO else _liquid(tint)), g, r * 1.15, life, turn, wait, Color(0.82, 0.82, 0.82, 0.92) if which == GOO else Color(0.60, 0.56, 0.62, 0.85))
		CRATER:
			spells.lay(Spells.HOLE, Spells.EARTH, g, r, r, life, 9.0, wait, turn, soil)
		CRACKED, SLAB, FURROW:
			spells.lay(Spells.CRACKS, Spells.EARTH, g, r, r, life, 9.0, wait, turn, soil * Color(0.8, 0.8, 0.8))
		GOUGES:
			spells.lay(Spells.CLAWS, Spells.EARTH, g, r, r, life, 3.0, wait, turn - PI / 2.0, soil)
		LITTER:
			spells.petals(g + Vector3(0, 0.3, 0), Color(0.40, 0.60, 0.22), int(5 * r), 1.4, 0.13, wait)
		POCKS:
			pass
		_:
			spells.lay(Spells.BURNT, Spells.EARTH, g, r, r, life * 0.7, 9.0, wait, turn, Color(0.58, 0.54, 0.60, 0.66 * minf(tint.a, 1.0)))


func bit(pool: Pool, at: Vector3, way: Vector3, size: float, floor_y: float, life: float, tint: Color, long := 1.0, hot := 0.0, wait := 0.0, fall := 14.0) -> void:
	pool.put(Transform3D(way, Vector3(size, floor_y + size * 0.2, fall), Vector3(long, _rng.randf_range(5.0, 16.0), 0), at), Color(now + wait, life, 0, luck()), Color(tint.r, tint.g, tint.b, hot))


## Pieces thrown about, more the way it came.
func throw_(pool: Pool, at: Vector3, n: int, way: Vector3, force: float, size: float, tint: Color, hot := 0.0, wait := 0.0, long := 1.0, fall := 14.0) -> void:
	var floor_y := ground.height_at(Vector2(at.x, at.z))
	for i in few(n):
		var v := spread(force * 0.7, force * 1.1) + Vector3(0, force * 0.35, 0) + way * force * _rng.randf_range(0.1, 0.8)
		bit(pool, at + spread(0.2, 0.2), v, size * _rng.randf_range(0.5, 1.4), floor_y, _rng.randf_range(1.4, 2.8), tint * _rng.randf_range(0.7, 1.25), long * _rng.randf_range(0.8, 1.4), hot, wait, fall)


func sparks(at: Vector3, way: Vector3, n: int, force: float, tint: Color, wait := 0.0) -> void:
	for i in few(n):
		puff(Looks.SPARK, at, spread(force * 0.8, force * 0.8) + way * force * _rng.randf_range(0.1, 0.9), _rng.randf_range(0.016, 0.034), 0.012, _rng.randf_range(0.16, 0.42), tint, 13.0, 1.3, 0.0, 1.3, wait)


## The more was put in since the last frame, the less the next thing gets.
func some(n: float) -> int:
	return maxi(1, roundi(n * rich * clampf(260.0 / maxf(Pool.lately, 1.0), 0.25, 1.0)))


## The same for crumbs of ordinary blows: in a crowd there may be none.
func few(n: float) -> int:
	return some(n) if plain > 0.95 else int(some(n) * plain * plain + luck())


func later(seconds: float, what: Callable) -> void:
	if _todo.size() < 128:
		_todo.append([now + seconds, what])


## The enemy's light is redder, so that his shots are known.
static func whose(team: int, tint: Color) -> Color:
	return tint if team == 0 else tint.lerp(FOE, 0.62)


## What one is made of, for what comes off.
static func stuff(t: RefCounted) -> String:
	if t == null:
		return "earth"
	match t.d.flesh:
		"beasts":
			return "flesh"
		"plants":
			return "wood"
		"blight":
			return "stone" if t.structure else "rot"
		"stone":
			return "stone"
	return "metal" if t.structure or t.attr("mech") else "mail"


## Where a blow from there meets the body, a little toward the eye, so that it does not hide what comes off.
func skin_of(t: RefCounted, at: Vector3, way: Vector3) -> Vector3:
	if t == null:
		return at
	return at - Vector3(way.x, 0, way.z) * t.r * 0.75 + cam.basis.z * t.r * 0.8


func facts_of(u: RefCounted) -> Dictionary:
	return Units.facts_of(u.d.art)


## Seconds from the order to fire until the clip lets go.
func delay(u: RefCounted, most := 0.3) -> float:
	var begun: float = Units.Ahead.wait(units.by_id.get(u.id, {}), facts_of(u).get("clips", {}))
	if begun >= 0.0:
		return minf(begun, most)
	return minf(float(facts_of(u).get("clips", {}).get(units.attack_clip(u), {}).get("hit", 0.0)), most)


func _note(t: RefCounted, how: String, way: Vector3) -> void:
	if t != null:
		if _cause.size() > 500:
			_cause.clear()
		_cause[t.id] = [how, way, now]


# --- what comes off whom ---

## A body is hit: `way` is where the blow goes. Three sizes: under 1.5 an arrow, under 2.6 a bite or a grenade, above it a shell.
func hurt(t: RefCounted, at: Vector3, way: Vector3, power: float, wait := 0.0) -> void:
	var size := 0 if power < 1.5 else (1 if power < 2.6 else 2)
	if t != null and (t.shield > 0.0 or t.extra > 0.0):
		if _ripples.size() < 48:
			_ripples.append({"id": t.id, "born": now + wait, "turn": fposmod(atan2(-way.z, -way.x) / TAU, 1.0), "tint": Color(0.45, 0.9, 1.0) if t.shield > 0.0 else Color(1.0, 0.86, 0.5)})
		var c := Color(0.45, 0.9, 1.0)
		film(WISP, at - way * 0.15, 0.25 + 0.1 * power, 0.6 + 0.2 * power, 0.35, c, P_CYAN, wait, Vector3.ZERO, FACE, luck() * TAU)
		sparks(at, -way, 3, 3.0, c, wait)
		return
	if size < 2 and luck() > (plain * plain if size == 0 else plain):
		return
	splash(stuff(t), at, way, size, wait)


## What flies off, by what is struck, small, middle or big.
func splash(of: String, at: Vector3, way: Vector3, size: int, wait := 0.0) -> void:
	var s: float = [0.58, 0.85, 1.25][size] * (0.4 + 0.6 * plain)
	var life: float = [0.38, 0.52, 0.72][size] * (0.4 + 0.6 * plain)
	var turn := luck() * TAU
	match of:
		"metal": # sparks, and scales of it
			film(SPALL, at, s * 1.15, s * 1.5, life * 0.95, Color.WHITE, P_GOLD if size < 2 else P_FIRE, wait, -way * 0.9, FACE, turn)
			puff(Looks.GLOW, at, Vector3.ZERO, 0.28 + 0.3 * s, 0.4 + 0.2 * s, 0.10, Color(1.0, 0.75, 0.4, 0.8), 0, 1, 0, 0, wait)
			if size > 0 or luck() < 0.25:
				throw_(shards, at, 1 + size * 2, -way * 0.4, 2.4 + size, 0.06 + 0.03 * size, Color(0.46, 0.47, 0.50), 0.25, wait)
			if size == 2:
				film(PUFF, at, 0.25, 0.7, 0.7, Color(SMOKY, 0.4), P_FIRE, wait + 0.05, Vector3(0, 0.7, 0), FACE, turn)
		"mail": # blood between plates
			sparks(at, -way * 0.6, 2 + size * 2, 3.0, Color(1.0, 0.82, 0.5), wait)
			film(SPLASH, at, s * 0.42, s * 0.85, life, Color(RED, 0.9), LIQUID, wait, way * 1.6, FACE, turn, 3.0, 2.0)
			if size > 0:
				throw_(shards, at, size, -way * 0.3, 2.4, 0.07, Color(0.48, 0.49, 0.53), 0.0, wait)
		"wood": # chips first, then sap in thick strings
			throw_(splints, at, [2, 4, 8][size], -way * 0.4, 2.2 + 0.8 * size, 0.07 + 0.02 * size, Color(0.56, 0.40, 0.22), 0.0, wait, 1.6)
			throw_(leaves, at, [1, 3, 6][size], -way * 0.2, 1.7 + 0.5 * size, 0.11, Color(0.36, 0.55, 0.20), 0.0, wait, 1.0, 5.0)
			film(RESIN, at, s * 0.42, s * 0.72, life * 0.95, Color(RESIN_TINT, 0.95), LIQUID, wait, -way * 0.5, FACE, _rng.randf_range(-0.5, 0.5), 2.0, 1.2)
		"flesh":
			film(SPLASH, at, s * 0.5, s * 1.0, life, Color(RED, 0.95), LIQUID, wait, way * 2.2, FACE, turn, 3.0, 2.5)
			_drops(at, way, RED, 1 + size * 2, wait)
			_stain(at, way, size, Color.WHITE, wait)
		"rot": # strings and bubbles
			film(STRINGS, at, s * 0.5, s * 0.9, life, Color(ICHOR, 0.96), LIQUID, wait, way * 1.5, FACE, turn, 3.0, 1.6)
			_drops(at, way, ICHOR, 1 + size, wait)
			_stain(at, way, size, ICHOR_STAIN, wait)
		_:
			throw_(chips, at, [3, 5, 8][size], -way * 0.4, 2.4 + size, 0.06 + 0.02 * size, Color(0.40, 0.36, 0.32), 0.0, wait)
			film(PUFF, at, 0.2 + 0.1 * size, 0.45 + 0.25 * size, 0.5, earth(at, 0.5), DUST, wait, Vector3(0, 0.5, 0), FACE, turn)


func _drops(at: Vector3, way: Vector3, c: Color, n: int, wait: float) -> void:
	for i in few(n):
		puff(Looks.DROP, at, way * 3.0 + spread(2.0, 2.4), 0.07, 0.04, 0.45, c, 11.0, 0.8, 0, 0, wait)


func _stain(at: Vector3, way: Vector3, size: int, tint: Color, wait: float) -> void:
	if luck() < [0.18, 0.4, 0.8][size] * rich:
		var g := land_at(Vector2(at.x, at.z) + Vector2(way.x, way.z) * _rng.randf_range(0.2, 0.7))
		if at.y - g.y < 2.0:
			scar(BLOOD + _rng.randi() % 2, g, 0.26 + 0.18 * size, 7.0, luck() * TAU, tint, 1.0, 0.8, wait + 0.15)


func _wound(t: RefCounted, b: Vector3, _n: int) -> void:
	hurt(t, b, Vector3.UP * 0.3, 1.0)


# --- bursts ---

func burst(at: Vector3, r: float, tone: String, wait := 0.0) -> void:
	match tone:
		"fire":
			fireball(at, r, wait)
		"leaf", "bile", "rot":
			gore(at, r, Looks.tone("rot") if tone == "rot" else Color(0.58, 0.76, 0.14), wait, true)
		_:
			glimmer(at, r, {"cyan": P_CYAN, "purple": P_ROT, "gold": P_GOLD, "pink": P_RED}.get(tone, P_GOLD), Looks.tone(tone), wait)


## Flashes at the same moment share their brightness, or a row of guns whites out the fight.
func _shared() -> float:
	_glare += 1.0
	return 1.0 / sqrt(maxf(1.0, _glare * 0.8))


func light(at: Vector3, tint: Color, power: float, reach: float, life: float, wait := 0.0) -> void:
	super(at, tint, 0.5 * power / sqrt(maxf(1.0, _glare * 0.6)), reach, life, wait) # the paint is bright by itself


func fireball(at: Vector3, r: float, wait := 0.0, way := Vector3.ZERO) -> void:
	var g := land_at(Vector2(at.x, at.z))
	var low := at.y - g.y < r * 1.1
	var n := sqrt(r)
	if r > 0.8:
		spells.flash(at, r * 1.25, Spells.FIRE, wait)
	elif r > 0.5:
		film(SPALL, at, r * 0.9, r * 1.15, 0.16, Color.WHITE, P_FIRE, wait, way * 0.5, FACE, luck() * TAU)
	film(BOOM, at + Vector3(0, r * 0.15, 0), r * 0.9, r * 1.25, 0.62 + r * 0.18, Color.WHITE, P_FIRE, wait, Vector3(0, 0.5 + 0.2 * r, 0) + way * 0.6, FACE, luck() * 2.0)
	if r > 1.3:
		film(BOOM, at + spread(r * 0.5, r * 0.2), r * 0.45, r * 0.75, 0.42 + r * 0.1, Color.WHITE, P_FIRE, wait + 0.08, Vector3(0, 0.8, 0) + way, FACE, luck() * 2.0)
	sparks(at, Vector3.UP * 0.4 + way * 0.5, int(3 + 3 * n), 4.0 + 2.5 * n, Color(1.0, 0.74, 0.36), wait)
	light(at, Color(1.0, 0.62, 0.30), 1.6 + r * 1.2, r * 3.0, 0.20 + r * 0.08, wait)
	if low:
		scar(SCORCHED, g, r * 0.85, 8.0 + r * 2.0, luck() * TAU, Color.WHITE, 1.0, 0.0, wait + 0.02)
		throw_(chips, at, int(3 + 4 * n), way * 0.4 + Vector3.UP * 0.4, 3.4 + n, 0.07 * n, Color(0.30, 0.25, 0.21), 0.5, wait)


## Something thick bursts.
func gore(at: Vector3, r: float, tint: Color, wait := 0.0, pool := false) -> void:
	var g := land_at(Vector2(at.x, at.z))
	film(GUSH, at - Vector3(0, r * 0.2, 0), r * 0.7, r * 1.15, 0.55 + 0.1 * r, Color(tint, 0.96), LIQUID, wait)
	film(STRINGS, at, r * 0.55, r * 1.15, 0.6 + 0.1 * r, Color(tint, 0.96), LIQUID, wait + 0.03, Vector3(0, 0.6, 0), FACE, luck() * TAU, 2.0, 1.5)
	film(PUFF, at, r * 0.4, r * 0.85, 0.9, Color(tint.lerp(Color(0.5, 0.5, 0.5), 0.45), 0.38), P_FIRE, wait + 0.05, Vector3(0, 0.5, 0), FACE, luck() * TAU)
	for i in some(4 + 4 * r):
		puff(Looks.DROP, at, spread(3.0, 3.6) * sqrt(r) + Vector3(0, 1.2, 0), 0.10 * sqrt(r), 0.05, 0.6, tint, 11.0, 0.7, 0, 0, wait)
	if pool and at.y - g.y < 1.6:
		scar(GOO, g, r * 0.95, 8.0, luck() * TAU, tint * 0.8, 1.0, 1.0, wait + 0.06)


## Light bursts, for plants and spirits.
func glimmer(at: Vector3, r: float, burns: int, tint: Color, wait := 0.0) -> void:
	film(WISP, at, r * 0.8, r * 1.25, 0.30 + 0.08 * r, tint, burns, wait, Vector3(0, 0.4, 0), FACE, luck() * TAU)
	if r > 0.5:
		spells.petals(at, tint.lerp(Color.WHITE, 0.25), int(2 + 3 * r), 1.8 + r, 0.12, wait)
	sparks(at, Vector3.UP * 0.3, int(3 + 2 * r), 3.4 + r, tint.lerp(Color.WHITE, 0.25), wait)
	light(at, tint, 2.0 + r * 1.4, r * 3.0, 0.3, wait)


var _painted: RefCounted # a painted land knows by itself what lies where


## The colour of what lies here, as dust: a little paler and greyer than the ground it flies from.
func earth(g: Vector3, much := 1.0) -> Color:
	if units.dresser != _worn:
		_wear()
	if _painted != null:
		var on: Color = _painted.dust(Vector2(g.x, g.z))
		return Color(on.lerp(Color.WHITE * on.get_luminance(), 0.2).lightened(0.08), much)
	return Color(EARTH, much)


## Iron or stone lies here, not earth.
func _hard(g: Vector3) -> bool:
	earth(g)
	if _painted != null:
		return _painted.dust(Vector2(g.x, g.z)).a > 0.5
	return false


## What a mark on this ground is tinted with: its picture is painted for foundry's earth.
func _soil(g: Vector3) -> Color:
	var c := earth(g)
	return Color(minf(c.r / 0.44, 1.5), minf(c.g / 0.38, 1.5), minf(c.b / 0.35, 1.25)) if _painted != null else Color.WHITE


func _wear() -> void:
	_worn = units.dresser
	_painted = _worn.land if _worn != null and "land" in _worn and _worn.land != null and _worn.land.has_method("dust") else null


## True if dust still hangs here from another blow, or enough of it elsewhere: then a new one gets sparks and stones only.
func _dusty(g: Vector3) -> bool:
	_clouds = _clouds.filter(func(o: Array) -> bool: return o[1] > now)
	var here := _clouds.any(func(o: Array) -> bool: return (o[0] as Vector3).distance_to(g) < 2.4)
	if here or _clouds.size() >= 4:
		return true
	_clouds.append([g, now + 0.8])
	return false


func _dust(g: Vector3, n: int, size: float, wait := 0.0, tint := Color(0.55, 0.46, 0.34, 0.6)) -> void:
	for i in maxi(2, some(n * 0.4)):
		var a := TAU * (i + luck()) / maxf(2.0, n * 0.4)
		film(PUFF + i % 2, g + Vector3(cos(a), 0.25, sin(a)) * size * 0.4, size * 0.3, size * _rng.randf_range(0.6, 0.85), _rng.randf_range(0.45, 0.8), Color(earth(g), 0.42), DUST, wait, Vector3(cos(a), 0.18, sin(a)) * size * 2.6, FACE, luck() * TAU, 3.0)


## A blow on the ground: dust rolls out, stones hop.
func thump(g: Vector3, r: float, wait := 0.0, strong := 1.0) -> void:
	film(RING, g + Vector3(0, 0.12, 0), r * 0.7, r * 1.35, 0.42 + 0.08 * r, earth(g, 0.5 * strong), DUST, wait, Vector3.ZERO, FLAT, luck() * TAU)
	throw_(chips, g + Vector3(0, 0.1, 0), int(3 + 2 * r), Vector3.UP * 0.5, 2.2 + 0.5 * r, 0.05 + 0.015 * r, Color(0.42, 0.36, 0.30), 0.0, wait)


func take(w: RefCounted) -> void:
	if w.tick % 10 == 0:
		var n := 0
		for u: RefCounted in w.units:
			n += int(u.fire_tick > 0 and w.tick - u.fire_tick < 40)
		plain = lerpf(1.0, 0.5, clampf((n - 20) / 20.0, 0.0, 1.0))
	world = w
	spells.hear(w)
	leaders.hear(w)
	super(w)


# --- letting go ---

func muzzle(a: Vector3, way: Vector3, size: int, tint: Color, race: String) -> void:
	if size == 0:
		return
	if race in ["plants", "beasts", "blight"]:
		film(WISP if race == "plants" else SPLASH, a, 0.15 * size, 0.32 * size, 0.3, tint, P_GOLD if race == "plants" else LIQUID, 0.0, way * 2.0, FACE, luck() * TAU)
	else:
		_gun(a, way, [0.0, 0.42, 0.75, 1.4][size])


func _gun(a: Vector3, way: Vector3, s: float) -> void:
	film(MUZZLE, a, s * 0.85, s * 1.1, minf(0.36 + 0.42 * s, 0.85), Color(SMOKY, 0.55), P_FIRE, 0.0, way * 0.5, ALONG, 0.0, 3.0)
	puff(Looks.GLOW, a + way * s * 0.3, Vector3.ZERO, s * 0.7, s * 0.8, 0.07, Color(1.0, 0.74, 0.40, 0.6 * _shared()))
	light(a + way * 0.2, Color(1.0, 0.70, 0.38), 1.6 + 1.7 * s, 2.0 + 2.2 * s, 0.06 + 0.04 * s)
	sparks(a, way, int(2 + 3 * s), 5.0 + 2.0 * s, Color(1.0, 0.78, 0.42))


func loose_string(o: Dictionary, a: Vector3, way: Vector3) -> void:
	var c := whose(o.team, Shots.PALE)
	film(WISP, a, 0.16, 0.42, 0.24, c, P_CYAN if o.team == 0 else P_RED, 0.0, way * 0.8, FACE, luck() * TAU)
	puff(Looks.GLOW, a, Vector3.ZERO, 0.45, 0.5, 0.09, Color(c, 0.7))
	light(a, c, 1.5, 2.4, 0.10)


func loose_gun(o: Dictionary, a: Vector3, way: Vector3) -> void:
	_gun(a, way, o.style.get("gun", 0.5))


## The big gun: the hull is lit, dust jumps from under it, a case falls out.
func loose_cannon(o: Dictionary, a: Vector3, way: Vector3) -> void:
	var s: float = o.style.get("gun", 1.5)
	_gun(a, way, s)
	var g := land_at(Vector2(o.at.x, o.at.z))
	film(RING, g + Vector3(0, 0.10, 0), 0.8 * s, 1.35 * s, 0.45, earth(g, 0.4), DUST, 0.02, Vector3.ZERO, FLAT, luck() * TAU)
	film(PUFF, a + way * 0.5, 0.3 * s, 0.75 * s, 0.95, Color(SMOKY, 0.32), DUST, 0.10, way * 1.6 + Vector3(0, 0.6, 0), FACE, luck() * TAU, 1.8)
	bit(splints, a - way * 1.6 + Vector3(0, 0.2, 0), Vector3(-way.z, 1.5, way.x) * 1.7, 0.16, g.y, 2.4, Color(0.80, 0.60, 0.28), 1.0, 0.35)
	jolt(a, 0.05)


## Twins leave their racks: a cough of smoke backwards, then the motor.
func loose_racks(o: Dictionary, a: Vector3, way: Vector3) -> void:
	var side := way.cross(Vector3.UP).normalized() * float(o.style.get("twin", 0.6))
	var tips: Array = o.get("tips", [a - side, a + side])
	for i in 2:
		var wait: float = LAG * (o.lasts - o.hold) * i if o.has("tips") else 0.0
		film(MUZZLE, tips[i], 0.5, 0.62, 0.5, Color(0.80, 0.78, 0.76, 0.55), P_FIRE, wait, -way * 0.5, ALONG)
		puff(Looks.GLOW, tips[i], Vector3.ZERO, 0.5, 0.55, 0.12, Color(1, 0.7, 0.4, 0.8), 0, 1, 0, 0, wait)
	light(a, Color(1.0, 0.66, 0.35), 3.0, 4.0, 0.16)


## Two bells toll: fire out of the mouth, and the sound of it as a ring in the air.
func loose_bells(o: Dictionary, a: Vector3, way: Vector3) -> void:
	for tip: Vector3 in o.get("tips", [a]):
		Humans.toll(self, tip, way, 1.0)
	jolt(a, 0.06)


func loose_gatling(o: Dictionary, a: Vector3, way: Vector3) -> void:
	_gun(a, way, 0.5)
	if o.has("tips"):
		_gun(o.tips[1], way, 0.4)
	var floor_y := ground.height_at(Vector2(a.x, a.z))
	for i in 2:
		bit(splints, a - way * 0.4, Vector3(-way.z, 1.6, way.x) * _rng.randf_range(1.2, 2.0), 0.06, floor_y, 1.6, Color(0.82, 0.62, 0.28), 0.9, 0.2, i * 0.07)


## First the one in his right hand, then the other: a flash and a round puff of powder from each.
func loose_pistols(o: Dictionary, a: Vector3, way: Vector3) -> void:
	for i in 2:
		later(0.16 * i, func() -> void:
			var u: RefCounted = o.s.u
			var at := a
			if u != null:
				var tip: Vector3 = units.tip_of(u.id, i == 1)
				at = tip if tip != Vector3.INF else a
			_gun(at, way, 0.42)
			film(PUFF, at + way * 0.15, 0.12, 0.34, 0.55, Color(0.82, 0.80, 0.78, 0.5), DUST, 0.03, way * 1.1 + Vector3(0, 0.5, 0), FACE, luck() * TAU, 2.4))


func loose_quills(_o: Dictionary, a: Vector3, way: Vector3) -> void:
	film(PUFF, a, 0.15, 0.4, 0.4, earth(a, 0.5), DUST, 0.0, way * 1.2, FACE, luck() * TAU)
	throw_(splints, a, 2, way * 0.6, 2.0, 0.05, Color(0.85, 0.76, 0.58), 0.0, 0.0, 1.5)


func loose_spit(o: Dictionary, a: Vector3, way: Vector3) -> void:
	var c: Color = o.tint
	film(SPLASH, a, 0.16, 0.42, 0.4, Color(c, 0.9), LIQUID, 0.0, way * 2.4, FACE, luck() * TAU, 3.0, 2.0)


## A trumpet of wood: rings of pollen, then smoke that shines.
func loose_bloom(o: Dictionary, a: Vector3, way: Vector3) -> void:
	var c := whose(o.team, Shots.AMBER)
	film(MUZZLE, a, 1.05, 1.35, 0.75, Color(0.88, 0.74, 0.40, 0.6), P_GOLD, 0.0, way * 0.5, ALONG)
	film(WISP, a + way * 0.3, 0.45, 1.0, 0.5, c, P_GOLD, 0.02, way * 1.5, FACE, luck() * TAU)
	throw_(leaves, a, 4, way * 0.8, 2.6, 0.11, Color(0.42, 0.60, 0.20), 0.0, 0.0, 1.0, 5.0)
	light(a, c, 4.0, 4.6, 0.18)
	_dust(land_at(Vector2(o.at.x, o.at.z)), 6, 0.9)


func loose_leaf(o: Dictionary, a: Vector3, way: Vector3) -> void:
	film(WISP, a, 0.14, 0.4, 0.28, o.tint, P_GREEN, 0.0, way, FACE, luck() * TAU)
	light(a, o.tint, 1.2, 2.2, 0.10)


func loose_storm(o: Dictionary, a: Vector3, _way: Vector3) -> void:
	spells.film(Spells.STAR, Spells.BLUE, a, 0.5, 0.9, 0.2)
	Arms.feel(self, o)


# --- in the air ---

func _new_shot(s: Dictionary) -> Dictionary:
	var o := super(s)
	var look := Looks.read(s.fx)
	var style: Dictionary = Shots.of(fights_as(s.u.d, s.u.kind), look.what, Units.Hd.Schemes.of(s.u.d))
	var far: float = s.u.pos.distance_to(s.to)
	o["style"] = style
	o["team"] = s.u.team
	o["tint"] = whose(s.u.team, style.glow) if race_of(s.u) != "blight" else Color(0.62, 0.24, 0.88)
	if s.u.d.race == "wild":
		o["tint"] = style.glow
	o["at"] = body_of(s.u, 0.0)
	o["born"] = now
	o["hold"] = delay(s.u) if o.look != null else 0.0
	o["lasts"] = maxf(far / float(s.v), 0.05)
	o["gone"] = false
	o["prev"] = []
	o["long"] = [] # how far each has come
	o["seed"] = luck()
	return o


func _aim_way(o: Dictionary) -> Vector3:
	var to := _aim(o)
	return (to - o.from).normalized() if to.distance_to(o.from) > 0.05 else Vector3.RIGHT


func _let_go(o: Dictionary) -> void:
	o.gone = true
	var u: RefCounted = o.s.u
	if u.hp > 0.0 and units.by_id.has(u.id):
		o.from = tip_of(u)
		if units.by_id[u.id].get("tip2", -1) >= 0:
			o["tips"] = [o.from, units.tip_of(u.id, true)]
		if o.style.loose == "racks" and units.place_of(u.id, "pipe", Vector3.INF) != Vector3.INF:
			o["tips"] = [units.place_of(u.id, "pipe", o.from), units.place_of(u.id, "pipe2", o.from)]
			o.from = o.tips[0]
		if o.style.has("from"):
			o.from = units.place_of(u.id, o.style.from, o.from)
	call("loose_" + o.style.loose, o, o.from, _aim_way(o))


func _show_shots(_part: float) -> void:
	for o: Dictionary in _shots:
		var s: Dictionary = o.s
		if not sees(Vector2(o.from.x, o.from.z)) and not sees(s.to):
			continue
		var age: float = now - o.born
		if age < o.hold:
			_draw_up(o, age / o.hold)
			continue
		if not o.gone:
			_let_go(o)
		var k := clampf((age - o.hold) / maxf(o.lasts - o.hold, 0.09), 0.0, 1.0)
		_fly(o, k)


## Light gathers where the shot will leave.
func _draw_up(o: Dictionary, k: float) -> void:
	var u: RefCounted = o.s.u
	if o.style.loose == "string" and units.by_id.has(u.id):
		var a := tip_of(u)
		puff_now(Looks.GLOW, a, 0.10 + 0.28 * k, Color(o.tint, 0.35 + 0.65 * k))
		ray(a - _aim_way(o) * 0.55 * k, a + _aim_way(o) * 0.25 * k, 0.05 + 0.04 * k, o.tint, 0.4, o.seed)


## Where the i-th of a shot is when it has gone the share k of its way.
func _place(o: Dictionary, to: Vector3, k: float, i: int, of_: int) -> Vector3:
	var st: Dictionary = o.style
	var line: Vector3 = to - o.from
	var far := line.length()
	var side := line.cross(Vector3.UP).normalized()
	var p: Vector3 = o.from + line * k
	if o.has("tips"):
		p = (o.tips[mini(i, 1)] as Vector3).lerp(to, k)
	p.y += 4.0 * k * (1.0 - k) * minf(far * float(st.get("arc", 0.0)), 3.0)
	if st.has("twin"):
		var way := -1.0 if i == 0 else 1.0
		var wide: float = (0.0 if o.has("tips") else float(st.twin)) * (1.0 - k) + float(st.get("sway", 0.0)) * sin(PI * k) * (0.7 + 0.6 * o.seed)
		p += side * way * wide
		p.y += (sin(k * 9.0 + o.seed * 6.0 + i * 2.0) * 0.22 + 0.5 * o.seed * sin(PI * k)) * float(st.get("sway", 0.0))
	elif of_ > 1: # a volley spreads and closes again
		var a: float = TAU * i / of_ + o.seed * 6.0
		p += (side * cos(a) + Vector3.UP * sin(a)) * 0.26 * sin(PI * minf(k * 0.8 + 0.15, 1.0))
	return p


func _fly(o: Dictionary, k: float) -> void:
	var st: Dictionary = o.style
	var to := _aim(o)
	var n: int = 2 if st.has("twin") else int(st.get("volley", 1))
	var prev: Array = o.prev
	var before: float = o.get("then", o.born + o.hold)
	for i in n:
		var kk := clampf(k - 0.06 * i, 0.0, 1.0) if st.has("volley") else k
		if i == 1 and st.has("twin") and o.has("tips"): # the second rack lets go later
			if k < LAG:
				break
			kk = (k - LAG) / (1.0 - LAG)
		var p := _place(o, to, kk, i, n)
		if prev.size() <= i:
			prev.append(_place(o, to, 0.0, i, n))
		var was: Vector3 = prev[i]
		var way := _place(o, to, minf(kk + 0.02, 1.02), i, n) - _place(o, to, minf(kk + 0.02, 1.02) - 0.04, i, n)
		way = way.normalized() if way.length() > 0.001 else (to - o.from).normalized()
		if float(st.get("arc", 0.0)) > 0.1: # a bend is not drawn in two or three straight pieces
			var k0: float = o.get("k", 0.0)
			for j in range(1, 4):
				var q := _place(o, to, lerpf(k0, kk, j / 4.0), i, n)
				_tail(o, was, q, lerpf(before, now, (j - 1) / 4.0), i, lerpf(before, now, j / 4.0))
				was = q
			_tail(o, was, p, lerpf(before, now, 0.75), i)
		else:
			_tail(o, was, p, before, i)
		prev[i] = p
		if st.get("tracer", false):
			ray(p - way * minf(1.7, p.distance_to(o.from) + 0.1), p, 0.10, o.tint, 0.5, o.seed)
		elif st.body != "":
			_put_body(o, p, way, i)
	o["then"] = now
	o["k"] = k


func _put_body(o: Dictionary, p: Vector3, way: Vector3, i: int) -> void:
	var st: Dictionary = o.style
	var side := way.cross(Vector3.UP).normalized() if absf(way.y) < 0.98 else Vector3.RIGHT
	var b := Basis(way, side.cross(way).normalized(), side)
	var turn: float = (now - o.born) * TAU * float(st.get("spin", 0.0)) + i * 2.0 + o.seed * 6.0
	if st.has("whirl"):
		b = Basis(Vector3(0, 0.95, 0.3).normalized(), (now - o.born) * 24.0)
	elif st.get("tumble", false):
		b = Basis(side, turn) * b
	else:
		b = Basis(way, turn) * b
	bodies[st.body].put(Transform3D(b.scaled(Vector3.ONE * float(st.get("size", 1.0))), p), Color(o.tint.r, o.tint.g, o.tint.b, st.get("power", 1.0)), Color.WHITE)
	if float(st.get("power", 1.0)) > 1.0 and plain > 0.75:
		puff_now(Looks.GLOW, p - way * 0.12, 0.26 + 0.12 * float(st.get("size", 1.0)), Color(o.tint, 0.55))


func _tail(o: Dictionary, a: Vector3, b: Vector3, before: float, i: int, until := -1.0) -> void:
	if until < 0.0:
		until = now
	if a.distance_to(b) < 0.02:
		return
	var st: Dictionary = o.style
	var w: float = st.get("wide", 0.1) * (0.4 + 0.6 * plain)
	var life: float = st.get("life", 0.2) * plain
	while o.long.size() <= i:
		o.long.append(0.0)
	var u0: float = o.long[i]
	var u1: float = u0 + a.distance_to(b)
	o.long[i] = u1
	match st.get("trail", ""):
		"light":
			ribbon(LIGHT, a, b, w, before, until, life, whose(o.team, st.get("tint", o.tint)), 0.0, u0, u1, o.seed)
		"both" when plain < 0.75: # the light of it is enough
			ribbon(LIGHT, a, b, w * 0.95, before, until, 0.10, o.tint, 0.0, u0, u1, o.seed)
		"smoke", "both":
			ribbon(HAZE, a, b, w * 1.5, before, until, life, Color(st.get("tint", Shots.SMOKE), 0.62), st.get("heat", 0.0), u0, u1, fmod(o.seed + i * 0.37, 1.0))
			if st.trail == "both":
				ribbon(LIGHT, a, b, w * 0.95, before, until, 0.10, o.tint, 0.0, u0, u1, o.seed)
		"drip":
			ribbon(HAZE, a, b, w, before, until, life, Color(o.tint * 0.9, 0.42), 0.0, u0, u1, o.seed)
			if luck() < 0.5:
				puff(Looks.DROP, b, spread(0.5, 0.2), w * 0.6, 0.03, 0.45, o.tint, 9.0, 0.8)


func _hit(o: Dictionary, p: Vector2) -> void:
	if not sees(p):
		return
	var at := Vector3(p.x, o.h, p.y)
	if not o.gone:
		_let_go(o)
	if o.prev.is_empty() or (o.prev[0] as Vector3).distance_to(at) > 0.05:
		_fly(o, 1.0)
	var t: RefCounted = world.unit(o.t)
	var way := _aim_way(o)
	at = skin_of(t, at, way)
	_note(t, {"shell": "blast", "missile": "blast", "pod": "blast", "slowing": "blast", "light": "burn", "storm": "burn"}.get(o.style.hit, "pierce"), way)
	call("hit_" + o.style.hit, o, at, way, t)


## Who casts tells it to units3d.gd, for the clip. An ability may have a look of its own: cast_<name> in a faction's file.
func _on_cast(e: Dictionary) -> void:
	units.casts[e.u] = e.a
	units.cast_at[e.u] = world.tick
	var u: RefCounted = world.unit(e.u)
	var drawn := false
	if u != null and (sees(e.pos) or sees(e.to)):
		drawn = spells.say("cast_" + e.a, [spells, u, e])
	for look: GDScript in [Humans]:
		if u != null and look.has_method("cast_" + e.a):
			if sees(e.pos) or sees(e.to):
				look.call("cast_" + e.a, self, u, e)
			return
	if drawn or u == null or spells.has("done_" + e.a) or spells.has("held_" + e.a):
		return
	if (world.Defs.ABILITIES[e.a].has("to") or world.Defs.ABILITIES[e.a].has("grow")) and (sees(e.pos) or sees(e.to)):
		spells.say("change_" + race_of(u), [spells, u, e])
	elif not world.Defs.ABILITIES[e.a].has("to"):
		super(e)


func _on_morph(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if u != null and sees(e.pos) and not spells.say("changed_" + race_of(u), [spells, u]):
		super(e)


func _on_power(e: Dictionary) -> void:
	if (sees(e.pos) or not world.Defs.POWERS[e.k].aim) and not spells.say("cast_" + e.k, [spells, null, e]):
		super(e)


func _on_strike(e: Dictionary) -> void:
	if sees(e.pos) and not spells.say("strike_" + e.tone, [spells, e]):
		super(e)


func _on_spray(_e: Dictionary) -> void: # held_caustic draws the stream
	pass


func _on_tongue(e: Dictionary) -> void:
	if not spells.mine(e):
		super(e)


## The Blight's angler casts: a thin line from his rod with the bait at its end, in step with his clip (there at 0.27 s, home at 0.56 s).
func _line(u: RefCounted, a: Vector3, b: Vector3, what: String) -> void:
	if u.kind != "blight_spine":
		super(u, a, b, what)
		return
	during(0.16, 0.40, func(age: float, _delta: float) -> void:
		var k := ease(age / 0.11, 2.0) if age < 0.11 else (1.0 if age < 0.19 else 1.0 - smoothstep(0.19, 0.40, age))
		var from: Vector3 = units.place_of(u.id, "tip", a)
		var p := from.lerp(b, k) + Vector3(0, 0.5 * sin(PI * k), 0)
		ray(from, p, 0.045, Color(0.52, 0.30, 0.95), 0.0)
		bodies.lamp.put(Transform3D(Basis(Vector3.UP, age * 9.0).scaled(Vector3.ONE * 0.95), p), Color(0.62, 0.28, 1.0, 1.3), Color.WHITE))
	later(0.27, func() -> void:
		film(SPLASH, b, 0.18, 0.55, 0.35, Color(0.60, 0.32, 0.95, 0.9), LIQUID, 0.0, Vector3.ZERO, FACE, luck() * TAU, 3.0, 2.0)
		light(b, Color(0.62, 0.28, 1.0), 2.0, 3.5, 0.16))


func _on_mend(e: Dictionary) -> void:
	if not spells.mine(e):
		super(e)


## What belongs to a spell is drawn by it.
func _on_boom(e: Dictionary) -> void:
	if not spells.mine(e) and not leaders.mine(e):
		super(e)


func _on_blink(e: Dictionary) -> void:
	if not spells.mine(e):
		super(e)


func _on_ring(e: Dictionary) -> void:
	if e.r >= 10.0: # a howl: so wide that dust and light would hide the whole battle
		if sees(e.pos):
			_wide_howl(land_at(e.pos), e.r)
	elif not spells.mine(e):
		super(e)


## Sound that runs over the land: thin waves, one after the other, and rings of breath out of the pipes.
func _wide_howl(g: Vector3, r: float) -> void:
	for i in 4:
		spells.lay(Spells.WAVE, Spells.ROT, g, 1.5, r * (1.0 - 0.12 * i), 0.95, 9.0, i * 0.17, luck() * TAU, Color(1, 1, 1, 0.5 - 0.08 * i))
		spells.film(Spells.RING, Spells.ROT, g + Vector3(-0.6, 4.2, 0), 0.4, 2.0 + 0.3 * i, 0.6, i * 0.17, Vector3(0, 2.2, 0), Spells.FACE, luck() * TAU, 2.0, 0.0, Spells.SMOKE, Color(1, 1, 1, 0.7))


func _on_grew(e: Dictionary) -> void:
	if sees(e.pos) and world.unit(e.u) != null:
		leaders.grew(world.unit(e.u))


func _on_saved(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if sees(e.pos) and u != null and not spells.say("saved", [spells, u, world.players[u.owner].up("g_oath") > 0]):
		super(e)


func _on_beam(e: Dictionary) -> void:
	if e.get("color", "") == "ffd24a" and e.get("wide", 0) == 2: # Nectar: a Nurse Bee's honey, in a small bow
		if sees(e.pos):
			spells.lob(Spells.SUN, land_at(e.pos, Units.FLY), land_at(e.to, 0.7), 0.5, 0.09, 0.30, 0.22)
		return
	if not spells.mine(e):
		super(e)


func _on_nuke(e: Dictionary) -> void:
	if not spells.mine(e):
		super(e)


func _on_fungus(e: Dictionary) -> void:
	if not spells.mine(e):
		super(e)


## The beam of who aims leaves from his weapon, not from his belly.
func _over(p: Vector2) -> Vector3:
	for team in 2:
		for u: RefCounted in world.near(p, 0.05, team):
			if u.pos.distance_squared_to(p) < 0.01 and units.casts.get(u.id, "") in ["snipe", "yamato", "yamato_free"] and world.tick - u.cast_tick < 60:
				return tip_of(u)
			if u.pos.distance_squared_to(p) < 0.01 and units.heals(u, world.tick):
				return tip_of(u)
	return super(p)


## For what came and went within a tick.
func _on_land(e: Dictionary) -> void:
	for o: Dictionary in _shots:
		if o.s.p == e.pos:
			return
	if not sees(e.pos):
		return
	var u: RefCounted = null
	for f: Dictionary in world.events:
		if f.e == "fire" and f.w.fx == e.fx and f.to.distance_to(e.pos) < 0.6:
			u = world.unit(f.u)
			break
	if u == null:
		return
	var o := _new_shot({"u": u, "fx": e.fx, "to": e.pos, "p": e.pos, "was": e.was, "t": 0, "v": 22.0, "arc": false})
	o.h = land_at(e.pos, 0.7).y
	_hit(o, e.pos)


# --- hits, each for its weapon ---

func hit_pierce(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	film(WISP, at, 0.18, 0.5, 0.26, o.tint, P_CYAN if o.team == 0 else P_RED, 0.0, way * 1.2, FACE, luck() * TAU)
	puff(Looks.GLOW, at, Vector3.ZERO, 0.4, 0.45, 0.09, Color(o.tint, 0.75))
	hurt(t, at, way, 1.0)


## A dull thud, blue rings and grit that clings.
func hit_slowing(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	var g := land_at(Vector2(at.x, at.z))
	film(BOOM, at, 0.45, 0.62, 0.45, Color(0.55, 0.58, 0.64, 0.85), P_CYAN if o.team == 0 else P_RED, 0.0, Vector3(0, 0.4, 0), FACE, luck() * TAU)
	film(RING, g + Vector3(0, 0.1, 0), 0.6, 1.05, 0.6, Color(0.62, 0.68, 0.78, 0.6), P_CYAN, 0.0, Vector3.ZERO, FLAT, luck() * TAU)
	sparks(at, -way * 0.3, 5, 3.6, o.tint)
	light(at, o.tint, 2.4, 3.0, 0.2)
	scar(ASH, g, 0.85, 4.0, luck() * TAU, Color(0.85, 0.92, 1.1))
	hurt(t, at, way, 1.6)


## Where a shell bursts: behind whom it has just killed, as the camera sees it.
func past_the_dead(at: Vector3) -> Vector3:
	for e: Dictionary in world.events:
		if e.e == "die" and not e.structure and e.pos.distance_squared_to(Vector2(at.x, at.z)) < (e.r + 0.9) * (e.r + 0.9):
			return at + (-cam.basis.z * (e.r + 1.2) if e.air else Vector3(0, 0.15, -e.r - 0.8))
	return at


func hit_shell(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	fireball(past_the_dead(at), o.style.get("r", 1.0) * (0.4 + 0.6 * plain), 0.0, way)
	hurt(t, at, way, 3.0)


func hit_missile(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	fireball(past_the_dead(at), o.style.get("r", 0.7) * (0.4 + 0.6 * plain), 0.0, way)
	if plain > 0.75:
		later(0.07, func() -> void: fireball(at + spread(0.4, 0.4), 0.55, 0.0, way))
	hurt(t, at, way, 2.0)


func hit_bullets(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	for i in 3:
		var p := at + spread(0.3, 0.35)
		sparks(p, -way * 0.5, 2, 3.4, Color(1.0, 0.8, 0.5), i * 0.05)
		if i > 0:
			ribbon(LIGHT, o.from, p, 0.07, now + i * 0.05, now + i * 0.05 + 0.03, 0.05, o.tint)
	if luck() < 0.35:
		scar(POCKS, land_at(Vector2(at.x, at.z)), 0.55, 6.0, luck() * TAU)
	hurt(t, at, way, 1.2)


## It goes in and stays there a while, or in the ground behind.
func hit_quill(_o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	hurt(t, at, way, 1.3)
	var g := land_at(Vector2(at.x, at.z) + Vector2(way.x, way.z) * _rng.randf_range(0.4, 0.9) + Vector2.from_angle(luck() * TAU) * 0.3)
	bit(splints, at, (g - at) * 3.0 + Vector3(0, 1.6, 0), 0.09, g.y + 0.10, 3.2, Color(0.88, 0.80, 0.62), 2.6)
	film(PUFF, g, 0.12, 0.35, 0.4, earth(g, 0.45), DUST, 0.1, Vector3(0, 0.4, 0), FACE, luck() * TAU)


func hit_larva(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	film(STRINGS, at, 0.6, 1.15, 0.75, Color(o.tint, 0.96), LIQUID, 0.0, way * 1.2, FACE, luck() * TAU, 2.5, 1.0)
	film(GUSH, at - Vector3(0, 0.2, 0), 0.45, 0.8, 0.5, Color(o.tint * 0.8, 0.95), LIQUID, 0.02)
	throw_(chips, at, 5, way * 0.5, 3.0, 0.07, Color(0.42, 0.33, 0.14)) # its skin
	var g := land_at(Vector2(at.x, at.z))
	scar(GOO, g, 0.7, 8.0, luck() * TAU, o.tint * 0.7, 1.0, 1.0, 0.06)
	hurt(t, at, way, 2.0)
	thump(g, 0.8, 0.0, 0.6)


func hit_goo(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	gore(at, o.style.get("r", 0.5), o.tint, 0.0, luck() < 0.6)
	hurt(t, at, way, 1.0)


## A seed as heavy as a stone: light, splinters, and leaves that float down.
func hit_pod(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	var r: float = o.style.get("r", 0.9)
	film(BOOM + _rng.randi() % 2, at, r * 0.85, r * 1.15, 0.7, Color(0.66, 0.52, 0.28, 0.85), P_GOLD, 0.0, Vector3(0, 0.6, 0) + way * 0.5, FACE, luck() * TAU)
	glimmer(at, r, P_GOLD, o.tint)
	throw_(splints, at, 6, way * 0.4, 4.0, 0.10, Color(0.62, 0.44, 0.22), 0.4, 0.0, 1.6)
	throw_(leaves, at, 6, Vector3.UP * 0.4, 3.0, 0.13, Color(0.46, 0.62, 0.20), 0.0, 0.0, 1.0, 4.0)
	var g := land_at(Vector2(at.x, at.z))
	scar(SCORCHED, g, r * 0.85, 8.0, luck() * TAU, Color(1.2, 1.05, 0.8, 0.8))
	hurt(t, at, way, 2.5)


func hit_thorn(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	film(WISP, at, 0.16, 0.45, 0.28, o.tint, P_GREEN if o.team == 0 else P_RED, 0.0, way, FACE, luck() * TAU)
	throw_(leaves, at, 2, -way * 0.3, 2.0, 0.10, Color(0.40, 0.62, 0.26), 0.0, 0.0, 1.0, 5.0)
	hurt(t, at, way, 1.2)


func hit_light(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	glimmer(at, o.style.get("r", 0.7) * (0.4 + 0.6 * plain), P_GOLD if o.team == 0 else P_RED, o.tint)
	hurt(t, at, way, 1.5)


## Mud off a wet reed.
func hit_mud(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	spells.film(Spells.SPLASH, Spells.MIRE, at, 0.30, 0.55, 0.38, 0.0, way * 0.8, FACE, luck() * TAU)
	_drops(at, -way * 0.3, Color(0.34, 0.36, 0.16), 3, 0.0)
	hurt(t, at, way, 1.0)


func hit_storm(o: Dictionary, at: Vector3, way: Vector3, t: RefCounted) -> void:
	Arms.strike(self, o, at, t)
	hurt(t, at, way, 2.5)


# --- weapons that throw nothing ---

func _on_fire(e: Dictionary) -> void:
	if units.by_id.has(e.u):
		units.by_id[e.u]["blow"] = e.w
	var u: RefCounted = world.unit(e.u)
	if u == null and e.kind != "bloater" and sees(e.pos): # who blows himself up is gone by now; the Bloater has _light_out
		var last := Looks.read(e.w.fx)
		if last.how == "x":
			boom(land_at(e.pos, 0.35), last.boom, last.tone)
	if u == null or not (sees(e.pos) or sees(e.to)):
		return
	var t: RefCounted = world.unit(e.t)
	var look := Looks.read(e.w.fx)
	if t != null and u.channel.get("a", "") == "barrage":
		spells.say("shot_barrage", [spells, u, t])
		return
	if u.buff("locking") and t != null: # the sim sends no shot for these
		Humans.locked(self, u, t, e)
		return
	if look.how in ["p", "s"]:
		return # its shot does the rest
	var b := body_of(t) if t != null else land_at(e.to, 0.6)
	var a := tip_of(u)
	var way := (b - a).normalized()
	match look.how:
		"m":
			_note(t, "cut", way)
			_blow(u, t, b)
		"i":
			_note(t, "blast", way)
			_siege(u, t, a, b)
		"b":
			_note(t, "burn", way)
			if float(e.w.cd) > 1.0:
				super(e)
			else:
				var since: float = now
				if _beams.has(u.id) and _beams[u.id].t == e.t:
					since = _beams[u.id].since
				_beams[u.id] = {"t": e.t, "until": world.tick + int(float(e.w.cd) * 20.0) + 3, "tone": whose(u.team, _ray_tone(race_of(u), look.what)), "w": 0.12 + 0.07 * u.r, "since": since}
		"d":
			_note(t, "pierce", way)
			Arms.seeds(self, a, b, t)
		"w":
			_note(t, "burn", way)
			var across := way.cross(Vector3.UP).normalized() * float(e.w.sweep[0])
			_sweeps.append({"id": u.id, "a": b - across, "b": b + across, "born": now + delay(u), "life": 0.38, "last": Vector3.INF, "tint": whose(u.team, Color(1.0, 0.74, 0.26))})
		"l":
			_note(t, "burn" if look.what == "fire" else "pierce", way)
			if look.what == "fire":
				Arms.flames(self, u, e.w)
				for i in 3 if world.players[u.owner].up("blue_flame") == 0 else 0:
					film(FLAME, land_at(u.pos + Vector2(way.x, way.z) * (1.2 + i * 1.1)), 0.4, 0.55, 1.0 + 0.5 * luck(), Color(SOOT, 0.8), P_FIRE, 0.3 + i * 0.08)
			elif look.what == "spine":
				Arms.spines(self, u, b, e.w)
			else:
				super(e)
		_:
			super(e)


## The gun dug in: a sheet of fire, a streak that hops over the field, earth thrown up, a hole that stays.
func _siege(u: RefCounted, t: RefCounted, a: Vector3, b: Vector3) -> void:
	var g := land_at(Vector2(b.x, b.z))
	var flat := (Vector3(b.x, a.y, b.z) - a).normalized()
	var up := (flat + Vector3(0, 0.45, 0)).normalized()
	a -= flat * 0.45 + Vector3(0, 0.05, 0) # where the muzzle is when the flash is seen: the barrel jumps back at once
	loose_cannon({"style": {"gun": 2.4}, "at": body_of(u, 0.0)}, a, up)
	thump(land_at(u.pos), 2.4)
	light(a, Color(1.0, 0.66, 0.36), 4.5, 8.0, 0.13)
	jolt(a, 0.10)
	var far := a.distance_to(b)
	var fly := clampf(far * 0.012, 0.07, 0.15)
	var was := a
	var hop := minf(far * 0.16, 2.6)
	for i in range(1, 13): # its way, all at once: each piece shows when it has come so far
		var k := i / 12.0
		var p := a.lerp(g + Vector3(0, 0.2, 0), k) + Vector3(0, 4.0 * k * (1.0 - k) * hop, 0)
		var t0 := now + fly * (k - 1.0 / 12.0)
		ribbon(LIGHT, was, p, 0.24, t0, t0 + fly / 12.0, 0.11, whose(u.team, Color(1.0, 0.70, 0.32)), 0.0, i, i + 1)
		ribbon(HAZE, was, p, 0.17, t0, t0 + fly / 12.0, 0.75, Color(Shots.SMOKE, 0.42), 1.0, i - 1, i)
		was = p
	var thick := _dusty(g)
	if not thick:
		film(DIRT, g, 0.95, 1.15, 0.62, earth(g, 0.85), DUST, fly)
		film(RING, g + Vector3(0, 0.12, 0), 1.2, 2.1, 0.45, earth(g, 0.5), DUST, fly, Vector3.ZERO, FLAT, luck() * TAU)
		if _hard(g):
			scar(SLAB, g, 1.15, 26.0, luck() * TAU, _soil(g) * 0.6, 1.0, 0.0, fly + 0.03)
			scar(SCORCHED + 1, g, 1.25, 26.0, luck() * TAU, Color.WHITE, 1.0, 0.0, fly + 0.03)
		else:
			scar(CRATER, g, 1.5, 26.0, luck() * TAU, _soil(g), 1.0, 0.0, fly + 0.03)
	var mid := g + Vector3(0, 0.45, 0)
	var past := past_the_dead(mid)
	fireball(past if past != mid else mid + cam.basis.z * 0.9, 0.85 if thick else 1.1, fly)
	throw_(chips, g + Vector3(0, 0.3, 0), 13, Vector3.UP * 0.7, 6.0, 0.13, earth(g) * 0.75, 0.5, fly)
	jolt(b, 0.24, fly)
	if t != null:
		later(fly, func() -> void: hurt(t, skin_of(t, b, flat), Vector3(0, 0.6, 0), 3.0))


## Violet is the Blight's alone: who else has it in his numbers shines in moonlight or coral.
static func _ray_tone(race: String, hex: String) -> Color:
	var c := Color("#" + hex)
	if race == "blight" or c.s < 0.2 or c.h < 0.66 or c.h > 0.95:
		return c
	return Color(0.72, 0.87, 1.0) if c.h < 0.80 else Color(1.0, 0.62, 0.48)


## The paint nearest to the colour of a beam, for its light on the land.
static func _shine_of(c: Color) -> int:
	if c.r > c.g * 1.6:
		return Spells.BLOOD if c.b < c.g * 1.5 else Spells.PETAL
	if c.b > c.r * 1.15:
		return Spells.BLUE
	return Spells.SUN if c.r > c.g * 0.95 else Spells.LEAF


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
		var a := tip_of(u)
		var b := body_of(t)
		var way := (b - a).normalized()
		b = skin_of(t, b, way)
		var hot := clampf((now - float(o.get("since", now))) / 2.2, 0.0, 1.0)
		ray(a, b, o.w * (1.15 + 0.85 * hot) * (0.2 + 0.8 * plain), o.tone, hot, fmod(id * 0.37, 1.0))
		if not t.air:
			spells.lay_now(Spells.LIGHT, _shine_of(o.tone), land_at(t.pos), t.r + 0.8 + 0.7 * hot + 0.12 * sin(now * 39.0 + id), 0.25, 9.0)
		puff_now(Looks.GLOW, a, plain * (0.35 + 0.2 * hot), Color(o.tone, 0.8))
		puff_now(Looks.GLOW, b, plain * (0.30 + 0.28 * hot + 0.05 * sin(now * 47.0)), Color(o.tone.lerp(Color(1.0, 0.72, 0.42), hot * 0.8), 0.9))
		if luck() < plain * delta * (5.0 + 5.0 * hot): # it eats in: sparks spray off, whiter to orange as it heats
			film(SPALL, b, plain * (0.45 + 0.35 * hot), plain * (0.65 + 0.5 * hot), 0.3, Color.WHITE, P_CYAN if hot < 0.45 else P_FIRE, 0.0, -way * 0.8, FACE, luck() * TAU)
		if luck() < plain * delta * (10.0 + 22.0 * hot):
			sparks(b, -way * 0.5, 2, 3.0 + 2.5 * hot, o.tone.lerp(Color(1.0, 0.9, 0.7), hot))
		if luck() < plain * delta * (3.0 + 8.0 * hot):
			film(PUFF + _rng.randi() % 2, b, 0.15, 0.42 + 0.3 * hot, 0.8, Color(0.72, 0.74, 0.78, 0.42), P_CYAN, 0.0, Vector3(0, 1.1, 0) - way * 0.4, FACE, luck() * TAU, 1.2)
		if hot > 0.35 and luck() < plain * delta * 3.0:
			hurt(t, b, way, 1.0)
		if luck() < plain * delta * 9.0:
			light(b, o.tone, 1.4 + 2.4 * hot, 2.6 + 1.6 * hot, 0.14)


## The ray of the Sun Reed walks over them and leaves the ground burning.
func _show_sweeps() -> void:
	var keep: Array = []
	for s: Dictionary in _sweeps:
		var k: float = (now - s.born) / s.life
		var u: RefCounted = world.unit(s.id)
		if u == null or k >= 1.0:
			continue
		keep.append(s)
		var a := tip_of(u)
		if k < 0.0:
			puff_now(Looks.GLOW, a, 0.5, Color(s.tint, 0.8))
			continue
		var p: Vector3 = s.a.lerp(s.b, smoothstep(0.0, 1.0, k))
		p.y = ground.height_at(Vector2(p.x, p.z)) + 0.12
		ray(a, p, 0.30, s.tint, 0.55, 0.3)
		spells.lay_now(Spells.LIGHT, _shine_of(s.tint), p, 1.7 + 0.2 * sin(now * 41.0), 0.15, 9.0)
		puff_now(Looks.GLOW, a, 0.7, Color(s.tint, 0.9))
		puff_now(Looks.GLOW, p, 0.95, Color(1.0, 0.8, 0.45, 0.9))
		if s.last == Vector3.INF:
			s.last = p
			light(p, s.tint, 4.0, 4.5, s.life + 0.1)
		var d: Vector3 = p - s.last
		if d.length() > 0.42:
			var g: Vector3 = (p + s.last) * 0.5
			scar(BURNT, g, 0.62, 8.0, atan2(d.z, d.x), Color.WHITE, maxf(1.0, d.length() / 0.8))
			film(FLAME, g, 0.36, 0.55, _rng.randf_range(0.9, 2.0), Color(SOOT, 0.7), P_FIRE)
			film(FLAME, s.last + spread(0.25, 0.0), 0.22, 0.36, _rng.randf_range(0.8, 1.6), Color(SOOT, 0.7), P_FIRE, 0.06)
			sparks(g, Vector3.UP * 0.5, 3, 3.6, Color(1.0, 0.78, 0.4))
			film(PUFF, g + Vector3(0, 0.2, 0), 0.2, 0.55, 1.1, Color(SMOKY, 0.4), P_FIRE, 0.1, Vector3(0, 0.9, 0), FACE, luck() * TAU, 1.0)
			s.last = p
	_sweeps = keep


# --- blows ---

func _blow(u: RefCounted, t: RefCounted, b: Vector3) -> void:
	var h := delay(u, 0.7) # a blow lands when the clip says
	var a := body_of(u, 0.5)
	var way := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
	var g := land_at(Vector2(b.x, b.z))
	b = skin_of(t, b, way)
	var turn := atan2(way.z, way.x)
	var heavy: bool = u.r >= 0.85
	var own: Dictionary = Units.Hd.Schemes.of(u.d)
	var bone := P_BONE if own.is_empty() else P_FIRE # the teeth of who wears a scheme glow
	match fights_as(u.d, u.kind):
		"thornblade", "nightthorn":
			var c := whose(u.team, Color(0.55, 1.0, 0.62) if u.kind == "thornblade" else Color(0.66, 0.84, 1.0))
			_swing(u, 0.42, c, 0.2, true)
			for i in 2:
				later(h + i * 0.17, func() -> void:
					if t != null:
						_slash(b, turn + (0.45 if i == 0 else -0.5), 1.0, (P_GREEN if u.kind == "thornblade" else P_CYAN) if u.team == 0 else P_RED)
						hurt(t, b, way, 1.4))
		"hunger_it":
			spells.say("bites", [spells, u, b, way, h])
			later(h, func() -> void: hurt(t, b, way, 3.0))
		"rhino", "pack_alpha":
			_swing(u, 0.35, Color(0.85, 0.74, 0.56, 0.6) if own.is_empty() else Color(own.second, 0.7), 0.22)
			var g2 := land_at(Vector2(b.x, b.z) - Vector2(way.x, way.z) * 0.25)
			later(h, func() -> void:
				scar(GOUGES, g2, 1.0, 10.0, turn + 0.25, _soil(g2), 1.35)
				film(DIRT, g2, 0.7, 0.9, 0.55, earth(g2, 0.8), DUST)
				thump(g2, 1.35)
				film(ARC, b - way * 0.9, 1.7, 2.0, 0.32, Color.WHITE, bone, 0.0, Vector3.ZERO, FLAT, -turn) # what stands beside is caught too
				film(ARC, b - way * 0.6 + Vector3(0, 0.25, 0), 1.2, 1.5, 0.30, Color.WHITE, bone, 0.04, Vector3.ZERO, FLAT, -turn - 0.5)
				hurt(t, b, way, 3.0)
				jolt(g2, 0.07))
		"wolf", "mothling", "ore_beetle":
			var jaw := 0.55 if u.kind == "mothling" else 1.0
			later(h, func() -> void: # two rows of teeth close
				film(NAILS, b, 0.62 * jaw, 0.72 * jaw, 0.28, Color.WHITE, bone, 0.0, Vector3.ZERO, FACE, _rng.randf_range(-0.9, 0.9))
				film(NAILS, b, 0.52 * jaw, 0.60 * jaw, 0.28, Color.WHITE, bone, 0.05, Vector3.ZERO, FACE, PI + _rng.randf_range(-0.6, 0.6))
				hurt(t, b, way, 1.3 * jaw, 0.07)
				if luck() < 0.3:
					scar(BLOOD, g, 0.3, 6.0, luck() * TAU, Color.WHITE if stuff(t) != "rot" else ICHOR_STAIN, 1.0, 0.8))
		_:
			if u.d.flesh in ["blight", "stone"] and heavy: # clubs and fists
				var big: bool = u.r > 1.2
				_swing(u, h + 0.18, Color(0.60, 0.55, 0.58, 0.3), 0.24)
				later(h, func() -> void:
					scar(SLAB if big else CRACKED, g, 1.45 if big else 0.95, 14.0, luck() * TAU, _soil(g))
					thump(g, 2.0 if big else 1.3)
					if not _dusty(g):
						film(DIRT, g, 0.95 if big else 0.6, 1.2 if big else 0.8, 0.6, earth(g, 0.8), DUST)
					throw_(chips, g, 8 if big else 4, Vector3.UP * 0.8, 4.4, 0.13 if big else 0.09, Color(0.42, 0.36, 0.31))
					hurt(t, b, (way + Vector3.UP * 0.5).normalized(), 3.0)
					jolt(g, 0.16 if big else 0.07))
			else:
				var c: int = {"plants": P_GREEN, "blight": P_ROT, "beasts": bone}.get(u.d.flesh, P_BONE)
				later(h, func() -> void:
					if u.d.flesh == "blight":
						film(NAILS, b, 0.6, 0.7, 0.28, Color.WHITE, c, 0.0, Vector3.ZERO, FACE, _rng.randf_range(-0.8, 0.8))
					else:
						_slash(b, turn + _rng.randf_range(-0.5, 0.5), 0.7, c)
					hurt(t, b, way, 1.2))


## The air behind the real tip of what swings, while the clip swings it.
func _swing(u: RefCounted, seconds: float, tint: Color, wide: float, glows := false) -> void:
	if units.tip_of(u.id) != Vector3.INF and _swings.size() < 48:
		_swings.append({"id": u.id, "until": now + seconds, "last": Vector3.INF, "then": now, "tint": tint, "wide": wide * plain, "u": luck(), "glows": glows, "held": [], "way": Vector3.ZERO, "yaw": 0.0, "base": Vector3.ZERO})


## The light a Bloater had swallowed gets out: a white heart, rings that run as far as it hurts, and what he was made of.
func _light_out(g: Vector3, reach: float) -> void:
	var at := g + Vector3(0, 0.8, 0)
	var violet := Color(0.66, 0.30, 1.0)
	puff(Looks.GLOW, at, Vector3.ZERO, 1.5, 2.6, 0.20, Color(0.96, 0.86, 1.0, 0.95))
	light(at, Color(0.74, 0.42, 1.0), 9.0, reach * 2.6, 0.5)
	spells.lay(Spells.WAVE, Spells.ROT, g, reach * 0.5, reach, 0.9, 13.0)
	spells.lay(Spells.LIGHT, Spells.ROT, g, reach, reach * 1.1, 0.5)
	for i in 2:
		film(WISP, at, 1.2, reach * 0.85, 0.55 + 0.15 * i, violet, P_ROT, 0.04 * i, Vector3(0, 0.7, 0), FACE, luck() * TAU)
	for i in 7: # and it is thrown about him, as far as it reaches
		var a := TAU * (i + 0.5 * luck()) / 7.0
		var out := Vector3(cos(a), 0, sin(a))
		film(GUSH, g + out * reach * 0.38 + Vector3(0, 0.3, 0), 0.35, 0.85, 0.5, Color(ICHOR, 0.95), LIQUID, 0.02 + 0.05 * luck(), out * 3.0 + Vector3(0, 0.8, 0))
		scar(GOO, land_at(Vector2(g.x, g.z) + Vector2(out.x, out.z) * reach * _rng.randf_range(0.5, 0.85)), _rng.randf_range(0.25, 0.5), 9.0, luck() * TAU, ICHOR * 0.8, 1.0, 1.0, 0.22)
	sparks(at, Vector3.UP * 0.5, 16, 8.0, Color(0.86, 0.62, 1.0))
	thump(g, 1.9)
	jolt(g, 0.14)


## A house of the Blight ends beside its clip: its light bursts, then it comes down; into the Wound the earth falls after the roots.
func _house_of_the_dead(g: Vector3, r: float, burst: float, down: float, hole: bool) -> void:
	later(burst, func() -> void: _light_out(g, r * 1.5))
	for i in 9 if hole else 0:
		later(0.75 + 0.11 * i, func() -> void:
			var a := luck() * TAU
			var out := Vector3(cos(a), 0, sin(a))
			film(DIRT, g + out * r * 0.9 + Vector3(0, 0.3, 0), r * 0.35, r * 0.65, 0.7, earth(g, 0.8), DUST)
			throw_(chips, g + out * r * 0.8 + Vector3(0, 0.4, 0), 4, Vector3.UP * 1.1 - out * 0.6, 3.0, 0.13, Color(0.36, 0.30, 0.25)))
	later(down, func() -> void:
		thump(g, 2.6)
		jolt(g, 0.20)
		_dust(g, 11, r * 1.2)
		for i in 2: # under half its strength a mark has no embers in it
			scar(CRACKED, g, r * 1.5, 20.0, luck() * TAU, Color(_soil(g), 0.49)))


## The ground breaks open where somebody climbs out of it (clip `rise`).
func _show_risen() -> void:
	for r: Array in units.risen:
		var u: RefCounted = world.unit(r[0])
		if u == null or not sees(u.pos):
			continue
		var g := land_at(u.pos)
		var wide: float = u.r * 1.15
		for i in 2: # under half its strength a mark has no embers in it
			scar(CRATER, g, wide, 10.0 + float(r[1]), luck() * TAU, Color(_soil(g), 0.49), 1.0, 0.0, 0.05)
		for i in 5:
			later(float(r[1]) * (0.04 + 0.14 * i), func() -> void:
				var at := g + spread(wide * 0.7, 0.0)
				film(DIRT, at, wide * 0.45, wide * 0.75, 0.6, earth(at, 0.8), DUST)
				throw_(chips, at, 3, Vector3.UP * 0.9, 2.6, 0.06 + 0.03 * u.r, Color(0.36, 0.30, 0.25)))
	units.risen.clear()
	for b: Array in units.breaks.broken: # stones have come loose: dust where they broke and where they land
		if sees(b[0].pos):
			_shed(land_at(b[0].pos, 0.0), b[0].r, b[1])
	units.breaks.broken.clear()


static func _round(a: Vector3, b: Vector3, mid: Vector3, k: float) -> Vector3:
	var p := Vector2(a.x - mid.x, a.z - mid.z)
	var q := Vector2(b.x - mid.x, b.z - mid.z)
	if p.length() < 0.3 or q.length() < 0.3 or absf(p.angle_to(q)) > 2.6:
		return a.lerp(b, k)
	var o := p.rotated(p.angle_to(q) * k).normalized() * lerpf(p.length(), q.length(), k)
	return Vector3(mid.x + o.x, lerpf(a.y, b.y, k), mid.z + o.y)


func _sweep_piece(s: Dictionary, o: Array) -> void:
	var mid := body_of(world.unit(s.id), 0.5) if world.unit(s.id) != null else (o[1] as Vector3)
	var was: Vector3 = o[0]
	var far: float = was.distance_to(o[1])
	var n := clampi(int(far * 7.0), 3, 14)
	for i in range(1, n + 1): # round the body, for it swings
		var k := i / float(n)
		var p := _round(o[0], o[1], mid, k)
		ribbon(LIGHT if s.glows else SWOOSH, was, p, s.wide * (0.5 if s.glows else 1.0), lerpf(o[2], o[3], k - 1.0 / n), lerpf(o[2], o[3], k), 0.17, o[5], 0.0, o[4] + far * (k - 1.0 / n), o[4] + far * k)
		was = p


func _show_swings() -> void:
	var keep: Array = []
	for s: Dictionary in _swings:
		var tip: Vector3 = units.tip_of(s.id)
		if now >= s.until or tip == Vector3.INF:
			continue
		keep.append(s)
		var node: Node3D = units.by_id[s.id].n
		var dt := maxf(now - s.then, 0.005)
		if s.last != Vector3.INF:
			var far: float = tip.distance_to(s.last)
			var way: Vector3 = (tip - s.last).normalized()
			var torn: bool = absf(angle_difference(node.rotation.y, s.yaw)) / dt > 9.0 or node.position.distance_to(s.base) / dt > 9.0 or far > 3.0
			if torn or far / dt < 2.5 or (s.held.size() > 0 and way.dot(s.way) < 0.3): # he turned or was moved, or the blade came back: no line across the field
				s.held = []
			if not torn and far / dt > 2.5:
				var c := Color(s.tint, s.tint.a * clampf(far / dt / 9.0, 0.25, 1.0))
				var piece := [s.last, tip, s.then, now, s.u, c]
				if s.held.is_empty(): # a single piece is no swing: it waits until the next goes on from it
					s.held = [piece]
				else:
					if s.held.size() == 1:
						_sweep_piece(s, s.held[0])
						s.held.append(0)
					_sweep_piece(s, piece)
			s.way = way
			s.u += far
		s.yaw = node.rotation.y
		s.base = node.position
		s.last = tip
		s.then = now
	_swings = keep


## A cut across a body: a bow of streaks that runs from one side to the other, a little tilted.
func _slash(b: Vector3, turn: float, r: float, burns: int, tint := Color.WHITE) -> void:
	r *= 0.4 + 0.6 * plain
	film(ARC, b - Vector3(cos(turn), -0.1, sin(turn)) * r * 0.62, r * 1.05, r * 1.25, 0.27, tint, burns, 0.0, Vector3.ZERO, FLAT, -turn)


## Who charges drags light, dust and leaves behind.
func _show_runs(delta: float) -> void:
	for id: int in _runs.keys():
		var u: RefCounted = world.unit(id)
		if u == null or not u.buff("charging"):
			_runs.erase(id)
	for u: RefCounted in states._busy:
		if not u.buffs.has("charging") or not units.by_id.has(u.id):
			continue
		var p := body_of(u, 0.45)
		if _runs.has(u.id) and p.distance_to(_runs[u.id][0]) > 0.02 and p.distance_to(_runs[u.id][0]) < 2.0:
			var w: Array = _runs[u.id]
			var c := whose(u.team, Color(0.5, 1.0, 0.6))
			ribbon(LIGHT, w[0], p, 0.42, w[1], now, 0.36, Color(c, 0.65))
			ribbon(HAZE, w[0] - Vector3(0, 0.4, 0), p - Vector3(0, 0.4, 0), 0.3, w[1], now, 0.6, earth(p, 0.4), 0.0, w[2], w[2] + p.distance_to(w[0]))
			if luck() < delta * 24.0:
				throw_(leaves, p, 1, Vector3.ZERO, 1.6, 0.12, Color(0.42, 0.62, 0.24), 0.0, 0.0, 1.0, 4.0)
			_runs[u.id] = [p, now, w[2] + p.distance_to(w[0])]
		else:
			_runs[u.id] = [p, now, 0.0]


## Something comes down out of the sky: its shade grows, a streak, the blow.
func _on_pod(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if u == null or not sees(e.pos):
		return
	if u.d.scheme == "hunger": # his come from below
		spells.say("risen", [spells, u])
		return
	var g := land_at(e.pos)
	var race := race_of(u)
	landing[u.id] = now + POD
	var size: float = 0.75 + u.r * 0.75
	if (race != "humans" or not brood.pod(u.owner, g + Vector3(-7, 26, -5), g, POD)) and _falls.size() < FALLS:
		_falls.append({"born": now, "from": g + Vector3(-7, 26, -5), "to": g + Vector3(0, size * 0.5, 0), "size": size, "race": race, "life": POD})
	spells.lay(Spells.BURNT, Spells.EARTH, g, size * 0.3, size * 1.2, POD, 9.0, 0.0, 0.0, Color(0.25, 0.25, 0.35, 0.6))
	film(SPALL, g + Vector3(0, 0.4, 0), size * 0.8, size * 1.1, 0.16, Color.WHITE, P_GOLD if race == "humans" else P_BONE, POD)
	film(RING, g + Vector3(0, 0.08, 0), size * 0.9, size * 1.7, 0.55, earth(g, 0.9), DUST, POD, Vector3.ZERO, FLAT)
	film(DIRT, g, size * 0.6, size * 0.9, 0.5, earth(g, 0.9), DUST, POD)
	spells.lay(Spells.HOLE, Spells.EARTH, g, size * 0.75, size * 0.75, 2.6, 9.0, POD, luck() * TAU, Color(1.3, 1.25, 1.2, 0.85))
	_debris(g + Vector3(0, 0.6, 0), g.y, some(6), 4.2, _shell_tint(race), 0.24, 0.35, POD, 1.6)
	jolt(g, 0.16, POD)


func _fall_tail(a: Vector3, b: Vector3, f: Dictionary) -> void:
	spells.stroke_now(Spells.OF_RACE[f.race], a, b, 0.02, f.size * 0.42, 1, 0.6)


# --- deaths ---

## Its last wound, else what came down beside it in this tick: the sim tells of a death before the blow, and only of the one aimed at.
func _cause_of(e: Dictionary) -> void:
	_cause[e.id] = _what_killed(e) + [true]


func _what_killed(e: Dictionary) -> Array:
	var c: Array = _cause.get(e.id, ["", Vector3.ZERO, -9.0])
	_cause.erase(e.id)
	if c.size() > 3:
		return c
	if _blows_of != world.tick:
		_sort_blows()
	for f: Dictionary in _blows.get(e.id, []) + _wide: # in the order they fell
		var how := ""
		if f.e == "fire":
			var way2: Vector2 = (f.to - f.pos).normalized()
			if f.how == "w":
				var side: Vector2 = way2.orthogonal() * float(f.w.sweep[0])
				if Geometry2D.get_closest_point_to_segment(e.pos, f.to - side, f.to + side).distance_to(e.pos) < e.r + 0.7:
					how = "burn"
			elif f.t == e.id or f.to.distance_to(e.pos) < 1.6 + e.r:
				how = {"i": "blast", "b": "burn", "m": "cut", "l": "burn"}.get(f.how, "")
			if how != "":
				return [how, Vector3(way2.x, 0, way2.y), now]
		elif f.pos.distance_to(e.pos) < e.r + 1.2:
			var bursts: bool = Shots.of("", Looks.read(f.fx).what).hit in ["shell", "missile", "pod"]
			if not bursts and f.pos.distance_to(e.pos) > e.r:
				continue
			var out: Vector2 = (e.pos - f.pos if f.pos.distance_to(e.pos) > 0.3 else f.pos - f.was).normalized()
			return ["blast" if bursts else "pierce", Vector3(out.x, 0.0, out.y), now]
	return c


## The blows of this tick once, so that sixty who die do not each go through hundreds: who was hit, and what goes wide.
func _sort_blows() -> void:
	_blows_of = world.tick
	_blows = {}
	_wide = []
	for f: Dictionary in world.events:
		if f.e == "land":
			_wide.append(f)
		elif f.e == "fire":
			var b := {"e": "fire", "how": Looks.read(f.w.fx).how, "pos": f.pos, "to": f.to, "t": f.t, "w": f.w}
			if b.how in ["w", "i"]:
				_wide.append(b)
			else:
				if not _blows.has(f.t):
					_blows[f.t] = []
				_blows[f.t].append(b)


func _on_die(e: Dictionary) -> void:
	var c: Array = _what_killed(e)
	var d: Dictionary = world.Defs.UNITS[e.kind]
	if d.has("ghost") or states.mirages.has(e.id) or not sees(e.pos):
		super(e)
		return
	_beams.erase(e.id)
	var how: String = c[0] if now - float(c[2]) < 1.0 else ""
	var way: Vector3 = c[1] if how != "" else Vector3.ZERO
	var g := land_at(e.pos)
	var r: float = e.r
	if d.has("rail") and trains.fell(e) or hordes.fell(e):
		return
	if e.kind in Falls.BOSSES:
		Falls.boss(spells, e)
	if e.kind.begins_with("fort_gate") or e.kind.begins_with("fort_wall"):
		Falls.breaks(spells, e, e.kind.begins_with("fort_gate"))
		return
	if e.structure and ENDS.has(e.kind):
		_house_of_the_dead(g, r, ENDS[e.kind][0], ENDS[e.kind][1], e.kind == "wound")
		return
	if e.structure:
		_collapse(g, r, d.flesh)
		return
	if units.how.size() > 200:
		units.how.clear()
	units.how[e.id] = how
	if e.kind == "bloater":
		_light_out(g, 3.0)
	if how == "blast":
		_hurl(e, way, stuff_of(d))
	if how in ["burn", "blast"]:
		_char(e.id, 1.0 if how == "burn" else 0.5)
	var at := g + Vector3(0, (Units.FLY if e.air else 0.0) + r * 0.8, 0)
	if e.air:
		var down := Units.falls(d.art)
		thump(g, 0.8 + r, down)
		_dust(g, 7, 0.7 + r, down)
		scar(CRACKED, g, r * 1.1, 9.0, luck() * TAU, Color.WHITE, 1.0, 0.0, down)
	match d.flesh:
		"beasts", "blight":
			if how == "burn":
				_die_burnt(at, g, r)
			else:
				_die_wet(at, g, r, way, how, RED if d.flesh == "beasts" else ICHOR, d.flesh == "blight")
		"plants":
			_die_wood(at, g, r, way, how)
		"stone":
			_die_stone(at, g, r)
		_:
			if "mech" in d.attrs:
				Wrecks.burst(self, e, d.art, at, g, r, way)
			else:
				_die_mail(at, g, r, way, how)
	if how == "burn":
		var down := Units.falls(d.art) if e.air else 0.0 # the ground burns where he lands, when he lands
		for i in 1 + int(r * 2.0):
			film(FLAME, g + spread(r * 0.6, 0.0), 0.28 + 0.12 * r, 0.42 + 0.2 * r, _rng.randf_range(1.2, 2.2), Color(SOOT, 0.85), P_FIRE, down + i * 0.08)
		film(PUFF, g + Vector3(0, 0.4, 0), 0.3, 0.8 + 0.4 * r, 1.8, Color(SOOT, 0.55), P_FIRE, down + 0.1, Vector3(0.2, 1.1, 0), FACE, luck() * TAU, 0.8)
		scar(SCORCHED, g, 0.6 + 0.6 * r, 10.0, luck() * TAU, Color.WHITE, 1.0, 0.0, down)


static func stuff_of(d: Dictionary) -> String:
	return {"beasts": "flesh", "plants": "wood", "blight": "rot", "stone": "stone"}.get(d.flesh, "metal" if "mech" in d.attrs else "mail")


## A shell throws who dies of it, the lighter the further, and tears off what he wears.
func _hurl(e: Dictionary, way: Vector3, of: String) -> void:
	var o: Dictionary = units.by_id.get(e.id, {})
	if o.is_empty():
		return
	var at: Vector3 = o.n.position + Vector3(0, e.r, 0)
	var own: Color = Units.dye_of(o.art, o.owner)
	if of in ["metal", "mail", "wood"]: # the others burst anyway
		splash(of, at, way, 1)
	throw_(leaves, at, int(3 + 4 * e.r), way * 0.5, 4.2, 0.15 + 0.05 * e.r, own * 0.8, 0.0, 0.0, 1.5, 6.0) # cloth in his colour
	throw_(shards if of in ["metal", "mail"] else (splints if of in ["wood", "flesh"] else chips), at, int(3 + 5 * e.r), way * 0.6, 4.6, 0.12 + 0.05 * e.r, {"metal": own.lerp(Color(0.5, 0.5, 0.54), 0.5), "mail": own.lerp(Color(0.5, 0.5, 0.54), 0.6), "wood": Color(0.52, 0.36, 0.2), "flesh": Color(0.84, 0.76, 0.6)}.get(of, Color(0.44, 0.32, 0.5)), 0.3)
	if e.air or o.play == null or not o.play.has_animation("death"):
		return
	var from: Vector3 = o.n.position
	var far := clampf(1.15 - e.r * 0.55, 0.2, 0.9)
	way = Vector3(way.x, 0, way.z).normalized()
	var to := land_at(Vector2(from.x, from.z) + Vector2(way.x, way.z) * far)
	if absf(to.y - from.y) > 0.5 or ground.cell(floori(to.x), floori(to.z)) == 0:
		return
	var high := far * 0.65
	var body: Node3D = o.n
	body.create_tween().tween_method(func(k: float) -> void: body.position = from.lerp(to, k) + Vector3(0, sin(PI * k) * high, 0), 0.0, 1.0, 0.24 + 0.22 * far)


## Skin and cloth go black; only the HD material knows how.
func _char(id: int, much: float) -> void:
	var o: Dictionary = units.by_id.get(id, {})
	if not o.get("fine", false):
		return
	for m: MeshInstance3D in o.meshes:
		var t := m.create_tween().set_parallel()
		t.tween_method(func(k: float) -> void: m.set_instance_shader_parameter("charred", k), 0.0, much, 0.9)
		var glow := much * much
		t.tween_method(func(k: float) -> void: m.set_instance_shader_parameter("coals", k), 0.0, glow, 0.5)
		t.tween_method(func(k: float) -> void: m.set_instance_shader_parameter("coals", k), glow, 0.0, 1.5).set_delay(0.6)


## A man in armour: plates, a strap, little blood.
func _die_mail(at: Vector3, g: Vector3, r: float, way: Vector3, how: String) -> void:
	var blown := how == "blast"
	sparks(at, way, 5, 3.6, Color(1.0, 0.8, 0.5))
	film(SPLASH, at, 0.25, 0.62, 0.55, Color(RED, 0.92), LIQUID, 0.0, way * 1.8 + Vector3(0, 0.5, 0), FACE, luck() * TAU, 2.5, 2.0)
	throw_(shards, at, 6 if blown else 3, way * (1.0 if blown else 0.5), 4.4 if blown else 2.6, 0.12, Color(0.48, 0.49, 0.53))
	throw_(splints, at, 3 if blown else 1, way * 0.6, 3.0, 0.07, Color(0.42, 0.29, 0.18), 0.0, 0.0, 1.8)
	film(PUFF, g + Vector3(0, 0.2, 0), 0.25, 0.65 + r * 0.3, 0.6, earth(g, 0.45), DUST, 0.12, Vector3(0, 0.4, 0), FACE, luck() * TAU)
	scar(BLOOD, land_at(Vector2(g.x, g.z) + Vector2(way.x, way.z) * 0.4), 0.38 + 0.2 * r, 9.0, luck() * TAU, Color(1, 1, 1, 0.85), 1.0, 0.8, 0.25)


## A machine: it bursts, burns on and smokes, its plates fly and land hot.
func _burning_piece(at: Vector3, floor_y: float, force: float) -> void:
	var v := spread(force * 0.75, 0.0) + Vector3(0, force * _rng.randf_range(0.8, 1.25), 0)
	var lasts := (v.y + sqrt(v.y * v.y + 28.0 * maxf(0.1, at.y - floor_y))) / 14.0
	bit(shards, at, v, 0.18, floor_y, lasts + 1.6, Color(0.30, 0.28, 0.28), 1.0, 1.0)
	var was := at
	var n := 9
	for i in range(1, n + 1):
		var s := lasts * i / n
		var p := at + v * s - Vector3(0, 7.0 * s * s, 0)
		ribbon(HAZE, was, p, 0.11, now + s - lasts / n, now + s, 0.9, Color(0.42, 0.39, 0.38, 0.6), 1.0, i * 0.5, i * 0.5 + 0.5, 0.2)
		was = p


func _die_wet(at: Vector3, g: Vector3, r: float, way: Vector3, how: String, tint: Color, rots: bool) -> void:
	var n := 0.55 + r * 0.95
	var pale := Color(0.86, 0.78, 0.60) if not rots else Color(0.52, 0.55, 0.36)
	film(GUSH, at - Vector3(0, r * 0.3, 0), n * 0.65, n * 1.1, 0.6 + 0.12 * r, Color(tint, 0.96), LIQUID, 0.0, way * 1.2)
	film(STRINGS if rots else SPLASH, at, n * 0.45, n * 0.85, 0.5 + 0.08 * r, Color(tint, 0.95), LIQUID, 0.03, way * 2.0 + Vector3(0, 0.6, 0), FACE, luck() * TAU, 2.0, 2.0)
	if how == "cut": # it goes where the blade went
		for i in 3:
			film(SPLASH, at + way * 0.3 * i, 0.22, 0.6, 0.5, Color(tint, 0.95), LIQUID, i * 0.03, way * (2.4 + i) + Vector3(0, 0.9, 0), FACE, luck() * TAU, 1.6, 6.0)
	throw_(chips, at, int(3 + 5 * r) * (2 if how == "blast" else 1), way * 0.6, 3.4 if how != "blast" else 5.0, 0.09 + r * 0.045, tint.lerp(Color(0.62, 0.30, 0.24), 0.4))
	throw_(splints, at, int(2 + 3 * r), way * 0.5, 3.2, 0.07 + r * 0.04, pale, 0.0, 0.0, 1.7)
	var stain := Color.WHITE if not rots else ICHOR_STAIN
	scar(BLOOD, land_at(Vector2(g.x, g.z) + Vector2(way.x, way.z) * 0.25), n * 0.95, 13.0, luck() * TAU, stain, 1.0, 0.9, 0.12)
	if rots: # what held it together goes up as gas
		film(PUFF, at, n * 0.5, n * 1.15, 1.5, Color(0.46, 0.36, 0.56, 0.5), P_ROT, 0.05, Vector3(0.1, 0.9, 0), FACE, luck() * TAU, 0.9)
		film(WISP, at, n * 0.5, n * 1.1, 0.6, tint, P_ROT, 0.0, Vector3(0, 0.7, 0), FACE, luck() * TAU)


func _die_wood(at: Vector3, g: Vector3, r: float, way: Vector3, how: String) -> void:
	var n := 0.6 + r * 0.9
	glimmer(at, n, P_GOLD if how != "burn" else P_FIRE, SAP)
	throw_(splints, at, int(5 + 7 * r) * (2 if how == "blast" else 1), way * 0.5, 3.6, 0.11 + r * 0.05, Color(0.50, 0.35, 0.19), 0.0, 0.0, 1.7)
	film(RESIN, at, n * 0.45, n * 0.8, 0.65, Color(RESIN_TINT, 0.95), LIQUID, 0.02, way * 0.8, FACE, _rng.randf_range(-0.5, 0.5), 2.0, 1.2)
	throw_(leaves, at, int(9 + 11 * r), way * 0.2 + Vector3.UP * 0.3, 2.8, 0.15, Color(0.36, 0.56, 0.19) if how != "burn" else Color(0.45, 0.24, 0.10), 0.0 if how != "burn" else 0.5, 0.0, 1.0, 3.6)
	film(PUFF, at, n * 0.4, n * 0.95, 1.1, Color(0.62, 0.58, 0.38, 0.45), P_GOLD, 0.05, Vector3(0, 0.6, 0), FACE, luck() * TAU)
	scar(LITTER, g, n * 1.05, 13.0, luck() * TAU, Color(0.62, 0.78, 0.40), 1.0, 0.1, 0.5)


## Nothing in him but light: it goes out, and he is a heap.
func _die_stone(at: Vector3, g: Vector3, r: float) -> void:
	puff(Looks.GLOW, at, Vector3.ZERO, r * 0.8, r * 1.6, 0.25, Color(1.0, 0.72, 0.34, 0.8))
	for i in 4:
		later(0.25 + 0.28 * i, func() -> void:
			throw_(chips, at + spread(r * 0.6, r * 0.4), 5, Vector3.UP * 0.5, 3.4, 0.16, Color(0.44, 0.45, 0.46))
			_dust(g + spread(r * 0.7, 0.0), 4, 0.7 + 0.3 * r)
			thump(g, 1.2))
	scar(SLAB, g, r * 1.1, 14.0, luck() * TAU, _soil(g), 1.0, 0.0, 0.9)


func loose_hand(o: Dictionary, a: Vector3, _way: Vector3) -> void:
	throw_(chips, a, 3, Vector3.UP * 0.4, 1.8, 0.06, Color(0.44, 0.45, 0.46))
	light(a, o.tint, 1.0, 2.0, 0.10)


func hit_wisp(o: Dictionary, p: Vector3, way: Vector3, t: RefCounted) -> void:
	glimmer(p, 0.7, P_GREEN, o.tint)
	hurt(t, p, way, 1.5)


func hit_rock(o: Dictionary, p: Vector3, way: Vector3, t: RefCounted) -> void:
	hurt(t, p, way, 2.0)
	throw_(chips, p, 9, way * -0.3 + Vector3.UP * 0.4, 4.2, 0.13, Color(0.44, 0.45, 0.46))
	film(DIRT, p, 0.4, 1.0, 0.5, Color(0.50, 0.49, 0.47, 0.8), DUST)
	puff(Looks.GLOW, p, Vector3.ZERO, 0.5, 0.9, 0.14, Color(o.tint, 0.7))


func _shed(g: Vector3, r: float, stage: int) -> void:
	var dust := Color(0.66, 0.61, 0.54)
	throw_(shards, g + Vector3(0, 2.0, 0), 8 * stage, Vector3.UP * 0.3, 3.5, 0.15, Color(0.50, 0.46, 0.40), 0.0, 0.05, 1.4)
	for i in 5 + 4 * stage:
		var a := luck() * TAU
		var at := g + Vector3(cos(a), 0, sin(a)) * r * (0.3 + 0.7 * luck())
		var low := i % 3 > 0
		film(PUFF + i % 2, at + Vector3(0, 0.3 if low else 2.0, 0), 0.5, 1.3 + 0.4 * stage, _rng.randf_range(1.2, 2.2), Color(dust, 0.6), DUST, 0.55 + luck() * 0.3 if low else luck() * 0.2, Vector3(cos(a), 0.5, sin(a)) * 0.9, FACE, luck() * TAU, 1.6)


func _collapse(g: Vector3, r: float, race: String) -> void:
	var wood := race == "plants"
	var wet := race == "beasts"
	var dust := Color(0.66, 0.62, 0.58) if race == "humans" else earth(g)
	for i in 5:
		var at := g + spread(r * 0.75, r * 0.8) + Vector3(0, 0.4, 0)
		var w := i * 0.15
		if wet:
			gore(at, r * 0.45, RED, w)
		elif wood:
			glimmer(at, r * 0.5, P_GOLD, SAP, w)
		else:
			fireball(at, r * 0.42, w)
		throw_(splints if wood else (chips if wet or race == "blight" else shards), at, 6, Vector3.UP * 0.4, 5.0, 0.15 + r * 0.05, Color(0.5, 0.36, 0.2) if wood else Color(0.42, 0.40, 0.40), 0.35 if race == "humans" else 0.0, w, 1.4)
	if race == "humans" or race == "blight":
		fireball(g + Vector3(0, 0.8, 0), r * 1.05, 0.78)
	throw_(chips, g + Vector3(0, 0.8, 0), 22, Vector3.UP * 0.5, 5.0, 0.17 + r * 0.05, dust * 0.65, 0.0, 0.78)
	film(RING, g + Vector3(0, 0.15, 0), r * 1.2, r * 2.0, 1.3, Color(dust, 0.7), DUST, 0.78, Vector3.ZERO, FLAT, luck() * TAU)
	for i in 9:
		var a := TAU * i / 9.0
		film(PUFF + i % 2, g + Vector3(cos(a), 0.3, sin(a)) * r * 0.6, r * 0.35, r * 0.85, _rng.randf_range(1.6, 2.6), Color(dust, 0.55), DUST, 0.78 + luck() * 0.15, Vector3(cos(a), 0.45, sin(a)) * r * 0.9, FACE, luck() * TAU, 1.6)
	scar(SLAB, g, r * 1.35, 24.0, luck() * TAU, _soil(g), 1.0, 0.0, 0.8)
	scar(SCORCHED, g, r * 1.3, 20.0, luck() * TAU, Color(1, 1, 1, 0.8), 1.0, 0.0, 0.8)
	jolt(g, 0.18 + r * 0.06, 0.78)


## Burnt: hardly any blood, it falls to coals and ash.
func _die_burnt(at: Vector3, g: Vector3, r: float) -> void:
	var n := 0.5 + r * 0.8
	film(BOOM + _rng.randi() % 2, at, n * 0.6, n * 0.95, 0.6, Color(SOOT, 0.85), P_FIRE, 0.0, Vector3(0, 0.9, 0), FACE, luck() * TAU)
	throw_(chips, at, int(5 + 7 * r), Vector3.UP * 0.3, 2.2, 0.09 + r * 0.04, Color(0.13, 0.11, 0.10), 0.9)
	for i in some(9 + 8 * r): # glowing flakes go up with the heat
		puff(Looks.SPARK, at + spread(r, r), Vector3(0.4, 1.6, 0) + spread(0.7, 1.4), 0.03, 0.012, _rng.randf_range(0.7, 1.6), Color(1.0, 0.55, 0.2), -1.0, 0.6, 0.0, 0.3, luck() * 0.5)
	scar(ASH, g, n * 1.1, 14.0, luck() * TAU, Color(0.42, 0.40, 0.40, 0.9), 1.0, 0.0, 0.2)


# --- a frame ---

## A shield shows where it is struck, not all of it.
func skin_now(kind: int, at: Vector3, size: Vector3, tint: Color, age := 0.0) -> void:
	if kind != 1:
		super(kind, at, size, tint, age)


## Nor hoops in the air: what was one is a breath of dust round the feet.
func puff(shape: int, at: Vector3, way: Vector3, s0: float, s1: float, life: float, tint: Color, fall := 0.0, drag := 1.0, turn := 0.0, stretch := 0.0, wait := 0.0) -> void:
	if shape == Looks.HOOP:
		var g := land_at(Vector2(at.x, at.z), 0.1)
		film(RING, g, maxf(s0, s1 * 0.5), s1, life * 1.5, Color(earth(g).lerp(tint, 0.25), 0.4 * tint.a), DUST, wait, Vector3.ZERO, FLAT, luck() * TAU)
	else:
		super(shape, at, way, s0, s1, life, tint, fall, drag, turn, stretch, wait)


## No drawn hoops: a ring of dust with a little of the colour in it.
func mark(shape: int, at: Vector3, r0: float, r1: float, life: float, tint: Color, turn := 0.0, level := false, wait := 0.0) -> void:
	if shape == Looks.SHOCK:
		film(RING, at + Vector3(0, 0.1, 0), maxf(r0, r1 * 0.5), r1, life * 1.6, Color(earth(at).lerp(tint, 0.35), 0.45 * tint.a), DUST, wait, Vector3.ZERO, FLAT, luck() * TAU)
	else:
		super(shape, at, r0, r1, life, tint, turn, level, wait)


## The dashes at the feet stay under what the fight says by itself.
func mark_now(shape: int, at: Vector3, r: float, tint: Color, p := 0.0, turn := 0.0) -> void:
	super(shape, at, r, tint * Color(1, 1, 1, 0.12) if shape == Looks.HASTE else tint, p, turn)


func _show_ripples() -> void:
	var keep: Array = []
	for o: Dictionary in _ripples:
		var k: float = (now - o.born) / 0.5
		var u: RefCounted = world.unit(o.id)
		if k >= 1.0 or u == null or not units.by_id.has(o.id):
			continue
		keep.append(o)
		if k >= 0.0:
			var tall: float = units.tall(u)
			var wide: float = u.r * 1.25 + 0.17
			shells.put(Transform3D(Basis.from_scale(Vector3(wide, tall * 0.66 + 0.05, wide)), units.by_id[o.id].n.position + Vector3(0, tall * 0.45, 0)), Color(k, 6, o.turn, 1), o.tint)
	_ripples = keep


func show_all(w: RefCounted, part: float, all: bool, delta: float) -> void:
	world = w
	_passed = delta
	var due := _todo
	_todo = [] # what is done now may ask for more
	for t: Array in due:
		if now + delta >= t[0]:
			t[1].call()
		else:
			_todo.append(t)
	super(w, part, all, delta)
	Pool.lately = 0
	_glare *= exp(-delta * 9.0)


## Draws something anew in every frame for a while, for what hangs on a bone that moves.
func during(wait: float, seconds: float, what: Callable) -> void:
	_during.append([now + wait, seconds, what])


func _show_during(delta: float) -> void:
	var keep: Array = []
	for d: Array in _during:
		if now < d[0] + d[1]:
			keep.append(d)
			if now >= d[0]:
				d[2].call(now - d[0], delta)
	_during = keep


func _show_falls() -> void: # after the pools of a frame were emptied, before they are shown
	_show_ripples()
	_show_sweeps()
	_show_swings()
	_show_risen()
	_show_runs(get_process_delta_time())
	_show_during(get_process_delta_time())
	hearths.show_all(world, _passed)
	trains.show_all(world, _passed)
	hordes.show_all(_passed)
	elites.show_all(world, _passed)
	leaders.show_all(world, _passed)
	spells.show_all(get_process_delta_time())
	super()


func count() -> Dictionary:
	var c := super()
	c.merge({"swings": _swings.size(), "sweeps": _sweeps.size(), "runs": _runs.size(), "todo": _todo.size(), "during": _during.size(), "wrecks": trains.count(), "leaders": leaders.count(), "thrown": hordes.count()})
	c.merge(spells.count())
	return c


func _on_trained(e: Dictionary) -> void:
	var u: RefCounted = world.unit(e.u)
	if u == null or not sees(e.pos) or landing.has(u.id) or not spells.come_out(u):
		super(e)
