shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "fog.gdshaderinc"

// what wells up in a vent: pale marsh gas under black water
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float d = length(q);
	float a = texture(clouds, at.xz * 0.23 + vec2(TIME * 0.02, 0.0)).g, b = texture(clouds, at.zx * 0.31 - vec2(TIME * 0.03, 0.0)).r;
	float swirl = smoothstep(0.35, 0.75, a * 0.6 + b * 0.5 + (0.5 - d) * 0.35);
	vec3 c = mix(vec3(0.03, 0.16, 0.12), vec3(0.42, 0.95, 0.62), swirl);
	ALBEDO = fogged(c * (1.15 - 0.6 * d), at.xz);
}
