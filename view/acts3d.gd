extends RefCounted
## What a foe with a name does (event `act`, sim/missions/bosses.gd) as a clip of its own: `act0`, `act1` by its number. The clip's `hit` falls
## when the blow falls, however long the wait. If it says when it `throws`, what it throws (stones, or
## `what`: "rot", "skull") flies from there to the circles on the ground.

const Hd := preload("res://view/hd.gd")
const AFTER := 7 # ticks after the blow in which he still stands

var now := {} # unit -> {i, tick, to, wait}


func begin(e: Dictionary, tick: int) -> void:
	now[e.u] = {"i": e.i, "tick": tick, "to": e.to, "wait": maxf(0.05, e.wait), "begun": false}


## True while the clip has him.
func play(o: Dictionary, u: RefCounted, tick: int) -> bool:
	var a: Variant = now.get(u.id)
	if a == null:
		return false
	var clip := "act%d" % int(a.i)
	var facts: Dictionary = Hd.facts.get(u.d.art, {}).get("clips", {}).get(clip, {})
	var gone := (tick - int(a.tick)) / 20.0
	if facts.is_empty() or gone > a.wait + float(facts.seconds) - float(facts.hit) or (gone > a.wait + AFTER / 20.0 and (u.moving or u.fire_tick > int(a.tick))):
		now.erase(u.id)
		return false
	if not a.begun:
		a.begun = true
		o.play.get_animation(clip).loop_mode = Animation.LOOP_NONE
		if o.play.current_animation == clip:
			o.play.stop(true)
		o.play.play(clip, 0.12)
	o.play.speed_scale = float(facts.hit) / a.wait if gone < a.wait else 1.0
	return true


## The stones on their way, high over the land, one to each circle.
func show_all(fx: Node3D) -> void:
	for id: int in now:
		var a: Dictionary = now[id]
		var u: RefCounted = fx.world.unit(id)
		if u == null or not fx.sees(u.pos):
			continue
		var facts: Dictionary = Hd.facts.get(u.d.art, {}).get("clips", {}).get("act%d" % int(a.i), {})
		if not facts.has("throws"):
			continue
		var leaves: float = float(facts.throws) * a.wait / float(facts.hit)
		var k: float = ((fx.world.tick + fx.units.part_of - int(a.tick)) / 20.0 - leaves) / (a.wait - leaves)
		if k < 0.0 or k > 1.0:
			continue
		if not a.has("from"):
			a["from"] = fx.units.place_of(id, "rock0", fx.body_of(u))
		var rot: bool = facts.get("what", "") == "rot"
		var skull: bool = facts.get("what", "") == "skull"
		var n := 0
		for z: Dictionary in fx.world.zones:
			if z.k != "doom" or int(z.src) != id:
				continue
			var to: Vector3 = fx.land_at(z.pos, 0.2)
			var at: Vector3 = a.from.lerp(to, k) + Vector3.UP * 4.0 * k * (1.0 - k) * (2.2 + 0.9 * n)
			fx.spells.body("skull" if skull else "rock", fx.spells.BILE if rot else (fx.spells.BONE if skull else fx.spells.EARTH), at, Basis(Vector3(0.4, 0.3, 0.8 - 0.3 * n).normalized(), (5.0 + n) * k * 2.0).scaled(Vector3.ONE * (1.25 - 0.15 * n)), 0.0, 0.0)
			if fx.luck() < 0.5:
				fx.puff(fx.Looks.SMOKE, at, fx.spread(0.3, 0.2), 0.22, 0.5, 0.5, Color(0.56, 0.66, 0.26, 0.5) if rot else Color(0.62, 0.50, 0.40, 0.45), 0.0, 1.2)
			n += 1
