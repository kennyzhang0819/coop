extends RefCounted
## The elites of a swarm: an ordinary body, larger, with one trait one reads at once by its shape, also among three hundred. Violet, as all
## that is the Blight's. Which trait: `trait_` of a unit, sim/missions/elites.gd. docs/effects.md, Hordes.

const S := preload("res://view/fx_spells.gd")
const Unit := preload("res://sim/unit.gd")
const LOOK := 4 # ticks between two looks at everybody
const VIOLET := Color(0.72, 0.42, 1.0)

var fx: Node3D
var _tick := -1
var _all: Array[Unit] = []
var _near := {} # healer -> whom he mends
var _was := {} # swift one -> where he was a moment ago


func _init(f: Node3D) -> void:
	fx = f


func count() -> int:
	return _all.size()


func show_all(w: RefCounted, delta: float) -> void:
	if w.mission == null:
		return
	if w.tick < _tick or w.tick >= _tick + LOOK:
		_tick = w.tick
		_all.clear()
		_near.clear()
		for u: Unit in w.units:
			if u.tag == "elite" and u.hp > 0.0:
				_all.append(u)
				if u.trait_ == "healer":
					_near[u.id] = w.near(u.pos, 6.0, u.team).filter(func(o: RefCounted) -> bool: return o != u and not o.structure and o.hp < o.hp_max).slice(0, 4)
		if _was.size() > 40:
			_was.clear()
	for u: Unit in _all:
		var o: Dictionary = fx.units.by_id.get(u.id, {})
		if u.hp > 0.0 and not o.is_empty() and o.shown and not o.get("off", false) and fx.sees(u.pos):
			_wears(u, o.n.position, delta)


func _wears(u: Unit, g: Vector3, delta: float) -> void:
	var s: S = fx.spells
	var t: float = fx.now + u.id * 0.37
	var r: float = u.r + 0.45
	var tall: float = fx.units.tall(u)
	s.lay_now(S.WET, S.ROT, g, r + 0.25, 0.4, 7.0, float(u.id), Color(0.9, 0.9, 0.9, 0.8), fposmod(u.id * 0.37, 1.0)) # all of them stand in a dark pool
	match u.trait_:
		"armored": # plates of bone stand round him
			for i in 5:
				var a := TAU * i / 5.0 + t * 0.5
				var b := Basis(Vector3.UP, -a) * Basis(Vector3.BACK, PI * 0.5 - 0.15)
				s.body("slab", S.BONE, g + Vector3(cos(a) * r, tall * 0.42, sin(a) * r), b.scaled(Vector3.ONE * (0.55 + 0.35 * u.r)), 0.0, 0.05)
		"swift": # his light stays behind him
			var was: Vector3 = _was.get(u.id, g)
			was = was.lerp(g, 1.0 - exp(-4.0 * delta))
			_was[u.id] = was
			var back := was - g
			if back.length() > 0.25:
				var side := back.cross(Vector3.UP).normalized() * u.r * 0.6
				for i in 3:
					var h := Vector3(0, tall * (0.2 + 0.3 * i), 0)
					s.stroke_now(S.ROT, g + h + side * (i - 1), g + h + side * (i - 1) + back * (1.9 - 0.3 * i), 0.13, 0.0, 1, 0.5)
		"exploding": # his belly swells, faster the less is left of him
			var beat := 0.5 + 0.5 * sin(t * lerpf(14.0, 4.0, clampf(u.hp / u.hp_max, 0.0, 1.0)))
			s.film_now(S.ORB, S.ROT, g + Vector3(0, tall * 0.5, 0), u.r * (0.95 + 0.35 * beat), 0.35 + 0.2 * beat, 0.3)
			s.lay_now(S.LIGHT, S.ROT, g, 3.2 * (0.6 + 0.2 * beat), 0.3, 9.0, 0.0, Color(1, 1, 1, 0.5 + 0.4 * beat))
		"healer": # threads go to whom he mends
			s.body("crystal", S.ROT, g + Vector3(0, tall + 0.55 + 0.08 * sin(t * 2.0), 0), Basis(Vector3.UP, t) * Basis.from_scale(Vector3.ONE * 0.5), 0.4, 0.2)
			for o: RefCounted in _near.get(u.id, []):
				var q: Dictionary = fx.units.by_id.get(o.id, {})
				if o.hp > 0.0 and not q.is_empty() and q.shown:
					s.stroke_now(S.ROT, g + Vector3(0, tall + 0.6, 0), q.n.position + Vector3(0, 0.8, 0), 0.05, 0.09, 1, 0.5)
		"shielded": # one sees how much of it is left
			var k: float = u.shield / maxf(1.0, u.shield_max)
			if k > 0.02:
				s.lay_now(S.PLATES, S.ROT, g, r + 0.55, 0.5, 6.0, t * 0.3, Color(1, 1, 1, 0.35 + 0.6 * k))
				s.film_now(S.ORB, S.ROT, g + Vector3(0, tall * 0.5, 0), maxf(r, tall * 0.62), 0.10 + 0.25 * (1.0 - k), 0.7, Color(1, 1, 1, 0.20 + 0.30 * k))
		"caller": # skulls go round over his head
			for i in 3:
				var a := TAU * i / 3.0 + t * 1.6
				s.body("skull", S.BONE, g + Vector3(cos(a) * 0.55, tall + 0.45 + 0.10 * sin(t * 3.0 + i), sin(a) * 0.55), Basis(Vector3.UP, -a - PI * 0.5) * Basis.from_scale(Vector3.ONE * 0.42), 0.15, 0.05)
