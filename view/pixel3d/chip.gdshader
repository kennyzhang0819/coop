shader_type spatial;
render_mode skip_vertex_transform, specular_disabled, cull_disabled;
#include "texel.gdshaderinc"
// Debris as squares of a few texels that fly, bounce once, lie and go. The same numbers as fx_chip.gdshader.

uniform float now = 0.0;
varying flat vec4 tint;
varying flat vec3 mid;

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	float p = age / max(INSTANCE_CUSTOM.y, 0.001);
	mid = vec3(0.0);
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 way = MODEL_MATRIX[0].xyz, size = MODEL_MATRIX[1].xyz, more = MODEL_MATRIX[2].xyz, o = MODEL_MATRIX[3].xyz;
		float h = max(0.0, o.y - size.y);
		float lands = (way.y + sqrt(max(0.0, way.y * way.y + 2.0 * size.z * h))) / size.z;
		float t = min(age, lands);
		vec3 at = o + way * t - vec3(0.0, 0.5 * size.z * t * t, 0.0);
		float hop = clamp((age - lands) / 0.28, 0.0, 1.0);
		at += vec3(way.x, 0.0, way.z) * 0.10 * hop;
		at.y += sin(hop * 3.1416) * 0.16;
		mid = at;
		// one to four texels, wide and high by turns as it tumbles
		vec2 s = clamp(floor(vec2(size.x * more.x, size.x) / T * 0.9 + 0.5), 1.0, 5.0);
		if (fract(INSTANCE_CUSTOM.w * 7.0 + min(age, lands) * more.y * 0.4) > 0.5) {
			s = s.yx;
		}
		float shade = 0.7 + 0.6 * step(0.5, fract(INSTANCE_CUSTOM.w * 13.0 + min(age, lands) * more.y * 0.55));
		tint = vec4(pow(COLOR.rgb, vec3(2.2)) * shade, COLOR.a * smoothstep(0.5, 0.0, p));
		vec3 v = (VIEW_MATRIX * vec4(at, 1.0)).xyz + vec3((VERTEX.xy) * s * T, 0.0);
		v.y += s.y * T * 0.5;
		v *= 1.0 - 0.1 / length(v);
		VERTEX = p > 0.8 && fract(INSTANCE_CUSTOM.w * 31.0) < (p - 0.8) * 5.0 ? vec3(0.0, 0.0, 1000.0) : v;
	}
	NORMAL = vec3(0.0, 0.6, 0.8);
}

void fragment() {
	ALBEDO = fogged(tint.rgb, mid.xz);
	EMISSION = vec3(1.0, 0.42, 0.08) * tint.a * 1.2;
	ROUGHNESS = 1.0;
}
