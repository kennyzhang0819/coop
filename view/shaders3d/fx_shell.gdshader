shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_back, shadows_disabled;
#include "colour.gdshaderinc"
// Skins of light round a body: shields, domes, bubbles.
// The transform is one. custom: seconds old, kind, seed, share of it left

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

void fragment() {
	int shape = int(kind.y + 0.5);
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float rim = pow(edge, 2.6);
	vec2 q = vec2(atan(way.z, way.x) / 6.2832, way.y);
	vec3 c = tint.rgb;
	float a = 0.0, add = 0.0;
	if (shape == 0) { // a shield that holds: cells of light
		vec2 h = vec2(q.x * 14.0, q.y * 6.0);
		h.x += step(1.0, mod(h.y, 2.0)) * 0.5;
		vec2 f = abs(fract(h) - 0.5);
		float net = smoothstep(0.42, 0.48, max(f.x, f.y));
		float glint = smoothstep(0.12, 0.0, abs(fract(way.y * 0.4 + way.x * 0.3 - now * 0.35) - 0.5));
		add = (rim * 0.7 + net * 0.1 + 0.02 + glint * 0.1) * tint.a;
		a = add * 0.25;
	} else if (shape == 1) { // struck: it flares and goes
		float k = 1.0 - kind.x;
		add = (rim * 1.2 + 0.12) * k * k * tint.a;
		a = add * 0.2;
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
