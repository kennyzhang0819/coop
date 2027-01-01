extends RefCounted
## A building in hand: whether it may stand where the pointer is, and if not, why, said before one clicks. What is wrong looks wrong in its
## own way: bad ground has red cells, too far shows how far one may, what cannot be paid is amber on good ground. marks3d.gd lends the brush,
## signs.gd writes the reason under it.

const Brush := preload("res://view/hud/brush.gd")
const GROUND: Array[String] = ["Cannot build there", "Not explored"]
const FAR := "Too far from your base"
const AMBER := Color("ffc65a")
const PALE := Color("fff0c8")

var marks: Node3D
var play: Node
var now := {} # what `look` said last, {} while nothing is in hand


func _init(m: Node3D, p: Node) -> void:
	marks = m
	play = p


## {kind, mid, plot, err, state: ok, poor, ground, far or no, bad: [cells], ore, oil: what is missing}
func look(kind: String, mid: Vector2) -> Dictionary:
	var w: RefCounted = play.world
	var d: Dictionary = w.Defs.UNITS[kind]
	var field: bool = d.has("power") # by a power, which asks for no base and no ore
	var out := {"kind": kind, "mid": mid, "plot": w.plot(kind, mid), "state": "ok", "bad": [], "ore": 0, "oil": 0,
		"err": w.place_error(0, kind, mid) if field else w.build_error(0, kind, mid)}
	if out.err == FAR:
		out.state = "far"
	elif out.err != "":
		out.state = "ground" if out.err in GROUND else "no"
	elif not field:
		out.err = w.can_pay(0, d.cost)
		if out.err != "":
			out.state = "poor"
			out.ore = maxi(0, ceili(d.cost[0] - w.players[0].ore))
			out.oil = maxi(0, ceili(d.cost[1] - w.players[0].gas))
	if out.state == "ground":
		var r: Rect2i = out.plot
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				if not _good(x, y):
					out.bad.append(Vector2i(x, y))
	return out


## Where one may build by the bases: [place, how far].
func bases() -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	for b: RefCounted in w.units:
		if b.owner == 0 and b.hp > 0.0 and b.built >= 1.0 and (b.d.get("hall", false) or b.tag == "node"):
			out.append([b.pos, float(w.Defs.RULES.build_near if b.tag != "node" else w.Defs.RULES.build_near_node)])
	return out


func draw(kind: String, mid: Vector2) -> void:
	now = look(kind, mid)
	var w: RefCounted = play.world
	var d: Dictionary = w.Defs.UNITS[kind]
	var far: bool = now.state == "far"
	var plot: Rect2i = now.plot
	if d.race == "plants":
		marks._fields()
	if d.has("power"):
		marks._circle(mid, d.power, 0.12, Color(Brush.SHIELD, 0.9))
	elif not d.get("hall", false):
		_allowed(bases(), mid, far)
		if d.race == "beasts":
			for y in range(plot.position.y - 9, plot.end.y + 9):
				for x in range(plot.position.x - 9, plot.end.x + 9):
					if not plot.has_point(Vector2i(x, y)) and w.on_moss(Vector2(x + 0.5, y + 0.5)):
						marks._cell(x, y, Color(0.75, 0.4, 0.95, 0.28 if far else 0.16))
	for b: RefCounted in w.units: # what was placed a moment ago is still low: its plot is taken
		if b.owner < 2 and b.structure and b.built < 1.0 and b.hp > 0.0 and b.pos.distance_to(mid) < 30.0:
			var r := Rect2(w.plot(b.kind, b.pos))
			marks._quad(r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y), Color(PALE, 0.16))
			marks._edge(r, Color(PALE, 0.75))
	var tone: Color = {"ok": marks.GO, "poor": AMBER, "far": marks.HIT, "ground": marks.HIT, "no": marks.HIT}[now.state]
	for y in range(plot.position.y, plot.end.y):
		for x in range(plot.position.x, plot.end.x):
			var c := Color(tone, 0.3)
			if now.state == "ground":
				c = Color(marks.CELL_BAD, 0.7) if Vector2i(x, y) in now.bad else Color(PALE, 0.22)
			elif far:
				c = Color(PALE, 0.22)
			marks._cell(x, y, c)
	marks._edge(Rect2(plot), Color(tone, 0.9))
	marks._ghost(kind, mid, {"ok": 1, "poor": 2, "ground": 3}.get(now.state, 0))


func clear() -> void:
	now = {}


## One outline round all of it, clearer and with a thread to its nearest edge when one is beyond it.
func _allowed(list: Array, mid: Vector2, far: bool) -> void:
	var tone := Color(marks.GO, 0.95 if far else 0.5)
	var best := Vector2.INF
	for q: Array in list:
		var n := int(q[1] * 9.0)
		for i in n:
			var a := Vector2.from_angle(TAU * i / n)
			var b := Vector2.from_angle(TAU * (i + 1) / n)
			var on: Vector2 = q[0] + (a + b) / 2.0 * q[1]
			if list.any(func(o: Array) -> bool: return o != q and o[0].distance_to(on) < o[1]):
				continue
			var wide: float = (0.16 if far else 0.1) * (1.0 + 0.3 * sin(TAU * i / n * 3.0) + 0.2 * sin(TAU * i / n * 7.0 + 1.0))
			marks._quad(q[0] + a * q[1], q[0] + b * q[1], q[0] + b * (q[1] - wide), q[0] + a * (q[1] - wide), tone)
			marks._quad(q[0] + a * (q[1] - wide), q[0] + b * (q[1] - wide), q[0] + b * (q[1] - 0.9), q[0] + a * (q[1] - 0.9), Color(tone, tone.a * 0.16))
		var e: Vector2 = q[0] + (mid - q[0]).limit_length(q[1])
		if e.distance_to(mid) < best.distance_to(mid):
			best = e
	if far and best != Vector2.INF:
		marks._thread(mid, best, 0.08, Color(marks.GO, 0.9))


## Whether one cell alone is good ground.
func _good(x: int, y: int) -> bool:
	var w: RefCounted = play.world
	if not w.inside_map(Vector2i(x, y)):
		return false
	var i: int = x + y * w.size.x
	return w.blocked[i] == 0 and w.land[i] in [w.LOW, w.HIGH] and w.knows[i] != 0
