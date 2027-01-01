extends Node
## A battle that never ends, to see what the board costs: godot --path . res://scenes/main3d.tscn -- stress=200
## (seconds=30 prints what it read and quits.) Two armies of everybody who has a model meet; who falls is replaced.

const KINDS: Array[String] = ["archer", "wolf", "thornblade", "archer", "quillback", "howitzer", "archer", "wolf", "ironbark", "skyhawk", "thornblade", "archer", "rhino", "wolf", "quillback", "dew_lens"]
const SPOTS := {"trains": Vector2(66, 51), "nights": Vector2(62, 59), "bell": Vector2(62, 57), "foundry": Vector2(108, 134), "moor": Vector2(150, 74), "mesa": Vector2(80, 118)}
const WAY := 11.0 # metres each army starts from the middle
const SPAN := 1200 # frames the slowest are looked for among
const LATE := 16.7 # ms
const WARM := 2.0 # seconds at the start that do not count
const TURN := 0.5 # seconds a reading is taken over

var board: Node
var many := 200
var text := Label.new()
var last := {} # the last reading

var _mid := Vector2.ZERO
var _ids := [[], []]
var _born := [0, 0]
var _next := 0
var _ends := INF
var _warm := WARM
var _frames := PackedFloat32Array() # ms, since it is warm
var _gpus := PackedFloat32Array()
var _sum := {"n": 0, "t": 0.0, "worst": 0.0, "sim": 0.0, "ticks": 0, "view": 0.0, "cpu": 0.0, "gpu": 0.0}


func _init(b: Node, n: int) -> void:
	board = b
	many = n


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("seconds="):
			_ends = float(a.substr(8))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	text.position = Vector2(12, 8)
	text.add_theme_font_size_override("font_size", 20)
	text.add_theme_color_override("font_outline_color", Color.BLACK)
	text.add_theme_constant_override("outline_size", 6)
	add_child(text)
	begin()


## On a map just opened.
func begin() -> void:
	_mid = SPOTS.get(board.name_of, Vector2(board.world.size) / 2.0)
	_ids = [[], []]
	_next = 0
	board.cam.look_at_place(_mid)
	fill()


## Brings both sides up to strength and sends them at each other.
func fill() -> void:
	var w: RefCounted = board.world
	for side in 2:
		var owner := side * 2
		_ids[side] = _ids[side].filter(func(id: int) -> bool: return w.unit(id) != null and w.unit(id).hp > 0.0)
		var fresh: Array = []
		while _ids[side].size() < many / 2:
			var i: int = _born[side]
			_born[side] += 1
			var at := _mid + Vector2((-1 if side == 0 else 1) * (WAY + i / 14 % 4 * 1.5), (i % 14 - 6.5) * 1.3)
			var u: RefCounted = w.spawn(KINDS[i % KINDS.size()], owner, w.near_free(at))
			_ids[side].append(u.id)
			fresh.append(u.id)
		var idle: Array = _ids[side].filter(func(id: int) -> bool: return w.unit(id).orders.is_empty())
		if not idle.is_empty():
			w.command(owner, {"c": "order", "units": idle, "o": {"t": "amove", "p": _mid}})


## Called by the board each frame with what the sim and the view took, in milliseconds.
func note(delta: float, sim: float, ticks: int, view: float) -> void:
	if board.world.tick >= _next:
		_next = board.world.tick + 20
		fill()
	var v := get_viewport().get_viewport_rid()
	_sum.n += 1
	_sum.t += delta
	_sum.worst = maxf(_sum.worst, delta * 1000.0)
	_sum.sim += sim
	_sum.ticks += ticks
	_sum.view += view
	_sum.cpu += RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu()
	var gpu := RenderingServer.viewport_get_measured_render_time_gpu(v)
	_sum.gpu += gpu
	_warm -= delta
	if _warm <= 0.0:
		_frames.append(delta * 1000.0)
		_gpus.append(gpu)
	if _sum.t < TURN:
		return
	var n: float = _sum.n
	var took: float = _sum.t
	last = {"fps": n / _sum.t, "frame": _sum.t * 1000.0 / n, "worst": _sum.worst, "tick": _sum.sim / maxf(1.0, _sum.ticks), "sim": _sum.sim / n, "view": _sum.view / n, "cpu": _sum.cpu / n, "gpu": _sum.gpu / n,
		"draws": board.draws(v), "tris": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), "units": _ids[0].size() + _ids[1].size()}
	for k: String in _sum:
		_sum[k] = 0 if k in ["n", "ticks"] else 0.0
	text.text = ("%d units\n%d fps   frame %.1f ms, worst %.1f\nsim %.1f ms a tick, 20 ticks a second   placing units %.1f ms\ndrawing: CPU %.1f ms, GPU %.1f ms\n%d draw calls, %d thousand triangles\n%s"
		% [last.units, last.fps, last.frame, last.worst, last.tick, last.view, last.cpu, last.gpu, last.draws, last.tris / 1000, RenderingServer.get_video_adapter_name()])
	text.text += "\n" + board.Light.Quality.says(get_viewport()) + "\n" + tail(_frames.slice(maxi(0, _frames.size() - SPAN)), "last %d frames" % SPAN)
	if _warm > 0.0:
		return
	_ends -= took
	if _ends <= 0.0:
		_ends = INF
		print(text.text)
		print(tail(_frames, "the whole run"))
		print("GPU over the whole run: middle %.1f ms, p99 %.1f ms" % [part(_gpus, 0.5), part(_gpus, 0.99)])
		get_tree().quit()


## The value that this share of them stays under.
static func part(of: PackedFloat32Array, share: float) -> float:
	if of.is_empty():
		return 0.0
	var a := of.duplicate()
	a.sort()
	return a[clampi(ceili(a.size() * share) - 1, 0, a.size() - 1)]


static func tail(of: PackedFloat32Array, over: String) -> String:
	var late := 0
	for f in of:
		late += int(f > LATE)
	return "p99 %.1f ms, %.1f%% of frames over %.1f ms (%s)" % [part(of, 0.99), 100.0 * late / maxi(1, of.size()), LATE, over]
