shader_type spatial;
render_mode specular_disabled;
#include "painted_mist.gdshaderinc"

// a piece whose light is painted on: the sun only turns it a little. COLOR tints it
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float relief = 0.7;
uniform float sway = 0.0;
// turf takes the ground's own colour on top, so that only what hangs is seen
uniform float turf = 0.0;
uniform sampler2D pic_land : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D pic_corner : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 box_land;
uniform vec4 box_corner;
varying vec3 at;
varying vec3 own; // where on the ground behind it, and how far it hangs

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	own = vec3(at.xz - normalize(MODEL_MATRIX[2].xz) * 1.5, VERTEX.y);
	float s = sway * 0.02 * clamp(at.y, 0.0, 4.0);
	VERTEX.x += s * sin(TIME * 0.9 + at.x * 0.6 + at.z * 0.4);
}

void fragment() {
	NORMAL_MAP = vec3(texture(bump, UV).rg, 1.0);
	NORMAL_MAP_DEPTH = relief;
	vec3 c = texture(skin, UV).rgb * COLOR.rgb;
	if (turf > 0.5) {
		vec2 a = min(own.xy - box_corner.xy, box_corner.zw - own.xy);
		vec3 g = min(a.x, a.y) > 1.5 ? texture(pic_corner, (own.xy - box_corner.xy) / (box_corner.zw - box_corner.xy)).rgb
				: texture(pic_land, (own.xy - box_land.xy) / (box_land.zw - box_land.xy)).rgb;
		float lit = smoothstep(-0.30, -0.05, own.z) * (1.0 - smoothstep(-0.02, 0.08, own.z));
		c = mix(mix(c, g, 0.45), g, smoothstep(-0.25, 0.04, own.z)) * (1.0 + 0.22 * lit);
	}
	ALBEDO = misted(c, at.xz);
	ROUGHNESS = 1.0;
}

void light() {
	float k = dot(NORMAL, LIGHT) * 0.5 + 0.5; // wraps round, so that no side falls dark
	DIFFUSE_LIGHT += k * k * 1.15 * ATTENUATION * LIGHT_COLOR / PI;
}
