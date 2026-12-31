shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

// a baked piece: colour with glow in alpha; normal x, y, roughness, metal. COLOR tints an instance, its alpha the dust on it
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 dust : source_color = vec3(0.33, 0.24, 0.18);
uniform float glow = 3.0;
uniform float sinks_from = -1.0; // from here down it fades into the haze of a chasm
uniform float sinks_to = -9.0;
uniform vec3 haze : source_color = vec3(0.05);
varying vec3 at;
varying float base;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	base = MODEL_MATRIX[3].y;
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 n = texture(bump, UV);
	NORMAL_MAP = vec3(n.rg, 1.0);
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float lies = COLOR.a * smoothstep(0.35, 0.95, up.y) * smoothstep(0.62, 0.35, dot(c.rgb, vec3(0.33)) + n.b * 0.2) * (1.0 - c.a);
	vec3 a = mix(c.rgb * COLOR.rgb, dust, lies * 0.55);
	float sunk = smoothstep(sinks_from, sinks_to, at.y);
	a = mix(a, haze, sunk);
	ALBEDO = fogged(a, at.xz);
	EMISSION = fogged(c.rgb * c.a * glow, at.xz) + fogged(haze, at.xz) * sunk * 0.6;
	METALLIC = n.a * 0.6 * (1.0 - lies) * (1.0 - sunk);
	ROUGHNESS = mix(n.b, 0.95, lies);
	SPECULAR = 0.45;
}
