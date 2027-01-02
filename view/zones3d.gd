extends RefCounted
## Areas of the sim (`world.zones`), and the fields of plants while `fields_shown`. One draw call for all that lies on the ground.

const PERIL := Color("de5d4e") # ground to leave
const Pool := preload("res://view/fx_pool.gd")
const Looks := preload("res://view/fx_looks.gd")
const Units := preload("res://view/units3d.gd")
const Spells := preload("res://view/fx_spells.gd")
const MANY := 64
const CIRCLES := 48
const FAINT := 0.28

var fields_shown := false ## while a plant's building or unit is being placed
var fx: Node3D
var pool: Pool
var perils: Pool ## what the foe is about to strike: over everything else that lies on the land
var _see_fields := 0.0


func _init(f: Node3D) -> void:
	fx = f
	var m := PlaneMesh.new()
	m.size = Vector2.ONE
	m.subdivide_width = 27
	m.subdivide_depth = 27
	pool = Pool.new(m, "fx_zone", MANY, true, 0)
	perils = Pool.new(m, "fx_zone", 24, true, 3)


# the paint of an area, by what it is; `PAINT_BY` says it for what several factions do, or for the tone of a power
const PAINT := {"storm": Spells.NIGHT, "ward": Spells.SUN, "warp": Spells.NIGHT, "murk": Spells.MIRE, "wall": Spells.LEAF, "trap": Spells.ICE, "charge": Spells.FIRE, "slam": Spells.FIRE, "doom": Spells.FIRE, "bile": Spells.BILE,
	"nuke": Spells.BLOOD, "reveal": Spells.DEW, "rain": Spells.FIRE, "burn": Spells.BILE, "canopy": Spells.LEAF, "nova": Spells.DEW, "haze": Spells.BILE, "honey": Spells.SUN, "drool": Spells.HUNGER, "pool": Spells.HUNGER, "roots": Spells.HUMUS, "ring": Spells.SPORE, "great_light": Spells.GAZE, "famine": Spells.HUNGER, "standard": Spells.SUN}


func paint_of(z: Dictionary) -> int:
	if z.get("tone", "") == "gold":
		return Spells.SUN
	var ab: Dictionary = z.get("ab", {})
	if z.k == "storm" and ab.get("name", "") == "Hex Storm":
		return Spells.ROT
	if z.k == "reveal" and ab.get("name", "") == "Scan":
		return Spells.BLUE
	if z.team == 0 and PAINT[z.k] in [Spells.FIRE, Spells.BLOOD]: # red on the land is what hurts us; ours touches only foes
		return Spells.SUN
	return PAINT[z.k]


static func side(owner: int) -> Color:
	return Units.Dyes.owner(owner).lerp(Color.WHITE, 0.15)


func put(kind: int, at: Vector3, r: float, gone: float, lasts: float, age: float, tint: Color, strong := 1.0, index := 0, paint := 0, harms := false) -> void:
	(perils if kind == Looks.DANGER else pool).put(Transform3D(Vector3(r, gone, lasts), Vector3(index, paint, float(harms)), Vector3.ZERO, at), Color(age, kind, fposmod(at.x * 0.37 + at.z * 0.61, 1.0), strong), tint)


func show_all(part: float, delta: float) -> void:
	var w: RefCounted = fx.world
	var tick: float = w.tick - 1.0 + part
	for z: Dictionary in w.zones:
		if not Looks.ZONES.has(z.k) or not _seen(w, z):
			continue
		var kind: int = Looks.ZONES[z.k]
		var lasts: float = w.Defs.ABILITIES.nuke.channel if z.k == "nuke" else (z.until - z.from) / 20.0
		var left := maxf(0.0, (z.until - tick) / 20.0)
		var gone := clampf(1.0 - left / maxf(lasts, 0.05), 0.0, 1.0)
		var at: Vector3 = fx.land_at(z.pos)
		var tint := side(z.owner)
		var r: float = z.r
		if z.k == "burn" and z.tone == "gold":
			kind = Looks.SUNNY
		elif z.k in ["slam", "doom", "charge", "bile"] and z.team != 0:
			kind = Looks.DANGER
			tint = PERIL
		elif z.k == "trap" and z.team != 0 and not fx.reveal:
			continue
		if kind >= 0:
			put(kind, at, r, gone, lasts, lasts - left, tint, 0.6 if z.k == "standard" else 1.0, 0, paint_of(z), z.team != 0)
		fx.spells.say("area_" + z.k, [fx.spells, z, at, r, gone, left, lasts, delta])
	var least := FAINT if w.players[0].commander == "gardener" else 0.0 # they give shields back, so one sees where they end
	_see_fields = move_toward(_see_fields, 1.0 if fields_shown else least, delta * 5.0)
	if _see_fields > 0.0:
		_fields(w)


func _seen(w: RefCounted, z: Dictionary) -> bool:
	if z.pos.distance_to(fx.cam.target) > fx.cam.dist * 1.25 + 10.0 + z.r:
		return false
	if fx.reveal or z.team == 0 or w.seen_at(z.pos):
		return true
	for i in 6:
		if w.seen_at(z.pos + Vector2.from_angle(i * TAU / 6.0) * z.r * 0.8):
			return true
	return false


func _fields(w: RefCounted) -> void:
	var list := PackedVector3Array()
	var owners: Array[int] = []
	for f: Array in w.fields:
		if w.players[f[2]].team == 0 and list.size() < CIRCLES and f[0].distance_to(fx.cam.target) < fx.cam.dist * 1.25 + 14.0:
			list.append(Vector3(f[0].x, f[0].y, f[1]))
			owners.append(f[2])
	pool.mat.set_shader_parameter("circle_n", list.size())
	if list.is_empty():
		return
	for i in list.size():
		put(Looks.FIELD, fx.land_at(Vector2(list[i].x, list[i].y)), list[i].z, 0.0, 9.0, 9.0, Color(0.62, 0.92, 0.42), _see_fields, i)
	list.resize(CIRCLES)
	pool.mat.set_shader_parameter("circles", list)
