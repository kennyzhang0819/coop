shader_type spatial;
// The inside of the rings: marks it for select.gdshader and lays a breath of their colour there, once where several lie on one another.
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
stencil_mode read, write, compare_not_equal, 1;
varying float r;

void vertex() {
	r = length(MODEL_MATRIX[0].xyz);
}

void fragment() {
	float d = (1.0 - length(UV - 0.5) * 2.0) * r;
	if (d < max(0.055, 1.3 * fwidth(d)) + 0.035) {
		discard;
	}
	ALBEDO = pow(COLOR.rgb, vec3(2.2));
	ALPHA = 0.07 * COLOR.a;
}
