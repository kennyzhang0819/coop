extends Node
## What one sees while a map is built: its shape, its name and how far it is.
##     var l := Loading.over(self, "The Moor", world.map, look)    l.say("Cliffs", 0.4)    l.done()
## `say` draws at once, in the middle of a long function, so nothing has to be cut into threads. It speaks to the RenderingServer
## itself, as whatever a node draws waits for the end of the frame.
## `over` while one is up gives that one: what is built on the way takes its share of the same bar.

const Brush := preload("res://view/hud/brush.gd")
const DARK := Color("0d0b10")
const LIGHT := Color("e8dcc0")

static var steps: Array[String] = [] # what the last one said, for tests
static var _up: Node

var _shape: ImageTexture
var _name := ""
var _mission := {}
var _tone := DARK
var _view := RID()
var _canvas := RID()
var _item := RID()
var _part := 0.0
var _shares: Array[Vector2] = [Vector2(0.0, 1.0)] # from and to, one for each that builds


## `mission`, as prepare.gd lists them: then one sees its picture and what it is about, not the map.
static func over(node: Node, name: String, map: Dictionary, look: Dictionary, mission := {}) -> Node:
	if is_instance_valid(_up) and _up.is_inside_tree() and not _up.is_queued_for_deletion():
		_up._shares.append(Vector2(_up._part, lerpf(_up._part, _up._shares[-1].y, 0.6)))
		return _up
	var l := new()
	_up = l
	steps.clear()
	l._name = name
	l._tone = look.get("void", DARK)
	l._mission = mission
	node.add_child(l)
	if node.is_inside_tree() and DisplayServer.get_name() != "headless" and RenderingServer.render_loop_enabled:
		l._shape = ImageTexture.create_from_image(picture(map, look))
		l._view = node.get_viewport().get_viewport_rid()
		l._canvas = RenderingServer.canvas_create()
		l._item = RenderingServer.canvas_item_create()
		RenderingServer.canvas_item_set_parent(l._item, l._canvas)
		RenderingServer.viewport_attach_canvas(l._view, l._canvas)
		RenderingServer.viewport_set_canvas_stacking(l._view, l._canvas, 120, 0)
	l.say("", 0.0)
	return l


## A word from deep inside what is being built, if somebody is looking; the bar stays where it is.
static func whisper(what: String) -> void:
	if is_instance_valid(_up) and _up.is_inside_tree() and not _up.is_queued_for_deletion():
		_up.say(what, 0.0)


func say(what: String, part: float) -> void:
	_part = maxf(_part, lerpf(_shares[-1].x, _shares[-1].y, clampf(part, 0.0, 1.0)))
	steps.append(what)
	if not _item.is_valid():
		return
	_draw_on(_item, get_viewport().get_visible_rect().size, what, _part)
	RenderingServer.force_draw()


func done() -> void:
	if _shares.size() > 1:
		_part = _shares.pop_back().y
		return
	queue_free()


func _exit_tree() -> void:
	if _item.is_valid():
		RenderingServer.free_rid(_item)
		RenderingServer.free_rid(_canvas)
		_item = RID()


## The map's cells in its colours, a pixel each.
static func picture(map: Dictionary, look: Dictionary) -> Image:
	var ground: Color = look.get("bounce", Color("6a5a48"))
	var cols: Array[Color] = [look.get("void", DARK).lightened(0.05), ground.lerp(LIGHT, 0.12), ground.lerp(LIGHT, 0.38), ground.lerp(LIGHT, 0.6), ground.darkened(0.35)]
	var w := int(map.size[0])
	var h := int(map.size[1])
	var b := PackedByteArray()
	b.resize(w * h * 3)
	for y in h:
		var row: String = map.rows[y]
		for x in w:
			var c := cols[row.unicode_at(x) - 48]
			var i := (x + y * w) * 3
			b[i] = c.r8
			b[i + 1] = c.g8
			b[i + 2] = c.b8
	return Image.create_from_data(w, h, false, Image.FORMAT_RGB8, b)


func _draw_on(to: RID, s: Vector2, what: String, part: float) -> void:
	RenderingServer.canvas_item_clear(to)
	RenderingServer.canvas_item_add_rect(to, Rect2(Vector2.ZERO, s), _tone.darkened(0.3))
	var art: Texture2D = Brush.tex("missions/" + _mission.id) if not _mission.is_empty() else null
	if art != null:
		_tell(to, s, art, what, part)
		return
	var k := minf(s.x * 0.5 / _shape.get_width(), s.y * 0.6 / _shape.get_height())
	var box := Rect2(Vector2.ZERO, _shape.get_size() * k)
	box.position = Vector2((s.x - box.size.x) / 2.0, s.y * 0.12)
	RenderingServer.canvas_item_add_texture_rect(to, box, _shape.get_rid())
	var u := s.y / 900.0
	Brush.font(true).draw_string(to, Vector2(0, s.y * 0.82), _name, HORIZONTAL_ALIGNMENT_CENTER, s.x, int(44 * u), LIGHT)
	var bar := Rect2(s.x * 0.35, s.y * 0.87, s.x * 0.3, 6 * u)
	RenderingServer.canvas_item_add_rect(to, bar, Color(LIGHT, 0.15))
	RenderingServer.canvas_item_add_rect(to, Rect2(bar.position, Vector2(bar.size.x * clampf(part, 0.0, 1.0), bar.size.y)), LIGHT)
	Brush.font(false).draw_string(to, Vector2(0, s.y * 0.87 + 34 * u), what, HORIZONTAL_ALIGNMENT_CENTER, s.x, int(21 * u), Color(LIGHT, 0.7))


## The mission's picture over the whole window, and low at the left its name, what it is about and its aims.
func _tell(to: RID, s: Vector2, art: Texture2D, what: String, part: float) -> void:
	var size := art.get_size()
	var q := minf(size.x / s.x, size.y / s.y)
	var cut := s * q
	RenderingServer.canvas_item_add_texture_rect_region(to, Rect2(Vector2.ZERO, s), art.get_rid(), Rect2((size - cut) / 2.0, cut))
	var dark := Color(0.04, 0.035, 0.03)
	RenderingServer.canvas_item_add_polygon(to, PackedVector2Array([Vector2(0, s.y * 0.35), Vector2(s.x, s.y * 0.35), s, Vector2(0, s.y)]), PackedColorArray([Color(dark, 0.0), Color(dark, 0.0), Color(dark, 0.96), Color(dark, 0.96)]))
	var u := minf(s.x / 1280.0, s.y / 720.0)
	var x := 48.0 * u
	var lines: Array = []
	for l in Brush.lines(_mission.text, int(19 * u), 640 * u):
		lines.append([l, LIGHT])
	for g: String in _mission.goals:
		lines.append([g, Color(LIGHT, 0.72)])
	var y := s.y - 84 * u - lines.size() * 25 * u
	Brush.font(true).draw_string(to, Vector2(x, y), _mission.name, HORIZONTAL_ALIGNMENT_LEFT, -1, int(46 * u), Brush.GOLD)
	y += 34 * u
	for l: Array in lines:
		Brush.font(false).draw_string(to, Vector2(x, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, int(19 * u), l[1])
		y += 25 * u
	var bar := Rect2(x, s.y - 42 * u, s.x - x * 2.0, 5 * u)
	RenderingServer.canvas_item_add_rect(to, bar, Color(LIGHT, 0.16))
	RenderingServer.canvas_item_add_rect(to, Rect2(bar.position, Vector2(bar.size.x * clampf(part, 0.0, 1.0), bar.size.y)), Brush.GOLD)
	Brush.font(false).draw_string(to, Vector2(x, s.y - 16 * u), what, HORIZONTAL_ALIGNMENT_LEFT, -1, int(15 * u), Color(LIGHT, 0.6))
