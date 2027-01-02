extends RefCounted
## An ordinary enemy, larger, with one trait one reads at once (docs/stand.md). Numbers: `traits` in data/missions/stand.json.

const Defs := preload("res://sim/defs.gd")
const TICK := Defs.TICK

var d := {}
var all: Array = [] # {id, trait, next}


func add(w: RefCounted, u: RefCounted, what: String) -> void:
	var t: Dictionary = d[what]
	u.trait_ = what
	u.tag = "elite"
	if not u.d.w.is_empty(): # numbers of its own
		u.d = u.d.duplicate(true)
		u.d.w[0].d = float(u.d.w[0].d) * float(d.hits)
		w._facts(u)
	u.hp_max = u.hp_max * float(d.life) + float(d.more)
	u.hp = u.hp_max
	if t.has("buff"):
		w.add_buff(u, t.buff, 9999.0, float(t.v))
	if t.has("shield"):
		u.shield_max = u.hp_max * float(t.shield)
		u.shield = u.shield_max
	all.append({"id": u.id, "trait": what, "next": w.tick + Defs.ticks(3.0)})
	w.emit("elite", u.pos, {"u": u.id, "trait": what})


## Gives back who was called, for the mission to send them on.
func step(w: RefCounted) -> Array:
	var called: Array = []
	for e: Dictionary in all.duplicate():
		if (w.tick + e.id) % 10 != 0:
			continue
		var u: RefCounted = w.unit(e.id)
		if u == null or u.hp <= 0.0:
			all.erase(e)
			continue
		var t: Dictionary = d[e["trait"]]
		match e["trait"]:
			"healer":
				for o: RefCounted in w.near(u.pos, float(t.r), u.team):
					if o != u and not o.structure and o.hp < o.hp_max and o.tag != "boss":
						o.hp = minf(o.hp_max, o.hp + float(t.heal) * 0.5)
			"shielded":
				if w.tick - u.hit_tick > Defs.ticks(t.rest):
					u.shield = minf(u.shield_max, u.shield + u.shield_max * 0.1)
			"caller": # the bell first, and half a second later they stand there
				if not e.get("rung", false) and w.tick >= e.next and not u.stunned and not w.near(u.pos, float(t.r), 0).is_empty():
					e["rung"] = true
					w.emit("ring", u.pos, {"r": 3.0, "color": "b46bff", "u": u.id})
				elif e.get("rung", false):
					e["rung"] = false
					e.next = w.tick + Defs.ticks(t.every)
					for i in int(t.n):
						var o: RefCounted = w.spawn(t.kind, u.owner, w.near_free(u.pos + Vector2.from_angle(i * TAU / float(t.n)) * 1.6))
						called.append([u, o])
	return called


## One who explodes marks the circle first: one can walk out of it.
func fell(w: RefCounted, u: RefCounted) -> void:
	if u.trait_ == "exploding":
		w.mission.bosses.mark(w, u, u.pos, d.exploding.burst)
