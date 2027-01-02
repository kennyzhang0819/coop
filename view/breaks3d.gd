extends RefCounted
## What breaks in stages (`"stays": true` in its facts; the fortress of the last stand): whole above two thirds of its health, `crack`, `breach`,
## and its rubble stays where it died until something is built there. Mended it goes back. `open1`, `attack_2` are its clips as they are in that stage.

const PARTS := ["", "crack", "breach"]

var broken: Array = [] # [unit, stage] in this picture, for the dust (fx_hd.gd)
var _rubble := {} # where -> its node


static func stage(u: RefCounted) -> int:
	var k: float = u.hp / u.hp_max
	return 0 if k > 0.66 else (1 if k > 0.33 else 2)


## True while it says itself how it stands.
func play(o: Dictionary, u: RefCounted) -> bool:
	var p: AnimationPlayer = o.play
	var now := stage(u)
	p.speed_scale = 1.0
	if not o.has("stage"):
		o.erase("rises") # it has stood for long; who builds it sees `rise` by how far it is
		o["stage"] = now
		o["shot"] = u.fire_tick
		if now > 0:
			p.play(PARTS[now])
			p.seek(p.get_animation(PARTS[now]).length, true)
	elif now > o.stage:
		o.stage = now
		p.play(PARTS[now])
		broken.append([u, now])
	elif now < o.stage:
		p.play_backwards(PARTS[o.stage])
		o.stage = now
	if p.is_playing() and p.current_animation in PARTS:
		return true
	var as_it_is := "" if now == 0 else str(now)
	var wide: bool = "open" in u and u.open
	if p.has_animation("open") and wide != o.get("open", false):
		o["open"] = wide
		if wide:
			p.play("open" + as_it_is)
		else:
			p.play_backwards("open" + as_it_is)
	if o.get("open", false) or p.is_playing() and p.current_animation.begins_with("open"):
		return true
	var part := "" if now == 0 else "_%d" % now # `attack2` is the other blow of who has two
	if u.fire_tick != o.shot and p.has_animation("attack" + part):
		o.shot = u.fire_tick
		p.stop(true)
		p.play("attack" + part)
	if p.is_playing() and p.current_animation.begins_with("attack"):
		return true
	if now > 0 and not p.is_playing() and p.assigned_animation != PARTS[now] and not p.assigned_animation.ends_with(as_it_is):
		p.play(PARTS[now])
		p.seek(p.get_animation(PARTS[now]).length, true)
	return now > 0


func fell(n: Node3D) -> void:
	var at := Vector2i(roundi(n.position.x * 2.0), roundi(n.position.z * 2.0))
	clear(n.position)
	_rubble[at] = n


## Something stands there again.
func clear(p: Vector3) -> void:
	var at := Vector2i(roundi(p.x * 2.0), roundi(p.z * 2.0))
	if _rubble.has(at):
		if is_instance_valid(_rubble[at]):
			_rubble[at].queue_free()
		_rubble.erase(at)
