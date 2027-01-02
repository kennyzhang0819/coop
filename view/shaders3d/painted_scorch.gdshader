shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, depth_draw_never;
#include "painted_mist.gdshaderinc"
#include "painted_day.gdshaderinc"

// burnt ground round what broke (view/hd_painted/gate.gd): soot in tongues outwards, ash within, embers while it is hot
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
instance uniform float there = 0.0; // 0 to 1, it spreads from its middle
instance uniform float hot = 0.0;
varying vec3 at;
varying vec2 p;
varying vec3 light_here;
varying float own;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	p = UV * 2.0 - 1.0;
	own = fract(MODEL_MATRIX[3].x * 0.37 + MODEL_MATRIX[3].z * 0.71) * 6.28;
	light_here = day_at(at);
	vec3 seen_ = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(seen_ * (1.0 - 0.06 / max(length(seen_), 1.0)), 1.0); // over the stones of the ground
}

void fragment() {
	float a = atan(p.y, p.x) + own;
	float n = texture(clouds, at.xz * 0.045 + own).r;
	float fine = texture(clouds, at.xz * 0.17).r;
	float tongues = 0.10 * sin(a * 5.0 + own) + 0.07 * sin(a * 11.0 + own * 3.0) + 0.05 * sin(a * 23.0);
	float d = length(p) + tongues * smoothstep(0.2, 0.8, length(p)) + (n - 0.5) * 0.55;
	float reach = there * 0.86;
	float soot = smoothstep(reach, reach - 0.34, d);
	float ash = smoothstep(reach * 0.58, reach * 0.30, d + (fine - 0.5) * 0.5);
	vec3 c = mix(vec3(0.020, 0.016, 0.018), vec3(0.085, 0.078, 0.076), ash * smoothstep(0.42, 0.62, fine));
	vec2 cell = floor(at.xz * 2.4); // embers: small and single, never a red floor, which means danger
	vec3 dice = fract(sin(vec3(dot(cell, vec2(12.9, 78.2)), dot(cell, vec2(39.3, 11.1)), dot(cell, vec2(73.1, 52.2)))) * 43758.5);
	float ember = smoothstep(0.17, 0.06, length(fract(at.xz * 2.4) - 0.25 - 0.5 * dice.xy) / (0.5 + dice.z)) * step(0.72, fract(dice.x * 7.0 + dice.y));
	ember *= hot * smoothstep(reach * 0.8, reach * 0.3, d) * (0.6 + 0.4 * sin(TIME * (1.5 + dice.z * 2.0) + dice.x * 6.28));
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c * light_here * 1.25, at.xz, 1.0, ALBEDO, EMISSION);
	EMISSION += fogged(vivid(vec3(1.0, 0.30, 0.05)) * ember, at.xz);
	ALPHA = soot * mix(0.72, 0.93, ash) * smoothstep(0.0, 0.1, there);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
