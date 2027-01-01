extends "res://view/minimap.gd"
## The minimap of the HUD ideas: fills its box to the edge, with edges of its own and a frame over it.

const SHADER := preload("res://view/hud_ideas/map.gdshader")

var _frame := Control.new()


func _init(h: CanvasLayer) -> void:
	super(h)
	_paint.shader = SHADER
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_frame.draw.connect(func() -> void: hud.draw_over_map(_frame))
	_frame.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_frame)
	white()


func white() -> void:
	var i := Image.create_empty(4, 4, false, Image.FORMAT_RGBA8)
	i.fill(Color.WHITE)
	edge(ImageTexture.create_from_image(i))


func edge(t: Texture2D) -> void:
	_paint.set_shader_parameter("edge", t)


func aged(paper: Color, much: float) -> void:
	_paint.set_shader_parameter("paper", Vector3(paper.r, paper.g, paper.b))
	_paint.set_shader_parameter("aged", much)


func lay_out() -> void:
	var box: Rect2 = hud.map_box
	var n := Vector2(100, 100)
	if hud.play.world != null:
		n = Vector2(hud.play.world.size)
	var k := minf(box.size.x / n.x, box.size.y / n.y)
	land = Rect2((box.position + (box.size - n * k) / 2.0).round(), (n * k).round())
	shown = box.intersection(land.grow(Ground.PAD * k))
	_ground.position = shown.position
	_ground.size = shown.size
	_paint.set_shader_parameter("shown", Vector4((shown.position.x - land.position.x) / land.size.x, (shown.position.y - land.position.y) / land.size.y, shown.size.x / land.size.x, shown.size.y / land.size.y))
	_paint.set_shader_parameter("beyond", Vector2.ONE * Ground.PAD / n)
	_dots.size = size
	_frame.size = size
	_frame.queue_redraw()


func _draw() -> void:
	spots.clear()
	hud.walls[self] = []
	hud.draw_under_map(self)
	var w: RefCounted = hud.play.world
	if w == null:
		return
	var board: Node = hud.play.board
	if board._fog.size() == 2:
		_paint.set_shader_parameter("fog", board._fog[1])
	if _moss_at != w.moss_changed or w.tick % 40 == 0:
		_moss_at = w.moss_changed
		_moss.update(Image.create_from_data(w.size.x, w.size.y, false, Image.FORMAT_L8, w.moss_map))
	_dots.queue_redraw()
	hud.draw_row(self)
