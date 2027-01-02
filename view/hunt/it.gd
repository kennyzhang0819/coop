extends RefCounted
## The Hunger's body on the field (art `hunger_it`, tools/models_painted/hunger_it.py): which clip its skills are, its run, the light in its
## throat, the horns that come with its levels, and who is swallowed going in. units3d.gd asks play() before its own clips.

const ART := "hunger_it"
const CLIPS := {"q": "leap", "w": "spew", "e": "swallow"}
const FAST := 3.0 # cells a second for its size: from here on it runs
const CROWNS := {"crownB": 5, "crownC": 10} # at which level they are out
const SOON := 0.05 # seconds from the command to the blow, where there is no wait for it
const LIFT := 2.6 # cells it flies high, where the effects do not lift it themselves
const FEET := [[0.02, ["footA.L", "footC.L", "footB.R"]], [0.52, ["footA.R", "footC.R", "footB.L"]]] # when in a round of its run which feet come down
const S := preload("res://view/fx_spells.gd")
const EMBER := Color("ff8a5c")


## The crowns that are not yet grown, kept small after every clip.
class Crowns extends SkeletonModifier3D:
	var size := {} # bone -> how large

	func _process_modification_with_delta(_d: float) -> void:
		var s := get_skeleton()
		for b: int in size:
			s.set_bone_pose_scale(b, Vector3.ONE * maxf(0.001, size[b]))


var crowns := Crowns.new()
var lamp := OmniLight3D.new()
var bones: Skeleton3D
var did := "" # the skill it is at, since when, and whether the clip has begun
var since := -999
var begun := true
var level := -1
var heat := 1.0
var soon := SOON
var opens := -1 # until this tick it opens for the Famine
var flight := 0.45
var sky := {} # whom the effects fly
var stepped := 0.0 # where in its round it was
var bitten := -1


static func on(o: Dictionary) -> void:
	if o.art != ART or not o.fine or o.play == null:
		return
	var me := new()
	o["it"] = me
	me.bones = o.n.find_children("*", "Skeleton3D", true, false)[0]
	me.bones.add_child(me.crowns)
	var hold := BoneAttachment3D.new()
	hold.bone_name = "tip"
	me.bones.add_child(hold)
	hold.add_child(me.lamp)
	me.lamp.position = me.bones.get_bone_global_rest(me.bones.find_bone("tip")).basis.inverse() * Vector3(0.5, 0.1, 0.0)
	me.lamp.light_color = EMBER
	me.lamp.omni_range = 3.0
	me.lamp.shadow_enabled = false


## Told of each tick's events.
static func heard(fx: Node3D, world: RefCounted) -> void:
	var units: Node3D = fx.units
	for e: Dictionary in world.events:
		if not e.e in ["skill", "gulp"] or not units.by_id.has(e.get("u", 0)):
			continue
		var o: Dictionary = units.by_id[e.u]
		if not o.has("it") or not "begun" in o.it: # skills.gd hears for itself
			continue
		if e.e == "gulp":
			_eat(units, world, o, e.pos)
		elif e.k == "r":
			if not "opens" in o.it:
				continue
			o.it.opens = world.tick + int(float(e.get("wait", 0.0)) * 20.0) + 2
		elif CLIPS.has(e.k):
			o.it.did = e.k
			o.it.since = world.tick
			o.it.begun = false
			if "soon" in o.it:
				o.it.soon = maxf(SOON, float(e.get("wait", 0.0)))
	for id: int in units.by_id:
		if units.by_id[id].has("it") and "sky" in units.by_id[id].it:
			units.by_id[id].it.sky = fx.spells.flying
			units.by_id[id].it._tread(fx, units.by_id[id])


## Dust where a foot comes down, more under a large one.
func _tread(fx: Node3D, o: Dictionary) -> void:
	var p: AnimationPlayer = o.play
	if not p.current_animation in ["run", "walk"] or not o.n.visible:
		return
	var now := p.current_animation_position / p.current_animation_length
	for f: Array in FEET:
		if fposmod(now - f[0], 1.0) < fposmod(now - stepped, 1.0):
			for name: String in f[1]:
				var at: Vector3 = (bones.global_transform * bones.get_bone_global_pose(bones.find_bone(name))).origin
				var g: Vector3 = fx.land_at(Vector2(at.x, at.z))
				var big: float = o.n.scale.x
				fx.spells.film(S.DIRT, S.DUST, g, 0.16 * big, 0.50 * big, 0.34, 0.0, Vector3.ZERO, S.FACE, 0.0, 2.0, 0.0, S.SMOKE, fx.spells.dust_tint(g))
	stepped = now


## True while one of its own clips has the body.
func play(o: Dictionary, u: RefCounted, tick: int, walks: bool, world: RefCounted, delta: float) -> bool:
	_grown(o, u, world, delta)
	var p: AnimationPlayer = o.play
	var famine: bool = u.buffs.has("famine") or tick < opens
	_burn(u, famine, delta)
	if u.buffs.has("leap") and not sky.has(u.id):
		var l: Dictionary = u.buffs.leap
		var k: float = clampf((tick + o.n.get_parent().part_of - int(l.v.since)) / maxf(1.0, int(l.until) - int(l.v.since)), 0.0, 1.0)
		o.n.position.y += LIFT * 4.0 * k * (1.0 - k)
	var facts: Dictionary = preload("res://view/hd.gd").facts[ART].clips
	if did != "":
		var clip: String = CLIPS[did]
		var f: Dictionary = facts[clip]
		var gone: float = (tick + o.n.get_parent().part_of - since) / 20.0
		var falls: float = _flight(u) if did == "q" else soon
		var at: float = gone / falls * float(f.hit) if gone < falls else float(f.hit) + gone - falls # the blow of the clip falls with the sim's
		var air: bool = did == "q" and gone < falls + 0.12
		if at > float(f.seconds) or walks and not air and did == "q" or u.fire_tick > since and gone > falls + 0.5:
			did = ""
		elif walks and did != "q": # its head does it while the legs go on
			if not begun:
				_over(o, clip, at)
			begun = true
			o.layer.at = at
		else:
			if p.current_animation != clip or not begun:
				if begun and p.assigned_animation == clip:
					return true
				p.stop(true)
				p.play(clip, 0.0 if did == "q" else 0.05)
				p.speed_scale = 0.0 # seek() moves it
			p.seek(minf(at, float(f.seconds) - 0.001))
			begun = true
			return true
	var way: Dictionary = world.mission.get("way_home") if world.mission != null and world.mission.get("way_home") != null else {}
	if not way.is_empty() and world.players[u.owner].hero == u.id:
		return _loop(p, "digs", 1.0)
	if famine and tick - u.fire_tick > 9:
		if not walks:
			return _loop(p, "famine", 1.0)
		var l := _layer(o)
		if l.clip == null or l.at > l.clip.length - 0.2:
			l.start(p.get_animation("famine"), "neck")
	var pace: float = o.get("speed", 0.0) / o.n.scale.x # a larger one takes longer steps
	if walks:
		if u.fire_tick != bitten and tick - u.fire_tick < 4 and did == "" and not famine: # it bites on without standing still
			bitten = u.fire_tick
			_over(o, "attack", float(facts.attack.hit) - 0.10)
		var run: bool = pace > FAST * (0.85 if p.current_animation == "run" else 1.0)
		var step: float = facts.run.stride if run else preload("res://view/hd.gd").facts[ART].stride
		var clip := "run" if run else "walk"
		return _loop(p, clip, clampf(pace / step * p.get_animation(clip).length, 0.3, 2.5))
	return false


## Seconds it is in the air.
func _flight(u: RefCounted) -> float:
	if u.buffs.has("leap"):
		flight = (int(u.buffs.leap.until) - int(u.buffs.leap.v.since)) / 20.0
	return flight


func _loop(p: AnimationPlayer, clip: String, pace: float) -> bool:
	if p.current_animation != clip:
		p.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		p.play(clip, 0.10)
	p.speed_scale = pace
	return true


## Head and neck do this while the legs go on.
func _over(o: Dictionary, clip: String, from: float) -> void:
	var l := _layer(o)
	l.start(o.play.get_animation(clip), "neck")
	l.at = from


func _layer(o: Dictionary) -> SkeletonModifier3D:
	if o.get("layer") == null:
		o["layer"] = preload("res://view/layer3d.gd").new()
		bones.add_child(o.layer)
	return o.layer


## A new crown pushes out while one looks.
func _grown(o: Dictionary, u: RefCounted, world: RefCounted, delta: float) -> void:
	var now: int = world.players[u.owner].hero_level
	for name: String in CROWNS:
		var b := bones.find_bone(name)
		var to := 1.0 if now >= CROWNS[name] else 0.0
		crowns.size[b] = to if level < 0 else move_toward(crowns.size[b], to, delta * 0.7)
	if level > 0 and now > level:
		heat = 4.0
		if did == "" and not u.buffs.has("leap"):
			_over(o, "grow", 0.0)
	level = now


func _burn(u: RefCounted, famine: bool, delta: float) -> void:
	var to := 2.6 if famine else 2.2 if did != "" else 1.0
	heat = lerpf(heat, to, 1.0 - exp(-9.0 * delta))
	lamp.light_energy = heat * (0.75 + 0.10 * sin(Time.get_ticks_msec() * 0.011 + u.id))


## Who is swallowed whole does not die where he stood: his body goes in between the horns.
static func _eat(units: Node3D, world: RefCounted, o: Dictionary, pos: Vector2) -> void:
	var who := 0
	for id: int in units.by_id:
		var q: Dictionary = units.by_id[id]
		var t: RefCounted = world.unit(id)
		if (t == null or t.hp <= 0.0) and not q.gone and Vector2(q.n.position.x, q.n.position.z).distance_to(pos) < 0.8 and q.get("it") == null:
			who = id
	if who == 0:
		return
	var n: Node3D = units.by_id[who].n
	units.by_id.erase(who)
	var from: Vector3 = n.position
	var size: Vector3 = n.scale
	var turn: Vector3 = n.rotation
	var it: Dictionary = o
	var t := n.create_tween()
	t.tween_method(func(k: float) -> void:
		if not is_instance_valid(it.n):
			return
		var s: Skeleton3D = it.it.bones
		var mouth: Vector3 = (s.global_transform * s.get_bone_global_pose(s.find_bone("gorge"))).origin
		n.position = from.lerp(mouth, k * k) + Vector3.UP * 1.1 * k * (1.0 - k)
		n.rotation = turn + Vector3(3.0 * k, 0, 2.0 * k)
		n.scale = size * (1.0 - 0.75 * k * k), 0.0, 1.0, 0.24)
	t.tween_callback(n.queue_free)
