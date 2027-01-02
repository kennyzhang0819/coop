extends RefCounted
## The heroes' skills on their bodies: which clip each is, from the event `skill` (docs/heroes.md). Who stands does it with all of him,
## who walks with what hangs from `upper` in the clip's facts, and his legs go on. Made for Underneath; another hero is a row in BODIES.
## units3d.gd asks play() before its own clips.

const Hd := preload("res://view/hd.gd")
## lamp: bone, colour, how far, how bright: what lies on the ground about him.
const BODIES := {
	"underneath": {"clips": {"q": "cast_cap", "w": "take_root", "e": "cap_ring", "r": "fruiting"}, "lamp": ["body", Color("a8e815"), 4.2, 1.5]},
}

var body: Dictionary
var lamp: OmniLight3D
var last := {} # the event it heard last: it may come twice, at once and with its tick
var did := "" # the clip he is at, since which tick, and whether it is laid over his walk
var since := -999
var fresh := false
var over := false


static func on(o: Dictionary) -> void:
	if not BODIES.has(o.art) or not o.fine or o.play == null:
		return
	var me := new()
	o["it"] = me
	me.body = BODIES[o.art]
	var l: Array = me.body.get("lamp", [])
	if l.is_empty():
		return
	var hold := BoneAttachment3D.new()
	hold.bone_name = l[0]
	o.n.find_children("*", "Skeleton3D", true, false)[0].add_child(hold)
	me.lamp = OmniLight3D.new()
	me.lamp.light_color = l[1]
	me.lamp.omni_range = l[2]
	me.lamp.light_energy = l[3]
	me.lamp.shadow_enabled = false
	me.lamp.position = Vector3(0, 0.5, 0)
	hold.add_child(me.lamp)


## After each tick.
static func heard(units: Node3D, world: RefCounted) -> void:
	for e: Dictionary in world.events:
		if e.e != "skill" or not units.by_id.has(e.get("u", 0)):
			continue
		var o: Dictionary = units.by_id[e.u]
		if not BODIES.has(o.art) or not o.has("it") or not o.it.body.clips.has(e.k) or is_same(o.it.last, e):
			continue
		o.it.last = e
		o.it.did = o.it.body.clips[e.k]
		o.it.since = world.tick
		o.it.fresh = true


## True while a skill has the whole body.
func play(o: Dictionary, u: RefCounted, tick: int, walks: bool, _world: RefCounted, delta: float) -> bool:
	if lamp != null:
		var full: float = body.lamp[3]
		lamp.light_energy = lerpf(lamp.light_energy, full * (2.4 if did != "" else 1.0 + 0.12 * sin(tick * 0.16 + u.id)), 1.0 - exp(-8.0 * delta))
	if did == "":
		return false
	var p: AnimationPlayer = o.play
	var facts: Dictionary = Hd.facts[o.art].clips[did]
	var gone := (tick - since) / 20.0
	if gone > float(facts.seconds) or (not over and not fresh and walks):
		did = ""
		return false
	if fresh:
		fresh = false
		over = walks
		if over:
			if o.get("layer") == null:
				o["layer"] = preload("res://view/layer3d.gd").new()
				o.n.find_children("*", "Skeleton3D", true, false)[0].add_child(o.layer)
			o.layer.start(p.get_animation(did), facts.upper)
		else:
			p.stop(true)
			p.speed_scale = 1.0
			p.play(did, 0.0)
	return not over
