// The night over the moor, as water and wet ground show it, and the shadows its clouds draw over the land.
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable; // four fields of soft noise
uniform vec3 night_col : source_color = vec3(0.085, 0.145, 0.19);
uniform vec3 cloud_col : source_color = vec3(0.27, 0.37, 0.44);

vec3 night(vec2 p, vec2 n, float time) {
	float c = texture(clouds, p / 46.0 + n + vec2(time * 0.0016, 0.0)).r;
	float d = texture(clouds, p / 17.0 + n * 1.7 + vec2(time * 0.0030, time * 0.0008)).g;
	return mix(night_col, cloud_col, smoothstep(0.30, 0.95, c * 0.55 + d * 0.48)) * 0.62;
}

float drift_at(vec2 p, float time) {
	return mix(0.80, 1.10, smoothstep(0.35, 0.65, textureLod(clouds, p / 70.0 + vec2(time * 0.0045, time * 0.0015), 2.0).b));
}
