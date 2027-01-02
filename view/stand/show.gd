extends RefCounted
## What one sees of a hero's skills and of what he does by himself, out of the events of docs/heroes.md. Called after each tick. How each looks:
## view/spells/hunger.gd, regard.gd, underneath.gd.

const S := preload("res://view/fx_spells.gd")
const Hunger := preload("res://view/spells/hunger.gd")
const Regard := preload("res://view/spells/regard.gd")
const Underneath := preload("res://view/spells/underneath.gd")
const Falls := preload("res://view/fx_falls.gd")
const TOLD: Array[String] = ["skill", "blow", "gulp", "sprout", "puffed", "fed", "paid", "hops", "cracks"]
const MANY := 5 # of a small thing in one tick


static func heard(fx: Node3D, w: RefCounted) -> void:
	var n := {}
	for e: Dictionary in w.events:
		if not e.e in TOLD or not (fx.sees(e.pos) or e.has("to") and fx.sees(e.to)):
			continue
		n[e.e] = n.get(e.e, 0) + 1
		if e.e in ["fed", "paid"] and n[e.e] > MANY or e.e in ["sprout", "puffed"] and n[e.e] > 10:
			continue
		one(fx, w, e, n[e.e])


static func one(fx: Node3D, w: RefCounted, e: Dictionary, nth := 1) -> void:
	var s: S = fx.spells
	var u: RefCounted = w.unit(e.u) if e.has("u") else null
	match e.e:
		"skill" when u != null:
			_skill(s, w, e, u)
		"blow" when u != null:
			_blow(s, w, e, u)
		"gulp" when u != null: # Swallow shows itself by its skill
			if not w.events.any(func(o: Dictionary) -> bool: return o.e == "blow" and o.k == "e"):
				Hunger.swallows(s, u, e.pos, 0.75)
		"sprout" when u != null:
			Underneath.sprouts(s, u)
		"cracks":
			Falls.cracks(s, e.pos)
		"hops":
			Underneath.hops_on(s, e.pos, e.to, e.time)
		"puffed":
			Underneath.puffed(s, e.pos, e.r)
		"fed" when u != null:
			Hunger.fed(s, e.pos, u, 0.04 * nth)
		"paid":
			var h: RefCounted = w.unit(w.players[0].hero)
			if h != null and h.hp > 0.0 and h.pos.distance_to(e.pos) < 18.0:
				var tint := Color("FFC850") if w.mission == null or w.mission.get("h") == null or w.mission.h.is_empty() else Color(w.mission.h.colors[2])
				Falls.essence(s, e.pos, h, clampi(int(float(e.get("ore", 0.0)) / 8.0), 1, 6), tint)


## At the command: what comes before the blow.
static func _skill(s: S, w: RefCounted, e: Dictionary, u: RefCounted) -> void:
	var d: Dictionary = w.Defs.HEROES.heroes[e.hero].skills[e.k]
	match e.hero + e.k:
		"hungerq":
			Hunger.leaps(s, u, e.pos, e.to, e.r, d.flight)
		"hungerw":
			s.fx.later(maxf(0.0, e.wait - 0.05), func() -> void: Hunger.spews(s, u, e.to, e.range, e.get("arc", d.arc)))
		"hungere":
			Hunger.swallows(s, u, e.to)
		"regardq":
			Regard.aims(s, u, e.to, e.wait)
		"regardw":
			Regard.shuts(s, e.pos, e.r)
		"underneathq":
			Underneath.throws(s, u, e.to, 0.0, maxf(0.15, float(e.wait) + float(d.get("flight", 0.0))), e.r)
		"underneathw", "underneathr":
			Underneath.threads(s, e.pos, e.to, 4, 1.6)


static func _blow(s: S, w: RefCounted, e: Dictionary, u: RefCounted) -> void:
	match e.hero + e.k:
		"regardq":
			var three: bool = w.mission != null and w.mission.has_method("has") and w.mission.has("q3b")
			for turn: float in ([-0.22, 0.0, 0.22] if three else [0.0]):
				Regard.beam(s, u, u.pos + (e.to - u.pos).rotated(turn), float(w.mission.h.skills.q.wide if three else w.Defs.HEROES.heroes.regard.skills.q.wide))
		"regardw":
			Regard.appears(s, u, e.to, e.r)
		"regarde":
			Regard.stares(s, u, e.to)
		"underneathq":
			Underneath.cap_bursts(s, e.to, e.r)
		"underneathr":
			Underneath.fruits(s, e.to, e.r)
