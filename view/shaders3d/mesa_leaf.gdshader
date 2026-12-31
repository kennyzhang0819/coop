shader_type spatial;
render_mode specular_schlick_ggx, cull_disabled;
#include "fog.gdshaderinc"
#include "mesa_sand.gdshaderinc"

// cloth and growth: seen from both sides, light comes through, the wind moves them. Alpha of a cloth's skin: how freely
uniform float cloth = 0.0;

void vertex() {
	vec3 v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	STAND(v)
	float loose = mix(clamp(over, 0.0, 1.2) * 0.035, textureLod(skin, UV, 0.0).a * 0.14, cloth);
	float t = TIME * mix(1.7, 2.6, cloth) + v.x * 0.9 + v.z * 0.6;
	float gust = 0.65 + 0.35 * sin(TIME * 0.43 + v.x * 0.07);
	VERTEX += (vec3(1.0, 0.0, 0.4) * (sin(t) + 0.4 * sin(t * 2.3 + v.y * 2.0)) + vec3(0.0, 0.3, 0.6) * sin(t * 1.4 + v.x * 1.8 + v.y * 1.4)) * loose * gust;
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 n = texture(bump, UV);
	NORMAL_MAP = vec3(n.rg, 1.0);
	float lies;
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 a = sanded(c.rgb * tint, up, 0.45 * (1.0 - cloth), at, over, lies);
	ALBEDO = fogged(a, at.xz);
	BACKLIGHT = ALBEDO * 0.55;
	ROUGHNESS = n.b;
	SPECULAR = 0.2;
}
