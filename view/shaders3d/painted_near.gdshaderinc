// What lies on the drawn ground and is seen from near: the shade painted on that ground, and the light of the day there.
uniform sampler2D shades : filter_linear, repeat_disable;
#include "painted_day.gdshaderinc"

vec3 light_on(vec2 p) {
	return textureLod(shades, (p - painted_box.xy) / painted_box.z, 0.0).rgb * day_on(p);
}
