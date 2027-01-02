shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "painted_mist.gdshaderinc"

// a fire as a painter has it: flat tongues in three tones, that lick, part and fall back. A card that turns to the camera
varying vec2 at;
varying float own;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	at = o.xz;
	own = fract(o.x * 0.37 + o.z * 0.73) * 20.0;
	float s = length(MODEL_MATRIX[0].xyz);
	vec3 side = INV_VIEW_MATRIX[0].xyz;
	vec3 up = normalize(mix(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[1].xyz, 0.5));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o + (side * VERTEX.x + up * (VERTEX.y + 0.5)) * s, 1.0);
}

// how far inside one tongue: x from its middle, h from its foot
float tongue(vec2 p, float x0, float tall, float wide, float t) {
	float h = p.y / (tall * (0.86 + 0.14 * sin(t * 1.7 + x0 * 9.0)));
	float bend = sin(h * 3.6 - t * 1.25 + x0 * 7.0) * 0.16 * h;
	float w = wide * sqrt(max(h + 0.10, 0.0)) * (1.0 - h) * 1.9;
	return w - abs(p.x - x0 * (1.0 - 0.3 * h) - bend);
}

void fragment() {
	float t = TIME * 3.4 + own;
	vec2 p = vec2((UV.x - 0.5) * 1.1, 1.0 - UV.y);
	float d = max(tongue(p, 0.0, 0.98, 0.26, t), max(tongue(p, -0.20, 0.62, 0.17, t + 2.1), tongue(p, 0.21, 0.70, 0.17, t + 4.4)));
	float lick = fract(t * 0.16);
	vec2 q = p - vec2(0.10 * sin(t * 0.8), 0.62 + lick * 0.36); // a flake that comes off
	d = lick > 0.15 ? max(d, 0.055 * (1.0 - lick) - length(q * vec2(1.0, 0.55))) : d;
	if (d < 0.0) {
		discard;
	}
	vec3 c = vec3(0.86, 0.20, 0.06);
	c = mix(c, vec3(1.0, 0.46, 0.07), smoothstep(0.030, 0.042, d));
	c = mix(c, vec3(1.0, 0.80, 0.30), smoothstep(0.095, 0.108, d + 0.05 * (0.5 - p.y)));
	ALBEDO = fogged(c * 1.1, at);
	ALBEDO = vivid(ALBEDO);
}
