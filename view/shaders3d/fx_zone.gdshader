shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
#include "fx_land.gdshaderinc"
#include "spell_tones.gdshaderinc"
// Areas on the land, painted: each ends at its radius in a shape of its own, without a drawn line. The ground between is left to be seen.
// columns: (radius, share of its time gone, seconds it lasts), (index of a field, paint, 1 if it harms us), (0), middle.
// custom: seconds old, kind, seed, strength. color: whose it is, for fields

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;
uniform vec3 circles[48]; // power fields: x, y, radius
uniform int circle_n = 0;

varying flat vec4 side;
varying flat vec4 kind;
varying flat vec4 facts; // radius, share gone, seconds, index of a field
varying flat vec2 more; // paint, harms us
varying vec2 at;

void vertex() {
	vec3 size = MODEL_MATRIX[0].xyz, mid = MODEL_MATRIX[3].xyz;
	side = COLOR;
	kind = INSTANCE_CUSTOM;
	facts = vec4(size, MODEL_MATRIX[1].x);
	more = MODEL_MATRIX[1].yz;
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

// petals, points or tongues side by side in a ring: how far inside one is, 1 at its foot
float scallop(float an, float d, float n, float from, float to, float point) {
	if (to <= from + 0.01 || d > to) {
		return -1.0;
	}
	float off = abs(fract(an / 6.2832 * n) - 0.5) * 2.0;
	float l = clamp((d - from) / (to - from), 0.0, 1.0);
	return pow(1.0 - l, point) - off;
}

void fragment() {
	int shape = int(kind.y + 0.5), hue = int(more.x + 0.5);
	float r = facts.x, gone = facts.y, age = kind.x, seed = kind.z;
	float left = (1.0 - gone) * facts.z;
	float d = length(at), an = atan(at.y, at.x);
	float m = d * r; // metres from the middle
	vec2 p = at * r; // metres
	float grown = 1.0 - pow(1.0 - clamp(age * 4.0, 0.0, 1.0), 3.0); // it opens from the middle
	float in_it = smoothstep(r * grown, r * grown - 0.05, m);
	float alive = smoothstep(0.0, 0.06, age) * (shape == 6 || shape == 7 || shape == 8 || shape == 13 || shape == 17 || shape == 18 ? 1.0 : smoothstep(0.0, 0.3, left)) * kind.w; // what is to come stays until it comes
	float n = g(p * 0.045 + seed * 3.0), fine = g(p * 0.16 - seed);
	vec3 c = vec3(0.0); // as seen
	float a = 0.0;
	float aa = fwidth(m) + 0.01;
	// the seam: short strokes of the brush just inside the edge, red if it harms us
	float stroke = g(vec2(an * r * 0.11 + seed, seed * 7.0 + now * 0.05));
	float seam = smoothstep(aa, -aa, abs(m - r * grown + 0.07) - 0.11 * smoothstep(0.34, 0.60, stroke));
	int seam_hue = more.y > 0.5 ? 13 : hue;
	float seam_a = 0.95;
	if (shape == 0) { // storm: under the cloud it is dark, and light runs round; that of the Blight is a whirl
		float w = an + 3.4 / (d + 0.45) + now * 2.6;
		float arm = abs(fract(w / 6.2832 * 5.0) - 0.5) * 2.0 + (n - 0.5) * 0.9;
		float edge = 1.0 - d + (g(vec2(an * 0.8 + now * 0.2, seed)) - 0.5) * 0.16;
		if (hue == 9) {
			float t = 0.16 + 0.62 * smoothstep(0.35, 1.0, arm) * smoothstep(0.02, 0.45, d) + 0.35 * smoothstep(0.30, 0.0, d);
			c = paint(hue, t, 0.05);
			a = smoothstep(0.0, 0.03, edge) * step(d, 1.0) * mix(0.30, 0.90, smoothstep(0.4, 0.75, t)) * grown;
		} else {
			c = paint(hue, 0.10 + 0.25 * smoothstep(0.55, 0.95, arm) * smoothstep(0.25, 0.9, d), 0.05);
			a = smoothstep(0.0, 0.03, edge) * step(d, 1.0) * (0.34 + 0.34 * smoothstep(0.55, 0.95, d)) * grown;
		}
		seam *= 0.0;
	} else if (shape == 1) { // ward: a band woven of two strands of sunlight; within it nothing is hidden
		float turn = an + now * 0.12, x = turn / 6.2832 * 15.0 * 2.0 * 3.1416;
		float y = (d - 0.925 * grown) / 0.058, s1 = abs(y - sin(x)), s2 = abs(y + sin(x));
		bool over = cos(x) * sin(x * 0.5 + 0.8) > 0.0;
		float st = over ? s1 : s2, su = over ? s2 : s1, wd = 0.36 * sqrt(1.0 + 0.9 * cos(x) * cos(x));
		float ea = smoothstep(wd, wd - 0.10, st), eb = smoothstep(wd, wd - 0.10, su);
		c = ea > 0.05 ? paint(hue, 0.95 - st / wd * 0.75, 0.05) : paint(hue, 0.60 - su / wd * 0.5, 0.05);
		a = max(ea, eb) * 0.95;
		float wash = in_it * (0.05 + 0.13 * smoothstep(0.55, 0.92, d));
		c = mix(paint(hue, 0.9, 0.05), c, step(0.01, a));
		a = max(a, wash);
		seam *= 0.0;
	} else if (shape == 2) { // time warp: a dial. Twelve strokes, two lines, and a hand that goes round too slowly
		float h12 = fract(an / 6.2832 * 12.0 + 0.5) - 0.5, quarter = step(abs(fract(an / 6.2832 * 4.0 + 0.5) - 0.5), 0.13);
		float mark = smoothstep(0.012, 0.0, abs(h12) * 6.2832 / 12.0 * d - mix(0.013, 0.026, quarter)) * step(mix(0.80, 0.74, quarter), d) * step(d, 0.90);
		float l1 = smoothstep(0.014, 0.008, abs(d - 0.965 * grown)), l2 = smoothstep(0.008, 0.003, abs(d - 0.715)) * step(0.3, grown);
		float a1 = (an - now * 0.35), side1 = fract(a1 / 6.2832 + 0.5) - 0.5, hand = abs(side1) * 6.2832 * d;
		float blade = smoothstep(0.014, 0.0, hand - 0.062 * smoothstep(0.70, 0.10, d) * smoothstep(0.02, 0.10, d)) * step(d, 0.70) * step(abs(side1), 0.25);
		float trail = pow(1.0 - fract((now * 0.35 - an) / 6.2832), 7.0) * step(d, 0.715);
		float hub = smoothstep(0.014, 0.006, abs(d - 0.07));
		float line = max(max(mark, blade), max(l1, max(l2 * 0.8, hub)));
		c = paint(hue, max(0.10, line * 0.90 + 0.0), 0.06);
		c = mix(c, paint(hue, 0.60, 0.06), (1.0 - line) * smoothstep(0.1, 0.9, trail));
		a = max(line * 0.95, in_it * (0.12 + 0.34 * trail + 0.24 * smoothstep(0.70, 0.96, d)));
		seam *= 0.0;
	} else if (shape == 3) { // murk: lumps of fog that roll, each with a lit back
		vec2 q = p * 0.095 + vec2(now * 0.022, seed);
		float f = g(q + 0.12 * vec2(g(q * 1.7 + now * 0.03), g(q * 1.7 - now * 0.02)));
		float f2 = g(q + vec2(0.022, 0.026) + 0.12 * vec2(g(q * 1.7 + now * 0.03), g(q * 1.7 - now * 0.02)));
		float edge = 1.0 - d + (f - 0.5) * 0.16;
		c = paint(hue, 0.22 + (f - f2) * 2.0 + (f - 0.5) * 0.4, 0.16);
		a = smoothstep(0.04, 0.07, edge * grown + grown - 1.0) * step(d, 1.02) * 0.70;
		seam *= 0.0;
	} else if (shape == 4) { // wall: the earth is thrown up where the thorns stand, the middle is trodden
		float band = smoothstep(0.66, 0.72, d + (n - 0.5) * 0.2);
		c = paint(14, 0.45 + (fine - 0.5) * 1.3 - 0.2 * band, 0.05);
		a = in_it * mix(0.22, 0.85, band) * step(d, 1.0);
		seam *= 0.0;
	} else if (shape == 5) { // trap: a few leaves that lie in a ring, hardly seen
		float six = abs(fract(an / 6.2832 * 6.0 + 0.5) - 0.5) / 6.0 * 6.2832; // rime in six branches, as far as he must come; and points at the edge
		float stem = smoothstep(0.03, 0.01, abs(sin(six)) * m - 0.02) * step(m, 1.5), twig = smoothstep(0.03, 0.01, abs(fract((m * cos(six) - abs(sin(six)) * m * 0.9) * 2.0) - 0.5) * 0.5 - 0.03) * step(abs(sin(six)) * m, 0.34 * (1.5 - m)) * step(m, 1.5);
		float tip = scallop(an, d, 12.0, 0.95, 1.0, 1.0);
		c = paint(hue, 0.85, 0.05);
		a = max(max(stem, twig) * 0.5, smoothstep(0.0, 0.1, tip) * step(0.95, d) * 0.55);
		seam *= 0.0;
	} else if (shape == 6 || shape == 18) { // a charge (6) or a blow of hooves and fists (18) to come: the ground glows and breaks outwards
		float full = gone * 1.04;
		float k = an / 6.2832 * 11.0 + (g(p * 0.13 + seed) - 0.5) * 2.4 + seed, off = abs(fract(k) - 0.5), i = fract(sin(floor(k) * 91.7) * 43.1);
		float crack = smoothstep(0.02, 0.0, (off - 0.15 * smoothstep(full * (0.82 + 0.18 * i), 0.0, d)) * d) * step(d, full);
		float beat = 0.5 + 0.5 * sin(age * age * (shape == 6 ? 6.0 : 4.0) + 1.0);
		float front = smoothstep(full - 0.16, full, d) * step(d, full);
		float t = 0.30 + 0.30 * smoothstep(0.5, 1.0, d / max(full, 0.01)) + (fine - 0.5) * 0.5 + 0.12 * beat;
		c = paint(hue, max(t, crack * (0.8 + 0.2 * beat)), 0.05);
		a = in_it * max(0.20 * step(full, d), step(d, full) * (0.34 + 0.16 * beat));
		a = max(a, max(crack * 0.95, front * 0.75));
		float tooth = scallop(an, d, 22.0, 0.90, 0.99, 1.0) * step(0.90, d); // teeth that point outwards: this far
		a = max(a, smoothstep(0.0, 0.08, tooth) * 0.85);
		c = mix(c, paint(hue, 0.7, 0.05), smoothstep(0.0, 0.08, tooth));
		seam *= 0.0;
	} else if (shape == 17) { // the foe is about to strike here: one turn of the brush, and red that runs out to it
		float full = smoothstep(gone * r + 0.10, gone * r - 0.10, m), inner = smoothstep(0.55, 0.0, r - m);
		float wide = 0.13 * (1.0 + 0.45 * sin(an * 2.0 + seed * 6.0) + 0.25 * sin(an * 5.0 + 2.0));
		float dry = g(vec2(an * r * 0.10, m * 0.9) + seed);
		float rim = smoothstep(r - wide - 0.05, r - wide, m) * smoothstep(r + 0.01, r - 0.03, m) * smoothstep(0.18, 0.34, dry + 0.1);
		c = mix(vec3(0.95, 0.16, 0.08), side.rgb, rim);
		a = max(in_it * (0.10 + 0.26 * full + 0.14 * inner) * (0.8 + 0.4 * dry), rim);
		seam *= 0.0;
	} else if (shape == 7) { // something falls here: its shade grows, drops run together
		float full = 0.25 + 0.75 * gone, e = full - d + (n - 0.5) * 0.25;
		float tooth = scallop(an + now * 0.5, d, 7.0, 0.72, 1.0, 0.8) * step(0.72, d);
		c = paint(hue, 0.25 + 0.35 * step(0.60, fine) + 0.5 * step(0.0, tooth), 0.05);
		a = max(smoothstep(0.0, 0.03, e) * 0.72 * in_it, smoothstep(0.0, 0.06, tooth) * 0.95);
		seam *= 0.0;
	} else if (shape == 8) { // the sign for the bomb: wedges run inwards, a burning point in the middle
		float beat = 0.5 + 0.5 * sin(now * (5.0 + 9.0 * gone));
		float k = fract(an / 6.2832 * 12.0), off = abs(k - 0.5) * 2.0;
		float run = fract(d * 2.2 + now * 0.75 + off * 0.16);
		float wedge = step(off, 0.62) * smoothstep(0.30, 0.27, run) * smoothstep(0.16, 0.20, d) * step(d, 0.93);
		float rim = smoothstep(0.045, 0.035, abs(d - 0.965)) * step(0.16, abs(fract(an / 6.2832 * 24.0) - 0.5));
		float dot_ = smoothstep(0.02, 0.0, d - 0.05 - 0.03 * beat), halo = smoothstep(0.02, 0.0, abs(d - 0.11) - 0.012);
		c = paint(hue, max(0.42 + 0.35 * wedge * d + rim * 0.15, max(dot_, halo * 0.7)), 0.05);
		a = max(in_it * (0.10 + 0.16 * gone), max(wedge * 0.52, max(rim * 0.95, max(dot_, halo))));
		seam *= 0.0;
	} else if (shape == 9) { // light that shows who hides: rings as on water, petals at the edge
		float w = fract(now * 0.30), w2 = fract(now * 0.30 + 0.5);
		float ring = smoothstep(0.016, 0.008, abs(d - w)) * (1.0 - w) + smoothstep(0.016, 0.008, abs(d - w2)) * (1.0 - w2);
		float petal = scallop(an + now * 0.12, d, hue == 0 ? 40.0 : 22.0, 0.955, 1.0, hue == 0 ? 0.2 : 0.7) * step(0.955, d);
		float beam = smoothstep(0.16, 0.0, fract((now * 0.9 - an) / 6.2832)) * step(d, 0.955);
		c = paint(hue, max(0.60 + 0.3 * ring, petal > 0.0 ? 0.75 : 0.0), 0.05);
		a = max(in_it * (0.05 + 0.20 * floor(beam * 3.0) / 3.0), max(ring * 0.55, smoothstep(0.0, 0.1, petal) * 0.9));
		seam *= 0.0;
	} else if (shape == 10) { // where things rain down: the light of what comes, and wedges at the edge
		float k = scallop(an + now * 0.25, d, 18.0, 0.90, 0.995, 1.0) * step(0.90, d);
		float ray = smoothstep(0.55, 0.62, 0.5 + 0.5 * sin(an * 9.0 + now * 0.8)) * (hue == 8 ? 1.0 : 0.0);
		c = paint(hue, 0.62 + 0.2 * step(0.3, k) + ray * 0.1, 0.05);
		a = max(in_it * (0.13 + 0.10 * ray), smoothstep(0.0, 0.08, k) * 0.9);
		seam *= 0.0;
	} else if (shape == 11) { // pools of bile that boil
		vec2 cell = floor(p * 0.62), in_c = fract(p * 0.62);
		float sum = 0.0, pop = 0.0;
		for (int i = 0; i < 9; i++) { // pools that run into each other
			vec2 o = vec2(float(i % 3) - 1.0, float(i / 3) - 1.0), id = cell + o;
			vec2 h = fract(sin(vec2(dot(id, vec2(127.1, 311.7)), dot(id, vec2(269.5, 183.3))) + seed) * 43758.5);
			vec2 away = o + 0.1 + 0.8 * h - in_c;
			float big = (0.20 + 0.44 * h.x) * smoothstep(0.0, 0.5, age - h.y * 0.8), q = big - length(away * vec2(1.0, 1.0 + 0.4 * h.y));
			sum += exp(q * 11.0);
			float b = fract(now * (0.5 + 0.4 * h.y) + h.x * 7.0);
			pop = max(pop, smoothstep(0.035, 0.0, abs(length(away - (h - 0.5) * 0.3) - 0.13 * b)) * (1.0 - b) * step(0.1, q));
		}
		float deep = log(max(sum, 0.0001)) / 11.0 + (fine - 0.5) * 0.14;
		float h1 = smoothstep(0.0, 0.16, deep), step_ = length(vec2(dFdx(m), dFdy(m))) + 0.0001;
		float lit = clamp((dFdx(h1) * 0.6 - dFdy(h1) * 0.7) / step_, -1.0, 1.0);
		c = paint(hue, 0.45 + 0.17 * lit + pop * 0.3 + 0.3 * step(0.74, fine + 0.05 * sin(now)) * step(0.10, deep), 0.05);
		a = smoothstep(0.0, 0.02, deep) * in_it * 0.88;
		float tooth = scallop(an + 0.2 * sin(now), d, 26.0, 0.93, 1.0, 0.7) * step(0.93, d);
		a = max(a, smoothstep(0.0, 0.1, tooth) * 0.9);
		seam *= 0.0;
	} else if (shape == 15) { // ground under the great ray: it cracks and glows, and is not hidden
		float f = g(p * 0.055 + seed), v = abs(f - 0.5), v2 = abs(g(p * 0.11 + 0.4) - 0.5);
		float line = smoothstep(0.030, 0.012, min(v, v2 * 1.3));
		float ray = smoothstep(0.55, 0.62, 0.5 + 0.5 * sin(an * 12.0 + now * 0.7)) * smoothstep(0.75, 0.95, d);
		c = paint(hue, max(0.35 + 0.5 * line, ray * 0.8), 0.06);
		a = in_it * max(0.20, max(line * 0.85 * (0.7 + 0.3 * sin(now * 5.0 + f * 30.0)), ray * 0.7));
		seam *= 0.0;
	} else if (shape == 12) { // canopy: the shade of leaves, and leaves round the edge
		float f = g(p * 0.10 + vec2(now * 0.010, now * 0.007));
		float leaf = -1.0, t = 0.2;
		for (int i = 0; i < 2; i++) { // two rows of leaves, each of its own length and lean
			float many = i == 0 ? 31.0 : 23.0, lean = an + (i == 0 ? 0.9 : -0.7) * (d - 0.9) + 0.02 * sin(now * 0.8 + float(i)) + float(i) * 0.1;
			float k = lean / 6.2832 * many, own = fract(sin(floor(k) * 91.7 + float(i)) * 43.1), off = (fract(k) - 0.5) * 2.0;
			float foot = i == 0 ? 0.86 : 0.80, l = clamp((d - foot) / ((i == 0 ? 0.08 : 0.06) + 0.06 * own), 0.0, 1.0);
			float e = 0.95 * sin(3.1416 * pow(l, 0.7)) - abs(off);
			if (e > 0.0 && d <= 1.0) {
				leaf = e;
				t = 0.24 + 0.20 * own + 0.24 * step(off, 0.0) + 0.16 * smoothstep(0.14, 0.05, abs(off)) - 0.12 * float(i);
			}
		}
		c = paint(hue, t, 0.05);
		a = leaf > 0.0 ? 0.88 : in_it * step(d, 0.9) * (0.05 + 0.20 * smoothstep(0.50, 0.53, f) * smoothstep(0.1, 0.8, d));
		seam *= 0.0;
	} else if (shape == 13) { // under the rolling ball: as far as it will burst
		float e = scallop(an + now * 1.2, d, 9.0, 0.70, 1.0, 0.7) * step(0.70, d);
		c = paint(hue, 0.5 + 0.4 * step(0.3, e), 0.05);
		a = max(in_it * 0.22 * smoothstep(1.0, 0.2, d), smoothstep(0.0, 0.06, e) * mix(0.45, 0.95, gone));
		seam *= 0.0;
	} else if (shape == 16) { // round a flyer: only its shade falls down here
		c = paint(hue, 0.1, 0.05);
		a = in_it * 0.20 * smoothstep(1.0, 0.8, d + (n - 0.5) * 0.4);
		seam *= 0.0;
	} else if (shape == 19) { // the Marshal's ground: a seam of gold stitches, and a beat of warmth that goes out from the Standard
		float many = floor(r * 3.4), k = an / 6.2832 * many, off = abs(fract(k) - 0.5), own = fract(sin(floor(k) * 91.7) * 43.1);
		float lng = (0.30 + 0.06 * own) - off, thick = 0.085 * (0.75 + 0.5 * own) - abs(m - r * grown + 0.16);
		float stitch = smoothstep(-0.01, 0.02, lng) * smoothstep(-aa, aa, thick);
		float t = fract(age / 3.2), front = t * r * 1.1;
		float wave = smoothstep(front - 2.2, front - 0.5, m) * smoothstep(front, front - 0.5, m) * smoothstep(1.0, 0.45, t);
		c = paint(hue, 0.72 - 0.35 * step(0.02, m - r * grown + 0.16), 0.05);
		a = max(stitch * 0.85, in_it * (0.10 * smoothstep(0.72, 1.0, d) + 0.13 * wave * (0.5 + 1.0 * n)));
		seam *= 0.0;
	} else if (shape == 20) { // honey: one thick pool with a lip, combs in its depth, bubbles that swell and burst
		vec2 dir = at / max(d, 0.001);
		float rim = r * (0.90 + 0.17 * (g(dir * 0.16 + seed) - 0.5) + 0.05 * sin(an * 5.0 + seed * 20.0)) * grown * (0.72 + 0.28 * smoothstep(0.0, 1.0, left));
		float deep = rim - m, slow = g(p * 0.035 + vec2(now * 0.008, seed));
		float lit = dot(dir, vec2(-0.66, -0.75));
		vec2 h = p * 0.80 + 0.5 * (slow - 0.5), s = vec2(1.0, 1.7320508); // a comb of cells
		vec2 ha = mod(h, s) - s * 0.5, hb = mod(h - s * 0.5, s) - s * 0.5;
		vec2 hc = abs(dot(ha, ha) < dot(hb, hb) ? ha : hb);
		float comb = hue == 18 ? 0.0 : smoothstep(0.43, 0.475, max(dot(hc, vec2(0.5, 0.8660254)), hc.x)) * smoothstep(0.5, 1.4, deep);
		float t = 0.44 + 0.18 * step(0.62, slow + 0.10 * (fine - 0.5)) - 0.10 * comb;
		float fresh = 1.0 - smoothstep(0.7, 1.8, age), torn = smoothstep(0.40, 0.56, g(vec2(an * r * 0.05, seed + 0.3))); // strong for a second, then it lies under the fight
		float lip = mix(0.15, 0.30, fresh);
		t = mix(t, lit > 0.0 ? 0.20 : 0.68, smoothstep(lip + 0.06, lip - 0.02, deep)); // dark on the near side of the light, bright beyond it
		t = mix(t, 0.12, fresh * smoothstep(0.10, 0.06, deep));
		float bubble = 0.0;
		float gloss = smoothstep(0.05, 0.02, abs(deep - 0.52 - 0.10 * sin(an * 3.0))) * smoothstep(0.25, 0.6, -lit) * smoothstep(0.35, 0.5, g(vec2(an * 0.5, seed)));
		t = mix(t, 1.0, gloss);
		vec2 cell = floor(p * 0.55);
		for (int i = 0; i < 9; i++) {
			vec2 id = cell + vec2(float(i % 3) - 1.0, float(i / 3) - 1.0);
			vec2 o = fract(sin(vec2(dot(id, vec2(127.1, 311.7)), dot(id, vec2(269.5, 183.3))) + seed) * 43758.5);
			float b = fract(now * (0.16 + 0.14 * o.x) + o.y * 7.0), up = smoothstep(0.0, 0.8, b), burst = smoothstep(0.84, 1.0, b);
			vec2 q = p - (id + 0.15 + 0.7 * o) / 0.55;
			float big = (0.16 + 0.30 * o.y) * up, l = length(q), room = step(0.9, deep) * step(0.3, o.x);
			if (burst <= 0.0) {
				t = mix(t, 0.50 + 0.25 * step(0.0, dot(q, vec2(-0.66, -0.75))), room * step(l, big));
				t = mix(t, 0.22, room * smoothstep(0.05, 0.03, abs(l - big)) * step(0.1, up));
				bubble = max(bubble, room * step(l, big + 0.03) * step(0.1, up));
				t = mix(t, 1.0, room * step(length(q + big * vec2(0.34, 0.40)), big * 0.26));
			} else {
				t = mix(t, 0.95, room * smoothstep(0.045, 0.025, abs(l - big * (1.0 + 0.7 * burst))) * (1.0 - burst));
			}
		}
		c = hue == 18 ? paint(14, t * 0.75, 0.05) * vec3(0.50, 0.30, 0.38) + vec3(0.75, 0.14, 0.08) * smoothstep(0.9, 1.0, t) : paint(hue, t, 0.05) * mix(vec3(0.80, 0.62, 0.42), vec3(1.0, 0.92, 0.80), smoothstep(0.78, 0.9, t));
		a = smoothstep(0.0, 0.03, deep) * mix(mix(mix(0.30, 0.80, torn), 0.95, fresh), mix(0.36, 0.58, fresh), smoothstep(lip, lip + 0.35, deep)) * step(d, 1.05);
		a = max(a, 0.9 * smoothstep(0.78, 0.9, t) * step(0.1, deep));
		a = max(a, max(0.52 * comb * step(0.5, deep), 0.60 * bubble) * step(0.0, deep));
		seam *= 0.0;
	} else if (shape == 21) { // round Pack Alpha: the prints of three packs that run about him, as far as his presence goes
		float way = facts.w > 0.5 ? -1.0 : 1.0, lng = 1.05, many = floor(6.2832 * r * 0.94 / lng), k = an * way / 6.2832 * many, i = floor(k);
		float gone_by = fract(now * 0.055 - (i + 0.5) / many * 3.0);
		vec2 q = vec2((fract(k) - 0.5) * 6.2832 * m / many, m - r * 0.94 - (mod(i, 2.0) < 0.5 ? 0.24 : -0.24)) / 0.34;
		float e = 1.0 - length((q + vec2(0.28, 0.0)) / vec2(0.52, 0.62));
		for (int j = 0; j < 4; j++) {
			float w = (float(j) - 1.5) * 0.50;
			e = max(e, 1.0 - length((q - vec2(0.62 - 0.55 * w * w, w * 1.15)) / vec2(0.30, 0.20)));
		}
		c = paint(hue, 0.62 + 0.25 * step(0.35, e), 0.05);
		a = smoothstep(0.0, 0.16, e) * 0.58 * smoothstep(0.98, 0.25, gone_by) * smoothstep(0.0, 0.02, gone_by);
		seam *= 0.0;
	} else if (shape == 22) { // the edge of a field that gives back shields: blades of grass with dew on every third
		float many = floor(r * 1.9) * 5.0, k = an / 6.2832 * many, i = floor(k), own = fract(sin(i * 91.7) * 43.1), of_ = mod(i, 5.0) - 2.0; // tufts of four and a gap
		float lng = (0.62 - 0.11 * of_ * of_ + 0.25 * own) * step(of_, 1.5), l = (m - r + 0.80) / lng, off = (fract(k) - 0.5) * 6.2832 * m / many - of_ * 0.10 * l * l - 0.05 * sin(now * 1.4 + i);
		float blade = l > 0.0 && l < 1.0 ? 0.10 * (1.0 - l) * smoothstep(0.0, 0.15, l) + 0.015 - abs(off) : -1.0;
		float drop = own > 0.55 && of_ > -0.5 && of_ < 0.5 ? 0.12 - length(vec2(off, m - r + 0.80 - lng * (0.25 + 0.5 * fract(now * 0.4 + own * 9.0)))) : -1.0;
		c = paint(drop > 0.0 ? 11 : 6, drop > 0.0 ? 0.75 : 0.45 + 0.25 * step(0.0, off), 0.05);
		a = max(smoothstep(-aa, aa, blade) * 0.80, smoothstep(0.0, aa * 2.0, drop) * 0.95);
		seam *= 0.0;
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
		float rim = smoothstep(-0.16, -0.11, deep) * mine;
		float inner = smoothstep(-0.9, 0.0, deep) * mine;
		float net = smoothstep(0.47, 0.5, max(abs(fract(w.x) - 0.5), abs(fract(w.y) - 0.5)));
		c = mix(side.rgb, vec3(1.0), 0.2 * rim);
		a = max((0.10 + 0.22 * inner + 0.09 * net) * mine, rim * 0.8);
		seam = 0.0;
	}
	if (more.y > 0.5 && shape != 14 && shape != 17) { // the enemy's: its outer border is red
		float band = min(0.16, 0.26 / r), red = smoothstep(1.0 - band, 1.0 - band * 0.85, d) * step(d, 1.0) * grown;
		c = mix(c, paint(13, 0.45 + 0.35 * step(1.0 - band * 0.5, d), 0.05), red);
		a = max(a, 0.92 * red);
	}
	c = mix(c, paint(seam_hue, 0.72, 0.05), seam * seam_a);
	a = max(a, seam * seam_a) * alive;
	if (a < 0.006) {
		discard;
	}
	ALBEDO = pow(c, vec3(2.2)) * a;
	ALPHA = a;
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
