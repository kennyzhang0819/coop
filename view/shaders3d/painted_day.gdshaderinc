// The light of the day where a thing stands: a small picture of the whole land (tools/hd_map/painted/light.py; view/hd_painted/land.gd, `day`),
// laid on the ground, which has only shade in its own pictures, and on all that lies or stands there.
#ifndef PAINTED_DAY
#define PAINTED_DAY
uniform sampler2D day : filter_linear, repeat_disable; // half of it is 1
uniform float has_day = 0.0;
#include "painted_box.gdshaderinc"

// In the painter's own colours (sRGB), as the ground takes it.
vec3 day_on(vec2 p) {
	return mix(vec3(1.0), textureLod(day, (p - painted_box.xy) / painted_box.z, 0.0).rgb * 2.0, has_day);
}

// For what stands up; what is high up stands more in the open.
vec3 day_at(vec3 p) {
	vec3 c = min(pow(day_on(p.xz), vec3(2.2)), vec3(0.80)); // a pool lights the floor; what is pale would shine in it
	return mix(vec3(1.0), c, has_day * mix(0.80, 0.50, smoothstep(2.0, 8.0, p.y)));
}

// From the painter's colours to what the picture of the ground holds of them, linear (`save` in ground.py), and back.
vec3 as_ground(vec3 c) {
	float grey = (c.r + c.g + c.b) / 3.0;
	return pow(clamp((grey + (c - grey) * 0.94) * 0.84 + 0.03, 0.0, 1.0), vec3(2.2));
}

vec3 as_painted(vec3 c) {
	c = (pow(c, vec3(1.0 / 2.2)) - 0.03) / 0.84;
	float grey = (c.r + c.g + c.b) / 3.0;
	return max(grey + (c - grey) / 0.94, vec3(0.0));
}
#endif
