extends RefCounted
## What one sees of the hunt's own events: skills, who comes out of the ground, who is eaten, the way home. How each looks: view/spells/hunger.gd.

const S := preload("res://view/fx_spells.gd")
const Hunger := preload("res://view/spells/hunger.gd")
const MANY := 5 # of a kind in one tick


static func heard(fx: Node3D, w: RefCounted) -> void:
	var fed := 0
	var paid := 0
	var s: S = fx.spells
	var it: RefCounted = w.mission.it(w)
	for e: Dictionary in w.events:
		if not e.e in ["skill", "rises", "risen", "gulp", "fed", "digs_home", "home", "paid"] or not fx.sees(e.pos):
			continue
		var u: RefCounted = w.unit(e.u) if e.has("u") else null
		match e.e:
			"rises":
				Hunger.opens(s, e.pos, w.d_of(0, e.kind).r + 0.55, e.wait)
			"risen" when u != null:
				Hunger.risen(s, u)
			"gulp" when u != null: # Swallow shows itself by its skill
				if not w.events.any(func(o: Dictionary) -> bool: return o.e == "skill" and o.k == "e"):
					Hunger.swallows(s, u, e.pos, 0.75)
			"fed" when u != null:
				fed += 1
				if fed <= MANY:
					Hunger.fed(s, e.pos, u, 0.04 * fed)
			"paid" when it != null and it.pos.distance_to(e.pos) < 16.0:
				paid += 1
				if paid <= MANY:
					Hunger.pays(s, e.pos, it, clampi(int(float(e.get("ore", e.get("n", 0.0))) / 12.0), 1, 6))
			"digs_home" when u != null:
				Hunger.digs(s, u, e.wait, func() -> bool: return not w.mission.way_home.is_empty())
			"home" when u != null:
				Hunger.home(s, u, e.pos, e.to)
			"skill" when u != null:
				_skill(s, w, e, u)


static func _skill(s: S, w: RefCounted, e: Dictionary, u: RefCounted) -> void:
	var d: Dictionary = w.mission.d.skills[e.k]
	match e.k:
		"q":
			Hunger.leaps(s, u, e.pos, e.to, d.r, w.Defs.ABILITIES.hunt_pounce.flight)
		"w":
			Hunger.spews(s, u, e.to, d.range, 360.0 if w.players[0].up("b_ring") > 0 else float(d.arc))
		"e":
			Hunger.swallows(s, u, e.to)
		"r":
			Hunger.famine(s, u, func() -> bool: return w.mission.famine > w.tick, w.mission.famine_reach(w) + u.r)
