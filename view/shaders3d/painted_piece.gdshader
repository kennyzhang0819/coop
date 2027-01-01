shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"
#include "painted_tiles.gdshaderinc"
#include "painted_day.gdshaderinc"

// a piece whose light is painted on: the sun only turns it a little. COLOR tints it
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float relief = 0.7;
uniform float sway = 0.0;
// turf takes the ground's own colour on top, so that only what hangs is seen
uniform float turf = 0.0;
uniform float glow = 0.0; // ore shines a little by itself, more where it is pale, and a glint wanders over it
uniform float sinks = 0.0; // what hangs into an abyss goes under in its haze
uniform vec3 under_col : source_color = vec3(0.484, 0.411, 0.557);
varying vec3 at;
varying vec3 light_here;
varying vec3 own; // where on the ground behind it, and how far it hangs

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	own = vec3(at.xz - normalize(MODEL_MATRIX[2].xz) * 1.0 * smoothstep(-0.45, 0.25, VERTEX.z), VERTEX.y);
	light_here = day_at(at);
	VERTEX += (1.0 - COLOR.a) * vec3(0.03, 0.0, 0.05) * sin(TIME * 1.7 + at.x * 1.6 + at.y * 2.2); // cloth, see put() in builder.gd
	float s = sway * 0.02 * clamp(at.y, 0.0, 4.0);
	VERTEX.x += s * sin(TIME * 0.9 + at.x * 0.6 + at.z * 0.4);
}

void fragment() {
	NORMAL_MAP = vec3(texture(bump, UV).rg, 1.0);
	NORMAL_MAP_DEPTH = relief;
	vec3 c = texture(skin, UV).rgb * COLOR.rgb * light_here;
	if (turf > 0.5) {
		vec3 g = painted_ground(own.xy);
		c = mix(mix(c, g, 0.45), g, smoothstep(-0.25, 0.04, own.z)) * (1.0 + 0.40 * smoothstep(0.02, -0.12, own.z));
	}
	c = mix(c, under_col, sinks * smoothstep(-1.2, -4.9, at.y) * 0.92);
	lay(c, at.xz, 1.0, ALBEDO, EMISSION);
	if (glow > 0.0) {
		float glint = pow(max(0.0, sin(at.x * 1.7 + at.z * 1.1 + at.y * 1.4 - TIME * 0.8)), 18.0);
		EMISSION += fogged(c * (0.35 * glow + glow * smoothstep(0.35, 0.8, c.g) * (0.35 + glint)), at.xz);
	}
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
