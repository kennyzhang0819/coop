extends RefCounted
## What the player is told of a mission (sim/missions/): its goals at the upper left, what it says in large letters or as news, with a mark
## on the minimap and at the edge of the screen, and the numbers of the last page. In the sandbox there is nothing.

const Brush := preload("res://view/hud/brush.gd")
const Daylight := preload("res://view/daylight.gd")
const Defs := preload("res://sim/defs.gd")
const Waves := preload("res://view/waves.gd")
const Profile := preload("res://view/profile.gd")
## What it says: picture, and whether in large letters. What is not in here is news.
const SAYS := {"start": ["bell", true], "train": ["train", true], "rolling": ["train", false], "wave": ["attack", false], "mail": ["copper", true], "stopped": ["train", true],
	"escaped": ["ping_danger", true], "night": ["mark_boss", true], "day": ["sun", true], "assault": ["attack", true], "toll": ["bell", false], "boss": ["mark_boss", true], "nest": ["mark_goal", false], "lair": ["mark_boss", false],
	"won": ["army", true], "hall": ["building", true]}

## Marks of a mission that are places: what they look like, how loud, and whether their life counts.
const PLACES := {"nest": ["goal", "waits", false], "bell": ["goal", "on", true], "feeder": ["bonus", "on", false], "lair": ["boss", "waits", false]}

const NEAR := 30.0 # cells from a train to a signal it lights

var play: Node
var gained := {} # what Profile.earned said of the game that is over
var _paid: RefCounted # and which game that was
var waves_ := Waves.new()
var _since := {}
var _ground_of: RefCounted # the mission whose strongholds have their ground
var _life := {} # place -> [its life, when it last fell]


func _init(p: Node) -> void:
	play = p


## Attack waves under way, one dot each, also in the fog (view/waves.gd): [{p, n, since}]. `since`: when they set out, in ticks.
func waves() -> Array:
	waves_.step(play.world, bosses().map(func(b: Dictionary) -> int: return b.id))
	return waves_.dots


## Bosses and places of a mission: [{k: boss, goal or bonus, p, life: -1 for no ring, state: waits, on or done, since, edge: whether it is told of at the edge of the screen}].
func places() -> Array:
	var w: RefCounted = play.world
	if w.mission == null:
		return []
	var out: Array = []
	if w.mission.has_method("strongholds"):
		for s: Dictionary in w.mission.strongholds(w):
			var state := "done" if not s.alive else ("on" if s.active else "waits")
			out.append({"k": "boss" if s.kind == "boss" else "goal", "p": s.p, "life": s.life if s.active else -1.0, "state": state, "since": _first("%s%s" % [s.id, state]), "edge": s.active})
	for m: Dictionary in w.mission.marks(w):
		if PLACES.has(m.what):
			out.append({"k": PLACES[m.what][0], "p": m.p, "life": m.get("life", -1.0) if PLACES[m.what][2] else -1.0, "state": PLACES[m.what][1], "since": _first(m.what + str(m.p)), "edge": m.what == "bell" and _falls(m)})
	return out


## The bosses alive: [{id, name, life, hp, hp_max, active, fights, seen}].
func bosses() -> Array:
	var w: RefCounted = play.world
	if w == null or w.mission == null or not w.mission.has_method("strongholds"):
		return []
	return w.mission.strongholds(w).filter(func(s: Dictionary) -> bool: return s.kind == "boss" and s.alive).map(func(s: Dictionary) -> Dictionary:
		var u: RefCounted = w.unit(s.id)
		return {"seen": u != null and play.select.shown(u)}.merged(s, true))


## Whether its life has fallen in the last five seconds.
func _falls(m: Dictionary) -> bool:
	var now: int = play.world.tick
	var was: Array = _life.get(m.p, [m.life, -999])
	if m.life < was[0] - 0.0001:
		was = [m.life, now]
	_life[m.p] = [m.life, was[1]]
	return now - was[1] < 100


## The tick at which something was first asked for.
func _first(key: String) -> int:
	return _since.get_or_add(key, play.world.tick)


func begin() -> void:
	_since.clear()
	_life.clear()


func show_goals() -> void:
	if play.world.mission != null:
		var g: Array = play.world.mission.goals(play.world)
		if play.hunt != null: # one line: what is next
			g = [g[0].filter(func(q: Dictionary) -> bool: return q.state == "open" and not q.get("bonus", false)).slice(0, 1), []]
		play.hud.goals.put(g[0], g[1])


func heard(e: Dictionary) -> void:
	var says: Array = SAYS.get(e.k, ["bell", false])
	var col := Brush.WARN if e.bad else Brush.GOOD
	if e.k in ["start", "mail"] and not e.bad:
		col = Brush.GOLD
	if e.k in ["escaped", "hall"]:
		col = Brush.BAD
	if says[1]: # the first half of the sentence large, the rest under it
		var text: String = e.text.trim_prefix("Bonus: ")
		text = text.left(1).to_upper() + text.substr(1)
		var cut: int = text.length()
		for mark: String in [". ", ", ", ": "]:
			var i: int = text.find(mark)
			if i > 0:
				cut = mini(cut, i)
		var more: String = text.substr(cut).lstrip(".,: ")
		play.hud.over.announce(text.substr(0, cut), more.left(1).to_upper() + more.substr(1), Brush.icon(says[0]), col, e.pos)
	else:
		play.hud.tell(e.text, Brush.icon(says[0]), col, e.pos)
	if e.pos != Vector2.ZERO:
		if not e.k in ["wave", "assault"]: # its dot draws the only ring
			play.ping(e.pos, Brush.BAD if e.bad else Brush.WARN, "", 10.0 if e.k == "train" else 5.0)
		play.note(e.pos)


## The ground of the Blight lies where its dens stand, mission or not.
func dens(delta: float) -> void:
	var land: Object = play.board.dresser
	if land != null and land.has_method("live"): # one that burns
		land.live(play.world, delta)
	if land == null or not "dens" in land:
		return
	var at: Array = []
	var m: RefCounted = play.world.mission
	if m != null:
		if m != _ground_of: # another game: its strongholds may stand elsewhere
			_ground_of = m
			play.board.also(land.more_dens(m.holds.all.map(func(h: Dictionary) -> Array: return [h.at.x, h.at.y, {"small": 0, "strong": 1, "heart": 2}[h.size]])))
		for h: Dictionary in m.holds.all:
			if not h.taken:
				at.append(h.at)
	for u: RefCounted in play.world._houses:
		if u.kind == "blight_hall" and u.hp > 0.0:
			at.append(u.pos)
	land.show_dens(at, delta)


## Night comes over the land as the mission says.
func daylight() -> void:
	var land: Object = play.board.dresser
	if land != null and land.has_method("sky"): # a land whose sky goes by the clock
		var s: Array = land.sky(play.world)
		Daylight.show(play.get_tree(), s[0], s[1])
		return
	if play.world.mission != null:
		Daylight.show(play.get_tree(), play.world.mission.dark(play.world))
	elif Daylight.night > 0.0 or Daylight.tone != Vector3.ONE:
		Daylight.show(play.get_tree(), 0.0)


## The signals by the tracks (view/hd_painted/painted.gd): lit while a train is due there or near.
func signals() -> void:
	var land: Object = play.board.dresser
	if land == null or play.world.mission == null or not "signals" in land:
		return
	var due: Array = play.world.mission.marks(play.world)
	for name: String in land.signals:
		var at: Vector2 = land.signals[name].at
		land.signal_on(name, due.any(func(q: Dictionary) -> bool: return absf(q.p.y - at.y) < 8.0 and absf(q.p.x - at.x) < NEAR))


## After each tick: once a mission is over its commander learns from it.
func ended() -> void:
	var w: RefCounted = play.world
	if w == _paid or w.mission == null or w.mission.score.is_empty():
		return
	_paid = w
	gained = Profile.earned(w.players[0].commander, w.state == "won", w.mission.score)


## The lines of the last page: [[words, number]], [] in the sandbox.
func score() -> Array:
	var m: RefCounted = play.world.mission if play.world != null else null
	if m == null or m.score.is_empty():
		return []
	var out: Array = []
	for g: Dictionary in m.goals(play.world)[0]:
		if g.get("progress", "") != "":
			out.append([g.text, g.progress])
	return out + [["Enemies killed", str(m.score.killed)], ["Units lost", str(m.score.lost)], ["Camps cleared", str(m.score.camps)]] + ([["Experience", "+%d%s" % [gained.xp, ", level %d" % gained.level_after if gained.level_after > gained.level_before else ""]]] if _paid == play.world else [])


## What was played and how hard, for under the title of that page.
func named() -> String:
	var m: RefCounted = play.world.mission if play.world != null else null
	return "%s, %s" % [m.d.name, Defs.DIFF[play.world.difficulty].name] if m != null else ""
