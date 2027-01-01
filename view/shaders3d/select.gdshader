shader_type spatial;
// Where rings meet, only the outline of them all is drawn: select_in.gdshader has marked what lies inside.
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
stencil_mode read, compare_not_equal, 1;
#include "select.gdshaderinc"
