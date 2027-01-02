extends Node
## What one hears of the world. play3d.gd calls heard() after each tick; nothing here changes the sim, and nothing waits for it.
## Loudness goes by how far a thing is from where the camera looks, left and right by where it stands. See docs/sound.md.

const Cues := preload("res://view/sound/cues.gd")
const Bank := preload("res://view/sound/bank.gd")
const Settings := preload("res://view/settings.gd")
const Music := preload("res://view/sound/music.gd")
const VOICES := 32
const PAGE := 4 # voices of the HUD, which have no place
const NEAR := 10.0 # cells from the middle of the picture within which all is as loud as it is
const FALL := 0.85 # dB a cell beyond
const REACH := 34.0 # cells: nothing beyond
const DULL := 19.0 # from here on the high end is gone
const FRONT := 7 # who matters as much as this is heard before the crowd
const WIDE := 11.0 # cells to the side at which a thing is half way over to one ear
const HIDE := -42.0 # quieter than this is not played
const GREAT := 2.0 # dB for the skill that comes once a minute
const OFTEN := -4.0 # and for those that come every few seconds: felt, but no jump each time
const CROWD := 1.6 # dB less for each of the same that began within the last third of a second

static var me: Node # the one there is, for the page before a game

var play: Node
var world: RefCounted
var beds := {} # bed -> AudioStreamPlayer
var counts := {} # cue -> how often it was played, for tests
var refused := 0 # how many found no voice

var _voices: Array[AudioStreamPlayer3D] = []
var _page: Array[AudioStreamPlayer] = []
var _now := [] # per voice {cue, rank, from, db}
var _last := {} # cue -> seconds it last began
var _which := {} # cue -> the version played last
var _later: Array = [] # [seconds, cue, place, dB]
var _time := 0.0
var _rng := RandomNumberGenerator.new() # its own: the sim must not notice
var _walk := {} # unit -> [place, cells since its last step]
var _ready_was := {}
var _heart := 0.0
var _hush: Array = [] # [tick, place] where a burst has a sound of its own
var _blows := 0.0 # blows near the camera of late
var _shots := 0.0 # and of anything
var _level := {} # bed -> dB it goes to
var music := Music.new()


func _init(p: Node) -> void:
	play = p
	name = "Sound"
	me = self


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	buses()
	Bank.open()
	add_child(music)
	for i in VOICES:
		var v := AudioStreamPlayer3D.new()
		v.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED # how loud is said by _far
		v.attenuation_filter_cutoff_hz = 20500
		v.panning_strength = 1.0
		v.max_polyphony = 1
		add_child(v)
		_voices.append(v)
		_now.append({"cue": "", "rank": 0, "from": -9.0, "db": -80.0})
	for i in PAGE:
		var v := AudioStreamPlayer.new()
		v.bus = "Page"
		add_child(v)
		_page.append(v)
	for cue: String in Bank.all:
		if cue.begins_with("bed_"):
			var v := AudioStreamPlayer.new()
			v.stream = Bank.all[cue][0]
			v.bus = "Beds"
			v.volume_db = -80.0
			add_child(v)
			beds[cue] = v
			_level[cue] = -80.0


func _exit_tree() -> void:
	if me == self:
		me = null


## Master > Effects > Front (the hero, gates, bosses, what is told), Near and Far (the crowd; Far is dull), Beds, Page; Master > Music.
## Crowd and beds step back while Front is heard, or nobody could tell a skill from three hundred blows. Music steps back for all.
static func buses() -> void:
	if AudioServer.get_bus_index("Effects") < 0:
		var hold := AudioEffectHardLimiter.new()
		hold.ceiling_db = -1.0
		AudioServer.add_bus_effect(0, hold)
		for q: Array in [["Effects", "Master", 0.0], ["Music", "Master", 0.0], ["Front", "Effects", 3.5], ["Crowd", "Effects", 0.0], ["Near", "Crowd", 0.0], ["Far", "Crowd", -1.0], ["Beds", "Crowd", 2.0], ["Page", "Effects", 2.0]]:
			var i := AudioServer.bus_count
			AudioServer.add_bus(i)
			AudioServer.set_bus_name(i, q[0])
			AudioServer.set_bus_send(i, q[1])
			AudioServer.set_bus_volume_db(i, q[2])
		_press("Near", "", -20.0, 3.0, 8.0, 160.0) # a hundred blows are not a hundred times as loud
		_press("Front", "", -12.0, 2.0, 25.0, 300.0)
		_press("Crowd", "Front", -32.0, 2.6, 12.0, 350.0)
		_press("Music", "Effects", -24.0, 2.5, 40.0, 600.0)
		var dull := AudioEffectLowPassFilter.new()
		dull.cutoff_hz = 900
		AudioServer.add_bus_effect(AudioServer.get_bus_index("Far"), dull)
	loud()


static func _press(bus: String, by: String, from: float, ratio: float, attack_ms: float, release_ms: float) -> void:
	var c := AudioEffectCompressor.new()
	c.sidechain = by
	c.threshold = from
	c.ratio = ratio
	c.attack_us = attack_ms * 1000.0
	c.release_ms = release_ms
	AudioServer.add_bus_effect(AudioServer.get_bus_index(bus), c)


## What the settings say.
static func loud() -> void:
	for q: Array in [["Master", Settings.master], ["Effects", Settings.effects], ["Music", Settings.music]]:
		var i := AudioServer.get_bus_index(q[0])
		if i >= 0:
			AudioServer.set_bus_mute(i, q[1] <= 0.0)
			AudioServer.set_bus_volume_db(i, linear_to_db(maxf(q[1] * q[1], 0.0001))) # as the ear takes it: half is half


func begin() -> void:
	world = play.world
	_walk.clear()
	_later.clear()
	_ready_was.clear()
	_last.clear()
	_heart = 0.0
	_blows = 0.0
	_shots = 0.0
	music.begin()
	for v in _voices:
		v.stop()


# --- one sound ---

## Of the HUD and the pages: no place, always the same loudness.
static func page(cue: String) -> void:
	if me != null and me.is_inside_tree():
		me._on_page(cue)


func _on_page(cue: String, more := 0.0) -> void:
	if not Bank.all.has(cue) or not _may(cue):
		return
	for v in _page:
		if not v.playing:
			v.stream = _version(cue)
			v.bus = "Page" if cue.begins_with("ui_") else "Front"
			v.volume_db = float(Cues.limits(cue)[3]) + more
			v.play()
			counts[cue] = counts.get(cue, 0) + 1
			return


func _may(cue: String) -> bool:
	var gap: float = Cues.limits(cue)[1]
	if _time - float(_last.get(cue, -99.0)) < gap:
		return false
	_last[cue] = _time
	return true


## Never the same version twice in a row.
func _version(cue: String) -> AudioStream:
	var all: Array = Bank.all[cue]
	var i := _rng.randi() % all.size()
	if all.size() > 1 and i == _which.get(cue, -1):
		i = (i + 1) % all.size()
	_which[cue] = i
	return all[i]


## How much quieter for the distance, and for a camera that is high up.
func _far(p: Vector2) -> float:
	var cam: Camera3D = play.board.cam
	var off := p.distance_to(cam.target)
	if off > REACH:
		return -99.0
	return -maxf(0.0, off - NEAR) * FALL - maxf(0.0, linear_to_db(maxf(cam.dist / cam.DIST, 0.5))) * 0.6


## A sound at a place, `more` dB louder, `tune` times as high, `wait` seconds from now.
func at(cue: String, p: Vector2, more := 0.0, tune := 1.0, wait := 0.0) -> bool:
	if cue == "" or not Bank.all.has(cue):
		return false
	if wait > 0.0:
		if _later.size() < 40:
			_later.append([_time + wait, cue, p, more, tune])
		return true
	var db := _far(p) + more
	if db < HIDE + 18.0:
		return false
	var lim: Array = Cues.limits(cue)
	if _time - float(_last.get(cue, -99.0)) < lim[1]:
		return false
	var same := 0
	var free := -1
	var weakest := -1
	var least := INF
	for i in VOICES:
		var n: Dictionary = _now[i]
		if not _voices[i].playing:
			free = i
			continue
		if n.cue == cue:
			same += 1
			if _time - n.from < 0.33:
				db -= CROWD
		var worth: float = n.rank * 12.0 + n.db - (_time - n.from) * 10.0
		if worth < least:
			least = worth
			weakest = i
	if same >= lim[0]:
		return false
	if free < 0:
		if least > lim[2] * 12.0 + db:
			refused += 1
			return false
		free = weakest
	_last[cue] = _time
	var v := _voices[free]
	v.stream = _version(cue)
	v.volume_db = db + float(lim[3]) + _rng.randf_range(-1.2, 1.2)
	v.pitch_scale = tune * (_rng.randf_range(0.91, 1.1) if lim[2] < FRONT else _rng.randf_range(0.96, 1.04))
	var off: Vector2 = p - play.board.cam.target
	v.bus = "Front" if lim[2] >= FRONT else "Far" if off.length() > DULL else "Near"
	v.position = play.board.cam.global_transform * Vector3(off.x, 0.0, -WIDE) # across the picture, as if one stood in it
	v.play()
	_now[free] = {"cue": cue, "rank": lim[2], "from": _time, "db": db}
	counts[cue] = counts.get(cue, 0) + 1
	return true


# --- what the sim says ---

func heard() -> void:
	if world == null or play.board.cam == null:
		return
	for e: Dictionary in world.events:
		_one(e)
	if world.tick % 4 == 0:
		_steps()
	if world.tick % 10 == 0:
		_crowd()
		_hero()


func _one(e: Dictionary) -> void:
	match e.e:
		"fire":
			_fires(e)
		"land":
			at(Cues.of_look(Cues.LANDS, e.fx), e.pos)
		"die":
			_dies(e)
		"boom":
			_hush = _hush.filter(func(h: Array) -> bool: return h[0] > world.tick - 4)
			if not _hush.any(func(h: Array) -> bool: return h[0] < world.tick + 4 and e.pos.distance_to(h[1]) < 3.0):
				at("boom_s" if e.r < 1.6 else "boom_m" if e.r < 3.2 else "boom_l", e.pos, 0.0, 1.0 if e.tone in ["fire", "gold"] else 0.88)
		"strike":
			at("boom_m" if e.tone == "fire" else "boom_s", e.pos, 0.0, 1.0 if e.tone == "fire" else 0.9)
		"skill":
			var who := _hero_of(e)
			at(Cues.WINDS.get(who, {}).get(e.k, Cues.WIND.get(who, "ring")), e.pos)
			if not e.has("hero"): # the hunt says nothing when it falls
				at(Cues.SKILLS.get(who, {}).get(e.k, "") if e.k != "q" else "", e.pos, GREAT if e.k == "r" else OFTEN, 1.0, 0.15)
		"lob":
			at("u_throw", e.pos)
			at("u_cap", e.to, OFTEN, 1.0, e.time)
			_hush.append([world.tick + roundi(e.time * world.TICK), e.to])
		"blow":
			_hush.append([world.tick, e.to]) # a blow brings bursts of its own, and has its sound
			at(Cues.SKILLS.get(_hero_of(e), {}).get(e.k, ""), e.to if e.k in ["q", "w"] else e.pos, GREAT if e.k == "r" else OFTEN)
		"landed":
			var u: RefCounted = world.unit(e.u)
			var who := Cues.hero(u.kind) if u != null else ""
			at("u_cap" if who == "u" else "h_land" if who == "h" or (u != null and u.r >= 0.9) else "heavy", e.pos, 1.0)
		"cast":
			_casts(e)
		"blink":
			if _hero_of(e) == "":
				at("blink", e.pos)
		"pod":
			var who := _hero_of(e)
			at("drop" if who == "" else who + "_rise", e.pos, 2.0 if who != "" else 0.0)
		"act":
			at("roar" if e.wait < 1.0 else "warn", e.pos, 2.0, clampf(1.3 / maxf(e.wait, 0.5), 0.6, 1.3) if e.wait >= 1.0 else 1.0)
			if e.wait >= 1.0:
				at("slam", e.to if e.get("to") is Vector2 else e.pos, 0.0, 1.0, e.wait)
		"rises", "digs_home":
			at("h_rise", e.pos, -6.0)
		"raise", "dig":
			at("mend", e.pos)
		"say":
			if Cues.SAYS.has(e.k):
				_told(Cues.SAYS[e.k])
			if e.k == "boss": # one comes, or one is dead
				_told("horn" if e.bad else "bell_one")
		"boss":
			_told("roar")
		"elite":
			_told("elite")
		"wave":
			_told("wave")
		"cracks":
			_both("crack", e.pos)
		"breaks", "breach":
			_both("gate_burst" if e.get("kind", "gate").contains("gate") or e.get("id", "") == "keep" else "house_fall", e.pos)
		"side_lost":
			_told("bell_one", 1.0)
		"ring_lost":
			_told("bell_lost", 0.8)
		"mend":
			var u: RefCounted = world.unit(e.get("u", 0))
			at("mend" if u != null and u.structure else "heal", e.pos)
		"over":
			music.hush(9.0)
			_told("won" if world.state == "won" else "lost")
		_:
			if Cues.PLAIN.has(e.e):
				if e.e in ["boon", "bought", "node"]:
					_on_page(Cues.PLAIN[e.e])
				else:
					at(Cues.PLAIN[e.e], e.pos)
			elif Cues.OWN.has(e.e) and e.get("owner", 0) == 0:
				at(Cues.OWN[e.e], e.pos)


## Where it happens if that is near; else from far off, but never unheard.
func _both(cue: String, p: Vector2) -> void:
	if not at(cue, p, 2.0) and _time - float(_last.get(cue, -99.0)) > 1.0:
		_on_page(cue, -11.0)


func _hero_of(e: Dictionary) -> String:
	if e.has("hero"):
		return Cues.hero(e.hero)
	var u: RefCounted = world.unit(e.get("u", 0))
	return Cues.hero(u.kind) if u != null else ""


## Told to the player wherever he looks.
func _told(cue: String, wait := 0.0) -> void:
	if wait > 0.0:
		_later.append([_time + wait, cue, Vector2.INF, 0.0, 1.0])
	else:
		_on_page(cue)


func _fires(e: Dictionary) -> void:
	var who := Cues.hero(e.kind)
	var cue: String = Cues.BLOWS[who] if who != "" else Cues.of_look(Cues.ARMS, e.w.fx)
	if _far(e.pos) < -18.0:
		return
	_shots += 1.0
	if e.w.r < 2.0 and who == "":
		_blows += 1.0
		if e.kind in ["shambler", "runner", "basic", "crawler"]:
			cue = "claw"
		var t: RefCounted = world.unit(e.t)
		if t != null and t.structure:
			cue = "gate_hit" if "gate" in t.kind else "wall_hit"
	at(cue, e.pos, 2.0 if who != "" else 0.0)


func _dies(e: Dictionary) -> void:
	var who := Cues.hero(e.kind)
	if who != "":
		at(who + "_fall", e.pos, 3.0)
	elif e.structure:
		if "gate" in e.kind or "keep" in e.kind:
			at("gate_burst", e.pos, 3.0)
			at("house_fall", e.pos, 0.0, 0.9, 0.5)
		else:
			at("house_fall" if e.r >= 0.9 else "crack", e.pos, 1.0)
	elif e.r >= 1.1 and world.Defs.UNITS[e.kind].has("boss") or e.kind in Cues.BOSSES:
		at("die_boss", e.pos, 4.0)
	elif e.r >= 0.85:
		at("die_big", e.pos)
	elif e.kind == "puff":
		pass # it bursts, and that is said
	else:
		at("die_ally" if e.team == 0 else "die_small", e.pos)


func _casts(e: Dictionary) -> void:
	var ab: Dictionary = world.Defs.ABILITIES.get(e.a, {})
	if ab.has("channel") and ab.has("r"):
		at("warn", e.to if e.get("to") is Vector2 else e.pos)
	elif e.a in ["leap", "hunt_pounce", "pack_leap"]:
		at("h_pounce", e.pos)
	elif e.a in ["roar", "call_pack"]:
		at("roar", e.pos)
	elif e.a in ["devour"]:
		at("h_swallow", e.pos)
	elif ab.has("to"):
		at("mend", e.pos, 4.0, 0.8)
	elif e.a in ["storm", "storm_hex", "fungus", "yamato", "yamato_free", "timewarp", "nova_ball"]:
		at("magic", e.pos, 4.0, 0.8)
	elif e.a in ["ward", "canopy", "transfuse", "reveal", "scan", "stim", "stim_heavy"]:
		at("heal", e.pos)


## Who is heavy is heard walking: each stride of a hero, a boss, a hulk.
func _steps() -> void:
	var middle: Vector2 = play.board.cam.target
	var still := {}
	for u: RefCounted in world.units:
		if u.structure or u.air or u.inside != 0 or not u.moving or u.slot < 0:
			continue
		var who := Cues.hero(u.kind)
		if (who == "" and u.r < 1.3) or u.pos.distance_squared_to(middle) > 400.0:
			continue
		var was: Array = _walk.get(u.id, [u.pos, 0.0])
		var gone: float = was[1] + minf(u.pos.distance_to(was[0]), 1.5)
		if gone > u.r * 1.7 + 0.5:
			gone = 0.0
			at(Cues.STEPS.get(who, "h_step") if who != "r" else "", u.pos, 0.0 if who != "" else 1.0, 1.0 if who != "" else clampf(1.25 - u.r * 0.25, 0.7, 1.0))
		still[u.id] = [u.pos, gone]
	_walk = still


# --- beds: what hundreds sound like ---

## How many of theirs are about, each the less the further off he is: a swarm is one sound that grows, not three hundred voices.
func _crowd() -> void:
	var middle: Vector2 = play.board.cam.target
	var n := 0.0
	var burns := 0.0
	var boss := false
	for u: RefCounted in world.units:
		if u.team > 1 or u.inside != 0:
			continue
		var off: float = u.pos.distance_to(middle)
		if off > REACH:
			continue
		var w := clampf(1.3 - off / 26.0, 0.0, 1.0)
		if u.team == 1 and not u.structure and not u.tame:
			boss = boss or u.kind in Cues.BOSSES or u.tag == "boss"
			n += w * (1.0 if u.moving or u.tgt != 0 else 0.5) * (1.0 + u.r)
		elif u.team == 0 and u.structure and u.built >= 1.0 and u.hp < u.hp_max * 0.4:
			burns += w
	_blows *= 0.6
	music.feel(n, _shots, boss)
	_shots *= 0.6
	var parts := swarm(n)
	_level["bed_swarm1"] = parts[0]
	_level["bed_swarm2"] = parts[1]
	_level["bed_swarm3"] = parts[2]
	_level["bed_clash"] = -80.0 if _blows < 4.0 else clampf(-16.0 + 14.0 * log(_blows / 4.0) / log(12.0), -16.0, 0.0)
	_level["bed_fire"] = -80.0 if burns < 0.1 else clampf(-10.0 + 5.0 * burns, -10.0, 0.0)
	for k: String in Cues.AREAS:
		_level[Cues.AREAS[k]] = -80.0
	for z: Dictionary in world.zones:
		if Cues.AREAS.has(z.k):
			_level[Cues.AREAS[z.k]] = maxf(_level[Cues.AREAS[z.k]], _far(z.pos))
	_level["bed_wind"] = clampf(0.0 - n * 0.12, -12.0, 0.0)


## The three beds of a swarm for `n` of them, in dB: one hands over to the next, and the whole grows by 3.4 dB whenever they double.
static func swarm(n: float) -> Array:
	if n < 4.0:
		return [-80.0, -80.0, -80.0]
	var all := minf(-21.0 + 3.4 * log(n / 6.0) / log(2.0), 0.0)
	var a := smoothstep(0.0, 1.0, clampf(log(n / 30.0) / log(3.0), 0.0, 1.0)) # from the first to the second between 30 and 90
	var b := smoothstep(0.0, 1.0, clampf(log(n / 120.0) / log(3.0), 0.0, 1.0)) # and to the third between 120 and 360
	var out: Array = []
	for share: float in [(1.0 - a), a * (1.0 - b), b]:
		out.append(all + 10.0 * log(share) / log(10.0) if share > 0.001 else -80.0)
	return out


## His heart when little is left of him, and a skill that is ready again.
func _hero() -> void:
	for u: RefCounted in world.units:
		if u.owner == 0 and Cues.hero(u.kind) != "":
			if u.hp < u.hp_max * 0.28 and _time - _heart > 1.7:
				_heart = _time
				_on_page("low_health")
			break
	if world.mission != null and world.mission.has_method("skills"):
		for s: Dictionary in world.mission.skills(world):
			var left: float = s.get("left", 0.0)
			if left <= 0.0 and _ready_was.get(s.k, 0.0) > 2.0:
				_on_page("ui_ready")
			_ready_was[s.k] = maxf(left, _ready_was.get(s.k, 0.0)) if left > 0.0 else 0.0


func _process(delta: float) -> void:
	_time += delta
	var i := 0
	while i < _later.size():
		if _later[i][0] <= _time:
			var q: Array = _later.pop_at(i)
			if q[2] == Vector2.INF:
				_on_page(q[1])
			else:
				at(q[1], q[2], q[3], q[4])
		else:
			i += 1
	music.rest = play.menu_open() and play.world != null and not play.hud.menu.greeting
	var rest: bool = play.paused or world == null or play.world != world
	for bed: String in beds:
		var v: AudioStreamPlayer = beds[bed]
		var to: float = -80.0 if rest else _level[bed]
		if to > -79.0 and not v.playing:
			v.volume_db = -46.0
			v.play(_rng.randf() * 3.0)
		if v.playing: # up in a second, away in three
			v.volume_db = move_toward(v.volume_db, maxf(to, -50.0), delta * (26.0 if to > v.volume_db else 12.0))
			if to < -79.0 and v.volume_db <= -49.0:
				v.stop()
