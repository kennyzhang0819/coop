extends RefCounted
## How many pixels the 3D view is drawn with: from the window's size, or following the GPU's time. No engine state here,
## so tests can drive it.

const STEP := 0.05
const LEAST := 0.5
const FULL := 1920.0 * 1080.0 # pixels drawn one to one
const FALL := 0.277 # so that 3456x2168 comes to 0.7

const BUDGET := 13.0 # ms of GPU a frame may take, effects included
const TURN := 0.5 # seconds a reading is averaged over
const DOWN_AFTER := 2 # readings in a row over budget
const UP_AFTER := 10 # and well under it; doubled each time going up proved wrong
const UP_MOST := 120
const REST := 2 # readings ignored after a change: new buffers cost a frame or two

var scale := 1.0
var most := 1.0

var _sum := 0.0
var _n := 0
var _t := 0.0
var _over := 0
var _under := 0
var _wait := UP_AFTER
var _rest := 0
var _since_up := 999


static func snap(s: float) -> float:
	return clampf(snappedf(s, STEP), LEAST, 1.0)


## The scale for a window of this many real pixels.
static func for_window(size: Vector2i) -> float:
	var pixels := maxf(1.0, float(size.x) * size.y)
	return 1.0 if pixels <= FULL * 1.02 else snap(pow(FULL / pixels, FALL))


func _init(from := 1.0) -> void:
	scale = snap(from)


## A frame's GPU time and length; says whether the scale changed.
func note(gpu_ms: float, delta: float) -> bool:
	if gpu_ms <= 0.0: # some drivers do not tell
		return false
	_sum += gpu_ms
	_n += 1
	_t += delta
	if _t < TURN:
		return false
	var ms := _sum / _n
	_sum = 0.0
	_n = 0
	_t = 0.0
	_since_up += 1
	if _rest > 0:
		_rest -= 1
		return false
	var was := scale
	_over = _over + 1 if ms > BUDGET else 0
	# what a step up would cost at the worst: all of it per pixel
	var next := minf(most, scale + STEP)
	_under = _under + 1 if scale < most - 0.001 and ms * pow(next / scale, 2.0) < BUDGET * 0.88 else 0
	if _over >= DOWN_AFTER and scale > LEAST + 0.001:
		scale = maxf(LEAST, minf(scale - STEP, floorf(scale * sqrt(BUDGET * 0.92 / ms) / STEP + 0.001) * STEP))
		if _since_up < 40:
			_wait = mini(UP_MOST, _wait * 2)
	elif _under >= _wait:
		scale = next
		_since_up = 0
	if is_equal_approx(was, scale):
		return false
	scale = snappedf(scale, STEP)
	_over = 0
	_under = 0
	_rest = REST
	return true
