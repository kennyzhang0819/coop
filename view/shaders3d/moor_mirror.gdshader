shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

// what stands by the water once more, upside down under it: its reflection, seen through the water
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_disable;
uniform float cut = 0.0; // 1 for painted cards
uniform float level = -0.75;
varying vec3 at;
varying float lit;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	lit = 0.30 + 0.30 * clamp(-n.y * 0.5 + 0.5, 0.0, 1.0) + 0.45 * max(0.0, dot(n, normalize(vec3(-0.7, -0.8, 0.45))));
	float deep = level - at.y;
	VERTEX += transpose(mat3(MODEL_MATRIX)) * vec3(sin(at.y * 5.0 + TIME * 1.1 + at.x) * 0.05 * smoothstep(0.0, 1.2, deep), 0.0, 0.0);
}

void fragment() {
	if (at.y > level) {
		discard;
	}
	vec4 c = texture(skin, UV);
	if (cut > 0.5 && c.a < 0.45) {
		discard;
	}
	ALBEDO = fogged(c.rgb * COLOR.rgb * lit * vec3(0.50, 0.60, 0.68), at.xz);
}
