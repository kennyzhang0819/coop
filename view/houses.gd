extends RefCounted
## What a house is for and what it opens, in words, out of the data: what makes, teaches or needs it.


## "Makes Archers ... . Opens Gun Locker ... ."
static func text_of(defs: GDScript, k: String) -> String:
	var d: Dictionary = defs.UNITS[k]
	var out := PackedStringArray()
	if d.text != "":
		out.append(d.text)
	var makes: Array = d.makes.map(func(x: String) -> String: return defs.UNITS[x].name)
	if not makes.is_empty():
		out.append("Makes " + _list(makes) + ".")
	var ups: Array = d.ups.map(func(x: String) -> String: return defs.UPGRADES[x].name)
	if not ups.is_empty():
		out.append("Learns " + _list(ups) + ".")
	var opens := opens_of(defs, k)
	if not opens.is_empty():
		out.append("Opens " + _list(opens) + ".")
	return " ".join(out)


## The names of all that needs it directly: units and houses, then what can be learned.
static func opens_of(defs: GDScript, k: String) -> Array:
	var out: Array = []
	for all: Dictionary in [defs.UNITS, defs.UPGRADES, defs.ABILITIES]:
		for x: String in all:
			if all[x].has("shelf"):
				continue
			var q: Variant = all[x].get("req", [])
			if k in (q if q is Array else [q]):
				var name: String = defs.UNITS[all[x].grow].name if all[x].has("grow") else defs.UNITS[all[x].to].name if all[x].has("to") else all[x].name
				if not name in out:
					out.append(name)
	return out


static func _list(names: Array) -> String:
	return names[0] if names.size() == 1 else ", ".join(names.slice(0, -1)) + " and " + names[-1]
