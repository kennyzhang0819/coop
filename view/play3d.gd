extends Node
## One person plays on the 3D board: what is selected, what is ordered, the marks on the ground and the HUD.
## board3d.gd calls begin() on a new map and heard() after each tick. See docs/controls.md.

const Brush := preload("res://view/hud/brush.gd")
const Select := preload("res://view/select3d.gd")
const Orders := preload("res://view/orders3d.gd")
const Card := preload("res://view/card3d.gd")
const Marks := preload("res://view/marks3d.gd")
const Hud := preload("res://view/hud/stroke.gd")
const Signs := preload("res://view/signs.gd")
const Mission := preload("res://view/mission.gd")
const Pings := preload("res://view/pings.gd")
const Pointer := preload("res://view/pointer.gd")
const Hunt := preload("res://view/hunt/hunt.gd")
const Stand := preload("res://view/stand/stand.gd")
const Sound := preload("res://view/sound/sound.gd")
const QUIET := 10.0 # seconds between two alarms from the same place

var board: Node
var world: RefCounted
var select: Select
var orders: Orders
var card: Card
var marks: Marks
var hud: Hud
var signs: Signs
var words: Pings
var mission: Mission
var pointer: Pointer
var hunt: Control # hunt.gd or stand.gd, only in such a mode: docs/hunt.md, docs/stand.md
var sound: Sound
var paused := false
var news: Array[Vector2] = [] # where something happened, the newest last
var pings: Array = [] # {p, t, col, k: what a player says with it, "" for an alarm}

var slain := 0 # foes, for the page at the end

var _news_at := 0
var _alarms: Array = [] # [place, tick]
var _hit_seen := 0
var _looked := 0
var _pruned := -1


func _init(b: Node) -> void:
	board = b
	name = "Play"


func _ready() -> void:
	orders = Orders.new(self)
	select = Select.new(self)
	card = Card.new(self)
	marks = Marks.new(self)
	hud = Hud.new(self)
	pointer = Pointer.new(self)
	signs = Signs.new(self)
	words = Pings.new(self)
	mission = Mission.new(self)
	sound = Sound.new(self)
	get_window().size_changed.connect(_green)
	add_child(marks)
	add_child(signs)
	add_child(hud)
	add_child(words)
	add_child(orders)
	add_child(sound)


func begin() -> void:
	world = board.world
	paused = false
	news.clear()
	pings.clear()
	slain = 0
	_alarms.clear()
	_hit_seen = 0
	_pruned = -1
	select.clear_all()
	hud.begin()
	signs.begin()
	sound.begin()
	mission.begin()
	mission.show_goals()
	words.away()
	marks.begin()
	if hunt != null:
		hunt.away()
		hunt = null
	if world.mission != null and world.mission.d.has("mode"):
		hunt = Hunt.new(self) if world.mission.d.mode == "hunt" else Stand.new(self)
		hud.add_child(hunt)
		hud.move_child(hunt, hud.over.get_index()) # under the tooltips and the menu
	# one begins with the hall in hand, ready to train workers; the groups are the player's own
	var first: RefCounted = select.halls()[0] if not select.halls().is_empty() else world.unit(me().hero)
	if first != null:
		select.put([first.id])
		look(first.pos)


func show_all(on: bool) -> void:
	hud.visible = on
	signs.visible = on
	marks.visible = on
	orders.set_process_unhandled_input(on)


func me() -> RefCounted:
	return world.players[0]


func menu_open() -> bool:
	return hud.menu.visible


## A command, with what is wrong shown to the player.
func tell(c: Dictionary) -> String:
	var err: String = world.command(0, c)
	if err != "":
		hud.error(err)
		hud.short_of(err, _cost_of(c))
	elif c.c == "skill": # his body begins in this very picture
		board.fx.bodies_hear(world)
	return err


func _cost_of(c: Dictionary) -> Array:
	match c.c:
		"train", "warp", "build":
			var d: Dictionary = world.Defs.UNITS[c.k]
			var n := 2 if d.has("pair") and c.c == "train" else 1
			return [d.cost[0] * n, d.cost[1] * n]
		"research":
			return world.up_cost(0, c.k)
	return [0, 0]


## The stroke lies on the bottom of the land, so what is looked at stands a little above the middle.
func look(p: Vector2) -> void:
	board.cam.look_at_place(p + Vector2(0, 0.10 * board.cam.dist * tan(deg_to_rad(board.cam.fov / 2.0))))


## A mark on the minimap, of the game itself; what a player says to the other goes through `words.say`.
func ping(p: Vector2, col := Brush.WARN, k := "", lasts := 4.0) -> void:
	pings.append({"p": p, "t": Time.get_ticks_msec(), "col": col, "k": k, "lasts": lasts})
	if pings.size() > 12:
		pings.pop_front()


func note(p: Vector2) -> void:
	news.append(p)
	if news.size() > 8:
		news.pop_front()
	_news_at = news.size()


## Space: to the last event, and with every further press to the one before.
func last_event() -> void:
	if news.is_empty():
		return
	_news_at = _news_at - 1 if _news_at > 0 else news.size() - 1
	look(news[_news_at])


static func is_full() -> bool:
	return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]


## Full screen by the green button of a Mac's window is made the same as by our own.
func _green() -> void:
	if OS.get_name() == "macOS" and DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN:
		DisplayServer.window_set_mode.call_deferred(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN)
		Input.mouse_mode = Input.MOUSE_MODE_CONFINED


## Exclusive, or a Mac slides its menu bar and Dock in when the pointer comes to the upper and lower edge.
func fullscreen() -> void:
	var on := is_full()
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if on else DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if on else Input.MOUSE_MODE_CONFINED # so that the edge scrolls


# --- what the sim says ---

func heard() -> void:
	sound.heard()
	mission.ended()
	if hunt != null:
		hunt.heard()
	for e: Dictionary in world.events:
		match e.e:
			"error":
				if e.owner == 0:
					hud.error(e.text)
			"trained":
				if e.owner == 0:
					note(e.pos)
			"built":
				if e.owner == 0:
					hud.tell(world.name_of(e.kind) + " finished", Brush.kind(world.Defs.UNITS[e.kind].face), Brush.CREAM, e.pos)
					note(e.pos)
			"known":
				if e.owner == 0:
					hud.tell(world.name_of(e.k) + " researched", Brush.icon(world.Defs.UPGRADES[e.k].icon), Brush.CREAM, e.pos)
					note(e.pos)
			"power":
				if e.owner == 1 and world.Defs.POWERS[e.k].aim:
					ping(e.pos, Brush.OIL)
			"die":
				hud.bosses.fell(e.id)
				if e.team == 1 and not e.structure:
					slain += 1
			"ping":
				words.heard(e)
			"cleared":
				var name_: String = world.Defs.CAMPS.kinds[e.k].name
				signs.pay(e.pos, e.ore, e.oil)
				hud.tell("%s cleared: +%d ore, +%d oil" % [name_, e.ore, e.oil], Brush.icon("copper"), Brush.GOOD, e.pos)
				note(e.pos)
			"goals":
				mission.show_goals()
			"say":
				mission.heard(e)
			"dry":
				if e.owner == 0:
					hud.tell("An oil pump has run dry" if e.what == "oil" else "A base has no ore left", Brush.icon("dig"), Brush.WARN, e.pos)
					note(e.pos)
			"stirs":
				hud.tell("The %s come back in 15 s" % world.Defs.CAMPS.kinds[e.k].name, Brush.icon("bell"), Brush.WARN, e.pos)
				ping(e.pos, Brush.WARN)
				note(e.pos)
			"lost_node":
				hud.tell("A vent is lost", Brush.icon("building"), Brush.BAD, e.pos)
				ping(e.pos, Brush.BAD)
			"broke":
				hud.tell("The call is broken off", Brush.icon("volley"), Brush.GOOD, e.pos)
			"nuke":
				ping(e.pos, Brush.BAD)
	if world.tick % 5 == 0:
		_alarm()


## Who was hit since the last look, unless something near was called out a moment ago.
func _alarm() -> void:
	var from := _hit_seen
	_hit_seen = world.tick
	for u: RefCounted in world.units: # in Last Stand everybody is always under attack: the gates say when it matters
		if u.owner > 1 or hud.stands() or u.hit_tick <= from or u.sore == u.hit_tick or u.d.has("ghost") or u.dies != 0 or u.buff("stim"):
			continue
		if _alarms.any(func(a: Array) -> bool: return a[0].distance_to(u.pos) < 14.0 and world.tick - a[1] < QUIET * world.TICK):
			continue
		_alarms = _alarms.filter(func(a: Array) -> bool: return world.tick - a[1] < QUIET * world.TICK)
		_alarms.append([u.pos, world.tick])
		ping(u.pos, Brush.BAD)
		note(u.pos)
		if u.owner == 1:
			hud.tell("Your ally is under attack", Brush.icon("bell"), Brush.WARN, u.pos)
		elif not select.in_sight(u):
			var home: bool = u.structure
			hud.tell("Your base is under attack" if home else "Your forces are under attack", Brush.icon("building" if home else "attack"), Brush.BAD, u.pos)


func _process(delta: float) -> void:
	if world == null or not hud.visible:
		return
	if world.tick != _pruned:
		_pruned = world.tick
		select.prune()
		if orders.aim.get("t", "") == "cast" and orders.casters().is_empty():
			orders.quit_aim()
	var now := Time.get_ticks_msec()
	if now - _looked > 40: # a look at who is under the pointer 25 times a second is enough
		_looked = now
		var over: bool = hud.solid(orders.mouse) or menu_open() or orders.boxing and orders.box().size.length() > hud.px(7)
		var u: RefCounted = null if over else (select.at(orders.mouse) if orders.aim.is_empty() else orders.target(orders.mouse))
		select.hover = u.id if u != null else 0
		pointer.update(u)
	pings = pings.filter(func(p: Dictionary) -> bool: return now - p.t < p.lasts * 1000.0)
	mission.signals()
	mission.dens(delta)
	mission.daylight()
	marks.draw(delta)
	signs.update()
	words.update()
	hud.update(delta)
