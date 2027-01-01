shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"
#include "painted_near.gdshaderinc"

// a stone of the ground, painted as tools/hd_map/painted/drawn.py does: UV2.x is how far one is from its edge, NORMAL.xz the way out of it
uniform sampler2D sheet : filter_linear_mipmap_anisotropic, repeat_disable;
const vec2 SUN = vec2(-0.81, 0.58);
const vec3 MOSS = vec3(0.314, 0.408, 0.247);
varying vec3 at;
varying vec2 out_;

void vertex() {
	at = VERTEX;
	out_ = NORMAL.xz;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	float d = UV2.x;
	float px = max(fwidth(d), 0.0005);
	float sun = length(out_) > 0.01 ? dot(normalize(out_), SUN) : 0.0;
	sun *= mix(1.0, -0.8, step(0.5, UV2.y)); // sunk: shade falls in on the side of the sun
	vec4 s = texture(sheet, UV);
	vec3 t = COLOR.rgb;
	t *= 1.0 + (s.b - 0.5) * 0.50;
	float rim = smoothstep(0.165, 0.060, d);
	t *= mix(vec3(1.0), vec3(0.66, 0.74, 0.82), rim * smoothstep(0.15, 0.85, -sun));
	t *= mix(vec3(1.0), vec3(1.24, 1.20, 1.06), rim * smoothstep(0.15, 0.80, sun));
	t = mix(t, MOSS * (0.72 + 0.42 * s.a), smoothstep(0.30, 0.55, s.a));
	float edge = smoothstep(0.050 + px, 0.050 - px, d) * smoothstep(0.014 - px, 0.014 + px, d);
	t *= mix(vec3(1.0), vec3(1.34, 1.30, 1.14), edge * smoothstep(0.20, 0.70, sun));
	t *= mix(vec3(1.0), vec3(0.72, 0.78, 0.86), edge * smoothstep(0.20, 0.70, -sun));
	t *= mix(vec3(1.0), vec3(1.30, 1.27, 1.14), s.g * 0.85);
	t *= mix(vec3(1.0), vec3(0.46, 0.54, 0.58), s.r * 0.90);
	t *= mix(vec3(1.0), vec3(0.50, 0.55, 0.60), smoothstep(0.014 + px, 0.014 - px, d) * 0.85); // ink
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(as_ground(min(t, vec3(1.0)) * light_on(at.xz)), at.xz, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
