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

// Light in few tones: at most `n` steps.
float steps(float v, float n) {
	return floor(v * n + 0.5) / n;
}
