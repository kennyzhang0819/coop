extends RefCounted
## What a unit's state looks like: `STATES` in fx_looks.gd says what stands over it, lies at its feet, wraps it and drifts
## off it. Bodies that change (ghosts, eggs, buildings that rise, what is lifted) are done here on the nodes of units3d.gd.

const Looks := preload("res://view/fx_looks.gd")
const Units := preload("res://view/units3d.gd")
const Unit := preload("res://sim/unit.gd") # typed, for this runs over everybody each frame

const OWN := {"cloak": [0.60, 0.85], "seen": [0.55, 0.6]} # baked bodies: how solid, and how much of their own colours

var fx: Node3D
var mirages := {} # those there are, so that they die like one
var ghosts := {} # name -> material
var dens: Array[Unit] = [] # with larvae round them
var _busy: Array[Unit] = []
var _tick := -1


func _init(f: Node3D) -> void:
	fx = f
	for g: Array in [["cloak", Color(0.45, 0.8, 1.0), 0.1], ["seen", Color(1.0, 0.45, 0.35), 0.16], ["mirage", Color(0.35, 0.5, 1.0), 0.8, 0.75], ["stasis", Color(0.5, 0.85, 1.0), 1.0, 0.85], ["ghost", Color(0.45, 1.0, 0.7), 0.25]]:
		var m := ShaderMaterial.new()
		m.shader = load("res://view/shaders3d/fx_ghost.gdshader")
		m.set_shader_parameter("tone", g[1])
		m.set_shader_parameter("solid", g[2])
		m.set_shader_parameter("own", g[3] if g.size() > 3 else 0.0)
		ghosts[g[0]] = m


func show_all(part: float, delta: float) -> void:
	var w: RefCounted = fx.world
	for m: ShaderMaterial in ghosts.values():
		m.set_shader_parameter("now", fx.now)
	var tick: float = w.tick - 1.0 + part
	if w.tick != _tick:
		_tick = w.tick
		_sort_out(w)
	var by_id: Dictionary = fx.units.by_id
	for u: Unit in _busy:
		if not by_id.has(u.id):
			continue
		var o: Dictionary = by_id[u.id]
		var calm := u.buffs.is_empty()
		if not calm or u.cloaked or u.mirage or o.gone or u.built < 1.0 or o.changed:
			_body(u, o, tick, delta)
		var at: Vector3 = o.n.position
		if u.shield > 0.0 and u.hit_tick >= w.tick - 5:
			var tall: float = fx.units.tall(u)
			fx.skin_now(1, at + Vector3(0, tall * 0.45, 0), Vector3(u.r * 1.25 + 0.15, tall * 0.62, u.r * 1.25 + 0.15), Looks.tone("cyan"), (tick - u.hit_tick) / 6.0)
		if not calm:
			_buffs(u, at, tick, delta)
		if u.carry > 0:
			_load(u, at)
		if not u.channel.is_empty():
			_casting(u, at, tick, delta)
		if u.team == 0 and u.cloaked and u.seen and u.inside == 0: # the enemy has an eye on him
			fx.puff_now(Looks.EYE, fx.units.top_of(u, 0.45), 0.28, Looks.tone("red"))


## Once a tick: who has anything to show at all. Most have not.
func _sort_out(w: RefCounted) -> void:
	_busy.clear()
	mirages.clear()
	dens.clear()
	var by_id: Dictionary = fx.units.by_id
	var middle: Vector2 = fx.cam.target
	var far: float = fx.cam.dist * 1.25 + 12.0
	far *= far
	var lately: int = w.tick - 5
	for u: Unit in w.units:
		if u.mirage:
			mirages[u.id] = true
		if not by_id.has(u.id) or u.d.has("resource"):
			continue
		if u.larvae > 0 and w.hatches(u) and u.pos.distance_squared_to(middle) < far:
			dens.append(u)
		if u.buffs.is_empty() and u.carry == 0 and not u.cloaked and not u.mirage and u.built >= 1.0 and u.channel.is_empty() and (u.shield <= 0.0 or u.hit_tick < lately) and not by_id[u.id].changed and not by_id[u.id].gone:
			continue
		if by_id[u.id].changed or u.pos.distance_squared_to(middle) < far:
			_busy.append(u)


func _buffs(u: RefCounted, at: Vector3, tick: float, delta: float) -> void:
	var tall: float = fx.units.tall(u)
	var top := 0
	var feet := 0
	var skinned := false
	var ground_y: float = at.y - (Units.FLY if u.air else 0.0)
	for name: String in u.buffs:
		var drawn: Callable = fx.spells.sign_of(name)
		if drawn.is_valid():
			drawn.call(fx.spells, u, at, tick, delta)
			continue
		var s: Variant = Looks.STATES.get(name)
		if s == null:
			if name == "locking":
				var t: RefCounted = fx.world.unit(u.buffs.locking.v)
				if t != null:
					fx.streak_now(Looks.AIM, fx.units.place_of(u.id, "eye", fx.tip_of(u)), fx.body_of(t), 0.045, Color(1.0, 0.2, 0.12, 0.8))
					fx.puff_now(Looks.SHACKLE, fx.units.top_of(t, 0.5), 0.45, Looks.tone("red"))
			continue
		if s.has("over"):
			var tint := Looks.tone(s.over[1])
			var p: Vector3 = fx.units.top_of(u, 0.55 + top * 0.5)
			if s.over[0] == Looks.STAR:
				for i in 3:
					var a: float = fx.now * 4.0 + i * TAU / 3.0
					fx.puff_now(Looks.STAR, p + Vector3(cos(a) * (u.r * 0.6 + 0.15), 0.08 * sin(a * 2.0), sin(a) * (u.r * 0.6 + 0.15)), 0.17 + u.r * 0.06, tint)
			else:
				fx.puff_now(s.over[0], p, 0.3, tint, 0.0 if s.over[0] != Looks.CHEVRON else fposmod(fx.now, 0.6))
			top += 1
		if s.has("feet") and feet < 2:
			fx.mark_now(s.feet[0], Vector3(at.x, ground_y, at.z), u.r + 0.32 + feet * 0.2, Looks.tone(s.feet[1]), fposmod(fx.now * 0.45, 1.0), 0.0)
			feet += 1
		if s.has("skin") and not skinned and (u.extra > 0.0 or name == "lift"):
			skinned = true
			var left: float = (u.buffs[name].until - tick) / 20.0
			var wide: float = u.r * 1.3 + 0.18
			fx.skin_now(s.skin[0], at + Vector3(0, tall * 0.45, 0), Vector3(wide, tall * 0.68 + 0.1, wide), Looks.tone(s.skin[1]) * Color(1, 1, 1, clampf(left * 2.0, 0.25, 1.0)))
		if s.has("off") and fx.luck() < delta * s.off[2]:
			_drift(s.off[0], Looks.tone(s.off[1]), at, u, tall)


func _drift(shape: int, tint: Color, at: Vector3, u: RefCounted, tall: float) -> void:
	var p: Vector3 = at + fx.spread(u.r * 0.9, tall * 0.8) + Vector3(0, 0.15, 0)
	match shape:
		Looks.DROP:
			fx.puff(shape, p, Vector3(0, 0.4, 0), 0.13, 0.07, 0.55, tint, 5.0, 1)
		Looks.SPARK:
			fx.puff(shape, p, Vector3(0, 2.2, 0), 0.05, 0.04, 0.5, tint, 0, 0.6, 0, 0.5)
		Looks.CROSS:
			fx.puff(shape, p, Vector3(0, 1.2, 0), 0.16, 0.13, 0.8, tint, 0, 0.8)
		Looks.FIRE when fx.Humans.bone(fx, u, "jet", Vector3.INF) != Vector3.INF: # out of its own pipes
			for name: String in ["jet", "jet2"]:
				fx.puff(shape, fx.Humans.bone(fx, u, name, at), Vector3(-cos(u.face), 0, -sin(u.face)) * 2.4, 0.16, 0.34, 0.3, tint, 0, 2, 1)
		Looks.FIRE:
			fx.puff(shape, at + Vector3(-cos(u.face) * u.r, tall * 0.4, -sin(u.face) * u.r), Vector3(-cos(u.face), 0, -sin(u.face)) * 2.0, 0.22, 0.4, 0.35, tint, 0, 2, 1)
		_:
			fx.puff(shape, p, fx.spread(0.8, 1.2), 0.16, 0.1, 0.7, tint, 1.0, 1.0, 4)


func _load(u: RefCounted, at: Vector3) -> void:
	var p := at + Vector3(cos(u.face) * u.r * 1.05, fx.units.tall(u) * 0.5, sin(u.face) * u.r * 1.05)
	if u.carry_gas:
		fx.solids.put(Transform3D(Basis(Vector3.UP, -u.face).scaled(Vector3(0.36, 0.34, 0.36)), p), Color(0, 1, 0.3, 0), Color(0.3, 0.95, 0.5))
	else:
		fx.crystals.put(Transform3D(Basis(Vector3.UP, -u.face) * Basis(Vector3.RIGHT, 0.5).scaled(Vector3.ONE * 0.42), p), Color(0, 2, 0, 0), Color(0.3, 0.75, 1.0))


## What a long cast looks like while it goes on.
func _casting(u: RefCounted, at: Vector3, tick: float, delta: float) -> void:
	var c: Dictionary = u.channel
	var ab: Dictionary = fx.world.Defs.ABILITIES[c.a]
	var k := clampf((tick - c.from) / maxf(1.0, c.end - c.from), 0.0, 1.0)
	var t: RefCounted = fx.world.unit(c.u)
	if fx.spells.say("held_" + c.a, [fx.spells, u, at, k, t, delta]):
		return
	match c.a:
		"snipe":
			if t != null:
				fx.streak_now(Looks.AIM, fx.tip_of(u), fx.body_of(t), 0.035 + 0.05 * k, Color(1.0, 0.85, 0.4, 0.5 + 0.5 * k))
				fx.puff_now(Looks.SHACKLE, fx.units.top_of(t, 0.5), 0.7 - 0.35 * k, Looks.tone("gold"))
		"nuke": # the red thread from his glass to where it will fall
			var eye: Vector3 = fx.Humans.bone(fx, u, "glass", fx.tip_of(u))
			fx.streak_now(Looks.AIM, eye, fx.land_at(c.p, 0.1), 0.05 + 0.02 * sin(fx.now * 9.0), Color(1.0, 0.16, 0.10, 0.85))
			fx.puff_now(Looks.GLOW, eye, 0.20 + 0.03 * sin(fx.now * 9.0), Color(1.0, 0.25, 0.15))
		"yamato", "yamato_free":
			var p: Vector3 = fx.tip_of(u)
			fx.puff_now(Looks.GLOW, p, 0.6 + 2.0 * k, Looks.tone("fire"))
			fx.skin_now(5, p, Vector3.ONE * (0.1 + 0.45 * k), Looks.tone("fire"))
			if t != null:
				fx.streak_now(Looks.AIM, p, fx.body_of(t), 0.05, Color(1, 0.4, 0.15, 0.6))
			if fx.luck() < delta * 30.0:
				var off: Vector3 = fx.spread(1.8, 1.0)
				fx.puff(Looks.SPARK, p + off, -off * 2.2, 0.06, 0.04, 0.4, Looks.tone("gold"), 0, 0.2, 0, 0.5)
		"lift":
			if t != null:
				fx.streak_now(Looks.BEAM, fx.tip_of(u), fx.body_of(t), 0.3, Looks.tone("coral"), 0.0)
		"jump":
			fx.skin_now(5, at + Vector3(0, 0.6, 0), Vector3.ONE * (0.2 + 1.6 * k * k), Looks.tone("blue") * Color(1, 1, 1, 0.55))
			fx.mark_now(Looks.CLOSING, fx.land_at(c.p), 2.6 - 1.4 * k, Looks.tone("blue"), 0.5)
	if ab.has("to") and fx.luck() < delta * 12.0:
		match fx.race_of(u):
			"beasts":
				fx.puff(Looks.SMOKE, at + fx.spread(u.r), fx.spread(1.0, 1.0), 0.25, 0.6, 0.7, Color(0.5, 0.4, 0.28, 0.6), 0, 2)
			"plants":
				fx.puff(Looks.PETAL, at + fx.spread(u.r, 0.8), Vector3(0, 1.4, 0), 0.16, 0.12, 0.8, Looks.tone("cyan"), 0, 1, 4)
			_:
				fx.puff(Looks.SMOKE, at + fx.spread(u.r, 0.5), Vector3(0, 1.3, 0), 0.16, 0.45, 0.7, Color(0.82, 0.8, 0.76, 0.55), 0, 1)


## Changes to the body itself. `o` is its entry in units3d.gd, new whenever its node is.
func _body(u: RefCounted, o: Dictionary, tick: float, delta: float) -> void:
	var node: Node3D = o.n
	var look := ""
	if u.buff("stasis"):
		look = "stasis"
	elif u.mirage:
		look = "mirage"
	elif u.d.has("ghost") and u.team == 0: # a foe's shade does not say that it is none of flesh
		look = "ghost"
	elif u.cloaked:
		look = "cloak" if u.team == 0 else "seen"
		if look == "cloak" and u.d.pre != "" and Units.facts_of(u.d.art).get("dug", false) and not u.buff("cloak"):
			look = "" # the heap of earth he lies under says it
	if o.get("look", "") != look:
		o["look"] = look
		for m: MeshInstance3D in o.get("meshes", []):
			m.material_override = _ghost(look, u) if look != "" else null
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if look in ["", "stasis"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# lifted off its feet, and set down again
	var up: float = o.get("up", 0.0)
	if u.lifted or up > 0.0:
		up = move_toward(up, 1.5 if u.lifted else 0.0, delta * (5.0 if u.lifted else 9.0))
		o["up"] = up
		node.position.y += up + (0.12 * sin(fx.now * 3.0) if u.lifted else 0.0)
		node.rotation.x = 0.25 * sin(fx.now * 2.0) * up / 1.5
	var size := Vector3.ONE
	if u.structure and u.built < 1.0:
		size = _rising(u, node, delta)
	elif u.buff("egg"):
		size = _hatching(u, o, tick)
	if o.get("size", Vector3.ONE) != size:
		o["size"] = size
		node.scale = size
	o.changed = look != "" or up > 0.0 or size != Vector3.ONE # so that it is set right again


## What one sees through: of a baked body its own skin shines through a little, or a unit that is always cloaked would never show
## its paint. One material a look, kind and colour.
func _ghost(look: String, u: RefCounted) -> ShaderMaterial:
	if not Units.Hd.has(u.d.art):
		return ghosts[look]
	var key := "%s|%s|%s" % [look, u.d.art, Units.dye_of(u.d.art, u.owner).to_html()]
	if not ghosts.has(key):
		var m: ShaderMaterial = ghosts[look].duplicate()
		m.set_shader_parameter("skin", Units.Hd._map(u.d.art + "_a"))
		m.set_shader_parameter("skinned", 1.0)
		m.set_shader_parameter("owner", Units.dye_of(u.d.art, u.owner))
		if OWN.has(look):
			m.set_shader_parameter("solid", OWN[look][0])
			m.set_shader_parameter("own", OWN[look][1])
		ghosts[key] = m
	return ghosts[key]


func _rising(u: RefCounted, node: Node3D, delta: float) -> Vector3:
	var k: float = clampf(u.built, 0.0, 1.0)
	var y: float = fx.ground.height_at(u.pos)
	var at := Vector3(u.pos.x, y, u.pos.y)
	if fx.units.facts_of(u.d.art).get("clips", {}).has("rise"): # its own clip shows it
		return Vector3.ONE
	match fx.race_of(u):
		"beasts", "blight": # swells out of the ground
			var beat: float = 1.0 + 0.03 * sin(fx.now * 6.0)
			if fx.luck() < delta * 5.0:
				fx.puff(Looks.DROP, at + fx.spread(u.r, 0.4), Vector3(0, 1.6, 0), 0.16, 0.08, 0.6, Looks.tone("bile"), 5, 1)
			return Vector3.ONE * lerpf(0.35, 1.0, k) * Vector3(beat, 2.0 - beat, beat)
		"plants":
			fx.mark_now(Looks.HASTE, at, u.r * 1.05, Looks.tone("cyan"), fposmod(fx.now * 0.12, 1.0))
			if fx.luck() < delta * 8.0:
				fx.puff(Looks.PETAL, at + fx.spread(u.r, 0.4), Vector3(0, 1.8, 0), 0.17, 0.12, 1.0, Looks.tone("cyan"), 0, 0.6, 4)
			return Vector3.ONE * lerpf(0.2, 1.0, 1.0 - (1.0 - k) * (1.0 - k))
	# rises storey by storey
	node.position.y = y - (1.0 - k) * fx.units.tall(u) * 0.85
	if fx.luck() < delta * 4.0:
		fx.puff(Looks.SMOKE, at + fx.spread(u.r), fx.spread(0.6, 0.6), 0.3, 0.7, 0.9, Color(0.6, 0.52, 0.42, 0.5), 0, 1.5)
	return Vector3.ONE


## Beasts lie in an egg until they are something else; plants open out of a bud.
func _hatching(u: RefCounted, o: Dictionary, tick: float) -> Vector3:
	var left: float = maxf(0.0, (u.buffs.egg.until - tick) / 20.0)
	var at: Vector3 = o.n.position
	if fx.race_of(u) == "plants":
		var k := clampf(1.0 - left / 3.6, 0.0, 1.0)
		var tall: float = fx.units.tall(u)
		var wide: float = (u.r * 1.25 + 0.2) * (0.4 + 0.6 * k)
		fx.spells.body("bud", fx.spells.LEAF, at, Basis(Vector3.UP, u.id * 1.3).scaled(Vector3(wide * 2.2, (tall * 1.1 + 0.3) * (0.5 + 0.5 * k), wide * 2.2)), 0.0, 0.05)
		fx.spells.lay_now(fx.spells.WREATH, fx.spells.DEW, at, u.r + 0.45, 0.4, 9.0, fx.now * 0.7, Color.WHITE, 0.5, u.air)
		return Vector3.ONE * lerpf(0.5 if o.play != null and o.play.has_animation("grow") else 0.15, 1.0, sqrt(k))
	var big: float = 1.0 + u.r * 1.1
	if not u.channel.is_empty(): # the buff outlasts the change by a second
		left -= 1.0
	if fx.brood.egg(u, at, big * 1.15, left):
		return Vector3.ONE * 0.01
	fx.solids.put(Transform3D(Basis.from_scale(Vector3(big, big * 1.05, big)), at + Vector3(0, big * 0.5, 0)), Color(0, 1, fposmod(u.id * 0.37, 1.0), 0), Color(0.72, 0.5, 0.3))
	fx.mark_now(Looks.ROOTS, at, big * 0.75, Color(0.45, 0.35, 0.16), 0.0)
	return Vector3.ONE * 0.01
