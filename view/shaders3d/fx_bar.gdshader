shader_type spatial;
render_mode unshaded, blend_mix, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
// Bars over a unit, in whole pixels of the screen at any distance.
// columns: (pixels wide, pixels a health line is high, how many lines), (unused), whose it is, place.
// custom: health, shield, energy, progress; below 0 there is none. color: health's, and in alpha how many parts

varying flat vec4 full;
varying flat vec4 tint;
varying flat vec3 size;
varying flat vec3 whose;
varying vec2 px;

int lines(vec4 f) {
	return int(f.x >= 0.0) + int(f.y >= 0.0) + int(f.z >= 0.0) + int(f.w >= 0.0);
}

void vertex() {
	full = INSTANCE_CUSTOM;
	tint = COLOR;
	size = MODEL_MATRIX[0].xyz;
	whose = MODEL_MATRIX[2].xyz;
	vec4 c = PROJECTION_MATRIX * VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0);
	vec2 win = VIEWPORT_SIZE;
	vec2 mid = floor((c.xy / c.w * 0.5 + 0.5) * win);
	vec2 box = vec2(size.x, float(lines(full)) * (size.y + 1.0) + 1.0);
	vec2 corner = vec2(VERTEX.x + 0.5, VERTEX.y + 0.5);
	px = vec2(corner.x, 1.0 - corner.y) * box;
	vec2 s = mid + vec2(-floor(box.x * 0.5), 0.0) + corner * box;
	POSITION = vec4((s / win * 2.0 - 1.0) * c.w, c.w * 0.5, c.w);
}

void fragment() {
	vec2 q = floor(px);
	float row = size.y + 1.0;
	if (q.x < size.y + 1.0 && q.x >= 1.0 && q.y >= 1.0 && q.y < float(lines(full)) * row) { // whose it is
		q.x = -1.0;
	}
	int line = int(q.y / row);
	float y = q.y - float(line) * row; // 0 is the dark line above
	float part = -1.0;
	vec3 c = vec3(0.0);
	int i = 0;
	// from the top: shield, health, energy, progress
	if (full.y >= 0.0) { if (i == line) { part = full.y; c = vec3(0.25, 0.62, 1.0); } i++; }
	if (full.x >= 0.0) { if (i == line) { part = full.x; c = tint.rgb; } i++; }
	if (full.z >= 0.0) { if (i == line) { part = full.z; c = vec3(0.78, 0.36, 0.98); } i++; }
	if (full.w >= 0.0) { if (i == line) { part = full.w; c = vec3(1.0, 0.72, 0.2); } i++; }
	float cap = size.y + 1.0;
	float wide = size.x - 2.0 - cap;
	float x = q.x - 1.0 - cap;
	if (q.x < 0.0) {
		ALBEDO = pow(whose, vec3(2.2)) * 1.1;
		ALPHA = 1.0;
	} else if (y < 0.5 || part < 0.0 || x < 0.0 || x >= wide) {
		ALBEDO = vec3(0.012, 0.01, 0.015);
		ALPHA = 0.92;
	} else {
		float upto = ceil(part * wide - 0.01);
		bool on = x < upto;
		float seg = wide / max(1.0, floor(tint.a * 100.0 + 0.5));
		bool cut = seg >= 4.0 && mod(x + 1.0, seg) < 1.0 && x < wide - 1.0;
		c = pow(c, vec3(2.2));
		c = mix(c * 0.62, c * 1.15 + 0.03, step(y, 1.5));
		ALBEDO = on ? (cut ? c * 0.35 : c) : vec3(0.035, 0.03, 0.035);
		ALPHA = on ? 1.0 : 0.85;
	}
}
