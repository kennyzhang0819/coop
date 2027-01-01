shader_type canvas_item;
// Terrain, darkened where it is only known and more so where never seen.
uniform sampler2D fog : filter_linear, repeat_disable;
uniform vec4 shown = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec2 beyond = vec2(0.0);

void fragment() {
	vec2 at = shown.xy + UV * shown.zw;
	vec3 c = texture(TEXTURE, (at + beyond) / (1.0 + 2.0 * beyond)).rgb;
	if (at != clamp(at, 0.0, 1.0)) {
		c = vec3(0.0);
	}
	vec2 f = texture(fog, at).rg;
	c *= mix(mix(0.58, 0.78, f.g), 1.0, f.r);
	COLOR = vec4(c, 1.0);
}
