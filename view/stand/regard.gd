extends RefCounted
## The Regard's body on the field (art `regard`, tools/models_painted/regard.py): its skills are clips of eye, lids and crown laid over whatever
## it is doing, for it goes on floating meanwhile; the Whole Attention lasts as long as its light; the light it throws on the ground before it.
## units3d.gd asks play() before its own clips; view/hunt/it.gd, heard() writes what it is told into did, since and begun.

const ART := "regard"
const CLIPS := {"q": "beam", "w": "blink", "e": "stare"}
const LIGHT := Color("7ffff0")

var lamp := OmniLight3D.new()
var bones: Skeleton3D
var did := "" # the skill it is at, since when, and whether the clip has begun
var since := -999
var begun := true
var heat := 1.0


static func on(o: Dictionary) -> void:
	if o.art != ART or not o.fine or o.play == null:
		return
	var me := new()
	o["it"] = me
	me.bones = o.n.find_children("*", "Skeleton3D", true, false)[0]
	var hold := BoneAttachment3D.new()
	hold.bone_name = "tip"
	me.bones.add_child(hold)
	hold.add_child(me.lamp)
	me.lamp.position = me.bones.get_bone_global_rest(me.bones.find_bone("tip")).basis.inverse() * Vector3(1.0, -0.5, 0.0) # before it, or it lights its own lids
	me.lamp.light_color = LIGHT
	me.lamp.omni_range = 3.4
	me.lamp.shadow_enabled = false


## True while one of its own clips has the body.
func play(o: Dictionary, u: RefCounted, tick: int, _walks: bool, world: RefCounted, delta: float) -> bool:
	if not begun:
		begun = true
		if o.get("layer") == null:
			o["layer"] = preload("res://view/layer3d.gd").new()
			bones.add_child(o.layer)
		o.layer.start(o.play.get_animation(CLIPS[did]), "all")
	if did != "" and tick - since > 14:
		did = ""
	var all: bool = not u.mirage and world.zones.any(func(z: Dictionary) -> bool: return z.k == "great_light")
	heat = lerpf(heat, 3.4 if all else 2.6 if did != "" else 1.0, 1.0 - exp(-10.0 * delta))
	lamp.light_energy = heat * (0.9 + 0.06 * sin(Time.get_ticks_msec() * 0.005))
	if all:
		var p: AnimationPlayer = o.play
		if p.current_animation != "attention":
			p.get_animation("attention").loop_mode = Animation.LOOP_LINEAR
			p.play("attention", 0.2)
		p.speed_scale = 1.0
	return all
