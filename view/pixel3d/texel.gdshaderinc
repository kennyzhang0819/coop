// One texel for the whole world: `T` metres wide. The camera never turns, so what lies is drawn longer and what
// stands is drawn taller, by as much as looking down squeezes it, and every texel is a square on screen.
#include "../shaders3d/fog.gdshaderinc"
#define T (1.0 / 24.0)
uniform float pix_sin = 0.7071; // of the angle the camera looks down at
uniform float pix_cos = 0.7071;
uniform vec3 pix_sun = vec3(0.0, 1.0, 0.0); // toward it

float luck(vec2 q) {
	return fract(sin(dot(mod(q, 971.0), vec2(12.9898, 78.233))) * 43758.5453);
}

// The two texels a pixel of the screen lies on along each axis, and how much on the second.
void texels(vec2 u, vec2 wide, out vec2 first, out vec2 share) {
	vec2 b = floor(u + 0.5);
	first = b - 1.0;
	share = clamp((u - b) / clamp(wide, 0.001, 1.0) + 0.5, 0.0, 1.0);
}

float soft(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(luck(i), luck(i + vec2(1, 0)), f.x), mix(luck(i + vec2(0, 1)), luck(i + vec2(1, 1)), f.x), f.y);
}

// Shadows of clouds that drift over the land, in three tones.
float cloud(vec2 p, float t) {
	p = p * 0.055 + vec2(t * 0.02, t * 0.012);
	float v = soft(p) * 0.65 + soft(p * 2.3) * 0.25 + soft(p * 6.0) * 0.1;
	return 1.0 - 0.16 * (step(0.54, v) + step(0.60, v) + step(0.66, v));
}

// The order in which the texels of a square of four by four light up, for a tone between two.
float dither(vec2 q) {
	vec2 a = mod(q, 2.0), b = floor(mod(q, 4.0) / 2.0);
	return (4.0 * mod(a.x * 2.0 + a.y * 3.0, 4.0) + mod(b.x * 2.0 + b.y * 3.0, 4.0) + 0.5) / 16.0;
}

// Light in few tones: at most `n` steps.
float steps(float v, float n) {
	return floor(v * n + 0.5) / n;
}
