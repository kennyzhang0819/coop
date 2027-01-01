shader_type canvas_item;
// Terrain and moss, darkened where it is only known and more so where never seen. Where `edge` is clear, the land behind shows.
uniform sampler2D fog : filter_linear, repeat_disable;
uniform sampler2D moss : filter_nearest, repeat_disable;
uniform sampler2D edge : filter_linear, repeat_disable;
uniform vec4 shown = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec2 beyond = vec2(0.0);

void fragment() {
	vec2 at = shown.xy + UV * shown.zw;
	vec3 c = texture(TEXTURE, (at + beyond) / (1.0 + 2.0 * beyond)).rgb;
	if (at != clamp(at, 0.0, 1.0)) {
		c = vec3(0.0);
	} else if (texture(moss, at).r > 0.002) {
		c = mix(c, vec3(0.17, 0.19, 0.05), 0.74); // dark as it lies on the land, on meadow and on red rock; violet is the Blight's
	}
	vec2 f = texture(fog, at).rg;
	c *= mix(mix(0.58, 0.78, f.g), 1.0, f.r);
	COLOR = vec4(c, texture(edge, UV).a);
}
