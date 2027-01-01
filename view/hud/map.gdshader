shader_type canvas_item;
// view/shaders3d/minimap.gdshader with edges: where `edge` is clear, the land behind shows.
uniform sampler2D fog : filter_linear, repeat_disable;
uniform sampler2D moss : filter_nearest, repeat_disable;
uniform sampler2D edge : filter_linear, repeat_disable;
uniform vec4 shown = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec2 beyond = vec2(0.0);
uniform vec3 paper = vec3(1.0); // what the land is drawn on
uniform float aged = 0.0;

void fragment() {
	vec2 at = shown.xy + UV * shown.zw;
	vec3 c = texture(TEXTURE, (at + beyond) / (1.0 + 2.0 * beyond)).rgb;
	if (at == clamp(at, 0.0, 1.0) && texture(moss, at).r > 0.002) {
		c = mix(c, vec3(0.42, 0.22, 0.46), 0.55);
	}
	vec2 f = texture(fog, at).rg;
	c = mix(c, c * paper * 1.25, aged);
	c *= mix(mix(0.58, 0.78, f.g), 1.0, f.r);
	COLOR = vec4(c, texture(edge, UV).a);
}
