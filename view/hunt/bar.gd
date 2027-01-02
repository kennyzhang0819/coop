extends Control
## The bar of the hunt: the monster in the middle with its life as a thick ring, its four skills large at its sides, the calls smaller beside
## them; what is ready is lit, what is not is dark and fills. Over it a golden sign when three cards wait. hunt.gd has the keys. docs/hud.md

const Brush := preload("res://view/hud/brush.gd")
const Settings := preload("res://view/settings.gd")
const EMBER := Color("ff8a5c")
const SKILL := 64.0
const CALL := 46.0
const FACE := 100.0
const LETTERS := {"q": "Q", "w": "W", "e": "E", "r": "R"}
const LIT := 0.5 # seconds of light when something becomes ready

var hunt: Control
var hud: CanvasLayer
var spots: Array = []
var _ready_at := {} # id -> when it became ready, in milliseconds; -1 while it is not
var _life := 1.0 # the pale end of the ring, which follows what was struck off
var _old := 0


func _init(h: Control) -> void:
	hunt = h
	hud = h.hud
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	set_anchors_preset(Control.PRESET_FULL_RECT)


func px(v: float) -> float:
	return hud.px(v)


func face_mid() -> Vector2:
	return Vector2(roundf(hud.view.x / 2.0), hud.view.y - px(FACE / 2.0 + 14.0))


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	var w: RefCounted = hunt.w
	if hud.menu.visible or w != hunt.play.world:
		return
	var m: RefCounted = hunt.m
	var now := Time.get_ticks_msec()
	_monster(w, m, clampf((now - _old) / 1000.0, 0.0, 0.1))
	_old = now
	var mid := face_mid()
	var y: float = hud.view.y - px(14.0 + SKILL / 2.0)
	var step := px(SKILL + 10.0)
	var near := px(FACE / 2.0 + 20.0 + SKILL / 2.0)
	var x := [mid.x - near - step, mid.x - near, mid.x + near, mid.x + near + step]
	var all: Array = m.skills(w)
	for i in all.size():
		var s: Dictionary = all[i]
		var id: String = s.k
		_round(Vector2(x[i], y), px(SKILL / 2.0), Brush.icon(s.icon), LETTERS[id], id, s.err == "", s.left, s.cd)
		if s.n >= 0: # how often, if more than once
			_dots(Vector2(x[i], y + px(SKILL / 2.0 - 3.0)), s.n, 2)
		_spot(Vector2(x[i], y), px(SKILL / 2.0), id, func() -> void: hunt._arm({"skill": id}), func() -> Dictionary: return {"name": s.name, "key": LETTERS[id], "text": s.text, "lines": [["Cooldown", "%d s" % int(s.cd)]]})
	# who can be called
	var b := px(CALL / 2.0)
	var at := Vector2(x[3] + px(SKILL / 2.0 + 34.0) + b, hud.view.y - px(30.0) - b)
	var n := 1
	for t: Dictionary in m.troops(w):
		_call(w, t, n, at, b)
		at.x += px(CALL + 8.0)
		n += 1
	# the way home, on the other side
	var home := Vector2(x[0] - px(SKILL / 2.0 + 34.0) - b, hud.view.y - px(30.0) - b)
	_round(home, b, Brush.icon("recall"), "B", "home", m.it(w) != null, 0.0, 1.0)
	_spot(home, b, "home", func() -> void: hunt.play.tell({"c": "home"}), func() -> Dictionary: return {"name": "Recall", "key": "B", "text": "Channel for 5 s, then return to the Maw with all units nearby. At the Maw: go back to where you were."})
	# the boons one has, small, from there to the left
	var q := Vector2(home.x - b - px(24), home.y + b - px(13))
	for i: int in m.taken.size():
		var boon: Dictionary = m.BOONS[m.taken[i]]
		var p := q - Vector2(px(29) * (i % 6), px(29) * (i / 6))
		Brush.frame(self, "a_dab", Rect2(p - Vector2.ONE * px(13), Vector2.ONE * px(26)))
		Brush.picture(self, Brush.icon(boon.icon), Rect2(p - Vector2.ONE * px(10), Vector2.ONE * px(20)))
		_spot(p, px(13), "has_%d" % i, Callable(), func() -> Dictionary: return {"name": boon.name, "text": boon.text})
	if not m.offers.is_empty() and w.state == "playing":
		if hunt.open:
			_cards(m, now)
		else:
			_sign(m, now)


## Its picture, its life round it, and how near the next size is as a thin line outside.
func _monster(w: RefCounted, m: RefCounted, delta: float) -> void:
	var me: RefCounted = w.players[0]
	var h: RefCounted = m.it(w)
	var mid := face_mid()
	var r := px(FACE / 2.0)
	var box := Rect2(mid - Vector2(r, r), Vector2(r, r) * 2.0)
	Brush.frame(self, "a_dab", box.grow(px(7)))
	Brush.picture(self, Brush.kind(w.Defs.UNITS[me.c.hero.kind].face), box.grow(-px(13)), Color.WHITE if h != null else Color(0.3, 0.3, 0.34))
	var part: float = h.hp / h.hp_max if h != null else 0.0
	_life = maxf(part, _life - delta * 0.5) if Settings.motion and h != null else part
	var ring := r - px(3)
	draw_circle(mid, ring, Color(0.05, 0.04, 0.05, 0.9), false, px(10), true)
	_arc(mid, ring, _life, Color(Brush.CREAM, 0.85), px(7))
	if part > 0.0:
		var low := part < 0.34 and Settings.motion
		var col := Brush.life(part)
		_arc(mid, ring, part, col.lerp(Color.WHITE, 0.35 + 0.35 * sin(Time.get_ticks_msec() * 0.009)) if low else col, px(7))
	var needs: int = me.hero_needs()
	_arc(mid, r + px(6), float(me.hero_kills) / needs if needs > 0 else 1.0, EMBER, px(2.5))
	if h == null:
		Brush.text(self, mid, str(ceili(maxf(0.0, (me.hero_back - w.tick) * w.DT))), hud.font_px(38), Brush.CREAM, 0, true, true)
	var low_ := Vector2(mid.x, mid.y + r - px(4)) # how large it is
	draw_circle(low_, px(13), Color(0.07, 0.05, 0.06, 0.95), true, -1.0, true)
	draw_circle(low_, px(13), EMBER, false, px(1.5), true)
	Brush.text(self, low_, str(me.hero_level), hud.font_px(18), EMBER, 0, true)
	_spot(mid, r, "hero", hunt.hero, func() -> Dictionary: return {"name": "%s, size %d" % [me.c.name, me.hero_level], "key": "F", "text": "Kills inside its circle count twice. Select it and follow it with the camera.",
		"lines": [["Health", "%d / %d" % [ceili(h.hp), roundi(h.hp_max)]] if h != null else ["Returns after", "%d s" % ceili((me.hero_back - w.tick) * w.DT)], ["To the next size", "%d / %d" % [me.hero_kills, needs] if needs > 0 else "Full grown"]]})


func _arc(mid: Vector2, r: float, part: float, col: Color, wide: float) -> void:
	if part > 0.0:
		draw_arc(mid, r, -PI / 2.0, -PI / 2.0 + TAU * minf(part, 1.0), 64, col, wide, true)


## A round one: lit while it can be had, else dark with its time as a sweep and a number.
func _round(mid: Vector2, r: float, pic: String, key: String, id: String, can: bool, left: float, whole: float) -> void:
	var now := Time.get_ticks_msec()
	var on: bool = hunt.arm.get("skill", hunt.arm.get("call", "")) == id
	var over: bool = mid.distance_to(hunt.play.orders.mouse) < r
	var box := Rect2(mid - Vector2(r, r), Vector2(r, r) * 2.0)
	if not can:
		_ready_at[id] = -1
	elif _ready_at.get(id, 0) == -1:
		_ready_at[id] = now
	var new := 1.0 - clampf((now - _ready_at.get(id, 0)) / 1000.0 / LIT, 0.0, 1.0) if can and Settings.motion else 0.0
	if can: # a soft light behind it
		for q: Array in [[1.24, 0.07], [1.12, 0.15]]:
			draw_circle(mid, r * (q[0] + new * 0.25), Color(Brush.GOLD, q[1] + new * 0.25), true, -1.0, true)
	Brush.frame(self, "a_dab", box.grow(r * 0.06), Color(1.5, 1.4, 1.6) if over and can else Color.WHITE)
	if on:
		draw_circle(mid, r * 0.95, Color(EMBER, 0.45), true, -1.0, true)
	Brush.picture(self, pic, box.grow(-r * 0.2), Color.WHITE if can else Color(0.42, 0.40, 0.45))
	if left > 0.0 and not can:
		Brush.pie(self, mid, r * 0.94, clampf(left / maxf(0.1, whole), 0.0, 1.0), Color(0.03, 0.02, 0.04, 0.72))
		Brush.text(self, mid, str(ceili(left)) if left >= 1.0 else "%.1f" % left, hud.font_px(r / px(1) * 0.78), Brush.CREAM, 0, true, true)
	var used := clampf((now - hunt._flash.get(id, -999)) / 250.0, 0.0, 1.0)
	if used < 1.0:
		draw_circle(mid, r, Color(1, 1, 1, 0.5 * (1.0 - used)), true, -1.0, true)
	Brush.frame(self, "a_ring", box.grow(r * 0.10 + (px(2) if on else 0.0)), EMBER if on else (Brush.GOLD if can else Color(Brush.DIM, 0.35)))
	if key != "":
		Brush.text(self, box.position + Vector2(r * 0.16, r * 0.22), key, hud.font_px(18 if r > px(28) else 15), Brush.GOLD if can else Brush.DIM, 0, true, true)


func _call(w: RefCounted, t: Dictionary, n: int, mid: Vector2, b: float) -> void:
	var kind: String = t.kind
	var locked: bool = t.err.begins_with("Needs")
	_round(mid, b, Brush.kind(w.Defs.UNITS[t.kind].face), "" if locked else str(n), kind, t.err == "", t.left if t.charges == 0 and not locked else 0.0, t.back)
	if locked: # the size it waits for
		Brush.text(self, mid, t.err.get_slice("size ", 1), hud.font_px(22), EMBER, 0, true, true)
	else:
		_dots(mid - Vector2(0, b + px(8)), t.charges, t.most)
	Brush.text(self, mid + Vector2(0, b + px(8)), str(t.cost), hud.font_px(14), Brush.BAD if w.players[0].ore < t.cost and not locked else Color("a8ecff", 0.45 if locked else 1.0), 0, true, true)
	_spot(mid, b, "call_" + kind, func() -> void: hunt._arm({"call": kind}), func() -> Dictionary: return {"name": ("%d %s" % [t.n, t.name]) if t.n > 1 else t.name, "key": str(n), "costs": [["ore", str(t.cost)]], "text": t.text, "bad": t.err if locked else ""})


## How many there are of how many.
func _dots(mid: Vector2, n: int, most: int) -> void:
	if most < 2:
		return
	for i in most:
		var p := mid + Vector2((i - (most - 1) / 2.0) * px(9), 0)
		draw_circle(p, px(3.8), Color(0.05, 0.04, 0.05, 0.9), true, -1.0, true)
		draw_circle(p, px(2.6), Brush.GOLD if i < n else Color(0.36, 0.33, 0.34), true, -1.0, true)


## Something waits to be chosen.
func _sign(m: RefCounted, now: int) -> void:
	var mid := face_mid() - Vector2(0, px(FACE / 2.0 + 44.0))
	var r := px(21)
	var beat := 0.5 + 0.5 * sin(now / 260.0) if Settings.motion else 0.5
	for q: Array in [[1.5, 0.10], [1.25, 0.22]]:
		draw_circle(mid, r * (q[0] + 0.15 * beat), Color(Brush.GOLD, q[1]), true, -1.0, true)
	draw_circle(mid, r, Brush.GOLD.lerp(Color.WHITE, 0.25 * beat), true, -1.0, true)
	draw_circle(mid, r, Brush.INK, false, px(1.5), true)
	Brush.text(self, mid, str(m.offers.size()), hud.font_px(25), Brush.INK, 0, true)
	Brush.text(self, mid + Vector2(-r - px(5), -px(12)), "C", hud.font_px(18), Brush.GOLD, 0, true, true)
	_spot(mid, r, "offer", func() -> void: hunt.open = true, func() -> Dictionary: return {"name": "Choose an upgrade", "key": "C"})


## The three cards, high up, so that one sees the monster: the fight goes on.
func _cards(m: RefCounted, _now: int) -> void:
	var three: Array = m.offers[0]
	var s := Vector2(px(226), px(190))
	var gap := px(20)
	var at := Vector2((hud.view.x - s.x * three.size() - gap * (three.size() - 1)) / 2.0, px(64)).round()
	for i in three.size():
		var b: Dictionary = m.BOONS[three[i]]
		var r := Rect2(at, s)
		var over: bool = r.has_point(hunt.play.orders.mouse)
		for k in 2:
			hud.draw_box(self, r)
		if over:
			Brush.edge(self, r.grow(px(1)), Color(Brush.GOLD, 0.9), px(2))
		var mid := Vector2(r.get_center().x, r.position.y + px(48))
		var pic := Rect2(mid - Vector2.ONE * px(31), Vector2.ONE * px(62))
		Brush.frame(self, "a_dab", pic.grow(px(3)))
		Brush.picture(self, Brush.icon(b.icon), pic.grow(-px(8)))
		Brush.frame(self, "a_ring", pic.grow(px(4)), Brush.GOLD if over else Color(Brush.CREAM, 0.7))
		Brush.text(self, r.position + Vector2(px(18), px(20)), str(i + 1), hud.font_px(24), Brush.GOLD, 0, true, true)
		Brush.fitted(self, Vector2(mid.x, r.position.y + px(104)), b.name, hud.font_px(22), s.x - px(20), Brush.GOLD if over else Brush.CREAM, 0, true, true)
		var y := r.position.y + px(130)
		for l in Brush.lines(b.text, hud.font_px(17), s.x - px(30)):
			Brush.text(self, Vector2(mid.x, y), l, hud.font_px(17), Brush.CREAM, 0)
			y += px(20)
		var n := i
		spots.append({"r": r, "id": "card_%d" % i, "act": func() -> void: hunt.choose(n), "tip": null})
		hud.walls[self].append(r)
		at.x += s.x + gap


func _spot(mid: Vector2, r: float, id: String, act: Callable, tip: Callable) -> void:
	var s := {"r": Rect2(mid - Vector2(r, r), Vector2(r, r) * 2.0), "id": id, "tip": tip if hunt.arm.is_empty() else null}
	if act.is_valid():
		s.act = act
	spots.append(s)
