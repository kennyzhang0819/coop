shader_type spatial;
render_mode cull_disabled, specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"
#include "painted_near.gdshaderinc"

// a tuft of the ground over the one drawn below it: COLOR is the grass it stands in, in its shade, and how strong its tones are
uniform sampler2D sheet : filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 at;
varying vec3 light_here;

void vertex() {
	VERTEX.x += UV2.x * 0.028 * (sin(TIME * 1.3 + UV2.y) + 0.5 * sin(TIME * 2.9 + UV2.y * 2.3));
	at = VERTEX;
	light_here = day_on(at.xz);
}

void fragment() {
	vec4 s = texture(sheet, UV);
	float a = clamp(s.a * (1.0 + max(0.0, textureQueryLod(sheet, UV).x) * 0.25), 0.0, 1.0);
	ALPHA = a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	float much = COLOR.a;
	vec3 t = mix(COLOR.rgb * (1.0 - 0.36 * much) * vec3(0.88, 0.98, 1.08), COLOR.rgb * (1.0 + 0.34 * much) * vec3(1.05, 1.02, 0.86), s.r);
	if (much < 0.02) { // a flower
		t = mix(COLOR.rgb * (0.62 + 0.55 * s.r), dot(COLOR.rgb, vec3(0.34)) * vec3(1.25, 0.98, 0.50), s.b);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(as_ground(min(t, vec3(1.0)) * light_here), at.xz, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
