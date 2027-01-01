shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
#include "painted_light.gdshaderinc"
// The ink line round a painted unit: its own hull, a little larger, seen from behind; a dark tone of what it goes round, finer
// toward the sun. CUSTOM0 is the way out, told in the point's own frame (hd.gd, _outward), so that bones turn it.

uniform sampler2D skin : source_color, filter_linear_mipmap;
uniform vec3 owner : source_color = vec3(0.18, 0.5, 0.94);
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
	vec4 c = textureLod(skin, UV, 3.0);
	vec3 col = mix(c.rgb, max(owner, vec3(0.01)) * c.rgb * 2.0, c.a);
	float grey = paint_grey(col);
	col = max(mix(vec3(grey), col, 1.5), vec3(0.0)) * paint_shade;
	// about a third of the shade beside it, and at least a dark tone of the shade itself
	ALBEDO = col * 0.34 + paint_shade * 0.028;
}
