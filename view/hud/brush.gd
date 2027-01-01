extends RefCounted
## What the HUD is drawn with: the painted pictures of art/hud/ (made by tools/hud/) and text.

const DIR := "res://art/hud/"
const INK := Color("1d1730")
const CREAM := Color("fbf0d6")
const DIM := Color("c3b7a6")
const GOLD := Color("ffce62")
const GOOD := Color("86dc5c")
const WARN := Color("ffc545")
const BAD := Color("ff7358")
const SHIELD := Color("78ccff")
const ENERGY := Color("c795ff")
const OIL := Color("8df0b4")

static var plain: FontFile
static var bold: FontFile

static var skin := "b" # the ground of it all: frames_<skin>/, glass unless one chooses, "" the stroke; made by tools/hud/skins.py
static var own := Color.WHITE # the player's colour, of the cloth in icons
static var dye := Color.WHITE # and in portraits: what the unit's shader makes of it

static var _kept := {}


## The player's colour, as view/shaders3d/unit_painted.gdshader lays it on.
static func dye_with(c: Color) -> void:
	own = c
	var l := c.srgb_to_linear()
	var grey := l.r * 0.3 + l.g * 0.6 + l.b * 0.1
	dye = (Color(maxf(0.01, lerpf(grey, l.r, 1.5)), maxf(0.01, lerpf(grey, l.g, 1.5)), maxf(0.01, lerpf(grey, l.b, 1.5))).linear_to_srgb()) * Color(1.05, 1.05, 1.05)


## A picture of art/hud/, or null. With mipmaps: it is drawn in many sizes.
static func tex(name: String) -> Texture2D:
	if not _kept.has(name):
		_kept[name] = null
		var path := DIR + name + ".webp"
		if FileAccess.file_exists(path):
			var i := Image.new()
			if i.load_webp_from_buffer(FileAccess.get_file_as_bytes(path)) == OK:
				i.convert(Image.FORMAT_RGBA8)
				i.fix_alpha_edges()
				i.generate_mipmaps()
				_kept[name] = ImageTexture.create_from_image(i)
	return _kept[name]


## Lets go of one that is large and not needed any more.
static func forget(name: String) -> void:
	_kept.erase(name)


## A picture of art/hud/, in the middle of a box, as large as it may be.
static func picture(ci: CanvasItem, path: String, box: Rect2, tint := Color.WHITE) -> void:
	var t := tex(path)
	if t == null:
		return
	var k := minf(box.size.x / t.get_width(), box.size.y / t.get_height())
	var s := t.get_size() * k
	var r := Rect2(box.position + (box.size - s) / 2.0, s)
	ci.draw_texture_rect(t, r, false, tint)
	var cloth := tex(path.get_base_dir() + "/dye/" + path.get_file())
	if cloth != null:
		ci.draw_texture_rect(cloth, r, false, tint * (dye if path.begins_with("faces") else own))


static func frame(ci: CanvasItem, name: String, r: Rect2, tint := Color.WHITE) -> void:
	ci.draw_texture_rect(ground(name), r, false, tint)


static func ground(name: String) -> Texture2D:
	return tex(("frames/" if skin == "" else "frames_%s/" % skin) + name)


## Lays a part of a frame side by side instead of pulling it long, for what has stitches or a grain.
static func _tiled(ci: CanvasItem, t: Texture2D, to: Rect2, from: Rect2, k: float, tint: Color) -> void:
	var n := Vector2.ONE
	var size := from.size
	for i in 2:
		var want: float = to.size[i] / k
		if absf(want - from.size[i]) < 1.0:
			continue
		if want < from.size[i]: # a shorter piece of it, cut where it repeats itself, or else between two stitches
			var cut := 160.0 if want >= 120.0 else 20.0
			size[i] = clampf(roundf(want / cut) * cut, cut, from.size[i])
		else:
			n[i] = maxf(1.0, roundf(want / from.size[i]))
	var s := to.size / n
	for y in int(n.y):
		for x in int(n.x):
			ci.draw_texture_rect_region(t, Rect2(to.position + Vector2(x, y) * s, s), Rect2(from.position, size), tint)


## Three parts side by side: the ends keep their shape, `a` and `b` of the picture's pixels wide.
static func long(ci: CanvasItem, name: String, r: Rect2, a: float, b: float, tint := Color.WHITE, back := false) -> void:
	var t := ground(name)
	var s := t.get_size()
	var k := r.size.y / s.y
	var w := minf(1.0, r.size.x / ((a + b) * k))
	var x0 := a * k * w
	var x1 := b * k * w
	var parts := [[0.0, a, 0.0, x0], [a, s.x - b, x0, r.size.x - x1], [s.x - b, s.x, r.size.x - x1, r.size.x]]
	if back:
		ci.draw_set_transform(Vector2(r.position.x * 2.0 + r.size.x, 0), 0.0, Vector2(-1, 1))
	for p: Array in parts:
		if p[3] > p[2] and skin != "" and p == parts[1]:
			_tiled(ci, t, Rect2(r.position.x + p[2], r.position.y, p[3] - p[2], r.size.y), Rect2(p[0], 0, p[1] - p[0], s.y), k, tint)
		elif p[3] > p[2]:
			ci.draw_texture_rect_region(t, Rect2(r.position.x + p[2], r.position.y, p[3] - p[2], r.size.y), Rect2(p[0], 0, p[1] - p[0], s.y), tint)
	if back:
		ci.draw_set_transform(Vector2.ZERO)


## Nine parts, the edges `m` of the picture's pixels wide and `e` on the screen.
static func page(ci: CanvasItem, name: String, r: Rect2, e: float, m := 40.0, tint := Color.WHITE) -> void:
	var t := ground(name)
	var s := t.get_size()
	e = minf(e, minf(r.size.x, r.size.y) / 2.0)
	var from := [[0.0, m], [m, s.x - m], [s.x - m, s.x]]
	var fromy := [[0.0, m], [m, s.y - m], [s.y - m, s.y]]
	var to := [[0.0, e], [e, r.size.x - e], [r.size.x - e, r.size.x]]
	var toy := [[0.0, e], [e, r.size.y - e], [r.size.y - e, r.size.y]]
	for y in 3:
		for x in 3:
			if skin != "" and (x == 1 or y == 1):
				_tiled(ci, t, Rect2(r.position + Vector2(to[x][0], toy[y][0]), Vector2(to[x][1] - to[x][0], toy[y][1] - toy[y][0])), Rect2(from[x][0], fromy[y][0], from[x][1] - from[x][0], fromy[y][1] - fromy[y][0]), e / m, tint)
				continue
			ci.draw_texture_rect_region(t, Rect2(r.position + Vector2(to[x][0], toy[y][0]), Vector2(to[x][1] - to[x][0], toy[y][1] - toy[y][0])),
				Rect2(from[x][0], fromy[y][0], from[x][1] - from[x][0], fromy[y][1] - fromy[y][0]), tint)


## A stroke of the brush as long as what is left.
static func bar(ci: CanvasItem, r: Rect2, part: float, col: Color, under := Color(0.07, 0.05, 0.13, 0.9)) -> void:
	var t := ground("a_bar")
	ci.draw_texture_rect(t, r.grow_individual(r.size.y * 0.22, r.size.y * 0.3, r.size.y * 0.22, r.size.y * 0.3), false, under)
	var w := clampf(part, 0.0, 1.0)
	if w > 0.0:
		ci.draw_texture_rect_region(t, Rect2(r.position, Vector2(r.size.x * w, r.size.y)), Rect2(0, 0, t.get_width() * w, t.get_height()), col)


## The first part of a ring, from the top clockwise.
static func part_ring(ci: CanvasItem, name: String, r: Rect2, part: float, col := Color.WHITE) -> void:
	if part <= 0.0:
		return
	var n := maxi(3, ceili(36 * minf(part, 1.0)))
	var pts := PackedVector2Array([r.get_center()])
	var uvs := PackedVector2Array([Vector2(0.5, 0.5)])
	for i in n + 1:
		var a := minf(part, 0.9999) * i / n * TAU
		var d := Vector2(sin(a), -cos(a)) * 0.5
		pts.append(r.get_center() + d * r.size)
		uvs.append(Vector2(0.5, 0.5) + d)
	ci.draw_polygon(pts, PackedColorArray([col]), uvs, ground(name))


static func life(part: float) -> Color:
	return GOOD if part > 0.66 else (WARN if part > 0.33 else BAD)


## What is left of a wait, a hand going round clockwise.
static func pie(ci: CanvasItem, mid: Vector2, r: float, left: float, col := Color(0.10, 0.08, 0.18, 0.66)) -> void:
	if left <= 0.0:
		return
	if left >= 0.999:
		ci.draw_circle(mid, r, col, true, -1.0, true)
		return
	var pts := PackedVector2Array([mid])
	var n := maxi(3, int(28 * left))
	for i in n + 1:
		var a := (1.0 - left + left * i / n) * TAU
		pts.append(mid + Vector2(sin(a), -cos(a)) * r)
	ci.draw_colored_polygon(pts, col)


## Text whose middle line is at at.y; way: -1 starts at x, 0 is centred on it, 1 ends there. `edge`: an outline, for what lies on a picture.
static func text(ci: CanvasItem, at: Vector2, s: String, size: int, col := CREAM, way := -1, heavy := false, edge := false) -> float:
	var f := font(heavy)
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var p := Vector2(at.x - w * (way + 1) / 2.0, at.y + (f.get_ascent(size) - f.get_descent(size)) / 2.0).round()
	if edge:
		ci.draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, maxi(4, roundi(size * 0.32)), Color(INK, col.a * 0.92))
	ci.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
	return w


## As large as `size` if that fits into `room`, else smaller.
static func fitted(ci: CanvasItem, at: Vector2, s: String, size: int, room: float, col := CREAM, way := -1, heavy := false, edge := false) -> void:
	while size > 10 and wide(s, size, heavy) > room:
		size -= 1
	text(ci, at, s, size, col, way, heavy, edge)


static func font(heavy: bool) -> FontFile:
	if plain == null:
		plain = _font("500")
		bold = _font("600")
	return bold if heavy else plain


static func _font(w: String) -> FontFile:
	var f := FontFile.new()
	f.data = FileAccess.get_file_as_bytes("res://art/fonts/barlow-condensed-%s.ttf" % w)
	return f


static func wide(s: String, size: int, heavy := false) -> float:
	return font(heavy).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


static func lines(s: String, size: int, width: float) -> PackedStringArray:
	var out := PackedStringArray()
	var now := ""
	for w in s.split(" ", false):
		var more := w if now == "" else now + " " + w
		if now != "" and wide(more, size) > width:
			out.append(now)
			now = w
		else:
			now = more
	if now != "":
		out.append(now)
	return out


static func clock(seconds: float) -> String:
	var s := maxi(0, int(seconds))
	return "%d:%02d" % [s / 60, s % 60] if s < 3600 else "%d:%02d:%02d" % [s / 3600, s / 60 % 60, s % 60]


## The name of a picture, for picture(): an icon, or the portrait of a kind.
static func icon(name: String) -> String:
	return "icons/" + name


static func kind(art: String) -> String:
	return "faces/" + art


## Lines round a box.
static func edge(ci: CanvasItem, r: Rect2, c: Color, w: float) -> void:
	ci.draw_rect(Rect2(r.position, Vector2(r.size.x, w)), c)
	ci.draw_rect(Rect2(r.position.x, r.end.y - w, r.size.x, w), c)
	ci.draw_rect(Rect2(r.position.x, r.position.y + w, w, r.size.y - w * 2), c)
	ci.draw_rect(Rect2(r.end.x - w, r.position.y + w, w, r.size.y - w * 2), c)
