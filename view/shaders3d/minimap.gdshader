shader_type canvas_item;
// Terrain and moss, darkened where it is only known and nearly black where never seen.
uniform sampler2D fog : filter_linear, repeat_disable;
uniform sampler2D moss : filter_nearest, repeat_disable;

void fragment() {
	vec3 c = texture(TEXTURE, UV).rgb;
	if (texture(moss, UV).r > 0.002) {
		c = mix(c, vec3(0.42, 0.22, 0.46), 0.55);
	}
	vec2 f = texture(fog, UV).rg;
	COLOR = vec4(c * mix(mix(0.42, 0.66, f.g), 1.0, f.r), 1.0);
}
