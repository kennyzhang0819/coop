shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
#include "fog.gdshaderinc"

// a vertex' colour; what its alpha lacks of 1 is how much it glows
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_enable;
uniform float skinned = 0.0;
uniform float sway = 0.0;
uniform float shine = 0.15;
uniform float rough = 0.9;

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float s = sway * VERTEX.y * VERTEX.y * 0.012;
	VERTEX.x += s * sin(TIME * 1.3 + at.x * 0.7 + at.z * 0.4);
	VERTEX.z += s * 0.6 * sin(TIME * 1.7 + at.x * 0.5);
}

void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(2.2)) * mix(0.62, 1.0, skinned);
	c = mix(c, c * texture(skin, UV).rgb * 1.5, skinned);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	ALBEDO = fogged(c, at.xz);
	EMISSION = ALBEDO * (1.0 - COLOR.a) * 4.0;
	ROUGHNESS = rough;
	SPECULAR = shine * fog_at(at.xz).r;
}
