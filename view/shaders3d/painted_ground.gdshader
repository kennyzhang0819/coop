shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"

#include "painted_tiles.gdshaderinc"
#include "painted_day.gdshaderinc"

// the shade of what stands still is in the pictures. One read a pixel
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
	vec3 c = painted_ground(p);
	c = mix(rock * day_at(at), c, smoothstep(0.35, 0.60, way.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c, p, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	// where shade is painted a real shadow adds only what is missing
	float seen = LIGHT_IS_DIRECTIONAL ? mix(1.0, ATTENUATION, open_) : ATTENUATION;
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, seen, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
