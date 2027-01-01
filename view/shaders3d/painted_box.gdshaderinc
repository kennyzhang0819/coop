// Where the pictures of a land lie: first cell (xy), how many cells they cover together, and how much of each is its own, without the
// rim of its neighbours'. Set for every material by view/hd_painted/painted.gd; land.gd, `box_of`.
#ifndef PAINTED_BOX
#define PAINTED_BOX
uniform vec4 painted_box = vec4(-8.0, -16.0, 192.0, 0.984375);
#endif
