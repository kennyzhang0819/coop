extends "res://view/hud.gd"
## What the three HUD ideas share (docs/hud-ideas.md): the same state and the same commands as today's HUD, asked for in lists, so that a.gd, b.gd and
## c.gd only say where things lie and how they look. Each draws in draw_panel, draw_card, draw_top and draw_row with the part as its canvas.

const Brush := preload("res://view/hud_ideas/brush.gd")
const Units := preload("res://view/units3d.gd")
const MapPart := preload("res://view/hud_ideas/map.gd")
const OverPart := preload("res://view/hud_ideas/over.gd")
const MenuPart := preload("res://view/hud_ideas/menu.gd")
const GoalsPart := preload("res://view/hud_ideas/goals.gd")

var walls := {} # part -> [Rect2]: where the HUD is, besides what can be pressed
var dull := Color(0.66, 0.66, 0.80, 0.62) # a picture of what cannot be had
var squares := {} # square of the card -> Rect2


class PanelPart extends "res://view/hud_panel.gd":
	func _init(h: CanvasLayer) -> void:
		super(h)

	func _draw() -> void:
		spots.clear()
		hud.walls[self] = []
		hud.draw_panel(self)

	func pick(e: InputEventMouseButton, id: int) -> void:
		_pick(e, id)


class CardPart extends "res://view/hud_card.gd":
	func _init(h: CanvasLayer) -> void:
		super(h)

	func square(i: int) -> Rect2:
		return hud.squares.get(i, Rect2(-99, -99, 1, 1))

	func _draw() -> void:
		spots.clear()
		hud.walls[self] = []
		hud.squares.clear()
		hud.draw_card(self)


class TopPart extends "res://view/hud_top.gd":
	func _init(h: CanvasLayer) -> void:
		super(h)

	func _draw() -> void:
		spots.clear()
		hud.walls[self] = []
		hud.draw_top(self)


func _ready() -> void:
	panel = PanelPart.new(self)
	card = CardPart.new(self)
	minimap = MapPart.new(self)
	top = TopPart.new(self)
	goals = GoalsPart.new(self)
	over = OverPart.new(self)
	menu = MenuPart.new(self)
	_parts = [panel, card, minimap, top, goals, over, menu]
	for c: Control in _parts:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.focus_mode = Control.FOCUS_NONE
		c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		add_child(c)
	get_viewport().size_changed.connect(_lay_out)
	_lay_out()


func _lay_out() -> void:
	view = get_viewport().get_visible_rect().size
	scale_of = clampf(minf(view.x / 1280.0, view.y / 720.0), 0.6, 6.0)
	u = maxf(1.0, floorf(scale_of + 0.01))
	walls.clear()
	place_all()
	for p: Control in _parts:
		p.position = Vector2.ZERO
		p.size = view
		p.lay_out()
		p.queue_redraw()


func solid(p: Vector2) -> bool:
	if not visible:
		return false
	if menu.visible or map_box.has_point(p):
		return true
	for list: Array in walls.values():
		for r: Rect2 in list:
			if r.has_point(p):
				return true
	return not spot_at(p).is_empty()


# --- what an idea says ---

## Sets map_box, and mid_box and card_box as far as they are fixed.
func place_all() -> void:
	pass


func draw_panel(_ci: Control) -> void:
	pass


func draw_card(_ci: Control) -> void:
	pass


func draw_top(_ci: Control) -> void:
	pass


## Round the map: under it, over it, and the buttons by it.
func draw_under_map(_ci: Control) -> void:
	pass


func draw_over_map(_ci: Control) -> void:
	pass


func draw_row(_ci: Control) -> void:
	pass


## A box for a tooltip or the menu, and the colours of text on it: [text, dim, title, bad].
func draw_box(_ci: Control, _r: Rect2) -> Array:
	return [Brush.CREAM, Brush.DIM, Brush.GOLD, Brush.BAD]


## Above what a tooltip for something there has to stay, 0 if only above the thing itself.
func tip_above(near: Rect2) -> float:
	for list: Array in walls.values():
		for r: Rect2 in list:
			if r.has_point(near.get_center()):
				return r.position.y
	return 0.0


## The first line of the news, and whether they grow upward.
func news_from() -> Array:
	return [Vector2(px(8), map_box.position.y - px(70)), true]


func draw_news(ci: Control, r: Rect2, a: float) -> Color:
	Brush.long(ci, "a_slip", r.grow_individual(px(6), px(3), px(18), px(3)), 60, 190, Color(1, 1, 1, a))
	return Brush.CREAM


func error_at() -> Vector2:
	return Vector2(view.x / 2, view.y - px(150))


# --- what there is to show ---

## Ore, oil, supply: [icon, text, too little, name, id].
func stock() -> Array:
	var p: RefCounted = play.me()
	var tight: bool = p.supply + 0.01 >= p.supply_max and p.supply_max < 200
	return [["ore", str(int(p.ore)), false, "Ore"], ["oil", str(int(p.gas)), false, "Oil"], ["supply", "%s/%d" % [str(ceili(p.supply)), p.supply_max], tight, "Supply"]]


func clock_text() -> String:
	return Kit.clock(play.world.tick * play.world.DT)


## The commander's powers: {k, pic, left: seconds, part: 1..0 of the wait, aimed, tip, act}.
func powers() -> Array:
	var w: RefCounted = play.world
	var p: RefCounted = play.me()
	var out: Array = []
	for i in p.c.powers.size():
		var k: String = p.c.powers[i]
		var d: Dictionary = w.Defs.POWERS[k]
		var left: float = maxf(0.0, (p.power_at.get(k, 0) - w.tick) * w.DT)
		out.append({"id": k, "k": k, "pic": Kit.icon(d.icon), "left": left, "part": left / float(d.cd if left <= d.cd and w.tick * w.DT > d.first else maxf(d.first, left)),
			"aimed": play.orders.aim.get("k", "") == k, "act": func() -> void: play.orders.call_power(k), "tip": func() -> Dictionary:
			return {"name": d.name, "key": "Alt+" + "QWER"[i], "costs": [["time", str(int(d.cd))]], "text": d.text, "bad": "Ready in " + Kit.clock(ceilf(left)) if left > 0.0 else ""}})
	return out


static func wait_text(left: float) -> String:
	return Kit.clock(ceilf(left)) if left >= 60.0 else str(ceili(left))


## {n, art, count, on, act}
func group_list() -> Array:
	var sel: RefCounted = play.select
	var out: Array = []
	for n: int in [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]:
		var who: Array = sel.group(n)
		if who.is_empty():
			continue
		var lead := {}
		var life_ := 0.0
		for id: int in who:
			var o: RefCounted = play.world.unit(id)
			lead[o.d.art] = lead.get(o.d.art, 0) + 1
			life_ += o.hp / o.hp_max / who.size()
		var best: String = lead.keys()[0]
		for k: String in lead:
			if lead[k] > lead[best]:
				best = k
		out.append({"n": n, "id": "group%d" % n, "pic": Kit.kind(best), "count": who.size(), "life": life_, "on": who.size() == sel.ids.size() and who.all(func(id: int) -> bool: return id in sel.ids),
			"act": func() -> void: play.orders.recall(n), "tip": func() -> Dictionary: return {"name": "Group %d" % n, "key": str(n)}})
	return out


## Idle workers, the army, bowers that are ready, the hero: {id, pic, text, col, act, tip, life}.
func helpers() -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	var many: int = play.select.idle().size()
	var who: Dictionary = w.Defs.UNITS[play.me().c.worker]
	if many > 0:
		out.append({"id": "idle", "pic": Kit.kind(who.art), "text": str(many), "col": Brush.WARN, "act": play.orders.idle_worker, "tip": func() -> Dictionary: return {"name": "Idle " + who.name + ("s" if many > 1 else ""), "key": "F1"}})
	var army: int = play.select.army().size()
	if army > 0:
		out.append({"id": "army", "pic": Kit.icon("army"), "text": str(army), "col": Brush.CREAM, "act": play.orders.army, "tip": func() -> Dictionary: return {"name": "Select Army", "key": "F2"}})
	if not play.select.warpers().is_empty():
		var n: int = w.warps_ready(0)
		out.append({"id": "bowers", "pic": Kit.kind("bower"), "text": str(n), "col": Brush.GOOD if n > 0 else Brush.DIM, "act": func() -> void: play.select.put(play.select.warpers()), "tip": func() -> Dictionary: return {"name": "Bowers ready to grow a unit", "key": "W"}})
	if play.me().commander == "shepherd":
		var h: RefCounted = w.unit(play.me().hero)
		var left: float = (play.me().hero_back - w.tick) * w.DT
		out.append({"id": "hero", "pic": Kit.kind("pack_alpha"), "text": str(ceili(maxf(0.0, left))) if h == null else "", "col": Brush.CREAM, "act": func() -> void: minimap._hero(h),
			"tip": func() -> Dictionary: return {"name": "Pack Alpha, level %d" % play.me().hero_level}, "life": h.hp / h.hp_max if h != null else 0.0})
	return out


## The selection by kind: {kind, d, us, life, shield, active}.
func kind_list() -> Array:
	var sel: RefCounted = play.select
	var out: Array = []
	for k: String in sel.kinds():
		var us: Array = sel.them().filter(func(o: RefCounted) -> bool: return o.kind == k)
		var hp := 0.0
		var sh := 0.0
		for o: RefCounted in us:
			hp += o.hp / o.hp_max / us.size()
			sh += o.shield / maxf(1.0, o.shield_max) / us.size()
		out.append({"kind": k, "d": us[0].d, "us": us, "life": hp, "shield": sh if us[0].shield_max > 0.0 else -1.0, "active": k == sel.kind()})
	return out


## A kind pressed: it is the one commanded; with Ctrl only it stays, with Shift it goes.
func pick_kind(e: InputEventMouseButton, kind: String) -> void:
	var sel: RefCounted = play.select
	if e.ctrl_pressed or e.meta_pressed:
		sel.put(sel.ids.filter(func(i: int) -> bool: return play.world.unit(i).kind == kind))
	elif e.shift_pressed:
		sel.put(sel.ids.filter(func(i: int) -> bool: return play.world.unit(i).kind != kind))
	else:
		sel.sub = sel.kinds().find(kind)
		sel.changed += 1
		play.orders.quit()


func colour_of(o: RefCounted) -> Color:
	return Units.OWNERS[mini(o.owner, 3)]


func face_of(o: RefCounted) -> String:
	return Kit.kind(o.d.art) if not o.d.has("resource") else Kit.icon("ore" if o.d.resource == "ore" else "oil")


## Its bars: [now, most, colour], health first.
func bars_of(o: RefCounted) -> Array:
	if o.d.has("resource"):
		return []
	var out := [[o.hp, o.hp_max, Brush.life(o.hp / o.hp_max)]]
	if o.shield_max > 0.0 or o.extra > 0.0:
		out.append([o.shield + o.extra, maxf(o.shield_max, o.extra), Brush.SHIELD])
	if o.energy_max > 0.0:
		out.append([o.energy, o.energy_max, Brush.ENERGY])
	return out


## The short line beside a name.
func side_of(o: RefCounted) -> String:
	var s := PackedStringArray()
	if o.dies != 0:
		s.append("%d s left" % ceili((o.dies - play.world.tick) * play.world.DT))
	if o.d.has("hero"):
		s.append("Level %d" % play.world.players[0].hero_level)
	if o.owner == 1:
		s.append("Ally")
	elif o.kills > 0:
		s.append("%d kill%s" % [o.kills, "s" if o.kills > 1 else ""])
	if o.d.has("resource"):
		s.append("%d left" % o.amount)
	return "  ".join(s)


## Weapons, armour and speed: [icon, number, tooltip, id].
func marks_of(o: RefCounted) -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	if o.d.has("resource"):
		return out
	var known: bool = o.owner < w.players.size()
	var n := panel._n
	for i in o.d.w.size():
		var g: Dictionary = o.d.w[i]
		if g.d <= 0:
			continue
		var level: int = w.attack_level(o) if known else 0
		var step := maxf(1.0, roundf(g.d * 0.1))
		var lines: Array = [["Damage", n.call(g.d) + (" +%s" % n.call(level * step) if level > 0 else "") + (" x%d" % g.n if g.n > 1 else "")]]
		for a: String in g.b:
			lines.append(["Against " + ("shields" if a == "shield" else panel.NAMES.get(a, a).to_lower()), "+" + n.call(g.b[a])])
		lines.append(["Range", n.call(w.reach_of(o, g) if known else g.r)])
		lines.append(["Every", "%s s" % n.call(snappedf(g.cd, 0.01))])
		lines.append(["Hits", {"g": "Ground", "a": "Air", "ga": "Ground and air"}.get(g.t, "Ground")])
		out.append([Kit.icon("attack"), n.call(g.d + level * step) + ("x%d" % g.n if g.n > 1 else ""), {"name": "Weapon", "lines": lines}, "w%d" % i])
	var a: float = w.armor_of(o) if known else float(o.d.armor)
	out.append([Kit.icon("hold"), str(int(a)), {"name": "Armor", "lines": [["Less damage from each hit", n.call(a)]]}, "armor"])
	if o.shield_max > 0.0:
		var s: int = w.players[o.owner].up("p_shield") if known else 0
		out.append([Kit.icon("shield"), str(s), {"name": "Shield armor", "lines": [["Less damage from each hit", str(s)]]}, "shield"])
	if o.d.speed > 0.0:
		out.append([Kit.icon("move"), n.call(snappedf(o.d.speed, 0.1)), {"name": "Speed", "lines": [["Cells a second", n.call(snappedf(o.d.speed, 0.01))]]}, "speed"])
	return out


## The numbers of a house: [name, value].
func facts_of(o: RefCounted) -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	if not o.structure or o.owner != 0:
		return out
	if not o.powered:
		return [["Needs a field", ""]]
	if o.d.get("hall", false):
		var near := func(t: RefCounted) -> bool: return t != null and t.d.get("resource", "") == "ore" and t.pos.distance_to(o.pos) < 13.0
		var men: int = w.units.filter(func(m: RefCounted) -> bool: return m.owner == 0 and m.d.has("worker") and not m.orders.is_empty() and m.orders[0].t == "gather" and near.call(w.unit(m.orders[0].u))).size()
		out.append(["Workers on ore", "%d/%d" % [men, w.units.filter(near).size() * 2]])
	if o.d.has("larva"):
		out.append(["Larvae", str(o.larvae)])
	if o.d.has("gas"):
		var men: int = w.units.filter(func(m: RefCounted) -> bool: return m.d.has("worker") and not m.orders.is_empty() and m.orders[0].t == "gather" and m.orders[0].u == o.id).size()
		out.append(["Workers", "%d/3" % men])
		out.append(["Oil left", str(o.amount)])
	if o.d.has("warps"):
		out.append(["Next unit", "Ready" if o.warp_t <= 0.0 else "%d s" % ceili(o.warp_t)])
	if o.d.gives > 0:
		out.append(["Supply", "+%d" % o.d.gives])
	return out


## What is being made or who is inside: {id, pic, part, live, act, tip}; part -1: no bar.
func rows_of(o: RefCounted) -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	if o.owner != 0:
		return out
	var at_once: int = 99 if o.d.has("larva") else int(o.d.get("slots", 1))
	for i in o.queue.size():
		var q: Dictionary = o.queue[i]
		var up: bool = q.has("up")
		var d: Dictionary = w.Defs.UPGRADES[q.k] if up else w.Defs.UNITS[q.k]
		out.append({"id": "q%d_%d" % [o.id, i], "pic": Kit.icon(d.icon) if up else Kit.kind(d.art), "part": q.t / q.total if i < at_once else -1.0, "live": i < at_once, "col": Brush.GOLD,
			"act": func() -> void: play.tell({"c": "cancel", "b": o.id, "i": i}), "tip": func() -> Dictionary: return {"name": d.name, "text": "Press to cancel."}})
	for id: int in o.cargo:
		var c: RefCounted = w.unit(id)
		if c != null:
			out.append({"id": "in%d" % id, "pic": Kit.kind(c.d.art), "part": c.hp / c.hp_max, "live": true, "col": Brush.life(c.hp / c.hp_max),
				"act": func() -> void: play.tell({"c": "let_out", "b": o.id, "u": id}), "tip": func() -> Dictionary: return {"name": c.d.name, "text": "Press to let it out."}})
	return out


## What it is busy with, in words: [text, part] or [].
func busy_of(o: RefCounted) -> Array:
	if o.built < 1.0:
		return ["Being built, %d s" % ceili((1.0 - o.built) * o.d.time), o.built]
	if o.owner == 0 and not o.queue.is_empty():
		var q: Dictionary = o.queue[0]
		return ["%s, %d s" % [play.world.name_of(q.k), ceili(q.total - q.t)], q.t / q.total]
	if o.owner == 0 and not o.cargo.is_empty():
		var used := 0
		for id: int in o.cargo:
			if play.world.unit(id) != null:
				used += play.world.cargo_size(play.world.unit(id))
		return ["%d / %d places" % [used, o.d.hold], float(used) / o.d.hold]
	return []


## The squares of the card that hold something: [number, square].
func commands() -> Array:
	var all: Array = play.card.squares()
	var out: Array = []
	for i in 15:
		if not all[i].is_empty():
			out.append([i, all[i]])
	return out


## Everybody of the active kind as a small bar, as full as he has life: who is hurt is seen at once.
func crowd(ci: Control, us: Array, r: Rect2) -> void:
	var n := us.size()
	var lines := 3 if n > 8 else (2 if n > 4 else 1)
	var per := maxi(4, ceili(float(n) / lines))
	var w := r.size.x / per
	var h := minf(r.size.y / lines, px(11))
	for i in n:
		var o: RefCounted = us[i]
		var q := Rect2(r.position + Vector2(i % per * w, i / per * h), Vector2(maxf(2.0, w - px(2.5)), h - px(3)))
		_life(ci, q, o.hp / o.hp_max, o.shield / o.shield_max if o.shield_max > 0.0 else 0.0)


func _life(ci: Control, q: Rect2, part: float, shield: float) -> void:
	ci.draw_rect(q.grow(px(1)), Color(Brush.INK, 0.9))
	ci.draw_rect(Rect2(q.position, Vector2(q.size.x * part, q.size.y)), Brush.life(part))
	if shield > 0.0:
		ci.draw_rect(Rect2(q.position, Vector2(q.size.x * shield, q.size.y * 0.4)), Brush.SHIELD)


## Lists what can be pressed there.
func spot(ci: Control, r: Rect2, q: Dictionary) -> void:
	var s := {"r": r, "id": q.id, "tip": q.get("tip")}
	if q.has("act"):
		s.act = q.act
	ci.spots.append(s)


func command_spot(ci: Control, r: Rect2, i: int, s: Dictionary) -> void:
	squares[i] = r
	ci.spots.append({"r": r, "id": s.id, "act": func() -> void: play.orders.do(s), "tip": func() -> Dictionary: return CardView.tip(s)})
	if s.has("auto"):
		ci.spots[-1].alt = func() -> void: play.orders.switch_auto(s.id)


## How a command's picture is tinted: what cannot be had is dull and dim, what cannot be paid has a red cast.
func tint_of(s: Dictionary) -> Color:
	if s.err != "" and not s.has("cd"):
		return dull
	return Color(1.0, 0.62, 0.56) if s.get("poor", false) else Color.WHITE


## 0.7 to 1, slowly: what is ready to be used.
static func breath() -> float:
	return 0.85 + 0.15 * sin(Time.get_ticks_msec() / 300.0)
