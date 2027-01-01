shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "fx_land.gdshaderinc"
// Areas on the ground: a clear edge in the colour of whose it is, and inside what it does.
// columns: (radius, share of its time gone, seconds it lasts), (0), (0), middle. custom: seconds old, kind, seed, strength.
// color: the edge

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;
uniform vec3 circles[48]; // power fields: x, y, radius
uniform int circle_n = 0;

varying flat vec4 side;
varying flat vec4 kind;
varying flat vec4 facts; // radius, share gone, seconds, index of a field
varying vec2 at;

void vertex() {
	vec3 size = MODEL_MATRIX[0].xyz, mid = MODEL_MATRIX[3].xyz;
	side = COLOR;
	kind = INSTANCE_CUSTOM;
	facts = vec4(size, MODEL_MATRIX[1].x);
	vec2 o = VERTEX.xz * 2.0 * size.x * 1.08;
	vec3 w = vec3(mid.x + o.x, 0.0, mid.z + o.y);
	w.y = land_y(w.xz);
	at = o / size.x;
	vec3 v = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
	VERTEX = v * (1.0 - 0.2 / length(v));
}

float g(vec2 q) {
	return texture(grain, q).r;
}

void fragment() {
	int shape = int(kind.y + 0.5);
	float r = facts.x, gone = facts.y, age = kind.x, seed = kind.z;
	float left = (1.0 - gone) * facts.z;
	float d = length(at), an = atan(at.y, at.x);
	float m = d * r; // metres from the middle
	float in_it = smoothstep(r, r - 0.04, m);
	float rim = smoothstep(r - 0.13, r - 0.09, m) * smoothstep(r + 0.01, r - 0.03, m);
	float inner = smoothstep(0.55, 0.0, r - m) * in_it; // towards the edge, from inside
	float alive = smoothstep(0.0, 0.25, age) * smoothstep(0.0, 0.3, left) * kind.w;
	vec3 body = vec3(0.0);
	float a = 0.0, add = 0.0;
	vec3 edge = side.rgb;
	float edge_a = 1.0;
	if (shape == 0) { // spore storm: a dark whirl that flashes
		float w = an + d * 2.4 - now * 1.6;
		float n = g(vec2(w * 0.32, d * 0.5) + seed) * 0.6 + g(at * 0.5 + vec2(now * 0.13, -now * 0.21)) * 0.55;
		float flash = step(0.75, fract(sin(floor(now * 11.0) * 91.7 + seed) * 437.5));
		body = mix(vec3(0.07, 0.05, 0.16), vec3(0.42, 0.36, 0.95), smoothstep(0.5, 0.75, n));
		body = mix(body, vec3(0.85, 0.95, 1.0), smoothstep(0.74, 0.82, n) * (0.5 + 0.5 * flash));
		a = in_it * (0.5 + 0.35 * smoothstep(0.4, 0.7, n));
		add = a;
	} else if (shape == 1) { // ward: a flower of light under the dome
		float petal = abs(sin(an * 4.0 + now * 0.25));
		float line = smoothstep(0.05, 0.02, abs(d - 0.5 - 0.42 * petal));
		body = vec3(1.0, 0.86, 0.38);
		a = in_it * (0.12 + 0.12 * inner);
		add = in_it * (0.14 + 0.45 * line + 0.4 * inner);
	} else if (shape == 2) { // time warp: slow rings running inwards, a hand going round
		float k = fract(d * 3.0 + now * 0.35);
		float ring = smoothstep(0.75, 0.95, k) * smoothstep(1.0, 0.97, k);
		float tick = smoothstep(0.93, 0.97, abs(cos(an * 6.0))) * smoothstep(0.8, 0.82, d) * smoothstep(0.95, 0.93, d);
		float hand = smoothstep(0.08, 0.04, abs(fract((an - now * 0.8) / 6.2832 + 0.5) - 0.5) * 6.2832 * d) * step(d, 0.78);
		body = mix(vec3(0.1, 0.07, 0.3), vec3(0.55, 0.62, 1.0), max(ring * 0.55, max(tick, hand)));
		a = in_it * (0.45 + 0.4 * max(tick, hand));
		add = a;
	} else if (shape == 3) { // murk: one sees nothing through it
		float n = g(at * 0.42 + vec2(now * 0.05, seed)) * 0.6 + g(at * 0.9 - vec2(now * 0.08, now * 0.03)) * 0.4;
		body = mix(vec3(0.07, 0.09, 0.03), vec3(0.42, 0.44, 0.13), smoothstep(0.35, 0.68, n));
		a = in_it * 0.86;
		add = a;
	} else if (shape == 4) { // wall
		float n = g(at * 0.6 + seed);
		body = mix(vec3(0.05, 0.12, 0.09), vec3(0.25, 0.85, 0.6), smoothstep(0.55, 0.65, n) * 0.7);
		a = in_it * 0.4;
		add = a;
	} else if (shape == 5) { // trap: hardly there
		float an2 = abs(sin(an * 3.0 + now * 0.4));
		body = vec3(0.4, 0.75, 1.0);
		add = in_it * (0.06 + 0.5 * smoothstep(0.03, 0.01, abs(m - 0.7 - 0.25 * an2)));
		rim = smoothstep(r - 0.07, r - 0.05, m) * smoothstep(r, r - 0.02, m) * step(0.5, fract(an * 18.0 / 6.2832));
		edge_a = 0.6;
	} else if (shape == 6 || shape == 7) { // a charge or bile about to burst: fills up to the edge
		float full = smoothstep(gone * r + 0.03, gone * r - 0.03, m);
		body = shape == 6 ? vec3(1.0, 0.4, 0.1) : vec3(0.65, 0.95, 0.15);
		float beat = 0.5 + 0.5 * sin(age * age * 9.0 + 1.0);
		a = in_it * (0.18 + full * 0.3);
		add = in_it * (0.14 + full * (0.35 + 0.3 * beat));
		float cross_ = smoothstep(0.05, 0.03, min(abs(at.x), abs(at.y)) * r) * step(0.75, d);
		add = max(add, cross_ * in_it);
	} else if (shape == 17) { // the foe is about to strike here: one turn of the brush, and red that runs out to it
		float full = smoothstep(gone * r + 0.10, gone * r - 0.10, m);
		float wide = 0.13 * (1.0 + 0.45 * sin(an * 2.0 + seed * 6.0) + 0.25 * sin(an * 5.0 + 2.0));
		float dry = g(vec2(an * r * 0.10, m * 0.9) + seed);
		body = vec3(0.95, 0.16, 0.08);
		rim = smoothstep(r - wide - 0.05, r - wide, m) * smoothstep(r + 0.01, r - 0.03, m) * smoothstep(0.18, 0.34, dry + 0.1);
		a = in_it * (0.10 + 0.26 * full + 0.14 * inner) * (0.8 + 0.4 * dry);
		add = a;
	} else if (shape == 8) { // nuke: the ring closes on a red dot
		float close_ = mix(r, 0.3, gone);
		float ring = smoothstep(0.16, 0.08, abs(m - close_));
		float beat = 0.5 + 0.5 * sin(now * 12.0);
		float dot_ = smoothstep(0.34, 0.26, m) * (0.55 + 0.45 * beat);
		float halo = pow(max(0.0, 1.0 - m / 1.4), 2.0) * beat;
		float spoke = smoothstep(0.06, 0.03, min(abs(at.x), abs(at.y)) * r) * step(0.8, d) * in_it;
		float bands = step(0.5, fract((an * r - now * 1.5) * 0.5)) * smoothstep(r - 0.55, r - 0.5, m) * in_it;
		body = vec3(1.0, 0.13, 0.07);
		a = max(max(ring * 0.7, dot_), max(spoke, in_it * 0.14));
		add = max(max(ring, dot_), max(spoke, max(halo, in_it * (0.08 + 0.1 * inner)))) + bands * 0.4;
	} else if (shape == 9) { // reveal: a light sweeps round
		float w = fract((now * 1.1 - an) / 6.2832);
		float wave = fract(now * 0.4);
		body = vec3(0.55, 0.9, 1.0);
		add = in_it * (0.05 + 0.32 * pow(1.0 - w, 9.0) + 0.3 * inner * 0.6 + 0.14 * smoothstep(0.05, 0.0, abs(d - wave)) * (1.0 - wave));
	} else if (shape == 10) { // where things rain down
		float spoke = smoothstep(0.08, 0.05, min(abs(at.x), abs(at.y)) * r) * smoothstep(0.7, 0.72, d) * in_it;
		body = side.rgb;
		a = in_it * 0.1 + spoke * 0.5;
		add = in_it * (0.1 + 0.25 * inner) + spoke;
	} else if (shape == 11 || shape == 15) { // ground that burns, in bile (11) or in sunlight (15)
		float n = g(at * r * 0.13 + vec2(now * 0.06, seed)) * 0.55 + g(at * r * 0.29 - vec2(now * 0.11, now * 0.07)) * 0.45;
		if (shape == 11) {
			body = mix(vec3(0.1, 0.16, 0.02), vec3(0.5, 0.75, 0.08), smoothstep(0.4, 0.6, n));
			body = mix(body, vec3(0.9, 1.0, 0.45), smoothstep(0.62, 0.68, n));
			a = in_it * 0.72;
			add = a;
		} else {
			body = mix(vec3(0.6, 0.22, 0.03), vec3(1.0, 0.75, 0.25), smoothstep(0.42, 0.6, n));
			a = in_it * 0.4;
			add = in_it * (0.3 + 0.5 * smoothstep(0.45, 0.65, n));
		}
	} else if (shape == 12) { // canopy: leaves of shade
		float n = g(at * r * 0.12 + vec2(now * 0.02, now * 0.013));
		float leaf = smoothstep(0.5, 0.53, n);
		body = mix(vec3(0.12, 0.3, 0.16), vec3(0.45, 0.75, 0.45), smoothstep(0.62, 0.66, n) * 0.6);
		a = in_it * (0.14 + 0.24 * leaf);
		add = a;
	} else if (shape == 13) { // where the rolling burst is
		float full = 1.0 - gone;
		float arc = step(fract(an / 6.2832 + 0.25), full);
		body = vec3(0.4, 0.95, 1.0);
		a = in_it * 0.2;
		add = in_it * (0.2 + 0.4 * inner);
		rim *= arc;
	} else if (shape == 14) { // a field plants draw power from: one outline round all of them
		vec2 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xz;
		int me = int(facts.w + 0.5);
		float deep = 1e3;
		int first = 99;
		for (int i = 0; i < circle_n; i++) {
			float e = length(w - circles[i].xy) - circles[i].z;
			if (e < 0.0 && first == 99) {
				first = i;
			}
			deep = min(deep, e);
		}
		float mine = first == me ? 1.0 : 0.0;
		rim = smoothstep(-0.16, -0.11, deep) * mine;
		inner = smoothstep(-0.9, 0.0, deep) * mine;
		float net = smoothstep(0.47, 0.5, max(abs(fract(w.x) - 0.5), abs(fract(w.y) - 0.5)));
		body = side.rgb;
		a = 0.06 * mine;
		add = (0.07 + 0.22 * inner + 0.09 * net) * mine;
		edge_a = 0.75;
	}
	// a dark line inside the bright one, so that it holds on any ground
	float dark = smoothstep(r - 0.24, r - 0.16, m) * smoothstep(r - 0.1, r - 0.13, m);
	if (shape == 14 || shape == 5 || shape == 17) {
		dark = 0.0;
	}
	vec3 c = pow(body, vec3(2.2)) * add; // colours are written as seen
	c *= 1.0 - dark * 0.6;
	a = max(a, dark * 0.5);
	c = mix(c, pow(edge, vec3(2.2)), rim * edge_a);
	a = mix(a, 1.0, rim * edge_a);
	ALBEDO = c * alive;
	ALPHA = clamp(a * alive, 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
	if (max(max(c.r, c.g), max(c.b, a)) * alive < 0.004) {
		discard;
	}
}
