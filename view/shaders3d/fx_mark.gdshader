shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
#include "fx_land.gdshaderinc"
// Flat things: scorch marks, puddles, shock rings, cuts, rings at the feet. They lie on the land, or level at a height.
// columns: (radius at first, at last, turn), (1 if level, square 0 or 1, 0), 0, middle. custom: born, life, shape, seed

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;

varying flat vec4 tint;
varying flat vec4 kind; // shape, seed, radius, 0
varying float p;

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	p = age / max(INSTANCE_CUSTOM.y, 0.001);
	tint = COLOR;
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 size = MODEL_MATRIX[0].xyz, mid = MODEL_MATRIX[3].xyz;
		float q = 1.0 - p;
		float r = mix(size.x, size.y, 1.0 - q * q * q);
		vec2 o = VERTEX.xz * 2.0 * r;
		o = mat2(vec2(cos(size.z), sin(size.z)), vec2(-sin(size.z), cos(size.z))) * o;
		vec3 w = vec3(mid.x + o.x, mid.y, mid.z + o.y);
		if (MODEL_MATRIX[1].x < 0.5) {
			w.y = clamp(land_y(w.xz), mid.y - 1.2, mid.y + 1.2);
		}
		vec3 v = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
		VERTEX = v * (1.0 - 0.14 / length(v));
		kind = vec4(INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, r, 0.0);
	}
}

void fragment() {
	int shape = int(kind.x + 0.5);
	vec2 q = UV * 2.0 - 1.0;
	float d = length(q), seed = kind.y, r = kind.z;
	float an = atan(q.y, q.x);
	vec3 c = tint.rgb;
	float a = 0.0, add = 0.0;
	if (shape == 0) { // scorched earth
		float n = texture(grain, q * 0.35 + seed * 7.0).r;
		float fine = texture(grain, q * r * 0.4 + seed * 3.0).r;
		float e = 1.0 - d + (n - 0.5) * 0.8;
		a = smoothstep(0.1, 0.75, e) * smoothstep(1.0, 0.8, d) * tint.a * smoothstep(1.0, 0.55, p);
		vec3 ember = vec3(0.95, 0.36, 0.08) * smoothstep(0.6, 0.68, fine) * smoothstep(1.0, 0.4, d) * 0.8 * smoothstep(1.4 / max(tint.a * 7.0, 1.0), 0.0, p);
		c = c + ember;
		add = a;
	} else if (shape == 1) { // puddle
		float n = texture(grain, q * 0.3 + seed * 5.0).r;
		float e = 1.0 - d + (n - 0.5) * 1.1 - 0.12 - p * p * 0.5;
		a = smoothstep(0.0, 0.05, e) * smoothstep(1.0, 0.9, d) * tint.a * smoothstep(1.0, 0.7, p);
		c = mix(c * 0.3, c * 0.8, smoothstep(0.03, 0.16, e));
		c = mix(c, c * 1.5 + 0.12, smoothstep(0.62, 0.72, texture(grain, q * 0.5 + seed + vec2(p, 0.0)).r));
		add = a;
	} else if (shape == 2) { // shock ring
		float w = min(0.3 * (1.0 - p) + 0.01, 0.45 / r);
		float e = (d - (1.0 - w)) / w;
		float torn = 0.55 + 0.9 * (texture(grain, vec2(an * 0.9 + seed, seed + p * 0.3)).r - 0.3);
		float s = smoothstep(0.0, 0.8, e) * smoothstep(1.0, 0.85, e) * clamp(torn, 0.0, 1.0);
		add = s * (1.0 - p) * (1.0 - p) * tint.a;
		c = mix(c, vec3(1.0), smoothstep(0.6, 0.9, e) * 0.35 * (1.0 - p));
		a = add * 0.4;
	} else if (shape == 3) { // a cut: an arc drawn from one side to the other
		float sweep = mix(-1.5, 1.7, 1.0 - pow(1.0 - p, 2.5));
		float back = sweep - an; // radians behind the edge
		float tail = 2.1 * (1.0 - p * 0.6);
		float t = clamp(back / tail, 0.0, 1.0);
		float mid = 0.74;
		float w = 0.24 * (1.0 - t) * smoothstep(-1.75, -0.6, an) * smoothstep(1.9, 1.2, an);
		float s = abs(d - mid + 0.05 * t) / max(w, 0.001);
		float in_it = step(0.0, back) * step(back, tail);
		a = smoothstep(1.0, 0.75, s) * in_it * smoothstep(1.0, 0.7, p) * tint.a;
		c = mix(c, vec3(1.0), smoothstep(0.7, 0.2, s) * (1.0 - t * 0.8));
		add = a;
		a *= 0.8;
	} else if (shape == 4) { // three claws
		float sweep = mix(-0.9, 1.0, 1.0 - pow(1.0 - p, 2.0));
		float along = q.y;
		float s = 1.0;
		for (int i = -1; i <= 1; i++) {
			float line = 0.5 + float(i) * 0.24 - along * along * 0.35;
			float w = 0.09 * smoothstep(-0.95, 0.1, along) * smoothstep(sweep + 0.04, sweep - 0.12, along);
			s = min(s, abs(q.x - line) / max(w, 0.0005));
		}
		a = smoothstep(1.0, 0.7, s) * smoothstep(1.0, 0.65, p) * tint.a;
		c = mix(c, vec3(1.0), smoothstep(0.6, 0.1, s) * 0.85);
		add = a;
		a *= 0.8;
	} else if (shape == 5) { // light on the ground
		add = pow(max(0.0, 1.0 - d), 2.0) * (1.0 - p) * tint.a;
	} else if (shape == 6) { // ring that closes in, for what comes down
		float s = abs(d - 0.93) * r;
		a = smoothstep(0.1, 0.05, s) * tint.a * smoothstep(0.0, 0.1, p);
		add = a;
	} else if (shape == 7) { // roots or slime round the feet; p goes round
		float n = texture(grain, q * 0.55 + seed).r;
		float e = 0.25 - abs(d - 0.66) + (n - 0.5) * 1.1;
		a = smoothstep(0.0, 0.05, e) * tint.a * 0.9;
		c = mix(c * 0.3, c * 0.8, smoothstep(0.04, 0.3, e));
		add = a;
	} else if (shape == 8) { // running dashes at the feet, for the hasty
		float k = fract(an * 3.0 / 6.2832 + p * 3.0);
		a = smoothstep(0.14, 0.08, abs(d - 0.86)) * smoothstep(0.0, 0.8, k) * tint.a;
		add = a;
		a *= 0.5;
	} else if (shape == 9) { // the ground a building is raised on
		vec2 b = abs(q);
		float m = max(b.x, b.y);
		float rim = smoothstep(1.0 - 0.14 / r, 1.0 - 0.1 / r, m);
		float corner = step(0.62, min(b.x, b.y));
		vec2 g = abs(fract(q * r) - 0.5);
		float net = smoothstep(0.46, 0.5, max(g.x, g.y));
		a = max(rim * (0.35 + 0.65 * corner), net * 0.12) * tint.a + 0.12 * tint.a;
		add = a;
	} else if (shape == 10) { // cracked open
		float n = texture(grain, q * 0.35 + seed).r;
		float s = abs(fract(an * 7.0 / 6.2832 + (n - 0.5) * 1.3) - 0.5);
		float w = 0.16 * pow(max(0.0, 1.0 - d), 1.3) + 0.006;
		a = smoothstep(w, w * 0.5, s) * smoothstep(1.0, 0.85, d + (n - 0.5) * 0.5) * tint.a * smoothstep(1.0, 0.6, p);
		c = mix(c, vec3(1.0, 0.45, 0.12), smoothstep(w * 0.5, 0.0, s) * smoothstep(0.25, 0.0, p));
		add = a;
	}
	if (max(a, add) < 0.004) {
		discard;
	}
	ALBEDO = pow(max(c, vec3(0.0)), vec3(2.2)) * add; // colours are written as seen
	ALPHA = a;
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
