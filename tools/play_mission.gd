extends "res://tools/opening.gd"
## A mission played by a script, in seconds: godot --headless --path . -s tools/play_mission.gd -- game=freight me=marshal difficulty=normal seed=1 [idle=1] [say=1] [farm=0]
## It builds and trains as tools/opening.gd does, takes camps between the trains, and goes for a train as soon as one is announced.
## idle=1: it does nothing at all. Prints what happened and the worst tick.

var worst := 0.0
var spent := 0.0


func _run() -> void:
	o.merge({"game": "freight", "difficulty": "normal", "idle": "0", "say": "0"})
	for me: String in ORDER:
		if o.me in ["", me]:
			_mission(me)


func _mission(me: String) -> void:
	w = World.new()
	w.begin({"game": o.game, "commanders": [me, "marshal"], "seed": int(o.seed), "difficulty": o.difficulty})
	_reset()
	var most := 0
	while w.state == "playing" and w.tick < 40 * 60 * 20:
		if o.idle != "1" and w.tick % 20 == 0:
			_second(me, w.tick / 20)
		var t0 := Time.get_ticks_usec()
		w.step()
		var t := (Time.get_ticks_usec() - t0) / 1000.0
		spent += t
		worst = maxf(worst, t)
		most = maxi(most, w.units.size())
		for e: Dictionary in w.events:
			if e.e == "say" and o.say == "1":
				print("  %2d:%02d %s   army %d" % [w.tick / 1200, w.tick / 20 % 60, e.text, w.players[0].supply])
	var m: RefCounted = w.mission
	print("== %s %s %s seed %s, %s: %s" % [o.game, me, o.difficulty, o.seed, m.foe.mix, w.state.to_upper()])
	print("  ", m.score)
	print("  ", m.goals(w)[0].map(func(g: Dictionary) -> String: return "%s %s" % [g.text, g.progress]), "  army %d" % w.players[0].supply)
	print("  %.2f ms a tick, worst %.1f, %d units at most, print %d" % [spent / w.tick, worst, most, w.print_of()])


## Where the army goes: to a train that rolls or is announced, home if the base is hit, else to a camp.
func _farm() -> void:
	var us: Array = _army().filter(func(u: RefCounted) -> bool: return u.d.armed or u.d.has("heal"))
	if us.is_empty():
		return
	var mid := Vector2.ZERO
	for u: RefCounted in us:
		mid += u.pos / us.size()
	var goal := Vector2.INF
	var close := INF # the train that is nearest to getting away comes first, the mail only if there is no other
	for m: Dictionary in w.mission.marks(w):
		var at: Vector2 = m.p
		var far := at.x + (0.0 if m.what == "train" else 1000.0)
		if far < close:
			close = far
			goal = Vector2(100.0 if m.what == "gate" else maxf(8.0, at.x - 20.0) if at.x < mid.x + 20.0 and at.distance_to(mid) > 12.0 else at.x, at.y)
	if close > 60.0: # there is time to help at home, if it is more than a few
		for h: RefCounted in w.units:
			if h.owner == 0 and h.structure and h.hit_tick > w.tick - 100 and h.hit_tick > 0 and w.near(h.pos, 12.0, 1).size() > 5:
				goal = h.pos
				break
	if goal == Vector2.INF:
		super()
		return
	var train: RefCounted = null
	for q: Dictionary in w.mission.rolling:
		var u: RefCounted = w.unit(q.id)
		if u != null and w.can_see(0, u) and u.pos.distance_to(mid) < 14.0:
			train = u
	var ids := us.map(func(u: RefCounted) -> int: return u.id)
	if train != null and w.near(train.pos, 9.0, 1).filter(func(f: RefCounted) -> bool: return f.d.armed).size() < 3:
		w.command(0, {"c": "order", "units": ids, "o": {"t": "attack", "u": train.id}})
	else:
		w.command(0, {"c": "order", "units": ids, "o": {"t": "amove", "p": w.reachable(mid, goal)}})
