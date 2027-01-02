#include "fog.gdshaderinc"
// Seen and not seen as everywhere, but the land ends in pale mist, not in the dark.
uniform vec3 mist_col : source_color = vec3(0.62, 0.71, 0.72);

#include "colour.gdshaderinc"
const vec3 NIGHT = vec3(0.34, 0.44, 0.74); // as LIT there

// The land's colours hold their daylight, so night is laid on them here.
vec3 nightly(vec3 c) {
	return c * paint_tone * mix(vec3(1.0), NIGHT, paint_night);
}

vec3 misted(vec3 c, vec2 p) {
	return fogged(c, p) + nightly(mist_col) * (1.0 - edge_at(p)) * mix(0.30, 1.0, fog_at(clamp(p, vec2(0.5), land - 0.5)).g);
}

#include "painted_light.gdshaderinc"
const float LEVEL = 0.79; // flat ground in the sun shows its paint at this much: the tones of docs/painted.md are measured so

// What is painted, under the one light: fog and mist lie on both halves of it. Goes with `painted_sun` in light().
void lay(vec3 c, vec2 p, float hollow, out vec3 albedo, out vec3 emission) {
	vec3 a, e;
	c = graded(c, paint_land.x, paint_land.y, paint_land.z, 0.60, paint_land.w);
	painted(nightly(max(c * LEVEL - paint_how.y * 0.6, 0.0)) / paint_lit, hollow, 0.0, a, e);
	albedo = fogged(a, p);
	emission = fogged(e, p) + misted(vec3(0.0), p) * LEVEL;
}
