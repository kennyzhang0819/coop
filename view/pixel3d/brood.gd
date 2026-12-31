extends "res://view/brood3d.gd"
## Eggs, larvae and pods as sprites: the same as brood3d.gd, put into the batch of units.gd.

const Atlas := preload("res://view/pixel3d/atlas.gd")
const TEAMS := preload("res://view/pixel3d/units.gd").TEAMS


func egg(u: RefCounted, at: Vector3, size: float, left: float) -> bool:
	eggs[u.id] = {"at": at, "size": size, "left": left, "owner": u.owner, "seen": true}
	return true


func pod(owner: int, from: Vector3, to: Vector3, life: float) -> bool:
	if pods.size() >= PODS:
		return false
	pods.append({"born": fx.now, "from": from, "to": to, "life": life, "owner": owner})
	return true


func show_all(w: RefCounted, _delta: float) -> void:
	for id: int in eggs.keys():
		if eggs[id].seen:
			eggs[id].seen = false
		else:
			eggs.erase(id)
	pods = pods.filter(func(p: Dictionary) -> bool: return fx.now - p.born < p.life + OPEN + 0.7)
	for p: Dictionary in pods:
		var k: float = (fx.now - p.born) / p.life
		if k < 1.0:
			var at := _at(p, k)
			fx.streak_now(fx.Looks.SHELL, at + (p.from - p.to).normalized() * 7.0, at + Vector3(0, 0.4, 0), 0.42, fx.Looks.tone("fire"))
	var here := {}
	for u: RefCounted in fx.states.dens:
		if fx.units.by_id.has(u.id) and u.hp > 0.0 and fx.sees(u.pos):
			here[u.id] = true
			if not dens.has(u.id):
				dens[u.id] = []
			var them: Array = dens[u.id]
			while them.size() < u.larvae:
				var p := _place(u, them.size(), fx.luck())
				them.append({"at": p, "to": p, "left": fx.luck() < 0.5, "way": 0.0, "owner": u.owner})
			them.resize(u.larvae)
			for i in them.size():
				var o: Dictionary = them[i]
				var way: Vector2 = o.to - o.at
				if way.length() < 0.05:
					if fx.luck() < _delta * 0.25:
						o.to = _place(u, i, fx.luck())
				else:
					o.at += way.limit_length(0.32 * _delta)
					o.way += 0.32 * _delta
					o.left = way.x < 0.0
	for id: int in dens.keys():
		if not here.has(id):
			dens.erase(id)


static func _at(p: Dictionary, k: float) -> Vector3:
	return p.from.lerp(p.to, k * k * 0.35 + k * 0.65)


static func _pic(kind: String, clip: String, frame: int) -> Array:
	var a: Array = Atlas.info[kind].anims.get(clip, Atlas.info[kind].anims.idle)
	return Atlas.sheets[_sheet(kind)][int(a[0]) + frame % int(a[1])]


static func _sheet(kind: String) -> String:
	return kind + "*1" if Atlas.sheets.has(kind + "*1") else Atlas.sheets.keys().filter(func(s: String) -> bool: return s.get_slice("*", 0) == kind)[0]


func draw(b: RefCounted) -> void:
	var beat := int(fx.now * 6.0)
	for id: int in eggs:
		var e: Dictionary = eggs[id]
		var shake: float = (1.0 if beat * 2 % 2 == 0 else -1.0) / 24.0 if e.left < 0.9 else 0.0
		b.add(_pic("hive_egg", "idle", beat + id), e.at + Vector3(shake, 0, 0.2), id % 2 == 0, TEAMS[mini(e.owner, 3)], Atlas.foot(_sheet("hive_egg")), 0.5, 0.0, 0.3, 0.0, 0.2)
	for p: Dictionary in pods:
		var k: float = (fx.now - p.born) / p.life
		var at := _at(p, minf(k, 1.0))
		var after: float = fx.now - p.born - p.life - OPEN
		var f := _pic("pod", "idle", 0)
		if after > 0.0:
			f = load("res://view/pixel3d/units.gd")._sunk(f, after * f[3] / 0.7)
		b.add(f, Vector3(at.x, p.to.y, at.z + 0.2), false, TEAMS[mini(p.owner, 3)], Atlas.foot(_sheet("pod")), 0.0, 0.0, 0.3, 0.0, 0.2, maxf(0.0, at.y - p.to.y))
	for id: int in dens:
		for o: Dictionary in dens[id]:
			var walks: bool = o.at.distance_to(o.to) > 0.05
			b.add(_pic("maggot", "walk" if walks else "idle", int(o.way * 14.0) if walks else beat / 2 + id), fx.land_at(o.at), o.left, TEAMS[mini(o.owner, 3)], Atlas.foot(_sheet("maggot")), 0.0, 0.0, 0.15, 0.0, 0.0)
