extends Node3D
## Units on the 3D board: painted, or the HD or simple model that stands in until it is (docs/painted.md, Who is painted).

const Ground := preload("res://view/ground.gd")
const Hd := preload("res://view/hd.gd")
const Defs := preload("res://sim/defs.gd")
const Lod := preload("res://view/lod3d.gd")
const Dyes := preload("res://view/dyes.gd")
const Turn := preload("res://view/turn3d.gd")
const Ripe := preload("res://view/ripe3d.gd")
const Fills := preload("res://view/fills3d.gd")
const Layer := preload("res://view/layer3d.gd")
const Habits := preload("res://view/habits3d.gd")
const Acts := preload("res://view/acts3d.gd")
const Ahead := preload("res://view/ahead3d.gd")
const It := preload("res://view/hunt/it.gd")
const Skills := preload("res://view/stand/skills.gd")
const FLY := 3.0
const CLOSE := 3.5 # cells: from here on who will burst swells, if he has the clip `close`
const RAILS := 0.24 # how high their flanges hang, the heads being 0.29 up
const MOODS := {"aligned": "a_", "locking": "l_", "bond": "b_"} # clips of their own while a buff lasts: a_idle, a_walk, a_attack; the one called like the ability leads in
const CROWDS: Array[String] = ["basic", "runner", "bog_imp"]
const CROWD := 120 # with more bodies than this in the picture, small ones move their limbs in every second frame, with twice as many in every third
const CALM := 2.5 # how fast a body in a throng is drawn to where it really is, a second
const FEW := 4 # bodies put up in one frame; each costs up to half a millisecond
const HEADS := {"guard_tower": 0.0, "blight_spine": -PI / 2.0, "blight_spore": -PI / 2.0, "tooth_row": -PI / 2.0, "grave_mortar": -PI / 2.0, "fort_tower": -PI / 2.0} # buildings whose bone `head` looks at whom they shoot, and where to before the first shot
const TURNS: Array[String] = ["whip_worm", "drill_nest", "pitcher_pit"] # buildings that look at whom they shoot

var ground: Ground
var aims: RefCounted # the world, asked where turrets look
var part_of := 0.0 # what part of a tick is shown, less one
var dresser: RefCounted # of the detailed land (view/hd/dresser.gd), which has its own ore and vents
var tone := 1.0
var how := {} # what killed whom (blast, burn), set by fx_hd.gd: who has three deaths dies by it
var casts := {} # who cast what last, set by fx3d.gd
var acts := Acts.new() # what foes with a name do, told by fx_hd.gd
var cast_at := {} # and in which tick: a healer's `cast_tick` is also when he last healed
var held := {} # who is dead and falls in one of the next pictures, set by fx3d.gd
var left := {} # who went without dying, set by fx3d.gd
var breaks := preload("res://view/breaks3d.gd").new()
var risen: Array = [] # [id, seconds of its clip] who begins to climb out of the ground, for fx_hd.gd
var by_id := {} # unit -> {n: node, ...}
var materials: Array[ShaderMaterial] = []
var _dt := 1.0 # seconds since the last picture
var _many := 0 # bodies in the last picture
var _frame := 0
var _begun := false # the first time everybody is put up at once

static var thrifty := true # only who is in the picture moves his limbs
static var _facts := {} # art3d/units/index.json, for the simple models
static var _models := {}
static var _paints := {}
var _ore := ShaderMaterial.new()
var _vent := ShaderMaterial.new()
var _gas := ShaderMaterial.new()
var _made := {}


func _init(g: Ground) -> void:
	ground = g
	_ore.shader = load("res://view/shaders3d/crystal.gdshader")
	_vent.shader = load("res://view/shaders3d/prop.gdshader")
	_gas.shader = load("res://view/shaders3d/gas.gdshader")
	materials = [_ore, _vent, _gas]


func show_all(world: RefCounted, part: float, reveal: bool, delta: float) -> void:
	aims = world
	part_of = part - 1.0
	_dt = delta
	_frame += 1
	var every := 1 if _many <= CROWD else 2 if _many <= CROWD * 2 else 3
	_many = 0
	var here := {}
	var seen_part := Lod.seen(get_viewport().get_camera_3d()) if thrifty and is_inside_tree() else Lod.seen(null)
	var more := FEW if thrifty and _begun else 1 << 30
	_begun = true
	for u: RefCounted in world.units:
		var still: bool = u.d.has("resource") or u.structure
		var seen: bool = u.inside == 0 and (reveal or u.team == 0 or (world.known_at(u.pos) if still else world.can_see(0, u)))
		if not seen:
			continue
		here[u.id] = true
		if not by_id.has(u.id) or by_id[u.id].kind != u.kind or by_id[u.id].owner != u.owner:
			if by_id.has(u.id) and by_id[u.id].art == u.d.art and by_id[u.id].owner == u.owner: # the same body in its other form
				by_id[u.id].kind = u.kind
				by_id[u.id].air = u.air
			elif not by_id.has(u.id) and more <= (0 if seen_part.has_point(u.pos) else FEW / 2):
				continue # in one of the next frames, who is in the picture first
			else:
				more -= 1
				_drop(u.id)
				by_id[u.id] = _stand(u)
				if world.tick - u.born < 10 and not u.moving and by_id[u.id].play != null and by_id[u.id].play.has_animation("rise"):
					by_id[u.id]["rises"] = true
		var o: Dictionary = by_id[u.id]
		if u.d.has("resource"):
			continue
		var p: Vector2 = u.was.lerp(u.pos, part) if not (u.champion and u.owner == 0) else _led(o, u, part, delta, world.tick)
		if u.team == 1 and u.r < 0.8 and not u.air and not u.structure:
			p = _calm(o, u, p, delta)
		var y: float = o.soil if o.get("sparse", false) and (_frame + int(u.id)) % every != 0 else ground.height_at(p) if ground.cell(floori(p.x), floori(p.y)) != 0 or not u.air else float(o.y)
		if u.d.has("rail") and ground.cell(floori(p.x), floori(p.y)) == 0: # in its tunnel, past the edge of the map
			y = 0.0
		if u.r < 0.8:
			o["soil"] = y
		y += u.up
		o.y = y if o.fresh or not u.air else lerpf(o.y, y, 1.0 - exp(-5.0 * delta))
		if u.d.has("cliff") or u.up > 0.0 or o.get("stood", false) or o.has("leap"): # onto a wall and down again in one bound
			o["stood"] = u.up > 0.0
			_leap(o, y, delta)
		o.fresh = false
		var node: Node3D = o.n
		node.position = Vector3(p.x, o.y + height_of(o, u, world.tick + part - 1.0) + (RAILS if u.d.has("rail") else 0.0), p.y)
		if o.play != null: # who is out of the picture stands still, and nobody sees it
			var near := seen_part.grow(u.r).has_point(p)
			if near != o.play.active:
				o.play.active = near
			if not near and not o.get("off", false):
				o["off"] = true
				node.visible = false
			elif near and o.get("off", false):
				o["off"] = false
				node.visible = true
			if not near:
				continue
		_many += 1
		if u.structure or o.play == null:
			_pose(o, u, world.tick)
		else:
			_limbs(o, u, every if u.r < 0.8 and not u.champion else 1, delta)
		if o.has("fills"):
			o.fills.watch(u, world.tick, delta)
		if o.has("ripe"):
			o.ripe.watch(u, world.tick, delta)
		if u.structure and (u.d.armed or acts.now.has(u.id)) and o.play != null:
			_look(o, u, delta)
	for id: int in by_id.keys():
		if not here.has(id) and not held.has(id):
			var o: Dictionary = by_id[id]
			if left.has(id):
				left.erase(id)
				_drop(id)
			elif o.play != null and o.play.has_animation("death") and world.unit(id) == null and o.shown:
				by_id.erase(id)
				var ends: Array = ["death", "death2", "death3"].filter(o.play.has_animation)
				var end: String = ends[id % ends.size()]
				if ends.size() == 3: # topples, is blown apart, burns
					end = {"blast": "death2", "burn": "death3"}.get(how.get(id, ""), "death")
				how.erase(id)
				var pre: String = Defs.UNITS[o.kind].pre
				if pre != "" and o.play.has_animation(pre + "death"):
					end = pre + (end if o.play.has_animation(pre + end) else "death")
				o.play.speed_scale = 1.0
				o.play.play(end, 0.1)
				if o.get("look", "") in ["cloak", "seen", "stasis"]: # the dead are not veiled, or one would not see them wither or burn
					for m: MeshInstance3D in o.meshes:
						m.material_override = null
						m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				if o.fine:
					_wither(o, Hd.facts[Hd.pick(o.art, id)].clips.get(end, {}).get("fades", []))
				if o.air: # its clip tumbles, and the ground is below
					var p: Vector3 = o.n.position
					var fall: Tween = o.n.create_tween()
					fall.tween_property(o.n, "position:y", ground.height_at(Vector2(p.x, p.z)), falls(o.art)).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				if facts_of(o.art).has("stays"):
					breaks.fell(o.n)
				else:
					get_tree().create_timer(o.play.get_animation(end).length + 1.5).timeout.connect(o.n.queue_free)
			elif world.unit(id) == null and not o.gone and is_inside_tree():
				by_id.erase(id)
				_sink(o)
			else:
				_drop(id)


## In a throng before a gate small bodies are shoved to and fro. Who gets nowhere is drawn where he stands on the average of the last
## moments; who gets on is where he is.
func _calm(o: Dictionary, u: RefCounted, p: Vector2, delta: float) -> Vector2:
	var on: Vector2 = o.get("on", Vector2.ZERO) # cells a second, over the last half second
	on = on.lerp((u.pos - u.was) * 20.0, 1.0 - exp(-3.0 * delta))
	o["on"] = on
	var seen: Vector2 = o.get("seen_at", p)
	if seen.distance_squared_to(p) > 0.25:
		seen = p + (seen - p).limit_length(0.5 if seen.distance_squared_to(p) < 2.0 else 0.0)
	seen = seen.lerp(p, 1.0 - exp(-lerpf(CALM, 30.0, smoothstep(0.5, 1.4, on.length())) * delta))
	o["seen_at"] = seen
	return seen


## Turns a body and moves its limbs: a small one in a crowd only in some frames, each in another one, by the time that went by.
func _limbs(o: Dictionary, u: RefCounted, every: int, delta: float) -> void:
	var p: AnimationPlayer = o.play
	if every > 1:
		if not o.get("sparse", false):
			o["sparse"] = true
			o["late"] = 0.0
			p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		o.late += delta
		if (_frame + int(u.id)) % every == 0:
			_dt = o.late
			_pose(o, u, aims.tick)
			_dt = delta
			p.advance(o.late)
			o.late = 0.0
		return
	if o.get("sparse", false):
		o["sparse"] = false
		p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
		p.advance(o.late)
	_pose(o, u, aims.tick)


## Who walks over cliffs does it in one bound: as the ground steps up or down under him he flies from one height to the other, in his
## clip `leap` if he has one.
func _leap(o: Dictionary, y: float, delta: float) -> void:
	var was: float = o.get("sole", y)
	o["sole"] = y
	if absf(y - was) > 0.5 or o.has("leap") and absf(y - float(o.leap.to)) > 0.5:
		o["leap"] = {"from": o.get("high", was), "to": y, "k": 0.0}
	if o.has("leap"):
		o.leap.k += delta / 0.46
		if o.leap.k >= 1.0:
			o.erase("leap")
		else:
			var k: float = o.leap.k
			o.y = lerpf(o.leap.from, o.leap.to, smoothstep(0.0, 1.0, k)) + 3.2 * k * (1.0 - k)
	o["high"] = o.y


## Colour and light go out of it from one second of its death to another.
func _wither(o: Dictionary, fades: Array) -> void:
	if fades.size() != 2:
		return
	for m: MeshInstance3D in o.meshes:
		var t := m.create_tween()
		t.tween_interval(maxf(float(fades[0]), 0.001))
		t.tween_method(func(k: float) -> void: m.set_instance_shader_parameter("life", k), 1.0, 0.0, maxf(float(fades[1]) - float(fades[0]), 0.05))


## The player has chosen another colour: everybody is made anew.
func dye_anew() -> void:
	for o: Dictionary in by_id.values():
		if o.owner < 2:
			o.owner = -1


func _drop(id: int) -> void:
	if by_id.has(id):
		by_id[id].n.queue_free()
		by_id.erase(id)


## A body with no death of its own: it goes down, a building slowly.
func _sink(o: Dictionary) -> void:
	var n: Node3D = o.n
	var t := n.create_tween().set_parallel()
	var time := 1.3 if o.big else 0.35
	t.tween_property(n, "position:y", n.position.y - (3.5 if o.big else 0.6), time).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	t.tween_property(n, "rotation:z", 0.16 if o.big else 1.2, time)
	t.chain().tween_callback(n.queue_free)


## Seconds a flyer takes to come down when it dies.
static func falls(art: String) -> float:
	var f := facts_of(art)
	return float(f.down) if f.has("down") else clampf(float(f.get("clips", {}).get("death", {}).get("seconds", 0.5)) * 0.85, 0.35, 1.4)


## How high over the land it flies: less and less while it lands.
func height_of(_o: Dictionary, u: RefCounted, tick: float) -> float:
	if not u.channel.is_empty():
		var to: String = Defs.ABILITIES[u.channel.a].get("to", "")
		if to != "" and Defs.UNITS[to].air != u.air:
			var k := clampf((tick - u.channel.from) / maxf(1.0, u.channel.end - u.channel.from), 0.0, 1.0)
			return FLY * smoothstep(0.0, 1.0, 1.0 - k if u.air else k)
	return FLY if u.air else 0.0


## A building that shoots looks where, all of it or its head.
func _look(o: Dictionary, u: RefCounted, delta: float) -> void:
	if acts.now.has(u.id) and o.head != null: # no weapon of the sim's: where it throws it says by its face
		o.look_at = lerp_angle(o.look_at, -u.face, 1.0 - exp(-10.0 * delta))
		o.head.angle = o.look_at
		return
	if u.fire_tick < 0 or not (o.head != null or u.d.art in TURNS):
		return
	if o.head == null: # a house's front is to the camera, not to the east
		var calm: bool = aims.tick - u.fire_tick > 80
		o.n.rotation.y = lerp_angle(o.n.rotation.y, 0.0 if calm else PI / 2.0 - aims.aim_of(u, part_of), 1.0 - exp(-(2.0 if calm else 10.0) * delta))
		return
	o.look_at = lerp_angle(o.look_at, -aims.aim_of(u, part_of), 1.0 - exp(-(40.0 if u.turret > 0.0 else 10.0) * delta))
	o.head.angle = o.look_at


## Whether its legs go. In a crowd a body is shoved and waits from tick to tick, so its speed is taken over a tenth of a second,
## and who stands but is pushed along walks too.
func _walks(o: Dictionary, u: RefCounted) -> bool:
	var dt := _dt
	var now: float = u.was.distance_to(u.pos) * 20.0
	o["speed"] = lerpf(o.get("speed", now), now, 1.0 - exp(-10.0 * dt))
	var did: bool = o.get("walks", false)
	if o.has("on") and o.on.length() < (0.35 if did else 0.6): # shoved about, it gets nowhere
		o["walks"] = false
		return false
	o["walks"] = now > 0.05 and (o.speed > (0.15 if did else 0.3) if u.moving else o.speed > (0.5 if did else 0.8))
	return o.walks


## Units turn instead of jumping round. What has a turret in the sim looks with that; whose model has none turns to its target whole
## while it stands.
## Where the player's own hero is drawn: not between the last two ticks but ahead of the last, on the way he goes, so that an order is seen
## to be obeyed in the very tick. What a tick then says otherwise is made good within a tenth of a second. docs/heroes.md, How it feels
func _led(o: Dictionary, u: RefCounted, part: float, delta: float, tick: int) -> Vector2:
	var step: Vector2 = u.pos - u.was
	if step.length() > 1.5: # a blink
		step = Vector2.ZERO
		o.erase("led")
	var to: Vector2 = u.pos + step * part
	if o.get("led_tick", -1) != tick:
		o["led_tick"] = tick
		o["slip"] = (o.led - to).limit_length(0.8) if o.has("led") else Vector2.ZERO
	o.slip *= exp(-18.0 * delta)
	o["led"] = to + o.slip
	return o.led


func _steer(o: Dictionary, u: RefCounted) -> void:
	var dt := _dt
	var aim: float = -aims.aim_of(u, part_of) if aims != null else -u.face
	var hull: float = aim if u.turret > 0.0 and o.turret == null and not u.moving else -u.face
	if not o.has("steered"):
		o["steered"] = true
		o.n.rotation.y = hull
	if o.turret == null:
		o.n.rotation.y = lerp_angle(o.n.rotation.y, hull, 1.0 - exp((-9.0 if o.has("habit") else -30.0 if u.champion and u.owner == 0 else -16.0) * dt))
		if o.has("habit"):
			Habits.watch(o, u, _foe(u), dt)
		return
	o.n.rotation.y = rotate_toward(o.n.rotation.y, hull, 3.6 * dt)
	o.look_at = aim
	o.turret.angle = angle_difference(o.n.rotation.y, aim)


## Where whom it is after stands, or INF.
func _foe(u: RefCounted) -> Vector2:
	if u.tgt <= 0 or not by_id.has(u.tgt):
		return Vector2.INF
	var p: Vector3 = by_id[u.tgt].n.position
	return Vector2(p.x, p.z)


## How high a unit stands, in metres.
func tall(u: RefCounted) -> float:
	var f := facts_of(u.d.art)
	var grown: float = by_id[u.id].n.scale.y if u.d.has("hero") and by_id.has(u.id) else 1.0
	return float(f.height) * _larger(u) * grown if f.has("height") else u.r * (1.5 if u.structure else 2.0) + 0.3


## Who has a body of his own was built at his size, or his facts say how much larger he is (`larger`, the Daybreak).
static func _larger(u: RefCounted) -> float:
	var own: float = facts_of(u.d.art).get("larger", 1.0)
	return own if own != 1.0 else u.d.scale if u.air and u.d.art != u.kind and u.d.pre == "" else 1.0


## A place over its head.
func top_of(u: RefCounted, over: float) -> Vector3:
	var o: Dictionary = by_id[u.id]
	return o.n.position + Vector3.UP * (tall(u) + over)


## Where the shots of a unit leave, or INF if its model does not say.
func tip_of(id: int, second := false) -> Vector3:
	var o: Variant = by_id.get(id)
	var wall := _slit(id)
	if wall != Vector3.INF:
		return wall
	if o == null or o.bones == null:
		return Vector3.INF
	return _place(o, o.tip2 if second and o.tip2 >= 0 else o.tip)


## Where a bone is, with what the view turns after the clip.
func place_of(id: int, bone: String, other: Vector3) -> Vector3:
	var o: Variant = by_id.get(id)
	var wall := _slit(id)
	if wall != Vector3.INF:
		return wall
	return other if o == null or o.bones == null or o.bones.find_bone(bone) < 0 else _place(o, o.bones.find_bone(bone))


## Where one shoots from who is inside a house: out of a gun of it (`gun0` ...) that looks toward whom he is after, or else over the wall on that side. INF for everybody else.
func _slit(id: int) -> Vector3:
	var u: RefCounted = aims.unit(id) if aims != null else null
	if u == null or u.inside == 0 or not by_id.has(u.inside):
		return Vector3.INF
	var host: RefCounted = aims.unit(u.inside)
	if host == null:
		return Vector3.INF
	var o: Dictionary = by_id[u.inside]
	var t: RefCounted = aims.unit(u.tgt) if u.tgt > 0 else null
	var aim: float = (t.pos - host.pos).angle() if t != null and t.pos != host.pos else aims.aim_of(u)
	var mid: Vector3 = o.n.position
	var high: float = mid.y + tall(host) * 0.45
	var best := Vector3.INF
	var least := 0.65
	if not o.has("guns"): # `bones` are kept only of who has a `tip`
		var all: Array = o.n.find_children("*", "Skeleton3D", true, false)
		o["guns"] = all[0] if not all.is_empty() and all[0].find_bone("gun0") >= 0 else null
	for i in 4 if o.guns != null else 0:
		var at: Vector3 = (o.guns.global_transform * o.guns.get_bone_global_pose(o.guns.find_bone("gun%d" % i))).origin
		high = at.y
		var off := absf(angle_difference(atan2(at.z - mid.z, at.x - mid.x), aim)) + (0.3 if i % 2 == u.id % 2 else 0.0) # not all four out of one
		if off < least:
			least = off
			best = at + (Vector3(at.x - mid.x, 0, at.z - mid.z).normalized() * 0.4)
	if best != Vector3.INF:
		return best
	aim += 0.22 * (u.id % 3 - 1)
	return Vector3(mid.x + cos(aim) * host.r * 0.85, high, mid.z + sin(aim) * host.r * 0.85)


func _place(o: Dictionary, bone: int) -> Vector3:
	var at: Vector3 = (o.bones.global_transform * o.bones.get_bone_global_pose(bone)).origin
	if o.get("turret") != null:
		var pose: Vector3 = o.bones.get_bone_global_pose(bone).origin
		var pivot: Vector3 = o.bones.get_bone_global_pose(o.turret.bone).origin
		return o.bones.global_transform * (pivot + (pose - pivot).rotated(Vector3.UP, o.turret.angle))
	if o.head != null: # turned after the clip, so the pose does not know
		var mid: Vector3 = o.n.position
		at = mid + (at - mid).rotated(Vector3.UP, o.look_at)
	return at


## Which of its looks: the n-th of a kind the n-th, but of two brothers the western one is broken on his left, so that the breaks meet.
func _which(u: RefCounted) -> int:
	if u.d.has("bond") and aims != null:
		for o: RefCounted in aims.near(u.pos, 9.0, u.team):
			if o.kind == u.kind and o != u:
				return 0 if u.pos.x < o.pos.x else 1
	return u.id


func _stand(u: RefCounted) -> Dictionary:
	var o := {"kind": u.kind, "art": u.d.art, "owner": u.owner, "gone": u.d.has("resource") or u.d.has("ghost"), "big": u.structure, "changed": false, "air": u.air, "head": null, "turret": null, "fine": Hd.has(u.d.art), "look_at": 0.0, "meshes": [], "bones": null, "tip": -1, "tip2": -1, "y": 0.0, "fresh": true, "play": null, "shown": true}
	if u.d.has("resource"):
		o.n = _resource(u)
	else:
		var fine: bool = o.fine
		var look: String = Hd.pick(u.d.art, _which(u)) if fine else u.d.art
		var dye := dye_of(look, u.owner)
		var m := Hd.make(look, dye, tone, Hd.Schemes.of(u.d)) if fine else _model(look)
		assert(m != null, "no model of " + u.d.art)
		o.n = m if fine else m.duplicate()
		if _larger(u) != 1.0:
			o.n.scale = Vector3.ONE * _larger(u)
		if u.d.art in CROWDS: # who comes in crowds is not of one size
			o.n.scale = Vector3.ONE * (0.94 + 0.13 * fmod(u.id * 0.7548, 1.0))
		if not fine:
			_dress(o.n, dye)
		var ps: Array = o.n.find_children("*", "AnimationPlayer", true, false)
		o.play = ps[0] if not ps.is_empty() else null
		if o.play != null:
			o.play.deterministic = true # a bone a clip does not move goes back to rest
		o.meshes = o.n.find_children("*", "MeshInstance3D", true, false)
		for b: Skeleton3D in o.n.find_children("*", "Skeleton3D", true, false):
			if b.find_bone("tip") >= 0:
				o.bones = b
				o.tip = b.find_bone("tip")
				o.tip2 = b.find_bone("tip2")
			if b.find_bone("turret") >= 0:
				o.turret = Turn.new()
				o.turret.bone = b.find_bone("turret")
				b.add_child(o.turret)
			if u.d.art in HEADS:
				o.head = Turn.new()
				o.head.bone = b.find_bone("head")
				o.look_at = HEADS[u.d.art]
				o.head.angle = o.look_at
				b.add_child(o.head)
		if u.d.has("rail"):
			o.n.rotation.y = -u.face
		if facts_of(u.d.art).has("stays"):
			breaks.clear(Vector3(u.pos.x, 0.0, u.pos.y))
			if o.head != null:
				o.look_at = -u.face
				o.head.angle = o.look_at
		if facts_of(u.d.art).has("fronts"): # made once, its front to the camera, and turned to where it looks
			o.n.rotation.y = PI / 2.0 - u.face
		if facts_of(u.d.art).has("quarters"): # the same on all four sides, so a row of them need not look alike
			o.n.rotation.y = PI / 2.0 * (u.id / 3 % 4)
	add_child(o.n)
	if o.fine:
		It.on(o)
		Skills.on(o)
		Habits.on(o, facts_of(u.d.art))
		Ripe.on(o, facts_of(u.d.art))
		Fills.on(o, facts_of(u.d.art))
	return o


func _pose(o: Dictionary, u: RefCounted, tick: int) -> void:
	var clip := "walk" if _walks(o, u) else "idle"
	if u.d.has("rail"): # the track says where it looks
		if u.pos.distance_squared_to(u.was) > 0.000001:
			o.n.rotation.y = -(u.pos - u.was).angle()
	elif not u.structure: # a hall's gate looks at the camera
		_steer(o, u)
	if o.play == null:
		return
	if _as_before(o, u, tick, clip):
		return
	o.erase("calm")
	if _building(o, u) or _ruined(o, u) or _growing(o, u, tick) or _turning(o, u):
		return
	if o.has("it") and aims != null and not Habits.newborn(o, u, tick) and o.it.play(o, u, tick, clip == "walk", aims, _dt):
		return
	if facts_of(u.d.art).has("stays") and breaks.play(o, u):
		return
	if acts.play(o, u, tick) or _special(o, u, tick) or Habits.newborn(o, u, tick):
		return
	if aims != null and Ahead.play(o, u, aims, facts_of(u.d.art).get("clips", {}), clip == "walk"):
		return
	var blow := attack_clip(u)
	if blow == "attack":
		blow = Habits.blow(o, u, tick)
	var shown: int = _lasts(u, blow) if clip == "idle" else (12 if u.d.has("move_fire") else 4) # who walks on does not glide through the rest of his blow
	var mood := ""
	for b: String in MOODS:
		if u.buff(b) and o.play.has_animation(MOODS[b] + "idle"):
			mood = MOODS[b]
	if mood != "" and o.play.has_animation(mood + blow):
		blow = mood + blow
	var over: String = facts_of(u.d.art).get("clips", {}).get(blow, {}).get("upper", "")
	if clip == "walk" and over != "": # who fires from a turret as he drives: his wheels go on
		if u.fire_tick > 0 and u.fire_tick != o.get("fired", -1) and tick - u.fire_tick < 4:
			_layer(o).start(o.play.get_animation(blow), over)
	elif tick - u.fire_tick < shown:
		clip = blow.trim_prefix(mood).trim_prefix(u.d.pre)
	elif u.structure and (not u.queue.is_empty() or u.digging) and o.play.has_animation("work"):
		clip = "work"
	elif u.d.has("drill") and not u.digging and o.play.has_animation("still"): # no hall near
		clip = "still"
	elif clip == "walk" and u.buff("charging") and o.play.has_animation("charge"):
		clip = "charge"
	elif clip == "walk" and o.play.has_animation("close") and _foe(u).distance_to(u.pos) < CLOSE: # about to burst
		clip = "close"
	var facts: Dictionary = facts_of(u.d.art)
	var step := "%sstride" % u.d.pre if facts.has("%sstride" % u.d.pre) else "stride"
	var slow := 0.12 if mood == o.get("mood", "") else 0.45
	for name: String in [mood + u.d.pre + clip, u.d.pre + clip, clip, u.d.pre + "idle", "idle"]:
		if o.play.has_animation(name):
			if o.play.current_animation != name or (clip.begins_with("attack") and u.fire_tick != o.get("fired", -1)):
				var loop: bool = facts.get("clips", {}).get(name, {}).get("loop", not clip.begins_with("attack"))
				o.play.get_animation(name).loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
				if name != o.play.current_animation or not loop:
					var fresh: bool = name == o.play.current_animation or o.play.current_animation == ""
					if fresh: # the same blow again, or the first clip of all: with nothing to blend from it would come out of the rest pose
						o.play.stop(true)
					o.play.play(name, 0.0 if fresh else slow)
					o["mood"] = mood
					if loop and not (fresh and str(casts.get(u.id, "")).begins_with("to_")): # or a crowd would march in step; who just changed goes on where his change ended
						o.play.seek(fmod(u.id * 0.618, 1.0) * o.play.get_animation(name).length)
			var pace := 1.0
			if clip in ["walk", "carry"] and facts.has(step): # so that feet do not slide
				pace = o.speed / float(facts[step]) * o.play.get_animation(name).length
			elif clip in ["charge", "close"]:
				pace = o.speed / float(facts.clips[clip].stride) * o.play.get_animation(name).length
			o.play.speed_scale = clampf(pace, 0.2, 4.0)
			if clip in ["walk", "idle"] and mood == "":
				o["calm"] = clip
				o["calm_kind"] = u.kind
				o["calm_clip"] = name
				o["calm_step"] = o.play.get_animation(name).length / float(facts[step]) if clip == "walk" and facts.has(step) else 0.0
			break
	o["fired"] = u.fire_tick


## Who neither fights nor casts, and walks or stands as in the last picture, needs no more than the pace of his feet: most of a crowd.
func _as_before(o: Dictionary, u: RefCounted, tick: int, clip: String) -> bool:
	if o.get("calm", "") != clip or o.calm_kind != u.kind or u.structure or not u.buffs.is_empty() or not u.channel.is_empty() or acts.now.has(u.id):
		return false
	if u.tgt != 0 and (o.get("heavy", true) or o.play.has_animation("close")) or tick - u.fire_tick < 60 and u.fire_tick > 0 or tick - u.cast_tick < 60 and u.cast_tick > 0 or tick - u.born < 60 or casts.has(u.id):
		return false
	if o.has("leap") or o.has("rises") or o.has("ringing") or u.lively or u.d.has("drill") or o.play.current_animation != o.calm_clip:
		return false
	if o.calm_step > 0.0:
		o.play.speed_scale = clampf(o.speed * o.calm_step, 0.2, 4.0)
	return true


## Which clip its last blow or shot is: who strikes on the ground and spits at flyers has an `attack_air` beside its `attack`.
## The weapon is written into `blow` by fx_hd.gd as it is fired.
func attack_clip(u: RefCounted) -> String:
	var clips: Dictionary = facts_of(u.d.art).get("clips", {})
	if by_id.get(u.id, {}).get("blow", {}).get("t", "") == "a" and clips.has(u.d.pre + "attack_air"):
		return u.d.pre + "attack_air"
	return u.d.pre + "attack" if clips.has(u.d.pre + "attack") else "attack"


## Ticks a blow is shown: one who stands still follows through.
func _lasts(u: RefCounted, clip: String) -> int:
	var f: Dictionary = facts_of(u.d.art).get("clips", {}).get(clip, {})
	return 12 if f.is_empty() or f.loop else maxi(12, int(float(f.seconds) * 20.0) - 2)


## A house with a `rise` is built in it: as far as it is, so far is the clip. True as long as it lasts.
func _building(o: Dictionary, u: RefCounted) -> bool:
	if not u.structure or u.built >= 1.0 or not o.play.has_animation("rise"):
		return false
	o.erase("rises")
	if o.play.current_animation != "rise":
		o.play.play("rise")
	o.play.speed_scale = 0.0
	o.play.seek(clampf(u.built, 0.0, 0.999) * o.play.get_animation("rise").length, true)
	return true


## A wall with a `ruin` shows how much of it is left: the clip stands at the share of its health that is lost.
func _ruined(o: Dictionary, u: RefCounted) -> bool:
	if not u.structure or u.hp > u.hp_max * 0.99 or not o.play.has_animation("ruin"):
		return false
	if o.play.current_animation != "ruin":
		o.play.play("ruin")
	o.play.speed_scale = 0.0
	o.play.seek((1.0 - u.hp / u.hp_max) * o.play.get_animation("ruin").length, true)
	return true


## Lets the Old Bell ring once; for a mission, as the sim has no word for it yet.
func ring(id: int) -> void:
	if by_id.has(id):
		by_id[id]["ringing"] = true


## Clips only some have, by what the unit does. True if one is playing.
func _special(o: Dictionary, u: RefCounted, tick: int) -> bool:
	var p: AnimationPlayer = o.play
	if u.buff("stun") and p.has_animation("stagger"): # what he was calling was broken off
		if p.assigned_animation != "stagger":
			p.speed_scale = 1.0
			p.play("stagger", 0.06)
		return true
	if o.has("leap") and p.has_animation("leap"):
		if p.current_animation != "leap":
			p.speed_scale = 1.0
			p.play("leap", 0.06)
		return true
	if o.has("rises"): # out of the ground, unless there is something to do
		if o.rises and not u.moving and tick - u.fire_tick >= 12:
			o["rises"] = false
			p.speed_scale = 1.0
			p.play("rise")
			risen.append([u.id, p.get_animation("rise").length])
		if p.current_animation == "rise" and p.is_playing() and not u.moving and tick - u.fire_tick >= 12:
			return true
		o.erase("rises")
	if o.has("ringing"):
		if p.current_animation != "ring":
			if o.ringing and p.has_animation("ring"):
				p.speed_scale = 1.0
				p.play("ring", 0.1)
			else:
				o.erase("ringing")
				return false
		o["ringing"] = false
		return true
	if p.has_animation("align") and tick - u.cast_tick < float(facts_of(u.d.art).clips.align.seconds) * 20.0:
		if p.current_animation != "align":
			p.speed_scale = 1.0
			p.play("align", 0.1)
			o["mood"] = "a_"
		return true
	var spell := _spell(u)
	if u.d.pre != "" and p.has_animation(u.d.pre + spell): # his other form does it in its own way
		spell = u.d.pre + spell
	if p.has_animation(spell) and spell != "cast":
		if _cast(o, u, tick, spell):
			return true
		return heals(u, tick) and _loop(p, "heal")
	if heals(u, tick):
		return _loop(p, "heal")
	if p.has_animation("cast"):
		var facts: Dictionary = facts_of(u.d.art).clips.cast
		if not u.channel.is_empty() and not Defs.ABILITIES[u.channel.a].has("to"): # the shot falls as the wait ends
			if p.current_animation != "cast":
				p.speed_scale = 1.0
				p.play("cast", 0.15, float(facts.hit) * 20.0 / maxf(1.0, u.channel.end - u.channel.from))
			return true
		if u.cast_tick > 0 and tick - u.cast_tick < float(facts.seconds) * 20.0 and (u.moving == false):
			if o.get("cast", -1) != u.cast_tick:
				o["cast"] = u.cast_tick
				if p.current_animation != "cast":
					p.speed_scale = 1.0
					p.play("cast", 0.1, 1.0)
			return p.current_animation == "cast" and p.is_playing()
	return false


## The clip of what it casts, or cast just now: one that bears the ability's name, else `cast`.
func _spell(u: RefCounted) -> String:
	return u.channel.a if not u.channel.is_empty() else casts.get(u.id, "cast")


func _layer(o: Dictionary) -> Layer:
	if o.get("layer") == null:
		o["layer"] = Layer.new()
		o.n.find_children("*", "Skeleton3D", true, false)[0].add_child(o.layer)
	return o.layer


func heals(u: RefCounted, tick: int) -> bool:
	return u.d.has("heal") and tick - u.cast_tick < 6 and u.cast_tick > int(cast_at.get(u.id, -1))


## An ability with a clip of its own. Who waits for it (channel) plays it so that `hit` falls as the wait ends, or round and round
## if it is a loop. Who casts at once plays it whole while he stands, and over his steps and shots if it has `upper`.
func _cast(o: Dictionary, u: RefCounted, tick: int, clip: String) -> bool:
	var p: AnimationPlayer = o.play
	var facts: Dictionary = facts_of(u.d.art).clips[clip]
	if not u.channel.is_empty():
		if facts.loop:
			return _loop(p, clip)
		if p.current_animation != clip and p.assigned_animation != clip or o.get("cast", -1) != u.channel.from:
			o["cast"] = u.channel.from
			p.speed_scale = 1.0
			p.play(clip, 0.12, float(facts.hit) * 20.0 / maxf(1.0, u.channel.end - u.channel.from))
		return true
	var since: int = cast_at.get(u.id, u.cast_tick) if u.d.has("heal") else u.cast_tick
	if since <= 0 or tick - since >= float(facts.seconds) * 20.0:
		return false
	var busy: bool = u.moving or u.fire_tick > since
	if o.get("cast", -1) != since:
		o["cast"] = since
		if facts.has("upper"):
			_layer(o).start(p.get_animation(clip), facts.upper)
		if not busy:
			var again := p.current_animation == clip
			if again:
				p.stop(true)
			p.speed_scale = 1.0
			var own: bool = u.d.pre != "" and clip.begins_with(u.d.pre) # starts in his pose; while two clips mix, roots drawn out long would shrink
			p.play(clip, 0.0 if again or own else 0.1)
	var beams: bool = facts_of(u.d.art).clips.get(attack_clip(u), {}).get("loop", false) # never rests, and has no blow of its own
	if u.fire_tick > since and not beams and o.get("layer") != null and o.layer.at > float(facts.hit) + 0.1:
		o.layer.stop() # his shot is not to come from a gun that points elsewhere
	return not busy and p.current_animation == clip and p.is_playing()


func _loop(p: AnimationPlayer, clip: String) -> bool:
	if not p.has_animation(clip):
		return false
	if p.current_animation != clip:
		p.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		p.speed_scale = 1.0
		p.play(clip, 0.12)
	return true


## Plants with a clip `grow` unfold while the field lets them in; its end is the moment they are ready.
func _growing(o: Dictionary, u: RefCounted, tick: int) -> bool:
	if not u.buff("egg") or not o.play.has_animation("grow"):
		return false
	if o.play.current_animation != "grow":
		var long: float = o.play.get_animation("grow").length
		var left := maxf(0.05, (u.buffs.egg.until - tick) / 20.0)
		o.play.speed_scale = 1.0
		o.play.play("grow", 0.0, minf(1.0, long / left)) # who takes longer grows slower
		o.play.seek(maxf(0.0, long - left))
	return true


## Between two forms: `set` forwards into the other one, backwards out of it.
func _turning(o: Dictionary, u: RefCounted) -> bool:
	if u.channel.is_empty() or not o.play.has_animation("set"):
		return false
	var to: String = Defs.ABILITIES[u.channel.a].get("to", "")
	if to == "" or Defs.UNITS[to].art != u.d.art:
		return false
	if o.play.current_animation != "set":
		var clip: Animation = o.play.get_animation("set")
		var pace := clip.length * 20.0 / maxf(1.0, u.channel.end - u.channel.from)
		clip.loop_mode = Animation.LOOP_NONE
		o.play.speed_scale = 1.0
		if Defs.UNITS[to].has("base"):
			o.play.play("set", 0.15, pace)
		else:
			o.play.play("set", 0.15, -pace, true)
	return true


## Loads what these kinds of unit look like, so that nobody's first coming stops the game.
## schemes: what some of them wear (view/schemes.gd).
static func warm(arts: Array, say := Callable(), schemes := {}) -> void:
	for i in arts.size():
		if say.is_valid() and i % 3 == 0:
			say.call("Units", float(i) / arts.size())
		if Hd.has(arts[i]):
			for j in 3:
				Hd.make(Hd.pick(arts[i], j), dye_of(Hd.pick(arts[i], j), 0), 1.0, schemes.get(arts[i], {})).free()
		else:
			_model(arts[i])


## What is known of a model: its height, how long a step is, which clips go round.
static func facts_of(art: String) -> Dictionary:
	if Hd.has(art):
		return Hd.facts[art]
	if _facts.is_empty():
		_facts = JSON.parse_string(FileAccess.get_file_as_string("res://art3d/units/index.json"))
	return _facts.get(art, {})


## One of its own to show, without an owner.
static func body(art: String, scheme := {}) -> Node3D:
	return Hd.make(art, dye_of(art, 0), 1.0, scheme) if Hd.has(art) else _model(art).duplicate()


static func _model(art: String) -> Node3D:
	if not _models.has(art):
		_models[art] = null
		var path := "res://art3d/units/%s.glb" % art
		if FileAccess.file_exists(path):
			var doc := GLTFDocument.new()
			var state := GLTFState.new()
			if doc.append_from_buffer(FileAccess.get_file_as_bytes(path), "", state) == OK:
				_models[art] = doc.generate_scene(state)
				Lod.under(_models[art])
	return _models[art]


static func dye_of(look: String, owner: int) -> Color:
	return Dyes.of(look, Dyes.owner(owner))


## The material called "team" takes the dye; the rest is toned to the map's light.
func _dress(node: Node, dye: Color) -> void:
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var was := m.mesh.surface_get_material(i)
			if was is BaseMaterial3D:
				var team: bool = was.resource_name.begins_with("team")
				var glows: bool = was.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED
				var key := "%d|%s|%.2f" % [was.get_instance_id(), dye.to_html() if team else "", tone]
				if not _paints.has(key):
					var mine: BaseMaterial3D = was.duplicate()
					var bright := 1.3 if glows else tone # above 1 it blooms
					mine.albedo_color = (dye if team else was.albedo_color) * Color(bright, bright, bright)
					mine.vertex_color_is_srgb = true
					if not glows:
						mine.roughness = 0.7
						mine.metallic_specular = 0.35
					_paints[key] = mine
				m.set_surface_override_material(i, _paints[key])


func _resource(u: RefCounted) -> Node3D:
	if dresser != null:
		return dresser.resource(u.d.resource == "ore", u.id, u.pos)
	var Props: GDScript = load("res://view/props3d.gd")
	var ore: bool = u.d.resource == "ore"
	var id := "%s%d" % [u.kind, u.id % 4]
	if not _made.has(id):
		_made[id] = Props.make("ore" if ore else "vent", u.id % 4)
	var m := MeshInstance3D.new()
	m.mesh = _made[id]
	m.material_override = _ore if ore else _vent
	m.position = Vector3(u.pos.x, ground.height_at(u.pos), u.pos.y)
	if ore:
		m.rotation.y = PI if u.id % 3 == 0 else 0.0
	else:
		m.rotation.y = u.id * 1.3
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = QuadMesh.new()
		mm.instance_count = 7
		for i in 7:
			mm.set_instance_transform(i, Transform3D(Basis(), Vector3(0, 0.7, 0)))
			mm.set_instance_custom_data(i, Color(i / 7.0 + u.id * 0.13, 0, 0))
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm
		g.material_override = _gas
		g.custom_aabb = AABB(Vector3(-2, 0, -2), Vector3(4, 5, 4))
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.add_child(g)
	return m
