// The painted ground: 4 x 4 pictures of 48 cells in one array (tools/hd_map/painted/ground.py), each with a rim of its neighbours'
// dots, so that one read does it and no border shows.
uniform sampler2DArray tiles : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
const vec2 TILES_FROM = vec2(-8.0, -16.0);
const float TILES_SIDE = 48.0;
const float TILES_DOTS = 2016.0 / 2048.0; // of a picture, without its rim

vec3 painted_ground(vec2 p) {
	vec2 q = (p - TILES_FROM) / TILES_SIDE;
	vec2 n = clamp(floor(q), vec2(0.0), vec2(3.0));
	vec2 uv = (clamp(q - n, 0.0, 1.0) - 0.5) * TILES_DOTS + 0.5;
	// slopes of the place, not of uv, which jumps at a border
	return textureGrad(tiles, vec3(uv, n.x + n.y * 4.0), dFdx(q) * TILES_DOTS, dFdy(q) * TILES_DOTS).rgb;
}
