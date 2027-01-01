extends SceneTree
## godot --headless --path . -s tests/effects_check.gd [-- part=tables|kinds|clips|battle]
## Whatever the sim tells has a drawing or a reason for none, every weapon, ability, area and state draws without an error,
## nothing piles up in a minute of battle, the view changes nothing in the sim, and what it costs.

const Looks := preload("res://view/fx_looks.gd")
const Pool := preload("res://view/fx_pool.gd")
const Defs := preload("res://sim/defs.gd")
const MID := Vector2(62, 58)
const SHOWN_BY_AREA := {"blast_charge": "charge", "ward": "ward", "wall_in": "wall", "nova_ball": "nova", "reveal": "reveal", "scan": "reveal", "stasis": "trap", "canopy": "canopy", "p_sunbeam": "burn"}
const SHOWN_BY_CLIP := ["stim", "stim_heavy"] # and the fire at the feet, state_stim
var bad := 0
var board: Node
var w: RefCounted


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	load("res://view/units3d.gd").thrifty = false # these look at units wherever the camera is
	var part := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("part="):
			part = a.substr(5)
	Defs.load_all()
	if part in ["", "tables"]:
		tables()
	if part in ["", "kinds", "clips", "battle"]:
		board = load("res://scenes/main3d.tscn").instantiate()
		board.setup.ready = "1" # houses and a squad from the start
		root.add_child(board)
		await process_frame
		board.set_process(false)
		board.open("bell")
		w = board.world
		board.reveal = true
		board.cam.look_at_place(MID)
	if part in ["", "kinds"]:
		await kinds()
	if part in ["", "clips"]:
		await clips()
		growth()
	if part in ["", "battle"]:
		await battle()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func found(pattern: String, group := 1) -> Dictionary:
	var out := {}
	var r := RegEx.create_from_string(pattern)
	for d in ["res://sim/", "res://sim/missions/"]:
		for f in DirAccess.get_files_at(d) if DirAccess.dir_exists_absolute(d) else PackedStringArray():
			if f.ends_with(".gd"):
				for m in r.search_all(FileAccess.get_file_as_string(d + f)):
					out[m.get_string(group)] = true
	return out


func tables() -> void:
	var Fx: GDScript = load("res://view/fx3d.gd")
	var has := Fx.get_script_method_list().map(func(m: Dictionary) -> String: return m.name)
	var gone: Array = []
	var events := found('emit\\("(\\w+)"')
	for e: String in events:
		if not Looks.EVENTS_NONE.has(e) and not (e in Looks.EVENTS and "_on_" + e in has):
			gone.append(e)
	ok(gone.is_empty() and events.size() > 20, "each of %d events is drawn or has a reason not to be %s" % [events.size(), gone])

	gone.clear()
	var areas := found('_zone\\("(\\w+)"').merged(found('"k": "(\\w+)"'))
	for z: String in areas:
		if not Looks.ZONES.has(z) and not Looks.ZONES_ELSEWHERE.has(z):
			gone.append(z)
	ok(gone.is_empty() and areas.size() > 10, "each of %d kinds of area %s" % [areas.size(), gone])

	gone.clear()
	var states := found('add_buff\\(\\w+, "(\\w+)"').merged(found('buffs\\["(\\w+)"\\]')).merged(found('buff\\("(\\w+)"\\)'))
	for s: String in states:
		if not Looks.STATES.has(s) and not Looks.STATES_SPECIAL.has(s) and not Looks.STATES_NONE.has(s):
			gone.append(s)
	ok(gone.is_empty() and states.size() > 25, "each of %d states %s" % [states.size(), gone])

	gone.clear()
	var n := 0
	for k: String in Defs.UNITS:
		for g: Dictionary in Defs.UNITS[k].w:
			n += 1
			var l := Looks.read(g.fx)
			if not l.how in ["p", "s", "m", "b", "l", "w", "d", "i", "x"] or (l.how in ["p", "s"] and not Looks.SHOTS.has(l.what)) or (l.boom >= 0 and not Looks.TONES.has(l.tone)):
				gone.append(k + " " + g.fx)
	ok(gone.is_empty(), "each of %d weapons %s" % [n, gone])
	gone.clear()
	var tones: Array = Looks.SHOTS.values().map(func(s: Array) -> String: return s[1]) + Looks.CASTS.values().map(func(s: Array) -> String: return s[1]) + Looks.RACE_TONE.values()
	for s: Dictionary in Looks.STATES.values():
		for v: Array in s.values():
			tones.append(v[1])
	ok(tones.all(func(t: String) -> bool: return Looks.TONES.has(t)), "every tone is one there is")
	gone.clear()
	var drawn := {}
	for g in ["humans", "beasts", "plants", "blight", "states"]:
		for m: Dictionary in (load("res://view/spells/%s.gd" % g) as GDScript).get_script_method_list():
			if drawn.has(m.name) and not m.name.begins_with("_"):
				gone.append(m.name + " twice")
			drawn[m.name] = true
	for a: String in Defs.ABILITIES.keys() + Defs.POWERS.keys():
		var ab: Dictionary = Defs.ABILITIES.get(a, {})
		var zone: String = SHOWN_BY_AREA.get(a, "")
		if not (drawn.has("cast_" + a) or drawn.has("done_" + a) or drawn.has("held_" + a) or ab.has("to") or ab.has("grow") or (zone != "" and (drawn.has("zone_" + zone) or drawn.has("area_" + zone)))):
			if not a in SHOWN_BY_CLIP:
				gone.append(a)
	ok(gone.is_empty(), "each ability and power has a painted effect of its own %s" % [gone])
	ok(["change_humans", "change_beasts", "change_plants", "changed_humans", "changed_beasts", "changed_plants", "strike_fire", "strike_gold", "strike_leaf"].all(func(f: String) -> bool: return drawn.has(f)), "and so has every change of form and every blow of a power")
	var Spells: GDScript = load("res://view/fx_spells.gd")
	ok(Spells.TAKES.keys().all(func(a: String) -> bool: return Defs.ABILITIES.has(a) or Defs.POWERS.has(a) or Looks.ZONES.has(a)), "a spell takes events only for what there is")

	ok(Looks.CASTS.keys().all(func(a: String) -> bool: return Defs.ABILITIES.has(a)), "every cast is an ability")


func tick(n: int) -> void:
	for i in n:
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 0.5, true, 0.025)
		board.fx.show_all(w, 0.5, true, 0.025)
		board.units.show_all(w, 1.0, true, 0.025)
		board.fx.show_all(w, 1.0, true, 0.025)


func put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, MID + at)
	u.hp_max = 5000.0
	u.hp = 5000.0
	u.energy = 200.0
	return u


func clear() -> void:
	for u: RefCounted in w.units:
		if not u.d.has("resource") and u.pos.distance_to(MID) < 30.0 and not u.d.get("hall", false):
			w.kill(u, null)
	tick(3)


## Grows with whatever is drawn.
func put_in() -> int:
	var n := 0
	for p in board.fx.get_children():
		if p is Pool:
			n += p.ever
	return n


func kinds() -> void:
	w.sees.fill(255)
	var quiet: Array = []
	for k: String in Defs.UNITS: # every weapon at the first target it can hit
		var d: Dictionary = Defs.UNITS[k]
		for i in d.w.size():
			var u := put(k, 0, Vector2(-1.5, 0))
			var t := put("ghoul" if d.w[i].t == "a" else "brute", 2, Vector2(1.5, 0))
			tick(1)
			var was := put_in()
			w.fire(u, i, t)
			tick(8)
			if put_in() == was:
				quiet.append(k)
			clear()
	ok(quiet.is_empty(), "every weapon shows when it fires %s" % [quiet])

	quiet.clear()
	for k: String in Defs.UNITS:
		for a: String in Defs.UNITS[k].abilities:
			var ab: Dictionary = Defs.ABILITIES[a]
			var u := put(k, 0, Vector2(-2, 0))
			var t: RefCounted = null
			if ab.get("aim", "point") != "point":
				t = put("great_den" if ab.aim == "hall" else ("archer_range" if ab.aim == "own_building" or ab.get("only", "") == "structure" else "brute"), 0 if ab.aim in ["ally", "hall", "own_building"] else 2, Vector2(3, 0))
			tick(8) # sight takes up to six ticks to go round
			if t != null and not w.can_see(0, t):
				quiet.append(a + " sees nobody")
			var was := put_in()
			w.begin_cast(u, a, MID + Vector2(3, 0), t)
			var long: bool = not u.channel.is_empty()
			tick(1)
			if long and u.channel.is_empty() and ab.get("channel", ab.get("time", 1.0)) > 0.1:
				quiet.append(a + " is dropped")
			tick(12)
			if put_in() == was:
				quiet.append(a)
			clear()
	ok(quiet.is_empty(), "every ability shows when it is cast %s" % [quiet])
	quiet.clear()
	var u2 := put("archer", 0, Vector2.ZERO)
	for s: String in Looks.STATES:
		u2.buffs = {s: {"until": w.tick + 99, "v": 0.001, "by": 0}}
		u2.extra = 50.0
		board.fx.states._tick = -1
		board.units.show_all(w, 1.0, true, 0.1)
		var was := put_in()
		var shells := 0
		for i in 12:
			board.fx.show_all(w, 1.0, true, 0.1)
			shells += board.fx.shells.at + board.fx.puffs_now.at + board.fx.marks_now.at
		if put_in() == was and shells == 0:
			quiet.append(s)
	ok(quiet.is_empty(), "every state shows %s" % [quiet])
	clear()
	for p: String in Defs.POWERS:
		w.players[0].c = w.players[0].c.duplicate(true)
		w.players[0].c.powers.append(p)
		w.players[0].power_at[p] = 0
		w.sees.fill(255)
		put("brute", 2, Vector2(2, 0))
		var err: String = w.power(0, p, MID + (Vector2(-8, 9) if p == "p_field" else Vector2(0, 2)))
		ok(err == "", "power %s %s" % [p, err])
		tick(30)
	clear()
	var b: RefCounted = w.raise(0, "archer_range", MID)
	tick(4)
	ok(board.units.by_id[b.id].n.position.y < -0.5, "a building rises out of the ground")
	var h := put("howitzer", 0, Vector2(8, 0))
	tick(2)
	var body: Node3D = board.units.by_id[h.id].n
	w.begin_cast(h, "siege", h.pos, null)
	tick(10)
	ok(board.units.by_id[h.id].play.current_animation == "set", "the Howitzer unfolds")
	tick(60)
	ok(h.kind == "howitzer_set" and board.units.by_id[h.id].n == body, "and is the same body when it is done")
	var leaver := put("wolf", 0, Vector2(-8, 0))
	tick(1)
	w.gone(leaver)
	var stood: Node3D = board.units.by_id[leaver.id].n
	tick(2)
	ok(not is_instance_valid(stood) or stood.is_queued_for_deletion(), "one that leaves does not die")
	h.buffs["cloak"] = {"until": w.tick + 99, "v": 1, "by": 0}
	tick(2)
	ok(board.units.by_id[h.id].meshes[0].material_override != null, "one that is cloaked is seen through")
	h.buffs.erase("cloak")
	tick(8) # it thinks again by then
	ok(board.units.by_id[h.id].meshes[0].material_override == null, "and solid again")


func playing(u: RefCounted) -> String:
	return board.units.by_id[u.id].play.current_animation


## The clips only some have, and bodies that change their height.
func clips() -> void:
	var by: Dictionary = board.units.by_id
	var wolf := put("wolf", 0, Vector2(-20, 0))
	tick(1)
	var bones: Skeleton3D = by[wolf.id].n.find_children("*", "Skeleton3D", true, false)[0]
	var play: AnimationPlayer = by[wolf.id].play
	play.play("idle")
	play.seek(0.5, true) # loops of a crowd start at different places
	var still: Array = range(bones.get_bone_count()).map(func(i: int) -> Quaternion: return bones.get_bone_pose_rotation(i))
	play.play("walk", 0.0)
	play.advance(0.13)
	play.play("idle", 0.0)
	play.seek(0.5, true)
	var off := 0.0
	for i in bones.get_bone_count():
		off = maxf(off, still[i].angle_to(bones.get_bone_pose_rotation(i)))
	ok(off < 0.02, "a wolf that stops stands as before (%.3f off)" % off)

	var hawk := put("skyhawk", 0, Vector2.ZERO)
	tick(2)
	var ground: float = board.ground.height_at(hawk.pos)
	var top: float = by[hawk.id].n.position.y - ground
	w.begin_cast(hawk, "land", hawk.pos, null)
	tick(16)
	var half: float = by[hawk.id].n.position.y - ground
	ok(playing(hawk) == "set" and half > 0.3 and half < 2.7, "a Skyhawk comes down while it unfolds (%.1f, %.1f)" % [top, half])
	tick(40)
	ok(hawk.kind == "skyhawk_set" and by[hawk.id].n.position.y - ground < 0.05, "and stands")
	w.begin_cast(hawk, "lift_off", hawk.pos, null)
	tick(60)
	ok(by[hawk.id].n.position.y - ground > 2.9, "and flies again")

	var car := put("train_car", 2, Vector2(0, -8))
	tick(1)
	ok(absf(by[car.id].n.position.y - board.ground.height_at(car.pos) - 0.24) < 0.01, "a train stands on its rails")
	var worker: RefCounted = null
	for i in 300:
		tick(1)
		for u: RefCounted in w.units:
			if u.kind == "mechanic" and by.has(u.id) and playing(u) == "work":
				worker = u
		if worker != null:
			break
	ok(worker != null, "a worker works")
	var medic := put("ambulance", 0, Vector2(6, 0))
	var sick := put("archer", 0, Vector2(7, 0))
	sick.hp = 100.0
	tick(16)
	ok(playing(medic) == "heal", "an Ambulance heals")
	var ship := put("cruiser", 0, Vector2(-6, 0))
	var foe := put("brute", 2, Vector2(-6, -5))
	tick(8) # sight takes up to six ticks to go round
	ok(w.can_see(0, foe), "the Cruiser sees what it is to shoot")
	w.begin_cast(ship, "yamato", foe.pos, foe)
	tick(10)
	ok(playing(ship) == "yamato", "a Cruiser gathers its great shot")
	var tower := put("guard_tower", 0, Vector2(-14, 6))
	put("ghoul", 2, Vector2(-14, 1)) # it only reaches flyers
	tick(40)
	ok(tower.fire_tick > 0 and absf(w.aim_of(tower)) > 0.3 and absf(angle_difference(by[tower.id].look_at, -w.aim_of(tower))) < 0.3 and by[tower.id].n.rotation.y == 0.0, "a Guard Tower turns its head and nothing else (%.2f, %.2f)" % [by[tower.id].look_at, w.aim_of(tower)])
	for way: Vector2 in [Vector2(0.5, 5), Vector2(5, 2), Vector2(-3, -5)]: # in front of the camera, to the side, behind the house
		var house := put("safehouse", 0, Vector2(-14, 24))
		var one := put("archer", 0, Vector2(-14, 27))
		w.board(house, one)
		var mark := put("brute", 2, Vector2(-14, 24) + way)
		w.add_buff(mark, "stun", 99.0)
		tick(30)
		var from: Vector3 = board.units.tip_of(one.id)
		var side: Vector2 = Vector2(from.x, from.z) - house.pos
		if way.y > 4.0:
			var near := INF
			var frame: Skeleton3D = board.units.by_id[house.id].n.find_children("*", "Skeleton3D", true, false)[0]
			for i in 4:
				near = minf(near, (frame.global_transform * frame.get_bone_global_pose(frame.find_bone("gun%d" % i))).origin.distance_to(from))
			ok(near < 0.45, "and out of one of its guns (%.2f from it)" % near)
		ok(one.inside == house.id and one.tgt == mark.id and side.length() > 0.8 and side.length() < 2.2 and absf(side.angle_to(way)) < 0.7, "out of a Safehouse one shoots on the side of the foe (%.2f off, %.2f from its middle)" % [side.angle_to(way), side.length()])
		for u: RefCounted in [mark, one, house]:
			w.gone(u)
		tick(1)
	var dock := put("ring_dock", 0, Vector2(-14, 24))
	var made: RefCounted = w.deliver(dock, "kite_bloom")
	w.emit("trained", made.pos, {"u": made.id, "owner": 0, "kind": "kite_bloom"})
	tick(3)
	var ring := Vector3(dock.pos.x, board.units.by_id[dock.id].n.position.y + 1.66, dock.pos.y)
	var first: float = by[made.id].n.scale.x
	ok(by[made.id].n.position.distance_to(ring) < 1.0 and first < 0.8, "what the Ring Dock made is seen in its ring, small (%.2f from it, %.2f)" % [by[made.id].n.position.distance_to(ring), first])
	tick(40)
	var shown_at: Vector3 = by[made.id].n.position
	ok(Vector2(shown_at.x, shown_at.z).distance_to(made.pos) < 0.05 and by[made.id].n.scale.x > 0.9 and not board.fx.spells.flying.has(made.id), "and then is where the sim has it, and whole (%.2f)" % by[made.id].n.scale.x)
	w.gone(made)
	w.gone(dock)
	tick(1)
	for k: String in ["blight_spine", "blight_spore"]:
		var at := Vector2(-14 if k == "blight_spine" else 2, 24)
		var post := put(k, 2, at)
		tick(2)
		ok(absf(by[post.id].look_at + PI / 2.0) < 0.01, k + " looks at the camera before it has shot")
		var mark := put("archer" if k == "blight_spine" else "skyhawk", 0, at + Vector2(4, 2))
		w.add_buff(mark, "stun", 99.0)
		tick(40)
		ok(post.fire_tick > 0 and absf(angle_difference(by[post.id].look_at, -w.aim_of(post))) < 0.3 and by[post.id].n.rotation.y == 0.0, "%s turns to whom it strikes, its ground stays (%.2f, %.2f)" % [k, by[post.id].look_at, w.aim_of(post)])
	for k: String in ["howitzer", "rover"]:
		var gun := put(k, 0, Vector2(14, 6))
		var mark := put("brute", 2, Vector2(14, 1))
		w.add_buff(mark, "stun", 99.0)
		tick(40)
		var shown: Dictionary = by[gun.id]
		ok(gun.fire_tick > 0 and shown.turret != null and absf(angle_difference(shown.n.rotation.y + shown.turret.angle, -w.aim_of(gun))) < 0.05 and absf(shown.turret.angle) > 1.0, "the turret of a %s looks where the sim says, its hull does not turn" % k)
		w.gone(gun)
		w.gone(mark)
		tick(2)

	var worm := put("whip_worm", 0, Vector2(14, 6))
	var prey := put("brute", 2, Vector2(14, 1))
	w.add_buff(prey, "stun", 99.0)
	tick(40)
	var stands: Node3D = by[worm.id].n
	var aside := absf(angle_difference(stands.rotation.y, 0.0))
	w.gone(prey)
	tick(160)
	ok(worm.fire_tick > 0 and aside > 0.5 and absf(angle_difference(stands.rotation.y, 0.0)) < 0.05, "a house that shot turns its front to the camera again (%.2f, %.2f)" % [aside, stands.rotation.y])
	w.gone(worm)
	tick(2)

	var den := put("great_den", 0, Vector2(12, 10))
	den.larvae = 4
	tick(2)
	ok(board.fx.brood.dens.has(den.id) and board.fx.brood.dens[den.id].size() == 4, "four larvae round a den")
	w.add_buff(wolf, "egg", 2.0)
	tick(5)
	ok(board.fx.brood.eggs.has(wolf.id), "a beast changes in an egg")
	var grower := put("wolf", 0, Vector2(12, 16))
	w.add_buff(grower, "egg", 1.5)
	grower.channel = {"a": "to_puffer", "end": w.tick + 10, "from": w.tick, "p": grower.pos, "u": 0}
	tick(3)
	ok(board.fx.brood.eggs[grower.id].play.current_animation == "hatch", "and the egg opens before the change is done")
	tick(50)
	ok(board.fx.brood.eggs.is_empty(), "which is gone when it is out")
	w.players[0].c = w.players[0].c.duplicate(true)

	tick(2)
	var body: Node3D = by[ship.id].n
	w.kill(ship, null)
	tick(2)
	await create_timer(1.8).timeout
	ok(is_instance_valid(body) and body.position.y - board.ground.height_at(ship.pos) < 0.1, "a Cruiser that dies ends on the ground")


## Moss that grows round six dens, each change of it.
func growth() -> void:
	for i in 6:
		put("great_den", 0, Vector2(i % 3 * 16 - 16, i / 3 * 14 - 7)).born = w.tick
	var worst := 0
	var sizes := {}
	for i in 900:
		w.step()
		var t := Time.get_ticks_usec()
		board.fx.moss.show_all(w, 0.0, 0.05)
		t = Time.get_ticks_usec() - t
		worst = maxi(worst, t)
		sizes[board.fx.moss.patches] = true
	ok(sizes.size() > 3, "moss spreads, on %d patches at last" % board.fx.moss.patches)
	print("note  the worst change of it took %.1f ms" % (worst / 1000.0))
	clear()


func battle() -> void:
	board.open("bell")
	w = board.world
	var twin: RefCounted = board.World.new() # the same game with nobody looking
	twin.begin({"mission": "bell", "commanders": ["marshal"], "seed": 1, "ready": true})
	board.cam.look_at_place(MID)
	var bare: Dictionary = board.fx.count()
	var most := {}
	var spent := 0
	var told := 0
	var again := 0
	var worst := 0
	var when := 0
	var ticks := 60 * 20
	for i in ticks:
		if i % 40 == 0:
			for g: RefCounted in [w, twin]:
				fill(g)
		w.step()
		twin.step()
		var t0 := Time.get_ticks_usec()
		board.fx.take(w)
		var took_in := Time.get_ticks_usec() - t0
		var took := 0
		board.units.show_all(w, 1.0, true, 0.05)
		t0 = Time.get_ticks_usec()
		board.fx.show_all(w, 1.0, true, 0.05)
		took += Time.get_ticks_usec() - t0
		spent += took
		t0 = Time.get_ticks_usec()
		board.fx.show_all(w, 1.0, true, 0.0) # another frame of the same tick, as there are at more than 20 a second
		again += Time.get_ticks_usec() - t0
		told += took_in
		if took > worst:
			worst = took
			when = i
		for k: String in board.fx.count():
			most[k] = maxi(most.get(k, 0), board.fx.count()[k])
		if i % 100 == 0:
			await process_frame
	ok(w.print_of() == twin.print_of(), "the sim is the same whether it is drawn or not")
	print("note  at most %s" % [most])
	print("note  a tick's events took %.2f ms, its first frame %.2f, each other %.2f, at worst %.1f in tick %d" % [told / 1000.0 / ticks, spent / 1000.0 / ticks, again / 1000.0 / ticks, worst / 1000.0, when])
	for u: RefCounted in w.units:
		if not u.structure and not u.d.has("resource"):
			u.orders.clear()
			u.mirage = false
			w.kill(u, null)
	for i in 100:
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
	var now: Dictionary = board.fx.count()
	ok(now == bare, "nothing is left of it %s" % [now])
	board.fx.hearths._near.clear() # a whole house may smoke for ever; the world stands still now, so nobody looks again
	for i in 700:
		board.fx.show_all(w, 1.0, true, 0.05)
	ok(board.fx.get_children().all(func(n: Node) -> bool: return not n is Pool or n.held or not n.visible), "and no pool draws anything")
	ok(board.fx.get_children().all(func(n: Node) -> bool: return not n is Light3D or not n.visible), "and no light burns")


## A hundred on each side, whatever has fallen made good.
func fill(g: RefCounted) -> void:
	var kinds_: Array[String] = ["archer", "wolf", "thornblade", "quillback", "howitzer", "ironbark", "rhino", "bramble", "bat", "flamer", "slinger", "dew_lens"]
	for side in 2:
		var ids: Array = []
		for u: RefCounted in g.units:
			if u.owner == side * 2 and not u.structure and not u.d.has("worker"):
				ids.append(u.id)
		for i in range(ids.size(), 100):
			ids.append(g.spawn(kinds_[i % 12], side * 2, g.near_free(MID + Vector2((side * 2 - 1) * (10.0 + i / 14 % 4 * 1.5), (i % 14 - 6.5) * 1.3))).id)
		g.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": MID}})
