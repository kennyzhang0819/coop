shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
// Everything small that faces the camera: fire, smoke, sparks, petals, drops, stars.
// columns: way (m/s), (size at first, size at last, fall), (turn, drag, stretch), place. custom: born, life, shape, seed

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;

varying flat vec4 tint;
varying flat vec3 kind; // shape, seed, stretch
varying float p;

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	p = age / max(INSTANCE_CUSTOM.y, 0.001);
	int shape = int(INSTANCE_CUSTOM.z + 0.5);
	float seed = INSTANCE_CUSTOM.w;
	tint = COLOR;
	kind = vec3(INSTANCE_CUSTOM.z, seed, 1.0);
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 way = MODEL_MATRIX[0].xyz, size = MODEL_MATRIX[1].xyz, more = MODEL_MATRIX[2].xyz;
		float drag = max(more.y, 0.01);
		float gone = exp(-drag * age);
		vec3 at = MODEL_MATRIX[3].xyz + way * (1.0 - gone) / drag;
		at.y -= 0.5 * size.z * age * age;
		vec3 v = way * gone;
		v.y -= size.z * age;
		float s = mix(size.x, size.y, 1.0 - (1.0 - p) * (1.0 - p));
		vec3 mid = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
		mid *= 1.0 - (0.15 + s * 0.45) / length(mid); // clear of the ground it lies on
		vec2 q = VERTEX.xy * 2.0;
		if (shape == 4 || shape == 6) { // along its way
			vec2 d = (VIEW_MATRIX * vec4(v, 0.0)).xy;
			float len = length(d);
			d = len > 0.001 ? d / len : vec2(1.0, 0.0);
			q = d * q.x * s * (1.0 + len * (shape == 6 ? 0.16 : more.z)) + vec2(-d.y, d.x) * q.y * s;
		} else {
			float a = seed * 6.283 + more.x * age;
			if (shape == 5 || shape == 8) {
				q.y *= 0.35 + 0.65 * abs(sin(age * 7.0 + seed * 9.0)); // tumbles
			}
			if (shape == 3 || shape == 7 || shape >= 9) {
				a = more.x * age;
			}
			q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * q * s;
		}
		VERTEX = mid + vec3(q, 0.0);
	}
}

float star(vec2 q, float n, float deep, float sharp) {
	float a = atan(q.x, q.y);
	float f = abs(fract(a * n / 6.2832 + 0.5) - 0.5) * 2.0;
	return length(q) / mix(deep, 1.0, pow(1.0 - f, sharp));
}

void fragment() {
	int shape = int(kind.x + 0.5);
	vec2 q = UV * 2.0 - 1.0;
	q.y = -q.y;
	float d = length(q);
	float seed = kind.y;
	vec3 c = tint.rgb;
	float a = 0.0; // how much it covers
	float add = 0.0; // how much it lights up
	if (shape == 0) { // glow
		add = pow(max(0.0, 1.0 - d), 2.0) * (1.0 - p) * tint.a;
	} else if (shape == 1) { // fire, soot at the end
		float n = texture(grain, UV * 0.55 + vec2(seed * 7.0, seed * 3.0 + p * 0.25)).r;
		float e = 1.15 - d * 1.15 + (n - 0.5) * 1.5 - p * p * 1.5;
		a = smoothstep(0.0, 0.1, e) * smoothstep(1.0, 0.85, d);
		float hot = clamp(e * 1.1 - p * 0.75, 0.0, 1.0);
		c = mix(vec3(0.25, 0.2, 0.18), tint.rgb * 0.8, smoothstep(0.0, 0.22, hot + 0.2 * (1.0 - p)));
		c = mix(c, tint.rgb * 1.15 + 0.12, smoothstep(0.2, 0.45, hot));
		c = mix(c, vec3(1.0, 0.96, 0.8), smoothstep(0.5, 0.8, hot));
		a *= tint.a * mix(0.4, 1.0, smoothstep(0.0, 0.25, hot)); // soot is thin
		add = a;
	} else if (shape == 2) { // smoke, light from the upper left
		float n = texture(grain, UV * 0.5 + vec2(seed * 5.0, seed * 11.0 - p * 0.12)).r;
		float e = 1.0 - d + (n - 0.5) * 0.95 - p * 0.75;
		a = smoothstep(0.0, 0.22, e) * smoothstep(1.0, 0.8, d) * tint.a * (1.0 - p * p);
		c *= 0.7 + 0.55 * clamp(dot(q, vec2(-0.45, 0.6)) + (n - 0.5) * 1.2 + 0.3, 0.0, 1.0);
		add = a;
	} else if (shape == 3) { // flash
		float s = star(q, 5.0 + floor(seed * 4.0), 0.36, 3.5);
		float k = 1.0 - p;
		a = smoothstep(1.0, 0.86, s / max(k, 0.05)) * tint.a;
		c = mix(c, vec3(1.0, 0.98, 0.9), smoothstep(0.75, 0.35, s / max(k, 0.05)));
		add = a + pow(max(0.0, 1.0 - d), 2.0) * k * 0.7 * tint.a;
		a *= 0.6;
	} else if (shape == 4) { // spark
		float w = (1.0 - p) * smoothstep(-1.0, 0.7, q.x) * smoothstep(1.0, 0.8, q.x);
		float s = abs(q.y) / max(w, 0.001);
		add = smoothstep(1.0, 0.5, s) * tint.a;
		c = mix(c, vec3(1.0), smoothstep(0.6, 0.1, s) * 0.75);
		a = add * 0.5;
	} else if (shape == 5) { // petal or leaf
		float w = (1.0 - q.x * q.x) * 0.55 * (1.0 + q.x * 0.35);
		a = smoothstep(0.0, 0.1, w - abs(q.y)) * smoothstep(1.0, 0.75, p) * tint.a;
		c *= 0.72 + 0.5 * step(0.0, q.y) + 0.25 * smoothstep(0.08, 0.02, abs(q.y));
		add = a;
	} else if (shape == 6) { // drop
		float s = 1.0 - smoothstep(0.6, 1.0, p);
		a = smoothstep(s, s - 0.14, d) * tint.a;
		c = mix(c * 0.5, c, smoothstep(s, s - 0.5, d));
		c = mix(c, vec3(1.0), smoothstep(0.3, 0.1, length(q - vec2(0.25, 0.3))) * 0.45);
		add = a;
	} else if (shape == 7) { // ring
		float w = 0.13 * (1.0 - p) + 0.015;
		add = smoothstep(w, w * 0.3, abs(d - 1.0 + w)) * (1.0 - p) * 0.8 * tint.a;
		c = mix(c, vec3(1.0), 0.35);
		a = add * 0.3;
	} else if (shape == 8) { // splinter
		float w = 0.42 - 0.3 * q.x * sign(seed - 0.5) - abs(q.x) * 0.12;
		a = smoothstep(0.0, 0.08, min(w - abs(q.y + 0.12 * q.x), 0.95 - abs(q.x))) * smoothstep(1.0, 0.8, p) * tint.a;
		c *= 0.7 + 0.45 * step(0.0, q.y);
		add = a;
	} else if (shape == 9) { // cross of healing
		float s = min(max(abs(q.x) * 2.6, abs(q.y)), max(abs(q.y) * 2.6, abs(q.x)));
		a = smoothstep(1.0, 0.88, s) * smoothstep(1.0, 0.7, p) * tint.a;
		c = mix(vec3(0.03, 0.09, 0.03), mix(c, vec3(1.0), 0.25), smoothstep(0.85, 0.7, s));
		add = a;
	} else if (shape == 10) { // star of the dazed
		float s = star(q, 5.0, 0.45, 1.0);
		a = smoothstep(1.0, 0.92, s) * tint.a;
		c = mix(vec3(0.12, 0.07, 0.0), c, smoothstep(0.86, 0.74, s));
		add = a;
	} else if (shape == 11) { // chevron, p says which way it goes
		float s = abs(q.y * 0.9 + abs(q.x) * 0.8 - 0.25);
		a = smoothstep(0.34, 0.26, s) * smoothstep(1.0, 0.9, abs(q.x)) * tint.a * (1.0 - p);
		c = mix(vec3(0.05), c, smoothstep(0.25, 0.16, s));
		add = a;
	} else if (shape == 12) { // shackle: a ring in four pieces round a dot
		float an = atan(q.y, q.x);
		a = smoothstep(0.2, 0.12, abs(d - 0.75)) * smoothstep(0.55, 0.7, abs(sin(an * 2.0))) + smoothstep(0.32, 0.24, d);
		a = min(a, 1.0) * tint.a;
		add = a;
	} else if (shape == 13) { // eye
		float lid = abs(q.y) - 0.62 * (1.0 - q.x * q.x);
		a = smoothstep(0.02, -0.06, lid) * tint.a;
		c = mix(vec3(0.05), c, smoothstep(-0.1, -0.2, lid));
		c = mix(c, vec3(0.05), smoothstep(0.32, 0.24, d));
		add = a;
	} else if (shape == 15) { // the stripes of a veteran, as many as the seed says
		float best = -1.0, n = floor(seed * 4.0 + 0.5);
		for (float i = 0.0; i < 2.5; i++) {
			if (i < n) {
				float y = q.y - (i - (n - 1.0) * 0.5) * 0.58 + abs(q.x) * 0.50 - 0.20;
				best = max(best, min(0.27 - abs(y), 0.86 - abs(q.x)));
			}
		}
		a = smoothstep(0.0, 0.05, best) * tint.a;
		c = mix(vec3(0.16, 0.07, 0.05), mix(c * vec3(0.86, 0.66, 0.38), c, step(q.x, 0.0)), smoothstep(0.08, 0.12, best));
		add = a;
	} else if (shape == 14) { // no power: a struck-out leaf
		float w = (1.0 - q.y * q.y) * 0.5 - abs(q.x);
		a = smoothstep(0.0, 0.08, w);
		c = mix(vec3(0.05), c, smoothstep(0.1, 0.2, w));
		float bar = abs(q.x + q.y) * 0.707;
		a = max(a, smoothstep(0.2, 0.13, bar) * smoothstep(1.0, 0.9, d));
		c = mix(c, vec3(0.9, 0.2, 0.12), smoothstep(0.14, 0.09, bar));
		a *= tint.a;
		add = a;
	}
	if (max(a, add) < 0.004) {
		discard;
	}
	// what lights up without covering: its colour counts in full, what lies behind stays
	ALBEDO = pow(max(c, vec3(0.0)), vec3(2.2)) * add; // colours are written as seen
	ALPHA = a;
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
