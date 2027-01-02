shader_type spatial;
render_mode cull_disabled, depth_draw_always, specular_disabled, ambient_light_disabled;
#include "painted_light.gdshaderinc"
// The Marshal's Standard. COLOR: its paint, for pole and arm; on the cloth red is 0 at the left and 1 at the right, green 0 above and 1 below.
// UV.x is 1 on the cloth.

uniform float now = 0.0;
uniform float open = 1.0; // how far the cloth has come down
uniform float hides = 0.0; // somebody stands behind the cloth: one sees him through it
uniform float warm = 0.0; // the beat
uniform vec3 owner : source_color = vec3(0.88, 0.66, 0.18);

varying vec3 own;
varying float cloth;

void vertex() {
	own = COLOR.rgb;
	cloth = UV.x;
	if (cloth > 0.5) {
		float down = own.g, x = own.r - 0.5;
		float w = now * 2.3 - down * 3.4 + x * 1.6, far = smoothstep(0.0, 1.0, down);
		VERTEX.y += down * 2.7 * (1.0 - open);
		VERTEX.z += (0.20 * sin(w) + 0.10 * sin(w * 1.9 + x * 5.0)) * (0.25 + far) + 0.35 * far;
		VERTEX.x += 0.13 * sin(w * 0.8 + 1.0) * far;
		NORMAL = normalize(vec3(0.55 * cos(w * 1.0 + x * 7.0) * (0.4 + far), 0.30, 1.0));
	}
}

void fragment() {
	vec3 c = own;
	float solid = 1.0;
	if (cloth > 0.5) {
		vec2 q = vec2((own.r - 0.5) * 1.9, own.g * 2.7); // metres on the cloth
		float tail = 2.7 - 0.62 * (1.0 - abs(q.x) / 0.95); // cut like a swallow's tail
		float edge = min(0.95 - abs(q.x), tail - q.y);
		if (edge < 0.0) {
			discard;
		}
		vec3 gold = vec3(0.98, 0.72, 0.24), pale = vec3(1.0, 0.95, 0.80), deep = owner * owner * 0.55;
		c = mix(owner, deep, 0.35 * smoothstep(1.0, 2.6, q.y));
		c = mix(c, deep, step(edge, 0.27));
		c = mix(c, gold, step(edge, 0.20));
		c = mix(c, deep, step(edge, 0.05));
		vec2 s = q - vec2(0.0, 1.05); // the sun at the end of the road
		float d = length(s), an = atan(s.y, s.x), ray = step(0.45, fract(an / 6.2832 * 12.0 + 0.5));
		if (s.y < 0.06) {
			c = mix(c, pale, max(step(d, 0.32), step(0.39, d) * step(d, 0.60) * ray));
		}
		float road = step(abs(s.x), 0.10 + (s.y - 0.13) * 0.42) * step(0.13, s.y) * step(s.y, 0.86);
		c = mix(c, pale, road);
		c = mix(c, deep, road * step(abs(s.x), 0.035 + s.y * 0.03) * step(0.45, fract(s.y * 3.6)));
		solid = mix(1.0, max(0.28, 0.75 * max(step(edge, 0.20), step(0.8, c.b))), hides);
		c *= FRONT_FACING ? 1.0 : 0.8;
		if (!FRONT_FACING) {
			NORMAL = -NORMAL;
		}
	}
	painted_unit(c * c, 1.0, 0.0, ALBEDO, EMISSION);
	ALPHA = solid;
	EMISSION += c * c * (0.10 + 0.45 * warm);
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
