shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
// The ink line round a painted unit: its own hull, a little larger, seen from behind. TANGENT is the way out (hd.gd, _outward).

uniform vec3 ink : source_color = vec3(0.07, 0.05, 0.10);
uniform float pixels = 1.35; // wide, at 1080 lines
uniform float most = 0.022; // cells: near by it must not grow fat

void vertex() {
	float away = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	float one = 2.0 * away / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);
	VERTEX += normalize(TANGENT) * min(one * pixels, most);
}

void fragment() {
	ALBEDO = ink;
}
