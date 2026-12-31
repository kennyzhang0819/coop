shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, cull_disabled;
#include "fog.gdshaderinc"

// what is small and drifts. INSTANCE_CUSTOM: its turn, seconds it lives, how far it falls or rises, kind: 0 leaf, 1 spark, 2 moth
varying vec3 at;
varying vec2 q;
varying float age;
varying flat float kind;
varying flat float own;

void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	kind = k.w;
	own = k.x;
	age = fract(TIME / k.y + k.x);
	vec3 o = MODEL_MATRIX[3].xyz;
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	float s = 0.25;
	q = VERTEX.xy * 2.0;
	vec2 v = VERTEX.xy;
	if (kind < 0.5) { // rocks as it falls, blown a little to the right, and lies still at last
		float t = min(age * 1.2, 1.0);
		float sway = TIME * 1.3 + own * 40.0;
		at = o + vec3(t * 2.6 + sin(sway) * 0.45 * (1.0 - t), -k.z * t + 0.06, cos(sway * 0.8) * 0.35 * (1.0 - t));
		float w = own * 30.0 + sin(sway) * 1.1 * (1.0 - t);
		v = mat2(vec2(cos(w), sin(w)), vec2(-sin(w), cos(w))) * (v * vec2(1.0, 0.35 + 0.65 * abs(cos(sway * 0.7)) * (1.0 - t)));
	} else if (kind < 1.5) {
		at = o + vec3(age * 0.7 + sin(age * 9.0 + own * 30.0) * 0.16, age * k.z, cos(age * 7.0 + own * 50.0) * 0.16);
		s = 0.19 * (1.0 - age * 0.6);
	} else {
		float t = TIME * (2.0 + own) + own * 50.0;
		at = o + vec3(sin(t) * 0.42 + sin(t * 2.7) * 0.14, sin(t * 1.9) * 0.26, cos(t * 1.3) * 0.38);
		s = 0.17;
		v.x *= 0.35 + 0.65 * abs(sin(TIME * 19.0 + own * 20.0));
	}
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (r * v.x + u * v.y) * s, 1.0);
}

void fragment() {
	float leaf = step(abs(q.y) * 1.9, 1.0 - q.x * q.x);
	vec3 c = mix(vec3(0.46, 0.33, 0.13), vec3(0.33, 0.36, 0.16), step(0.5, fract(own * 7.0)));
	float a = leaf * smoothstep(0.0, 0.06, age) * smoothstep(1.0, 0.9, age);
	if (kind > 0.5 && kind < 1.5) {
		c = mix(vec3(2.4, 1.2, 0.35), vec3(1.4, 0.30, 0.06), age);
		a = smoothstep(1.0, 0.3, length(q)) * (1.0 - age) * step(0.35, fract(own * 13.0 + floor(TIME / 2.0) * 0.37));
	} else if (kind > 1.5) {
		c = vec3(0.62, 0.55, 0.42);
		a = step(abs(q.y), 0.25 + 0.6 * abs(q.x)) * step(length(q), 1.0) * 0.9;
	}
	ALBEDO = fogged(c, at.xz);
	ALPHA = a * fog_at(at.xz).r;
}
