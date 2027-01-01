extends SceneTree
## Every ability and power as one sees it in the game: a strip of moments each, at the game's distance. Runs under xvfb-run:
## xvfb-run -a -s "-screen 0 480x360x24" godot --resolution 480x360 --path . -s tools/spell_shot.gd -- pack=0 map=moor out=<folder> <spell> ...
## No spell named takes all of them; part=1/4 every fourth. at=0.1,0.5 for other moments, in seconds after the order; wide=2 sees twice as far;
## big=2 with twice the resolution: the same, twice as large. foe=1: the enemy casts it, on ours. clip=<seconds> writes each tick of it to <out>/<spell>/ for ffmpeg instead. See docs/spells.md.

const Defs := preload("res://sim/defs.gd")
const DT := 0.05
const AT := Vector2(68.5, 51.5)

# who casts it, if not the first who has it; where he stands and where it goes, from the middle; who is there; how much is seen
const HOW := {
	"nuke": {"from": [-9, 3], "wide": 2.2, "foes": 14}, "leap": {"from": [-4, 1], "to": [1.5, 0]}, "roar": {"from": [0, 0], "wide": 1.7, "near": 3.5},
	"slam": {"from": [-2.5, 0], "to": [1, 0]}, "call_pack": {"from": [0, 0], "near": 5}, "blink": {"from": [-3.5, 1], "to": [3, -1], "foes": 0}, "blink_dark": {"from": [-2.5, 1], "to": [2, -1], "foes": 0},
	"ward": {"from": [0, 0], "friends": 6, "foes": 0, "wide": 1.3}, "canopy": {"from": [0, 0], "friends": 6, "foes": 0, "wide": 1.4}, "timewarp": {"from": [-5, 1], "wide": 1.2, "foes": 8},
	"reveal": {"wide": 1.6}, "scan": {"from": [-60, 10], "wide": 2.6}, "recall": {"from": [-6, -2], "to": [4, 1], "friends": 7, "foes": 0, "wide": 1.8}, "jump": {"from": [-4.5, 2], "to": [4, 0], "foes": 0, "wide": 1.3},
	"stasis": {"from": [-4, 0], "to": [1, 0], "late": true}, "nova_ball": {"from": [-5, 0], "to": [4, 0]}, "defend": {"from": [-4, 0]}, "hatch": {"from": [-2, 0]},
	"shade": {"from": [-3, 0], "to": [3, -1], "foes": 0}, "merge": {"from": [-0.6, 0]}, "stim": {"from": [-3, 0], "friends": 4, "foes": 0}, "stim_heavy": {"from": [-3, 0], "friends": 2, "foes": 0},
	"mirage": {"from": [-3, 0], "friends": 1, "foes": 0}, "barrage": {"from": [-4, 0]}, "boost": {"from": [2, 2], "foes": 0}, "drink": {"from": [-2.5, 2]}, "align": {"from": [-2, 2]}, "watch": {"from": [0, 1.5]}, "unwatch": {"from": [0, 1.5]}, "phase": {"from": [0, 1.5]}, "unphase": {"from": [0, 1.5]}, "jam": {"from": [-4, 1]}, "tumor_spread": {"from": [-3, 0], "to": [0, 0], "foes": 0, "moss": true}, "tumor": {"from": [-1, 0], "to": [0, 0], "foes": 0, "moss": true},
}
const MOMENTS := {
	"stim": [0.15, 0.45, 0.7, 1.0, 2.0, 5.0], "nuke": [1.0, 8.9, 9.7, 10.1, 10.5, 11.2], "slam": [0.3, 0.8, 1.35, 1.5, 1.7, 2.1], "call_pack": [0.5, 2.0, 3.8, 4.1, 4.3, 4.8], "bile": [0.3, 1.3, 2.3, 2.55, 2.75, 3.2],
	"blast_charge": [0.2, 1.0, 1.9, 2.1, 2.3, 2.8], "stasis": [0.3, 1.2, 3.0, 3.8, 4.1, 5.0], "merge": [0.3, 2.0, 4.5, 8.5, 9.1, 9.5], "shade": [0.2, 1.0, 2.0, 4.0, 6.1, 6.5], "jump": [0.5, 1.5, 2.8, 3.1, 3.3, 3.8],
	"siege": [0.8, 1.35, 1.6, 2.1, 3.3, 3.5], "p_barrage": [0.2, 0.5, 1.0, 2.0, 3.5, 5.3], "p_sunstrike": [0.1, 0.25, 0.5, 0.9, 1.5, 2.4], "p_sunbeam": [0.2, 0.6, 2.0, 4.5, 7.8, 8.4], "p_bile_rain": [0.2, 0.6, 1.5, 3.5, 5.8, 6.4], "nova_ball": [0.1, 0.6, 1.3, 1.9, 2.1, 2.4],
	"p_moss": [0.1, 0.3, 0.6, 1.0, 2.0, 4.0], "p_repair": [0.1, 0.3, 0.6, 1.2, 2.5, 4.5], "p_dewfall": [0.1, 0.3, 0.6, 1.2, 2.5, 4.5], "p_daybreak": [0.05, 0.15, 0.3, 0.5, 0.8, 1.5], "p_gunships": [0.05, 0.15, 0.3, 0.5, 0.8, 1.5],
	"p_wolves": [0.1, 0.3, 0.45, 0.6, 0.9, 1.5], "p_stampede": [0.1, 0.3, 0.45, 0.6, 0.9, 1.5], "barrage": [0.2, 0.6, 1.2, 2.5, 4.0, 4.6], "dominate": [0.1, 0.25, 0.5, 1.2, 3.0, 5.0], "plague": [0.1, 0.3, 0.6, 1.5, 4.0, 6.8],
}

const SHOOTS: Array[String] = ["siege", "align", "stim", "stim_heavy", "barrage", "lock_on", "burrow_mine", "burrow_croc", "land", "defend", "to_flamer", "autogun", "sprout", "hatch", "boost"]

var board: Node
var w: RefCounted
var said := {"out": "/tmp/spells", "part": "1/1", "at": "", "wide": "", "foe": "", "clip": "", "map": "moor", "big": "1"}


func _init() -> void:
	var only: Array = []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			said[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			only.append(a)
	Defs.load_all()
	if only.is_empty():
		only = Defs.ABILITIES.keys() + Defs.POWERS.keys()
	var nth := int(said.part.get_slice("/", 0)) - 1
	var of_ := int(said.part.get_slice("/", 1))
	RenderingServer.render_loop_enabled = false
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.set_process_unhandled_input(false)
	board.play.show_all(false)
	DirAccess.make_dir_recursive_absolute(said.out)
	for i in only.size():
		if i % of_ == nth:
			await _show(only[i])
	RenderingServer.render_loop_enabled = true
	quit()


func _fresh() -> void:
	w = board.World.new()
	w.begin({"mission": board.name_of, "commanders": ["marshal", "gardener"], "seed": 1})
	board.world = w
	board.people()
	for u: RefCounted in w.units:
		if not u.structure and u.owner != 3:
			u.hp = 0.0
			u.tag = "dead"
	board.reveal = true
	w.knows.fill(255)
	w.step()
	w.sees.fill(255)
	board.look_now()
	board.look_now()
	board.cam.look_at_place(AT)
	board.units.thrifty = false


func _put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, at if Defs.UNITS[kind].get("air", false) else w.near_free(at))
	u.orders = [{"t": "hold"}]
	u.energy = u.energy_max
	u.born = -100 # so that the Blight does not climb out of the ground first
	return u


func _show(s: String) -> void:
	_fresh()
	var power := s.begins_with("p_")
	var ab: Dictionary = Defs.POWERS[s] if power else Defs.ABILITIES[s]
	var how: Dictionary = HOW.get(s, {})
	var me := 2 if said.foe != "" else 0
	var far := minf(float(ab.get("range", 5.0)), 6.0)
	var a := Vector2(how.get("from", [-far * 0.75, 0.6])[0], how.get("from", [0, 0.6])[1]) if how.has("from") else Vector2(-far * 0.7, 0.6)
	var b := Vector2(how.to[0], how.to[1]) if how.has("to") else Vector2(far * 0.3, 0) if not how.has("from") else Vector2(1.5 if ab.has("aim") else 0.0, 0)
	var seen := AT
	var t: RefCounted = null
	var goal := ""
	match ab.get("aim", ""):
		"enemy":
			goal = {"structure": "blight_hut", "air": "ghoul", "mech_psi": "cruiser", "energy": "warlord", "liftable": "brute"}.get(ab.get("only", ""), "hulk" if s in ["yamato", "yamato_free", "barrage", "snipe"] else "brute")
			if me == 2:
				goal = {"blight_hut": "archer_range", "ghoul": "bat", "cruiser": "howitzer", "warlord": "sporecaller", "hulk": "rhino", "brute": "thornblade"}[goal]
		"ally": goal = "howitzer" if s in ["mirage"] else "archer" if s == "load" else "rhino"
		"unit": goal = "brute" if me == 0 else "archer"
		"own_building": goal = "warren"
	if goal != "":
		var side := me if ab.aim in ["ally", "own_building"] else 2 - me
		t = _put(goal, side, AT + b)
		t.hp_max = 3000.0
		t.hp = 3000.0 if side != me else 1200.0
		t.cds.fill(99.0)
		b = t.pos - AT
	for i in int(how.get("foes", 6)):
		var p := AT + b + Vector2.from_angle(i * 2.4 + 0.5) * (sqrt(i) * 0.8 + float(how.get("near", 0.9 if t != null else 0.3)))
		if t != null and t.r > 1.0:
			break
		if how.get("late", false):
			p += Vector2(5, 0)
		var f := _put(("shambler" if i % 3 else "runner") if me == 0 else ("archer" if i % 3 else "wolf"), 2 - me, p)
		f.cds.fill(99.0)
		f.hp *= 4.0
		f.hp_max *= 4.0
	for i in int(how.get("friends", 0)):
		_put(["archer", "thornblade", "sapper", "wolf"][i % 4] if not s in ["stim", "stim_heavy"] else ("archer" if s == "stim" else "sapper"), me, AT + (b if s in ["recall"] else Vector2.ZERO) + Vector2.from_angle(i * 2.4 + 2.0) * (1.3 + sqrt(i) * 0.8))
	if s == "p_field":
		w.players[0].c = w.players[0].c.duplicate(true)
	if how.has("moss"):
		w.zones.append({"k": "moss", "pos": AT, "r": 8.0, "until": 9999, "from": 0, "team": 0, "owner": 0, "src": 0})
		w._renew_grounds()
	w._fill_buckets()
	w._look()
	w.sees.fill(255)
	_run(0.5)
	w.sees.fill(255)
	if power:
		for f: RefCounted in w.units:
			if s in ["p_repair", "p_dewfall", "p_moss"] and f.owner == 2 and not f.structure:
				_put(["archer", "thornblade", "rhino"][f.id % 3], 0, f.pos)
				f.hp = 0.0
		w.players[0].c = w.players[0].c.duplicate(true)
		w.players[0].c.powers.append(s)
		w.players[0].power_at[s] = 0
		var spot := AT + b
		if s == "p_field":
			for i in 3000:
				spot = AT + Vector2.from_angle(i * 2.4) * sqrt(i)
				if w.place_error(0, "glass_bud", spot.floor()) == "":
					break
		var err: String = w.power(0, s, spot)
		if s == "p_field":
			seen = spot
		if err != "":
			print(s, ": ", err, " at ", spot)
	else:
		var who := ""
		for k: String in Defs.UNITS:
			if s in Defs.UNITS[k].abilities and who == "":
				who = k
		var at: Vector2 = AT + a if t == null or t.r < 1.0 else AT + b + (a - b).normalized() * (t.r + minf(far, 4.0))
		if s == "tumor_spread":
			at = at.floor() + Vector2(0.5, 0.5)
		var u := _put(who, me, at)
		u.face = (b - a).angle() if a != b else 0.0
		if not s in SHOOTS:
			u.cds.fill(99.0)
		for up: String in Defs.UPGRADES:
			w.players[0].ups[up] = 1
		if s == "unload":
			for i in 4:
				w.board(u, _put("archer", me, u.pos))
		if s == "drink":
			u.energy = 10.0
		_run(0.35)
		w.sees.fill(255)
		u.orders.clear()
		if s == "merge":
			var mate := _put(who, me, AT + Vector2(0.9, 0))
			u.orders = [{"t": "cast", "a": "merge", "u": mate.id}]
		else:
			w.begin_cast(u, s, AT + b, t)
			for f: RefCounted in w.units: # a whole squad takes it
				if s in ["stim", "stim_heavy"] and f.kind == who and f.owner == me and f != u:
					w.begin_cast(f, s, f.pos, null)
	board.fx.bars.visible = false
	var cam: Camera3D = board.cam
	var wide := float(said.wide) if said.wide != "" else float(how.get("wide", 1.0))
	cam.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(13.9)) * root.size.y / 900.0 / float(said.big) * wide))
	cam.look_at_place(seen - (Vector2(0, 2.0) if t != null and t.air else Vector2.ZERO))
	var c: float = ab.get("channel", ab.get("fuse", ab.get("time", 0.0) if ab.has("to") else Defs.UNITS[ab.grow].time if ab.has("grow") else 0.0))
	var long: float = ab.get("time", 1.5)
	var when: Array = MOMENTS.get(s, [0.3 * c, 0.85 * c, c + 0.1, c + 0.25, c + 0.5, c + 1.0] if c > 0.0 else [0.1, 0.25, 0.45, 0.8, minf(long * 0.5, 2.5), long + 0.25] if long < 12 else [0.1, 0.2, 0.35, 0.6, 1.0, 2.5])
	if said.at != "":
		when = Array(said.at.split(",")).map(func(x: String) -> float: return float(x))
	if said.clip != "":
		DirAccess.make_dir_recursive_absolute("%s/%s" % [said.out, s])
		for i in int(float(said.clip) * 20.0):
			_run(DT, how.get("late", false))
			(await _take()).save_jpg("%s/%s/%03d.jpg" % [said.out, s, i], 0.94)
		return
	var size := root.size
	var sheet := Image.create_empty(size.x * when.size(), size.y, false, Image.FORMAT_RGB8)
	var was := 0.0
	for i in when.size():
		_run(when[i] - was, how.get("late", false))
		was = when[i]
		sheet.blit_rect(await _take(), Rect2i(Vector2i.ZERO, size), Vector2i(i * size.x, 0))
	sheet.save_jpg("%s/%s.jpg" % [said.out, s], 0.93)
	print(s, " ", when)


func _run(seconds: float, late := false) -> void:
	for i in roundi(seconds / DT):
		w.sees.fill(255)
		if late and w.tick == 75: # they walk into it
			for u: RefCounted in w.units:
				if u.owner == (2 if said.foe == "" else 0) and not u.structure and u.hp > 0.0:
					u.orders = [{"t": "move", "p": AT}]
		w.step()
		board.fx.take(w)
		for part: float in [0.5, 1.0]:
			board.units.show_all(w, part, true, DT / 2.0)
			board.fx.show_all(w, part, true, DT / 2.0)


func _take() -> Image:
	board.fx.show_all(w, 1.0, true, 0.0)
	await process_frame
	RenderingServer.render_loop_enabled = true
	RenderingServer.force_draw(false)
	RenderingServer.render_loop_enabled = false
	var pic := root.get_texture().get_image()
	pic.convert(Image.FORMAT_RGB8)
	return pic
