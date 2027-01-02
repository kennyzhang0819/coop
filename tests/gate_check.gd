extends SceneTree
## godot --headless --path . -s tests/gate_check.gd: the land of the Last Stand burns where it should, stands on its own ground, and its sky goes by the clock.

const World := preload("res://sim/world.gd")
const Dresser := preload("res://view/hd/dresser.gd")
const Looks := preload("res://view/looks3d.gd")
var bad := 0


func _init() -> void:
	var w := World.new()
	w.begin({"mission": "last_gate", "commanders": ["marshal", "gardener"], "seed": 1})
	var m := Dresser.of(w.map, "last_gate", Looks.of("last_gate"))
	_want(m.get_script().resource_path.ends_with("gate.gd"), "its own dresser")
	_want(m.houses.size() >= 15, "%d houses" % m.houses.size())
	for h: Dictionary in m.houses:
		_want(m.ground.cell(floori(h.at.x), floori(h.at.y)) == 0, "%s at %s stands where nobody walks" % [h.name, h.at])
		_want(h.whole.visible and not h.ruin.visible and h.ruin.get_child_count() == 1, "%s is whole" % h.name)
	m.live(w, 0.1)
	_want(m.fires.is_empty(), "nothing burns at the start")
	var s: Array = m.sky(w)
	_want(s[0] == 0.0 and s[1].x < 1.2 and s[1].z > 0.85, "day at the start")
	var h: Dictionary = m.houses[0]
	var u: RefCounted = w.spawn("brute", 2, w.near_free(h.at + Vector2(0, 3.4)))
	for i in 50:
		w.tick += 10
		m.live(w, 0.5)
	_want(h.fire != null and h.ruin.visible and not h.whole.visible, "a house falls in when the enemy is at it (%s cells off)" % u.pos.distance_to(h.at))
	_want(m.fires.size() <= 2, "and no other burns")
	w.tick = 20 * 60 * 19
	s = m.sky(w)
	_want(s[0] > 0.3 and s[1].x > s[1].z * 1.5, "dark and red at minute 19")
	w.state = "won"
	for i in 30:
		w.tick += 10
		m.live(w, 0.5)
	s = m.sky(w)
	_want(s[0] < 0.01 and s[1].x < s[1].z * 1.5, "dawn when it is won")
	for i in 60:
		m.burn(Vector2(40 + i, 50), 3.0)
	_want(m.fires.filter(func(f: Dictionary) -> bool: return f.age < f.burns and f.scorch != null and not f.out).size() <= m.MOST and m.fires.size() <= m.SCARS + m.MOST, "no more than %d fires at once" % m.MOST)
	print("gate: ", "ok" if bad == 0 else "%d bad" % bad)
	quit(1 if bad else 0)


func _want(ok: bool, what: String) -> void:
	print("ok    " if ok else "FAIL  ", what)
	bad += 0 if ok else 1
