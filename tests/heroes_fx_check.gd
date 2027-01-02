extends SceneTree
## godot --headless --path . -s tests/heroes_fx_check.gd : each skill of the three heroes is drawn by its blow, a swarm that dies in one
## second costs little, a boss, a gate and elites show what they are, nothing is left, and the sim is not touched

const Defs := preload("res://sim/defs.gd")
const KIND := {"hunger": "maul", "regard": "light", "underneath": "spore"}

var failed := 0
var board: Node
var w: RefCounted
var worst := 0.0


func ok(yes: bool, what: String) -> void:
	print("%s  %s" % ["ok  " if yes else "FAIL", what])
	failed += int(not yes)


func _init() -> void:
	Defs.load_all()
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.mode = "stand"
	board.setup.yard = "1"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	for who: String in KIND:
		hero(who)
	swarm()
	print("all good" if failed == 0 else "%d failed" % failed)
	quit(1 if failed > 0 else 0)


func begin(who: String) -> RefCounted:
	board.setup.me = who
	board.open("last_gate")
	w = board.world
	board.play.show_all(false)
	board.reveal = true
	w.knows.fill(255)
	play(3)
	var h: RefCounted = w.mission.it(w)
	board.cam.look_at_place(h.pos)
	return h


func hero(who: String) -> void:
	var h := begin(who)
	for k: String in ["q", "w", "e", "r"]:
		var to: Vector2 = w.near_free(h.pos + Vector2(3, 0))
		for i in 6:
			put("shambler", 2, to + Vector2.from_angle(i) * 1.2)
		play(2)
		var was := drawn()
		var said: String = w.mission.skill(w, k, to)
		play(20)
		ok(said == "" and drawn() - was > 12, "%s %s is drawn: %d pieces %s" % [who, k, drawn() - was, said])
	play(20 * 9)
	var foe := put("shambler", 2, h.pos + Vector2(1.5, 0))
	w.events.clear()
	w.kill(foe, h)
	var m: Array = board.fx.hordes.manner(w.events.filter(func(e: Dictionary) -> bool: return e.e == "die")[0])
	ok(not m.is_empty() and m[0] == KIND[who], "%s leaves them in its own way" % who)


## Fifty in the air and on the land within a second.
func swarm() -> void:
	var h := begin("hunger")
	for round_ in 2:
		var them: Array = []
		for i in 50:
			them.append(put("shambler", 2, h.pos + Vector2.from_angle(i * 2.4) * (2.0 + 0.6 * sqrt(i))))
		play(3)
		worst = 0.0
		for i in 10:
			for u: RefCounted in them.slice(i * 5, i * 5 + 5):
				w.kill(u, h)
			seen()
			w.events.clear()
		print("note  fifty deaths in ten frames: at most %.2f ms a frame, %d bodies fly" % [worst, board.fx.hordes.count()])
		ok(board.fx.hordes.count() > 3 and board.fx.hordes.count() <= 16, "some are thrown, and not too many")
		ok(worst < 20.0, "and it is cheap enough")
		play(20 * 5)
	ok(board.fx.hordes.count() == 0, "nothing is left of them")
	var i := 0
	var elites: RefCounted = load("res://sim/missions/elites.gd").new()
	elites.d = Defs.read("res://data/missions/stand.json").traits
	for t: String in ["armored", "swift", "exploding", "healer", "shielded", "caller"]:
		elites.add(w, put("shambler", 2, h.pos + Vector2(i * 1.5 - 4, 4)), t)
		i += 1
	play(6)
	ok(board.fx.elites.count() >= 6, "elites wear their traits")
	for kind: String in ["swollen_one", "howler", "gravekite", "tall_one", "bellbreaker", "fort_gate"]:
		var u := put(kind, 1 if kind == "fort_gate" else 2, h.pos + Vector2(6, -3))
		play(2)
		var was := drawn()
		w.events.clear()
		w.kill(u, h)
		seen()
		ok(drawn() - was > 10, "%s does not go quietly: %d pieces" % [kind, drawn() - was])
		play(20)


func drawn() -> int:
	return board.fx.spells.pools().reduce(func(a: int, p: Variant) -> int: return a + (p.ever if not p.held else 0), 0)


func seen() -> void:
	w.sees.fill(255)
	var then := Time.get_ticks_usec()
	board.fx.take(w)
	board.play.hunt.heard()
	var told := Time.get_ticks_usec() - then
	board.units.show_all(w, 1.0, true, 0.05)
	then = Time.get_ticks_usec() - told
	board.fx.show_all(w, 1.0, true, 0.05)
	worst = maxf(worst, (Time.get_ticks_usec() - then) / 1000.0)


func play(ticks: int) -> void:
	for i in ticks:
		w.step()
		seen()


func put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, w.near_free(at))
	u.orders = [{"t": "hold"}]
	u.cds.fill(99.0)
	u.born = -100
	return u
