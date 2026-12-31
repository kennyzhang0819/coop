shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_prepass_alpha, cull_back, shadows_disabled;
// A body one sees through: cloaked, a mirage, or out of time.

uniform vec3 tone : source_color = vec3(0.5, 0.8, 1.0);
uniform float solid = 0.12;
uniform float now = 0.0;
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.7);
	float band = smoothstep(0.25, 0.0, abs(fract(at.y * 0.7 + at.x * 0.18 - now * 0.45) - 0.5));
	float light = clamp(dot(NORMAL, normalize(vec3(-0.4, 0.7, 0.5))), 0.0, 1.0);
	ALBEDO = tone * (rim * 0.75 + band * 0.2 + solid * (0.5 + light));
	ALPHA = clamp(solid + rim * 0.25, 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
}
