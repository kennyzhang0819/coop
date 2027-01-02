shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_prepass_alpha, cull_back, shadows_disabled;
#include "colour.gdshaderinc"
// A body one sees through: cloaked, a mirage, or out of time.

uniform vec3 tone : source_color = vec3(0.5, 0.8, 1.0);
uniform float solid = 0.12;
uniform float now = 0.0;
uniform float own = 0.0; // how much of its own colours is left
uniform sampler2D skin : source_color, filter_linear_mipmap; // of a baked body, a = where the owner's colour goes
uniform float skinned = 0.0;
uniform vec3 owner : source_color = vec3(0.18, 0.5, 0.94);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.7);
	float band = smoothstep(0.25, 0.0, abs(fract(at.y * 0.7 + at.x * 0.18 - now * 0.45) - 0.5));
	float light = clamp(dot(NORMAL, normalize(vec3(-0.4, 0.7, 0.5))), 0.0, 1.0);
	vec3 body = pow(COLOR.rgb, vec3(2.2));
	if (skinned > 0.5) {
		vec4 s = texture(skin, UV);
		body = mix(s.rgb, owner * s.rgb * 2.0, s.a) * 1.7;
	}
	vec3 c = mix(tone, body * (tone + 0.35) * 1.3, own);
	ALBEDO = tone * (rim * 0.75 + band * 0.2) * (1.0 - own * 0.5) + c * solid * (0.4 + light);
	ALPHA = clamp(solid + rim * 0.25, 0.0, 1.0);
	if (skinned > 0.5) { // a painted one seen through glass: its own colours first, the glass at the rim
		ALBEDO = mix(tone * 0.5, body, own) * (0.55 + 0.75 * light) * solid + tone * (rim * 0.34 + band * 0.07);
		ALPHA = clamp(solid + rim * 0.15, 0.0, 1.0);
	}
	PREMUL_ALPHA_FACTOR = 1.0;
	ALBEDO = vivid(ALBEDO);
}
