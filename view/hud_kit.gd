extends RefCounted
## What the HUD is drawn with: colours, fonts, stone and brass, pixel art at whole-number scales.

const Art := preload("res://view/art.gd")

const INK := Color("120d0a")
const DEEP := Color("1c1512")
const STONE := Color("40352d")
const SLAB := Color("4a3d33")
const EDGE := Color("6a5748")
const BRASS := Color("b9833c")
const BRASS_LIT := Color("f1c56b")
const BRASS_DARK := Color("6b4822")
const TEXT := Color("f2e8d8")
const DIM := Color("ab9b87")
const GOOD := Color("7ddc62")
const WARN := Color("f2c14b")
const BAD := Color("ff6a4d")
const SHIELD := Color("7cc4ff")
const ENERGY := Color("c68bff")
const ORE := Color("8fe3f5")
const OIL := Color("8df0b4")

const CRYSTAL := ["....kk......", "...kwck.....", "..kwcck.kk..", "..kwcbkkwck.", "..kwcbkwcbk.", "..kwcbkwcbk.", "k.kwcbkwcbk.", "wkkwcbkwcbk.", "cbkwcbkwcbk.", "cbkwcbkcbbk.", ".bbkcbkcbk..", "...kkkkkk..."]
const DROP := ["....kk....", "....kgk...", "...kggk...", "...kwggk..", "..kwgggk..", ".kwggggdk.", ".kwgggddk.", ".kgggdddk.", "..kgdddk..", "...kkkk..."]
const INKS := {"k": INK, "w": Color("eafcff"), "c": Color("63cfe8"), "b": Color("2a7fa8"), "g": Color("4fd18a"), "d": Color("22805a")}

static var texels := false # lines and stones as big as the texels of the pixel style
static var plain: FontFile
static var bold: FontFile
static var _cut := {}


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


## Text whose middle line is at at.y; way: -1 starts at x, 0 is centred on it, 1 ends there.
static func text(ci: CanvasItem, at: Vector2, s: String, size: int, col := TEXT, way := -1, heavy := false) -> float:
	var f := font(heavy)
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var p := Vector2(at.x - w * (way + 1) / 2.0, at.y + (f.get_ascent(size) - f.get_descent(size)) / 2.0).round()
	var o := maxf(1.0, roundf(size / 16.0))
	ci.draw_string(f, p + Vector2(o, o), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(INK, col.a * 0.9))
	ci.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
	return w


## For text over the land: an outline all round.
static func loud(ci: CanvasItem, at: Vector2, s: String, size: int, col: Color, way := 0) -> void:
	var f := font(true)
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var p := Vector2(at.x - w * (way + 1) / 2.0, at.y + (f.get_ascent(size) - f.get_descent(size)) / 2.0).round()
	ci.draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, maxi(4, size / 4), Color(INK, col.a * 0.85))
	ci.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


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


# --- pictures ---

## A picture at the size it is drawn in: whole-number scale, cut to the box if a little too big, shrunk only when even 1:1 is too big.
static func fit(path: String, box: int, whole := false) -> Texture2D:
	var key := "%s|%d|%s" % [path, box, whole]
	if not _cut.has(key):
		var t: Texture2D = glyph(path) if not path.begins_with("res://") else Art.tex(path)
		_cut[key] = null
		if t != null:
			var img := t.get_image()
			img.convert(Image.FORMAT_RGBA8)
			var used := img.get_used_rect()
			img = img.get_region(used if used.has_area() else Rect2i(0, 0, 1, 1))
			var n := maxi(img.get_width(), img.get_height())
			var k := box / n
			if not whole and n * (k + 1) * 0.74 <= box:
				k += 1
			if k > 0:
				img.resize(img.get_width() * k, img.get_height() * k, Image.INTERPOLATE_NEAREST)
				var w := mini(box, img.get_width())
				var h := mini(box, img.get_height())
				img = img.get_region(Rect2i((img.get_width() - w) / 2, (img.get_height() - h) / 4, w, h))
			else:
				var s := float(box) / n
				img.resize(maxi(1, int(img.get_width() * s)), maxi(1, int(img.get_height() * s)), Image.INTERPOLATE_LANCZOS)
			_cut[key] = ImageTexture.create_from_image(img)
	return _cut[key]


static func glyph(name: String) -> Texture2D:
	var rows: Array = CRYSTAL if name == "ore" else DROP
	var img := Image.create_empty(rows[0].length(), rows.size(), false, Image.FORMAT_RGBA8)
	for y in rows.size():
		for x in rows[y].length():
			if INKS.has(rows[y][x]):
				img.set_pixel(x, y, INKS[rows[y][x]])
	return ImageTexture.create_from_image(img)


static func icon(name: String) -> String:
	return "res://art/icons/%s.png" % name


static func kind(art: String) -> String:
	return "res://art/kinds/%s.png" % art


static func picture(ci: CanvasItem, path: String, box: Rect2, tint := Color.WHITE, whole := false) -> void:
	var t := fit(path, int(minf(box.size.x, box.size.y)), whole)
	if t != null:
		ci.draw_texture(t, (box.position + (box.size - t.get_size()) / 2.0).floor(), tint)


# --- stone and brass ---

## Dressed stone, made once for each size of pixel.
static func stone(grain: int) -> Texture2D:
	var key := "stone%d" % grain
	if not _cut.has(key):
		var rng := RandomNumberGenerator.new()
		rng.seed = 11
		var noise := FastNoiseLite.new()
		noise.seed = 5
		noise.frequency = 0.09
		var img := Image.create_empty(64, 48, false, Image.FORMAT_RGBA8)
		for y in 48:
			for x in 64:
				var row := y / 16
				var bx := (x + (row % 2) * 16) % 32
				var by := y % 16
				var v := noise.get_noise_2d(x, y) * 0.10 + rng.randf_range(-0.025, 0.025)
				v += [0.0, 0.035, -0.03, 0.02, -0.02][(row * 2 + (x + (row % 2) * 16) / 32) % 5]
				if bx == 0 or by == 0:
					v -= 0.16
				elif bx == 1 or by == 1:
					v += 0.07
				elif by == 15 or bx == 31:
					v -= 0.05
				var c := STONE.lightened(v) if v > 0.0 else STONE.darkened(-v * 1.6)
				img.set_pixel(x, y, c)
		img.resize(64 * grain, 48 * grain, Image.INTERPOLATE_NEAREST)
		_cut[key] = ImageTexture.create_from_image(img)
	return _cut[key]


static func rect(ci: CanvasItem, r: Rect2, c: Color) -> void:
	ci.draw_rect(r, c)


static func frame(ci: CanvasItem, r: Rect2, c: Color, w: float) -> void:
	ci.draw_rect(Rect2(r.position, Vector2(r.size.x, w)), c)
	ci.draw_rect(Rect2(r.position.x, r.end.y - w, r.size.x, w), c)
	ci.draw_rect(Rect2(r.position.x, r.position.y + w, w, r.size.y - w * 2), c)
	ci.draw_rect(Rect2(r.end.x - w, r.position.y + w, w, r.size.y - w * 2), c)


## How many pixels a grain of stone has.
static func grain(u: float) -> int:
	return int(u) if texels else int(u) + 1


## A block of the console: stone in a brass band, with plates at the corners.
static func block(ci: CanvasItem, r: Rect2, u: float) -> void:
	ci.draw_texture_rect(stone(grain(u)), r, true)
	band(ci, r, u)


static func band(ci: CanvasItem, r: Rect2, u: float) -> void:
	if texels: # a plain one, or it would be twice as thick
		frame(ci, r, INK, u)
		frame(ci, r.grow(-u), BRASS, u)
		ci.draw_rect(Rect2(r.position + Vector2(u, u), Vector2(r.size.x - u * 2, u)), BRASS_LIT)
		frame(ci, r.grow(-u * 2), INK, u)
		for c: Vector2 in [r.position, Vector2(r.end.x - u * 4, r.position.y), Vector2(r.position.x, r.end.y - u * 4), r.end - Vector2(u, u) * 4]:
			ci.draw_rect(Rect2(c, Vector2(u, u) * 4), INK)
			ci.draw_rect(Rect2(c + Vector2(u, u), Vector2(u, u) * 2), BRASS_LIT)
		return
	frame(ci, r, INK, u)
	frame(ci, r.grow(-u), BRASS_DARK, u * 3)
	frame(ci, r.grow(-u), BRASS, u * 2)
	ci.draw_rect(Rect2(r.position + Vector2(u, u), Vector2(r.size.x - u * 2, u)), BRASS_LIT)
	frame(ci, r.grow(-u * 4), INK, u)
	var s := u * 9
	for c: Vector2 in [r.position, Vector2(r.end.x - s, r.position.y), Vector2(r.position.x, r.end.y - s), r.end - Vector2(s, s)]:
		var q := Rect2(c, Vector2(s, s))
		ci.draw_rect(q, INK)
		ci.draw_rect(q.grow(-u), BRASS)
		ci.draw_rect(Rect2(q.position + Vector2(u, u), Vector2(s - u * 2, u)), BRASS_LIT)
		ci.draw_rect(Rect2(q.position + Vector2(u, s - u * 2), Vector2(s - u * 2, u)), BRASS_DARK)
		ci.draw_rect(q.grow(-u * 3), BRASS_DARK)
		ci.draw_rect(q.grow(-u * 4), INK)


## A hollow to put things in.
static func well(ci: CanvasItem, r: Rect2, u: float, deep := 1.0) -> void:
	frame(ci, r, Color(INK, minf(1.0, deep + 0.25)), u)
	ci.draw_rect(r.grow(-u), Color(DEEP, deep))
	ci.draw_rect(Rect2(r.position + Vector2(0, r.size.y), Vector2(r.size.x, u)), Color(EDGE, 0.7))


## A button: state is 0 at rest, 1 under the pointer, 2 held down, 3 switched on, 4 not to be had.
static func button(ci: CanvasItem, r: Rect2, u: float, state := 0) -> void:
	ci.draw_rect(r, INK)
	var q := r.grow(-u)
	var face: Color = [SLAB, SLAB.lightened(0.10), SLAB.darkened(0.3), Color("5a4122"), STONE.darkened(0.25)][state]
	ci.draw_rect(q, face)
	if state != 4:
		ci.draw_rect(Rect2(q.position, Vector2(q.size.x, u)), face.lightened(0.18) if state != 2 else INK)
		ci.draw_rect(Rect2(q.position.x, q.end.y - u, q.size.x, u), face.darkened(0.35))
	if state in [1, 3]:
		frame(ci, r, BRASS_LIT if state == 3 else BRASS, u)


static func bar(ci: CanvasItem, r: Rect2, part: float, col: Color, u := 1.0) -> void:
	ci.draw_rect(r, INK)
	var q := r.grow(-u)
	ci.draw_rect(q, col.darkened(0.75))
	var w := roundf(q.size.x * clampf(part, 0.0, 1.0))
	if w > 0.0:
		ci.draw_rect(Rect2(q.position, Vector2(w, q.size.y)), col.darkened(0.12))
		ci.draw_rect(Rect2(q.position, Vector2(w, maxf(1.0, floorf(q.size.y / 3.0)))), col.lightened(0.25))


static func life(part: float) -> Color:
	return GOOD if part > 0.66 else (WARN if part > 0.33 else BAD)


## Darkens what is left of a wait, a hand going round clockwise from the top.
static func sweep(ci: CanvasItem, r: Rect2, left: float) -> void:
	if left <= 0.0:
		return
	if left >= 0.999:
		ci.draw_rect(r, Color(INK, 0.55))
		return
	var mid := r.get_center()
	var pts := PackedVector2Array([mid])
	var from := (1.0 - left) * TAU
	var stops: Array[float] = [from]
	for c: float in [0.125, 0.375, 0.625, 0.875]:
		if c * TAU > from + 0.001:
			stops.append(c * TAU)
	stops.append(TAU)
	for a in stops:
		var d := Vector2(sin(a), -cos(a))
		pts.append(mid + d * (r.size.x / 2.0 / maxf(absf(d.x), absf(d.y))))
	if pts.size() >= 3:
		ci.draw_colored_polygon(pts, Color(INK, 0.55))


static func clock(seconds: float) -> String:
	var s := maxi(0, int(seconds))
	return "%d:%02d" % [s / 60, s % 60] if s < 3600 else "%d:%02d:%02d" % [s / 3600, s / 60 % 60, s % 60]
