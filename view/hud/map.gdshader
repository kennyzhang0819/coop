shader_type canvas_item;
// Terrain and moss, bright where it is seen now, dark where it is only known, and nearly black where nobody has been: only its outline is left.
uniform sampler2D fog : filter_linear, repeat_disable;
uniform sampler2D moss : filter_nearest, repeat_disable;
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
	float grey = dot(c, vec3(0.3, 0.6, 0.1));
	vec3 never = vec3(0.030, 0.028, 0.034) + vec3(grey) * 0.10;
	vec3 known = mix(vec3(grey), c, 0.55) * 0.42;
	c = mix(mix(never, known, f.g), c, f.r);
	if (at != clamp(at, 0.0, 1.0)) {
		c = vec3(0.0);
	}
	COLOR = vec4(c, 1.0);
}
