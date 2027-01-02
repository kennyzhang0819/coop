extends SceneTree
## The HUD over one moment of a fight on the painted moor:
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/hud_shot.gd -- pack=0 map=moor [keep=<dir>] <scene>[,tip][,open][,wet=60][,foe_aimed|friend_aimed|ground_aimed]:<out.png> ...
## Scenes: idle one small army house queue build alike spread foe ore crowd mixed (24 of the newest painted kinds) settings keys lost, and a spell in hand: ground line unit far no; a building in hand: fits poor ground_bad too_far again (Shift, the third of three); houses (six, two of them idle) two_hundred (of fourteen kinds) refused; goals; title start sandbox (the page before a game) end pinged wheel allied: the pages, a ping of each kind, the ping in the making, the ally's stock; theirs: spells of both sides on the ground. tip: with a tooltip; open: with a kind
## unfolded; wet: so many ms after it was selected. The land is drawn once a scene and kept in `keep`, the HUD is drawn over it.
## Prints how much of the screen the HUD covers.

const MID := Vector2(96, 36)
## A building in hand: what, and where from the middle of the hall.
const PLACES := {"fits": ["archer_range", Vector2(7, 7)], "poor": ["archer_range", Vector2(7, 7)], "ground_bad": ["archer_range", Vector2(7, 1)], "too_far": ["archer_range", Vector2(17, 8)],
	"again": ["counting_house", Vector2(8, 7)]}
## A spell in hand: who casts it, where he stands, what, where the pointer is (both from MID).
const SPELLS := {
	"ground": ["hacker", Vector2(-3, 1), "corrode", Vector2(4.5, -2.5)],
	"line": ["", Vector2(-4, 3), "nova_ball", Vector2(5.5, -2.5)],
	"unit": ["marksman", Vector2(-3, 2), "snipe", null],
	"far": ["hacker", Vector2(-9, 2), "corrode", Vector2(9, -3.5)],
	"no": ["marksman", Vector2(-3, 2), "snipe", Vector2.INF],
}

var board: Node
var play: Node
var world: RefCounted
var ours: Array = []
var hall := 0
var keep := ""
var back := TextureRect.new()
var crowd: Array = []


func _init() -> void:
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	board.setup.ally = "gardener" # for `allied`, and the two sides of a fight
	root.add_child(board)
	await process_frame
	play = board.play
	world = board.world
	board.set_process(false)
	board.cam.set_process(false)
	board.cam.usual()
	var jobs: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("keep="):
			keep = a.substr(5)
		elif a.ends_with(".png"):
			jobs.append(a)
	_fight()
	var under := CanvasLayer.new()
	under.layer = 4
	root.add_child(under)
	under.add_child(back)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for a: String in jobs:
		var q := a.get_slice(":", 0).split(",")
		_select(q[0])
		await _land(q[0])
		_select(q[0])
		play.hud.visible = not "clean" in q
		if not q[0] in SPELLS and not q[0] in PLACES:
			play.orders.mouse = Vector2(root.size) * Vector2(0.5, 0.35)
		var was: Dictionary = play.hud.over.loud
		play.hud.over.clear()
		play.hud.over.loud = was if q[0] in ["train", "bosses"] else {}
		if not q[0] in ["idle", "pinged"]:
			play.hud.tell("Your ally is under attack", play.Brush.icon("shelter"), play.Brush.WARN, MID)
		for i in 3:
			play.hud.stale()
			play.hud.update(0.0)
			await process_frame
		var wet := 400
		for o in q:
			if o.begins_with("wet="):
				wet = int(o.substr(4))
		if play.select.ids.is_empty(): # the ink of who was selected before has dried
			play.hud._gone = -9999
			play.hud._born = -99999
			play.hud.update(0.0)
		if "_born" in play.hud and not play.select.ids.is_empty():
			play.hud._born = Time.get_ticks_msec() - wet
			play.hud._splash = play.hud._born
			play.hud.update(0.0)
		match q[0]:
			"allied", "camp":
				for part: Control in play.hud._parts:
					for s: Dictionary in part.spots:
						if s.id == {"allied": "ally"}.get(q[0], "camp"):
							play.orders.mouse = s.r.get_center()
				play.hud.stale()
				for i in 3:
					play.hud.update(0.0)
					await process_frame
			"wheel":
				play.words.press(Vector2(root.size) * Vector2(0.5, 0.35), MID)
				play.words._since -= 500
				play.orders.mouse += Vector2(root.size.x * 0.04, 0)
				play.words.update()
				await process_frame
			"pinged", "train", "marks":
				for p: Dictionary in play.pings:
					p.t = Time.get_ticks_msec() - 700
				play.words._marks.layer = 5 # over the picture of the land
				play.words.update()
				play.hud.minimap._dots.queue_redraw()
				await process_frame
		if "open" in q:
			for s: Dictionary in play.hud.panel.spots:
				if s.id.begins_with("u"):
					play.orders.mouse = s.r.get_center()
			for i in 3:
				play.hud.stale()
				play.hud.update(0.0)
				await process_frame
		if "tip" in q: # on the last square of the card, and a power
			for part: Control in play.hud._parts:
				for s: Dictionary in part.spots:
					if s.id in ["stim", "snipe", "archer", "motor_pool"]:
						play.orders.mouse = s.r.get_center()
			play.hud.stale()
			play.hud.update(0.0)
			await process_frame
		var arrow := TextureRect.new()
		if q.has("foe_aimed") or q.has("friend_aimed") or q.has("ground_aimed"): # an attack in hand, with the pointer over one of them
			play.orders.take_aim({"t": "amove"})
			var of := "brute" if q.has("foe_aimed") else "howitzer"
			var b: Vector3 = play.select.body(world.units.filter(func(u: RefCounted) -> bool: return u.kind == of and play.select.in_sight(u))[0])
			play.orders.mouse = Vector2(b.x, b.y) if not q.has("ground_aimed") else Vector2(root.size) * Vector2(0.5, 0.66)
			play.pointer.update(play.orders.target(play.orders.mouse))
			arrow.texture = play.pointer.picture(play.pointer.shape, roundi(play.hud.scale_of * 34))
			arrow.position = play.orders.mouse - arrow.texture.get_size() / 2.0
			play.hud.over.add_child(arrow)
			print("  pointer: ", play.pointer.shape)
		if q[0] in SPELLS:
			play.pointer.update(play.orders.target(play.orders.mouse))
			arrow.texture = play.pointer.picture(play.pointer.shape, roundi(play.hud.scale_of * 34))
			arrow.position = play.orders.mouse - arrow.texture.get_size() / 2.0
			play.hud.over.add_child(arrow)
			print("  pointer: ", play.pointer.shape, " ", play.marks.planned.get("state"))
		await _shoot(a.get_slice(":", 1))
		arrow.queue_free()
		print("%-22s %s" % [a.get_slice(":", 0), _covered()])
	quit()


func _shoot(path: String) -> void:
	RenderingServer.render_loop_enabled = true
	await process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	root.get_texture().get_image().save_png(path)


## How much of the land the HUD changes, in per cent of the screen.
func _covered() -> String:
	var a := root.get_texture().get_image()
	var b: Image = back.texture.get_image()
	a.convert(Image.FORMAT_RGB8)
	b.convert(Image.FORMAT_RGB8)
	var p := a.get_data()
	var q := b.get_data()
	var n := 0
	var all := 0
	for i in range(0, p.size() - 3, 3 * 7): # every seventh
		all += 1
		if absi(p[i] - q[i]) + absi(p[i + 1] - q[i + 1]) + absi(p[i + 2] - q[i + 2]) > 24:
			n += 1
	return "%.1f%%" % (100.0 * n / all)


## The land and who fights on it, with the marks of the selection.
func _land(scene: String) -> void:
	var path := "%s/%s_%dx%d.png" % [keep, scene, root.size.x, root.size.y]
	if keep == "" or not FileAccess.file_exists(path):
		root.disable_3d = false
		back.visible = false
		play.hud.visible = false
		for i in 2:
			board.look_now()
			board.units.show_all(world, 1.0, board.reveal, 0.01)
			board.fx.bars.selected = play.select.has
			board.fx.show_all(world, 1.0, board.reveal, 0.01)
			play.select.them()
			play.marks.draw(0.01)
			play.signs.update()
			await process_frame
		if keep == "":
			path = "user://hud_ideas.png"
		await _shoot(path)
		play.hud.visible = true
	board.look_now()
	board.look_now()
	back.texture = ImageTexture.create_from_image(Image.load_from_file(path))
	back.visible = true
	root.disable_3d = true


func _put(kind: String, n: int, at: Vector2, owner: int, wide := 4) -> Array:
	var out: Array = []
	for i in n:
		out.append(world.spawn(kind, owner, world.near_free(at + Vector2(i / wide * -1.6, (i % wide) * 1.7))).id)
	return out


func _fight() -> void:
	play.orders.mouse = Vector2(root.size) * Vector2(0.5, 0.35)
	board.reveal = true
	world.players[0].ore = 685.0
	world.players[0].gas = 240.0
	for i in 40:
		world.step()
	ours = _put("archer", 12, MID + Vector2(-5, -3), 0) + _put("sapper", 4, MID + Vector2(-3, -5), 0, 2) + _put("howitzer", 3, MID + Vector2(-10.5, -3), 0, 3) \
		+ _put("ambulance", 2, MID + Vector2(-9, 2), 0) + _put("marksman", 2, MID + Vector2(-8, 4), 0, 2) + _put("thunderer", 1, MID + Vector2(-9, -6), 0)
	var friends := _put("thornblade", 4, MID + Vector2(0, 2.5), 1)
	var foes := _put("brute", 4, MID + Vector2(9, -3), 2) + _put("shambler", 14, MID + Vector2(7, -5), 2, 7) + _put("slinger", 4, MID + Vector2(12, -3), 2)
	world.spawn("gun_locker", 0, MID + Vector2(-44, -14))
	world.players[0].ore = 1900.0
	world.players[0].gas = 800.0
	for i in 20:
		world.step()
	world.players[0].ore = 685.0
	world.players[0].gas = 240.0
	world.players[0].ups["stim"] = 1
	world.command(0, {"c": "order", "units": ours, "o": {"t": "amove", "p": MID + Vector2(3, 0)}})
	world.command(1, {"c": "order", "units": friends, "o": {"t": "amove", "p": MID + Vector2(6, 0)}})
	world.command(2, {"c": "order", "units": foes, "o": {"t": "amove", "p": MID + Vector2(-5, 0)}})
	for i in 64:
		world.step()
		board.fx.take(world)
		play.heard()
		board.units.show_all(world, 1.0, true, 0.05)
		board.fx.show_all(world, 1.0, true, 0.05)
	var h: RefCounted = world.spawn("archer_range", 0, MID + Vector2(4.5, -7.5))
	hall = h.id
	h.rally = MID + Vector2(0, -4)
	h.hp = 762.0
	world.step()
	world.players[0].ore = 1900.0
	for k: String in ["archer", "archer", "sapper", "archer"]:
		world.command(0, {"c": "train", "b": [hall], "k": k})
	h.queue[0].t = h.queue[0].total * 0.62
	h.queue[1].t = h.queue[1].total * 0.35
	world.players[0].ore = 685.0
	board.units.show_all(world, 1.0, true, 0.05)
	# a game that has been going for a while
	world.players[0].power_at = {"p_gunships": 0, "p_standard": world.tick + 20 * 42, "p_barrage": 0, "p_daybreak": world.tick + 20 * 133}
	world.tick += 20 * 760
	for k: String in world.players[0].power_at:
		if world.players[0].power_at[k] > 0:
			world.players[0].power_at[k] += 20 * 760
	ours = ours.filter(func(id: int) -> bool: return world.unit(id) != null)
	var sel: RefCounted = play.select
	sel.put(ours.filter(func(id: int) -> bool: return world.unit(id).kind in ["archer", "sapper"]))
	sel.set_group(1, false, false)
	sel.put(ours.filter(func(id: int) -> bool: return world.unit(id).kind == "howitzer"))
	sel.set_group(2, false, false)
	sel.put([hall])
	sel.set_group(4, false, false)
	play.look(MID)
	play.news.clear()


var _mage := {}


func _spell(scene: String) -> void:
	var q: Array = SPELLS[scene]
	if not _mage.has(scene):
		for id: int in _mage.values():
			world.unit(id).pos = Vector2(6, 6)
		var kind: String = q[0]
		if kind == "":
			kind = world.Defs.UNITS.keys().filter(func(k: String) -> bool: return q[2] in world.Defs.UNITS[k].get("abilities", []))[0]
		var u: RefCounted = world.spawn(kind, 0, world.near_free(MID + q[1]))
		u.energy = 150.0
		_mage[scene] = u.id
		board.units.show_all(world, 1.0, true, 0.05)
	play.select.put([_mage[scene]])
	play.orders.take_aim({"t": "cast", "a": q[2]})
	var p: Vector2 = MID + (q[3] if q[3] is Vector2 and q[3] != Vector2.INF else Vector2.ZERO)
	play.orders.mouse = board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))
	if q[3] == null or q[3] == Vector2.INF:
		var of := "brute" if q[3] == null else "howitzer"
		var b: Vector3 = play.select.body(world.units.filter(func(o: RefCounted) -> bool: return o.kind == of and play.select.in_sight(o))[0])
		play.orders.mouse = Vector2(b.x, b.y)


func _building(scene: String) -> void:
	var at: Vector2 = play.select.halls()[0].pos
	play.look(at + Vector2(8, 3))
	play.select.put([])
	world.players[0].ore = 105.0 if scene == "poor" else 685.0
	if scene == "again" and not _mage.has("again"):
		_mage["again"] = 0
		world.players[0].ore = 2000.0
		for p: Vector2 in [Vector2(4, 11), Vector2(4, 7)]:
			print("  built: ", world.command(0, {"c": "build", "k": "counting_house", "p": at + p}))
		board.units.show_all(world, 1.0, true, 0.05)
	play.orders.take_aim({"t": "build", "k": PLACES[scene][0]})
	var p: Vector2 = at + PLACES[scene][1]
	play.orders.mouse = board.cam.unproject_position(Vector3(p.x, board.ground.height_at(p), p.y))


func _select(scene: String) -> void:
	play.card.page = ""
	play.hud.menu.open(false)
	play.hud.Keys.use(false, false)
	play.orders.quit_aim()
	if scene in PLACES:
		_building(scene)
		return
	play.look(MID)
	play.words.away()
	if scene in SPELLS:
		_spell(scene)
		return
	var of := func(k: String) -> int: return ours.filter(func(id: int) -> bool: return world.unit(id).kind == k)[0]
	match scene:
		"theirs":
			play.select.put([])
			if not _mage.has("theirs"):
				for o: int in [2, 0]:
					var u: RefCounted = world.spawn("hacker", o, MID + Vector2(-12 if o == 0 else 14, 8))
					_mage["theirs"] = u.id
					for q: Array in [["bile", 1.0], ["blast_charge", 5.5], ["storm", 9.0]]:
						world._effect(u, q[0], MID + Vector2(-9 if o == 0 else 6, q[1]), null)
				for i in 10:
					world.step()
					board.fx.take(world)
					board.fx.show_all(world, 1.0, true, 0.05)
		"idle":
			play.select.put([])
		"one":
			play.select.put([of.call("archer")])
		"tank":
			play.select.put([of.call("howitzer")])
		"army":
			play.select.put(ours)
		"house":
			play.select.put([hall])
		"small": # eleven of three kinds
			var n := {"archer": 6, "marksman": 2, "howitzer": 3}
			play.select.put(ours.filter(func(id: int) -> bool:
				var k: String = world.unit(id).kind
				n[k] = n.get(k, 0) - 1
				return n[k] >= 0))
		"queue":
			for i in 5 * 2 - world.unit(hall).queue.size():
				world.unit(hall).queue.append(world.unit(hall).queue[2].duplicate())
			play.select.put([hall])
		"settings", "keys", "controls", "controls_wasd", "mouse", "keys_places", "keys_wasd", "swapped", "paused":
			play.hud.menu.open(true)
			play.hud.Settings.wasd = scene in ["keys_wasd", "controls_wasd"]
			play.hud.Keys.use(scene in ["keys_wasd", "controls_wasd"], scene in ["keys_places", "keys_wasd"])
			if scene != "paused":
				play.hud.menu.turn("keys" if scene.begins_with("keys") or scene == "swapped" else scene.trim_suffix("_wasd"))
			if scene == "swapped":
				play.hud.Keys.reset()
				play.hud.menu.said = play.hud.Keys.bind("amove", "S")
		"lost":
			world.state = "lost"
		"start", "sandbox":
			play.select.put([])
			play.hud.Settings.start.game = "freight" if scene == "start" else ""
			play.hud.menu.greet()
			play.hud.menu.turn("start")
		"train":
			play.select.put(ours)
			play.pings.clear()
			play.mission.heard({"e": "say", "k": "train", "bad": true, "pos": Vector2(174, 70), "text": "A train in 30 seconds, on the upper track"})
			play.pings[-1].t -= 700
			play.hud.over.loud.t = 3.0
		"marks": # one of every mark of a mission
			play.select.put(ours)
			world.mission = load("res://tools/hud/some_marks.gd").of(world)
		"bosses": # two at once, one of them just struck
			play.select.put(ours)
			world.mission = load("res://tools/hud/some_marks.gd").of(world)
			world.mission.holds[1].fights = true
			world.mission.holds[1].merge({"life": 0.35, "hp": 525.0}, true)
			play.hud.bosses.age(0.3)
			play.hud.bosses.age(0.3)
			world.mission.holds[0].merge({"life": 0.5, "hp": 3000.0}, true)
			play.hud.bosses.age(0.05)
			play.hud.over.announce("The Warlord comes", "From the east", "icons/mark_boss", Color("ffc545"))
			play.hud.over.loud.t = 3.0
		"goals":
			play.select.put([hall])
			play.hud.goals.put([{"text": "Stop the trains", "progress": "2/8"}, {"text": "Lose no more than three", "progress": "1/3"}, {"text": "Find the signal box", "state": "done"},
				{"text": "Hold the bridge", "bonus": true, "seconds": 95.0}, {"text": "Blow up the coal store", "bonus": true, "state": "failed"}], [{"text": "The next train", "seconds": 24.0, "bad": true}])
		"school": # the house with the most to learn, one thing known, one on its way
			var best: RefCounted = null
			for k: String in world.Defs.UNITS:
				var d: Dictionary = world.Defs.UNITS[k]
				if d.race == world.players[0].c.race and d.has("structure") and (best == null or d.ups.size() > best.d.ups.size()):
					best = world.spawn(k, 0, MID + Vector2(-5, -5))
			play.select.put([best.id])
			world.players[0].ups[best.d.ups[1]] = 1
			world.command(0, {"c": "research", "b": best.id, "k": best.d.ups[0]})
		"ore_rally":
			var ores: Array = world.units.filter(func(u: RefCounted) -> bool: return u.d.has("resource"))
			ores.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.pos.distance_to(MID) < b.pos.distance_to(MID))
			play.select.put([hall])
			world.unit(hall).rally = ores[0].pos
			world.unit(hall).rally_u = ores[0].id
			play.look(ores[0].pos)
		"hall":
			play.select.put([play.select.halls()[0].id])
		"end":
			play.hud.menu.end("lost")
		"title":
			play.select.put([])
			play.hud.menu.greet()
		"allied", "camp", "wheel":
			play.select.put([])
		"pinged":
			play.select.put([])
			play.pings.clear()
			for o: Array in [[1, "danger", Vector2(6, -2)], [0, "coming", Vector2(-4, 4)], [1, "look", Vector2(60, 20)]]:
				world.players[o[0]].pinged = -99
				var n: int = world.events.size()
				world.command(o[0], {"c": "ping", "k": o[1], "p": MID + o[2]})
				play.words.heard(world.events[n])
				play.pings[-1].t -= 700
		"alike": # one kind only
			play.select.put(ours.filter(func(id: int) -> bool: return world.unit(id).kind == "archer"))
		"spread": # one by one over path, grass and the dark moss under the trees, with a way to go
			for i in ours.size():
				var u: RefCounted = world.unit(ours[i])
				u.pos = MID + Vector2(-16 + i % 8 * 3.4, 2.5 + i / 8 * 2.6)
				u.was = u.pos
			play.select.put(ours)
			for p: Vector2 in [Vector2(-6, 11), Vector2(4, 9)]:
				world.command(0, {"c": "order", "units": ours.slice(0, 3), "o": {"t": "move", "p": MID + p}, "q": true})
			world.command(0, {"c": "order", "units": ours.slice(0, 3), "o": {"t": "amove", "p": MID + Vector2(12, 7)}, "q": true})
		"foe":
			play.select.put([world.units.filter(func(u: RefCounted) -> bool: return u.kind == "brute")[0].id])
		"ore":
			play.select.put([world.units.filter(func(u: RefCounted) -> bool: return u.d.has("resource"))[0].id])
		"houses", "refused":
			if not _mage.has("houses"):
				_mage["houses"] = 0
				var at: Vector2 = play.select.halls()[0].pos
				for q: Array in [["archer_range", 3], ["motor_pool", 0], ["archer_range", 0], ["drill_yard", 2]]:
					var h: RefCounted = world.spawn(q[0], 0, world.near_free(at + Vector2(3 + _mage.size() * 4.5, 12)))
					_mage["house%d" % _mage.size()] = h.id
					world.players[0].ore = 5000.0
					world.players[0].gas = 5000.0
					for i: int in q[1]:
						world.command(0, {"c": "train", "b": [h.id], "k": h.d.makes[i % 2]})
					for i in h.queue.size():
						h.queue[i].t = h.queue[i].total * (0.3 + 0.4 * i) if i < 2 else 0.0
			play.look(play.select.halls()[0].pos + Vector2(8, 5))
			play.select.put(world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and u.structure and not u.d.makes.is_empty() and not u.d.get("hall", false)).map(func(u: RefCounted) -> int: return u.id).slice(-6))
			if scene == "refused":
				world.players[0].ore = 30.0
				world.players[0].gas = 250.0
				play.tell({"c": "train", "b": play.select.ids, "k": "archer"})
		"two_hundred":
			if crowd.is_empty():
				for k: String in ["sun_reed", "skyhawk", "marksman", "bloater", "ghoul", "archer", "howitzer", "thornblade", "raider", "hacker", "flamer", "rover", "bomber", "chopper"]:
					crowd.append_array(_put(k, 15 if k == "archer" or k == "raider" or k == "ghoul" or k == "marksman" else 14, MID + Vector2(-40, -10), 0))
			play.select.put(crowd.slice(0, 200))
			world.players[0].supply = 200.0
			world.players[0].supply_max = 200
		"mixed":
			if crowd.is_empty():
				for k: String in ["sun_reed", "skyhawk", "marksman", "bloater", "ghoul", "archer", "howitzer", "thornblade"]:
					crowd.append_array(_put(k, 3, MID + Vector2(-40, -10), 0))
			play.select.put(crowd)
		"crowd": # far more than fits: eleven kinds, all ten groups
			if crowd.is_empty():
				for k: String in ["raider", "hacker", "flamer", "rover", "skyhawk", "bomber", "cruiser", "chopper"]:
					crowd.append_array(_put(k, 5, MID + Vector2(-40, -10), 0))
			for n in 10:
				play.select.groups[n] = crowd.slice(n * 3)
			play.select.put(ours + crowd)
		"build": # the row of houses over the minimap, with an army in hand
			play.select.put(ours)
			play.card.page = "build"
			play.hud.build.part = 1.0
