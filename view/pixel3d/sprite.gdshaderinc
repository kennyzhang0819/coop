// An instance is not a transform but what the shaders of a sprite need to know (`add` in batch.gd):
// [0] width, height, 1 or -1 when mirrored    [1] left edge, texels under the foot, metres in the air
// [2] radius of its mark (+100 a building, +200 a flyer, +20 who stands behind a giant), how far it has fallen over in radians, how far it is pulled to the camera
// [3] the foot, on the ground
// COLOR owner's colour, how solid    INSTANCE_CUSTOM place in the atlas, state, metres from the foot back to its middle
// state: 0 to 1 flashes white, -1 to 0 is gone from the top down, 2 is light and takes none, 3 charred, 4 frozen in time,
// 5 a mirage, 6 under the pointer; below -2 as -1 to 0, but from the bottom up as it is built
#include "texel.gdshaderinc"
// The atlas, three bytes a texel (tools/pixel3d/atlas.py): 11 bits for an entry of the palette, 5 and 5 for the normal.
uniform sampler2D index_map : filter_nearest, repeat_disable; // the low 8 bits; the upper 3 and the normal's x
uniform sampler2D bump_map : filter_nearest, repeat_disable; // the normal's y
uniform sampler2D palette : source_color, filter_nearest, repeat_disable; // colours, and under them in alpha what glows

ivec2 entry_at(ivec2 p) {
	ivec2 b = ivec2(texelFetch(index_map, p, 0).rg * 255.0 + 0.5);
	return ivec2(b.r & 63, (b.r >> 6) | ((b.g & 7) << 2));
}

// Alpha 1 is the body, 0.5 its outline, 0 nothing.
vec4 color_at(ivec2 p) {
	return texelFetch(palette, entry_at(p), 0);
}

// 1 where it glows, 0.4 where it is dyed in the owner's colour.
float glow_at(ivec2 p) {
	return texelFetch(palette, entry_at(p) + ivec2(0, 32), 0).a;
}

// The normal's x and y from -1 to 1.
vec2 bump_at(ivec2 p) {
	ivec2 b = ivec2(int(texelFetch(index_map, p, 0).g * 255.0 + 0.5) >> 3, int(texelFetch(bump_map, p, 0).r * 255.0 + 0.5));
	return vec2(b - 15) / 15.94 + 0.004;
}
uniform sampler2D crowd : filter_nearest, repeat_disable; // crowd.gd: white where a body is, a pixel a texel

uniform float crowded = 0.0; // 0: there is none, and all is open

bool free_at(vec2 p) {
	return texture(crowd, p).r < 0.5;
}

// Whether the ground beside a place on the screen is open: some way from it some eight texels by seven are free.
bool open_at(vec2 uv) {
	if (crowded < 0.5) {
		return true;
	}
	vec2 one = 1.0 / vec2(textureSize(crowd, 0));
	for (int i = 0; i < 8; i++) {
		float a = float(i) * 0.7854;
		vec2 d = vec2(cos(a), sin(a)) * one, s = vec2(-sin(a), cos(a)) * 3.3 * one;
		if (free_at(uv + d * 2.5) && free_at(uv + d * 5.5) && free_at(uv + d * 8.5) && free_at(uv + d * 4.5 + s) && free_at(uv + d * 4.5 - s)
				&& free_at(uv + d * 8.0 + s) && free_at(uv + d * 8.0 - s)) {
			return true;
		}
	}
	return false;
}
#define ROWS 4.0
