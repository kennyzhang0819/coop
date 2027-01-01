// What lies on the drawn ground and is seen from near: the light painted on that ground, and its way of mixing (ground.py, save()).
uniform sampler2D lights : filter_linear, repeat_disable; // half of it is 1
const vec2 LIGHTS_FROM = vec2(-8.0, -16.0);
const float LIGHTS_SIDE = 192.0;

vec3 light_on(vec2 p) {
	return textureLod(lights, (p - LIGHTS_FROM) / LIGHTS_SIDE, 0.0).rgb * 2.0;
}

// From the painter's colours to what the picture of the ground holds of them, linear.
vec3 as_ground(vec3 c) {
	float grey = (c.r + c.g + c.b) / 3.0;
	return pow(clamp((grey + (c - grey) * 0.94) * 0.84 + 0.03, 0.0, 1.0), vec3(2.2));
}
