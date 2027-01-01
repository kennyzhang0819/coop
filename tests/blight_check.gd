extends SceneTree
## godot --headless --path . -s tests/blight_check.gd
## The Blight's own clips: who has `rise` climbs out of the ground when he comes, who has `attack_air` uses it at flyers only, and a
## blow is followed through. And the guards of the camps: who is stunned staggers, two brothers wake beside each other.

const Defs := preload("res://sim/defs.gd")
const Units := preload("res://view/units3d.gd")
const MID := Vector2(62, 58)
var bad := 0
var board: Node
var w: RefCounted


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	Units.thrifty = false
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("bell")
	w = board.world
	board.reveal = true
	board.cam.look_at_place(MID)
	for i in 30:
		w.step()
	for kind: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[kind]
		if d.race in ["blight", "wild"] and not d.has("structure") and not d.has("resource"):
			one(kind, Units.facts_of(d.art).clips)
	guards()
	board.free()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func tick() -> void:
	w.step()
	board.fx.take(w)
	board.units.show_all(w, 1.0, true, 0.05)
	board.fx.show_all(w, 1.0, true, 0.05)


func out(u: RefCounted) -> void:
	w.gone(u)
	w.units.erase(u)
	w.by_id.erase(u.id)


func guards() -> void:
	var h: RefCounted = w.spawn("bog_hexer", 2, MID)
	h.born = -99
	tick()
	w.add_buff(h, "stun", 1.0)
	tick()
	var p: AnimationPlayer = board.units.by_id[h.id].play
	ok(p.current_animation == "stagger", "the Bog Hexer staggers while he is stunned")
	for i in 25:
		tick()
	ok(p.current_animation != "stagger", "and finds himself again")
	out(h)
	var east: RefCounted = w.spawn("stone_brother", 2, MID + Vector2(2.5, 0))
	var west: RefCounted = w.spawn("stone_brother", 2, MID - Vector2(2.5, 0))
	for u: RefCounted in [east, west]:
		u.born = -99
	ok(board.units._which(west) == 0 and board.units._which(east) == 1, "the western brother is broken on his left, whoever came first")
	tick()
	ok(board.units.by_id[west.id].play.current_animation == "idle", "apart they are stone")
	w.add_buff(west, "bond", 0.5)
	tick()
	ok(board.units.by_id[west.id].play.current_animation == "b_idle", "side by side their runes wake")
	for i in 20:
		tick()
	ok(board.units.by_id[west.id].play.current_animation == "idle", "and go out again")
	out(west)
	out(east)


func one(kind: String, clips: Dictionary) -> void:
	if clips.has("rise"):
		var u: RefCounted = w.spawn(kind, 2, MID)
		tick()
		var p: AnimationPlayer = board.units.by_id[u.id].play
		ok(p.current_animation == "rise", kind + " climbs out of the ground")
		u.moving = true
		u.was = u.pos - Vector2(0.1, 0)
		board.units.show_all(w, 1.0, true, 0.05)
		ok(p.current_animation != "rise", kind + " stops that to walk")
		out(u)
	if clips.has("close"):
		var u: RefCounted = w.spawn(kind, 2, MID)
		u.born = -99
		var t: RefCounted = w.spawn("howitzer", 0, MID + Vector2(6, 0))
		for i in 3:
			tick()
		for far: float in [6.0, 2.5]:
			u.pos = MID
			u.was = MID - Vector2(0.12, 0)
			u.moving = true
			u.tgt = t.id
			t.pos = MID + Vector2(far, 0)
			for i in 6:
				board.units.show_all(w, 1.0, true, 0.05)
			var is_: String = board.units.by_id[u.id].play.current_animation
			ok(is_ == ("walk" if far > 4.0 else "close"), "%s %.1f cells from whom it is after: %s" % [kind, far, is_])
		out(u)
		out(t)
	if not clips.has("attack_air"):
		return
	for foe: String in ["ghoul", "howitzer"]:
		var u: RefCounted = w.spawn(kind, 2, MID)
		u.born = -99
		tick()
		var t: RefCounted = w.spawn(foe, 0, MID + Vector2(3.2, 0))
		t.hp = 5000.0
		var seen := {}
		for i in 40:
			tick()
			if w.tick - u.fire_tick < 20 and u.fire_tick > 0 and not u.moving:
				seen[board.units.by_id[u.id].play.current_animation] = true
		var want := "attack_air" if t.air else "attack"
		ok(seen.has(want) and not seen.has("attack" if t.air else "attack_air"), "%s at a %s: %s" % [kind, foe, seen.keys()])
		out(u)
		out(t)
