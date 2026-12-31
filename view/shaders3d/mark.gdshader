shader_type spatial;
// Marks of the interface on the ground. No fog on purpose: they are the player's own and show everywhere.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

void fragment() {
	ALBEDO = pow(COLOR.rgb, vec3(2.2)); // painted in screen colours
	ALPHA = COLOR.a;
}
