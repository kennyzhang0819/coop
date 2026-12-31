extends SceneTree
## godot --headless --path . -s tests/scale_check.gd
## How many pixels the 3D view is drawn with: the choice for a window, the fallbacks, and that the dynamic mode settles.

const Quality := preload("res://view/quality3d.gd")
const Scaler := preload("res://view/scaler3d.gd")
const Stress := preload("res://view/stress.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


## Plays a GPU that needs `fixed` ms and `each` ms at full scale; load(t) multiplies both. Returns every scale it was at.
func play(s: Scaler, fixed: float, each: float, seconds: float, load: Callable) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var out: Array = [s.scale]
	var t := 0.0
	while t < seconds:
		var ms: float = (fixed + each * s.scale * s.scale) * float(load.call(t)) * rng.randf_range(0.9, 1.1)
		if rng.randf() < 0.01:
			ms *= 2.5 # a hitch
		var delta := maxf(ms, 8.0) / 1000.0
		t += delta
		if s.note(ms, delta):
			out.append(s.scale)
	return out


func _init() -> void:
	var sizes := {Vector2i(1280, 720): 1.0, Vector2i(1600, 900): 1.0, Vector2i(1920, 1080): 1.0, Vector2i(1920, 1200): 0.95, Vector2i(2560, 1440): 0.85, Vector2i(3456, 2168): 0.7, Vector2i(3840, 2160): 0.7}
	for size: Vector2i in sizes:
		var s := Scaler.for_window(size)
		ok(is_equal_approx(s, sizes[size]), "%dx%d is drawn at %.2f" % [size.x, size.y, s])
	var last := 1.0
	var falls := true
	for w in range(800, 7000, 40):
		var s := Scaler.for_window(Vector2i(w, w * 9 / 16))
		falls = falls and s <= last and s >= Scaler.LEAST
		last = s
	ok(falls and Scaler.for_window(Vector2i.ZERO) == 1.0, "the larger the window the lower, never under %.2f" % Scaler.LEAST)

	# which upscaler
	for q: Array in [["auto", false, false, "fsr1"], ["auto", true, true, "fsr1"], ["metalfx", true, false, "metalfx"], ["metalfx", false, false, "fsr1"], ["metalfx_temporal", true, true, "metalfx_temporal"], ["metalfx_temporal", true, false, "fsr2"], ["bilinear", true, true, "bilinear"]]:
		Quality.upscaler = q[0]
		ok(Quality.upscaler_here(q[1], q[2]) == q[3], "%s is %s with MetalFX %s, temporal %s" % [q[0], q[3], q[1], q[2]])
	Quality.upscaler = "auto"

	var view := SubViewport.new()
	view.size = Vector2i(3456, 2168)
	root.add_child(view)
	Quality.fit(view)
	ok(is_equal_approx(view.scaling_3d_scale, 0.7) and view.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR and view.msaa_3d == Viewport.MSAA_2X, "a large window gets it by itself: " + Quality.says(view))
	view.size = Vector2i(1600, 900)
	Quality.fit(view)
	ok(view.scaling_3d_scale == 1.0, "a small one is drawn whole: " + Quality.says(view))
	Quality.scale = "0.6"
	Quality.upscaler = "fsr2"
	Quality.fit(view)
	ok(is_equal_approx(view.scaling_3d_scale, 0.6) and view.msaa_3d == Viewport.MSAA_DISABLED and view.screen_space_aa == Viewport.SCREEN_SPACE_AA_DISABLED, "what is asked for is done, and FSR 2 goes without MSAA")
	Quality.upscaler = "auto"
	Quality.scale = "2"
	Quality.fit(view)
	ok(view.scaling_3d_mode == Viewport.SCALING_3D_MODE_BILINEAR and view.scaling_3d_scale == 2.0, "drawing more than is shown is bilinear")
	Quality.scale = "dynamic"
	view.size = Vector2i(3456, 2168)
	Quality.fit(view)
	ok(Quality.scaler != null and is_equal_approx(view.scaling_3d_scale, 0.7), "dynamic starts where auto would")
	Quality.scale = "auto"
	Quality.fit(view)
	ok(Quality.scaler == null, "and can be left again")

	# following the GPU; 4.4 ms and 11 ms are the M3 Pro's at full screen, from its two readings
	var calm := func(_t: float) -> float: return 1.0
	var a := play(Scaler.new(0.7), 4.4, 11.0, 300.0, calm)
	ok(a.size() <= 3 and a[-1] >= 0.7, "with time to spare it rises and stays: %s" % [a])
	a = play(Scaler.new(1.0), 6.0, 22.0, 300.0, calm)
	ok(6.0 + 22.0 * a[-1] * a[-1] <= Scaler.BUDGET * 1.03 and a.size() <= 6, "over budget it falls to what fits: %s" % [a])
	var s := Scaler.new(0.7)
	a = play(s, 3.0, 12.0, 600.0, func(t: float) -> float: return 1.0 if fmod(t, 20.0) < 10.0 else 1.9)
	ok(a.size() <= 24, "a battle every ten seconds changes it %d times in ten minutes" % (a.size() - 1))
	a = play(Scaler.new(0.7), 30.0, 5.0, 60.0, calm)
	ok(is_equal_approx(a[-1], Scaler.LEAST), "what no scale can mend ends at the least: %s" % [a])
	var still := Scaler.new(0.7)
	var moved := false
	for i in 5000:
		moved = moved or still.note(0.0, 0.01)
	ok(not moved, "a driver that tells no times changes nothing")

	# the readout's sums
	var f := PackedFloat32Array()
	for i in 100:
		f.append(i + 1.0)
	ok(Stress.part(f, 0.99) == 99.0 and Stress.part(f, 0.5) == 50.0 and Stress.tail(f, "x").contains("84.0% of frames"), "p99 and the share of late frames: " + Stress.tail(f, "x"))
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
