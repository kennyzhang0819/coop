shader_type spatial;
render_mode specular_schlick_ggx, blend_mix, depth_draw_never;
#include "fog.gdshaderinc"

// as hd_decal, but shade falls on them: pictures lying on the ground, 4 x 4 on a sheet; INSTANCE_CUSTOM: which, how strong
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 at;
varying flat vec2 which;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	which = INSTANCE_CUSTOM.xy;
}

void fragment() {
	vec2 cell = vec2(mod(which.x, 4.0), floor(which.x / 4.0));
	vec2 uv = (cell + clamp(UV, 0.006, 0.994)) / 4.0;
	vec4 c = texture(skin, uv);
	vec2 n = texture(bump, uv).rg * 2.0 - 1.0;
	NORMAL = normalize(NORMAL + (TANGENT * n.x + BINORMAL * n.y) * 0.8);
	ALBEDO = fogged(c.rgb * 0.62, at.xz);
	ALPHA = c.a * which.y;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
}
