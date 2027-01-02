extends SceneTree
## godot --headless --path . -s tests/abilities_check.gd [-- part=beasts] [only=storm] [list]
## Every ability, form, upgrade, weapon, building rule and power, a test or more for each. Parts are the files of tests/kits/.

const PARTS := ["humans", "beasts", "plants", "economy", "pieces", "powers", "targets", "edges", "every", "camps", "leaders"]


class Ear extends Logger: # a script error ends a test without a word, so listen for it
	var errors: Array = []

	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING:
			errors.append("%s:%d %s %s %s" % [file.get_file(), line, function, code, rationale])


func _init() -> void:
	var ear := Ear.new()
	OS.add_logger(ear)
	var want := {}
	for a in OS.get_cmdline_user_args():
		want[a.get_slice("=", 0)] = a.get_slice("=", 1)
	var tests := 0
	var checks := 0
	var bad := 0
	for part: String in PARTS:
		if want.get("part", part) != part:
			continue
		var file: GDScript = load("res://tests/kits/%s.gd" % part)
		for m: Dictionary in file.get_script_method_list():
			if not m.name.begins_with("t_") or (want.has("only") and not want.only in m.name):
				continue
			var t: RefCounted = file.new()
			t.field()
			ear.errors.clear()
			t.call(m.name)
			t.said.append_array(ear.errors)
			if t.checks == 0:
				t.said.append("checks nothing")
			tests += 1
			checks += t.checks
			if want.has("list"):
				print("ok    " if t.said.is_empty() else "FAIL  ", part, " ", m.name.substr(2))
			if not t.said.is_empty():
				bad += 1
				for s: String in t.said:
					print("FAIL  %s %s: %s" % [part, m.name.substr(2), s])
	print("%d tests, %d checks, %d failed" % [tests, checks, bad])
	OS.remove_logger(ear)
	quit(1 if bad > 0 or tests == 0 else 0)
