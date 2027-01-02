shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
#include "fx_land.gdshaderinc"
#include "spell_tones.gdshaderinc"
#include "fog.gdshaderinc"
// Painted things that lie on the land and are gone soon: waves, rays, cracks, burnt earth, petals, cuts.
// columns: (radius at first, at last, turn), (how many parts, 1 if level, how much it grows late), (speed of turning, 0, 0), middle
// custom: born, life, shape + 32 x paint, seed. color: what it is multiplied with, and how much covers

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;

varying flat vec4 tint;
varying flat vec4 kind; // shape, paint, seed, radius
varying flat float parts;
varying float p;
varying vec2 spot;

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	p = age / max(INSTANCE_CUSTOM.y, 0.001);
	tint = COLOR;
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 size = MODEL_MATRIX[0].xyz, more = MODEL_MATRIX[1].xyz, mid = MODEL_MATRIX[3].xyz;
		float q = 1.0 - p;
		float r = mix(size.x, size.y, 1.0 - q * q * q * q);
		float a = size.z + MODEL_MATRIX[2].x * age;
		vec2 o = VERTEX.xz * 2.0 * r;
		o = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * o;
		vec3 w = vec3(mid.x + o.x, mid.y, mid.z + o.y);
		if (more.y < 0.5) {
			w.y = clamp(land_y(w.xz), mid.y - 1.2, mid.y + 1.2);
		}
		spot = w.xz;
		vec3 v = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
		VERTEX = v * (1.0 - 0.16 / length(v));
		int code = int(INSTANCE_CUSTOM.z + 0.5);
		kind = vec4(float(code % 32), float(code / 32), INSTANCE_CUSTOM.w, r);
		parts = max(more.x, 1.0);
	}
}

float g(vec2 q) {
	return texture(grain, q).r;
}

float hash(float x) {
	return fract(sin(x * 127.1 + 3.7) * 4375.85);
}

void fragment() {
	int shape = int(kind.x + 0.5);
	vec2 q = UV * 2.0 - 1.0;
	float seed = kind.z, r = kind.w;
	float n = g(q * 0.23 + seed * 7.0), fine = g(q * r * 0.16 + seed * 3.0);
	float d = length(q), an = atan(q.y, q.x);
	float e = -1.0, t = 0.5, soft = 0.035, rest = 1.0; // how far inside, how light, and how much of the ground it hides
	if (shape == 0) { // a wave: hard before, ragged strokes behind
		float body_ = g(vec2(an * 0.55 + seed * 5.0, seed)), stroke = g(vec2(an * 4.5 + d * 1.5 + seed * 5.0, 0.3 + seed + d * 0.25));
		float thick = smoothstep(0.30, 0.62, body_ + 0.10 * sin(an * 2.0 + seed * 30.0));
		int of_ = int(kind.y + 0.5);
		if (of_ == 3 || of_ == 5 || of_ == 14) { // bone and earth: a few torn arcs, thrown out unevenly
			float k = an / 6.2832 * 5.0 + seed * 7.0, i = floor(k), f = fract(k);
			float mine = 0.985 - 0.10 * hash(i + seed * 9.0), wide = min(0.20, 0.75 / r) * (1.0 - p * 0.7) * sin(3.1416 * smoothstep(0.02, 0.86, f));
			float back = mine - d;
			e = min(back, wide - back);
			t = 0.92 - 0.6 * back / max(wide, 0.01) - p * 0.3 + (fine - 0.5) * 0.4;
		} else if (of_ == 6 || of_ == 11) { // what grows: blades that stand up one after the other
			float k = an / 6.2832 * floor(10.0 + r * 9.0), i = floor(k), off = abs(fract(k) - 0.5 + 0.5 * (d - 0.9)) * 2.0;
			float from = 0.985 - min(0.34, 1.0 / r) * (0.45 + 0.55 * hash(i + seed * 11.0)) * (1.0 - p * 0.8), l = clamp((d - from) / (0.985 - from), 0.0, 1.0);
			e = d < from || d > 0.985 ? -1.0 : (0.85 * (1.0 - l) * smoothstep(0.0, 0.25, l) - off) * 0.12;
			t = 0.35 + 0.5 * step(fract(k), 0.5) + 0.2 * l - p * 0.3;
		} else if (of_ == 9) { // the Blight: splinters, point outwards, no two alike
			float k = an / 6.2832 * floor(7.0 + r * 5.0) + seed, i = floor(k), off = abs(fract(k) - 0.5) * 2.0;
			float from = 0.96 - min(0.45, 1.3 / r) * hash(i * 1.7 + seed * 5.0) * (1.0 - p * 0.7) - 0.03, l = clamp((d - from) / (0.985 - from), 0.0, 1.0);
			e = d < from || d > 0.985 ? -1.0 : (0.9 * min((1.0 - l), l * 4.0) - off) * 0.14;
			t = 0.45 + 0.45 * step(fract(k), 0.5) - p * 0.2;
		} else if (of_ == 4 || of_ == 15) { // bile: a thick lip with drops before it
			float w = sin(an * 9.0 + seed * 20.0) * 0.5 + sin(an * 16.0 + seed * 9.0) * 0.3, wide = min(0.16, 0.5 / r) * (1.0 - p * 0.6);
			float lip = 0.87 + 0.055 * w * min(1.0, 4.0 / r);
			e = min(lip - d, d - lip + wide);
			vec2 cell = vec2(an / 6.2832 * floor(9.0 + r * 3.0) + seed, 0.0);
			float i = floor(cell.x);
			e = max(e, 0.020 + 0.018 * hash(i) - length(vec2((fract(cell.x) - 0.5) * 6.2832 * d / floor(9.0 + r * 3.0), d - 0.93 - 0.035 * hash(i + 4.0))) - p * 0.03);
			t = 0.45 + 0.4 * smoothstep(-0.02, 0.05, lip - d) * (1.0 - p) + 0.15 * sin(an + 2.2);
		} else if (of_ == 0 || of_ == 2) { // what is built: a clean double line, struck in lengths
			float cut = step(0.10, fract(an / 6.2832 * parts)), w1 = min(0.045, 0.16 / r) * (1.0 - p * 0.6);
			e = max(min(0.985 - d, d - 0.985 + w1), cut * 0.5 > 0.1 ? min(0.985 - w1 * 1.9 - d, d - 0.985 + w1 * 2.5) : -1.0);
			t = 0.95 - p * 0.5 - 0.4 * step(d, 0.985 - w1 * 1.5);
		} else { // fire and light: one turn of the brush, thick and thin, torn behind
			float wide = min(0.42, 1.35 / r) * (0.25 + 0.75 * thick) * (1.0 - p * 0.75);
			float back = (0.985 - 0.02 * (1.0 - thick) - d) / max(wide, 0.001);
			float tail = 0.15 + 2.6 * max(0.0, stroke - 0.36);
			e = min(back * 2.0, (tail - back) * 0.8) * wide;
			t = 0.98 - back * 0.48 - p * 0.30 + (fine - 0.5) * 0.25;
		}
	} else if (shape == 1) { // rays that shoot out over the ground
		float k = an / 6.2832 * parts + seed * 9.0, i = floor(k), off = abs(fract(k) - 0.5) * 2.0;
		float far = 0.55 + 0.45 * hash(i + seed * 40.0), from = smoothstep(0.05, 1.0, p) * 1.05;
		float w = 0.75 * smoothstep(1.0, 0.1, d / far) * smoothstep(from - 0.05, from + 0.35, d);
		e = (w - off) * d * 0.9;
		e = min(e, (far - d) * 2.0);
		t = 0.25 + 1.1 * (w - off) - 0.3 * p;
	} else if (shape == 2) { // the ground is broken open, light in the cracks at first
		float k = an / 6.2832 * parts + (n - 0.5) * 2.0 * d + seed * 9.0, i = floor(k), off = abs(fract(k) - 0.5);
		float far = (0.55 + 0.45 * hash(i + seed * 30.0)) * min(1.0, p * 14.0);
		float w = 0.17 * smoothstep(far, 0.0, d) + 0.05 * smoothstep(far, far * 0.7, d);
		float line = (w - off) * d;
		float web = (0.030 - abs(d - 0.42 - 0.16 * (n - 0.5)) ) * step(0.35, hash(i + 5.0)) * 0.8;
		e = max(line, web * min(1.0, p * 9.0)) * 1.6 - smoothstep(0.55, 1.0, p) * 0.06 - 0.004;
		e = max(e, (0.13 * (1.0 - smoothstep(0.5, 1.0, p)) - d + (n - 0.5) * 0.2));
		t = e * 9.0 * smoothstep(0.45, 0.0, p) * 1.4;
		soft = 0.09;
	} else if (shape == 3) { // burnt or wet earth: broad strokes from the middle, gone from the rim
		float rag = (g(q * 0.34 + seed * 5.0) - 0.5) * 0.75 + (g(q * 0.9 - seed) - 0.5) * 0.28;
		e = (0.80 + rag - d - smoothstep(0.35, 1.0, p) * 0.9) * 0.5;
		t = 0.66 - e * 1.7 + (fine - 0.5) * 0.5;
		soft = 0.06;
	} else if (shape == 4) { // a flower that opens: petals with a rib
		float open = 1.0 - pow(1.0 - min(1.0, p * 2.2), 3.0);
		float k = (an / 6.2832 + 0.5) * parts, i = floor(k), off = (fract(k) - 0.5) * 2.0;
		float l = d / max(open, 0.01);
		float w = 1.15 * sin(3.1416 * clamp(pow(l, 1.4), 0.0, 1.0)) * 0.9;
		float gone = smoothstep(0.45, 1.0, p);
		e = (w - abs(off)) * d * 1.6 / parts * 3.0 - gone * 0.25 + (n - 0.5) * 0.04;
		t = 0.42 + 0.35 * step(off, 0.0) + 0.3 * smoothstep(0.10, 0.04, abs(off)) + 0.25 * smoothstep(0.45, 0.05, l) - 0.2 * l;
	} else if (shape == 5) { // cogs of light, for what the Humans build: a toothed band
		float k = fract(an / 6.2832 * parts), tooth = smoothstep(0.20, 0.26, k) * smoothstep(0.80, 0.74, k);
		float wide = min(0.15, 0.24 / r), gone = smoothstep(0.5, 1.0, p);
		float out_ = 0.90 + tooth * 0.085;
		e = min(out_ - d, d - (0.985 - wide - 0.05)) - gone * wide * 0.7;
		t = 0.9 - abs(d - 0.90) / wide * 1.3;
	} else if (shape == 6) { // a cut, drawn from one side to the other
		float sweep = mix(-1.5, 1.9, 1.0 - pow(1.0 - min(p * 1.6, 1.0), 2.5)), back = sweep - an;
		float tl = clamp(back / 2.6, 0.0, 1.0);
		float w = 0.20 * (1.0 - tl) * smoothstep(-1.7, -0.5, an) * smoothstep(1.9, 1.0, an) * (1.0 - smoothstep(0.35, 1.0, p));
		float s = d - 0.74 + 0.05 * tl;
		e = min(w * (s > 0.0 ? 0.55 : 1.0) - abs(s), back * 0.3);
		t = 0.98 - 0.75 * tl - max(0.0, -s) * 3.0;
	} else if (shape == 7) { // claws: as many as there are parts
		float s = mix(-1.0, 1.15, 1.0 - pow(1.0 - min(p * 2.0, 1.0), 2.0));
		float one = 1.0, best = -1.0;
		for (int i = 0; i < 4; i++) {
			if (float(i) >= parts) { break; }
			float x0 = (float(i) - (parts - 1.0) * 0.5) * 0.36;
			float bend = x0 - (q.y * q.y) * 0.30 + 0.12;
			float lng = 0.92 - abs(x0) * 0.5;
			float w = 0.085 * smoothstep(lng, 0.0, abs(q.y)) * smoothstep(s + 0.02, s - 0.2, q.y) * (1.0 - smoothstep(0.45, 1.0, p));
			best = max(best, w - abs(q.x - bend));
		}
		e = best;
		t = 0.35 + e * 16.0;
	} else if (shape == 8) { // light that falls on the ground: it adds itself, softly, in its own colour
		e = 1.0;
		t = 0.45;
		rest = pow(max(0.0, 1.0 - d), 1.7) * (1.0 - p * p) * (0.50 + 0.35 * fine);
	} else if (shape == 9) { // leaves or thorns in a wreath round somebody's feet
		float k = an / 6.2832 * parts, i = floor(k), off = (fract(k) - 0.5) * 2.0;
		float rise = smoothstep(0.0, 0.15, p) * smoothstep(1.0, 0.8, p);
		float l = clamp((d - 0.60) / (0.36 * rise + 0.001), 0.0, 1.0);
		float lean = off + (l - 0.3) * 0.9;
		float w = 0.62 * sin(3.1416 * pow(l, 0.7)) * rise;
		e = (w - abs(lean)) * 0.16;
		t = 0.45 + 0.4 * step(lean, 0.0) + (1.0 - l) * 0.1;
	} else if (shape == 11) { // a hole with thrown-up earth about it
		float ragged = d + (g(q * 0.34 + seed * 5.0) - 0.5) * 0.55 + (g(q * 0.9 - seed) - 0.5) * 0.22;
		float fade = smoothstep(0.55, 1.0, p);
		e = (0.84 - ragged - fade * 0.9) * 0.5;
		float lip = smoothstep(0.42, 0.50, ragged), lit = dot(normalize(q + 0.0001), vec2(-0.66, -0.75)); // the far wall is in the light, the near rim too
		t = lip > 0.5 ? 0.52 + 0.24 * lit + (fine - 0.5) * 0.5 : 0.18 - 0.35 * lit * smoothstep(0.1, 0.42, ragged);
	} else if (shape == 12) { // a mouth in the land: black, teeth turned inwards like the blades of a shutter, embers far down; it shuts at the end
		float open = (1.0 - pow(1.0 - min(1.0, p * 14.0), 3.0)) * (1.0 - smoothstep(0.66, 1.0, p));
		float rag = (g(vec2(an * 0.9 + seed * 5.0, seed)) - 0.5) * 0.16 + 0.035 * sin(an * 7.0 + seed * 20.0);
		float R = (0.88 + rag) * (0.25 + 0.75 * open);
		e = min(R - d, 0.2) - (1.0 - open) * 0.10;
		float hot = smoothstep(0.58, 0.05, d / max(R, 0.01)) * (1.0 - smoothstep(0.25, 0.80, p));
		t = 0.10 + 0.95 * hot + (fine - 0.5) * 0.25 * hot;
		for (int j = 1; j >= 0; j--) { // two rows, the outer one over the inner
			float many = parts - float(j) * 4.0, foot = R * (j == 0 ? 0.97 : 0.66), lng = R * mix(j == 0 ? 0.33 : 0.20, j == 0 ? 0.95 : 0.62, smoothstep(0.66, 1.0, p)); // shut at the end, they meet in the middle
			float l = clamp((foot - d) / max(lng, 0.01), 0.0, 1.0), k = (an + l * 0.34) / 6.2832 * many + float(j) * 0.5 + seed;
			float off = (fract(k) - 0.5) * 2.0, w = (j == 0 ? 0.54 : 0.42) * pow(1.0 - l, 0.8), rim = (w - abs(off)) * d * 3.1416 / many;
			if (l < 1.0 && d < foot && rim > 0.0) {
				t = rim < 0.014 ? 0.05 : j == 1 ? 0.31 : 0.40 + 0.14 * step(0.25, off / max(w, 0.01)) * -1.0 + 0.45 * smoothstep(0.50, 1.0, l);
				t = max(t, 0.33 * step(0.014, rim));
			}
		}
		soft = 0.05;
	} else if (shape == 17) { // an eye on the land, drawn with ruler and compass: the lid opens, straight rays, a slit that narrows, and it shuts
		float open = smoothstep(0.0, 0.10, p) * smoothstep(1.0, 0.90, p), x2 = 1.0 - q.x * q.x;
		float lid = 0.96 * pow(max(x2, 0.0), 0.62) * open, y = abs(q.y), inside = lid - y;
		float k = an / 6.2832 * parts * 2.0, off = abs(fract(k) - 0.5) * 2.0, i = floor(k);
		float far = mod(i, 2.0) < 0.5 ? 0.80 : 0.62;
		float ray = d > 0.36 && d < far ? 0.012 - (1.0 - off) * 0.5 * 3.1416 / parts * d : -1.0;
		float ring1 = 0.014 - abs(d - 0.30), ring2 = 0.022 - abs(d - 0.86), ring3 = 0.008 - abs(d - 0.91);
		float slit = (0.030 + 0.20 * (1.0 - smoothstep(0.05, 0.9, p))) * sqrt(max(0.0, 1.0 - q.y * q.y / 0.062)) - abs(q.x);
		float line = max(max(ring1, ring2), max(ring3, ray));
		float edge = 0.020 - abs(inside - 0.018);
		e = max(edge, min(inside, max(line, slit)));
		t = slit > 0.0 && inside > 0.02 ? 1.0 : edge > 0.0 ? 0.95 : 0.72;
		if (inside > 0.0 && e < 0.0) { // within it the land is bathed
			e = 0.05;
			t = 0.38 + 0.25 * step(d, 0.30);
			rest = 0.10 + 0.20 * step(d, 0.30) + 0.16 * smoothstep(0.55, 0.86, d);
		}
	} else if (shape == 18) { // threads under the land: they run out from the middle, branch, and light runs along them
		vec2 m = q * r * 0.85;
		vec2 id = floor(m), f = fract(m);
		float d1 = 9.0, d2 = 9.0;
		for (int i = 0; i < 9; i++) {
			vec2 o = vec2(float(i % 3) - 1.0, float(i / 3) - 1.0);
			vec2 h = vec2(hash(dot(id + o, vec2(1.0, 7.3)) + seed), hash(dot(id + o, vec2(5.1, 1.7)) + seed * 3.0));
			float l = length(o + h + 0.25 * vec2(n - 0.5, fine - 0.5) - f);
			if (l < d1) { d2 = d1; d1 = l; } else if (l < d2) { d2 = l; }
		}
		float grow = 1.05 * (1.0 - pow(1.0 - min(1.0, p * 5.0), 2.0)), gone = smoothstep(0.70, 1.0, p);
		float thick = mix(0.085, 0.030, d) * (1.0 - gone) * smoothstep(grow, grow - 0.15, d + (n - 0.5) * 0.25);
		e = min(thick - (d2 - d1) * 0.5, 0.97 - d);
		float run = fract(p * 9.0 - d * 1.6 + 0.3 * n);
		t = 0.20 + 0.25 * step(0.02, e) + 0.75 * smoothstep(0.80, 1.0, run) * (1.0 - gone) + 0.6 * smoothstep(0.12, 0.0, abs(d - grow));
	} else if (shape == 19) { // the underside of a cap: gills, long and short, lit from the stem
		float open = 1.0 - pow(1.0 - min(1.0, p * 6.0), 3.0), gone = smoothstep(0.55, 1.0, p), R = 0.96 * open;
		float k = an / 6.2832 * parts * 2.0 + 0.10 * sin(d * 9.0 + seed * 9.0), off = abs(fract(k) - 0.5) * 2.0, i = floor(k);
		float from = mod(i, 2.0) < 0.5 ? 0.10 : 0.45 + 0.15 * hash(i + seed);
		e = d > from * R && d < R * (0.94 + 0.06 * hash(i)) ? (0.34 * (1.0 - gone) - off) * d * 1.2 / parts * 3.0 : -1.0;
		t = 0.90 - 0.72 * d / max(R, 0.01) - gone * 0.3;
		e = max(e, 0.07 * (1.0 - gone) - d);
		if (e < 0.0 && d < R * 0.95) { // dark between them
			e = 0.05;
			t = 0.10;
			rest = 0.45 * (1.0 - gone);
		}
	} else if (shape == 13) { // ice: plates with straight edges, shot out from the middle
		vec2 m = q * r * 0.95;
		vec2 id = floor(m), f = fract(m);
		float d1 = 9.0, d2 = 9.0, own = 0.0;
		for (int i = 0; i < 9; i++) {
			vec2 o = vec2(float(i % 3) - 1.0, float(i / 3) - 1.0);
			vec2 h = vec2(hash(dot(id + o, vec2(1.0, 7.3)) + seed), hash(dot(id + o, vec2(5.1, 1.7)) + seed * 3.0));
			float l = length(o + h - f);
			if (l < d1) { d2 = d1; d1 = l; own = h.x; } else if (l < d2) { d2 = l; }
		}
		float k = (an / 6.2832 + 0.5) * parts, far = mix(hash(floor(k) + seed), hash(mod(floor(k) + 1.0, parts) + seed), fract(k)) * 0.28 + 0.71;
		float grow = 1.0 - pow(1.0 - min(1.0, p * 7.0), 3.0), fade = smoothstep(0.75, 1.0, p);
		e = min(far * grow - d, 0.3) - fade * 0.5 * own - fade * 0.2;
		float line = smoothstep(0.045, 0.015, d2 - d1);
		t = mix(0.34 + 0.38 * own, 0.95, line);
		float rim = smoothstep(0.06, 0.0, far * grow - d);
		t = max(t, rim * 0.9);
		rest = max(mix(0.10 + 0.55 * pow(d / max(far, 0.1), 3.0) + 0.12 * own, 0.75, line), rim * 0.9); // one sees the ground through it
	} else if (shape == 14) { // roots that wind outwards, thick at the middle
		float grow = 1.0 - pow(1.0 - min(1.0, p * 4.5), 2.0) - smoothstep(0.72, 1.0, p);
		float best = -1.0;
		for (int j = 0; j < 2; j++) {
			float many = j == 0 ? parts : parts * 2.0, turn = an + (j == 0 ? 0.55 : -0.75) * d + 0.22 * sin(d * 9.0 + seed * 20.0 + float(j) * 2.0) * d;
			float k = turn / 6.2832 * many + seed * 5.0 + float(j) * 0.5, i = floor(k), off = (fract(k) - 0.5) * 6.2832 / many * d;
			float far = (0.70 + 0.30 * hash(i + seed * 8.0 + float(j) * 3.0)) * grow;
			float w = (j == 0 ? 0.060 : 0.026) * smoothstep(far, far * 0.25, d) + 0.010 * step(d, far);
			float e1 = d > far ? -1.0 : w - abs(off);
			if (j == 1 && d < 0.3) { e1 = -1.0; }
			if (e1 > best) { best = e1; t = 0.28 + e1 * 9.0 + 0.25 * step(off, 0.0) + (fine - 0.5) * 0.3; }
		}
		e = best;
	} else if (shape == 15) { // an eye that opens
		float open = smoothstep(0.0, 0.16, p) * smoothstep(1.0, 0.82, p), x = q.x / 0.92;
		float lid = 0.56 * (1.0 - x * x) * open, y = abs(q.y);
		float iris = length(q) - 0.33 * min(1.0, open * 1.3), rim2 = 0.055;
		e = min(lid + rim2 - y, 1.0 - abs(x));
		t = y > lid - 0.01 ? 0.30 : 0.12;
		rest = y > lid - 0.01 ? 1.0 : 0.45;
		if (iris < 0.0 && y < lid) {
			t = iris > -0.05 ? 0.35 : 0.62 + 0.25 * step(0.5, fract(an / 6.2832 * 18.0));
			rest = 1.0;
			if (length(q) < 0.11) { t = 0.0; }
			if (length(q - vec2(-0.10, -0.12)) < 0.055) { t = 1.0; }
		}
		float k = an / 6.2832 * 22.0, lash = 0.5 - abs(fract(k) - 0.5) * 2.0 - 3.0 * abs(y - lid - 0.15);
		if (e < 0.0 && lash > 0.0 && abs(x) < 0.85) { e = lash * 0.1; t = 0.7; }
	} else if (shape == 16) { // the sun's face: a ring, and long and short rays that stand off from it
		float grow = 1.0 - pow(1.0 - min(1.0, p * 3.5), 3.0), gone = smoothstep(0.55, 1.0, p);
		float k = an / 6.2832 * parts, i = floor(k), off = abs(fract(k) - 0.5) * 2.0, far = mix(0.52, mod(i, 2.0) < 0.5 ? 0.99 : 0.76, grow);
		float foot = mix(0.50, 0.95, gone), l = clamp((d - foot) / max(far - foot, 0.01), 0.0, 1.0);
		e = d > foot && d < far ? ((1.0 - l) * 0.72 - off) * 0.10 : -1.0;
		t = 0.95 - 0.45 * l - gone * 0.3;
		float ring = 0.030 * (1.0 - gone) - abs(d - 0.43 * grow);
		if (ring > e) { e = ring; t = 1.0; }
	} else { // 10: drops and tongues of something wet round his feet
		float k = 0.5 + 0.5 * sin(an * parts + seed * 20.0 + 1.6 * sin(an * 2.0 + now));
		float rise = smoothstep(0.0, 0.15, p) * smoothstep(1.0, 0.8, p);
		e = min(0.66 + 0.30 * k * rise - d, d - 0.50 - 0.1 * (1.0 - rise)) * rise;
		t = 0.35 + e * 3.0 + 0.3 * step(0.72, g(q * 0.5 + seed));
	}
	float w2 = max(fwidth(e) * 0.8, 0.0015);
	float cover = smoothstep(-w2, w2, e) * tint.a * smoothstep(1.0, 0.96, max(abs(q.x), abs(q.y)));
	if (cover < 0.01) {
		discard;
	}
	int which = int(kind.y + 0.5);
	t = clamp(t, 0.0, 1.0);
	vec3 c = pow(paint(which, t, soft) * tint.rgb, vec3(2.2));
	cover *= rest;
	bool quick = shape == 0 || shape == 1 || shape == 6 || shape == 7 || shape == 12 || (shape >= 16 && shape <= 19);
	ALBEDO = fogged(shine(c, which, t, quick ? 1.0 : 0.25), spot) * cover;
	ALPHA = shape == 8 ? 0.0 : cover; // light adds itself to the ground
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
