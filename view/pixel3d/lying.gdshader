shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never;
// A mark on the ground while the ground is drawn: bake.gd.
uniform sampler2D pic : source_color, filter_nearest, repeat_disable;
uniform vec4 part;
uniform float turned = 0.0;

void fragment() {
	vec2 q = floor(vec2(turned > 0.5 ? 1.0 - UV.x : UV.x, UV.y) * part.zw);
	vec4 c = texelFetch(pic, ivec2(part.xy + clamp(q, vec2(0.0), part.zw - 1.0)), 0);
	ALBEDO = c.rgb;
	ALPHA = c.a;
}
