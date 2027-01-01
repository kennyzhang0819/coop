shader_type canvas_item;
// Terrain and moss, darkened where it is only known and more so where never seen.
uniform sampler2D fog : filter_linear, repeat_disable;
uniform sampler2D moss : filter_nearest, repeat_disable;
uniform vec4 shown = vec4(0.0, 0.0, 1.0, 1.0); // where what is drawn begins and how far it goes, the map being 1
uniform vec2 beyond = vec2(0.0); // how much land the picture has round the map

void fragment() {
	vec2 at = shown.xy + UV * shown.zw;
	vec3 c = texture(TEXTURE, (at + beyond) / (1.0 + 2.0 * beyond)).rgb;
	if (at == clamp(at, 0.0, 1.0) && texture(moss, at).r > 0.002) {
		c = mix(c, vec3(0.42, 0.22, 0.46), 0.55);
	}
	vec2 f = texture(fog, at).rg;
	COLOR = vec4(c * mix(mix(0.58, 0.78, f.g), 1.0, f.r), 1.0);
}
