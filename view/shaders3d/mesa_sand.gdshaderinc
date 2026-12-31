// Sand lying on what is level and climbing up its foot, for all pieces of the mesa: so they stand in the land, not on it.
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D sand : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D stains : filter_linear_mipmap, repeat_enable; // the ground's own broad ones
uniform sampler2D heights : filter_linear, repeat_disable; // of the land, a texel a node
uniform sampler2D tints : filter_linear, repeat_disable; // what tone a part of the map has
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform float bright = 0.80;
uniform float calm = 0.6; // of the ground
varying vec3 at;
varying float over; // metres above the land
varying vec3 tint;

#define STAND(v) at = v; over = v.y - textureLod(heights, (v.xz - lies_from) / lies_size, 0.0).r; tint = tint_at(v);

vec3 tint_at(vec3 v) {
	float k = sin(v.x * 0.11 + 1.3) * sin(v.z * 0.13 + 0.4);
	return bright * mix(vec3(0.95, 0.96, 1.01), vec3(1.05, 1.0, 0.95), 0.5 + 0.5 * k) * textureLod(tints, (v.xz - lies_from) / lies_size, 0.0).rgb * 2.0;
}

float foot_of(float o, float s) {
	return smoothstep(0.62, 0.02, o + (s - 0.5) * 0.55) * smoothstep(-1.5, -0.6, o + 0.9);
}

vec3 sanded(vec3 c, vec3 up, float may, vec3 at_, float over_, out float lies) {
	vec4 s = texture(sand, (at_.xz + 0.3 * at_.zx * vec2(1.0, -1.0)) / 9.0); // laid as the ground's own
	float level = smoothstep(0.48, 0.80, up.y + (s.a - 0.5) * 0.25);
	float foot = foot_of(over_, s.a);
	lies = clamp(max(level * 0.93, foot * 0.9), 0.0, 1.0) * may;
	vec3 broad = mix(vec3(0.76, 0.75, 0.80), vec3(1.08, 1.02, 0.95), smoothstep(0.25, 0.75, texture(stains, at_.xz / 71.0).a));
	return mix(c, s.rgb * calm * broad * texture(tints, (at_.xz - lies_from) / lies_size).rgb * 2.0, lies);
}
