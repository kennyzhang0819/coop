shader_type spatial;
render_mode skip_vertex_transform, specular_disabled, cull_disabled, alpha_to_coverage;
#include "sprite.gdshaderinc"

uniform float sway = 0.0;
uniform float line = 1.0; // outlines in the owner's colour
// What of a sprite this draws, set by batch.gd: 0 all of it, 1 its body, 2 the owner's line round it, 3 a line of ink in its place, 4 its body in white.
// Whom: 0 everybody, 1 units, 2 what else is in the batch: buildings, ore, who has fallen.
#define PART 0
#define WHOM 0
// 1: the line is ink.
#define INK 0

varying flat vec4 box; // in the atlas
varying flat vec3 foot;
varying flat vec4 more; // under the foot, mirrored, state, in the air
varying flat vec4 team;
varying flat float lean;
varying flat float mid; // texels from the left edge to the foot
varying flat float shade;
varying flat float clear; // metres further out of the shade: big props would lie in their neighbours'
varying vec2 by; // texels from the top left
varying flat vec4 grid; // the same by the pixels of the screen: where texel 0 begins, pixels a texel

void vertex() {
	vec2 s = MODEL_MATRIX[0].xy;
	float flip = MODEL_MATRIX[0].z, below = MODEL_MATRIX[1].y, air = MODEL_MATRIX[1].z;
	foot = MODEL_MATRIX[3].xyz;
	float row = round(VERTEX.y * ROWS); // 0 the lowest texel, 1 the foot, 4 the top
	float h = row < 0.5 ? -max(below, 0.0) * (1.0 - row) : (row < 1.5 ? max(-below, 0.0) : mix(max(-below, 0.0), s.y - below, (row - 1.0) / (ROWS - 1.0)));
	float x = MODEL_MATRIX[1].x + VERTEX.x * s.x;
	by = vec2(VERTEX.x * s.x, s.y - below - (row < 0.5 && below <= 0.0 ? -below : h));
	lean = MODEL_MATRIX[2].y;
	float kind = abs(MODEL_MATRIX[2].x);
	bool unit = kind > 0.01 && (kind < 50.0 || kind > 150.0);
	if (WHOM == 1 && !unit || WHOM == 2 && unit) {
		foot.y = -999.0;
	}
	mid = -MODEL_MATRIX[1].x;
	if (abs(lean) > 0.01) { // room to lie down
		float far = s.x + s.y;
		x = (VERTEX.x * 2.0 - 1.0) * far;
		h = (VERTEX.y * 1.25 - 0.25) * far;
		by = vec2(x + mid, s.y - below - h);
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
	clear = INSTANCE_CUSTOM.w < 0.001 && s.y > 40.0 ? 3.0 : 0.0;
	team = vec4(pow(COLOR.rgb, vec3(2.2)), COLOR.a);
	shade = cloud(foot.xz, TIME);
	// drawn flat to the screen, so that nothing leans at the sides; as deep in the picture as if it stood upright
	vec4 v = VIEW_MATRIX * vec4(w.x, foot.y + 0.03 + air, foot.z, 1.0);
	v.y += h * T;
	VERTEX = v.xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
	POSITION = PROJECTION_MATRIX * v;
	vec4 v0 = VIEW_MATRIX * vec4(foot.x, foot.y + 0.03 + air, foot.z, 1.0);
	v0.xy += vec2(MODEL_MATRIX[1].x * flip, s.y - below) * T;
	vec4 p0 = PROJECTION_MATRIX * v0, p1 = PROJECTION_MATRIX * (v0 + vec4(flip * T, -T, 0.0, 0.0));
	vec2 a0 = p0.xy / p0.w, a1 = p1.xy / p1.w;
	float way = PROJECTION_MATRIX[1][1] > 0.0 ? -1.0 : 1.0;
	grid = vec4((a0 * vec2(0.5, 0.5 * way) + 0.5) * VIEWPORT_SIZE, (a1 - a0) * vec2(0.5, 0.5 * way) * VIEWPORT_SIZE);
	vec4 near = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(w, 1.0) + vec4(0.0, 0.0, MODEL_MATRIX[2].z, 0.0));
	POSITION.z = near.z / near.w * POSITION.w;
}

void fragment() {
	// between the triangles `by` is a little off at the rim of a pixel, which made holes and dots there; what sways needs it
	vec2 u = sway > 0.0 ? by : (FRAGCOORD.xy - grid.xy) / grid.zw;
	vec2 first, share;
	texels(u, sway > 0.0 ? fwidth(by) : 1.0 / abs(grid.zw), first, share);
	vec4 sum = vec4(0.0);
	vec3 bump = vec3(0.0);
	float edge = 0.0;
	for (int i = 0; i < 4; i++) {
		vec2 o = vec2(float(i & 1), float(i >> 1));
		float w = mix(1.0 - share.x, share.x, o.x) * mix(1.0 - share.y, share.y, o.y);
		vec2 q = first + o;
		if (abs(lean) > 0.01) { // the drawing turned, not its texels
			vec2 d = q + 0.5 - vec2(mid, box.w - more.x);
			q = floor(vec2(cos(lean) * d.x + sin(lean) * d.y, cos(lean) * d.y - sin(lean) * d.x) + vec2(mid, box.w - more.x));
		}
		if (w < 0.01 || q.x < 0.0 || q.y < 0.0 || q.x >= box.z || q.y >= box.w) {
			continue;
		}
		vec4 c = color_at(ivec2(box.xy + q));
		if (c.a < 0.25) {
			continue;
		}
		if (more.z < 0.0) {
			bool rises = more.z < -1.5;
			float upto = rises ? -more.z - 2.0 : -more.z;
			float gone = q.y / box.w * 0.75 + luck(q + floor(box.xy)) * 0.25;
			if (gone < upto) {
				continue;
			}
			c.rgb = gone < upto + 0.05 ? (rises ? vec3(1.0, 0.75, 0.35) : c.rgb * 0.3) : c.rgb;
		}
		if (c.a > 0.75 && (PART == 3 || PART == 2 && team.a < 0.95)) { // 2 lies under the body too, or the land shines through between them
			continue;
		}
		if (c.a < 0.75) {
			if (line < 0.5 || PART == 1 || PART == 4) {
				continue;
			}
			c.rgb = INK == 1 ? vec3(0.004, 0.003, 0.008) : team.rgb * 1.1;
			edge += w;
		}
		vec3 b = vec3(bump_at(ivec2(box.xy + q)), glow_at(ivec2(box.xy + q)));
		if (more.z < 1.5 && b.z > 0.3 && b.z < 0.5) { // dyed
			c.rgb = team.rgb * (0.12 + c.r * 1.2) + vec3(c.r * c.r * 0.12);
			b.z = 0.0;
		}
		sum += vec4(c.rgb, 1.0) * w;
		bump += b * w;
	}
	if (sum.a < 0.02) {
		discard;
	}
#if PART == 4
	ALPHA = step(0.5, sum.a);
	ALBEDO = vec3(1.0);
#elif PART > 1 // blended: with scissors or coverage it would be drawn with what is solid, before the stencil is written
	if (edge < 0.01) {
		discard;
	}
	ALPHA = (PART == 2 ? sum.a : min(1.0, edge * 2.0)) * step(0.01, team.a);
	// in a small hole between bodies there is ink too
	ALBEDO = PART == 2 && open_at((grid.xy + (floor(u) + 0.5) * grid.zw) / VIEWPORT_SIZE) ? fogged(team.rgb * 1.1, foot.xz) * 0.85 : vec3(0.004, 0.003, 0.008);
#else
	vec3 c = sum.rgb / sum.a;
	bump /= sum.a;
	float solid = team.a;
	if (solid < 0.95) { // see-through is every other texel
		vec2 g = floor(u);
		solid = edge > 0.3 ? 1.0 : step(mod(g.x + g.y, 2.0), 0.5) * step(0.3, solid);
	}
	ALPHA = (sum.a > 0.94 ? 1.0 : sum.a) * solid;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = u;
	vec2 n = bump.xy;
	n.x *= more.y;
	NORMAL = normalize(vec3(n, 0.12 + sqrt(max(0.0, 1.0 - dot(n, n)))));
	// light and shade fall on the texel's middle, in front of the shadow this sprite throws itself
	vec2 q = floor(u) + 0.5;
	float h = max(0.0, box.w - more.x - q.y) * T;
	vec3 centre = foot + vec3((q.x - box.z * 0.5) * more.y * T, h + more.w + 0.1, 0.0);
	centre.x = mix(foot.x, centre.x, 0.2); // or wide ones would stand in their own shadow
	LIGHT_VERTEX = (VIEW_MATRIX * vec4(centre + pix_sun * (0.5 + box.z * T * 0.1 + clear), 1.0)).xyz;
	if (more.z > 2.5 && more.z < 5.5) {
		float grey = dot(c, vec3(0.35, 0.5, 0.15));
		if (more.z < 3.5) {
			float ember = step(0.90, luck(floor(u / 3.0) + floor(box.xy))) * step(0.35, luck(floor(u) + 7.0)) * step(0.4, fract(TIME * 0.6 + luck(floor(u / 3.0))));
			c = vec3(grey * 0.42) * vec3(1.0, 0.9, 0.85) + vec3(0.02, 0.014, 0.012);
			bump.z = ember;
			c = mix(c, vec3(1.0, 0.32, 0.05), ember);
		} else {
			c = mix(vec3(grey), c, 0.2) * vec3(0.45, 0.8, 1.25) + vec3(0.0, 0.03, 0.08);
			bump.z = 0.5;
		}
	}
	if (more.z > 5.5) {
		c = c * 1.35 + 0.02;
	}
	if (line > 0.5 && more.w <= 0.0) { // darker towards the feet, or a crowd of big ones is one heap
		float up = clamp(h / T / max(26.0, (box.w - more.x) * 0.62), 0.0, 1.0);
		float low = mix(mix(0.5, 0.8, clamp((52.0 - box.w) / 30.0, 0.0, 1.0)), 1.0, steps(up, 5.0));
		c *= mix(vec3(low * 0.92, low * 0.95, low), vec3(1.0), max(low, step(0.3, edge)));
	}
	if (more.z > 1.5 && more.z < 2.5) {
		ALBEDO = vec3(0.0);
		EMISSION = fogged(c, foot.xz) * (0.95 + bump.z * 0.55);
	} else {
		c = mix(c, vec3(1.0), more.z <= 1.0 ? pow(max(more.z, 0.0), 2.2) : 0.0);
		ALBEDO = fogged(c, foot.xz);
		EMISSION = ALBEDO * (bump.z * 0.32 + edge * (INK == 1 ? 0.0 : 0.6));
	}
	ROUGHNESS = 1.0;
#endif
}

void light() {
	float d = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		// the drawings have their own shading, so light only leans on it, and draws the edge that faces it
		float s = steps(clamp(d * 0.62 + 0.5, 0.0, 1.15), 5.0);
		float rim = step(0.62, d) * step(NORMAL.z, 0.72);
		DIFFUSE_LIGHT += (s * 0.86 + rim * 0.4) * ATTENUATION * shade * LIGHT_COLOR / PI;
	} else {
		float s = clamp(d * 0.7 + 0.35, 0.0, 1.0);
		DIFFUSE_LIGHT += steps(s * ATTENUATION, 6.0) * 0.42 * LIGHT_COLOR / PI;
	}
}
