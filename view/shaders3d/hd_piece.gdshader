shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

// a baked piece: colour with glow in alpha; normal x, y, roughness, metal. COLOR tints an instance, its alpha the dust on it
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grain : source_color, filter_linear_mipmap_anisotropic, repeat_enable; // what is too fine for the sheet
uniform float grainy = 0.3; // 0 is the smooth look
uniform float dusty = 1.0;
uniform float grain_size = 7.0;
uniform vec3 dust : source_color = vec3(0.33, 0.24, 0.18);
uniform float glow = 3.0;
uniform float flicker = 0.0; // of lamps and lit windows, each by itself
uniform float sinks_from = -1.0; // from here down it fades into the haze of a chasm
uniform float sinks_to = -9.0;
uniform vec3 haze : source_color = vec3(0.05);
varying vec3 at;
varying float base;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	base = MODEL_MATRIX[3].y;
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 n = texture(bump, UV);
	NORMAL_MAP = vec3(n.rg, 1.0);
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec4 g = texture(grain, UV * grain_size);
	float lies = dusty * COLOR.a * smoothstep(0.35, 0.95, up.y) * smoothstep(0.22, 0.62, g.a) * smoothstep(0.62, 0.35, dot(c.rgb, vec3(0.33)) + n.b * 0.2) * (1.0 - c.a);
	vec3 a = mix(c.rgb * COLOR.rgb * mix(1.0, 0.35 + g.a * 1.35, grainy * (1.0 - c.a)), dust * (0.6 + 0.8 * g.a), lies * 0.55);
	float sunk = smoothstep(sinks_from, sinks_to, at.y);
	a = mix(a, haze, sunk);
	ALBEDO = fogged(a, at.xz);
	float heat = 1.0;
	if (c.a > 0.5 && c.r > c.b * 2.5) { // molten: it runs
		heat = 0.45 + 1.1 * texture(grain, at.xz * 0.23 + vec2(TIME * 0.03, -TIME * 0.05) + at.y * 0.3).a;
	}
	else if (flicker > 0.0) {
		vec3 cell = floor(at * vec3(0.7, 0.6, 0.7));
		float own = fract(sin(dot(cell, vec3(12.99, 78.23, 37.7))) * 4375.5);
		float beat = sin(TIME * (7.0 + own * 9.0) + own * 60.0) * sin(TIME * (2.3 + own * 3.0) + own * 20.0);
		heat = 1.0 - flicker * (0.35 + 0.65 * step(0.72, own)) * smoothstep(0.1, 0.9, beat);
	}
	EMISSION = fogged(c.rgb * c.a * glow * heat, at.xz) + fogged(haze, at.xz) * sunk * 0.6;
	METALLIC = n.a * 0.6 * (1.0 - lies) * (1.0 - sunk);
	ROUGHNESS = mix(n.b, 0.95, lies);
	SPECULAR = 0.45;
}
