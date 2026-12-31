shader_type canvas_item;
render_mode unshaded, blend_disabled;

uniform sampler2D fog_was : filter_linear, repeat_disable;
uniform sampler2D fog_next : filter_linear, repeat_disable;
uniform float part = 1.0;
uniform vec2 cells = vec2(100.0);

void fragment() {
	vec2 a = vec2(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 q = UV + 0.7 / cells * vec2(float(i & 1) * 2.0 - 1.0, float(i >> 1) * 2.0 - 1.0);
		a += mix(texture(fog_was, q).rg, texture(fog_next, q).rg, part);
	}
	COLOR = vec4(smoothstep(0.1, 0.9, a * 0.25), 0.0, 1.0);
}
