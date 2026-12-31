shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

uniform vec3 deep_col : source_color = vec3(0.02, 0.16, 0.55);
uniform vec3 light_col : source_color = vec3(0.25, 0.75, 1.0);
varying vec3 at;
varying float up;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = VERTEX.y;
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	float glint = pow(max(0.0, sin(at.x * 1.7 + at.z * 1.1 - TIME * 0.9)), 24.0);
	vec3 up_n = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float facet = clamp(0.5 + 0.5 * up_n.x * -0.8 + 0.25 * up_n.y, 0.0, 1.0); // each side its own shade
	vec3 c = mix(deep_col, light_col, clamp(up * 0.3 + facet * 0.5 - 0.25 + (COLOR.r - 0.5) * 0.5, 0.0, 1.0));
	ALBEDO = fogged(c * 0.55, at.xz);
	EMISSION = fogged(deep_col * 0.35 + light_col * (rim * 0.4 + glint * 0.5 + smoothstep(0.8, 1.5, up) * 0.25), at.xz);
	ROUGHNESS = 0.18;
	SPECULAR = 0.6 * fog_at(at.xz).r;
}
