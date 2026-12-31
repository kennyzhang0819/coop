shader_type spatial;
render_mode specular_schlick_ggx, blend_mix, depth_draw_never, shadows_disabled;
#include "fog.gdshaderinc"
#include "moor_sky.gdshaderinc"

// pictures lying on the ground, 4 x 4 on a sheet; INSTANCE_CUSTOM: which, how strong. Where a picture is smooth, water stands
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 tone = vec3(1.0);
uniform float across = 4.0; // pictures in a row
varying vec3 at;
varying flat vec2 which;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	which = INSTANCE_CUSTOM.xy;
}

void fragment() {
	vec2 cell = vec2(mod(which.x, across), floor(which.x / across));
	vec2 own = which.y < 0.0 ? vec2(1.0 - UV.x, UV.y) : UV;
	vec2 uv = (cell + clamp(own, 0.006, 0.994)) / across;
	vec4 c = texture(skin, uv);
	vec3 b = texture(bump, uv).rgb;
	vec2 n = b.rg * 2.0 - 1.0;
	n.x *= which.y < 0.0 ? -1.0 : 1.0;
	float pool = smoothstep(0.40, 0.18, b.b);
	NORMAL = normalize(NORMAL + (TANGENT * n.x + BINORMAL * n.y) * 0.8);
	ALBEDO = fogged(c.rgb * tone * (0.95 - 0.4 * pool), at.xz);
	EMISSION = pool > 0.01 ? fogged(night(at.xz * 1.6, n * 0.1, TIME) * pool * 0.9, at.xz) : vec3(0.0);
	ALPHA = c.a * abs(which.y);
	ROUGHNESS = max(b.b, 0.3);
	SPECULAR = 0.25;
}
