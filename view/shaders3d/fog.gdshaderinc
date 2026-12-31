// What the commander sees (r) and has seen (g), laid over everything, smoothed by view/fog_layer3d.gd; and the dark round the map.
uniform sampler2D fog_now : filter_linear, repeat_disable;
uniform vec2 land = vec2(100.0); // cells
uniform vec3 void_col : source_color = vec3(0.05);

vec2 fog_at(vec2 p) {
	return textureLod(fog_now, p / land, 0.0).rg;
}

float edge_at(vec2 p) {
	vec2 o = max(max(-p, p - land), vec2(0.0));
	return 1.0 - smoothstep(1.0, 13.0, length(o));
}

// 1 where seen, less where only known, near 0 where never been
vec3 fogged(vec3 c, vec2 p) {
	vec2 f = fog_at(p);
	vec3 known = mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 0.45) * vec3(0.40, 0.43, 0.52);
	return mix(mix(known * 0.22, known, f.g), c, f.r) * edge_at(p);
}
