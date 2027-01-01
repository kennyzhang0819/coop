// The painted ground: 4 x 4 pictures in one array (tools/hd_map/painted/ground.py), each with a rim of its neighbours'
// dots, so that one read does it and no border shows.
uniform sampler2DArray tiles : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
#include "painted_box.gdshaderinc"

vec3 painted_ground(vec2 p) {
	vec2 q = (p - painted_box.xy) / painted_box.z * 4.0;
	vec2 n = clamp(floor(q), vec2(0.0), vec2(3.0));
	vec2 uv = (clamp(q - n, 0.0, 1.0) - 0.5) * painted_box.w + 0.5;
	// slopes of the place, not of uv, which jumps at a border
	return textureGrad(tiles, vec3(uv, n.x + n.y * 4.0), dFdx(q) * painted_box.w, dFdy(q) * painted_box.w).rgb;
}
