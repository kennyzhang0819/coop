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
