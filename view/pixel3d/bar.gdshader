shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, depth_test_disabled, shadows_disabled;
#include "sprite.gdshaderinc"
// Health over whoever has lost some, in the world's texels.

varying vec2 u;
varying flat vec2 wide; // texels, health
varying flat vec3 team;

void vertex() {
	float hp = MODEL_MATRIX[2].y;
	wide = vec2(floor(clamp(mod(MODEL_MATRIX[2].x, 100.0) * 34.0, 12.0, 70.0)), hp);
	team = COLOR.rgb;
	float up = MODEL_MATRIX[0].y - MODEL_MATRIX[1].y + 2.0;
	u = vec2(VERTEX.x * (wide.x + 2.0), (1.0 - VERTEX.y) * 4.0);
	vec3 w = MODEL_MATRIX[3].xyz + vec3((VERTEX.x - 0.5) * (wide.x + 2.0) * T, MODEL_MATRIX[1].z, 0.0);
	VERTEX = (VIEW_MATRIX * vec4(hp < 0.0 ? vec3(0.0, -99.0, 0.0) : w, 1.0)).xyz + vec3(0.0, (up + VERTEX.y * 4.0) * T, 0.0);
}

void fragment() {
	vec2 q = floor(u);
	bool rim = q.x < 1.0 || q.x > wide.x || q.y < 1.0 || q.y > 2.0;
	bool full = (q.x - 0.5) / wide.x <= wide.y;
	vec3 good = mix(vec3(0.85, 0.12, 0.08), vec3(0.25, 0.8, 0.2), smoothstep(0.25, 0.6, wide.y));
	ALBEDO = rim ? vec3(0.01, 0.01, 0.02) : (full ? good * (q.y < 2.0 ? 1.0 : 0.6) : vec3(0.06, 0.04, 0.06));
	ALPHA = 1.0;
}
