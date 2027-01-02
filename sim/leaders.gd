extends "res://sim/powers.gd"
## What makes a commander himself: the Marshal's Standard and stripes, the Shepherd's Alpha and his pack, the Gardener's fields, and the
## nodes one learns from mission to mission. A node is an upgrade known from the start (`up("m_kit")`); what it changes in numbers stands in
## data/nodes.json (`units`, `power`, and `each` for what a point of mastery brings), what it changes in the rules is asked for where the rule is. See docs/commanders.md.

const STRIPES := [2.0, 5.0, 10.0] # worth of kills for each, times what the unit itself counts in the army
const EVERY := 10 # ticks between two looks at who stands near what
const FOOT: Array[String] = ["archer", "sapper", "marksman"]

var _spurred: Array[Unit] = []


## Takes the nodes that are his. A Dictionary {id: points} is a whole profile: powers and late units whose node is not in it stay shut.
## An Array of ids is for checks and tools: these on top of all there is. "all": everything, with all points.
func _learn(p: RefCounted, ids: Variant) -> void:
	for k: String in p.c.powers:
		p.powers[k] = Defs.POWERS[k].duplicate()
	var his := Defs.NODES.keys().filter(func(id: String) -> bool: return Defs.NODES[id].of == p.commander)
	var sums := {} # [power or unit, field] -> per cent
	var open: Array = []
	for id: String in his:
		var n: Dictionary = Defs.NODES[id]
		var points := int(n.max)
		if ids is Dictionary:
			points = clampi(int(ids.get(id, 0)), 0, int(n.max))
			if n.has("given"):
				points = 1
			if n.has("opens") and points == 0 and Defs.UNITS.has(n.opens):
				p.shut[n.opens] = id
		elif ids is Array and not id in ids:
			points = 0
		if points == 0:
			continue
		if n.has("opens"):
			open.append(n.opens)
		p.ups[id] = points
		for up: String in n.get("ups", []):
			p.ups[up] = 1
		for k: String in n.get("units", {}):
			_own(p, k).merge(n.units[k], true)
		for k: String in n.get("power", {}):
			p.powers[k].merge(n.power[k], true)
		var each: Dictionary = n.get("each", {})
		for q: String in each.get("mod", {}):
			p.mods[q] = p.mod(q) + float(each.mod[q]) * points / 100.0
		if each.has("power"):
			for k: String in each.power.of:
				var at := ["power", k, "cd"]
				sums[at] = sums.get(at, 0.0) + float(each.power.cd) * points
		if each.has("units"):
			for k: String in each.units.of:
				var at := ["unit", k, each.units.field]
				sums[at] = sums.get(at, 0.0) + float(each.units.by) * points
	for at: Array in sums:
		var by: float = 1.0 + sums[at] / 100.0
		if at[0] == "power":
			p.powers[at[1]][at[2]] = float(p.powers[at[1]][at[2]]) * by
		elif at[2] == "haste":
			for w: Dictionary in _own(p, at[1]).w:
				w.cd /= by
		else:
			_own(p, at[1])[at[2]] = float(_own(p, at[1])[at[2]]) * by
	if ids is Dictionary:
		p.c = p.c.duplicate()
		p.c.powers = p.c.powers.filter(func(k: String) -> bool: return k in open)


## A kind's numbers for him alone, to be changed.
func _own(p: RefCounted, k: String) -> Dictionary:
	if not p.kinds.has(k):
		p.kinds[k] = Defs.UNITS[k].duplicate(true)
	return p.kinds[k]


## Every tick.
func _lead() -> void:
	for p: RefCounted in players:
		if p.commander == "shepherd":
			_heroes(p)
		if p.commander == "marshal" and not p.coming.is_empty():
			_bring_back(p)
	if tick % EVERY != 0:
		return
	var spurred: Array[Unit] = []
	for p: RefCounted in players:
		match p.commander:
			"marshal":
				var z := _running(p.id, "p_standard")
				if not z.is_empty():
					var d := power_data(p.id, "p_standard")
					for o in near(z.pos, z.r, p.team):
						if not o.structure and o.hp > 0.0:
							o.hp = minf(o.hp_max, o.hp + o.hp_max * float(d.heal) * EVERY * DT)
							_spur(o, d.haste, 1.0, spurred)
			"shepherd":
				for h: Unit in _alphas(p):
					for o in near(h.pos, float(Defs.RULES.pack.r), p.team):
						if o.owner == p.id and not o.structure and not o.worker and not o.d.has("hero"):
							_spur(o, Defs.RULES.pack.haste, Defs.RULES.pack.haste, spurred)
				if p.up("s_nectar"):
					_nectar(p)
			"gardener":
				_tend(p)
	for o in _spurred:
		if not o in spurred and o.hp > 0.0:
			o.spur = 1.0
			o.spur_walk = 1.0
			o.wet = true
	_spurred = spurred


func _spur(o: Unit, attack_: float, walk: float, list: Array[Unit]) -> void:
	if o.spur != attack_ or o.spur_walk != walk:
		o.spur = attack_
		o.spur_walk = walk
		o.wet = true
	list.append(o)


func _alphas(p: RefCounted) -> Array:
	return [unit(p.hero), unit(p.mate)].filter(func(h: Unit) -> bool: return h != null and h.hp > 0.0)


# --- the Marshal ---

## New ones come to the Standard while it stands.
func _post(b: Unit, kind: String) -> Vector2:
	if not players[b.owner].kit.has("drop_pods") or Defs.UNITS[kind].has("worker"):
		return Vector2.INF
	var z := _running(b.owner, "p_standard")
	return z.pos if not z.is_empty() else Vector2.INF


func _came(u: Unit, by_pod: bool) -> void:
	var p: RefCounted = players[u.owner]
	if p.up("m_stripe") and u.kind in FOOT:
		_stripe(u, 1)
	if p.up("m_hot"):
		if by_pod:
			emit("boom", u.pos, {"r": 2.0, "tone": "fire"})
			for o in near(u.pos, 2.0, 1 - u.team):
				hurt(o, 25.0, u)
	elif p.up("g_summer") and u.buff("warping") and in_field(u.pos):
		for k: String in ["egg", "warping"]:
			u.buffs[k].until = tick + 12
		cover(u, "bloom", 10.0, 100.0)


func _stripe(u: Unit, n: int) -> void:
	u.level = n
	var top := max_hp(u)
	u.hp = minf(top, u.hp + top - u.hp_max + (top * 0.3 if u.hp < u.hp_max else 0.0))
	u.hp_max = top
	emit("grew", u.pos, {"u": u.id})


## Who fell near the Standard comes back; to the nearest hall if it stands no more.
func _bring_back(p: RefCounted) -> void:
	while not p.coming.is_empty() and p.coming[0][0] <= tick and _army_has_room(p, p.coming[0][1]): # or he waits for it
		var who: Array = p.coming.pop_front()
		var z := _running(p.id, "p_standard")
		var hall := nearest_hall(Vector2.ZERO, p.id)
		if z.is_empty() and hall == null:
			continue
		var at: Vector2 = z.pos if not z.is_empty() else hall.pos + Vector2(0, hall.r + 1.5)
		var u := spawn(who[1], p.id, near_free(at + Vector2.from_angle(rng.randf() * TAU)))
		u.returned = true
		p.supply += float(u.d.supply)
		if who[2] > 0:
			_stripe(u, who[2])
		add_buff(u, "stun", 0.7)
		emit("pod", u.pos, {"u": u.id})
		if p.up("m_hot"):
			emit("boom", u.pos, {"r": 2.0, "tone": "fire"})
			for o in near(u.pos, 2.0, 1 - u.team):
				hurt(o, 25.0, u)


# --- the Shepherd ---

func _heroes(p: RefCounted) -> void:
	if p.hero == 0 and tick >= p.hero_back:
		p.hero = _alpha(p)
	if p.mate == 0 and tick >= p.mate_back and p.up("s_mate"):
		p.mate = _alpha(p)


func _alpha(p: RefCounted) -> int:
	var hall := nearest_hall(Vector2.ZERO, p.id)
	if hall == null:
		return 0
	var h := spawn("pack_alpha", p.id, near_free(hall.pos + Vector2(0, hall.r + 1.5)))
	h.hp_max = float(h.d.hp) * (1.0 + 0.1 * (p.hero_level - 1))
	h.hp = h.hp_max
	emit("pod", h.pos, {"u": h.id})
	return h.id


## Nurse Bees feed the worst off near them, each another one.
func _nectar(p: RefCounted) -> void:
	for n in _doers:
		if n.kind != "nurse" or n.owner != p.id or n.hp <= 0.0 or n.stunned or n.mirage or n.energy < 1.5 or n.inside != 0:
			continue
		var best: Unit = null
		for o in near(n.pos, 4.0 + n.r, n.team):
			if o != n and not o.structure and o.attr("bio") and o.hp > 0.0 and o.hp < o.hp_max and _mine_to_heal(n, o) and (best == null or o.hp / o.hp_max < best.hp / best.hp_max):
				best = o
		if best != null:
			best.healer = n.id
			best.healed = tick + EVERY
			best.hp = minf(best.hp_max, best.hp + 9.0 * EVERY * DT)
			n.energy -= 3.0 * EVERY * DT
			emit("beam", n.pos, {"to": best.pos, "color": "ffd24a", "wide": 2})


# --- the Gardener ---

## His fields give his own their shields back, and do to foes what the nodes say. Who stands in two gets it once.
func _tend(p: RefCounted) -> void:
	var done := {}
	for f: Array in fields:
		if f[2] != p.id:
			continue
		for o in near(f[0], f[1], p.team):
			if o.owner != p.id or o.structure or o.hp <= 0.0 or done.has(o.id) or o.mirage:
				continue
			done[o.id] = true
			o.shield = minf(o.shield_max, o.shield + float(Defs.RULES.field_shield) * EVERY * DT)
			if p.up("g_rest"):
				o.hp = minf(o.hp_max, o.hp + 3.0 * EVERY * DT)
		if p.up("g_briar"):
			for o in near(f[0], f[1], 1 - p.team):
				if not o.structure and not o.air and not o.d.has("rail"):
					add_buff(o, "slow", 0.6, 0.65)


# --- who falls ---

## Nobody comes for nothing beyond what the army may count.
func _army_has_room(p: RefCounted, kind: String) -> bool:
	return p.supply + float(Defs.UNITS[kind].supply) <= p.supply_max


func _fell(t: Unit, u: Unit, tag: String) -> void:
	if u != null and u.team != t.team and u.owner < 2 and not t.mirage and not t.d.has("ghost"):
		var his: RefCounted = players[u.owner]
		if his.commander == "marshal" and not u.structure and not u.worker and u.dies == 0 and not u.mirage and u.level < STRIPES.size() and u.hp > 0.0 and u.d.supply > 0:
			u.worth += maxf(0.5, float(t.d.supply))
			if u.worth >= STRIPES[u.level] * maxf(1.0, float(u.d.supply)):
				_stripe(u, u.level + 1)
	if t.team == 1:
		for p: RefCounted in players:
			if p.up("s_feast"):
				for h: Unit in _alphas(p):
					if h.pos.distance_to(t.pos) <= 8.0:
						h.hp = minf(h.hp_max, h.hp + 15.0)
	elif t.owner < 2 and not t.mirage and t.dies == 0 and tag != "burst" and not t.buff("control"):
		var p: RefCounted = players[t.owner]
		if p.up("m_nobody") and t.kind in FOOT and not t.returned:
			var z := _running(p.id, "p_standard")
			if not z.is_empty() and z.pos.distance_to(t.pos) <= z.r:
				p.coming.append([tick + 12 * TICK, t.kind, t.level])
		if p.up("s_last") and t.d.get("base", t.kind) in ["snapper", "rhino"]:
			for i in 2:
				spawn("mothling", t.owner, near_free(t.pos + Vector2.from_angle(i * PI) * 0.5)).dies = tick + 8 * TICK
		if p.up("s_tide") and t.kind == "wolf":
			p.fallen += 1
			if p.fallen >= 3:
				p.fallen = 0
				var hall := nearest_hall(t.pos, p.id)
				if hall != null:
					for i in 2:
						if _army_has_room(p, "wolf"):
							p.supply += float(deliver(hall, "wolf").d.supply)
