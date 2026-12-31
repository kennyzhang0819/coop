shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "fog.gdshaderinc"

// a large bird on its circle: a few strokes, then a long glide. INSTANCE_CUSTOM: its turn, the circle's radius
varying vec3 at;
varying float tip;

void vertex() {
	float k = INSTANCE_CUSTOM.x, r = INSTANCE_CUSTOM.y;
	float a = TIME * 3.2 / r + k * 6.2832;
	float beat = smoothstep(0.55, 0.75, sin(TIME * 0.7 + k * 20.0)) * sin(TIME * 7.0 + k * 9.0);
	vec3 v = VERTEX;
	float out_ = COLOR.r;
	v.y += out_ * out_ * (0.14 + 0.42 * beat);
	float lean = -0.38;
	v.xy = mat2(vec2(cos(lean), sin(lean)), vec2(-sin(lean), cos(lean))) * v.xy;
	mat2 t = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	v.xz = t * vec2(v.x, v.z) * 0.62;
	v += vec3(cos(a) * r, sin(TIME * 0.3 + k * 11.0) * 0.8, sin(a) * r * 0.8);
	VERTEX = v;
	tip = out_;
	at = (MODEL_MATRIX * vec4(v, 1.0)).xyz;
}

void fragment() {
	ALBEDO = fogged(mix(vec3(0.035, 0.024, 0.022), vec3(0.045, 0.032, 0.028), smoothstep(0.35, 0.8, tip)), at.xz);
	ROUGHNESS = 1.0;
}
