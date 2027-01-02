shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
#include "spell_tones.gdshaderinc"
// A stroke of the brush from one place to another: dark edge, body, light core, round ends.
// columns: way to the end, (half width at the start, at the end, seconds it takes to be drawn), (kind: 0 plain, 1 rough, 2 a stream, 3 a piece of a longer one, whose ends are not rounded; how deep the core, 0), start
// custom: born, life, paint, seed. color: what it is multiplied with, and how much covers

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;

varying flat vec4 tint;
varying flat vec4 kind; // kind, paint, seed, core
varying flat vec4 size; // half widths, metres long, share that is drawn
varying float p;
varying vec2 at; // metres along, metres beside

void vertex() {
	float age = now - INSTANCE_CUSTOM.x, life = max(INSTANCE_CUSTOM.y, 0.001);
	p = age / life;
	tint = COLOR;
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 way = MODEL_MATRIX[0].xyz, s = MODEL_MATRIX[1].xyz, more = MODEL_MATRIX[2].xyz, a = MODEL_MATRIX[3].xyz;
		vec3 va = (VIEW_MATRIX * vec4(a, 1.0)).xyz, vb = (VIEW_MATRIX * vec4(a + way, 1.0)).xyz;
		vec3 d = vb - va;
		float len = max(length(d), 0.001), w = max(s.x, s.y) * (SHINES[int(INSTANCE_CUSTOM.z + 0.5)] > 0.5 && more.x < 0.5 ? 2.2 : 1.1);
		vec3 dir = d / len, side = normalize(cross(d, -(va + vb) * 0.5) + vec3(0.00001));
		at = vec2(VERTEX.x * (len + 2.0 * w) + len * 0.5, VERTEX.y * 2.0 * w);
		vec3 v = va + dir * at.x + side * at.y;
		VERTEX = v * (1.0 - 0.4 / length(v));
		size = vec4(s.xy, len, s.z > 0.0 ? clamp(age / s.z, 0.0, 1.0) : 1.0);
		kind = vec4(more.x, INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, more.y);
	}
}

void fragment() {
	int k = int(kind.x + 0.5);
	float len = size.z, x = clamp(at.x, 0.0, len * size.w);
	float s = x / len;
	float w = mix(size.x, size.y, s);
	float off = k == 3 ? abs(at.y) + 9.0 * max(0.0, abs(at.x - x) - w * 0.55) : length(vec2(at.x - x, at.y));
	float n = texture(grain, vec2(at.x * 0.13 - (k == 2 ? now * 1.7 : 0.0) + kind.z, at.y * 0.3 + kind.z * 5.0)).r;
	float gone = smoothstep(0.35, 1.0, p);
	if (k == 1) {
		w *= 0.62 + 0.9 * n;
		gone = smoothstep(0.2, 1.0, p + (n - 0.5) * 0.5);
	} else if (k == 2) {
		w *= 0.55 + 1.0 * n;
	}
	w *= 1.0 - gone;
	float e = (w - off) / max(max(size.x, size.y), 0.001);
	float aa = max(fwidth(e), 0.01);
	float cover = smoothstep(0.0, aa * 1.5, e) * tint.a;
	int which = int(kind.y + 0.5);
	float halo = k == 0 && SHINES[which] > 0.5 ? pow(clamp(1.0 + e * 0.85, 0.0, 1.0), 2.5) * 0.45 * (1.0 - gone) * tint.a : 0.0;
	if (max(cover, halo) < 0.01) {
		discard;
	}
	float t = 0.10 + clamp((w - off) / max(w, 0.001), 0.0, 1.0) * (0.85 + 0.35 * kind.w) - gone * 0.10;
	if (k == 2) {
		t = 0.2 + e * 0.5 + (at.y < 0.0 ? 0.0 : 0.28) + (n - 0.5) * 0.7;
	}
	t = clamp(t, 0.0, 1.0);
	vec3 c = shine(pow(paint(which, t, 0.05) * tint.rgb, vec3(2.2)), which, t, 1.0);
	ALBEDO = c * cover + pow(PAINT[which * 4 + 1] * tint.rgb, vec3(2.2)) * halo * (1.0 - cover);
	ALPHA = cover;
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
