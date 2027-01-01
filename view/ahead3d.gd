extends RefCounted
## The sim does the damage the moment a weapon is ready; a heavy blow needs longer than that to fall. So it is begun before, by what is left
## of the cooldown, and the clip's `hit` falls with the damage. Only the first blow after a walk comes as it always did: first the damage, then the clip.

const HEAVY := 0.3 # seconds: what strikes sooner needs no head start


## True while a blow begun ahead has the body. o.ahead: {clip, was: the last shot before it, done}
static func play(o: Dictionary, u: RefCounted, world: RefCounted, clips: Dictionary, walks: bool) -> bool:
	if not o.has("heavy"):
		o["heavy"] = u.d.pre == "" and ["attack", "attack_air"].any(func(c: String) -> bool: return clips.has(c) and not clips[c].loop and float(clips[c].get("hit", 0.0)) > HEAVY)
	if not o.heavy:
		return false
	var p: AnimationPlayer = o.play
	var a: Dictionary = o.get("ahead", {})
	if not a.is_empty():
		if not a.done and u.fire_tick != a.was:
			a.done = true
			o["fired"] = u.fire_tick
		var on: bool = p.is_playing() and p.current_animation == a.clip and (not walks or a.done and world.tick - u.fire_tick < 4)
		if not a.done and (_due(u, world) == INF or p.current_animation_position > float(clips[a.clip].hit) + 0.2):
			on = false # the foe is gone
		if not on:
			o.erase("ahead")
	if walks:
		return o.has("ahead")
	if o.has("ahead") and not o.ahead.done:
		return true
	var left := _due(u, world)
	if left < 0.04 or left == INF:
		return o.has("ahead")
	var t: RefCounted = world.unit(u.tgt)
	var clip := "attack_air" if (t.air or t.lifted) and clips.has("attack_air") else "attack"
	var hit := float(clips[clip].get("hit", 0.0))
	if left > hit or hit <= HEAVY or clips[clip].loop:
		return o.has("ahead")
	o["ahead"] = {"clip": clip, "was": u.fire_tick, "done": false}
	p.get_animation(clip).loop_mode = Animation.LOOP_NONE
	var again: bool = p.current_animation == clip
	if again:
		p.stop(true)
	p.play(clip, 0.0 if again else 0.12)
	p.speed_scale = maxf(0.1, u.m_attack)
	p.seek(hit - left)
	return true


## Seconds the clip still has until its blow is to fall, or INF if nobody waits for one.
static func _due(u: RefCounted, world: RefCounted) -> float:
	var t: RefCounted = world.unit(u.tgt) if u.tgt != 0 else null
	if t == null or t.hp <= 0.0 or u.disarmed or u.stunned or not world.may_attack(u, t):
		return INF
	var wi: int = world.weapon_for(u, t)
	var left: float = u.cds[wi] - 0.05 * u.m_attack * (world.tick - u.last) if wi >= 0 else 0.0 # it is counted down only when he thinks
	return maxf(0.0, left) if wi >= 0 and world._within(u, t, u.d.w[wi], u.reach[wi]) else INF


## How long what comes of the blow has to wait, or -1 if it was not begun ahead.
static func wait(o: Dictionary, clips: Dictionary) -> float:
	if not o.has("ahead") or o.get("play") == null or o.play.current_animation != o.ahead.clip:
		return -1.0
	return maxf(0.0, float(clips[o.ahead.clip].hit) - o.play.current_animation_position)
