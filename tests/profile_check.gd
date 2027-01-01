extends SceneTree
## godot --headless --path . -s tests/profile_check.gd: levels, points and nodes of a commander, laid, taken back and kept in a file.

const Profile := preload("res://view/profile.gd")
const Settings := preload("res://view/settings.gd")
const Defs := preload("res://sim/defs.gd")
const FILE := "user://profile_check.cfg"
var bad := 0


func _init() -> void:
	Profile.file = FILE
	Profile.keeps = true
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	Profile.load_all()
	ok(Profile.level("marshal") == 1 and Profile.points_left("marshal") == 1 and Profile.xp_span("marshal") == [0, 100], "begins with one point")
	ok(Profile.why_not("marshal", "m_stripe") == "Needs Field Dressings", "one after the other")
	ok(Profile.why_not("marshal", "g_rest") != "", "only his own")
	ok(Profile.take("marshal", "m_kit") == "" and Profile.take("marshal", "m_shifts") == "No points left", "one point, one node")
	var got := Profile.earned("marshal", true, {"difficulty": "normal", "time": 900.0, "bonus": 1})
	ok(got.xp == 175 and got.level_before == 1 and got.level_after == 2, "a victory on Normal and a bonus: %s" % got)
	ok(Profile.worth(false, {"difficulty": "normal", "time": 900.0}) == 60 and Profile.worth(false, {"difficulty": "normal", "time": 90.0}) == 6, "a little for a defeat, less for a quick one")
	ok(Profile.worth(true, {"difficulty": "brutal"}) > Profile.worth(true, {"difficulty": "hard"}), "more for harder ones")
	Profile.take("marshal", "m_stripe")
	Profile.earned("marshal", true, {"difficulty": "normal", "time": 900.0, "bonus": 0, "xp": 0})
	Profile._of("marshal").xp = 99999
	ok(Profile.level("marshal") == 12 and Profile.xp_span("marshal")[0] == Profile.xp_span("marshal")[1], "twelve is the last")
	ok(Profile.points_left("marshal") == 10, "a point a level")
	Profile.take("marshal", "m_planted")
	ok(Profile.take("marshal", "m_nobody") == "" and Profile.points_left("marshal") == 7, "the large one costs two")
	Profile.load_all()
	ok(Profile.nodes("marshal") == ["m_kit", "m_stripe", "m_planted", "m_nobody"] and Profile.nodes("shepherd").is_empty(), "is kept")
	Profile.give_back("marshal", "m_stripe")
	ok(Profile.nodes("marshal") == ["m_kit"] and Profile.points_left("marshal") == 11, "taken back with what stands on it")
	var c := ConfigFile.new()
	c.set_value("gardener", "xp", 0)
	c.set_value("gardener", "nodes", ["g_rest", "nonsense", 7, "g_briar", "g_charge"])
	c.save(FILE)
	Profile.load_all()
	ok(Profile.nodes("gardener") == ["g_briar"], "a file that says too much is cut to what can be: %s" % [Profile.nodes("gardener")])
	Settings.all_nodes = true
	ok(Profile.nodes("gardener").size() == 12, "all to try them")
	Settings.all_nodes = false
	Profile.clear("gardener")
	ok(Profile.nodes("gardener").is_empty() and Profile.points_left("gardener") == 1, "laid anew")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad else 0)


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += int(not yes)
