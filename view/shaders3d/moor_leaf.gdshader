shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
#include "fog.gdshaderinc"

// painted cards, cut out: leaves, grass, reeds. Their normals are the mass', so that a crown takes light as one. COLOR: tint, how much it sways
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float glow = 0.55; // light that comes through
varying vec3 at;
varying vec3 up;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float s = clamp(at.y - o.y, 0.0, 2.2) * 0.035 * COLOR.a;
	float gust = 0.6 + 0.4 * sin(TIME * 0.37 + o.x * 0.05);
	vec3 d = vec3(sin(TIME * 1.1 + at.x * 0.8 + at.z * 0.5), 0.35 * sin(TIME * 1.9 + at.x * 2.0), 0.6 * sin(TIME * 0.9 + at.z)) * s * gust;
	VERTEX += (transpose(mat3(MODEL_MATRIX)) * d) / max(0.05, dot(MODEL_MATRIX[1].xyz, MODEL_MATRIX[1].xyz));
	up = NORMAL;
}

void fragment() {
	vec4 c = texture(skin, UV);
	float far = max(0.0, textureQueryLod(skin, UV).x);
	ALPHA = clamp(c.a * (1.0 + far * 0.28), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.46;
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(up, 0.0)).xyz);
	vec3 a = c.rgb * COLOR.rgb * (1.15 + 0.55 * clamp(normalize(up).y, 0.0, 1.0));
	ALBEDO = fogged(a, at.xz);
	BACKLIGHT = a * glow;
	ROUGHNESS = 0.8;
	SPECULAR = 0.15;
}
