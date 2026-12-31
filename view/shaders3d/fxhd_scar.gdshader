shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled, skip_vertex_transform, specular_schlick_ggx;
#include "fog.gdshaderinc"
#include "fx_land.gdshaderinc"
// What a fight leaves on the ground, with relief: the pictures of tools/fx_hd/marks.py. It lies on the land.
// columns: (half its size, turn, how much longer than wide), (0), (0), middle. custom: born, life, which, how wet. color: tone and strength

uniform float now = 0.0;
uniform sampler2D marks : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D leans : filter_linear_mipmap_anisotropic, repeat_disable;

varying flat vec4 tint;
varying flat vec4 kind; // which, wet, turn, seconds old
varying float p;
varying vec2 at;

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	p = age / max(INSTANCE_CUSTOM.y, 0.001);
	tint = COLOR;
	vec3 size = MODEL_MATRIX[0].xyz, mid = MODEL_MATRIX[3].xyz;
	kind = vec4(INSTANCE_CUSTOM.zw, size.y, age);
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		float grow = 1.0 - 0.45 * exp(-age * 16.0);
		vec2 o = VERTEX.xz * 2.0 * size.x * grow * vec2(size.z, 1.0);
		o = mat2(vec2(cos(size.y), sin(size.y)), vec2(-sin(size.y), cos(size.y))) * o;
		vec3 w = vec3(mid.x + o.x, 0.0, mid.z + o.y);
		w.y = clamp(land_y(w.xz), mid.y - 0.9, mid.y + 0.9);
		at = w.xz;
		vec3 v = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
		VERTEX = v * (1.0 - 0.10 / length(v));
	}
	NORMAL = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
}

void fragment() {
	vec2 cell = vec2(mod(kind.x + 0.01, 4.0), floor((kind.x + 0.01) / 4.0));
	vec2 uv = (floor(cell) + clamp(UV, 0.008, 0.992)) / 4.0;
	vec4 c = texture(marks, uv);
	vec3 l = texture(leans, uv).rgb;
	vec2 n = (l.rg * 2.0 - 1.0) * 1.25;
	n = mat2(vec2(cos(kind.z), sin(kind.z)), vec2(-sin(kind.z), cos(kind.z))) * n;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x, 1.0, n.y)), 0.0)).xyz);
	float left = smoothstep(1.0, 0.55, p + (1.0 - c.a) * 0.25);
	if (tint.b > 1.3) { // the blood of the Blight
		c.rgb = vec3(0.50, 0.16, 0.72) * max(c.r, max(c.g, c.b)) * 0.45;
	}
	ALBEDO = fogged(c.rgb * tint.rgb * tint.rgb, at);
	ALPHA = c.a * tint.a * left;
	ROUGHNESS = mix(0.95, 0.22, kind.y);
	SPECULAR = mix(0.15, 0.6, kind.y);
	EMISSION = vec3(2.0, 0.42, 0.05) * l.b * exp(-kind.w * 0.75) * step(0.5, tint.a) * fog_at(at).r;
}
