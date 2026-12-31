extends RefCounted
## What the 3D board spends on looks, in one place: Quality.level, then Quality.apply(...). quality=low|medium|high on the
## command line. scale=auto|dynamic|0.7 is how many pixels the 3D view is drawn with, for each side; what is 2D stays at the
## window's own. upscaler=auto|bilinear|fsr1|fsr2|metalfx|metalfx_temporal. What each costs: docs/3d.md.

const Scaler := preload("res://view/scaler3d.gd")

const LEVELS := {
	"low": {"msaa": Viewport.MSAA_DISABLED, "screen": Viewport.SCREEN_SPACE_AA_FXAA, "ssao": 0, "glow": false, "shadow": 2048, "soft": RenderingServer.SHADOW_QUALITY_HARD, "sun": 0.0},
	"medium": {"msaa": Viewport.MSAA_2X, "screen": Viewport.SCREEN_SPACE_AA_FXAA, "ssao": 1, "glow": true, "shadow": 4096, "soft": RenderingServer.SHADOW_QUALITY_SOFT_LOW, "sun": 0.0},
	"high": {"msaa": Viewport.MSAA_4X, "screen": Viewport.SCREEN_SPACE_AA_DISABLED, "ssao": 2, "glow": true, "shadow": 4096, "soft": RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, "sun": 0.7},
}

const UPSCALERS := {"bilinear": Viewport.SCALING_3D_MODE_BILINEAR, "fsr1": Viewport.SCALING_3D_MODE_FSR, "fsr2": Viewport.SCALING_3D_MODE_FSR2,
	"metalfx": Viewport.SCALING_3D_MODE_METALFX_SPATIAL, "metalfx_temporal": Viewport.SCALING_3D_MODE_METALFX_TEMPORAL}
const TEMPORAL := ["fsr2", "metalfx_temporal"] # these bring their own smoothing of edges
const SHARPNESS := 0.5 # of FSR 1; 0 is the sharpest, and makes the ground crawl

static var ssao := true # ssao=0 leaves it out, to see what it is worth
static var level := "medium"
static var scale := "auto" # or "dynamic", or a number
static var upscaler := "auto"
static var scaler: Scaler # in dynamic mode


static func from_args() -> void:
	ssao = not "ssao=0" in OS.get_cmdline_user_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("quality=") and LEVELS.has(a.substr(8)):
			level = a.substr(8)
		elif a.begins_with("scale=") and (a.substr(6) in ["auto", "dynamic"] or a.substr(6).is_valid_float()):
			scale = a.substr(6)
		elif a.begins_with("upscaler=") and (a.substr(9) == "auto" or UPSCALERS.has(a.substr(9))):
			upscaler = a.substr(9)


## `painted`: the land has the shade of its corners in its pictures, so SSAO is only for quality high.
static func apply(view: Viewport, env: Environment, sun: DirectionalLight3D, painted := false) -> void:
	var q: Dictionary = LEVELS[level]
	fit(view)
	env.ssao_enabled = q.ssao > (1 if painted else 0) and ssao
	if q.ssao > 0:
		var half: bool = q.ssao == 1
		RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_LOW if half else RenderingServer.ENV_SSAO_QUALITY_MEDIUM, half, 0.5, 2, 60.0, 200.0)
	env.glow_enabled = q.glow
	RenderingServer.directional_shadow_atlas_set_size(q.shadow, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(q.soft)
	sun.light_angular_distance = q.sun # above 0 shadows soften with distance, which costs more reads


## The upscaler that is used: the one asked for if this machine has it, else the nearest that it has.
static func upscaler_here(has_spatial: bool, has_temporal: bool) -> String:
	match upscaler:
		"auto": # MetalFX has not been held against it on a Mac yet
			return "fsr1"
		"metalfx":
			return "metalfx" if has_spatial else "fsr1"
		"metalfx_temporal":
			return "metalfx_temporal" if has_temporal else "fsr2"
	return upscaler


static func _has(feature: RenderingDevice.Features) -> bool:
	var rd := RenderingServer.get_rendering_device()
	return rd != null and rd.has_feature(feature)


## Sets the scale of the 3D view for its window. Again whenever the window's size changes.
static func fit(view: Viewport) -> void:
	var size: Vector2i = view.size
	var s := Scaler.for_window(size)
	if scale == "dynamic":
		if scaler == null:
			scaler = Scaler.new(s)
			RenderingServer.viewport_set_measure_render_time(view.get_viewport_rid(), true)
		s = scaler.scale
	else:
		scaler = null
		if scale != "auto":
			s = clampf(float(scale), 0.25, 2.0)
	var how := upscaler_here(_has(RenderingDevice.SUPPORTS_METALFX_SPATIAL), _has(RenderingDevice.SUPPORTS_METALFX_TEMPORAL))
	if s > 1.0:
		how = "bilinear" # the others only enlarge
	var q: Dictionary = LEVELS[level]
	var own: bool = how in TEMPORAL
	view.msaa_3d = Viewport.MSAA_DISABLED if own else q.msaa
	view.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED if own else q.screen
	view.fsr_sharpness = SHARPNESS
	view.scaling_3d_mode = UPSCALERS[how]
	view.scaling_3d_scale = s


## Every frame; does nothing unless the scale is dynamic.
static func follow(view: Viewport, delta: float) -> void:
	if scaler != null and scaler.note(RenderingServer.viewport_get_measured_render_time_gpu(view.get_viewport_rid()), delta):
		view.scaling_3d_scale = scaler.scale


## For whoever shows it: what is drawn and how.
static func says(view: Viewport) -> String:
	var s := view.scaling_3d_scale
	var how: String = UPSCALERS.find_key(view.scaling_3d_mode)
	var full := Vector2i(view.size)
	if is_equal_approx(s, 1.0) and not how in TEMPORAL:
		how = "no upscaler"
	return "3D drawn at %dx%d of %dx%d, scale %.2f%s, %s, quality %s" % [full.x * s, full.y * s, full.x, full.y, s, " (dynamic)" if scaler != null else "", how, level]
