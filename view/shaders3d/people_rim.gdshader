shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
// A bright edge from behind for the large people (art3d/people): a third pass over skin and ink. Only for pictures of one figure.

uniform vec3 color : source_color = vec3(1.0, 0.86, 0.62);
uniform vec2 way = vec2(0.85, 0.53); // in the picture: where that light stands
uniform float power = 0.55;
uniform float both = 0.0; // 1: from the other side too
uniform float gloss = 0.0; // how wet he is: strokes of white where the sun stands in him

void fragment() {
	float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float side = dot(normalize(NORMAL.xy + vec2(0.0001)), normalize(way));
	float back = smoothstep(0.25, 0.60, side) + both * 0.8 * smoothstep(0.25, 0.60, dot(normalize(NORMAL.xy + vec2(0.0001)), normalize(way * vec2(-1.0, 1.0))));
	float wet = max(dot(NORMAL, normalize(vec3(-0.42, 0.62, 0.66) + VIEW)), 0.0);
	ALBEDO = color * power * smoothstep(0.74, 0.86, edge) * back + vec3(1.0, 0.90, 0.86) * gloss * (smoothstep(0.970, 0.985, wet) * 0.18 + smoothstep(0.990, 0.995, wet) * 0.6);
}
