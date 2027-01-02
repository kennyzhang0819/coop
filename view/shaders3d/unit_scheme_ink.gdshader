shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
#include "painted_light.gdshaderinc"
// The ink line round a unit in a commander's colours, after unit_ink.gdshader: its own hull, a little larger, seen from behind; a dark tone of what it goes round, finer
// toward the sun. CUSTOM0 is the way out, told in the point's own frame (hd.gd, _outward), so that bones turn it.

uniform sampler2D skin : filter_linear_mipmap; // of tools/scheme_masks.py
uniform vec3 line : source_color;
uniform float pixels = 1.45; // wide on the shady side, at 1080 lines
uniform float most = 0.022; // cells: near by it must not grow fat

void vertex() {
	float away = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	float one = 2.0 * away / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);
	vec3 out_ = normalize(NORMAL * CUSTOM0.x + TANGENT * CUSTOM0.y + BINORMAL * CUSTOM0.z);
	float sunny = clamp(dot(normalize((MODEL_MATRIX * vec4(out_, 0.0)).xyz), paint_sun), 0.0, 1.0);
	VERTEX += out_ * min(one * pixels, most) * mix(1.0, 0.45, sunny);
}

void fragment() {
	vec4 c = texture(skin, UV);
	if (c.b > 0.5 && c.a < 0.5) { // cut away
		discard;
	}
	ALBEDO = line * mix(paint_shade, vec3(1.0), 0.45);
}
