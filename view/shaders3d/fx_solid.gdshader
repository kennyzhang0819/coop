shader_type spatial;
render_mode specular_schlick_ggx;
// Solid things placed anew each frame: eggs, buds, loads, thorns of a wall, pods.
// The transform is one. custom: beat, kind (0 plain, 1 egg, 2 crystal, 3 ghost of light), seed, 0

uniform float now = 0.0;
varying flat vec4 kind;
varying float up;

void vertex() {
	kind = INSTANCE_CUSTOM;
	up = VERTEX.y;
	if (kind.y > 0.5 && kind.y < 1.5) {
		VERTEX *= 1.0 + 0.05 * sin(now * 5.0 + kind.z * 6.0 + VERTEX.y * 3.0) * vec3(1.0, -0.6, 1.0);
	}
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	vec3 c = COLOR.rgb;
	ROUGHNESS = 0.75;
	SPECULAR = 0.3;
	if (kind.y > 0.5 && kind.y < 1.5) {
		c = mix(c * 0.45, c, clamp(up * 0.8 + 0.5, 0.0, 1.0));
		EMISSION = COLOR.rgb * (rim * 0.5 + 0.16 * (0.5 + 0.5 * sin(now * 5.0 + kind.z * 6.0)));
		ROUGHNESS = 0.3;
		SPECULAR = 0.6;
	} else if (kind.y > 1.5) {
		EMISSION = COLOR.rgb * (0.35 + rim * 0.6);
		ROUGHNESS = 0.2;
	}
	ALBEDO = c;
}
