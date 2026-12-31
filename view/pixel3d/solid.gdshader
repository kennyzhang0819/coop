shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled;
// Eggs, buds, loads and thorns as drawings of a few texels. The same numbers as fx_solid.gdshader, on a square.

uniform float now = 0.0;
uniform float gem = 0.0; // 1: cut stones, 0: round things
uniform float px = 2.0;
uniform vec2 grid = vec2(0.0);
varying flat vec4 kind;
varying flat vec3 tint;

void vertex() {
	kind = INSTANCE_CUSTOM;
	tint = pow(COLOR.rgb, vec3(2.2));
	vec2 s = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz)) * (gem > 0.5 ? vec2(0.85, 1.3) : vec2(1.15, 1.5));
	vec3 up = (VIEW_MATRIX * vec4(normalize(MODEL_MATRIX[1].xyz), 0.0)).xyz;
	vec2 u = length(up.xy) > 0.05 ? normalize(up.xy) : vec2(0.0, 1.0);
	vec3 v = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0)).xyz;
	v.xy += u * VERTEX.y * s.y + vec2(u.y, -u.x) * VERTEX.x * s.x;
	VERTEX = v * (1.0 - 0.4 / length(v));
}

void fragment() {
	vec2 cell = floor((FRAGCOORD.xy - grid) / px);
	vec2 off = (cell + 0.5) * px + grid - FRAGCOORD.xy;
	vec2 q = (UV + dFdx(UV) * off.x + dFdy(UV) * off.y) * 2.0 - 1.0;
	float edge = gem > 0.5 ? max(abs(q.x) * 1.5 + abs(q.y + 0.1) * 0.75, abs(q.y)) : length(q * vec2(1.0, 1.0 - q.y * 0.12));
	if (edge > 1.0) {
		discard;
	}
	float lit = gem > 0.5 ? (q.x < 0.0 ? 1.25 : 0.6) : 0.55 + 0.75 * clamp(0.5 - q.x * 0.5 - q.y * 0.6, 0.0, 1.0);
	lit = floor(lit * 4.0 + 0.5) / 4.0;
	vec3 c = tint * lit;
	if (gem > 0.5) {
		c += abs(q.x) < 0.14 && q.y < 0.3 ? tint * 0.9 + 0.12 : vec3(0.0);
	} else if (kind.y > 0.5 && kind.y < 1.5) {
		c += vec3(0.9, 0.3, 0.04) * step(0.8, fract(q.y * 1.7 + sin(q.x * 4.0) * 0.3 + kind.z)) * (0.4 + 0.3 * sin(now * 5.0));
	}
	float rim = px * max(length(dFdx(UV)), length(dFdy(UV))) * 2.4;
	ALBEDO = edge > 1.0 - rim ? tint * 0.12 : c;
}
