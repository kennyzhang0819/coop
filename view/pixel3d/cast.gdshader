shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled;
#include "sprite.gdshaderinc"
// Only for shadows: the same sprites, turned to the sun, as tall as they are and not as tall as they are drawn.

varying flat vec4 box;
varying flat float state;
varying vec2 u;

void vertex() {
	vec2 s = MODEL_MATRIX[0].xy;
	float below = max(MODEL_MATRIX[1].y, 0.0);
	float over = max(-MODEL_MATRIX[1].y, 0.0);
	vec3 side = normalize(vec3(pix_sun.z, 0.0, -pix_sun.x));
	side *= side.x < 0.0 ? -1.0 : 1.0;
	float x = (MODEL_MATRIX[1].x + VERTEX.x * s.x) * MODEL_MATRIX[0].z;
	u = vec2(VERTEX.x, 1.0 - VERTEX.y) * s;
	vec3 w = MODEL_MATRIX[3].xyz - vec3(0.0, 0.0, INSTANCE_CUSTOM.w * 0.5) + side * x * T;
	w.y += (VERTEX.y * s.y - below + over) * T;
	box = vec4(INSTANCE_CUSTOM.xy, s);
	float st = INSTANCE_CUSTOM.z;
	state = (st > 1.5 && st < 2.5) || COLOR.a < 0.9 || abs(MODEL_MATRIX[2].y) > 0.9 ? -1.0 : min(st < -1.5 ? st + 2.0 : st, 0.0);
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
}

void fragment() {
	vec2 q = clamp(floor(u), vec2(0.0), box.zw - 1.0);
	if (any(lessThan(u, vec2(-0.5))) || any(greaterThan(u, box.zw + 0.5)) || color_at(ivec2(box.xy + q)).a < 0.75 || (state < 0.0 && q.y / box.w < -state)) {
		discard;
	}
}
