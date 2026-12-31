// What the commander sees (r) and has seen (g), now and a look ago, laid over everything; and the dark round the map.
uniform sampler2D fog_was : filter_linear, repeat_disable;
uniform sampler2D fog_now : filter_linear, repeat_disable;
uniform float fog_mix = 1.0;
uniform vec2 land = vec2(100.0); // cells
uniform vec3 void_col : source_color = vec3(0.05);

vec2 fog_at(vec2 p) {
	vec2 uv = p / land, t = 0.7 / land;
	vec2 a = vec2(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 q = uv + t * vec2(float(i & 1) * 2.0 - 1.0, float(i >> 1) * 2.0 - 1.0);
		a += mix(texture(fog_was, q).rg, texture(fog_now, q).rg, fog_mix);
	}
	return smoothstep(0.1, 0.9, a * 0.25);
}

float edge_at(vec2 p) {
	vec2 o = max(max(-p, p - land), vec2(0.0));
	return 1.0 - smoothstep(1.0, 13.0, length(o));
}

// 1 where seen, less where only known, near 0 where never been
vec3 fogged(vec3 c, vec2 p) {
	vec2 f = fog_at(p);
	vec3 known = mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 0.45) * vec3(0.30, 0.33, 0.42);
	return mix(mix(known * 0.12, known, f.g), c, f.r) * edge_at(p);
}
