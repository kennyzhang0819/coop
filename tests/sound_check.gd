extends SceneTree
## godot --headless --path . -s tests/sound_check.gd [-- part=files|play|crowd|page]
## Every sound that is named exists, is as long and as loud as it should be and not shrill; a battle is heard, in measure; a swarm is one bed
## that grows; the sliders work; the sim does not notice. What it is like to listen to, nobody here can say: docs/sound.md.

const Cues := preload("res://view/sound/cues.gd")
const Bank := preload("res://view/sound/bank.gd")
const Sound := preload("res://view/sound/sound.gd")
const Settings := preload("res://view/settings.gd")
const World := preload("res://sim/world.gd")
const Scenes := preload("res://tools/sim_scenes.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	await process_frame
	var part := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("part="):
			part = a.substr(5)
	if part in ["", "files"]:
		files()
	if part in ["", "crowd"]:
		crowd()
	if part in ["", "page"]:
		await page()
	if part in ["", "play"]:
		await play()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)


func files() -> void:
	Bank.open()
	var facts: Dictionary = World.Defs.read("res://art/sound/sounds.json")
	var named := {}
	for d: Dictionary in [Cues.LIMITS, Cues.SAYS, Cues.PLAIN, Cues.OWN, Cues.BLOWS, Cues.STEPS, Cues.AREAS, Cues.WIND] + Cues.SKILLS.values() + Cues.WINDS.values():
		for k: Variant in (d.keys() if d == Cues.LIMITS else d.values()):
			named[k] = true
	for q: Array in Cues.ARMS + Cues.LANDS:
		named[q[1]] = true
	for k: String in ["ui_take", "ui_buy", "won", "lost", "low_health", "die_boss", "gate_burst", "h_fall", "r_fall", "u_fall", "h_rise", "r_rise", "u_rise", "drop", "blink", "h_land", "u_cap", "slam", "bed_swarm1", "bed_swarm2", "bed_swarm3", "bed_clash", "bed_fire", "bed_wind"]:
		named[k] = true
	named.erase("")
	var gone: Array = named.keys().filter(func(k: String) -> bool: return not Bank.all.has(k))
	ok(gone.is_empty(), "every sound that is named is there %s" % [gone])
	var wrong: Array = []
	for cue: String in Bank.all:
		for i in Bank.all[cue].size():
			var s: AudioStreamWAV = Bank.all[cue][i]
			var f: Dictionary = facts.get("%s_%d" % [cue, i], {})
			if f.is_empty() or absf(s.get_length() - f.s) > 0.02 or f.sharp > 0.3 or f.peak > -0.9 or f.loud > -10.0 or f.small < -9.0 or (f.onset > 0.06 and cue in ["bow", "gun", "mortar", "boom_s", "boom_m", "boom_l", "claw", "blade", "die_small", "ui_tick", "ui_no"]):
				wrong.append("%s_%d" % [cue, i])
	ok(wrong.is_empty(), "%d sounds: as long as said, no peak too high, none shrill, none late %s" % [facts.size(), wrong])
	var dumb: Array = []
	for k: String in World.Defs.UNITS:
		for w: Dictionary in World.Defs.UNITS[k].w:
			if Cues.hero(k) == "" and Cues.of_look(Cues.ARMS, w.fx) == "" and not w.has("suicide"):
				dumb.append(k + " " + w.fx)
	var m := preload("res://view/sound/music.gd").new()
	root.add_child(m)
	var long: Array = range(3).map(func(i: int) -> float: return m.stream.get_sync_stream(i).get_length() if m.stream != null else 0.0)
	ok(long.all(func(s: float) -> bool: return absf(s - 48.0) < 0.001), "three layers of music, as long as one another %s" % [long])
	m.feel(3.0, 0.0, false)
	ok(m.danger == 0, "calm")
	m.feel(30.0, 20.0, false)
	ok(m.danger == 1, "a fight opens the second")
	m.feel(30.0, 20.0, true)
	ok(m.danger == 2, "a boss the third")
	m.feel(0.0, 0.0, false)
	ok(m.danger == 2, "it does not end with the last blow")
	m._since = 8.0
	m.feel(0.0, 0.0, false)
	ok(m.danger == 0, "but some seconds later")
	m.free()
	ok(dumb.is_empty(), "every weapon has a sound %s" % [dumb])


## The page that plays them all by name.
func page() -> void:
	var g: Control = load("res://scenes/sounds.tscn").instantiate()
	root.add_child(g)
	await process_frame
	ok(g.names.size() == Bank.all.size() + 3 and g._v.playing, "the page for listening plays the first of %d" % g.names.size())
	var was: String = g.names[g.i]
	g.go(1)
	ok(g.names[g.i] != was and g._v.playing, "and the next")
	for n: String in g.names:
		if g.about(n) == "" and n.length() > 7:
			print("      no words for ", n)
	g.free()


func crowd() -> void:
	var was := -99.0
	var falls := 0.0
	var at := []
	for n in [6, 12, 25, 50, 100, 150, 200, 300, 600]:
		var all := 0.0
		for db: float in Sound.swarm(n):
			all += db_to_linear(db) ** 2
		at.append(snappedf(linear_to_db(sqrt(all)), 0.1))
		falls = maxf(falls, was - at[-1])
		was = at[-1]
	ok(falls < 0.5 and at[0] < -15.0 and at[-1] > -1.0, "a swarm grows and grows: %s dB" % [at])


func play() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	board.setup.merge({"ore": "5000", "oil": "5000"}, true)
	root.add_child(board)
	await process_frame
	var s: Node = board.play.sound
	board.set_process(false)
	board.cam.set_process(false)
	var w: RefCounted = board.world
	var mid: Vector2 = w.near_free(Vector2(62, 56))
	board.play.look(mid)
	s.begin()
	for i in 90:
		w.spawn(["shambler", "runner", "shambler", "brute"][i % 4], 2, w.near_free(mid + Vector2(-9 + i % 18, -14 - i / 18))).orders = [{"t": "amove", "p": mid}]
	for i in 30:
		w.spawn(["archer", "archer", "sapper", "howitzer"][i % 4], 0, w.near_free(mid + Vector2(-7 + i % 15, 4 + i / 15)))
	var most := 0
	var cost := 0
	var ticks := 0
	while ticks < 240:
		await process_frame
		for k in 2: # twice as fast as real, so that it does not take long
			w.step()
			var t := Time.get_ticks_usec()
			board.play.sound.heard()
			cost += Time.get_ticks_usec() - t
			ticks += 1
			s._time += 0.05
		most = maxi(most, s._voices.filter(func(v: Node) -> bool: return v.playing).size())
	var c: Dictionary = s.counts
	ok(c.get("bow", 0) > 6 and c.get("mortar", 0) > 2 and c.get("die_small", 0) > 4 and c.get("arrow_hit", 0) > 6, "a battle is heard: %s" % [c])
	ok(c.get("bow", 0) < 240 and most <= Sound.VOICES, "in measure: %d voices at most, %d found none" % [most, s.refused])
	ok(s.beds.bed_swarm1.playing or s.beds.bed_swarm2.playing, "the swarm has its bed")
	ok(cost / ticks < 1500, "it costs %d microseconds a tick" % (cost / ticks))
	var n: int = c.get("die_small", 0)
	s.at("die_small", mid + Vector2(60, 0))
	ok(s.counts.get("die_small", 0) == n, "nothing from beyond the picture")
	s._time += 5.0
	s._told("won")
	ok(s._page.any(func(v: AudioStreamPlayer) -> bool: return v.playing and v.stream == Bank.all.won[0]), "what is told is heard wherever one looks")
	Settings.set_to("master", 0.0)
	Sound.loud()
	ok(AudioServer.is_bus_mute(0), "a slider at nothing is silence")
	Settings.set_to("master", 0.8)
	Settings.set_to("effects", 0.5)
	Sound.loud()
	ok(not AudioServer.is_bus_mute(0) and absf(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Effects")) + 12.0) < 0.1, "and half is half")
	Settings.set_to("effects", 0.8)
	var a := Scenes.new("battle", 3)
	var b := Scenes.new("battle", 3)
	for i in 60:
		a.drive()
		a.world.step()
		b.drive()
		b.world.step()
		for e: Dictionary in b.world.events:
			s._one(e) if b.world.unit(e.get("u", 0)) != null else null
	ok(a.world.print_of() == b.world.print_of(), "and the sim does not notice")
