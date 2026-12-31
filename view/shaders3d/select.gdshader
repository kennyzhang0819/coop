shader_type spatial;
// The ring under who is selected: as wide on a hall as on a soldier. No fog on purpose.
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
varying float r;

void vertex() {
	r = length(MODEL_MATRIX[0].xyz);
}

void fragment() {
	float d = (1.0 - length(UV - 0.5) * 2.0) * r; // metres from the outer edge
	float w = COLOR.a > 0.95 ? 0.11 : 0.07;
	float s = fwidth(d);
	float line = smoothstep(0.03 - s, 0.03 + s, d) * smoothstep(w + 0.03 + s, w + 0.03 - s, d);
	float ink = smoothstep(-s, s, d) * smoothstep(w + 0.09, w + 0.03, d);
	ALBEDO = pow(COLOR.rgb, vec3(2.2)) * line; // given in screen colours
	ALPHA = max(line, ink * 0.55) * min(1.0, COLOR.a * 1.05);
}
