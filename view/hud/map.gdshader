shader_type canvas_item;
// Terrain, bright where it is seen now, dimmer where it is only known, and dark and without colour where nobody has been.
uniform sampler2D fog : filter_linear, repeat_disable;
uniform vec4 shown = vec4(0.0, 0.0, 1.0, 1.0);
uniform float all = 0.0; // 1: the land is known from the start, as in Last Stand
uniform vec2 beyond = vec2(0.0);

void fragment() {
	vec2 at = shown.xy + UV * shown.zw;
	vec3 c = texture(TEXTURE, (at + beyond) / (1.0 + 2.0 * beyond)).rgb;
	if (at != clamp(at, 0.0, 1.0)) {
		c = vec3(0.0);
	}
	vec2 f = texture(fog, at).rg * 0.28; // soft from one step to the next
	vec2 t = 1.3 / vec2(textureSize(fog, 0));
	for (int i = 0; i < 4; i++) {
		vec2 d = vec2(i < 2 ? 1.0 : -1.0, i % 2 == 0 ? 1.0 : -1.0) * t;
		f += texture(fog, at + d).rg * 0.18;
	}
	f = clamp(max(f, vec2(all * 0.55, all)), 0.0, 1.0);
	float grey = dot(c, vec3(0.3, 0.6, 0.1));
	vec3 never = mix(vec3(grey), c, 0.12) * 0.34;
	vec3 known = mix(vec3(grey), c, 0.7) * 0.60;
	c = mix(mix(never, known, f.g), c, f.r);
	if (at != clamp(at, 0.0, 1.0)) {
		c = vec3(0.0);
	}
	COLOR = vec4(c, 1.0);
}
