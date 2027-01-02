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
	var me := "marshal"
	ok(Profile.level(me) == 1 and Profile.points_left(me) == 2 and Profile.xp_span(me) == [0, 100] and Profile.mastery_level(me) == 0, "begins with two points")
	ok(Profile.has(me, "m_heart") and Profile.has(me, "m_standard") and Profile.nodes(me) == {"m_heart": 1, "m_standard": 1}, "the centre and the first power are given")
	ok(Profile.why_not(me, "m_stripe") == "Take a node beside it first" and Profile.why_not(me, "g_rest") != "", "only what touches, only his own")
	ok(Profile.why_not(me, "m_y_standard").begins_with("Mastery points come"), "no mastery yet")
	ok(Profile.take(me, "m_kit") == "" and Profile.take(me, "m_stripe") == "" and Profile.take(me, "m_shifts") == "No points left", "two points, two nodes")
	var got := Profile.earned(me, true, {"difficulty": "normal", "time": 900.0, "bonus": 1})
	ok(got.xp == 175 and got.level_before == 1 and got.level_after == 2, "a victory on Normal and a bonus: %s" % got)
	ok(Profile.worth(false, {"difficulty": "normal", "time": 900.0}) == 60 and Profile.worth(false, {"difficulty": "normal", "time": 90.0}) == 6, "a little for a defeat, less for a quick one")
	ok(Profile.worth(true, {"difficulty": "brutal"}) > Profile.worth(true, {"difficulty": "hard"}), "more for harder ones")
	Profile._of(me).xp = 3100 + 2550
	ok(Profile.level(me) == 15 and Profile.mastery_level(me) == 25 and Profile.xp_span(me) == [5600, 5700], "fifteen levels, then mastery")
	ok(Profile.points_left(me) == 14 and Profile.mastery_left(me) == 25, "sixteen points in all, and one a mastery level")
	ok(Profile.take(me, "m_y_soldiers", 10) == "" and Profile.count(me, "m_y_soldiers") == 10 and Profile.take(me, "m_y_standard", 10) == "" and Profile.take(me, "m_y_standard", 10) == "", "ten at a time")
	ok(Profile.count(me, "m_y_standard") == 15 and Profile.mastery_left(me) == 0 and Profile.why_not(me, "m_y_soldiers") == "No mastery points left", "as many as there are")
	ok("7.5%" not in Profile.text_of(me, "m_y_standard") and "15%" in Profile.text_of(me, "m_y_standard") and "5%" in Profile.text_of(me, "m_y_soldiers"), "told with its sum: " + Profile.text_of(me, "m_y_standard"))
	Profile.give_back(me, "m_y_standard", 10)
	ok(Profile.count(me, "m_y_standard") == 5 and Profile.mastery_left(me) == 10, "and taken back")
	for id: String in ["m_far", "m_nobody"]:
		ok(Profile.take(me, id) == "", id)
	ok(Profile.points_left(me) == 11, "the large one costs two")
	Profile.load_all()
	ok(Profile.nodes(me) == {"m_heart": 1, "m_standard": 1, "m_kit": 1, "m_stripe": 1, "m_y_soldiers": 10, "m_y_standard": 5, "m_far": 1, "m_nobody": 1}, "is kept: %s" % Profile.nodes(me))
	ok(Profile.lost_with(me, "m_kit").is_empty(), "held from the other side too, nothing falls")
	Profile.give_back(me, "m_kit")
	ok(Profile.has(me, "m_stripe") and Profile.has(me, "m_nobody"), "so it stays")
	ok(Profile.lost_with(me, "m_far").size() == 3, "now all hangs on this one: %s" % [Profile.lost_with(me, "m_far")])
	Profile.give_back(me, "m_far")
	ok(Profile.nodes(me) == {"m_heart": 1, "m_standard": 1, "m_y_standard": 5}, "and goes with it")
	Profile.give_back(me, "m_standard")
	ok(Profile.has(me, "m_standard"), "what is given stays")
	var c := ConfigFile.new()
	c.set_value("gardener", "xp", 0)
	c.set_value("gardener", "nodes", ["g_summer", "nonsense", 7, "g_briar", "g_seeds", "g_charge"])
	c.set_value("shepherd", "xp", "much")
	c.set_value("shepherd", "nodes", {"s_y_wolves": 90, "s_stay": 5, "s_litter": -3, 4: 1})
	c.save(FILE)
	Profile.load_all()
	ok(Profile.nodes("gardener").size() == 4 and Profile.points_left("gardener") == 0, "the list of an older game is laid as far as it goes: %s" % Profile.nodes("gardener"))
	ok(Profile.nodes("shepherd") == {"s_heart": 1, "s_wolves": 1, "s_stay": 1}, "a file that says too much is cut: %s" % Profile.nodes("shepherd"))
	Settings.all_nodes = true
	ok(Profile.nodes("gardener").size() == Defs.NODES.values().filter(func(n: Dictionary) -> bool: return n.of == "gardener").size() and Profile.nodes("gardener").g_y_sun == 30, "all to try them")
	Settings.all_nodes = false
	Profile.clear("gardener")
	ok(Profile.nodes("gardener").size() == 2 and Profile.points_left("gardener") == 2, "laid anew")
	ok(Profile.read("m_kit,m_y_dig:12") == {"m_kit": 1, "m_y_dig": 12}, "read from a command line")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad else 0)


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += int(not yes)
