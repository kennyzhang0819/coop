shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "sprite.gdshaderinc"
// Under each: the dark where it touches the ground, and its owner's ring. In two passes of batch.gd, so that in a crowd
// the dark does not add up and no ring runs through the ground of another: RINGS 0 the dark within, 1 what is round it.
#define RINGS 0

uniform sampler2D heights : filter_linear, repeat_disable;
uniform vec2 splat_from;
uniform vec2 splat_size;
uniform float ring = 1.0;
uniform float strong = 0.0; // rings twice as wide, and their ground tinted
varying vec2 p;
varying flat vec3 mid; // middle, radius
varying flat vec4 team;
varying flat float house;
varying flat float fly;
varying flat float hushed;

void vertex() {
	float r = MODEL_MATRIX[2].x;
	hushed = step(r, -0.01); // who is selected has another ring
	r = abs(r);
	fly = step(150.0, r);
	r -= fly * 200.0;
	r -= step(15.0, r) * step(r, 45.0) * 20.0;
	house = step(50.0, r); // buildings stand on a square, with their owner's colour at its corners
	r -= house * 100.0;
	mid = vec3(MODEL_MATRIX[3].x, MODEL_MATRIX[3].z - INSTANCE_CUSTOM.w, r);
	team = vec4(pow(COLOR.rgb, vec3(2.2)), COLOR.a);
	p = mid.xy + (VERTEX.xy * 2.0 - 1.0) * (max(r, 0.0) * 1.25 + (r > 0.0 ? 0.3 : 0.0));
	vec4 v = VIEW_MATRIX * vec4(p.x, textureLod(heights, (p - splat_from) / splat_size, 0.0).r + 0.04, p.y, 1.0);
	VERTEX = v.xyz;
	POSITION = PROJECTION_MATRIX * v;
	vec4 near = PROJECTION_MATRIX * (v + vec4(0.0, 0.0, 0.12, 0.0));
	POSITION.z = near.z / near.w * POSITION.w;
}

void fragment() {
	vec2 size = vec2(T, T / pix_sin);
	vec2 q = (floor(p / size) + 0.5) * size - mid.xy;
	float d = length(q), r = mid.z;
	vec2 a = abs(q);
	if (house > 0.5) {
		d = max(a.x, a.y);
		r *= 0.96;
	}
	float shade = d < r * 0.72 ? 0.5 : (d < r * 1.02 ? 0.3 : 0.0);
	if (fly > 0.5) { // a flyer only its shadow, with a spot of colour in the middle
		shade = d < r * 0.8 ? 0.62 : 0.0;
	}
	vec3 c = vec3(0.015, 0.01, 0.03);
	float on = step(abs(d - r - 0.05 - strong * T * 0.7), T * (0.8 + strong * 0.8)) * ring;
	if (strong > 0.5 && fly < 0.5 && house < 0.5 && d < r) {
		c = mix(c, team.rgb * 0.55, 0.75);
		shade = 0.55;
	}
	if (fly > 0.5) {
		on = step(abs(d - r * 0.3), T * 0.8) * ring;
	}
	if (house > 0.5) {
		on = step(abs(d - r - 0.05), T * 1.3) * step(r * 0.72, min(a.x, a.y)) * ring;
	}
	on *= 1.0 - hushed;
	ALBEDO = mix(c, team.rgb * 1.15, on);
	ALPHA = max(shade, on * 0.9) * team.a * fog_at(p).r;
	if (on > 0.5 && !open_at(SCREEN_UV)) { // quiet in a crowd
		ALBEDO *= 0.45;
		ALPHA *= 0.6;
	}
	bool within = fly < 0.5 && d < r;
	if (ALPHA < 0.01 || within == (RINGS == 1)) {
		discard;
	}
}
