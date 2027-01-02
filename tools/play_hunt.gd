extends SceneTree
## Plays the hunt by itself: godot --headless --path . -s tools/play_hunt.gd [-- seed=1 difficulty=normal how=push|wait|alone home=1 minutes=20 say=1 boons=b_ring,b_pool]
## push: from stronghold to stronghold, home when a wave is at the Maw; wait: stays at the Maw; alone: the monster without an army. It
## looks at the game twice a second, casts what it can at who is near, and calls whoever it can pay. Worse than a person who aims.

const World := preload("res://sim/world.gd")
var o := {"seed": "1", "difficulty": "normal", "how": "push", "home": "1", "minutes": "20", "say": "1", "boons": ""}
var w: World
var m: RefCounted
var bot := preload("res://tools/hunt_bot.gd").new()


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		o[a.get_slice("=", 0)] = a.get_slice("=", 1)
	w = World.new()
	w.begin({"game": "hunt", "commanders": ["hunger"], "seed": int(o.seed), "difficulty": o.difficulty})
	m = w.mission
	for k: String in o.boons.split(",", false):
		m.offers.push_front([k])
		w.command(0, {"c": "boon", "k": k})
	bot.how = o.how
	bot.home = o.home == "1"
	var falls := 0
	var dry := 0 # seconds in which nobody could be called, for want of ore
	var line := ""
	while w.state == "playing" and w.tick < int(o.minutes) * 1200:
		if w.tick % 10 == 0:
			bot.think(w)
			if bot.told != "":
				_told("takes " + m.BOONS[bot.told].name)
			if w.tick % 20 == 0 and m.d.troops.all(func(t: Dictionary) -> bool: return m.summon_error(w, t) != "") and m.d.troops.any(func(t: Dictionary) -> bool: return m.summon_error(w, t) == "Not enough ore"):
				dry += 1
		w.step()
		for e: Dictionary in w.events:
			if e.e == "say":
				_told(e.text)
				if e.text == "The Hunger has fallen":
					falls += 1
		if w.tick % 1200 == 0:
			line = "  %2d min: size %d, %d health, army %d (%d bodies), %d ore, earned %d, hall %d%%, foes %d" % [w.tick / 1200, w.players[0].hero_level, m.it(w).hp if m.it(w) != null else 0.0, m.counted(w), m.army(w).size(), w.players[0].ore, m.earned, 100.0 * m.hall_of(w).hp / m.hall_of(w).hp_max if m.hall_of(w) != null else 0.0, w._doers.filter(func(u: RefCounted) -> bool: return u.team == 1 and not u.structure).size()]
			if o.say == "1":
				print(line)
	print("%s %s seed %s: %s at %d:%02d, size %d, taken %d of 5, called %d, cast %d, it fell %d times, lost %d, killed %d, spent %d, %d s without ore, boons: %s" % [o.how, o.difficulty, o.seed, w.state, w.tick / 1200, w.tick / 20 % 60, w.players[0].hero_level,
		m.holds.filter(func(q: Dictionary) -> bool: return q.state == "taken").size(), bot.calls, bot.casts, falls, w.players[0].lost, w.players[0].kills, bot.spent, dry, ", ".join(m.taken)])
	quit()


func _told(t: String) -> void:
	if o.say == "1":
		print("    %d:%02d  %s" % [w.tick / 1200, w.tick / 20 % 60, t])
