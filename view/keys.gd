extends RefCounted
## Every key that can be changed, what it does, and what stands on the command card. A key is a string, as "A", "F2" or "Alt+Q".
## Two choices give four sets, each with changes of its own: the view moves by arrows, or by W A S D as well, which then belong to it alone;
## what is on the card has the letter of the data, or goes by its cell in the grid. Nothing has the key of something else: `bind` swaps,
## and `deal` finds another letter for what would clash on a card. Kept by settings.gd.

const VIEW: Array[String] = ["W", "A", "S", "D"]
const PLACES := 12 # cells of the grid, each with a key of its own; Cancel and Back in the last are always Escape
const SPARE := "QERTFGZXCVYHJKLUIOPNMB" # for what would clash, the nearest first
## id: [name, group, key]. `soft`: a card may have that key for itself while it shows it.
const ACTIONS := {
	"amove": ["Attack", "Units", "A"], "stop": ["Stop", "Units", "S"], "hold": ["Hold Position", "Units", "H"], "move": ["Move", "Units", "M"], "patrol": ["Patrol", "Units", "P"],
	"build": ["Build", "Base", "B"], "bowers": ["Bowers", "Base", "W"], "makers": ["Houses that make units", "Base", "F1"], "idle": ["Next idle house", "Base", "F3"],
	"base": ["Next base", "Base", "Backspace"],
	"army": ["Whole army", "Army", "F2"], "kind": ["Next kind in the selection", "Army", "Tab"], "event": ["Where something happened", "Army", "Space"], "ping": ["Ping, hold for more", "Army", "Alt+G"],
	"power1": ["First power", "Powers", "Alt+Q"], "power2": ["Second power", "Powers", "Alt+W"], "power3": ["Third power", "Powers", "Alt+E"], "power4": ["Fourth power", "Powers", "Alt+R"],
	"look1": ["Kept view 1, Ctrl keeps it", "View", "F5"], "look2": ["Kept view 2", "View", "F6"], "look3": ["Kept view 3", "View", "F7"], "look4": ["Kept view 4", "View", "F8"],
	"menu": ["Menu", "Game", "F10"], "full": ["Full screen", "Game", "F11"], "pause": ["Pause", "Game", "Pause"],
}
const SOFT: Array[String] = ["bowers", "move", "patrol"]
const ON_CARD: Array[String] = ["amove", "stop", "hold"] # the first cells of the grid; they mean something only while it has them
const WASD := {"amove": "F", "stop": "X", "hold": "Z", "bowers": "Y", "power2": "Alt+F"}
const PLACE_KEYS := {false: "QWERASDFZXCV", true: "FXZVQERTCGYH"} # row by row as the keyboard has them; with WASD attack, stop and hold as by letter, and what the hand reaches best for the second row, the abilities
const SHORT := {"Escape": "Esc", "QuoteLeft": "`", "Comma": ",", "Period": ".", "Slash": "/", "Semicolon": ";", "Apostrophe": "'", "BracketLeft": "[", "BracketRight": "]", "BackSlash": "\\", "Minus": "-", "Equal": "=",
	"PageUp": "PgUp", "PageDown": "PgDn"}

static var wasd := false
static var fixed := false # the view follows the hero: the edge of the screen does not move it
static var hunts := false # Q W E R and A S D are its own there, docs/hunt.md
static var by_place := false
static var catching := false # a new key is being chosen: nothing else listens

static var _changed := {} # set -> {id: key}
static var _now := {} # id -> key, of the set in use


static func which() -> String:
	return ("wasd" if wasd else "arrows") + ("_places" if by_place else "")


static func usual() -> Dictionary:
	var out := {}
	for id: String in ACTIONS:
		out[id] = ACTIONS[id][2]
	if wasd:
		out.merge(WASD, true)
	if by_place:
		for id in ON_CARD: # they go by their cell too
			out.erase(id)
		out.bowers = "U"
		for i in PLACES:
			out["place%d" % (i + 1)] = PLACE_KEYS[wasd][i]
	return out


static func all() -> Dictionary:
	if _now.is_empty():
		_now = usual()
		var was: Dictionary = _changed.get(which(), {})
		var wish := _now.duplicate()
		for id: String in was:
			if wish.has(id) and why_not(str(was[id])) == "":
				wish[id] = str(was[id])
		var seen := {}
		for id: String in wish:
			seen[wish[id]] = true
		if seen.size() == wish.size(): # a file changed by hand may have one key twice: then the usual ones
			_now = wish
	return _now


static func of(id: String) -> String:
	return all().get(id, "")


static func name_of(id: String) -> String:
	return ACTIONS[id][0] if ACTIONS.has(id) else "Row %d, cell %d" % [(int(id.trim_prefix("place")) - 1) / 4 + 1, (int(id.trim_prefix("place")) - 1) % 4 + 1]


## Who has this key, or "".
static func who(key: String) -> String:
	var id: Variant = all().find_key(key)
	return id if id != null else ""


static func use(wasd_: bool, places_: bool) -> void:
	wasd = wasd_
	by_place = places_
	_now = {}


## Why a key cannot be given away, or "".
static func why_not(key: String) -> String:
	var last := key.get_slice("+", key.get_slice_count("+") - 1)
	if last in ["", "Shift", "Ctrl", "Alt", "Meta", "Escape", "Left", "Right", "Up", "Down"]:
		return "%s is needed as it is" % says(key) if last != "" else "No such key"
	if last.length() == 1 and last >= "0" and last <= "9" or last.begins_with("Kp "):
		return "The digits are for groups"
	if wasd and key in VIEW:
		return "%s moves the view" % key
	return ""


## Gives an action a key. Whoever had it gets the old one in exchange. Returns what to tell the player.
static func bind(id: String, key: String) -> String:
	var why := why_not(key)
	if why != "":
		return why
	var was := of(id)
	if was == key:
		return ""
	var other := who(key)
	_now[id] = key
	var mine: Dictionary = _changed.get_or_add(which(), {})
	mine[id] = key
	if other == "":
		return ""
	_now[other] = was
	mine[other] = was
	return "%s had %s, and has %s now" % [name_of(other), says(key), says(was)]


## All of the set in use as they were.
static func reset() -> void:
	_changed.erase(which())
	_now = {}


## Every set as it was.
static func reset_all() -> void:
	_changed = {}
	_now = {}


## The key of a command of the first row, in whichever set.
static func of_command(id: String) -> String:
	return of(id) if not by_place else of("place%d" % (ON_CARD.find(id) + 1))


static func kept() -> Dictionary:
	return _changed


static func take(d: Variant) -> void:
	_changed = d.duplicate(true) if d is Dictionary else {}
	for k: Variant in _changed.keys():
		if not _changed[k] is Dictionary:
			_changed.erase(k)
	_now = {}


## The key of an event as a string; Shift is left out, since it queues or adds with any of them.
static func combo(e: InputEventKey) -> String:
	return ("Ctrl+" if e.ctrl_pressed or e.meta_pressed else "") + ("Alt+" if e.alt_pressed else "") + OS.get_keycode_string(e.keycode)


static func says(key: String) -> String:
	var n := key.get_slice_count("+")
	var last := key.get_slice("+", n - 1)
	return key.substr(0, key.length() - last.length()) + SHORT.get(last, last)


## Whether any of these, which need Alt, is down now.
static func alt_down() -> bool:
	for key: String in all().values():
		if key.begins_with("Alt+") and Input.is_key_pressed(OS.find_keycode_from_string(key.trim_prefix("Alt+"))):
			return true
	return false


## Which way the view is pushed by W A S D.
static func way() -> Vector2:
	if hunts or not wasd or catching or Input.is_key_pressed(KEY_CTRL) or Input.is_key_pressed(KEY_META) or Input.is_key_pressed(KEY_ALT):
		return Vector2.ZERO
	return Vector2(float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))


## Gives every square of a card its key. A square with `cmd` has that action's; Escape stays; the others have their letter. By place a cell has its key, whatever lies in it.
static func deal(squares: Array) -> void:
	var taken := {}
	if wasd:
		for k in VIEW:
			taken[k] = true
	for id: String in ACTIONS:
		if not id in SOFT and not id in ON_CARD:
			taken[of(id)] = true
	if by_place:
		for i in squares.size():
			if not squares[i].is_empty() and squares[i].k != "Escape":
				squares[i].k = of("place%d" % (i + 1))
		return
	var rest: Array = []
	for s: Dictionary in squares:
		if s.is_empty() or s.k == "Escape":
			continue
		if s.has("cmd"):
			s.k = of(s.cmd)
			taken[s.k] = true
		else:
			rest.append(s)
	for first: bool in [true, false]:
		for s: Dictionary in rest:
			if s.has("first") != first:
				continue
			if taken.has(s.k):
				s.k = ""
			elif s.k != "":
				taken[s.k] = true
	for s: Dictionary in rest:
		if s.k == "":
			for k in SPARE:
				if not taken.has(k):
					s.k = k
					taken[k] = true
					break
