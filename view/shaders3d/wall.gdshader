shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bump : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray caps : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float facets = 0.0; // how hewn it looks
uniform float deep = -7.0;
uniform float sinks = 1.0; // 1: what is low fades into the dark

varying vec3 at;
varying vec4 kind; // height above the foot, how much of the ground above lies on it, upper ground, rock

void vertex() {
	at = VERTEX;
	kind = COLOR;
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec2 n = texture(bump, UV).rg * 2.0 - 1.0;
	vec3 wide = texture(skin, UV * 0.23 + 0.4).rgb;
	vec3 flat_n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	flat_n *= sign(dot(flat_n, NORMAL));
	NORMAL = normalize(mix(NORMAL, flat_n, facets));
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), up) + vec3(1e-4, 0.0, 0.0));
	vec3 rise = cross(up, side);
	vec3 lit = normalize(up + (side * n.x + rise * n.y) * 1.1);
	vec3 a = c.rgb * (0.75 + wide * 0.9);
	// what lies on the ground above lies on the ledges too
	float layer = kind.a > 0.5 ? 4.0 : (kind.b > 0.5 ? 1.0 : 0.0);
	vec4 cap = texture(caps, vec3(at.xz / 7.0, layer));
	float on = smoothstep(0.55, 0.85, up.y * mix(0.4, 0.72, kind.a) + kind.g * 0.6 + (cap.a - c.a) * 0.3);
	a = mix(a, cap.rgb, on);
	a *= mix(0.42, 1.0, smoothstep(0.0, 1.0, kind.r)); // the foot stands in shade
	a *= 1.0 + mix(0.45, 0.12, kind.a) * smoothstep(0.25, 0.8, up.y) * smoothstep(0.02, 0.2, kind.g) * (1.0 - on); // a worn lip
	a = mix(a, void_col, sinks * smoothstep(-0.8, deep * 0.8, at.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(lit, 0.0)).xyz);
	ALBEDO = fogged(a, at.xz);
	ROUGHNESS = 0.92;
	SPECULAR = 0.15 * fog_at(at.xz).r;
}
