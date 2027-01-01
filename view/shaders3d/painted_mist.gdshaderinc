#include "fog.gdshaderinc"
// Seen and not seen as everywhere, but the land ends in pale mist, not in the dark.
uniform vec3 mist_col : source_color = vec3(0.62, 0.71, 0.72);

vec3 misted(vec3 c, vec2 p) {
	return fogged(c, p) + mist_col * (1.0 - edge_at(p)) * mix(0.30, 1.0, fog_at(clamp(p, vec2(0.5), land - 0.5)).g);
}
