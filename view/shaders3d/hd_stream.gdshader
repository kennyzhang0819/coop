shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

// molten iron falling: it reaches down as `flow` rises to 1, and breaks off at the top as `ends` does
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform float tall = 2.0;
uniform float flow = 0.0;
uniform float ends = 0.0;
varying vec3 at;
varying float down;

void vertex() {
	down = 0.5 - VERTEX.y / tall;
	float w = (0.75 + 0.35 * sin(down * 9.0 - TIME * 11.0) * down) * (1.0 - 0.35 * down);
	VERTEX.xz *= w;
	VERTEX.x += 0.10 * down * (1.0 - down);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (down > flow * 1.05 || down < ends) {
		discard;
	}
	float n = texture(grain, vec2(at.x + at.z, at.y * 0.35 + TIME * 1.3) * 0.7).a;
	ALBEDO = fogged(mix(vec3(1.5, 0.30, 0.04), vec3(2.6, 1.35, 0.42), smoothstep(0.25, 0.7, n)), at.xz);
}
