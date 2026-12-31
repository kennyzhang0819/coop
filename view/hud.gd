extends CanvasLayer
## The HUD: one console along the bottom (minimap, selection, command card), resources, powers, objectives, alarms.
## Everything is laid out from `scale_of`, 1 at 1280x720. Its parts draw themselves and list what can be pressed in `spots`:
## {r: Rect2, id, act: Callable, tip: Callable or null, alt: Callable (the right button)}.

const Kit := preload("res://view/hud_kit.gd")
const Minimap := preload("res://view/minimap.gd")
const Panel_ := preload("res://view/hud_panel.gd")
const CardView := preload("res://view/hud_card.gd")
const Top := preload("res://view/hud_top.gd")
const Goals := preload("res://view/hud_goals.gd")
const Menu := preload("res://view/hud_menu.gd")
const Over := preload("res://view/hud_over.gd")
const PixelCam := preload("res://view/pixel3d/camera.gd")
const SMALL := 13
const BODY := 15
const BIG := 20

var play: Node
var view := Vector2(1280, 720)
var scale_of := 1.0
var u := 1.0 # the thickness of a line
var minimap: Minimap
var panel: Panel_
var card: CardView
var top: Top
var goals: Goals
var menu: Menu
var over: Over

var map_box := Rect2()
var mid_box := Rect2()
var card_box := Rect2()
var held := "" # the spot the button went down on
var pressed_key := "" # the square a key pressed last
var pressed_at := -9999

var _parts: Array = []
var _drawn := -1
var _old := 0
var _turn := 0
var _chosen := -1


func _init(p: Node) -> void:
	play = p
	layer = 5


func _ready() -> void:
	panel = Panel_.new(self)
	card = CardView.new(self)
	minimap = Minimap.new(self)
	top = Top.new(self)
	goals = Goals.new(self)
	over = Over.new(self)
	menu = Menu.new(self)
	_parts = [panel, card, minimap, top, goals, over, menu]
	for c: Control in _parts:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.focus_mode = Control.FOCUS_NONE
		add_child(c)
	get_viewport().size_changed.connect(_lay_out)
	_lay_out()


func begin() -> void:
	menu.open(false)
	over.clear()
	goals.clear()
	minimap.begin()
	_lay_out()


## Lines as big as the texels of the pixel style, or as fine as they are meant.
func in_texels(on: bool) -> void:
	if Kit.texels != on:
		Kit.texels = on
		if is_inside_tree():
			_lay_out()


func px(v: float) -> float:
	return roundf(v * scale_of)


func font_px(v: float) -> int:
	return maxi(11, roundi(v * scale_of))


func _lay_out() -> void:
	view = get_viewport().get_visible_rect().size
	scale_of = clampf(minf(view.x / 1280.0, view.y / 720.0), 0.6, 6.0)
	u = maxf(1.0, floorf(scale_of + 0.01)) if not Kit.texels else PixelCam.texel_of(view.y)
	var m := px(212)
	map_box = Rect2(0, view.y - m, m, m)
	var c := card.want()
	card_box = Rect2(view - c, c)
	mid_box = Rect2(map_box.end.x - px(6), view.y - px(142), maxf(0.0, card_box.position.x - map_box.end.x + px(12)), px(142))
	for p: Control in _parts:
		p.position = Vector2.ZERO
		p.size = view
		p.lay_out()
		p.queue_redraw()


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


# --- the pointer ---

func spot_at(p: Vector2) -> Dictionary:
	for part: Control in ([menu] if menu.visible else [over, top, goals, card, minimap, panel]):
		for s: Dictionary in part.spots:
			if s.r.has_point(p):
				return s
	return {}


## Whether a point of the screen is the HUD's and not the land's.
func solid(p: Vector2) -> bool:
	if not visible:
		return false
	return menu.visible or map_box.has_point(p) or mid_box.has_point(p) or card_box.has_point(p) or not spot_at(p).is_empty()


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


# --- what others say to the player ---

func error(s: String) -> void:
	if s != "" and s != "?":
		over.error(s)


func tell(s: String, pic: String, col: Color, at: Vector2) -> void:
	over.tell(s, pic, col, at)
