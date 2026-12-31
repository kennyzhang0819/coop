extends RefCounted
## Runs the sim's ticks. If one falls due in the next frame, it is computed on another thread while the engine draws this one:
## between `frame_pre_draw` and `frame_post_draw` no script of the main thread runs, so nobody can read or command a world
## that is half through its tick. Which tick runs when changes nothing in the game. docs/speed.md

const World := preload("res://sim/world.gd")

var world: World
var heard := Callable() # called after every tick, before anybody else reads or commands
var cost := 0.0 # milliseconds the main thread spent on ticks, or waiting for one, in the last frame
var aside := 0 # ticks computed while drawing
var threaded := not "aside=no" in OS.get_cmdline_user_args() # to compare

var _due := 0.0
var _delta := 0.0
var _ahead := false # a tick is done before its time
var _task := -1
var _wait := 0.0


func _init() -> void:
	RenderingServer.frame_pre_draw.connect(_begin)
	RenderingServer.frame_post_draw.connect(_end)


func take(w: World) -> void:
	_end()
	world = w
	_due = 0.0
	_ahead = false


## Once a frame, before anything is drawn. Gives back how many ticks went by.
func advance(delta: float, paused := false) -> int:
	_end()
	if paused:
		_due = 0.0
		_delta = 0.0
		cost = 0.0
		return 0
	var t := Time.get_ticks_usec()
	_delta = delta
	_due = minf(_due + delta, 0.25)
	var n := 0
	if _ahead:
		_ahead = false
		_due -= World.DT
		n = 1
	while _due >= World.DT:
		_due -= World.DT
		world.step()
		_hear()
		n += 1
	cost = (Time.get_ticks_usec() - t) / 1000.0 + _wait
	_wait = 0.0
	return n


## How far between the last two ticks the picture is, 0 to 1.
func part() -> float:
	return clampf(_due / World.DT, 0.0, 1.0)


func _begin() -> void:
	if threaded and world != null and _task < 0 and not _ahead and _due + _delta >= World.DT:
		_task = WorkerThreadPool.add_task(world.step, true, "a tick of the sim")


func _end() -> void:
	if _task < 0:
		return
	var t := Time.get_ticks_usec()
	WorkerThreadPool.wait_for_task_completion(_task)
	_wait = (Time.get_ticks_usec() - t) / 1000.0
	_task = -1
	_ahead = true
	aside += 1
	_hear()


func _hear() -> void:
	if heard.is_valid():
		heard.call()
