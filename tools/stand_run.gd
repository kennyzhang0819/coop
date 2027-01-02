extends SceneTree
## Last Stand without anybody who plays: godot --headless --path . -s tools/stand_run.gd -- [difficulty=normal] [seed=1] [most=22] [say=1] [waves=1]
## hero=hunger|regard|underneath: tools/hero_bot.gd plays him; still=1: he stands and does nothing; bad=1: somebody's first run, tools/bad_bot.gd; poor=1: another such; careful=0: never goes back to mend.
## try=<file.json>: with those fields of the mission instead. When what falls, how many enemies there are, and what a tick costs.

const World := preload("res://sim/world.gd")
var o := {"difficulty": "normal", "seed": "1", "most": "22", "say": "0", "waves": "1", "each": "60", "hero": "", "try": "", "still": "0", "bad": "0", "careful": "0.3", "poor": "0"}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	var w := World.new()
	var other: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(o["try"])) if o["try"] != "" else {}
	w.begin({"game": "stand", "commanders": [o.hero] if o.hero != "" else [], "seed": int(o.seed), "difficulty": o.difficulty, "waves": float(o.waves), "with": other})
	var m: RefCounted = w.mission
	if m == null:
		quit(1)
		return
	var bot: RefCounted = load("res://tools/%s_bot.gd" % ("bad" if o.bad == "1" else "hero")).new()
	bot.still = o.still == "1" or o.hero == ""
	bot.careful = float(o.careful)
	bot.poor = o.poor == "1"
	var worst := 0.0
	var spent := 0.0
	var empty := 0 # seconds in which the hero has nobody within 20 cells, but for the quiet
	var alive := 0
	var few := 0.0
	while w.state == "playing" and w.tick < float(o.most) * 1200.0:
		if w.tick % 10 == 0:
			bot.think(w)
		var t := Time.get_ticks_usec()
		w.step()
		var took := (Time.get_ticks_usec() - t) / 1000.0
		spent += took
		if w.tick > 20:
			worst = maxf(worst, took)
		if w.tick % 20 == 0 and m.it(w) != null and w.tick > 300 and not m._still_quiet(w.tick / 20):
			var n: int = w.near(m.it(w).pos, 20.0, 1).size()
			alive += 1
			empty += int(n == 0)
			few += n
		for e: Dictionary in w.events:
			if e.e == "say" and o.say == "1":
				print("  %2d:%02d %s" % [w.tick / 1200, w.tick / 20 % 60, e.text])
		if w.tick % (int(o.each) * 20) == 0 and o.say == "1":
			print("  %2d:00  enemies %d  allies %d  gates %s" % [w.tick / 1200, w.units.filter(func(u: RefCounted) -> bool: return u.owner == 2).size(), m.allies.filter(func(id: int) -> bool: return m.alive(w, id)).size(), m.defences(w).map(func(b: Dictionary) -> String: return "%s %d%%" % [b.name.trim_prefix("The ").trim_suffix(" gate"), roundi(b.life * 100)])])
	print("%s seed %s: %s at %d:%02d  killed %d  most %d  %s  %.1f ms worst %.1f" % [o.difficulty, o.seed, w.state, w.tick / 1200, w.tick / 20 % 60, w.players[1].kills, m.stats.most,
		", ".join(m.told.map(func(q: Array) -> String: return "%s %d:%02d" % [q[1].trim_prefix("the ").trim_suffix(" gate"), q[0] / 60, q[0] % 60])), spent / w.tick, worst])
	if m.who != "":
		print("   nobody near for %.1f%% of the time, %.0f on average" % [100.0 * empty / maxi(1, alive), few / maxi(1, alive)])
		print("   %s: killed %d, died %d times, earned %d, cast %d, size %d, bought %s" % [m.who, w.players[0].kills, m.deaths, m.earned, bot.casts, w.players[0].hero_level, ", ".join(bot.bought)])
	if m.who != "":
		print("   least health by the minute: %s" % " ".join(bot.low.keys().map(func(k: int) -> String: return "%d:%d%%" % [k, roundi(bot.low[k] * 100)])))
	quit()
