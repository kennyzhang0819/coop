shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
// Ribbons: a piece of the way something took, each end as old as it is. Beams are the same, drawn anew each frame.
// columns: way to the end, (half width, how far along the whole at the start, at the end), (kind, heat, 0), start
// custom: when it was at the start, at the end, seconds it lasts, seed. color: the glow, and how strong

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;

varying flat vec4 tint;
varying flat vec4 kind; // kind, heat, seed, metres long
varying float p;
varying float along;

void vertex() {
	float x = VERTEX.x + 0.5;
	float born = mix(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.y, x);
	float life = INSTANCE_CUSTOM.z;
	p = (now - born) / max(life, 0.001);
	tint = COLOR;
	vec3 way = MODEL_MATRIX[0].xyz, size = MODEL_MATRIX[1].xyz, a = MODEL_MATRIX[3].xyz;
	kind = vec4(MODEL_MATRIX[2].x, MODEL_MATRIX[2].y, INSTANCE_CUSTOM.w, length(way));
	along = mix(size.y, size.z, x);
	if (now < INSTANCE_CUSTOM.x || now - INSTANCE_CUSTOM.y >= life) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 va = (VIEW_MATRIX * vec4(a, 1.0)).xyz, vb = (VIEW_MATRIX * vec4(a + way, 1.0)).xyz;
		vec3 d = vb - va;
		vec3 side = normalize(cross(d, -(va + vb) * 0.5) + vec3(0.00001));
		float w = size.x;
		int k = int(kind.x + 0.5);
		if (k == 0) { w *= max(0.0, 1.0 - p); }
		if (k == 1) { w *= 0.45 + 1.5 * sqrt(clamp(p, 0.0, 1.0)); }
		if (k == 2) { w *= 1.0 + 0.4 * p; }
		vec3 v = mix(va, vb, x) + side * VERTEX.y * 2.0 * w;
		if (k == 1) { v.y += p * 0.22; }
		VERTEX = v * (1.0 - 0.3 / length(v));
	}
}

void fragment() {
	int k = int(kind.x + 0.5);
	float y = UV.y * 2.0 - 1.0;
	float q = clamp(1.0 - p, 0.0, 1.0);
	vec3 c = tint.rgb * tint.rgb;
	float a = 0.0, add = 0.0;
	if (k == 0) { // light that lingers
		float in_ = smoothstep(1.0, 0.80, abs(y)), core = smoothstep(0.50, 0.36, abs(y));
		c = mix(c * 1.15, mix(c, vec3(1.0), 0.6) * 1.8, core);
		a = in_ * min(1.0, q * 2.2) * min(1.0, tint.a) * 0.85;
		add = a;
	} else if (k == 1) { // smoke that spreads and tears
		float g = texture(grain, vec2(along * 0.16 + kind.z, y * 0.14 + kind.z * 3.0 + p * 0.10)).r;
		float e = 1.0 - abs(y) + (g - 0.5) * 1.5 - p * 1.15;
		a = smoothstep(0.0, 0.07, e) * min(1.0, tint.a * 1.25) * smoothstep(0.0, 0.05, p) * smoothstep(0.0, 0.4, along);
		float lit = y * -0.5 + (g - 0.5) * 1.4; // three tones, the light from above
		c = c * (0.62 + 0.34 * smoothstep(-0.22, -0.14, lit) + 0.40 * smoothstep(0.20, 0.28, lit)) + vec3(1.4, 0.36, 0.05) * kind.y * smoothstep(0.16, 0.08, p);
		add = a;
	} else if (k == 2) { // the air a blade cuts
		float g = texture(grain, vec2(along * 0.5 + kind.z, y * 0.5)).r;
		float s = smoothstep(-1.0, 0.55, -y) * smoothstep(1.0, 0.8, abs(y));
		add = s * q * q * (0.55 + 0.9 * g) * tint.a;
		c = mix(c * 1.3, vec3(1.6), smoothstep(0.35, 0.9, -y) * q * 0.75);
		a = add * 0.35;
	} else { // a beam; the hotter, the whiter and wilder
		float h = kind.y;
		float g = texture(grain, vec2(along * 0.16 - now * (2.2 + 2.0 * h), y * 0.12 + kind.z)).r;
		float beat = 0.93 + 0.07 * sin(now * 53.0 + kind.z * 20.0 + along * 0.8);
		float s = abs(y + (g - 0.5) * 0.22) / ((0.44 + 0.34 * (g - 0.3)) * beat); // a saturated edge, a body, a narrow core far over 1
		float in_ = smoothstep(1.0, 0.90, s) * smoothstep(0.0, 0.25, along) * tint.a;
		vec3 own = tint.rgb * tint.rgb;
		own = max(own - vec3(min(own.r, min(own.g, own.b))) * 0.55, vec3(0.0));
		c = mix(own * 0.75, own * 1.7 + 0.06, smoothstep(0.84, 0.74, s));
		float core = smoothstep(0.34 + 0.12 * h, 0.24 + 0.12 * h, s);
		c = mix(c, mix(own, vec3(1.0), 0.80) * (2.3 + 1.2 * h), core);
		float halo = pow(max(0.0, 1.0 - abs(y)), 2.0) * 0.55 * smoothstep(0.0, 0.4, along) * tint.a;
		c = c * in_ + own * halo * (1.0 - in_);
		add = 1.0;
		a = in_;
		if (max(in_, halo) < 0.01) {
			discard;
		}
	}
	if (max(a, add) < 0.004) {
		discard;
	}
	ALBEDO = c * add;
	ALPHA = clamp(a, 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
