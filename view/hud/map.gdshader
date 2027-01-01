shader_type canvas_item;
// Terrain and moss, bright where it is seen now, dimmer where it is only known, and dark and without colour where nobody has been.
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
	vec2 f = texture(fog, at).rg * 0.28; // soft from one step to the next
	vec2 t = 1.3 / vec2(textureSize(fog, 0));
	for (int i = 0; i < 4; i++) {
		vec2 d = vec2(i < 2 ? 1.0 : -1.0, i % 2 == 0 ? 1.0 : -1.0) * t;
		f += texture(fog, at + d).rg * 0.18;
	}
	f = clamp(f, 0.0, 1.0);
	float grey = dot(c, vec3(0.3, 0.6, 0.1));
	vec3 never = mix(vec3(grey), c, 0.12) * 0.34;
	vec3 known = mix(vec3(grey), c, 0.7) * 0.60;
	c = mix(mix(never, known, f.g), c, f.r);
	if (at != clamp(at, 0.0, 1.0)) {
		c = vec3(0.0);
	}
	COLOR = vec4(c, 1.0);
}
