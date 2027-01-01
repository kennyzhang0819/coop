shader_type canvas_item;
// Ink that is being painted, left to right, and dries away again. `to` runs from 0 to 1 while it is painted, `dry` while it goes.
uniform float from_x = 0.0;
uniform float till_x = 1.0;
uniform float to = 1.0;
uniform float dry = 0.0;
varying vec2 at;

void vertex() {
	at = VERTEX;
}

float luck(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float soft(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(luck(i), luck(i + vec2(1.0, 0.0)), f.x), mix(luck(i + vec2(0.0, 1.0)), luck(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	float wide = till_x - from_x;
	float hair = soft(vec2(at.x * 0.004, at.y * 0.22)); // each bristle is a little ahead or behind
	float tip = from_x - 0.1 * wide + to * wide * 1.35 - hair * 0.22 * wide;
	float a = to >= 1.0 ? 1.0 : smoothstep(tip + 14.0, tip - 14.0, at.x);
	if (dry > 0.0) {
		float n = 0.6 * hair + 0.4 * soft(at * vec2(0.012, 0.05));
		a *= smoothstep(dry * 1.25 - 0.25, dry * 1.25, n);
	}
	COLOR.a *= a;
}
