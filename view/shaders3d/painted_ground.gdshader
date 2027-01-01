shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"

// one picture of the whole map, and a finer one of a corner; both hold their own shade. Two reads a pixel at most
uniform sampler2D pic_land : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D pic_corner : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 box_land; // x0, y0, x1, y1
uniform vec4 box_corner;
uniform vec3 rock : source_color = vec3(0.34, 0.36, 0.40);
varying vec3 at;
varying vec3 way;
varying float open_;

void vertex() {
	at = VERTEX;
	way = NORMAL;
	open_ = paint_open(vec3(at.x, 0.0, at.z));
}

void fragment() {
	vec2 p = at.xz;
	vec2 a = min(p - box_corner.xy, box_corner.zw - p);
	float in_ = smoothstep(0.0, 3.0, min(a.x, a.y));
	vec3 c = vec3(0.0);
	if (in_ < 1.0) {
		c = texture(pic_land, (p - box_land.xy) / (box_land.zw - box_land.xy)).rgb;
	}
	if (in_ > 0.0) {
		c = mix(c, texture(pic_corner, (p - box_corner.xy) / (box_corner.zw - box_corner.xy)).rgb, in_);
	}
	c = mix(rock, c, smoothstep(0.35, 0.60, way.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c, p, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	// where shade is painted a real shadow adds only what is missing
	float seen = LIGHT_IS_DIRECTIONAL ? mix(1.0, ATTENUATION, open_) : ATTENUATION;
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, seen, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
