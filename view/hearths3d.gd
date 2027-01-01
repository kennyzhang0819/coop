extends RefCounted
## What makes a house live: smoke, steam, sparks and embers from the bones its model names (`smoke`, `steam`, `spark`, `glow`, and `smoke2` ...),
## about twice as much while it works; and what a badly hurt one shows, in the way of who built it. docs/effects.md, Houses.

const Spells := preload("res://view/fx_spells.gd")
const Defs := preload("res://sim/defs.gd")
const Quality := preload("res://view/quality3d.gd")

const WHAT: Array[String] = ["smoke", "steam", "spark", "glow"]
# bones of models made before there were names for it
const STAND_IN := {"bone_altar": {"spark": ["wheel"], "glow": ["fire0"]}, "tavern": {"smoke": ["chimney"]}, "motor_pool": {"smoke": ["vent", "vent2"]}}
const HURT := 0.66 # share of its health under which one sees it
const BAD := 0.33
const LOOK := 10 # ticks between two looks at who is near
const MOST := 24 # houses at a time

var fx: Node3D
var _near: Array = [] # [unit, its entry in units3d.gd, [[what, bone, whether its scale counts, skeleton]], how badly hurt: 0, 1, 2]
var _then := -LOOK


func _init(f: Node3D) -> void:
	fx = f


func show_all(w: RefCounted, delta: float) -> void:
	if w.tick - _then >= LOOK or w.tick < _then:
		_then = w.tick
		_look(w)
	var much: float = delta * {"low": 0.5, "medium": 0.8}.get(Quality.level, 1.0) * fx.plain
	if _near.size() > 8: # a town together smokes no more than eight houses
		much *= 8.0 / _near.size()
	for n: Array in _near:
		var u: RefCounted = n[0]
		var o: Dictionary = n[1]
		if u.hp <= 0.0 or not is_instance_valid(o.n) or o.get("off", false):
			continue
		if not n[2].is_empty():
			var busy := 2.0 if not u.queue.is_empty() else 1.0
			for b: Array in n[2]:
				var bones: Skeleton3D = b[3]
				var pose: Transform3D = bones.global_transform * bones.get_bone_global_pose(b[1])
				var size: float = bones.get_bone_global_pose(b[1]).basis.get_scale().x if b[2] else 1.0
				if size > 0.05:
					call("_" + b[0], u, pose.origin, much * busy * size)
		if n[3] > 0:
			call("_hurt_" + n[4], u, o, n[3] == 2, much)


func count() -> int:
	return _near.size()


func _look(w: RefCounted) -> void:
	_near.clear()
	var far: float = fx.cam.dist * 1.1 + 8.0
	for id: int in fx.units.by_id:
		var o: Dictionary = fx.units.by_id[id]
		if not o.big or _near.size() >= MOST:
			continue
		var u: RefCounted = w.unit(id)
		if u == null or u.pos.distance_to(fx.cam.target) > far or not fx.sees(u.pos):
			continue
		if not o.has("hearths"):
			o["hearths"] = _bones_of(o)
		var k: float = u.hp / u.hp_max
		var bad := 0 if u.built < 1.0 or k >= HURT else (1 if k >= BAD else 2)
		_scorch(o, 0.0 if bad == 0 else (HURT - k) * 0.75)
		if u.built >= 1.0 and (bad > 0 or not o.hearths.is_empty()):
			_near.append([u, o, o.hearths, bad, {"plants": "plants", "beasts": "beasts", "blight": "blight"}.get(u.d.race, "humans")])


static func _bones_of(o: Dictionary) -> Array:
	var out: Array = []
	var all: Array = o.n.find_children("*", "Skeleton3D", true, false)
	if all.is_empty():
		return out
	var s: Skeleton3D = all[0]
	for i in s.get_bone_count():
		var name := s.get_bone_name(i).rstrip("0123456789")
		if name in WHAT:
			out.append([name, i, true, s])
	var old: Dictionary = STAND_IN.get(o.art, {})
	for what: String in old:
		if out.any(func(b: Array) -> bool: return b[0] == what):
			continue
		for name: String in old[what]:
			if s.find_bone(name) >= 0:
				out.append([what, s.find_bone(name), false, s])
	return out


## Soot on its walls, leaves that go brown; gone again when it is mended.
func _scorch(o: Dictionary, much: float) -> void:
	if not o.fine or absf(o.get("scorched", 0.0) - much) < 0.03 and much > 0.0 or o.get("scorched", 0.0) == much:
		return
	o["scorched"] = much
	for m: MeshInstance3D in o.meshes:
		m.set_instance_shader_parameter("charred", much)


# --- out of bones: `much` is the seconds that went by, times how much there is ---

func _smoke(_u: RefCounted, at: Vector3, much: float) -> void:
	if fx.luck() < much * 1.6:
		fx.spells.film(Spells.PUFF, Spells.STEAM, at, 0.16, 0.50, 2.1, 0.0, Vector3(0.45, 1.15, 0.0) + fx.spread(0.12, 0.1), Spells.FACE, 0.0, 0.5, 0.0, Spells.SMOKE, Color(0.86, 0.84, 0.84, 0.62))


func _steam(_u: RefCounted, at: Vector3, much: float) -> void:
	if fx.luck() < much * 2.2:
		fx.spells.film(Spells.PUFF, Spells.STEAM, at, 0.10, 0.32, 0.9, 0.0, Vector3(0.2, 1.9, 0.0) + fx.spread(0.3, 0.2), Spells.FACE, 0.0, 1.6, 0.0, Spells.STEAM, Color(1.15, 1.16, 1.18, 0.7))


func _spark(u: RefCounted, at: Vector3, much: float) -> void:
	at += fx.cam.basis.z * 0.3
	if fx.luck() < much * 9.0:
		var out := Vector3(at.x - u.pos.x, 0, at.z - u.pos.y).normalized()
		for i in 2:
			fx.puff(fx.Looks.SPARK, at, out * fx._rng.randf_range(0.8, 2.2) + Vector3(0, fx._rng.randf_range(0.8, 2.4), 0) + fx.spread(0.6, 0.3), fx._rng.randf_range(0.040, 0.065), 0.020, fx._rng.randf_range(0.25, 0.5), Color(1.0, 0.74, 0.34), 9.0, 0.8, 0.0, 1.3)


func _glow(u: RefCounted, at: Vector3, much: float) -> void:
	var c: Color = {"plants": Color(0.55, 0.95, 0.80), "blight": Color(0.72, 0.42, 1.0)}.get(u.d.race, Color(1.0, 0.56, 0.22))
	at += fx.cam.basis.z * 0.3
	fx.puff_now(fx.Looks.GLOW, at, 0.48 + 0.06 * sin(fx.now * 9.0 + u.id) + 0.04 * sin(fx.now * 23.0), Color(c, 0.45))
	if fx.luck() < much * 2.6:
		fx.puff(fx.Looks.SPARK, at + fx.spread(0.16, 0.05), Vector3(0.15, 0.9, 0.0) + fx.spread(0.25, 0.2), 0.050, 0.020, fx._rng.randf_range(0.8, 1.5), c, -0.2, 0.6, 0.0, 0.2)


# --- hurt ---

## The i-th sore place of a house: always the same, on the side of its roof one sees.
func _sore(u: RefCounted, o: Dictionary, i: int) -> Vector3:
	var a: float = u.id * 2.4 + i * 2.1
	var tall: float = fx.units.tall(u)
	return o.n.position + Vector3(cos(a) * u.r * 0.50, tall * (0.50 + 0.16 * (i % 3)), sin(a) * u.r * 0.42) + fx.cam.basis.z * u.r * 0.55


## How large what comes out of it is, by how large the house is.
static func _large(u: RefCounted) -> float:
	return clampf(0.45 + 0.42 * u.r, 0.7, 1.7)


func _pall(u: RefCounted, at: Vector3, tint: Color, much := 1.0) -> void:
	var k := _large(u) * much
	fx.spells.film(Spells.PUFF, Spells.SMOKE, at, 0.30 * k, 0.85 * k, 2.3, 0.0, Vector3(0.5, 1.5, 0.0) + fx.spread(0.2, 0.1), Spells.FACE, 0.0, 0.5, 0.0, Spells.SMOKE, tint)


## Smoke, then flames out of the roof.
func _hurt_humans(u: RefCounted, o: Dictionary, bad: bool, much: float) -> void:
	for i in 2:
		if fx.luck() < much * 3.0:
			_pall(u, _sore(u, o, i), Color(0.72, 0.68, 0.68, 0.94), 1.15 if bad else 1.35)
	if bad:
		_burn(u, o, Spells.FIRE, Color(1.0, 0.56, 0.22), much)


## Violet fire, and its light leaks out.
func _hurt_blight(u: RefCounted, o: Dictionary, bad: bool, much: float) -> void:
	for i in 2:
		if fx.luck() < much * (2.2 if bad else 1.5):
			_pall(u, _sore(u, o, i), Color(0.95, 0.70, 1.15, 0.85))
	if bad:
		_burn(u, o, Spells.ROT, Color(0.72, 0.42, 1.0), much)


func _burn(u: RefCounted, o: Dictionary, paint: int, ember: Color, much: float) -> void:
	var k := _large(u)
	for i in 3 if u.r < 2.0 else 4:
		var at := _sore(u, o, i)
		var big: float = k * (1.0 - 0.14 * i)
		if fx.luck() < much * 4.2: # one goes up as the last goes out
			fx.spells.film(Spells.FLAME, paint, at + fx.spread(0.18 * k, 0.04), 0.50 * big, 0.74 * big, 0.62, 0.0, Vector3(0.1, 0.35, 0))
		fx.puff_now(fx.Looks.GLOW, at, 0.75 * big + 0.07 * sin(fx.now * 11.0 + i * 2.0 + u.id), Color(ember, 0.30))
	if fx.luck() < much * 3.0:
		fx.puff(fx.Looks.SPARK, _sore(u, o, fx._rng.randi() % 3), Vector3(0.3, 1.5, 0.0) + fx.spread(0.5, 0.3), 0.036, 0.014, 1.0, ember, -0.2, 0.6, 0.0, 0.2)


## It bleeds bile: it runs down the side one sees, thicker and out of more wounds the worse it is, into pools at its foot.
func _hurt_beasts(u: RefCounted, o: Dictionary, bad: bool, much: float) -> void:
	var k := _large(u)
	for i in 3 if bad else 1:
		var a: float = PI * (0.5 + 0.30 * ((i + 1) % 3 - 1)) + 0.25 * sin(u.id * 1.7 + i) # towards the eye
		var out := Vector2(cos(a), sin(a))
		var top: Vector3 = o.n.position + Vector3(out.x * u.r * 0.62, fx.units.tall(u) * (0.62 - 0.08 * i), out.y * u.r * 0.62) + fx.cam.basis.z * u.r * 0.45
		var foot: Vector3 = fx.land_at(u.pos + out * (u.r + 0.12), 0.05)
		var was := top
		for j in range(1, 6):
			var q := j / 5.0
			var p := top.lerp(foot, q) + Vector3(0.06 * sin(j * 2.3 + u.id + i), 0.25 * sin(PI * q) * k, 0.12 * sin(PI * q))
			var w: float = k * (0.055 if bad else 0.035) * (1.0 + 0.35 * sin(fx.now * 5.0 - j * 1.6 + i))
			fx.spells.stroke_now(Spells.BILE, was, p, w, w * 1.1, 2, 0.15, Color.WHITE, 0.3 + 0.1 * j)
			was = p
		if fx.luck() < much * (2.2 if bad else 1.0):
			fx.spells.film(Spells.SPLASH, Spells.BILE, top, 0.16 * k, 0.38 * k, 0.5, 0.0, Vector3(0, 0.2, 0.2), Spells.FACE, fx.luck() * TAU)
		if fx.luck() < much * 4.0:
			fx.puff(fx.Looks.DROP, top, fx.spread(0.7, 0.5) + Vector3(0, 0.5, 0.3), 0.10, 0.06, 0.6, Color(0.62, 0.80, 0.14), 7.0, 0.5)
		if fx.luck() < much * 0.35:
			fx.spells.stain(Spells.BILE, foot - Vector3(0, 0.04, 0), (0.45 if bad else 0.3) * k, 5.0, a)


## It wilts: leaves come down, first yellow, then brown and many, and lie there; the ground about it dries up.
func _hurt_plants(u: RefCounted, o: Dictionary, bad: bool, much: float) -> void:
	var k := _large(u)
	if fx.luck() < much * (9.0 if bad else 4.5):
		var a: float = fx.luck() * TAU
		var at: Vector3 = o.n.position + Vector3(cos(a) * u.r * 0.95, fx.units.tall(u) * fx._rng.randf_range(0.45, 0.95), sin(a) * u.r * 0.95 + 0.2)
		var tint: Color = Color(0.62, 0.36, 0.12) if bad and fx.luck() < 0.75 else (Color(0.92, 0.76, 0.20) if fx.luck() < 0.7 else Color(0.50, 0.68, 0.22))
		fx.bit(fx.leaves, at, Vector3(cos(a) * 0.5 + 0.3, 0.2, sin(a) * 0.5 + 0.1) + fx.spread(0.5, 0.2), k * fx._rng.randf_range(0.20, 0.32), fx.land_at(Vector2(at.x, at.z)).y, 5.5, tint, 1.0, 0.0, 0.0, 1.5)
	fx.spells.lay_now(Spells.BURNT, Spells.DUST, fx.land_at(u.pos, 0.03), u.r + (1.1 if bad else 0.7), 0.1, 11.0, u.id, Color(0.95, 0.86, 0.62, 0.75 if bad else 0.5), fposmod(u.id * 0.37, 1.0))
