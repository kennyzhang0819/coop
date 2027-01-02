shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_back, shadows_disabled;
#include "colour.gdshaderinc"
// Skins of light round a body: a shield is hardly there until it is struck, and then where it is struck.
// The transform is one. custom: seconds old, kind, seed (kind 6: from where the blow came, in turns), share of it left

uniform float now = 0.0;
uniform sampler2D grain : filter_linear, repeat_enable;
varying flat vec4 tint;
varying flat vec4 kind;
varying vec3 way;

void vertex() {
	tint = COLOR;
	kind = INSTANCE_CUSTOM;
	way = VERTEX;
}

// how near the edge of its cell: 0 in the middle, 1 on the edge
vec2 cells(vec2 q) {
	const vec2 s = vec2(1.0, 1.7320508);
	vec4 c = floor(vec4(q, q - vec2(0.5, 1.0)) / s.xyxy) + 0.5;
	vec4 h = vec4(q - c.xy * s, q - (c.zw + 0.5) * s);
	bool one = dot(h.xy, h.xy) < dot(h.zw, h.zw);
	vec2 p = abs(one ? h.xy : h.zw);
	vec2 id = one ? c.xy : c.zw + 0.5;
	return vec2(max(p.x, dot(p, vec2(0.5, 0.8660254))) * 2.0, fract(sin(dot(id, vec2(41.3, 289.1))) * 4375.5));
}

void fragment() {
	int shape = int(kind.y + 0.5);
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = pow(edge, 2.6);
	vec2 q = vec2(atan(way.z, way.x) / 6.2832, way.y);
	vec3 c = tint.rgb;
	float a = 0.0, add = 0.0;
	vec3 n3 = normalize(way);
	vec2 top = n3.xz / (1.15 + n3.y); // seen from above, so no pole shows
	if (shape == 0) {
		vec2 h = cells(top * 7.0);
		float cloud = texture(grain, top * 0.5 + vec2(now * 0.03, -now * 0.05)).r;
		float woken = smoothstep(0.52, 0.72, cloud);
		add = (pow(edge, 3.5) * (0.12 + 0.35 * woken) + smoothstep(0.86, 0.98, h.x) * (0.05 + 0.32 * woken) + woken * 0.05 * h.y) * tint.a;
		a = add * 0.3;
	} else if (shape == 1) {
		discard;
	} else if (shape == 6) { // the blow runs over it from where it fell
		float k = clamp(kind.x, 0.0, 1.0);
		float t = kind.z * 6.2832;
		float far = acos(clamp(dot(n3, normalize(vec3(cos(t), 0.55, sin(t)))), -1.0, 1.0));
		vec2 h = cells(top * 7.0);
		float front = 0.15 + 1.5 * (1.0 - (1.0 - k) * (1.0 - k));
		float ring = exp(-pow((far - front) / 0.16, 2.0));
		float behind = smoothstep(front, front - 0.7, far) * exp(-far * 1.6);
		float q2 = (1.0 - k) * (1.0 - k);
		add = (ring * (0.35 + 0.65 * smoothstep(0.7, 0.98, h.x)) * exp(-far * 0.8) * 1.5 + behind * (0.25 + 0.6 * h.y + smoothstep(0.8, 0.98, h.x)) * 0.9) * q2 * tint.a;
		c = mix(c, vec3(1.0), clamp(behind * q2 * 0.8, 0.0, 0.7));
		a = add * 0.25;
	} else if (shape == 2) { // lifted
		float w = texture(grain, q * vec2(3.0, 0.8) + vec2(now * 0.2, -now * 0.5)).r;
		add = (rim * 0.8 + smoothstep(0.55, 0.7, w) * 0.4 + 0.08) * tint.a;
		a = add * 0.3;
	} else if (shape == 3) { // a dome over an area
		float line = smoothstep(0.93, 0.98, abs(cos(q.x * 6.2832 * 6.0 + way.y * 2.0)));
		add = (rim * 0.55 + line * 0.13 * (1.0 - way.y) + 0.02) * tint.a * smoothstep(-0.05, 0.1, way.y);
		a = add * 0.25;
	} else if (shape == 4) { // out of time
		float n = texture(grain, q * vec2(4.0, 1.4)).r;
		add = (rim * 0.7 + 0.22 + smoothstep(0.6, 0.63, n) * 0.25) * tint.a;
		a = 0.35 * tint.a;
	} else if (shape == 5) { // a ball of power
		float n = texture(grain, q * vec2(3.0, 0.9) + vec2(now * 0.6, now * 0.35)).r;
		c = mix(c, vec3(1.0), smoothstep(0.5, 0.72, n + (1.0 - edge) * 0.25));
		a = 0.85 * tint.a;
		add = a;
	}
	ALBEDO = pow(max(c, vec3(0.0)), vec3(2.2)) * add; // colours are written as seen
	ALPHA = clamp(a, 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
