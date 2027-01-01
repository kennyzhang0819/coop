shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "fx_land.gdshaderinc"
#include "spell_tones.gdshaderinc"
#include "fog.gdshaderinc"
// Painted things that lie on the land and are gone soon: waves, rays, cracks, burnt earth, petals, cuts.
// columns: (radius at first, at last, turn), (how many parts, 1 if level, how much it grows late), (speed of turning, 0, 0), middle
// custom: born, life, shape + 16 x paint, seed. color: what it is multiplied with, and how much covers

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
		kind = vec4(float(code % 16), float(code / 16), INSTANCE_CUSTOM.w, r);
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
	float e = -1.0, t = 0.5, soft = 0.035; // how far inside, and how light
	if (shape == 0) { // a wave: hard before, ragged strokes behind
		float body_ = g(vec2(an * 0.55 + seed * 5.0, seed)), stroke = g(vec2(an * 4.5 + d * 1.5 + seed * 5.0, 0.3 + seed + d * 0.25)); // thick and thin, and torn
		float thick = smoothstep(0.30, 0.62, body_ + 0.10 * sin(an * 2.0 + seed * 30.0));
		float wide = min(0.42, 1.35 / r) * (0.25 + 0.75 * thick) * (1.0 - p * 0.75);
		float back = (0.985 - 0.02 * (1.0 - thick) - d) / max(wide, 0.001); // 0 at the front, 1 where it ends
		float tail = 0.15 + 2.6 * max(0.0, stroke - 0.36);
		e = min(back * 2.0, (tail - back) * 0.8) * wide;
		t = 0.98 - back * 0.48 - p * 0.30 + (fine - 0.5) * 0.25;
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
	} else if (shape == 8) { // light on the ground, in three steps
		float s = (1.0 - d + (n - 0.5) * 0.14) * (1.0 - p * p);
		e = s * 0.5 - 0.02;
		t = s * 0.85;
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
	} else if (shape == 12) { // a ring of fire: tongues that lean the way they run, joined at the foot
		float k = an / 6.2832 * parts + (d - 0.6) * 1.1, off = abs(fract(k) - 0.5) * 2.0;
		float tall = (0.55 + 0.45 * hash(floor(k) + floor(now * 9.0) * 0.37)) * 0.30;
		float foot = 0.64;
		float top = foot + 0.05 + tall * pow(1.0 - off, 1.3);
		e = min(top - d, (d - foot + 0.06) * 1.2);
		t = 0.95 - (d - foot + 0.03) * 3.4 - off * 0.2;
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
	ALBEDO = fogged(pow(paint(int(kind.y + 0.5), clamp(t, 0.0, 1.0), soft) * tint.rgb, vec3(2.2)), spot);
	ALPHA = cover;
}
