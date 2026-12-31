// The height of the land at a place, from a picture with a texel per node (view/fx3d.gd writes it).
uniform sampler2D heights : filter_linear, repeat_disable;
uniform vec4 heights_at; // from, size in metres

float land_y(vec2 p) {
	return textureLod(heights, (p - heights_at.xy) / heights_at.zw, 0.0).r;
}
