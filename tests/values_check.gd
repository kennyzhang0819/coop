extends SceneTree
## godot --headless --path . -s tests/values_check.gd
## docs/values.md says what the data says: every unit and house with an original has its line, and each number on it is ours. Where
## StarCraft II's is another, the line gives the reason. After a change to the data: python3 tools/values.py

const Defs := preload("res://sim/defs.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	if not yes:
		print("FAIL  ", what)
		bad += 1


func _init() -> void:
	await process_frame
	Defs.load_all()
	var head: Array = []
	var seen := {}
	for line in FileAccess.get_file_as_string("res://docs/values.md").split("\n"):
		if not line.begins_with("|") or line.begins_with("|--"):
			continue
		var cells: Array = Array(line.trim_prefix("|").trim_suffix("|").split("|")).map(func(c: String) -> String: return c.strip_edges())
		if "Ours" in cells:
			head = cells
			continue
		if head.is_empty() or not cells.size() == head.size() or not "`" in cells[head.find("Ours")]:
			continue
		var k: String = cells[head.find("Ours")].get_slice("`", 1)
		if "Energy" in head:
			ok(Defs.ABILITIES.has(k), k + ": no such ability")
			for q: Array in [["Energy", "energy"], ["Wait", "cd"], ["Damage", "dmg"]]:
				ok(is_equal_approx(float(cells[head.find(q[0])]), float(Defs.ABILITIES[k].get(q[1], 0))), "%s: %s" % [k, q[0]])
			seen["a " + k] = true
			continue
		if "Seconds" in head:
			ok(Defs.UPGRADES.has(k), k + ": no such upgrade")
			var cost: Array = Defs.UPGRADES[k].cost
			ok(cells[head.find("Ore/oil")].begins_with("%d/%d" % cost) and is_equal_approx(float(cells[head.find("Seconds")].get_slice(",", 0)), Defs.UPGRADES[k].time), k + ": price or time")
			seen["u " + k] = true
			continue
		ok(Defs.UNITS.has(k), k + ": no such kind")
		seen[k] = true
		var d: Dictionary = Defs.UNITS[k]
		var is_ours := {"Ore": d.cost[0], "Oil": d.cost[1], "Army": d.supply, "Time": d.time, "Health": d.hp, "Shield": d.shield, "Armor": d.armor, "Speed": d.speed}
		for f: String in is_ours:
			if f in head:
				ok(is_equal_approx(float(cells[head.find(f)].get_slice(" ", 0)), float(is_ours[f])), "%s: %s is %s, the page says %s" % [k, f, is_ours[f], cells[head.find(f)]])
				ok(not "(" in cells[head.find(f)] or cells[-1] != "", k + ": why is it different?")
		for w: Dictionary in d.w:
			ok(("%s s, range %s" % [String.num(w.cd).trim_suffix(".0"), String.num(w.r).trim_suffix(".0")]) in cells[head.find("Weapon")], k + ": its weapon")
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		ok(seen.has(k) or not d.race in ["humans", "beasts", "plants"] or str(d.get("src", "")) == "", k + " is missing")
	var own := {} # a commander's own have no original to stand beside
	for c: Dictionary in Defs.COMMANDERS.values():
		for k: String in c.get("upgrades", []):
			own[k] = true
	for k: String in Defs.UPGRADES:
		ok(seen.has("u " + k) or own.has(k), k + " is missing")
	ok(seen.size() > 170, "read %d lines" % seen.size())
	print("%d lines of docs/values.md, %s" % [seen.size(), "all good" if bad == 0 else "%d wrong: python3 tools/values.py" % bad])
	quit(1 if bad > 0 else 0)
