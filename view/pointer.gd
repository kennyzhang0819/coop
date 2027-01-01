extends RefCounted
## The mouse pointer: a golden arrow, a green one over what is ours, a red one over a foe; blades when an attack is aimed, others when
## somebody is under them whom it would hit, dim if it cannot; a star when something is cast. Painted by tools/hud/pointers.py.

const Brush := preload("res://view/hud/brush.gd")
const SIZE := 34.0 # of a 1280x720 window
const TIP := Vector2(0.08, 0.06) # where an arrow points, of its picture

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
		want = "none" if a.t == "build" else ("aim_red" if a.t == "amove" and play.orders.fights() or foe and a.t != "amove" else "aim_green")
		if a.t == "amove" and u != null and play.orders.fights():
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
	if want == "aim_green" and a.t in ["cast", "power", "warp"]:
		want = "aim_cast"
	shape = want
	want += ":%d" % clampi(roundi(play.hud.scale_of * SIZE), 24, 128)
	if want == _now or DisplayServer.get_name() == "headless":
		return
	_now = want
	var name := want.get_slice(":", 0)
	var k := want.get_slice(":", 1).to_int()
	if name == "none":
		name = "aim_green" # the house in hand itself says whether it can stand there
	Input.set_custom_mouse_cursor(picture(name, k), Input.CURSOR_ARROW, k * (TIP if name.begins_with("arrow") else Vector2(0.5, 0.5)))


func picture(name: String, size: int) -> ImageTexture:
	var key := "%s%d" % [name, size]
	if not _made.has(key):
		var img := Brush.tex("pointers/" + name).get_image()
		img.clear_mipmaps()
		img.resize(size, size, Image.INTERPOLATE_LANCZOS)
		_made[key] = ImageTexture.create_from_image(img)
	return _made[key]
