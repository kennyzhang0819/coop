// The painted ground: 4 x 4 pictures in one array (tools/hd_map/painted/ground.py), each with a rim of its neighbours'
// dots, so that one read does it and no border shows.
uniform sampler2DArray tiles : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
#include "painted_day.gdshaderinc"

// As it is painted, without the light of the day.
vec3 bare_ground(vec2 p) {
	vec2 q = (p - painted_box.xy) / painted_box.z * 4.0;
	vec2 n = clamp(floor(q), vec2(0.0), vec2(3.0));
	vec2 uv = (clamp(q - n, 0.0, 1.0) - 0.5) * painted_box.w + 0.5;
	// slopes of the place, not of uv, which jumps at a border
	return textureGrad(tiles, vec3(uv, n.x + n.y * 4.0), dFdx(q) * painted_box.w, dFdy(q) * painted_box.w).rgb;
}

uniform float melt = 0.0; // 1 where iron runs in the ground: it lies in the picture with red and blue changed, and takes no light (foundry_ground.py)

vec3 painted_ground(vec2 p) {
	vec3 c = as_painted(bare_ground(p));
	float blue = melt * (c.b - c.r);
	vec3 hot = c.bgr;
	c.b = mix(c.b, c.r, smoothstep(0.06, 0.10, blue)); // no blue rim round it
	return as_ground(mix(c * day_on(p), hot, smoothstep(0.12, 0.20, blue)));
}
