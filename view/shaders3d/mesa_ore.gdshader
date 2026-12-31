shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

// the mesa's crystal, in red stone: light gathers inside and at its foot, flaws shift with the eye. COLOR: own number, how far up, rock
uniform vec3 deep_col : source_color = vec3(0.01, 0.10, 0.42);
uniform vec3 body_col : source_color = vec3(0.05, 0.42, 0.95);
uniform vec3 core_col : source_color = vec3(0.55, 0.95, 1.0);
uniform sampler2D flaws : filter_linear_mipmap, repeat_enable;
varying vec3 at;
varying vec3 own;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	own = COLOR.rgb;
}

void fragment() {
	if (own.b > 0.5) {
		ALBEDO = fogged(mix(vec3(0.10, 0.055, 0.04), vec3(0.26, 0.15, 0.10), own.r) + body_col * 0.10 * (1.0 - own.g), at.xz);
		ROUGHNESS = 0.9;
	} else {
		float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		// look into it: along the bent ray, two layers down
		vec3 r = refract(-VIEW, NORMAL, 0.62);
		vec3 rw = (INV_VIEW_MATRIX * vec4(r, 0.0)).xyz;
		vec3 a = at + rw * 0.16, b = at + rw * 0.42;
		float f1 = texture(flaws, a.xy * 0.55 + a.zz * 0.35 + own.r * 7.0).a;
		float f2 = texture(flaws, b.zy * 0.40 + b.xx * 0.30 + own.r * 3.0).a;
		float veins = smoothstep(0.52, 0.70, f1) * 0.7 + smoothstep(0.45, 0.72, f2) * 0.8;
		float foot = pow(clamp(1.0 - own.g, 0.0, 1.0), 2.0);
		float tip = smoothstep(0.72, 1.0, own.g);
		float rim = pow(1.0 - facing, 3.0);
		vec3 c = mix(deep_col, body_col, clamp(0.05 + own.g * 0.45 + veins * 0.55 + (own.r - 0.5) * 0.35, 0.0, 1.0));
		float glint = pow(max(0.0, sin(at.x * 1.3 + at.z * 0.9 - TIME * 0.8 + own.r * 6.0)), 40.0);
		ALBEDO = fogged(c * 0.22, at.xz);
		EMISSION = fogged(c * (0.16 + 0.75 * veins * veins) + core_col * (foot * 0.42 + rim * 0.40 + tip * 0.30 + glint * 0.35 * tip) * vec3(0.55, 0.85, 1.0), at.xz);
		ROUGHNESS = 0.12;
		SPECULAR = 0.75;
	}
}
