extends SceneTree
## godot --path . -s tools/fx_shot.gd -- map=bell [out=docs/images/fx] <scene> ...
## A picture of each family of effects at its height: `scenes` below. No scene named takes all of them. Runs under xvfb-run.
## `strips` is motion: a row of frames for each of some units, 0.2 s apart. It needs --fixed-fps 20 before the `--`.
## `at=0.1,0.3` for other moments. `--resolution 1200x675` before the `--` for a quicker look. See docs/effects.md.

const DT := 0.05
const HERE := Vector2(62, 58)

var board: Node
var w: RefCounted
var out := "docs/images/fx"
var mid := HERE
var times := {} # seconds after which each picture is taken
var only: Array = []
var pics := 0


func scenes() -> Array:
	return ["shots_humans", "shots_beasts", "shots_plants", "shots_enemy", "melee", "flames", "beams", "booms", "deaths", "collapse", "zones", "zones2", "nuke", "powers", "powers2", "pods", "states", "states2", "eggs", "bars", "moss", "fields", "morph", "clips", "battle"]


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var moments: Array = []
	for a in args:
		if a.begins_with("out="):
			out = a.substr(4)
		elif a.begins_with("at="):
			moments = Array(a.substr(3).split(",")).map(func(s: String) -> float: return float(s))
		elif not "=" in a:
			only.append(a)
	if only.is_empty():
		only = scenes()
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.set_process_unhandled_input(false)
	board.play.show_all(false)
	for s: String in only:
		_fresh()
		if s == "strips":
			await _strips()
			continue
		var o: Dictionary = await call("_" + s)
		for t: float in (moments if not moments.is_empty() else o.get("at", [0.5])):
			_run(t - o.get("done", 0.0))
			o["done"] = t
			await _take(s if pics == 0 else "%s_%d" % [s, pics], o.get("dist", 20.0), o.get("mid", mid))
			pics += 1
		pics = 0
	quit()


## The same map again, with nobody on it.
func _fresh() -> void:
	w = board.World.new() # the land stays, which saves two seconds a scene
	w.begin({"mission": board.name_of, "commanders": ["marshal", "gardener"], "seed": 1})
	board.world = w
	for id: int in board.units.by_id.keys():
		board.units._drop(id)
	for n: Node in board.units.get_children(): # and the fallen of the scene before
		if not board.pixel and n != board.units._rings:
			n.queue_free()
	for m: ShaderMaterial in board.fx.materials:
		board.fogged.erase(m)
	board.fx.free()
	board.fx = board.Fx.new(board.ground, board.units, board.cam)
	board.land.add_child(board.fx)
	board.fogged.append_array(board.fx.materials)
	for m: ShaderMaterial in board.fx.materials:
		m.set_shader_parameter("land", Vector2(board.ground.size))
		m.set_shader_parameter("void_col", board.Looks.ALL[board.name_of].void)
	for u: RefCounted in w.units:
		if u.owner == 3 or u.structure:
			continue
		u.hp = 0.0
		u.tag = "dead"
	board.reveal = true
	w.step()
	board.look_now()
	board.look_now()
	mid = {"bell": Vector2(62, 58), "nights": Vector2(62, 59), "trains": Vector2(66, 57)}[board.name_of]
	board.cam.target = mid


const FRAMES := 11
const CELL := Vector2i(190, 170)


func _strips() -> void:
	board.cam.dist = 40.0
	board.cam.look_at_place(mid + Vector2(0, 1))
	var rows: Array = [] # [name, where, unit]
	var add := func(name: String, kind: String, owner: int, x: float, y: float) -> RefCounted:
		var u := put(kind, owner, x, y)
		u.energy = 200.0
		rows.append([name, u.pos, u if name != "falls" else null])
		return u
	var wolf: RefCounted = add.call("walks and stops", "wolf", 0, -13, -6)
	wolf.orders = [{"t": "move", "p": wolf.pos + Vector2(2.4, 0)}]
	var lands: RefCounted = add.call("lands", "skyhawk", 0, -7, -6)
	var falls: RefCounted = add.call("falls", "cruiser", 0, -1, -6)
	var casts: RefCounted = add.call("great shot", "cruiser", 0, 5, -5)
	var foe := put("hulk", 2, 5, -11)
	var hex: RefCounted = add.call("hex", "warlord", 2, 12, -5)
	var bell: RefCounted = add.call("bell", "old_bell", 3, -11, 1)
	var tower: RefCounted = add.call("tower", "guard_tower", 0, -4, 1)
	var bat := put("ghoul", 2, -1, 4)
	var worm: RefCounted = add.call("worm", "whip_worm", 0, 5, 2)
	var prey := put("brute", 2, 8, 5)
	var egg: RefCounted = add.call("hatches", "snapper", 0, 12, 2)
	var siege: RefCounted = add.call("sets up", "howitzer", 0, -11, 7)
	var medic: RefCounted = add.call("heals", "ambulance", 0, -4, 7)
	var sick := put("archer", 0, -3, 7.5)
	var dies: RefCounted = add.call("house falls", "archer_range", 0, 4, 7)
	var pod: Vector2 = mid + Vector2(10, 7)
	rows.append(["pod", pod, null])
	for u: RefCounted in [foe, bat, prey]:
		u.hp_max = 9000.0
		u.hp = 9000.0
		u.cds.fill(99.0)
	sick.hp = 8.0
	w._fill_buckets()
	w._look()
	w.sees.fill(255)
	for u: RefCounted in [lands, casts, siege, egg]:
		u.orders.clear()
	w.begin_cast(lands, "land", lands.pos, null)
	w.begin_cast(casts, "yamato", foe.pos, foe)
	w.begin_cast(siege, "siege", siege.pos, null)
	w.add_buff(egg, "egg", 1.5)
	board.units.show_all(w, 1.0, true, 0.05)
	board.fx.world = w
	board.fx.reveal = true
	board.units.ring(bell.id)
	hex.orders.clear()
	w.begin_cast(hex, "storm_hex", hex.pos + Vector2(-3, 4), null)
	var sheet := Image.create_empty(CELL.x * FRAMES, CELL.y * rows.size(), false, Image.FORMAT_RGB8)
	for f in FRAMES:
		for i in 4:
			if f == 1 and i == 0:
				w.kill(falls, null)
				w.kill(dies, null)
				var u: RefCounted = w.spawn("archer", 0, pod)
				w.emit("pod", pod, {"u": u.id})
			w.step()
			board.fx.take(w)
			board.units.show_all(w, 1.0, true, DT)
			board.fx.show_all(w, 1.0, true, DT)
			await process_frame
		RenderingServer.render_loop_enabled = true
		RenderingServer.force_draw(false)
		RenderingServer.render_loop_enabled = false
		var pic := root.get_texture().get_image()
		pic.convert(Image.FORMAT_RGB8)
		for r in rows.size():
			var at: Vector3 = board.fx.land_at(rows[r][1], 1.0)
			if rows[r][2] != null and board.units.by_id.has(rows[r][2].id): # it is followed over the land, but not up and down
				var n: Vector3 = board.units.by_id[rows[r][2].id].n.position
				at = Vector3(n.x, at.y + (1.5 if rows[r][2].d.air else 0.0), n.z)
			var p: Vector2 = board.cam.unproject_position(at)
			sheet.blit_rect(pic, Rect2i(Vector2i(p) - CELL / 2, CELL), Vector2i(f * CELL.x, r * CELL.y))
	sheet.save_png("%s/strips.png" % out)
	print("  strips, from above: ", ", ".join(rows.map(func(r: Array) -> String: return r[0])))


func _run(seconds: float) -> void:
	for i in roundi(seconds / DT):
		w.step()
		board.fx.take(w)
		for part: float in [0.5, 1.0]:
			board.units.show_all(w, part, true, DT / 2.0)
			board.fx.show_all(w, part, true, DT / 2.0)


func _take(name: String, dist: float, at: Vector2) -> void:
	board.cam.dist = dist
	board.cam.look_at_place(at)
	board.fx.show_all(w, 1.0, true, 0.0)
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	var path := "%s/%s.png" % [out, name]
	root.get_texture().get_image().save_png(path)
	var with_it: int = board.draws(root.get_viewport_rid())
	var bare := -1
	if name.begins_with("battle"): # what the effects are of that
		board.fx.visible = false
		for i in 2:
			await process_frame
		bare = board.draws(root.get_viewport_rid())
		var v := root.get_viewport_rid()
		RenderingServer.viewport_set_measure_render_time(v, true)
		for shown: bool in [false, true, false, true]:
			board.fx.visible = shown
			var took := 0.0
			for i in 5:
				await RenderingServer.frame_post_draw
				if i > 1:
					took += RenderingServer.viewport_get_measured_render_time_gpu(v) / 3.0
			print("    effects %s: %.0f ms to draw" % ["on" if shown else "off", took])
		board.fx.visible = true
	print("  %s: %d draws%s" % [path, with_it, ", %d without effects" % bare if bare >= 0 else ""])
	RenderingServer.render_loop_enabled = false


# --- help ---

func put(kind: String, owner: int, x: float, y: float) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, mid + Vector2(x, y))
	u.orders = [{"t": "hold"}]
	return u


## Two rows that fire at each other and cannot die.
func duel(kinds: Array, foe := "brute", gap := 5.0, step := 2.4, owner := 0) -> void:
	for i in kinds.size():
		var x := (i % 6 - (mini(kinds.size(), 6) - 1) / 2.0) * step
		var y := i / 6 * 9.5 - (4.0 if kinds.size() > 6 else 0.0)
		var a := put(kinds[i], owner, x, y + gap / 2.0)
		var b := put(foe, 2 - owner, x, y - gap / 2.0)
		for u: RefCounted in [a, b]:
			u.hp_max = 90000.0
			u.hp = 90000.0
			u.energy = u.energy_max
		b.buffs["stun"] = {"until": 1, "v": 0, "by": 0}
		b.cds.fill(99.0)
		a.tgt = b.id
		a.cds.fill(0.0)
		a.face = -PI / 2.0
	board.cam.target = mid


func stage(list: Array, step := 4.5) -> void:
	for i in list.size():
		list[i].call(Vector2((i - (list.size() - 1) / 2.0) * step, 0))


# --- scenes ---

func _shots_humans() -> Dictionary:
	duel(["archer", "sapper", "raider", "marksman", "howitzer", "rover", "thunderer", "skyhawk", "bomber", "chopper", "cruiser", "howitzer_set"], "shambler", 6.0, 3.6)
	return {"at": [0.25, 0.4], "dist": 34.0, "mid": mid + Vector2(0, 1.5)}


func _shots_beasts() -> Dictionary:
	duel(["snapper", "toad", "quillback", "nurse", "locust", "bat", "blightwing", "moth", "croc_set", "sporeling", "whip_worm", "drill_nest"], "shambler", 6.0, 3.6)
	return {"at": [0.25, 0.4], "dist": 34.0, "mid": mid + Vector2(0, 1.5)}


func _shots_plants() -> Dictionary:
	duel(["bramble", "bulb", "glaive_fern", "sporecaller", "ironbark", "sun_reed", "elder_bloom", "kite_bloom", "storm_lotus", "pollen_mother", "canopy_ark", "snapvine"], "shambler", 6.0, 3.6)
	return {"at": [0.25, 0.4], "dist": 34.0, "mid": mid + Vector2(0, 1.5)}


func _shots_enemy() -> Dictionary:
	duel(["slinger", "ghoul", "hulk", "warlord", "blight_spine", "blight_spore"], "rhino", 5.0, 2.8, 2)
	return {"at": [0.25, 0.4], "dist": 20.0}


func _melee() -> Dictionary:
	duel(["mechanic", "wolf", "rhino", "pack_alpha", "root_mole", "thornblade"], "shambler", 1.5, 2.9)
	for i in 4:
		var k: String = ["nightthorn", "ore_beetle", "wolf", "thornblade"][i]
		var a := put(k, 0, (i - 1.5) * 2.9, 5.2)
		var b := put("shambler", 2, (i - 1.5) * 2.9, 4.0)
		a.cds.fill(0.0)
		b.cds.fill(99.0)
		a.hp = 9000.0
		b.hp = 9000.0
		b.hp_max = 9000.0
	for u: RefCounted in w.units:
		if u.team == 0 and not u.structure and not u.d.has("resource"):
			var foe: RefCounted = null
			for o: RefCounted in w.units: # the first tick has not sorted them yet
				if o.team == 1 and (foe == null or o.pos.distance_to(u.pos) < foe.pos.distance_to(u.pos)):
					foe = o
			u.tgt = foe.id
			u.face = (foe.pos - u.pos).angle()
			u.pos = foe.pos + (u.pos - foe.pos).normalized() * (u.r + foe.r + 0.05)
	return {"at": [0.25, 0.3, 0.4], "dist": 17.0, "mid": mid + Vector2(0, 2)}


func _flames() -> Dictionary:
	duel(["buggy", "flamer", "flamer", "croc_set", "blight_spine"], "brute", 3.4, 3.6)
	return {"at": [0.3, 0.45], "dist": 18.0}


func _beams() -> Dictionary:
	duel(["dew_lens", "bulb", "snapvine", "cruiser", "canopy_ark", "sun_reed"], "hulk", 5.5, 3.2)
	return {"at": [1.0], "dist": 22.0}


func _booms() -> Dictionary:
	_run(0.05)
	var i := 0
	for tone: String in ["fire", "leaf", "cyan", "purple", "gold", "pink", "rot"]:
		for s in 3:
			board.fx.boom(board.fx.land_at(mid + Vector2((i - 3) * 3.9, (s - 1) * 4.6 + s * 0.8), 0.4), s, tone)
		i += 1
	return {"at": [0.1, 0.25, 0.6], "dist": 36.0}


func _deaths() -> Dictionary:
	var i := 0
	var us: Array = []
	for k: String in ["archer", "howitzer", "thunderer", "skyhawk", "wolf", "rhino", "quillback", "bat", "thornblade", "ironbark", "dew_lens", "bulb", "shambler", "brute", "hulk", "ghoul"]:
		us.append(put(k, 2 if i > 11 else 0, (i % 8 - 3.5) * 2.9, i / 8 * 5.0 - 2.5))
		i += 1
	_run(0.1)
	for u: RefCounted in us:
		w.kill(u, null)
	return {"at": [0.15, 0.4, 1.0], "dist": 25.0, "done": -0.05}


func _collapse() -> Dictionary:
	var us: Array = []
	for k: Array in [["archer_range", 0, -9], ["great_den", 0, -3], ["spore_house", 1, 3], ["blight_hut", 2, 9]]:
		us.append(put(k[0], k[1], k[2], 0))
	_run(0.1)
	for u: RefCounted in us:
		w.kill(u, null)
	return {"at": [0.3, 0.95, 2.0], "dist": 28.0}


func cast(kind: String, a: String, at: Vector2, target := "", owner := 0) -> void:
	var u := put(kind, owner, at.x, at.y + 4.0)
	u.energy = 200.0
	var t: RefCounted = null
	if target != "":
		t = put(target, 2 - owner, at.x, at.y)
		t.hp_max = 5000.0
		t.hp = 5000.0
		t.cds.fill(99.0)
	u.orders.clear()
	w._fill_buckets()
	w._look() # what is not seen cannot be aimed at, and sight takes a few ticks to go round
	w.sees.fill(255)
	w.begin_cast(u, a, mid + at, t)


func _zones() -> Dictionary:
	cast("sporecaller", "storm", Vector2(-10, -2), "brute")
	cast("bulb", "ward", Vector2(-3.5, -4.5))
	cast("canopy_ark", "timewarp", Vector2(4, -2), "brute")
	cast("mosquito", "murk", Vector2(10.5, -2), "brute")
	cast("bulb", "wall_in", Vector2(-10, 6), "brute")
	cast("raider", "blast_charge", Vector2(-4.5, 6.5), "brute")
	cast("toad", "bile", Vector2(0.5, 6.5), "brute")
	cast("burstpod", "nova_ball", Vector2(5.5, 5), "brute")
	cast("warlord", "storm_hex", Vector2(10.5, 7), "archer", 2)
	return {"at": [1.2], "dist": 32.0, "mid": mid + Vector2(0, 2)}


func _zones2() -> Dictionary:
	cast("snapvine", "reveal", Vector2(-8, -1))
	cast("snapvine", "stasis", Vector2(5, -5))
	cast("canopy_ark", "canopy", Vector2(7, 2))
	return {"at": [2.0], "dist": 32.0, "mid": mid}


func _nuke() -> Dictionary:
	cast("marksman", "nuke", Vector2(0, -2), "hulk")
	for i in 14:
		put("shambler", 2, cos(i * 2.4) * sqrt(i) * 1.6, sin(i * 2.4) * sqrt(i) * 1.6 - 2)
	return {"at": [5.0, 9.5, 10.15, 10.8, 12.0], "dist": 34.0}


func foes(n: int, at := Vector2.ZERO) -> void:
	for i in n:
		put("shambler" if i % 4 else "brute", 2, at.x + cos(i * 2.4) * sqrt(i) * 1.1, at.y + sin(i * 2.4) * sqrt(i) * 1.1)


func call_(k: String, at: Vector2, owner := 0) -> void:
	w.players[owner].c.powers.append(k)
	w.players[owner].power_at[k] = 0
	w.sees.fill(255)
	w.power(owner, k, mid + at)


func _powers() -> Dictionary:
	foes(10, Vector2(-9, 0))
	foes(6, Vector2(0, 0))
	foes(10, Vector2(9, 0))
	call_("p_barrage", Vector2(-9, 0))
	call_("p_sunstrike", Vector2(0, 0), 1)
	call_("p_bile_rain", Vector2(9, 0), 1)
	return {"at": [0.25, 0.65, 1.5], "dist": 32.0}


func _powers2() -> Dictionary:
	foes(16, Vector2(-7, 0))
	call_("p_sunbeam", Vector2(-7, 0), 1)
	call_("p_repair", Vector2(9, 0))
	for i in 5:
		put("archer", 0, 6 + i * 1.5, 1)
	return {"at": [0.4, 2.0], "dist": 34.0}


func _pods() -> Dictionary:
	call_("p_wolves", Vector2(-6, 0))
	call_("p_gunships", Vector2(6, -2))
	call_("p_moss", Vector2(5, 6), 1)
	return {"at": [0.35, 0.5, 0.9], "dist": 32.0}


## One effect from close by.
func _close() -> Dictionary:
	var m := put("howitzer", 0, -4, 0)
	m.mirage = true
	var c := put("howitzer", 0, 0, 0)
	c.buffs["cloak"] = {"until": 9999, "v": 1, "by": 0}
	c.energy = 200.0
	put("howitzer", 0, 4, 0)
	return {"at": [0.5], "dist": 15.0}


func _states() -> Dictionary:
	var i := 0
	for name: String in ["stun", "lift", "stasis", "jam", "fungus_hold", "slow", "stim", "rush", "boost", "charging", "corrode", "plague", "melt", "heal", "control", "fear", "barrier", "dewfall"]:
		var u := put(["howitzer", "archer", "rhino", "thornblade"][i % 4] if name != "stim" else "archer", 0, (i % 6 - 2.5) * 3.4, (i / 6 - 1) * 4.2)
		u.buffs[name] = {"until": w.tick + 400, "v": 0.001, "by": 0}
		if name in ["barrier", "dewfall"]:
			u.extra = 100.0
		i += 1
	return {"at": [1.0], "dist": 24.0}


func _states2() -> Dictionary:
	var a := put("archer", 0, -8, -2)
	a.buffs["cloak"] = {"until": 9999, "v": 1, "by": 0}
	a.energy = 200.0
	var b := put("rhino", 0, -5, -2)
	b.buffs["cloak"] = {"until": 9999, "v": 1, "by": 0}
	b.energy = 200.0
	put("nightthorn", 0, -2, -2)
	var m := put("howitzer", 0, 1, -2)
	m.mirage = true
	put("fern_shade", 0, 4, -2)
	var c := put("mechanic", 0, 7, -2)
	c.carry = 5
	var g := put("mechanic", 0, 8.5, -2)
	g.carry = 4
	g.carry_gas = true
	cast("marksman", "snipe", Vector2(-7, 2), "rhino")
	cast("cruiser", "yamato", Vector2(-2, 2), "hulk")
	cast("kite_bloom", "lift", Vector2(3, 2.5), "brute")
	var r := put("rover", 0, 8, 6)
	var t := put("hulk", 2, 8, 2)
	t.hp = 4000.0
	t.hp_max = 4000.0
	r.buffs["locking"] = {"until": w.tick + 300, "v": t.id, "by": 0}
	for o: RefCounted in w.units:
		if o.kind == "hulk":
			o.cds.fill(99.0)
	return {"at": [1.2], "dist": 24.0, "mid": mid + Vector2(0, 2)}


func _eggs() -> Dictionary:
	for i in 3:
		var u := put(["snapper", "quillback", "wolf"][i], 0, -9 + i * 2.6, -3)
		u.energy = 200.0
		w.add_buff(u, "egg", 20.0)
	for i in 4:
		var u := put(["thornblade", "ironbark", "dew_lens", "elder_bloom"][i], 1, i * 3.0 - 0.5, -3)
		w.add_buff(u, "egg", 3.6 - i * 0.5)
	for i in 4:
		var b: RefCounted = w.raise(i % 2, ["archer_range", "citadel", "kennel", "spore_house"][i], mid + Vector2(-9 + i * 6, 4))
		b.built = 0.45
		b.hp = b.hp_max * 0.5
	return {"at": [1.0], "dist": 28.0}


func _bars() -> Dictionary:
	var i := 0
	for k: String in ["archer", "thornblade", "howitzer", "ironbark", "rhino", "bulb", "wolf", "cruiser"]:
		var u := put(k, i % 2, (i - 3.5) * 2.7, -2)
		u.hp *= 1.0 - i * 0.12
		u.shield *= 0.6
		u.energy = u.energy_max * 0.7
		u.hit_tick = w.tick
		i += 1
	var b: RefCounted = w.raise(0, "archer_range", mid + Vector2(-5, 4))
	b.built = 0.6
	b.hp = b.hp_max * 0.6
	put("spore_house", 1, 4, 4).hp *= 0.5
	board.fx.bars.all = true
	return {"at": [0.2], "dist": 22.0}


func _moss() -> Dictionary:
	put("great_den", 0, -3, 0).born = -900
	put("brood_pit", 0, 7, -3).born = -900
	put("rhino", 0, 3, 3)
	put("wolf", 0, 5, 2)
	put("quillback", 0, 1, 5)
	return {"at": [2.6], "dist": 34.0}


func _fields() -> Dictionary:
	put("glass_bud", 1, -5, 0)
	put("glass_bud", 1, 3, 2)
	put("glass_bud", 1, 1, -6)
	put("spore_house", 1, -2, 0)
	var u := put("bower", 1, 12, 5)
	u.powered = false
	w._renew_grounds()
	board.fx.zones.fields_shown = true
	return {"at": [0.6], "dist": 34.0}


func _morph() -> Dictionary:
	cast("howitzer", "siege", Vector2(-6, -3))
	cast("snapper", "burrow_snapper", Vector2(-2, -3))
	cast("watchpod", "watch", Vector2(1, -3))
	cast("buggy", "to_flamer", Vector2(5, -3))
	return {"at": [0.6, 1.4, 3.2], "dist": 18.0}


## Who has a clip of his own, a den with its larvae, a train, a tower, and flyers that fall.
func _clips() -> Dictionary:
	put("great_den", 0, -8, -3).larvae = 5
	var car := put("train_car", 2, 0, -6)
	put("tank_train", 2, 5.2, -6)
	put("guard_tower", 0, -1, 1)
	put("ghoul", 2, 3, 3)
	put("whip_worm", 0, 7, 1)
	put("brute", 2, 10, 4)
	put("ambulance", 0, -7, 6)
	put("archer", 0, -6, 7).hp = 10.0
	var eggs := put("snapper", 0, -3, 6)
	w.add_buff(eggs, "egg", 20.0)
	var wreck := put("cruiser", 0, 3, 7)
	_run(1.2)
	w.kill(wreck, null)
	_run(0.05)
	return {"at": [0.1], "done": 0.0, "dist": 30.0}


func _battle() -> Dictionary:
	var ours: Array[String] = ["archer", "wolf", "thornblade", "archer", "quillback", "howitzer", "archer", "ironbark", "skyhawk", "rhino", "dew_lens", "archer"]
	var theirs: Array[String] = ["archer", "thornblade", "wolf", "quillback", "ironbark", "archer", "howitzer", "wolf", "rhino", "slinger", "dew_lens", "shambler"]
	for side in 2:
		var ids: Array = []
		for i in 60:
			var at := mid + Vector2((-1 if side == 0 else 1) * (6.0 + i / 12 * 1.7), (i % 12 - 5.5) * 1.35)
			ids.append(w.spawn((ours if side == 0 else theirs)[(i * 5) % 12], side * 2, w.near_free(at)).id)
		w.command(side * 2, {"c": "order", "units": ids, "o": {"t": "amove", "p": mid}})
	return {"at": [1.5, 2.5, 4.0, 6.0], "dist": 34.0}
