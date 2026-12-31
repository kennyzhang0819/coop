extends RefCounted
## Which picture of a unit to show for the way it faces: art/views/ (docs/art-views.md), and art/kinds/ where a view is missing.

const Atlas := preload("res://view/pixel3d/atlas.gd")
const KEEP := 6.0 # degrees one may turn past a border before the view changes, so that nobody flickers

static var index := {}
static var _read := false
static var _clips := {}


static func open() -> void:
	if _read:
		return
	_read = true
	if FileAccess.file_exists("res://art/views/index.json"):
		index = JSON.parse_string(FileAccess.get_file_as_string("res://art/views/index.json"))


## Degrees up (90: straight away from us) or down (-90) the screen, whether it goes left or right.
static func rise(face: float) -> float:
	return rad_to_deg(atan2(-sin(face), absf(cos(face))))


## "side", "back", "up", "front" or "down"; `had` is the view it shows now.
static func pick(art: String, face: float, had := "side") -> String:
	open()
	var mine: Dictionary = index.get(art, {})
	var up := rise(face)
	var a := absf(up)
	var flat := 22.5 + (KEEP if had == "side" else -KEEP if had != "" else 0.0)
	var steep := 67.5 + (-KEEP if had in ["up", "down"] else KEEP)
	var out := "side" if a < flat else ("back" if up > 0.0 else "front")
	if a > steep and mine.has("up" if up > 0.0 else "down"):
		out = "up" if up > 0.0 else "down"
	return out if out == "side" or (mine.has(out) and Atlas.sheets.has(sheet(art, 1.0, out))) else "side"


## Whether a view is one of ours; a side view only if it is `whole` and takes the place of the old one.
static func ours(art: String, view: String) -> bool:
	open()
	return view != "side" or index.get(art, {}).get("side", {}).get("whole", false) and Atlas.sheets.has(art + "/side*1")


static func sheet(art: String, size: float, view: String) -> String:
	return "%s%s*%s" % [art, "/" + view if ours(art, view) else "", String.num(size, 3).trim_suffix(".0")]


## The clips of a kind in one form and view: name -> for each way it aims [first frame, frames], and "turns", the degrees of those ways.
static func clips(art: String, pre: String, view: String) -> Dictionary:
	var key := art + "|" + pre + "|" + view
	if _clips.has(key):
		return _clips[key]
	open()
	var i: Dictionary = index[art][view] if ours(art, view) else Atlas.info[art]
	var a: Dictionary = i.anims
	var out := {"turns": i.get("turns", [60, 30, 0, -30, -60] if view == "side" else [i.get("facing", 0)]), "set": _whole(a.get("set", []))}
	for name: String in ["idle", "walk", "wind", "hit", "rest", "hold", "loop", "work", "cast", "run"]:
		var ways := []
		for turn in out.turns.size():
			ways.append(_whole(a.get(pre + name, a.get("%s%s@%d" % [pre, name, turn], a.idle if name == "idle" else []))))
		out[name] = ways
	_clips[key] = out
	return out


static func _whole(c: Array) -> Array:
	return c.map(func(v: float) -> int: return int(v))


static func turn(c: Dictionary, face: float) -> int:
	var up := rise(face)
	var best := 0
	for i: int in c.turns.size():
		if absf(c.turns[i] - up) < absf(c.turns[best] - up):
			best = i
	return best


## Where its shots leave, from the middle of the cell.
static func tip(art: String, pre: String, view: String, way: int) -> Array:
	var i: Dictionary = index[art][view] if ours(art, view) else Atlas.info[art]
	if i.has("aims") and pre == "":
		return i.aims[way]
	return i.get(pre + "tip", i.tip)


static func foot(name: String, pre: String, art: String, view: String) -> float:
	return float(index[art][view].foot) + 1.0 if ours(art, view) else Atlas.foot(name, pre)


## [sheet, first frame, frames] of its fall, or nothing.
static func death(art: String) -> Array:
	open()
	var i: Dictionary = index.get(art, {}).get("side", {})
	if not i.get("anims", {}).has("death") or not Atlas.sheets.has(art + "/side*1"):
		return []
	return [art + "/side*1", int(i.anims.death[0]), int(i.anims.death[1]), float(i.foot) + 1.0]
