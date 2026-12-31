shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

void fragment() {
	float d = abs(UV.y - 0.5) * 2.0;
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	ALBEDO = d < 0.4 ? mix(c, vec3(1.0), 0.75) * 2.6 : c * 2.0;
	ALPHA = 1.0;
	if (d > 0.4 && fract(UV.x * COLOR.a * 60.0 - TIME * 6.0) < 0.12) {
		discard;
	}
}
