extends Node
## measure=1: an endless battle of 200 in each style on each map, 20 s each (seconds=5 for less), then one table on the
## screen, in the terminal and in a file.

const WARM := 3.0
const Kit := preload("res://view/hud_kit.gd")
const Pictures := preload("res://view/hd/kit.gd")

var board: Node3D
var rows: Array = []
var file := ""
var seconds := 20.0

var _todo: Array = []
var _t := 0.0
var _was := 0
var _frames := PackedFloat32Array()
var _gpus := PackedFloat32Array()
var _sum := [0.0, 0.0, 0.0] # sim, draws, triangles
var _text := Label.new()


func _init(b: Node3D) -> void:
	board = b
	for a in OS.get_cmdline_user_args():
		if a.begins_with("seconds="):
			seconds = maxf(0.5, float(a.substr(8)))


func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for m: String in board.maps():
		board._maps[m] = board.Stage.cells(m)
		var was: String = board.name_of
		board.name_of = m
		var all: Array = board.styles()
		board.name_of = was
		for s: String in all:
			_todo.append([m, s])
	board.stage.scene = "battle"
	board.stage.many = 200
	board.stage.endless = true
	var l := CanvasLayer.new()
	l.layer = 9
	add_child(l)
	_text.add_theme_font_override("font", ThemeDB.fallback_font)
	_text.add_theme_constant_override("outline_size", 6)
	_text.add_theme_color_override("font_outline_color", Color.BLACK)
	_text.position = Vector2(20, 20)
	l.add_child(_text)
	if not Pictures.at_once: # what is measured is the packed land, the same as from the second start on
		Pictures.at_once = true
		board.open(_todo[0][0])
	_go()


func _go() -> void:
	var q: Array = _todo[0]
	if board.name_of != q[0]:
		board.open(q[0])
	board.show_style(q[1])
	board.set_scene("battle")
	_t = -WARM
	_was = 0
	_frames.clear()
	_gpus.clear()
	_sum = [0.0, 0.0, 0.0]


func _process(_delta: float) -> void:
	if _todo.is_empty():
		return
	var now := Time.get_ticks_usec()
	var ms := (now - _was) / 1000.0
	if _was == 0:
		_was = now
		return
	_was = now
	_t += ms / 1000.0
	_text.text = "Measuring %s, %s: %d s    %d still to come" % [_todo[0][0], board.STYLE_NAMES[_todo[0][1]], maxi(0, ceili(seconds - _t)), _todo.size() - 1]
	if _t < 0.0:
		return
	var v := get_viewport().get_viewport_rid()
	_frames.append(ms)
	_gpus.append(RenderingServer.viewport_get_measured_render_time_gpu(v))
	_sum[0] += board.clock.cost
	_sum[1] += board.draws(v)
	_sum[2] += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	if _t >= seconds:
		_done()


static func _mean(a: PackedFloat32Array) -> float:
	var s := 0.0
	for x in a:
		s += x
	return s / maxi(1, a.size())


static func _slow(a: PackedFloat32Array) -> float:
	var b := a.duplicate()
	b.sort()
	return b[mini(b.size() - 1, int(b.size() * 0.99))] if not b.is_empty() else 0.0


func _done() -> void:
	var n := maxf(1.0, _frames.size())
	var q: Array = _todo.pop_front()
	var asked: String = q[1]
	rows.append({"map": q[0], "style": board.STYLE_NAMES[asked] if board.style == asked else board.STYLE_NAMES[asked] + " (plain)", "fps": 1000.0 / maxf(0.001, _mean(_frames)), "frame": _mean(_frames), "slow": _slow(_frames),
		"gpu": _mean(_gpus), "gpu_slow": _slow(_gpus), "sim": _sum[0] / n, "draws": _sum[1] / n, "tris": _sum[2] / n / 1000.0, "plain": ", ".join(board.now().missing) if board.fault().is_empty() or board.fault()[0] == "note" else board.fault()[1].to_upper()})
	if not _todo.is_empty():
		_go()
		return
	var out := table()
	print(out)
	file = "%s/demo-measure%s.md" % [OS.get_user_data_dir(), "".join(_with().map(func(a: String) -> String: return "-" + a.replace("=", "")))]
	var f := FileAccess.open(file, FileAccess.WRITE)
	if f != null:
		f.store_string(out)
		f.close()
	_text.text = _plain() + "\n\nSaved " + file
	if "quit=1" in OS.get_cmdline_user_args():
		get_tree().quit()


## What was asked for that changes the numbers, so that one run does not overwrite another.
static func _with() -> Array:
	return Array(OS.get_cmdline_user_args()).filter(func(a: String) -> bool: return a.get_slice("=", 0) in ["bake", "quality", "scale", "ssao", "upscaler"])


func table() -> String:
	var view := get_viewport()
	var out := "%s, window %dx%d, 200 units, %.0f s each %s\n\n| Map | Style | fps | frame ms | slowest 1% | GPU ms | GPU slowest 1% | sim ms | draws | thousand triangles | not made yet |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n".replace("1%", "1%%") % [RenderingServer.get_video_adapter_name(), view.get_visible_rect().size.x, view.get_visible_rect().size.y, seconds, " ".join(_with())]
	for r: Dictionary in rows:
		out += "| %s | %s | %d | %.1f | %.1f | %.1f | %.1f | %.1f | %d | %d | %s |\n" % [r.map, r.style, r.fps, r.frame, r.slow, r.gpu, r.gpu_slow, r.sim, r.draws, r.tris, r.plain]
	return out


func _plain() -> String:
	var out := "%s, 200 units\n" % RenderingServer.get_video_adapter_name()
	for r: Dictionary in rows:
		out += "\n%s, %s:  %d fps   frame %.1f ms, slowest 1%% %.1f   GPU %.1f ms, slowest 1%% %.1f   %d draws" % [r.map, r.style, r.fps, r.frame, r.slow, r.gpu, r.gpu_slow, r.draws]
	return out
