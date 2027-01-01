shader_type spatial;
// One ring by itself, over all others: who is under the pointer, who was just pointed at.
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
#include "select.gdshaderinc"
