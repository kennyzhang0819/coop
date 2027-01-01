extends SceneTree
## godot --headless --path . -s tests/leaders_check.gd : what the commanders have of their own is drawn, each node one can see has its sign,
## all of it is cleared away, nothing of it touches the sim, and what it costs among 200 units

const Defs := preload("res://sim/defs.gd")
const MID := Vector2(68.5, 51.5)

var failed := 0
var board: Node
var w: RefCounted
var fx: Node3D


func ok(yes: bool, what: String) -> void:
	print("%s  %s" % ["ok  " if yes else "FAIL", what])
	failed += int(not yes)


func _init() -> void:
	Defs.load_all()
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1"
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.cam.set_process(false)
	board.play.show_all(false)
	board.open("moor")
	board.reveal = true
	fx = board.fx
	board.cam.look_at_place(MID)
	marshal()
	shepherd()
	gardener()
	same()
	print("all good" if failed == 0 else "%d failed" % failed)
	quit(1 if failed > 0 else 0)


func begin(who: String, nodes: Variant) -> RefCounted:
	w = board.World.new()
	w.begin({"mission": board.name_of, "commanders": [who, ""], "seed": 3, "nodes": nodes})
	board.world = w
	board.people()
	fx = board.fx
	for u: RefCounted in w.units:
		if not u.structure and not u.d.has("resource"):
			u.hp = 0.0
			u.tag = "dead"
	w.camps.clear()
	w.knows.fill(255)
	run(1)
	var me: RefCounted = w.players[0]
	me.hero_back = 1 << 30
	me.mate_back = 1 << 30
	for k: String in me.c.powers:
		me.power_at[k] = 0
	return me


func put(kind: String, owner: int, at: Vector2) -> RefCounted:
	var u: RefCounted = w.spawn(kind, owner, w.near_free(MID + at))
	u.orders = [{"t": "hold"}]
	u.cds.fill(99.0)
	u.born = -100
	return u


func run(ticks: int) -> float:
	var took := 0.0
	for i in ticks:
		w.sees.fill(255)
		w.step()
		fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		fx.show_all(w, 1.0, true, 0.05)
		took += fx.leaders.took
	return took / ticks


func drawn() -> int:
	return fx.spells.pools().reduce(func(n: int, p: Variant) -> int: return n + (p.ever if not p.held else 0), 0) + fx.puffs.ever


## How many pieces `what` makes, over what goes on anyway.
func makes(what: Callable, ticks := 4) -> int:
	var a := drawn()
	run(ticks)
	var b := drawn()
	what.call()
	run(ticks)
	return drawn() - b - (b - a)


func marshal() -> void:
	var me := begin("marshal", "all")
	var u := put("archer", 0, Vector2(-2, 1))
	u.orders = [{"t": "hold"}]
	ok(makes(func() -> void: w._stripe(u, 2)) > 4 and fx.leaders._ranks.any(func(q: Array) -> bool: return q[0] == u) and fx.leaders._won.size() == 1, "a stripe is won with a moment of its own")
	ok(w.power(0, "p_standard", MID) == "", "the Standard is planted")
	run(20)
	ok(fx.leaders._flags.size() == 1 and fx.leaders._warm.size() == 1, "its banner stands and warms who is near")
	ok(makes(func() -> void: w.deliver(w.nearest_hall(MID, 0), "archer")) > 8 and fx.leaders._mine.is_empty(), "a Hot Landing is drawn")
	var foe := put("brute", 2, Vector2(2, 1))
	fx.leaders.tarred(foe.pos, 1.0)
	w.add_buff(foe, "slow", 3.0, 0.5)
	ok(fx.leaders.holds(foe) == "tar", "tar holds his feet")
	w.hurt(u, 9999.0, foe)
	ok(me.coming.size() == 1, "who fell by the Standard is on his way back")
	run(2)
	ok(fx.leaders._coming.get(0, 0) == 1, "and a light goes up for him")
	w.zones.clear()
	run(2)
	ok(fx.leaders._flags.is_empty(), "the banner goes with the Standard")
	for i in 200:
		var v := put("archer", 0, Vector2.from_angle(i * 2.4) * sqrt(i) * 0.5)
		v.level = 1 + i % 3
	w.power_data(0, "p_standard")
	me.power_at["p_standard"] = 0
	w.power(0, "p_standard", MID)
	run(20)
	var took := run(64)
	print("note  200 with stripes by a Standard: %.3f ms a frame" % took)
	ok(took < 3.0, "two hundred cost little") # an idle machine says 0.6
	ok(fx.puffs_now.dropped == 0 and fx.spells.floor_now.dropped == 0, "and all of it finds room")


func shepherd() -> void:
	var me := begin("shepherd", "all")
	var h := put("pack_alpha", 0, Vector2(-3, 0))
	me.hero = h.id
	run(6)
	ok(fx.leaders._alphas.size() == 1, "prints run round Pack Alpha")
	var was: float = board.units.by_id[h.id].n.scale.x
	me.hero_level = 9
	w._hero_grew(me)
	run(60)
	ok(board.units.by_id[h.id].n.scale.x > was * 1.15, "and he grows while one looks")
	var foe := put("brute", 2, Vector2(3, 0))
	w.power(0, "p_honey", MID + Vector2(3, 0))
	run(20)
	ok(foe.buff("slow") and fx.leaders.holds(foe) == "honey", "honey holds who is in it")
	h.hp = 100.0
	ok(makes(func() -> void: w.hurt(foe, 9999.0, h)) > 10, "a feast is seen")
	var den: RefCounted = w.raise(0, "warren", (MID + Vector2(4, 4)).floor())
	den.built = 1.0
	den.hp = den.hp_max
	me.fallen = 2
	run(2)
	var wolf := put("wolf", 0, Vector2(0, 3))
	var before: int = fx.spells.floor_.ever
	w.hurt(wolf, 9999.0, null)
	run(2)
	ok(me.fallen == 0 and fx.spells.floor_.ever - before >= 5, "the tide breaks out of the den")
	run(20 * 24)
	ok(fx.count().during == 0 and fx.leaders._won.is_empty(), "nothing is left")


func gardener() -> void:
	begin("gardener", "all")
	var bud: RefCounted = w.raise(0, "glass_bud", MID.floor())
	bud.built = 1.0
	bud.hp = bud.hp_max
	w._renew_grounds()
	w._grounds()
	w.recount()
	var u := put("thornblade", 0, Vector2(-2, 2))
	u.shield = 0.0
	var foe := put("brute", 2, Vector2(3, 1))
	foe.buffs.clear()
	run(12)
	ok(fx.leaders._thirsty.has(u) and fx.leaders._gives.size() == 1, "drops rise to who gets his shields back, and the field shows its edge")
	ok(foe.buff("slow") and fx.leaders.holds(foe) == "briar", "briars hold a foe")
	u.shield = u.shield_max
	run(30)
	ok(fx.leaders._thirsty.is_empty() and fx.leaders._gives.is_empty(), "and it is quiet when they are full")
	ok(makes(func() -> void: w.hurt(u, 9999.0, null)) > 3 and u.hp > 0.0, "who is saved is shut in a bud")
	var a: int = fx.leaders._open.size()
	w.cover(u, "bloom", 5.0, 50.0)
	run(2)
	ok(fx.leaders._open.size() == a + 1, "leaves cover who stands under the branches")


## The same game with and without anybody looking.
func same() -> void:
	var ends: Array = []
	for looks: bool in [true, false]:
		begin("shepherd", "all")
		w.players[0].hero_back = w.tick
		for i in 10:
			put("wolf", 0, Vector2(-4, i * 0.5 - 2)).orders.clear()
			put("shambler", 2, Vector2(4, i * 0.5 - 2)).orders = [{"t": "amove", "p": MID}]
		for i in 200:
			w.sees.fill(255)
			w.step()
			if looks:
				fx.take(w)
				board.units.show_all(w, 1.0, true, 0.05)
				fx.show_all(w, 1.0, true, 0.05)
		ends.append(w.units.reduce(func(s: float, u: RefCounted) -> float: return s + u.hp + u.pos.x * 3.0 + u.pos.y, 0.0))
	ok(ends[0] == ends[1], "looking changes nothing in the sim")
