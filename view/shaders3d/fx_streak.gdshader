shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
// Everything that goes from one place to another: shots, beams, flames, tongues, what falls from the sky.
// columns: way to the end, (width, length of what travels or 0, second width), (0, 0, 0), start. custom: born, life, shape, seed

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;

varying flat vec4 tint;
varying flat vec4 kind; // shape, seed, length in widths, metres long
varying float p;

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	p = age / max(INSTANCE_CUSTOM.y, 0.001);
	tint = COLOR;
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 way = MODEL_MATRIX[0].xyz, size = MODEL_MATRIX[1].xyz, a = MODEL_MATRIX[3].xyz;
		vec3 b = a + way;
		if (size.y > 0.0) {
			float len = max(length(way), 0.001);
			float head = p * (len + size.y * 0.5);
			a = MODEL_MATRIX[3].xyz + way / len * max(0.0, head - size.y);
			b = MODEL_MATRIX[3].xyz + way / len * min(head, len);
		}
		vec3 va = (VIEW_MATRIX * vec4(a, 1.0)).xyz, vb = (VIEW_MATRIX * vec4(b, 1.0)).xyz;
		vec3 d = vb - va;
		float len = max(length(d), 0.001);
		vec3 side = normalize(cross(d, -(va + vb) * 0.5));
		float w = size.x;
		vec3 v = mix(va, vb, VERTEX.x + 0.5) + side * VERTEX.y * 2.0 * w;
		// room for the ends
		v += d / len * VERTEX.x * 2.0 * (size.y > 0.0 ? 0.0 : (INSTANCE_CUSTOM.z > 10.5 && INSTANCE_CUSTOM.z < 11.5 ? w : w * 0.5));
		v *= 1.0 - 0.3 / length(v);
		VERTEX = v;
		kind = vec4(INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, len / w + (INSTANCE_CUSTOM.z > 10.5 && INSTANCE_CUSTOM.z < 11.5 ? 2.0 : 0.0), len);
	}
}

void fragment() {
	int shape = int(kind.x + 0.5);
	float seed = kind.y, n = kind.z;
	float x = UV.x, y = UV.y * 2.0 - 1.0;
	vec3 c = tint.rgb;
	float a = 0.0, add = 0.0;
	float back = (1.0 - x) * n; // widths behind the head
	if (shape == 0) { // beam: white core, coloured rim
		float beat = 0.8 + 0.2 * sin(now * 60.0 + x * n * 0.6);
		float ends = smoothstep(0.0, 0.6, x * n) * smoothstep(0.0, 0.6, back);
		float s = abs(y) / beat;
		float k = smoothstep(1.0, 0.6, p);
		add = (smoothstep(0.62, 0.42, s) + pow(max(0.0, 1.0 - abs(y)), 2.0) * 0.6) * ends * k * tint.a;
		c = mix(c, vec3(1.0), smoothstep(0.34, 0.16, s));
		a = smoothstep(0.62, 0.42, s) * ends * k * 0.7;
	} else if (shape == 1) { // arrow: a shaft of steel with fire at its head and behind it
		float shaft = smoothstep(0.22, 0.12, abs(y)) * smoothstep(0.0, 0.4, back) * smoothstep(7.0, 6.0, back);
		float tip = smoothstep(0.0, 0.1, (0.75 - abs(y)) * 1.4 - abs(back - 1.0) * 0.8 + (1.0 - back) * 0.0) * step(0.0, back) * step(back, 1.9) * step(abs(y), back * 0.5);
		float glow = pow(max(0.0, 1.0 - abs(y)), 1.5) * x * x * 0.9;
		add = max(max(shaft, tip), glow * tint.a);
		c = mix(c, vec3(1.0, 0.97, 0.85), max(shaft * 0.7, tip));
		a = max(shaft, tip) * 0.9;
	} else if (shape == 2) { // tracer
		float w = 0.55 * x * smoothstep(0.0, 1.0, back);
		add = (smoothstep(w, w * 0.4, abs(y)) + pow(max(0.0, 1.0 - abs(y)), 2.0) * 0.4 * x * smoothstep(0.0, 1.0, back)) * tint.a;
		c = mix(c, vec3(1.0), smoothstep(w * 0.5, 0.0, abs(y)) * x);
		a = add * 0.4;
	} else if (shape == 3) { // shell: a dark slug in a hot sheath
		float body = length(vec2(max(0.0, abs(back - 1.5) - 0.7), y)) - 0.6;
		float s = smoothstep(0.0, -0.12, body);
		float tail = smoothstep(0.0, 1.0, x) * pow(max(0.0, 1.0 - abs(y) / (0.35 + 0.6 * x)), 1.2) * step(1.4, back);
		vec3 metal = mix(vec3(0.2, 0.15, 0.13), vec3(1.0, 0.86, 0.6), smoothstep(0.1, -0.5, y) * 0.75);
		c = mix(mix(c, vec3(1.0, 0.95, 0.75), tail * tail), metal, s);
		c = mix(c, tint.rgb * 1.2, smoothstep(0.75, 0.15, back) * s * 0.8);
		add = max(s, tail * tint.a);
		a = max(s, tail * 0.35);
	} else if (shape == 4) { // glob with drops behind it
		float wob = texture(grain, vec2(x * 0.6 - now * 1.4 + seed, y * 0.2 + seed)).r - 0.5;
		float r = length(vec2(back - 1.0, y)) - 0.78 + wob * 0.35;
		float tail = abs(y + wob * 0.9 * (1.0 - x)) - 0.55 * x * x + 0.1;
		float e = min(r, tail);
		a = smoothstep(0.05, -0.08, e) * tint.a;
		c = mix(c * 0.32, c, smoothstep(0.0, -0.3, e));
		c = mix(c, vec3(1.0), smoothstep(0.3, 0.12, length(vec2(back - 0.8, y + 0.28))) * 0.85);
		add = a + pow(max(0.0, 1.0 - length(vec2((back - 1.0) * 0.5, y))), 2.0) * 0.35;
	} else if (shape == 5) { // spine of bone, or a thorn
		float w = min(back * 0.28, 0.75) * smoothstep(0.0, 0.35, x);
		a = smoothstep(w, w - 0.16, abs(y));
		c = mix(c * 0.45, mix(c, vec3(1.0), 0.35), smoothstep(-0.25, 0.2, -y));
		add = a + pow(max(0.0, 1.0 - abs(y)), 2.0) * x * 0.25 * tint.a;
	} else if (shape == 6) { // puff of pollen: seeds round a light
		vec2 q = vec2(back - 1.0, y);
		float an = atan(q.y, q.x) + now * 6.0;
		float r = length(q);
		float f = smoothstep(0.98, 0.86, r / (0.72 + 0.26 * cos(an * 5.0)));
		float tail = pow(max(0.0, 1.0 - abs(y) * 1.5), 2.0) * x * step(1.0, back);
		c = mix(c, vec3(1.0, 1.0, 0.85), smoothstep(0.42, 0.25, r));
		a = f;
		add = max(f, tail * 0.7) * tint.a;
	} else if (shape == 7) { // lightning
		float t = floor(now * 24.0 + seed * 10.0);
		float z = (texture(grain, vec2(x * 0.45 + t * 0.37, seed + t * 0.13)).r - 0.5) * 2.6 * sin(x * 3.1416);
		float z2 = (texture(grain, vec2(x * 0.7 + t * 0.71, seed + 0.5)).r - 0.5) * 3.2 * sin(x * 3.1416);
		float s = min(abs(y - z), abs(y - z2) * 2.0);
		add = (smoothstep(0.17, 0.05, s) + pow(max(0.0, 1.0 - s * 1.6), 3.0) * 0.55) * (1.0 - p) * tint.a;
		c = mix(c, vec3(1.0), smoothstep(0.14, 0.03, s));
		a = smoothstep(0.17, 0.05, s) * (1.0 - p) * 0.6;
	} else if (shape == 8) { // tongue
		float reach = sin(min(1.0, p * 1.25) * 3.1416);
		float w = 0.45 + 0.4 * smoothstep(1.6, 0.4, abs((reach - x) * n - 0.8));
		float e = max(abs(y) - w, (x - reach) * n);
		a = smoothstep(0.0, -0.14, e);
		c = mix(c * 0.3, c, smoothstep(-0.02, -0.24, e));
		c = mix(c, vec3(1.0, 0.85, 0.85), smoothstep(0.14, 0.02, abs(y + 0.2)) * 0.5);
		add = a;
	} else if (shape == 9) { // jet of flame, widening
		float w = mix(0.18, 0.95, pow(x, 0.75));
		float g = texture(grain, vec2(x * 0.9 * max(1.0, kind.w * 0.3) - now * 2.6 + seed, y * 0.3 + seed)).r;
		float front = min(1.0, p * 3.2), rear = max(0.0, p * 1.7 - 0.7);
		float e = 1.0 - abs(y) / w + (g - 0.5) * 1.5 - smoothstep(0.65, 1.0, x) * 0.6;
		e *= smoothstep(front + 0.02, front - 0.12, x) * smoothstep(rear - 0.15, rear + 0.1, x);
		a = smoothstep(0.02, 0.16, e);
		c = mix(c * vec3(0.55, 0.25, 0.2), c, smoothstep(0.05, 0.35, e));
		c = mix(c, vec3(1.0, 0.95, 0.7), smoothstep(0.55, 1.0, e + (1.0 - x) * 0.3));
		add = a;
		a *= 0.75;
	} else if (shape == 10) { // whirling blade, its light behind it
		vec2 q = vec2(back - 1.0, y);
		float an = atan(q.y, q.x) - now * 26.0;
		float r = length(q);
		float f = smoothstep(0.95, 0.85, r) * smoothstep(0.28, 0.36, r) * smoothstep(0.25, 0.4, fract(an * 3.0 / 6.2832) );
		float tail = pow(max(0.0, 1.0 - abs(y) * 1.2), 1.5) * x * step(1.0, back);
		c = mix(c, vec3(1.0), smoothstep(0.6, 0.9, r) * 0.6 * f);
		a = f;
		add = max(f, tail * 0.6) * tint.a;
	} else if (shape == 11) { // pillar of light from the sky
		float k = smoothstep(0.0, 0.12, p) * smoothstep(1.0, 0.45, p);
		float g = texture(grain, vec2(x * 0.7 + now * 0.9, y * 0.35 + seed)).r;
		float w = (0.35 + 0.65 * k);
		float s = length(vec2(max(0.0, 1.0 - back), y)) / w; // round at its foot
		add = (smoothstep(1.0, 0.5, s) * (0.35 + 0.35 * g) + smoothstep(0.5, 0.25, s) * 0.6) * k * smoothstep(0.0, 0.3, x) * tint.a;
		c = mix(c, vec3(1.0, 1.0, 0.92), smoothstep(0.5, 0.2, s));
		a = smoothstep(0.5, 0.25, s) * k * 0.55 * smoothstep(0.0, 0.3, x);
	} else if (shape == 12) { // stream of drops
		float g = texture(grain, vec2(x * kind.w * 0.22 - now * 1.9 + seed, y * 0.35 + seed)).r;
		float arc = 0.55 * (1.0 - abs(y));
		float e = g + arc - 0.72;
		a = smoothstep(0.0, 0.1, e) * smoothstep(1.0, 0.7, p);
		c = mix(c * 0.4, c, smoothstep(0.04, 0.2, e));
		c = mix(c, vec3(1.0), smoothstep(0.3, 0.42, e) * 0.6);
		add = a;
	} else if (shape == 13) { // a thin line of aim
		a = smoothstep(1.0, 0.5, abs(y)) * tint.a;
		add = a;
	}
	if (max(a, add) < 0.004) {
		discard;
	}
	ALBEDO = pow(max(c, vec3(0.0)), vec3(2.2)) * add; // colours are written as seen
	ALPHA = clamp(a, 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
