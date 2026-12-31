extends Control
## The middle of the console: one unit with all its numbers, or everybody selected as portraits; control groups on its upper edge.

const Kit := preload("res://view/hud_kit.gd")
const ROWS := 3
const NAMES := {"light": "Light", "armored": "Armored", "bio": "Biological", "mech": "Mechanical", "psionic": "Psionic", "massive": "Massive", "structure": "Structure"}

var hud: CanvasLayer
var spots: Array = []
var page := 0

var _seen := -1


func _init(h: CanvasLayer) -> void:
	hud = h


func lay_out() -> void:
	pass


func _draw() -> void:
	spots.clear()
	var u: float = hud.u
	var box: Rect2 = hud.mid_box
	Kit.block(self, box, u)
	var well := box.grow(-hud.px(10) + u * 2)
	Kit.well(self, well, u, 0.42)
	_groups(u)
	var sel: RefCounted = hud.play.select
	if sel.changed != _seen:
		_seen = sel.changed
		page = 0
	var all: Array = sel.sorted()
	# the content keeps its size and stands in the middle on a wide screen
	var inner := box.grow(-hud.px(14))
	var most: float = hud.px(790)
	if inner.size.x > most:
		inner = Rect2(inner.get_center().x - most / 2, inner.position.y, most, inner.size.y)
	if all.size() == 1:
		_one(all[0], inner, u)
	elif all.size() > 1:
		_many(all, inner, u)


func _groups(u: float) -> void:
	var sel: RefCounted = hud.play.select
	var x: float = hud.mid_box.position.x + hud.px(22)
	for n: int in [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]:
		var who: Array = sel.group(n)
		if who.is_empty():
			continue
		var r := Rect2(x, hud.mid_box.position.y - hud.px(24), hud.px(56), hud.px(26))
		var on: bool = who.size() == sel.ids.size() and who.all(func(id: int) -> bool: return id in sel.ids)
		Kit.button(self, r, u, 3 if on else hud.state("group%d" % n, r))
		var lead := {}
		for id: int in who:
			var k: String = hud.play.world.unit(id).d.art
			lead[k] = lead.get(k, 0) + 1
		var top: String = lead.keys()[0]
		for k: String in lead:
			if lead[k] > lead[top]:
				top = k
		Kit.text(self, r.position + Vector2(hud.px(5), r.size.y / 2), str(n), hud.font_px(15), Kit.BRASS_LIT, -1, true)
		Kit.picture(self, Kit.kind(top), Rect2(r.position + Vector2(hud.px(13), u), Vector2(hud.px(24), r.size.y - u * 2)))
		Kit.text(self, Vector2(r.end.x - hud.px(5), r.get_center().y), str(who.size()), hud.font_px(14), Kit.TEXT, 1)
		spots.append({"r": r, "id": "group%d" % n, "act": func() -> void: hud.play.orders.recall(n)})
		x += hud.px(59)


# --- many ---

func _many(all: Array, box: Rect2, u: float) -> void:
	var sel: RefCounted = hud.play.select
	var c: float = floorf((box.size.y - u * 2 * (ROWS - 1)) / ROWS)
	var side: float = hud.px(250) # for the active kind, on the right
	var tabs: float = hud.px(22)
	var cols := maxi(1, int((box.size.x - side - tabs) / (c + u * 2)))
	var per := cols * ROWS
	var pages := ceili(float(all.size()) / per)
	page = clampi(page, 0, pages - 1)
	if pages > 1:
		for i in mini(pages, 5):
			var r := Rect2(box.position + Vector2(0, i * hud.px(22)), Vector2(hud.px(19), hud.px(20)))
			Kit.button(self, r, u, 3 if i == page else hud.state("page%d" % i, r))
			Kit.text(self, r.get_center(), str(i + 1), hud.font_px(14), Kit.TEXT, 0, true)
			spots.append({"r": r, "id": "page%d" % i, "act": func() -> void: page = i})
	var kind: String = sel.kind()
	var some: Array = all.slice(page * per, (page + 1) * per)
	for i in some.size():
		var o: RefCounted = some[i]
		var r := Rect2(box.position + Vector2(tabs + i % cols * (c + u * 2), i / cols * (c + u * 2)), Vector2(c, c))
		var active: bool = o.kind == kind
		var st: int = hud.state("u%d" % o.id, r)
		draw_rect(r, Kit.INK)
		var part: float = o.hp / o.hp_max
		draw_rect(r.grow(-u), Kit.life(part).darkened(0.72 if active else 0.82).lerp(Kit.SLAB, 0.45 if st == 0 else 0.1))
		Kit.picture(self, Kit.kind(o.d.art), Rect2(r.position + Vector2(u, u), r.size - Vector2(u * 2, hud.px(6))), Color.WHITE if active else Color(0.7, 0.68, 0.66))
		var bars: float = r.end.y - u - hud.px(4)
		Kit.bar(self, Rect2(r.position.x + u, bars, c - u * 2, hud.px(4)), part, Kit.life(part), maxf(0.0, u - 1.0))
		if o.shield_max > 0.0:
			Kit.bar(self, Rect2(r.position.x + u, bars - hud.px(4), c - u * 2, hud.px(4)), o.shield / o.shield_max, Kit.SHIELD, maxf(0.0, u - 1.0))
		Kit.frame(self, r, Kit.BRASS_LIT if active else (Kit.BRASS if st > 0 else Kit.BRASS_DARK), u)
		if o.structure and not o.queue.is_empty():
			draw_rect(Rect2(r.end.x - hud.px(9), r.position.y + u * 2, hud.px(6), hud.px(6)), Kit.WARN)
		spots.append({"r": r, "id": "u%d" % o.id, "wants": true, "act": _pick.bind(o.id), "tip": func() -> Dictionary: return {"name": o.d.name}})
	var d: Dictionary = hud.play.world.Defs.UNITS[kind]
	var x: float = box.end.x - side + hud.px(10)
	var n: int = sel.some().size()
	var face := Rect2(x, box.position.y + hud.px(2), hud.px(64), hud.px(64))
	Kit.well(self, face, u)
	Kit.picture(self, Kit.kind(d.art), face.grow(-u * 2))
	Kit.text(self, Vector2(face.end.x + hud.px(10), face.position.y + hud.px(14)), d.name, hud.font_px(20), Kit.BRASS_LIT, -1, true)
	Kit.text(self, Vector2(face.end.x + hud.px(10), face.position.y + hud.px(36)), "%d of %d" % [n, all.size()], hud.font_px(16), Kit.TEXT)
	_marks(sel.some()[0], Vector2(x, face.end.y + hud.px(7)), hud.px(36), u)


## A portrait pressed: only him; with Ctrl all of his kind, with Shift not him.
func _pick(e: InputEventMouseButton, id: int) -> void:
	var sel: RefCounted = hud.play.select
	var o: RefCounted = hud.play.world.unit(id)
	if o == null:
		return
	if e.ctrl_pressed or e.meta_pressed:
		sel.put(sel.ids.filter(func(i: int) -> bool: return (hud.play.world.unit(i).kind == o.kind) != e.shift_pressed))
	elif e.shift_pressed:
		sel.toggle(id)
	else:
		sel.put([id])


# --- one ---

func _one(o: RefCounted, box: Rect2, u: float) -> void:
	var w: RefCounted = hud.play.world
	var res: bool = o.d.has("resource")
	var face := Rect2(box.position, Vector2(hud.px(112), box.size.y))
	Kit.well(self, face, u)
	var bar: float = hud.px(17)
	var n := (0 if res else 1) + (1 if o.shield_max > 0.0 or o.extra > 0.0 else 0) + (1 if o.energy_max > 0.0 else 0)
	var pic := Rect2(face.position, Vector2(face.size.x, face.size.y - n * bar)).grow(-u * 2)
	if res:
		Kit.picture(self, "ore" if o.d.resource == "ore" else "oil", pic, Color.WHITE, true)
	else:
		Kit.picture(self, Kit.kind(o.d.art), pic)
	var y := face.end.y - n * bar - u
	if o.shield_max > 0.0 or o.extra > 0.0:
		_gauge(Rect2(face.position.x + u, y, face.size.x - u * 2, bar), o.shield + o.extra, maxf(o.shield_max, o.extra), Kit.SHIELD, u)
		y += bar
	if not res:
		_gauge(Rect2(face.position.x + u, y, face.size.x - u * 2, bar), o.hp, o.hp_max, Kit.life(o.hp / o.hp_max), u)
		y += bar
	if o.energy_max > 0.0:
		_gauge(Rect2(face.position.x + u, y, face.size.x - u * 2, bar), o.energy, o.energy_max, Kit.ENERGY, u)
	var x: float = face.end.x + hud.px(14)
	y = box.position.y + hud.px(11)
	var wide := Kit.text(self, Vector2(x, y), o.d.name, hud.font_px(22), Kit.BRASS_LIT, -1, true)
	var side := ""
	if o.owner == 1:
		side = "Ally"
	elif o.kills > 0:
		side = "%d kill%s" % [o.kills, "s" if o.kills > 1 else ""]
	if o.d.has("hero"):
		side = "Level %d   %s" % [w.players[0].hero_level, side]
	if o.dies != 0:
		side = "%d s left   %s" % [ceili((o.dies - w.tick) * w.DT), side]
	Kit.text(self, Vector2(x + wide + hud.px(12), y + hud.px(1)), side, hud.font_px(15), Kit.DIM)
	y += hud.px(22)
	var f: int = hud.font_px(16)
	if res:
		Kit.text(self, Vector2(x, y), "%d left" % o.amount, f, Kit.TEXT)
		return
	if o.built < 1.0:
		_progress(Rect2(x, y - hud.px(4), hud.px(260), hud.px(16)), o.built, "Being built, %d s" % ceili((1.0 - o.built) * o.d.time), u)
		return
	var attrs := PackedStringArray()
	for a: String in o.d.attrs:
		if NAMES.has(a):
			attrs.append(NAMES[a])
	Kit.text(self, Vector2(x, y), ", ".join(attrs), hud.font_px(15), Kit.DIM)
	y += hud.px(15)
	if o.structure and o.owner == 0 and not o.powered:
		Kit.text(self, Vector2(x, y + hud.px(10)), "Needs a field", f, Kit.BAD)
		return
	if o.owner == 0 and not o.queue.is_empty():
		_queue(o, Vector2(x, y), u)
		return
	if o.owner == 0 and not o.cargo.is_empty():
		_cargo(o, Vector2(x, y), u)
		return
	if o.structure and o.owner == 0:
		_house(o, Vector2(x, y + hud.px(9)), f, u)
	else:
		_marks(o, Vector2(x, y + hud.px(2)), hud.px(40), u)
		if o.d.text != "":
			Kit.text(self, Vector2(x, box.end.y - hud.px(11)), o.d.text, hud.font_px(15), Kit.TEXT)


func _house(o: RefCounted, at: Vector2, f: int, u: float) -> void:
	var w: RefCounted = hud.play.world
	var rows: Array = []
	if o.d.get("hall", false):
		var men := 0
		for m: RefCounted in w.units:
			if m.owner == 0 and m.d.has("worker") and not m.orders.is_empty() and m.orders[0].t == "gather":
				var t: RefCounted = w.unit(m.orders[0].u)
				if t != null and t.d.has("resource") and t.pos.distance_to(o.pos) < 13.0:
					men += 1
		var ore: int = w.units.filter(func(t: RefCounted) -> bool: return t.d.get("resource", "") == "ore" and t.pos.distance_to(o.pos) < 13.0).size()
		rows.append(["Workers on ore", "%d / %d" % [men, ore * 2]])
	if o.d.has("larva"):
		rows.append(["Larvae", str(o.larvae)])
	if o.d.has("gas"):
		var men: int = w.units.filter(func(m: RefCounted) -> bool: return m.d.has("worker") and not m.orders.is_empty() and m.orders[0].t == "gather" and m.orders[0].u == o.id).size()
		rows.append(["Workers", "%d / 3" % men])
		rows.append(["Oil left", str(o.amount)])
	if o.d.has("warps"):
		rows.append(["Next unit", "Ready" if o.warp_t <= 0.0 else "%d s" % ceili(o.warp_t)])
	if o.d.gives > 0:
		rows.append(["Supply", "+%d" % o.d.gives])
	for r: Array in rows:
		Kit.text(self, at, r[0], f, Kit.DIM)
		Kit.text(self, at + Vector2(hud.px(112), 0), r[1], f, Kit.TEXT, -1, true)
		at.y += hud.px(19)
	if o.d.armed:
		_marks(o, at, hud.px(38), u)
		at.y += hud.px(38)
	if rows.is_empty() and o.d.text != "":
		Kit.text(self, at, o.d.text, f, Kit.TEXT)


func _gauge(r: Rect2, now: float, most: float, col: Color, u: float) -> void:
	Kit.bar(self, r, now / maxf(1.0, most), col.darkened(0.3), u)
	Kit.loud(self, r.get_center(), "%d / %d" % [ceili(now), roundi(most)], hud.font_px(14), Kit.TEXT)


func _progress(r: Rect2, part: float, s: String, u: float) -> void:
	Kit.bar(self, r, part, Kit.WARN.darkened(0.15), u)
	Kit.loud(self, r.get_center(), s, hud.font_px(14), Kit.TEXT)


## Its weapons and armour as squares, with their upgrades; the numbers are in the tooltip.
func _marks(o: RefCounted, at: Vector2, b: float, u: float) -> void:
	var w: RefCounted = hud.play.world
	var list: Array = []
	var known: bool = o.owner < w.players.size()
	for i in o.d.w.size():
		var g: Dictionary = o.d.w[i]
		if g.d <= 0:
			continue
		var level: int = w.attack_level(o) if known else 0
		var step := maxf(1.0, roundf(g.d * 0.1))
		var lines: Array = [["Damage", _n(g.d) + (" +%s" % _n(level * step) if level > 0 else "") + (" x%d" % g.n if g.n > 1 else "")]]
		for a: String in g.b:
			lines.append(["Against " + ("shields" if a == "shield" else NAMES.get(a, a).to_lower()), "+" + _n(g.b[a])])
		lines.append(["Range", _n(w.reach_of(o, g) if known else g.r)])
		lines.append(["Every", "%s s" % _n(snappedf(g.cd, 0.01))])
		lines.append(["Hits", {"g": "Ground", "a": "Air", "ga": "Ground and air"}.get(g.t, "Ground")])
		list.append(["attack", str(level) if level > 0 else "", {"name": "Weapon", "lines": lines}, "w%d" % i])
	var a: float = w.armor_of(o) if known else float(o.d.armor)
	list.append(["hold", str(int(a)), {"name": "Armor", "lines": [["Less damage from each hit", _n(a)]]}, "armor"])
	if o.shield_max > 0.0:
		var s: int = w.players[o.owner].up("p_shield") if known else 0
		list.append(["shield", str(s), {"name": "Shield armor", "lines": [["Less damage from each hit", str(s)]]}, "shield"])
	if o.d.speed > 0.0:
		list.append(["move", "", {"name": "Speed", "lines": [["Cells a second", _n(snappedf(o.d.speed, 0.01))]]}, "speed"])
	for q: Array in list:
		var r := Rect2(at, Vector2(b, b))
		Kit.button(self, r, u, 0)
		Kit.picture(self, Kit.icon(q[0]), r.grow(-u * 2))
		if q[1] != "":
			Kit.loud(self, r.end - Vector2(hud.px(4), hud.px(7)), q[1], hud.font_px(14), Kit.TEXT, 1)
		spots.append({"r": r, "id": q[3], "tip": func() -> Dictionary: return q[2]})
		at.x += b + hud.px(4)


static func _n(v: float) -> String:
	return str(snappedf(v, 0.01)).trim_suffix(".0")


## What is being trained or researched. A press takes it out again.
func _queue(o: RefCounted, at: Vector2, u: float) -> void:
	var w: RefCounted = hud.play.world
	var at_once: int = 99 if o.d.has("larva") else int(o.d.get("slots", 1))
	var b: float = hud.px(38)
	var most := 12 if o.d.has("larva") else 5 * at_once
	var x: float = at.x
	var first: Dictionary = o.queue[0]
	for i in maxi(mini(o.queue.size(), most), 5 if not o.d.has("larva") else 0):
		var r := Rect2(x, at.y, b, b)
		x += b + hud.px(3)
		if i >= o.queue.size():
			Kit.well(self, r, u)
			Kit.text(self, r.get_center(), str(i + 1), hud.font_px(16), Color(Kit.EDGE, 0.9), 0, true)
			continue
		var q: Dictionary = o.queue[i]
		var up: bool = q.has("up")
		var d: Dictionary = w.Defs.UPGRADES[q.k] if up else w.Defs.UNITS[q.k]
		var id := "q%d_%d" % [o.id, i]
		var st: int = hud.state(id, r)
		Kit.button(self, r, u, st)
		Kit.picture(self, Kit.icon(d.icon) if up else Kit.kind(d.art), r.grow(-u * 2), Color.WHITE if i < at_once else Color(0.75, 0.72, 0.7))
		if i < at_once:
			Kit.bar(self, Rect2(r.position.x + u, r.end.y - hud.px(6), b - u * 2, hud.px(5)), q.t / q.total, Kit.WARN, maxf(0.0, u - 1.0))
		if st > 0:
			Kit.picture(self, Kit.icon("cancel"), Rect2(r.position + Vector2(b * 0.5, 0), Vector2(b * 0.5, b * 0.5)), Kit.BAD.lightened(0.3), true)
		spots.append({"r": r, "id": id, "act": func() -> void: hud.play.tell({"c": "cancel", "b": o.id, "i": i}), "tip": func() -> Dictionary: return {"name": d.name, "text": "Press to cancel."}})
	if o.queue.size() > most:
		Kit.text(self, Vector2(x + hud.px(4), at.y + b / 2), "+%d" % (o.queue.size() - most), hud.font_px(16), Kit.TEXT)
	var name_: String = w.name_of(first.k)
	_progress(Rect2(at.x, at.y + b + hud.px(6), hud.px(38 * 5 + 12), hud.px(16)), first.t / first.total, "%s  %d s" % [name_, ceili(first.total - first.t)], u)


## Who is inside. A press lets one out.
func _cargo(o: RefCounted, at: Vector2, u: float) -> void:
	var w: RefCounted = hud.play.world
	var b: float = hud.px(36)
	var i := 0
	for id: int in o.cargo:
		var c: RefCounted = w.unit(id)
		if c == null:
			continue
		var r := Rect2(at + Vector2(i * (b + hud.px(3)), hud.px(4)), Vector2(b, b))
		Kit.button(self, r, u, hud.state("in%d" % id, r))
		Kit.picture(self, Kit.kind(c.d.art), Rect2(r.position, r.size - Vector2(0, hud.px(5))).grow(-u * 2))
		Kit.bar(self, Rect2(r.position.x + u, r.end.y - hud.px(6), b - u * 2, hud.px(5)), c.hp / c.hp_max, Kit.life(c.hp / c.hp_max), maxf(0.0, u - 1.0))
		spots.append({"r": r, "id": "in%d" % id, "act": func() -> void: hud.play.tell({"c": "let_out", "b": o.id, "u": id}), "tip": func() -> Dictionary: return {"name": c.d.name, "text": "Press to let it out."}})
		i += 1
	var used := 0
	for id: int in o.cargo:
		if w.unit(id) != null:
			used += w.cargo_size(w.unit(id))
	Kit.text(self, at + Vector2(0, b + hud.px(16)), "%d / %d places" % [used, o.d.hold], hud.font_px(15), Kit.DIM)
