extends RefCounted
## The mouse pointer: a brass arrow, a green one over what is ours, a target when something is aimed, filled
## when a click would be an attack on whoever is in it.

const Kit := preload("res://view/hud_kit.gd")
const ARROW := [
	"k...........", "kk..........", "kwk.........", "kwwk........", "kwbwk.......", "kwbbwk......", "kwbbbwk.....", "kwbbbbwk....",
	"kwbbbbbwk...", "kwbbbbbbwk..", "kwbbbbkkkkk.", "kwbkwbk.....", "kwk.kwbk....", "kk..kwbk....", "k....kwbk...", ".....kkk...."]
const SIZE := 17

var play: Node
var shape := "arrow" # what it looks like, for tests
var _now := ""
var _made := {}


func _init(p: Node) -> void:
	play = p


func update(u: RefCounted) -> void:
	var want := "arrow"
	var a: Dictionary = play.orders.aim
	var foe: bool = u != null and play.select.foe(u)
	if not a.is_empty() and not play.hud.solid(play.orders.mouse):
		want = "none" if a.t == "build" else ("aim_red" if a.t == "amove" or foe else "aim_green")
		if a.t == "amove" and u != null:
			want = "aim_hit" if play.orders.can_attack(u) else "aim_dim"
		if a.t == "cast" and u != null:
			var us: Array = play.orders.casters()
			if not us.any(func(c: RefCounted) -> bool: return play.world.good_target(c, a.a, u)):
				want = "aim_dim"
			elif play.world.Defs.ABILITIES[a.a].get("aim", "") == "enemy":
				want = "aim_hit"
		if a.t == "cast" and u == null and play.world.Defs.ABILITIES[a.a].get("aim", "") != "point":
			want = "aim_dim"
	elif u != null:
		want = "arrow_red" if foe else ("arrow_green" if u.owner == 0 else "arrow_gold")
	want += ":%d" % maxi(1, roundi(play.hud.scale_of * 1.4))
	shape = want.get_slice(":", 0)
	if want == _now or DisplayServer.get_name() == "headless":
		return
	_now = want
	var name := want.get_slice(":", 0)
	var k := want.get_slice(":", 1).to_int()
	if name == "none":
		name = "aim_dim"
	Input.set_custom_mouse_cursor(picture(name, k), Input.CURSOR_ARROW, Vector2.ZERO if name.begins_with("arrow") else Vector2.ONE * (SIZE * k / 2))


func picture(name: String, k: int) -> ImageTexture:
	var key := "%s%d" % [name, k]
	if _made.has(key):
		return _made[key]
	var col: Color = {"arrow": Kit.BRASS_LIT, "arrow_red": Kit.BAD, "arrow_green": Kit.GOOD, "arrow_gold": Kit.WARN, "aim_red": Kit.BAD, "aim_hit": Kit.BAD, "aim_green": Kit.GOOD, "aim_dim": Kit.DIM}[name]
	var img := Image.create_empty(SIZE, SIZE, false, Image.FORMAT_RGBA8)
	if name.begins_with("arrow"):
		for y in ARROW.size():
			for x in ARROW[y].length():
				var c: String = ARROW[y][x]
				if c != ".":
					img.set_pixel(x, y, {"k": Kit.INK, "w": col.lightened(0.45), "b": col}[c])
	else:
		for pass_ in 2:
			for y in SIZE:
				for x in SIZE:
					var d := Vector2(x - 8, y - 8)
					var full := name == "aim_hit" and d.length() <= 3.0 # somebody is in it
					var on := full or absf(d.length() - 6.0) < 0.75 and minf(absf(d.x), absf(d.y)) > 1.0 or minf(absf(d.x), absf(d.y)) == 0.0 and d.length() >= 4.0 and d.length() <= 8.0 or d == Vector2.ZERO
					if on and pass_ == 1:
						img.set_pixel(x, y, col)
					elif on:
						for o: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
							if Rect2i(0, 0, SIZE, SIZE).has_point(Vector2i(x, y) + o):
								img.set_pixel(x + o.x, y + o.y, Kit.INK)
	img.resize(SIZE * k, SIZE * k, Image.INTERPOLATE_NEAREST)
	_made[key] = ImageTexture.create_from_image(img)
	return _made[key]
