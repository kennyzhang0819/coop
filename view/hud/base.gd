extends CanvasLayer
## What the HUD has to show and do, asked for in lists; stroke.gd only says where it lies and how it looks. docs/hud.md

const Brush := preload("res://view/hud/brush.gd")
const Units := preload("res://view/units3d.gd")
const Economy := preload("res://sim/economy.gd")
const Keys := preload("res://view/keys.gd")
const Settings := preload("res://view/settings.gd")
const MapPart := preload("res://view/hud/map.gd")
const OverPart := preload("res://view/hud/over.gd")
const MenuPart := preload("res://view/hud/menu.gd")
const GoalsPart := preload("res://view/hud/goals.gd")
const NAMES := {"light": "Light", "armored": "Armored", "bio": "Biological", "mech": "Mechanical", "psionic": "Psionic", "massive": "Massive", "structure": "Structure"}

var play: Node
var view := Vector2(1280, 720)
var scale_of := 1.0 # 1 at 1280x720, times what the player has set
var u := 1.0 # the thickness of a line
var panel: PanelPart
var card: CardPart
var minimap: MapPart
var top: TopPart
var goals: GoalsPart
var over: OverPart
var menu: MenuPart
var short := {} # what was missing a moment ago -> how much
var map_box := Rect2()
var mid_box := Rect2()
var card_box := Rect2()
var held := "" # the spot the button went down on
var pressed_key := "" # the square a key pressed last
var pressed_at := -9999
var walls := {} # part -> [Rect2]: where the HUD is, besides what can be pressed
var dull := Color(0.66, 0.66, 0.80, 0.62) # a picture of what cannot be had
var squares := {} # square of the card -> Rect2


var _parts: Array = []
var _drawn := -1
var _old := 0
var _turn := 0
var _chosen := -1


## A part draws itself and lists what can be pressed in `spots`: {r: Rect2, id, act: Callable, tip: Callable or null, alt: Callable (the right
## button), wants: true if `act` takes the event}.
class Part extends Control:
	var hud: CanvasLayer
	var spots: Array = []

	func _init(h: CanvasLayer) -> void:
		hud = h

	func lay_out() -> void:
		pass

	func clean() -> void:
		spots.clear()
		hud.walls[self] = []


class PanelPart extends Part:
	func _draw() -> void:
		clean()
		hud.draw_panel(self)


class CardPart extends Part:
	func square(i: int) -> Rect2:
		return hud.squares.get(i, Rect2(-99, -99, 1, 1))

	func _draw() -> void:
		clean()
		hud.squares.clear()
		hud.draw_card(self)


class TopPart extends Part:
	func _draw() -> void:
		clean()
		hud.draw_top(self)


func _init(p: Node) -> void:
	play = p
	layer = 5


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
	scale_of = clampf(minf(view.x / 1280.0, view.y / 720.0) * Settings.hud, 0.6, 6.0)
	u = maxf(1.0, floorf(scale_of + 0.01))
	walls.clear()
	place_all()
	for p: Control in _parts:
		p.position = Vector2.ZERO
		p.size = view
		p.lay_out()
		p.queue_redraw()


## After a change of the settings.
func settle() -> void:
	_lay_out()
	stale()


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


func begin() -> void:
	menu.open(false)
	over.clear()
	goals.clear()
	minimap.begin()
	_lay_out()


## Only the menu's page over the land, without the rest: the title.
func bare(on: bool) -> void:
	for p: Control in _parts:
		if p != menu:
			p.visible = not on
	play.marks.visible = not on


func px(v: float) -> float:
	return roundf(v * scale_of)


func font_px(v: float) -> int:
	return maxi(11, roundi(v * scale_of))


func update(delta: float) -> void:
	over.age(delta)
	var now := Time.get_ticks_msec()
	# the numbers change with the ticks; what moves by itself asks for more
	if _chosen != play.select.changed:
		_chosen = play.select.changed
		stale()
	if _drawn < 0:
		_turn = 0
		_drawn = play.world.tick
		_old = now
		for p: Control in [panel, card, minimap, top, goals]:
			p.queue_redraw()
	elif _turn > 0: # one after the other, so that no frame draws them all
		_turn -= 1
		[top, minimap, card][_turn].queue_redraw()
	elif play.world.tick != _drawn or now - _old > 60:
		_drawn = play.world.tick
		_old = now
		_turn = 3
		panel.queue_redraw()
		goals.queue_redraw()
	over.queue_redraw()
	if menu.visible:
		menu.queue_redraw()


func stale() -> void:
	_drawn = -1


func spot_at(p: Vector2) -> Dictionary:
	for part: Control in ([menu] if menu.visible else [over, top, goals, card, minimap, panel]):
		for s: Dictionary in part.spots:
			if s.r.has_point(p):
				return s
	return {}


func press(p: Vector2, down: bool, e: InputEventMouseButton) -> void:
	var s := spot_at(p)
	if down:
		held = s.get("id", "")
		return
	var was := held
	held = ""
	if not s.is_empty() and s.id == was and s.has("act"):
		if s.get("wants", false):
			s.act.call(e)
		else:
			s.act.call()


## 0 at rest, 1 under the pointer, 2 held down: how a spot is to be drawn.
func state(id: String, r: Rect2) -> int:
	var on: bool = r.has_point(play.orders.mouse) and not play.orders.boxing
	if on and held == id:
		return 2
	if pressed_key == id and Time.get_ticks_msec() - pressed_at < 110:
		return 2
	return 1 if on and held == "" else 0


func error(s: String) -> void:
	if s != "" and s != "?":
		over.error(s)


func tell(s: String, pic: String, col: Color, at: Vector2) -> void:
	over.tell(s, pic, col, at)


# --- where it lies, said by stroke.gd ---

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
	var tight: bool = p.supply + 0.01 >= p.supply_max
	return [["ore", str(int(p.ore)), false, "Ore"], ["oil", str(int(p.gas)), false, "Oil"], ["army", "%s/%d" % [str(ceili(p.supply)), p.supply_max], tight, "Army, and how large it may be"]]


## The other player: {pic, col, act, tip}, {} without one.
func ally() -> Dictionary:
	var w: RefCounted = play.world
	if w.players.size() < 2 or w.players[1].team != 0 or not w.units.any(func(u: RefCounted) -> bool: return u.owner == 1):
		return {}
	var p: RefCounted = w.players[1]
	return {"id": "ally", "pic": Brush.kind(w.Defs.UNITS[p.c.hall].art), "col": colour_of_owner(1), "act": _to_ally, "tip": func() -> Dictionary:
		return {"name": "Your ally, " + p.c.name, "lines": [["Ore", str(int(p.ore))], ["Oil", str(int(p.gas))], ["Army", "%d/%d" % [ceili(p.supply), p.supply_max]]]}}


## Where most of his army is, else his hall.
func _to_ally() -> void:
	var us: Array = play.world.units.filter(func(u: RefCounted) -> bool: return u.owner == 1 and u.hp > 0.0 and not u.d.has("ghost"))
	var army: Array = us.filter(func(u: RefCounted) -> bool: return not u.structure and not u.d.has("worker"))
	var them: Array = army if not army.is_empty() else us.filter(func(u: RefCounted) -> bool: return u.kind == play.world.players[1].c.hall)
	var best := Vector2.INF
	var most := -1
	for u: RefCounted in them:
		var n: int = them.filter(func(o: RefCounted) -> bool: return o.pos.distance_squared_to(u.pos) < 64.0).size()
		if n > most:
			most = n
			best = u.pos
	if best != Vector2.INF:
		play.look(best)


func colour_of_owner(i: int) -> Color:
	return Units.OWNERS[mini(i, 3)]


func clock_text() -> String:
	return Brush.clock(play.world.tick * play.world.DT)


## A command was refused for want of something: the number at the top says how much of it, for as long as the words below are there.
func short_of(why: String, cost: Array) -> void:
	short = {}
	var p: RefCounted = play.me()
	if why == "Not enough ore" or why == "Not enough oil":
		short = {"ore": maxi(0, ceili(cost[0] - p.ore)), "oil": maxi(0, ceili(cost[1] - p.gas))}
	elif why == Economy.FULL:
		short = {"army": 0}


## The commander's powers: {k, pic, left: seconds, part: 1..0 of the wait, aimed, tip, act}.
func powers() -> Array:
	var w: RefCounted = play.world
	var p: RefCounted = play.me()
	var out: Array = []
	for i in p.c.powers.size():
		var k: String = p.c.powers[i]
		var d: Dictionary = w.Defs.POWERS[k]
		var left: float = maxf(0.0, (p.power_at.get(k, 0) - w.tick) * w.DT)
		out.append({"id": k, "k": k, "pic": Brush.icon(d.icon), "left": left, "part": left / float(d.cd if left <= d.cd and w.tick * w.DT > d.first else maxf(d.first, left)),
			"aimed": play.orders.aim.get("k", "") == k, "act": func() -> void: play.orders.call_power(k), "tip": func() -> Dictionary:
			return {"name": d.name, "key": Keys.says(Keys.of("power%d" % (i + 1))), "costs": [["time", str(int(d.cd))]], "text": d.text, "bad": "Ready in " + Brush.clock(ceilf(left)) if left > 0.0 else ""}})
	return out


static func wait_text(left: float) -> String:
	return Brush.clock(ceilf(left)) if left >= 60.0 else str(ceili(left))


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
		out.append({"n": n, "id": "group%d" % n, "pic": Brush.kind(best), "count": who.size(), "life": life_, "on": who.size() == sel.ids.size() and who.all(func(id: int) -> bool: return id in sel.ids),
			"act": func() -> void: play.orders.recall(n), "tip": func() -> Dictionary: return {"name": "Group %d" % n, "key": str(n)}})
	return out


## Building, the houses that make units, the army, bowers that are ready, the hero: {id, pic, text, col, act, tip, life}.
func helpers() -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	out.append({"id": "build", "pic": Brush.icon("building"), "text": "", "col": Brush.CREAM, "act": play.orders.build_page, "tip": func() -> Dictionary: return {"name": "Build", "key": Keys.says(Keys.of("build"))}})
	var makers: int = play.select.makers().size()
	if makers > 0:
		out.append({"id": "makers", "pic": Brush.icon("hire"), "text": str(makers), "col": Brush.CREAM, "act": play.orders.makers, "tip": func() -> Dictionary: return {"name": "Houses that make units", "key": Keys.says(Keys.of("makers"))}})
	var army: int = play.select.army().size()
	if army > 0:
		out.append({"id": "army", "pic": Brush.icon("army"), "text": str(army), "col": Brush.CREAM, "act": play.orders.army, "tip": func() -> Dictionary: return {"name": "Select Army", "key": Keys.says(Keys.of("army"))}})
	var idlers: int = play.select.idlers().size()
	if idlers > 0:
		out.append({"id": "idlers", "pic": Brush.icon("dig"), "text": str(idlers), "col": Brush.WARN, "act": play.orders.idlers, "tip": func() -> Dictionary: return {"name": "Idle workers", "key": Keys.says(Keys.of("idlers"))}})
	if not play.select.warpers().is_empty():
		var n: int = w.warps_ready(0)
		out.append({"id": "bowers", "pic": Brush.kind("bower"), "text": str(n), "col": Brush.GOOD if n > 0 else Brush.DIM, "act": func() -> void: play.select.put(play.select.warpers()), "tip": func() -> Dictionary: return {"name": "Bowers ready to grow a unit", "key": Keys.says(Keys.of("bowers"))}})
	if play.me().commander == "shepherd":
		var h: RefCounted = w.unit(play.me().hero)
		var left: float = (play.me().hero_back - w.tick) * w.DT
		out.append({"id": "hero", "pic": Brush.kind("pack_alpha"), "text": str(ceili(maxf(0.0, left))) if h == null else "", "col": Brush.CREAM, "act": func() -> void: minimap._hero(h),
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
	return Brush.kind(o.d.art) if not o.d.has("resource") else Brush.icon("ore" if o.d.resource == "ore" else "oil")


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
		s.append("Never runs out")
	return "  ".join(s)


## Weapons, armour and speed: [icon, number, tooltip, id].
func marks_of(o: RefCounted) -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	if o.d.has("resource"):
		return out
	var known: bool = o.owner < w.players.size()
	var n := number
	for i in o.d.w.size():
		var g: Dictionary = o.d.w[i]
		if g.d <= 0:
			continue
		var level: int = w.attack_level(o) if known else 0
		var step := maxf(1.0, roundf(g.d * 0.1))
		var lines: Array = [["Damage", n.call(g.d) + (" +%s" % n.call(level * step) if level > 0 else "") + (" x%d" % g.n if g.n > 1 else "")]]
		for a: String in g.b:
			lines.append(["Against " + ("shields" if a == "shield" else NAMES.get(a, a).to_lower()), "+" + n.call(g.b[a])])
		lines.append(["Range", n.call(w.reach_of(o, g) if known else g.r)])
		lines.append(["Every", "%s s" % n.call(snappedf(g.cd, 0.01))])
		lines.append(["Hits", {"g": "Ground", "a": "Air", "ga": "Ground and air"}.get(g.t, "Ground")])
		out.append([Brush.icon("attack"), n.call(g.d + level * step) + ("x%d" % g.n if g.n > 1 else ""), {"name": "Weapon", "lines": lines}, "w%d" % i])
	var a: float = w.armor_of(o) if known else float(o.d.armor)
	out.append([Brush.icon("hold"), str(int(a)), {"name": "Armor", "lines": [["Less damage from each hit", n.call(a)]]}, "armor"])
	if o.shield_max > 0.0:
		var s: int = w.players[o.owner].up("p_shield") if known else 0
		out.append([Brush.icon("shield"), str(s), {"name": "Shield armor", "lines": [["Less damage from each hit", str(s)]]}, "shield"])
	if o.d.speed > 0.0:
		out.append([Brush.icon("move"), n.call(snappedf(o.d.speed, 0.1)), {"name": "Speed", "lines": [["Cells a second", n.call(snappedf(o.d.speed, 0.01))]]}, "speed"])
	return out


## The numbers of a house: [name, value].
func facts_of(o: RefCounted) -> Array:
	var w: RefCounted = play.world
	var out: Array = []
	if not o.structure or o.owner != 0:
		return out
	if o.d.get("hall", false):
		out.append(["Miners", str(w.crews.get(o.id, {}).size())])
	if o.d.has("larva"):
		out.append(["Larvae", str(o.larvae)])
	if o.tag == "node":
		out.append(["Oil a minute for each of you", str(w.Defs.RULES.node_oil * 60)])
	if o.d.has("warps"):
		out.append(["Next unit", "Ready" if o.warp_t <= 0.0 else "%d s" % ceili(o.warp_t)])
	return out


const PLACES := Economy.PLACES

## How a house is busy, for a small picture of it: {parts: how far each of those at work is, waits: how many behind them, places, pics: of
## those at work, idle: it could make units and makes none}. {} for what makes nothing.
func work_of(o: RefCounted) -> Dictionary:
	var w: RefCounted = play.world
	if o.owner != 0 or not o.structure or o.built < 1.0 or o.d.makes.is_empty() and o.d.ups.is_empty():
		return {}
	if o.d.has("warps"): # a Bower rests after each
		var top: float = maxf(o.warp_t, play.card._warp_top.get(o.id, 0.0))
		return {"parts": [1.0 - o.warp_t / top] if o.warp_t > 0.0 else [], "waits": 0, "places": 1, "pics": [Brush.icon("sprout")] if o.warp_t > 0.0 else [], "idle": o.warp_t <= 0.0}
	var at_once: int = 99 if o.d.has("larva") else int(o.d.get("slots", 1))
	var out := {"parts": [], "waits": maxi(0, o.queue.size() - at_once), "places": PLACES, "pics": [], "idle": o.queue.is_empty() and (not o.d.has("larva") or o.larvae > 0) and o.d.makes.any(func(k: String) -> bool: return not w.Defs.UNITS[k].has("unique") and w.lacks(0, w.Defs.UNITS[k]) == "")}
	for q: Dictionary in o.queue.slice(0, at_once):
		out.parts.append(clampf(q.t / q.total, 0.0, 1.0))
		out.pics.append(Brush.icon(w.Defs.UPGRADES[q.k].icon) if q.has("up") else Brush.kind(w.Defs.UNITS[q.k].art))
	return out


## What is being made or who is inside: {id, pic, part, live, act, tip}; part -1: no bar. A place nobody has taken is {id, empty}.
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
		out.append({"id": "q%d_%d" % [o.id, i], "pic": Brush.icon(d.icon) if up else Brush.kind(d.art), "part": q.t / q.total if i < at_once else -1.0, "live": i < at_once, "col": Brush.GOLD,
			"act": func() -> void: play.tell({"c": "cancel", "b": o.id, "i": i}), "tip": func() -> Dictionary: return {"name": d.name, "text": "Press to take it out. All it cost comes back."}})
	if o.built >= 1.0 and o.cargo.is_empty() and not o.d.has("larva") and not o.d.has("warps") and not o.d.makes.is_empty():
		for i in range(o.queue.size(), PLACES):
			out.append({"id": "q%d_%d" % [o.id, i], "empty": true, "live": i < at_once})
	for id: int in o.cargo:
		var c: RefCounted = w.unit(id)
		if c != null:
			out.append({"id": "in%d" % id, "pic": Brush.kind(c.d.art), "part": c.hp / c.hp_max, "live": true, "col": Brush.life(c.hp / c.hp_max),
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
	ci.spots.append({"r": r, "id": s.id, "act": func() -> void: play.orders.do(s), "tip": func() -> Dictionary: return tip_of(s)})
	if s.has("auto"):
		ci.spots[-1].alt = func() -> void: play.orders.switch_auto(s.id)


## How a command's picture is tinted: what cannot be had is dull and dim, what cannot be paid is dim with its letter in red: a red cast would be lost on crimson.
func tint_of(s: Dictionary) -> Color:
	if s.err != "" and not s.has("cd"):
		return dull
	return Color(0.62, 0.58, 0.68) if s.get("poor", false) else Color.WHITE


static func number(v: float) -> String:
	return str(snappedf(v, 0.01)).trim_suffix(".0")


## A portrait pressed: only him; with Ctrl all of his kind, with Shift not him.
func pick(e: InputEventMouseButton, id: int) -> void:
	var sel: RefCounted = play.select
	var o: RefCounted = play.world.unit(id)
	if o == null:
		return
	if e.ctrl_pressed or e.meta_pressed:
		sel.put(sel.ids.filter(func(i: int) -> bool: return (play.world.unit(i).kind == o.kind) != e.shift_pressed))
	elif e.shift_pressed:
		sel.toggle(id)
	else:
		sel.put([id])


static func tip_of(s: Dictionary) -> Dictionary:
	var costs: Array = []
	if s.has("cost"):
		if s.cost[0] > 0:
			costs.append(["ore", str(int(s.cost[0]))])
		if s.cost[1] > 0:
			costs.append(["oil", str(int(s.cost[1]))])
	if s.get("supply", 0) > 0:
		costs.append(["army", str(s.supply).trim_suffix(".0")])
	if s.get("energy", 0) > 0:
		costs.append(["energy", str(int(s.energy))])
	if s.get("time", 0) > 0:
		costs.append(["time", str(int(s.time))])
	if s.get("wait", 0) > 0:
		costs.append(["time", str(s.wait).trim_suffix(".0")])
	var more := PackedStringArray()
	if s.has("range"):
		more.append("Range %s" % str(s.range).trim_suffix(".0"))
	return {"name": s.name, "key": Keys.says(s.k), "costs": costs, "text": s.text, "more": s.more if s.has("more") else "   ".join(more) if not s.has("auto") else "By itself: %s (right click)" % ("on" if s.auto else "off"), "bad": s.err}
