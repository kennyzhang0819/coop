shader_type spatial;
render_mode cull_disabled, shadows_disabled, unshaded;
#include "fog.gdshaderinc"

// a crow on its round: two wings of one triangle each. INSTANCE_CUSTOM: its turn, reach, speed, height
varying vec3 at;

void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float t = TIME * k.z + k.x * 6.283;
	vec3 o = MODEL_MATRIX[3].xyz + vec3(cos(t) * k.y, k.w + sin(t * 1.7 + k.x * 9.0) * 0.8, sin(t) * k.y * 0.6);
	vec3 f = normalize(vec3(-sin(t), 0.0, cos(t) * 0.6)) * sign(k.z);
	vec3 r = vec3(-f.z, 0.0, f.x);
	float glide = smoothstep(-0.2, 0.4, sin(TIME * 0.5 + k.x * 20.0));
	float flap = mix(0.18, sin(TIME * 11.0 + k.x * 30.0) * 0.9, glide);
	at = o + f * VERTEX.z + r * VERTEX.x + vec3(0.0, abs(VERTEX.x) * flap, 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at, 1.0);
}

void fragment() {
	ALBEDO = fogged(vec3(0.035, 0.045, 0.055), at.xz);
	ALPHA = fog_at(at.xz).r;
}
