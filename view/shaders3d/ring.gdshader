shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

// a soft shadow and a ring in its owner's colour
void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float ring = smoothstep(0.78, 0.84, d) * smoothstep(1.0, 0.94, d);
	ALBEDO = pow(COLOR.rgb, vec3(2.2)) * 1.25 * ring;
	ALPHA = max(ring * 0.9, smoothstep(0.95, 0.3, d) * 0.5);
}
