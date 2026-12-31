extends RefCounted
## What the 3D board spends on looks, in one place: Quality.level, then Quality.apply(...). quality=low|medium|high on the
## command line. What each costs: docs/3d.md.

const LEVELS := {
	"low": {"msaa": Viewport.MSAA_DISABLED, "screen": Viewport.SCREEN_SPACE_AA_FXAA, "ssao": 0, "glow": false, "shadow": 2048, "soft": RenderingServer.SHADOW_QUALITY_HARD, "sun": 0.0},
	"medium": {"msaa": Viewport.MSAA_2X, "screen": Viewport.SCREEN_SPACE_AA_FXAA, "ssao": 1, "glow": true, "shadow": 4096, "soft": RenderingServer.SHADOW_QUALITY_SOFT_LOW, "sun": 0.0},
	"high": {"msaa": Viewport.MSAA_4X, "screen": Viewport.SCREEN_SPACE_AA_DISABLED, "ssao": 2, "glow": true, "shadow": 4096, "soft": RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, "sun": 0.7},
}

static var level := "medium"


static func from_args() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("quality=") and LEVELS.has(a.substr(8)):
			level = a.substr(8)


static func apply(view: Viewport, env: Environment, sun: DirectionalLight3D) -> void:
	var q: Dictionary = LEVELS[level]
	view.msaa_3d = q.msaa
	view.screen_space_aa = q.screen
	env.ssao_enabled = q.ssao > 0
	if q.ssao > 0:
		var half: bool = q.ssao == 1
		RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_LOW if half else RenderingServer.ENV_SSAO_QUALITY_MEDIUM, half, 0.5, 2, 60.0, 200.0)
	env.glow_enabled = q.glow
	RenderingServer.directional_shadow_atlas_set_size(q.shadow, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(q.soft)
	sun.light_angular_distance = q.sun # above 0 shadows soften with distance, which costs more reads
