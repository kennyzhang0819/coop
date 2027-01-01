shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
// A bright edge from behind for the large people (art3d/people): a third pass over skin and ink. Only for pictures of one figure.

uniform vec3 color : source_color = vec3(1.0, 0.86, 0.62);
uniform vec2 way = vec2(0.85, 0.53); // in the picture: where that light stands
uniform float power = 0.55;

void fragment() {
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float side = dot(normalize(NORMAL.xy + vec2(0.0001)), normalize(way));
	ALBEDO = color * power * smoothstep(0.66, 0.80, edge) * smoothstep(0.25, 0.60, side);
}
