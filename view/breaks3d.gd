extends RefCounted
## What breaks in stages (`"stays": true` in its facts; the fortress of the last stand): whole above two thirds of its health, `crack`, `breach`,
## and its rubble stays where it died until something is built there. Mended it goes back. `open1`, `attack_2` are its clips as they are in that stage.

const Hd := preload("res://view/hd.gd")
const Spells := preload("res://view/fx_spells.gd")
const PALLS := 8 # at a time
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
		o["tall"] = Hd.facts[u.d.art].height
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
	if o.has("ringing") and p.has_animation("ring"):
		if o.ringing:
			p.play("ring" + as_it_is)
			o["ringing"] = false
		if p.is_playing() and p.current_animation.begins_with("ring"):
			return true
		o.erase("ringing")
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


## What stands between the camera and a hero of ours has a hole round him.
func let_see(all: Dictionary, world: RefCounted, delta: float) -> void:
	var heroes: Array = world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.d.has("hero") and u.hp > 0.0 and u.up <= 0.0)
	for id: int in all:
		var o: Dictionary = all[id]
		if not o.has("stage"):
			continue
		var p: Vector3 = o.n.position
		var box: Rect2i = world.plot(o.kind, Vector2(p.x, p.z))
		var long: float = 0.62 * o.tall # how far behind it the camera does not see the ground
		var to := 0.0
		for u: RefCounted in heroes:
			if u.pos.x > box.position.x - 3.0 and u.pos.x < box.end.x + 3.0 and u.pos.y < box.end.y and u.pos.y > box.position.y - long - 2.0:
				to = 0.9
				o["hid"] = _where(all, u)
		var was: float = o.get("thin", 0.0)
		if was == 0.0 and to == 0.0:
			continue
		o["thin"] = move_toward(was, to, delta * 4.0)
		for m: MeshInstance3D in o.meshes:
			m.set_instance_shader_parameter("hole", Vector4(o.hid.x, o.hid.y, o.hid.z, o.thin))


func _where(all: Dictionary, u: RefCounted) -> Vector3:
	return (all[u.id].n.position if all.has(u.id) else Vector3(u.pos.x, 0.0, u.pos.y)) + Vector3(0, 0.9, 0)


## A tall dark pall over every piece that is about to break: one decides by it, two screens away, where to run.
func pall(fx: Node3D, all: Dictionary, delta: float) -> void:
	var bad: Array = all.values().filter(func(o: Dictionary) -> bool: return o.get("stage", 0) == 2 and not o.gone and is_instance_valid(o.n))
	var eye := Vector3(fx.cam.target.x, 0.0, fx.cam.target.y)
	bad.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.n.position.distance_squared_to(eye) < b.n.position.distance_squared_to(eye))
	for o: Dictionary in bad.slice(0, PALLS):
		if fx.luck() > delta * 3.2 * fx.plain:
			continue
		var big := clampf(o.tall * 0.28, 0.8, 1.5)
		var at: Vector3 = o.n.position + Vector3(0, minf(o.tall * 0.6, 4.0), 0) + fx.spread(0.5, 0.2)
		fx.spells.film(Spells.PUFF, Spells.SMOKE, at, 0.55 * big, 2.1 * big, 4.6, 0.0, Vector3(0.9, 3.1, -0.3) + fx.spread(0.25, 0.2), Spells.FACE, 0.0, 0.3, 0.0, Spells.SMOKE, Color(0.62, 0.56, 0.55, 0.88))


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
