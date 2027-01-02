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
	float crack = smoothstep(0.045, 0.0, abs(fine - 0.5)) * smoothstep(0.30, 0.55, n);
	float ember = crack * hot * smoothstep(reach * 0.9, reach * 0.2, d) * (0.75 + 0.25 * sin(TIME * 2.3 + n * 20.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c * light_here * 1.25, at.xz, 1.0, ALBEDO, EMISSION);
	EMISSION += fogged(vivid(vec3(1.0, 0.30, 0.05)) * ember * 1.3, at.xz);
	ALPHA = soot * mix(0.72, 0.93, ash) * smoothstep(0.0, 0.1, there);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
