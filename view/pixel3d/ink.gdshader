shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, shadows_disabled, cull_disabled;
// Look B's last step, over the whole small picture: lines where depth or slope breaks, and few tones.

uniform sampler2D screen : hint_screen_texture, filter_nearest, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D slope : hint_normal_roughness_texture, filter_nearest, repeat_disable;
uniform float tones = 9.0;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float far(vec2 uv, mat4 inv) {
	vec4 p = inv * vec4(uv * 2.0 - 1.0, texture(depth, uv).r, 1.0);
	return -p.z / p.w;
}

vec3 side(vec2 uv) {
	return texture(slope, uv).xyz * 2.0 - 1.0;
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	float d = far(SCREEN_UV, INV_PROJECTION_MATRIX);
	vec3 n = side(SCREEN_UV);
	float line = 0.0, lip = 0.0;
	for (int i = 0; i < 4; i++) {
		vec2 o = vec2(i == 0 ? 1.0 : (i == 1 ? -1.0 : 0.0), i == 2 ? 1.0 : (i == 3 ? -1.0 : 0.0)) * px;
		float e = far(SCREEN_UV + o, INV_PROJECTION_MATRIX);
		line = max(line, step(0.32, d - e)); // drawn on what is behind, so that nothing small is eaten
		lip = max(lip, step(d - 0.02, e) * step(0.45, 1.0 - dot(n, side(SCREEN_UV + o))) * step(0.0, n.y - side(SCREEN_UV + o).y));
	}
	vec3 c = texture(screen, SCREEN_UV).rgb;
	vec3 g = pow(max(c, vec3(0.0)), vec3(1.0 / 2.2));
	float v = max(max(g.r, g.g), max(g.b, 0.004));
	float q = (floor(v * tones) + 0.6) / tones;
	vec3 hue = g / v;
	hue = floor(hue * 7.0 + 0.5) / 7.0;
	g = hue * q;
	g = mix(g, g * vec3(0.82, 0.88, 1.18), clamp(0.5 - q, 0.0, 0.5)); // shade is cooler
	g *= 1.0 + lip * 0.28;
	g = mix(g, g * 0.22, line);
	ALBEDO = pow(g, vec3(2.2));
}
