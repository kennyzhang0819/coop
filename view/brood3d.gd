extends Node3D
## Models that are no units of the sim: the egg a beast changes in, the larvae round a den, the pod somebody drops in.

const Units := preload("res://view/units3d.gd")
const ROW := 7 # larvae in a row; the rest lie behind them
const PODS := 16
const OPEN := 1.4 # seconds a pod stands open

var fx: Node3D
var eggs := {} # who is in it -> {n, play, out}
var dens := {} # den -> [{n, play, at, to, turn}]
var pods: Array = [] # {n, play, born, from, to, life, down}


func _init(f: Node3D) -> void:
	fx = f


func _make(art: String, owner: int, shade := true) -> Dictionary:
	var fine: bool = Units.Hd.has(art)
	var dye := Units.dye_of(art, owner)
	var m: Node3D = Units.Hd.make(art, dye, fx.units.tone) if fine else Units._model(art)
	if m == null:
		return {}
	var n: Node3D = m if fine else m.duplicate()
	if not fine:
		fx.units._dress(n, dye)
	var play: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
	play.deterministic = true
	if not shade:
		for i: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	return {"n": n, "play": play}


static func _go(play: AnimationPlayer, clip: String, loop: bool, pace := 1.0) -> void:
	if play.current_animation != clip and play.assigned_animation != clip:
		play.get_animation(clip).loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
		play.play(clip, 0.15, pace)


## The egg of `u`, which opens as its time runs out.
func egg(u: RefCounted, at: Vector3, size: float, left: float) -> bool:
	if not eggs.has(u.id):
		var o := _make("hive_egg", u.owner)
		if o.is_empty():
			return false
		eggs[u.id] = o
	var e: Dictionary = eggs[u.id]
	e["seen"] = true
	e.n.position = at
	e.n.scale = Vector3.ONE * size
	_go(e.play, "hatch" if left < 0.9 else "idle", left >= 0.9)
	return true


## A pod on its way down, or false if there are too many.
func pod(owner: int, from: Vector3, to: Vector3, life: float) -> bool:
	if pods.size() >= PODS:
		return false
	var o := _make("pod", owner)
	if o.is_empty():
		return false
	o.merge({"born": fx.now, "from": from, "to": to, "life": life, "down": false})
	o.n.position = from
	pods.append(o)
	return true


func show_all(w: RefCounted, delta: float) -> void:
	for id: int in eggs.keys():
		if eggs[id].get("seen", false):
			eggs[id].seen = false
		else:
			eggs[id].n.queue_free()
			eggs.erase(id)
	for i in range(pods.size() - 1, -1, -1):
		var p: Dictionary = pods[i]
		var k: float = (fx.now - p.born) / p.life
		if k < 1.0:
			p.n.position = p.from.lerp(p.to, k * k * 0.35 + k * 0.65)
			fx.streak_now(fx.Looks.SHELL, p.n.position + (p.from - p.to).normalized() * 7.0, p.n.position + Vector3(0, 0.4, 0), 0.42, fx.Looks.tone("fire"))
			continue
		if not p.down:
			p.down = true
			p.n.position = p.to
			_go(p.play, "open", false)
		var after: float = fx.now - p.born - p.life - OPEN
		if after > 0.0:
			p.n.position.y = p.to.y - after * 2.5
		if after > 0.7:
			p.n.queue_free()
			pods.remove_at(i)
	_larvae(w, delta)


func _larvae(w: RefCounted, delta: float) -> void:
	var here := {}
	for u: RefCounted in fx.states.dens:
		if not fx.units.by_id.has(u.id) or u.hp <= 0.0 or not fx.sees(u.pos):
			continue
		here[u.id] = true
		if not dens.has(u.id):
			dens[u.id] = []
		var them: Array = dens[u.id]
		while them.size() < u.larvae:
			var o := _make("maggot", u.owner, false)
			if o.is_empty():
				return
			var slot := them.size()
			o["at"] = _place(u, slot, fx.luck())
			o["to"] = o.at
			o["turn"] = fx.luck() * TAU
			them.append(o)
		while them.size() > u.larvae:
			them.pop_back().n.queue_free()
		for i in them.size():
			var o: Dictionary = them[i]
			var way: Vector2 = o.to - o.at
			if way.length() < 0.05:
				_go(o.play, "idle", true)
				if fx.luck() < delta * 0.25:
					o.to = _place(u, i, fx.luck())
			else:
				_go(o.play, "walk", true, 1.6)
				o.at += way.limit_length(0.32 * delta)
				o.turn = lerp_angle(o.turn, way.angle(), 1.0 - exp(-4.0 * delta))
			o.n.position = fx.land_at(o.at, 0.05)
			o.n.rotation.y = -o.turn
	for id: int in dens.keys():
		if not here.has(id):
			for o: Dictionary in dens[id]:
				o.n.queue_free()
			dens.erase(id)


## In front of the den, where the camera sees them.
static func _place(u: RefCounted, i: int, luck: float) -> Vector2:
	var a := PI / 2.0 + (i % ROW - (ROW - 1) / 2.0) * 0.32 + (luck - 0.5) * 0.2
	return u.pos + Vector2.from_angle(a) * (u.r + 0.7 + i / ROW * 0.75 + 0.35 * fposmod(luck * 7.0, 1.0))
