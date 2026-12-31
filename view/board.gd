extends Node2D
## A first look at the sim: the map, whoever is on it, a camera and right-click orders. Not the game's interface yet.

const World := preload("res://sim/world.gd")
const Art := preload("res://view/art.gd")
const PX := 24.0

var world := World.new()
var cam := Camera2D.new()
var due := 0.0


func _ready() -> void:
	world.begin({"mission": "trains", "commanders": ["marshal", "gardener"], "seed": 1})
	add_child(cam)
	cam.position = Vector2(world.map.starts[0][0], world.map.starts[0][1]) * PX


func _process(delta: float) -> void:
	due = minf(due + delta, 0.25)
	while due >= World.DT:
		due -= World.DT
		world.step()
	cam.position += Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down") * 900.0 * delta
	queue_redraw()


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_RIGHT:
			var mine: Array = world.units.filter(func(u: RefCounted) -> bool: return u.owner == 0 and not u.structure).map(func(u: RefCounted) -> int: return u.id)
			world.command(0, {"c": "order", "units": mine, "o": {"t": "move", "p": get_global_mouse_position() / PX}})
		elif e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			cam.zoom = Vector2.ONE * clampf(cam.zoom.x * (1.1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 0.9), 0.4, 3.0)


func _draw() -> void:
	draw_texture(Art.tex("res://art/maps/trains.png"), Vector2.ZERO)
	var them := world.units.duplicate()
	them.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.pos.y < b.pos.y)
	var frame := int(world.tick / 3.0)
	for u: RefCounted in them:
		if u.inside != 0 or u.hidden > 0.0:
			continue
		var at: Vector2 = u.was.lerp(u.pos, due / World.DT) * PX
		if u.d.has("resource"):
			var half: Vector2 = Vector2(u.d.b, u.d.get("bh", u.d.b)) * PX * 0.42
			draw_rect(Rect2(at - half, half * 2.0), Color("4aa3c8") if u.d.resource == "ore" else Color("6a5a3a"))
			continue
		Art.draw(self, u.d.art, u.d.pre + ("walk" if u.moving else "idle"), frame, at, u.d.scale, cos(u.face) < -0.05)
