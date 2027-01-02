shader_type spatial;
render_mode specular_schlick_ggx;
#include "colour.gdshaderinc"
// Solid things placed anew each frame: eggs, buds, loads, thorns of a wall, pods.
// The transform is one. custom: beat, kind (0 plain, 1 egg, 2 crystal, 3 ghost of light), seed, 0

uniform float now = 0.0;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
varying flat vec4 kind;
varying float up;
varying vec3 way;

void vertex() {
	kind = INSTANCE_CUSTOM;
	up = VERTEX.y;
	way = VERTEX;
	if (kind.y > 0.5 && kind.y < 1.5) {
		VERTEX *= 1.0 + 0.05 * sin(now * 5.0 + kind.z * 6.0 + VERTEX.y * 3.0) * vec3(1.0, -0.6, 1.0);
	}
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	vec3 tint = pow(COLOR.rgb, vec3(2.2));
	vec3 c = tint;
	ROUGHNESS = 0.75;
	SPECULAR = 0.3;
	if (kind.y > 0.5 && kind.y < 1.5) {
		vec2 q = vec2(atan(way.z, way.x) / 6.2832 * 2.0, way.y * 0.7) + kind.z;
		float n = texture(grain, q).r;
		float vein = smoothstep(0.045, 0.0, abs(texture(grain, q * 0.7 + 0.3).r - 0.5));
		c = mix(c * 0.25, c, clamp(up * 0.7 + 0.45, 0.0, 1.0)) * (0.55 + 0.9 * n);
		EMISSION = vec3(0.85, 0.32, 0.05) * vein * (0.35 + 0.3 * sin(now * 5.0 + kind.z * 6.0)) + tint * rim * 0.2;
		ROUGHNESS = 0.45;
		SPECULAR = 0.4;
	} else if (kind.y > 1.5) {
		EMISSION = tint * (0.35 + rim * 0.6);
		ROUGHNESS = 0.2;
	}
	if (kind.y < 0.5) { // plates with dark seams
		c *= 0.35 + 0.65 * smoothstep(0.02, 0.06, abs(fract(up * 2.2 + 0.25) - 0.5) + 0.02) + rim * 0.4;
	}
	ALBEDO = c;
	ALBEDO = vivid(ALBEDO);
	EMISSION = vivid(EMISSION);
}
