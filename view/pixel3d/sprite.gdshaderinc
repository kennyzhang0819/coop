// An instance is not a transform but what the shaders of a sprite need to know (`add` in batch.gd):
// [0] width, height, 1 or -1 when mirrored    [1] left edge, texels under the foot, metres in the air
// [2] radius of its mark (+100 a building, +200 a flyer, +20 who stands behind a giant), how far it has fallen over in radians, how far it is pulled to the camera
// [3] the foot, on the ground
// COLOR owner's colour, how solid    INSTANCE_CUSTOM place in the atlas, state, metres from the foot back to its middle
// state: 0 to 1 flashes white, -1 to 0 is gone from the top down, 2 is light and takes none, 3 charred, 4 frozen in time,
// 5 a mirage, 6 under the pointer; below -2 as -1 to 0, but from the bottom up as it is built
#include "texel.gdshaderinc"
uniform sampler2D color_map : source_color, filter_nearest, repeat_disable;
uniform sampler2D normal_map : filter_nearest, repeat_disable;
#define ROWS 4.0
