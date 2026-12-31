shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "texel.gdshaderinc"
// What the player alone sees on the ground: rings, lines, discs, squares, darts, in the ground's own texels.
// columns: numbers of the shape, more of them, half the size of the square it is on, its middle. custom: kind, width

uniform sampler2D heights : filter_linear, repeat_disable;
uniform vec2 splat_from;
uniform vec2 splat_size;
varying vec2 at;
varying flat vec3 a;
varying flat vec3 b;
varying flat vec2 mid;
varying flat vec2 kind;
varying flat vec4 tint;

void vertex() {
	a = MODEL_MATRIX[0].xyz;
	b = MODEL_MATRIX[1].xyz;
	mid = MODEL_MATRIX[3].xz;
	kind = INSTANCE_CUSTOM.xy;
	tint = COLOR;
	at = mid + VERTEX.xz * 2.0 * MODEL_MATRIX[2].xy;
	vec3 v = (VIEW_MATRIX * vec4(at.x, textureLod(heights, (at - splat_from) / splat_size, 0.0).r + 0.05, at.y, 1.0)).xyz;
	VERTEX = v;
	POSITION = PROJECTION_MATRIX * vec4(v, 1.0);
	vec4 near = PROJECTION_MATRIX * vec4(v + vec3(0.0, 0.0, 0.2), 1.0);
	POSITION.z = near.z / near.w * POSITION.w;
}

void fragment() {
	vec2 size = vec2(T, T / pix_sin);
	vec2 q = floor(at / size), p = (q + 0.5) * size, o = p - mid;
	int k = int(kind.x + 0.5);
	float d = 1.0; // from the line, below 0 in it
	bool full = false;
	if (k == 0) {
		d = abs(length(o) - a.x) - kind.y * 0.5;
	} else if (k == 1) {
		full = a.x < 0.0 ? max(abs(o.x), abs(o.y)) < 0.46 : length(o) < a.x;
	} else if (k == 2) {
		vec2 s = vec2(a.z, b.x) - a.xy, r = p - a.xy;
		d = length(r - s * clamp(dot(r, s) / max(dot(s, s), 0.0001), 0.0, 1.0)) - kind.y * 0.55;
	} else if (k == 3) {
		vec2 e = abs(o) - a.xy;
		d = abs(max(e.x, e.y)) - kind.y * 0.6;
		if (min(e.x + a.x * 0.45, e.y + a.y * 0.45) < 0.0) {
			d = 1.0; // only its corners
		}
	} else {
		vec2 u = a.xy, v = vec2(a.z, b.x), w = b.yz;
		float s1 = (v.x - u.x) * (p.y - u.y) - (v.y - u.y) * (p.x - u.x);
		float s2 = (w.x - v.x) * (p.y - v.y) - (w.y - v.y) * (p.x - v.x);
		float s3 = (u.x - w.x) * (p.y - w.y) - (u.y - w.y) * (p.x - w.x);
		full = (s1 > 0.0) == (s2 > 0.0) && (s2 > 0.0) == (s3 > 0.0);
	}
	vec3 c = pow(tint.rgb, vec3(2.2));
	if (full) {
		ALBEDO = c;
		ALPHA = k == 1 && a.x > 0.0 && mod(q.x + q.y, 2.0) > 0.5 ? tint.a * 1.6 : tint.a;
	} else if (k != 1 && k != 4 && d < 0.0) {
		ALBEDO = c;
		ALPHA = min(1.0, tint.a * 1.1);
	} else if (k != 1 && k != 4 && d < T * 1.05) {
		ALBEDO = vec3(0.0);
		ALPHA = tint.a * 0.5;
	} else {
		discard;
	}
}
