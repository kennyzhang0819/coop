shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "painted_mist.gdshaderinc"

// sparks that leap from molten iron and fall back. INSTANCE_CUSTOM: its turn, seconds it lives, how high it leaps, how far
varying float age;
varying vec2 at;

void vertex() {
	float round_ = TIME / INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x;
	float t = fract(round_) * 2.2; // the rest of its round it is not there
	vec3 luck = fract(sin(vec3(1.0, 2.3, 3.7) * (floor(round_) * 0.37 + INSTANCE_CUSTOM.x * 91.0)) * 43758.5);
	age = t;
	vec2 way = vec2(cos(luck.x * 6.28), sin(luck.x * 6.28)) * INSTANCE_CUSTOM.w * (0.3 + 0.7 * luck.y);
	float leap = INSTANCE_CUSTOM.z * (0.5 + 0.5 * luck.z);
	vec3 o = MODEL_MATRIX[3].xyz + vec3(way.x * t, leap * 4.0 * t * (1.0 - t), way.y * t);
	vec3 v = (VIEW_MATRIX * vec4(way.x, leap * 4.0 * (1.0 - 2.0 * t), way.y, 0.0)).xyz;
	vec2 along = normalize(v.xy + 0.0001);
	float s = t < 1.0 ? 0.085 * (1.0 - 0.6 * t) : 0.0;
	vec3 q = (VIEW_MATRIX * vec4(o, 1.0)).xyz;
	q.xy += along * VERTEX.y * s * (2.0 + length(v.xy) * 0.5) + vec2(-along.y, along.x) * VERTEX.x * s * 2.0;
	at = o.xz;
	POSITION = PROJECTION_MATRIX * vec4(q, 1.0);
}

void fragment() {
	ALBEDO = fogged(mix(vec3(1.0, 0.82, 0.38), vec3(0.95, 0.26, 0.05), smoothstep(0.35, 0.75, age)), at);
	ALBEDO = vivid(ALBEDO);
}
