extends SceneTree
## godot --headless --path . -s tests/marks_check.gd
## What a mission marks: waves as one dot each, bosses and places in three states, on the minimap and over the land; and the fog of the minimap.

const Some := preload("res://tools/hud/some_marks.gd")
const Brush := preload("res://view/hud/brush.gd")

var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	root.size = Vector2i(1280, 720)
	board.open("moor")
	board.set_process(false)
	var w: RefCounted = board.world
	var play: Node = board.play
	var map: Control = play.hud.minimap
	w.mission = Some.of(w)
	for i in 4:
		play._process(0.05)
		await process_frame
	ok(["boss", "goal", "bonus"].all(func(k: String) -> bool: return Brush.tex("icons/mark_" + k) != null and map.MARK.has(k)), "each has its picture")
	var waves: Array = play.mission.waves()
	ok(waves.size() == 2 and waves[0].n == 15 and waves[1].n == 5, "one dot for a wave, in however many handfuls it comes; two from two sides are two")
	var groups: Array = w.mission.foe.groups
	var who: RefCounted = w.unit(groups[0].ids[0])
	ok(play.mission.waves_.holds(who.id), "it stands for its bodies")
	w.tick += 100
	ok(play.mission.waves()[0].since == waves[0].since, "and is new only once")
	who.hit_tick = w.tick
	w.tick += 1
	ok(play.mission.waves()[1].n == 4 and not play.mission.waves_.holds(who.id), "who fights has a dot of his own")
	for id: int in groups[0].ids:
		w.unit(id).fire_tick = w.tick
	w.tick += 1
	ok(play.mission.waves().size() == 1, "and when they all do, that of the wave goes")
	w.tick += 200
	for id: int in groups[0].ids:
		w.unit(id).pos = w.unit(groups[1].ids[0]).pos + Vector2(0, -12)
	ok(play.mission.waves().size() == 1 and play.mission.waves()[0].n == 20, "two that come together become one")
	groups[0].k = 1
	w.tick += 1
	ok(play.mission.waves()[0].n == 15, "guards have none")
	groups[0].k = 0
	var places: Array = play.mission.places()
	ok(places.map(func(m: Dictionary) -> String: return m.k + " " + m.state) == ["boss on", "boss waits", "goal done", "goal on", "goal waits", "bonus on"], "bosses, places, the bell, a nest, a feeder: each in its state")
	ok(map.tint_of("on") == Color.WHITE and map.tint_of("done").v < map.tint_of("waits").v, "what counts is bright, what is done the dullest")
	# over the land and at the edge only what counts now
	play.look(Vector2(w.size) * Vector2(0.1, 0.1))
	board.look_now()
	for i in 3:
		play._process(0.05)
		await process_frame
	ok(play.words._boxes.size() - play.words._taken().size() == 1, "at the edge only the boss that fights: no wave, no nest, no bell that is well")
	w.mission.more[0].life -= 0.1
	for i in 3:
		play._process(0.05)
		await process_frame
	ok(play.words._boxes.size() - play.words._taken().size() == 2, "and the bell once it is struck")
	for m: Dictionary in w.mission.nests + w.mission.more:
		m.p = Vector2(-5, 9999)
	for i in 3:
		play._process(0.05)
		await process_frame
	ok(true, "marks beyond the map harm nothing")
	# a bar for each boss that fights
	var bar: Control = play.hud.bosses
	var one: Dictionary = w.mission.nests[0]
	ok(bar.shown.size() == 1 and bar.shown[0].name == one.name and bar.shown[0].a == 1.0, "a bar for the boss that fights, none for the one that waits")
	one.life = 0.3
	bar.age(0.05)
	ok(bar.shown[0].life == 0.3 and bar.shown[0].was > 0.5, "what was struck off stays a moment")
	w.mission.nests[1].fights = true
	bar.age(0.05)
	ok(bar.shown.size() == 2 and bar.place(0).end.y < bar.place(1).position.y, "two under one another")
	w.mission.nests[1].fights = false
	bar.age(2.0)
	ok(bar.shown[1].on, "who is out of sight keeps his bar for a while")
	one.alive = false
	bar.age(0.05)
	ok(bar.shown[0].life > 0.0 and not bar.shown[0].on, "who slips away only fades")
	bar.fell(one.id)
	ok(bar.shown[0].life == 0.0, "who falls has nothing left")
	for i in 200:
		bar.age(0.05)
	ok(bar.shown.is_empty(), "and the bars go")
	# what is large is not said small as well
	var over: Control = play.hud.over
	over.clear()
	over.tell("old", "", Color.WHITE, Vector2(50, 50))
	over.announce("Large", "", "", Color.WHITE, Vector2(52, 50))
	over.tell("near", "", Color.WHITE, Vector2(55, 50))
	over.tell("far", "", Color.WHITE, Vector2(100, 50))
	over.tell("nowhere", "", Color.WHITE, Vector2.ZERO)
	ok(over.news.map(func(n: Dictionary) -> String: return n.s) == ["far", "nowhere"], "no note beside a large word about the same place")
	w.mission = null
	bar.age(0.05)
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
