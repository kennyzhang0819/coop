// The thin ring under who is selected: as wide on a hall as on a soldier. No fog on purpose. Alpha of COLOR: how clear it is.
varying float r;

void vertex() {
	r = length(MODEL_MATRIX[0].xyz);
}

void fragment() {
	float d = (1.0 - length(UV - 0.5) * 2.0) * r; // metres from the outer edge
	float s = fwidth(d);
	float w = max(0.055, 1.3 * s); // never thinner than a pixel
	float line = smoothstep(0.0, s, d) * smoothstep(w + s, w, d);
	float dark = smoothstep(-s, s, d) * smoothstep(w + 0.07, w, d); // a breath of shade inside it: it is found on pale ground too
	float near = mix(0.55, 1.0, smoothstep(0.15, 0.75, UV.y)); // softer on the far side
	ALBEDO = pow(COLOR.rgb, vec3(2.2)) * line; // given in screen colours
	ALPHA = max(line, dark * 0.35) * COLOR.a * near;
}
