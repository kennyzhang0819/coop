shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, depth_draw_never, shadows_disabled;
#include "texel.gdshaderinc"
// What is in the air, a few texels each, going round in a box that follows the camera.

uniform vec3 middle; // of the box
uniform vec3 box = vec3(44.0, 9.0, 40.0);
uniform vec3 way = vec3(0.6, 0.8, 0.0); // metres a second
uniform float wander = 0.6;
uniform vec3 col_a : source_color = vec3(1.0);
uniform vec3 col_b : source_color = vec3(1.0);
uniform vec2 size = vec2(1.0); // texels
uniform float blinks = 0.0;
uniform float bright = 1.0;
varying flat vec4 tint;

void vertex() {
	vec3 seed = INSTANCE_CUSTOM.xyz;
	float s = INSTANCE_CUSTOM.w;
	vec3 p = seed * box + way * TIME * (0.6 + 0.8 * s);
	p += wander * vec3(sin(TIME * (0.7 + s) + s * 40.0), sin(TIME * (0.9 + seed.x) + s * 70.0) * 0.5, cos(TIME * (0.5 + seed.z) + s * 90.0));
	vec3 from = middle - box * vec3(0.5, 0.0, 0.5);
	p = from + mod(p - from, box);
	float on = smoothstep(0.0, 1.2, p.y - middle.y) * smoothstep(box.y, box.y - 2.0, p.y - middle.y);
	if (blinks > 0.0) {
		on *= smoothstep(0.2, 0.8, sin(TIME * (1.0 + s * 2.0) + s * 60.0));
	}
	tint = vec4(mix(col_a, col_b, step(0.5, fract(s * 17.0))) * bright, on);
	vec3 v = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	vec2 z = max(floor(size * (0.6 + fract(s * 29.0) * 0.9) + 0.5), 1.0);
	v.xy += VERTEX.xy * z * T;
	VERTEX = on < 0.02 ? vec3(0.0, 0.0, 1000.0) : v;
}

void fragment() {
	ALBEDO = tint.rgb;
	ALPHA = tint.a > 0.5 ? 1.0 : 0.5 * step(0.15, tint.a);
}
