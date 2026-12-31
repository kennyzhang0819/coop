extends "res://tests/effects_check.gd"
## godot --headless --path . -s tests/shots_check.gd [-- part=data|kinds|battle]
## The effects of the HD look (view/fx_hd.gd): the same as effects_check.gd, and its own data.

const Units := preload("res://view/units3d.gd")
const FxHd := preload("res://view/fx_hd.gd")
const Shots := preload("res://view/shots_hd.gd")
const Bodies := preload("res://view/fx_bodies.gd")


func _init() -> void:
	Units.hd = true
	if not Array(OS.get_cmdline_user_args()).any(func(a: String) -> bool: return a in ["part=kinds", "part=battle"]):
		data()
		if "part=data" in OS.get_cmdline_user_args():
			quit(1 if bad > 0 else 0)
			return
	super()


func data() -> void:
	var has: Array = (FxHd as GDScript).get_script_method_list().map(func(m: Dictionary) -> String: return m.name)
	var styles: Array = Shots.WHO.values() + [Shots.SPIT, Shots.THORN, Shots.LIGHT, Shots.WHIRL]
	ok(styles.all(func(s: Dictionary) -> bool: return "loose_" + s.loose in has and "hit_" + s.hit in has), "every shot has a way to leave and to hit")
	ok(styles.all(func(s: Dictionary) -> bool: return s.body == "" or (s.body in FxHd.BODIES and Bodies.get_mesh(s.body).get_surface_count() > 0)), "and a body")
	ok(Shots.WHAT.values().all(func(k: String) -> bool: return Shots.WHO.has(k)), "every weapon named has a style")
	for n: String in FxHd.FILMS:
		var i := FxHd._picture(n)
		ok(i.get_width() == 1024 and i.get_height() == 1024, "film " + n)
	ok(FxHd._picture("marks").get_size() == FxHd._picture("marks_n").get_size(), "marks and their relief")


## Who has three deaths dies the one that fits what killed him.
func kinds() -> void:
	super()
	w.sees.fill(255)
	for a: Array in [["howitzer", "blast"], ["sun_reed", "burn"], ["archer", "pierce"]]:
		var u := put(a[0], 0, Vector2(-2.5, 0))
		var t := put("brute", 2, Vector2(2.5, 0))
		t.hp = 1.0
		t.buffs.clear()
		tick(1)
		u.face = 0.0
		w.fire(u, 0, t)
		var how := ""
		for i in 30:
			w.step()
			board.fx.take(w)
			how = board.units.how.get(t.id, how)
			board.units.show_all(w, 1.0, true, 0.05)
			board.fx.show_all(w, 1.0, true, 0.05)
		ok(t.hp <= 0.0 and how == a[1], "a Brute killed by %s dies of it (%s)" % [a[0], how])
		clear()
