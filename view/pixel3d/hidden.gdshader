shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, depth_draw_never, depth_test_inverted, shadows_disabled;
stencil_mode read, compare_not_equal, 4;
// Small ones behind land: their outline shows through it; behind a building or a landmark every other texel of them too. Never
// through another unit, whose stencil is 4.
#include "sprite.gdshaderinc"

uniform float sway = 0.0;
uniform float line = 1.0; // outlines in the owner's colour

varying flat vec4 box; // in the atlas
varying flat vec3 foot;
varying flat vec4 more; // under the foot, mirrored, state, in the air
varying flat vec4 team;
varying flat float lean;
varying flat float mid; // texels from the left edge to the foot
varying flat float shade;
// 1: not in their owner's colour, but a dim shape, as a shadow on whatever hides them.
#define QUIET 0
varying flat float giant; // behind a building or a landmark
varying vec2 u; // texels from the top left

void vertex() {
	vec2 s = MODEL_MATRIX[0].xy;
	float flip = MODEL_MATRIX[0].z, below = MODEL_MATRIX[1].y, air = MODEL_MATRIX[1].z;
	foot = MODEL_MATRIX[3].xyz;
	float row = round(VERTEX.y * ROWS); // 0 the lowest texel, 1 the foot, 4 the top
	float h = row < 0.5 ? -max(below, 0.0) * (1.0 - row) : (row < 1.5 ? max(-below, 0.0) : mix(max(-below, 0.0), s.y - below, (row - 1.0) / (ROWS - 1.0)));
	float x = MODEL_MATRIX[1].x + VERTEX.x * s.x;
	u = vec2(VERTEX.x * s.x, s.y - below - (row < 0.5 && below <= 0.0 ? -below : h));
	lean = MODEL_MATRIX[2].y;
	mid = -MODEL_MATRIX[1].x;
	if (abs(lean) > 0.01) { // room to lie down
		float far = s.x + s.y;
		x = (VERTEX.x * 2.0 - 1.0) * far;
		h = (VERTEX.y * 1.25 - 0.25) * far;
		u = vec2(x + mid, s.y - below - h);
	}
	vec3 w = foot + vec3(x * flip * T, 0.03, 0.0);
	if (h < 0.0 && air <= 0.0) {
		w.z -= h * T / pix_sin; // what is under the foot lies on the ground
	} else {
		w.y += h * T / pix_cos;
	}
	w.y += air;
	if (sway > 0.0) {
		w.x += round(sin(TIME * 1.4 + foot.x * 0.8 + foot.z * 0.5) * sway * MODEL_MATRIX[2].x * h * h * 0.0006) * T;
	}
	box = vec4(INSTANCE_CUSTOM.xy, s);
	more = vec4(below, flip, INSTANCE_CUSTOM.z, air);
	team = vec4(pow(COLOR.rgb, vec3(2.2)), COLOR.a);
	shade = cloud(foot.xz, TIME);
	// drawn flat to the screen, so that nothing leans at the sides; as deep in the picture as if it stood upright
	float small = MODEL_MATRIX[2].x;
	giant = step(15.0, abs(small)) * step(abs(small), 45.0);
	small = giant > 0.5 ? abs(small) - 20.0 : small;
	if (small < 0.1 || small > 1.05 || COLOR.a < 0.9) {
		w = vec3(0.0, -99.0, 0.0);
		foot = w;
	}
	vec4 v = VIEW_MATRIX * vec4(w.x, foot.y + 0.03 + air, foot.z, 1.0);
	v.y += h * T;
	VERTEX = v.xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
	POSITION = PROJECTION_MATRIX * v;
	vec4 near = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(w, 1.0) + vec4(0.0, 0.0, MODEL_MATRIX[2].z, 0.0));
	POSITION.z = near.z / near.w * POSITION.w;
}

void fragment() {
	vec2 q = floor(u);
	if (q.x < 0.0 || q.y < 0.0 || q.x >= box.z || q.y >= box.w) {
		discard;
	}
	vec4 c = color_at(ivec2(box.xy + q));
	bool edge = c.a > 0.3 && c.a < 0.75;
	if (QUIET == 1 && c.a > 0.25) {
		ALBEDO = vec3(0.006, 0.006, 0.014);
		ALPHA = (edge ? 0.55 : 0.38) * step(0.01, team.a) * fog_at(foot.xz).r;
	} else {
	if (c.a < 0.25 || !edge && (giant < 0.5 || mod(q.x + q.y, 2.0) > 0.5)) {
		discard;
	}
	float dyed = glow_at(ivec2(box.xy + q));
	if (dyed > 0.3 && dyed < 0.5) {
		c.rgb = team.rgb * (0.12 + c.r * 1.2);
	}
	ALBEDO = edge ? team.rgb * 1.2 + 0.05 : c.rgb * 0.8;
	ALPHA = 0.9 * step(0.01, team.a) * fog_at(foot.xz).r;
	}
}
