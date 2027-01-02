extends SceneTree
## godot --headless --path . -s tests/clips_check.gd
## Every kind with a model plays the clip its state asks for, and its bones go back to rest after each.

const Defs := preload("res://sim/defs.gd")
const Units := preload("res://view/units3d.gd")
const Bars := preload("res://view/bars3d.gd")
const MID := Vector2(62, 58)
var bad := 0
var board: Node
var w: RefCounted


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	load("res://view/units3d.gd").thrifty = false # these look at units wherever the camera is
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("bell")
	w = board.world
	for i in 40: # so that nothing seems to have fired just now
		w.step()
	bones()
	states()
	others()
	alt()
	board.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func pose(s: Skeleton3D) -> Array:
	return range(s.get_bone_count()).map(func(i: int) -> Transform3D: return s.get_bone_pose(i))


## Whatever a unit may look like.
func arts() -> Array:
	var out := {}
	for k: String in Defs.UNITS:
		if not Defs.UNITS[k].has("resource"):
			out[Defs.UNITS[k].art] = true
	return out.keys()


## Idle after any other clip is the same as idle from the start.
func bones() -> void:
	var off: Array = []
	var n := 0
	for art: String in arts():
		var clips: Dictionary = Units.facts_of(art).clips
		var kind := art
		for k: String in Defs.UNITS:
			if Defs.UNITS[k].art == art:
				kind = k
				break
		if not Defs.UNITS.has(kind):
			continue
		var u: RefCounted = w.spawn(kind, 0, MID)
		show()
		var o: Dictionary = board.units.by_id[u.id]
		var s: Skeleton3D = o.n.find_children("*", "Skeleton3D", true, false)[0]
		var p: AnimationPlayer = o.play
		p.speed_scale = 1.0
		p.stop()
		p.play("idle", 0.0)
		p.seek(0.3, true)
		var rest := pose(s)
		for c: String in clips:
			if c == "idle":
				continue
			p.play(c, 0.0)
			p.seek(float(clips[c].seconds) * 0.4, true)
			p.play("idle", 0.0)
			p.seek(0.3, true)
			var now := pose(s)
			n += 1
			for i in rest.size():
				if not rest[i].is_equal_approx(now[i]) and (rest[i].origin.distance_to(now[i].origin) > 0.003 or rest[i].basis.x.distance_to(now[i].basis.x) > 0.01):
					off.append("%s after %s: %s" % [art, c, s.get_bone_name(i)])
					break
		out(u)
	ok(off.is_empty() and n > 150, "bones are back at rest after each of %d clips %s" % [n, off.slice(0, 6)])


func show() -> void:
	board.units.show_all(w, 1.0, true, 0.05)


func out(u: RefCounted) -> void:
	w.gone(u)
	w.units.erase(u)
	w.by_id.erase(u.id)
	board.units._drop(u.id)


func plays(u: RefCounted) -> String:
	show()
	return board.units.by_id[u.id].play.current_animation


func calm(u: RefCounted) -> void:
	u.moving = false
	u.fire_tick = -999
	u.cast_tick = -999
	u.born = -999
	u.orders.clear()
	u.channel = {}


func states() -> void:
	var wrong: Array = []
	var tried := {}
	for kind: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[kind]
		if d.has("resource"):
			continue
		var clips: Dictionary = Units.facts_of(d.art).clips
		var u: RefCounted = w.spawn(kind, 0, MID)
		u.pos = MID
		u.born = -99 # or it would climb out of the ground first
		var want := func(clip: String, when: String) -> void:
			tried[when] = tried.get(when, 0) + 1
			var is_: String = plays(u)
			if is_ != clip:
				wrong.append("%s %s: %s, not %s" % [kind, when, is_, clip])
		var form := func(clip: String) -> String:
			return d.pre + clip if clips.has(d.pre + clip) else clip
		calm(u)
		want.call(form.call("idle"), "stands")
		if clips.has(form.call("walk")):
			u.moving = true
			u.was = u.pos - Vector2(0.1, 0)
			want.call(form.call("walk"), "walks")
			calm(u)
			u.was = u.pos
		if d.armed and clips.has(form.call("attack")):
			u.fire_tick = w.tick
			want.call(form.call("attack"), "fires")
			if clips.has("attack2"):
				u.fire_tick -= 1
				want.call("attack2", "fires again")
			calm(u)
		if clips.has("born"):
			u.born = w.tick
			want.call("born", "is born")
			calm(u)
		if d.has("worker"):
			u.orders = [{"t": "mine", "s": 1, "u": 0, "h": 0}]
			u.fire_tick = w.tick
			want.call("work", "works")
			calm(u)
		if clips.has("heal"):
			u.cast_tick = w.tick
			want.call("heal", "heals")
			calm(u)
		for a: String in d.abilities:
			var ab: Dictionary = Defs.ABILITIES[a]
			var turns: bool = clips.has("set") and ab.has("to") and Defs.UNITS[ab.to].art == d.art
			if not turns and not clips.has("cast"):
				continue
			plays(u)
			if turns or ab.has("channel"):
				u.channel = {"a": a, "from": w.tick, "end": w.tick + 40, "p": u.pos, "u": 0}
			else:
				u.cast_tick = w.tick
			if turns or ab.has("channel") or not ab.has("to"):
				want.call("set" if turns else "cast", "changes form" if turns else "casts")
			if turns:
				var fore: bool = board.units.by_id[u.id].play.get_playing_speed() > 0.0
				if fore != Defs.UNITS[ab.to].has("base"):
					wrong.append("%s %s goes the wrong way" % [kind, a])
			calm(u)
		out(u)
	ok(wrong.is_empty(), "each kind plays what it does %s %s" % [tried, wrong.slice(0, 12)])
	ok(["stands", "walks", "fires", "works", "heals", "casts", "changes form"].all(func(k: String) -> bool: return tried.has(k)), "and each state was tried")


func others() -> void:
	var fx: Node3D = board.fx
	var none: Array = []
	for art: String in arts():
		if not Units.facts_of(art).clips.has("death"):
			none.append(art)
	ok(none.is_empty(), "everybody has a death %s" % [none])

	var bell: RefCounted = w.spawn("old_bell", 3, MID)
	plays(bell)
	board.units.ring(bell.id)
	ok(plays(bell) == "ring" and plays(bell) == "ring", "the Old Bell rings")
	board.units.by_id[bell.id].play.stop()
	ok(plays(bell) == "idle", "once")
	out(bell)

	for n in [3, 19]:
		var den: RefCounted = w.spawn("great_den", 0, MID)
		w.players[0].takes("larvae")
		den.larvae = n
		board.cam.look_at_place(MID)
		show()
		fx.states._tick = -1
		fx.show_all(w, 1.0, true, 0.05)
		ok(fx.brood.dens.has(den.id) and fx.brood.dens[den.id].size() == n, "%d larvae are %d maggots" % [n, n])
		out(den)

	fx.brood.pod(0, Vector3(60, 20, 58), Vector3(60, 0, 58), 0.3)
	fx.show_all(w, 1.0, true, 0.1)
	ok(fx.brood.pods[0].play.current_animation != "open", "a pod is shut while it falls")
	fx.show_all(w, 1.0, true, 0.3)
	ok(fx.brood.pods[0].play.current_animation == "open", "and opens when it is down")
	fx.brood.egg(w.units[0], Vector3.ZERO, 1.0, 2.0)
	ok(fx.brood.eggs.values()[0].play.current_animation == "idle", "an egg waits")
	fx.brood.egg(w.units[0], Vector3.ZERO, 1.0, 0.5)
	ok(fx.brood.eggs.values()[0].play.current_animation == "hatch", "and hatches")

	var car: RefCounted = w.spawn("train_car", 2, MID)
	car.was = car.pos - Vector2.from_angle(0.7) * 0.1
	show()
	car.was = car.pos
	show()
	ok(absf(board.units.by_id[car.id].n.rotation.y + 0.7) < 0.01, "a train turns with its track")
	out(car)


func alt() -> void:
	var b := Bars.new()
	for i in 4:
		b.hold(true, false, 0.05)
	ok(not b.all, "Alt for a blink shows no bars")
	b.hold(true, true, 0.05)
	for i in 20:
		b.hold(true, false, 0.05)
	ok(not b.all, "nor does Alt with a click or a power")
	b.hold(false, false, 0.05)
	for i in 6:
		b.hold(true, false, 0.05)
	ok(b.all, "Alt alone does")
	b.free()
