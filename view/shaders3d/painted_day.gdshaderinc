// The light of the day where a thing stands, as it lies on the drawn ground there (day.webp of tools/hd_map/painted/ground.py): cool,
// or warm in the pools. What is high up stands more in the open.
uniform sampler2D day : filter_linear, repeat_disable;
uniform float has_day = 0.0;
const vec2 DAY_FROM = vec2(-8.0, -16.0);
const float DAY_SIDE = 192.0;

vec3 day_at(vec3 p) {
	vec3 c = pow(textureLod(day, (p.xz - DAY_FROM) / DAY_SIDE, 0.0).rgb * 2.0, vec3(2.2));
	c = min(c, vec3(0.80)); // a pool lights the floor; what is pale would shine in it
	return mix(vec3(1.0), c, has_day * mix(0.80, 0.50, smoothstep(2.0, 8.0, p.y)));
}
