shader_type spatial;
render_mode depth_draw_opaque, specular_schlick_ggx;
#include "fog.gdshaderinc"
#include "fx_land.gdshaderinc"
// Living ground: a thick quilt that swells and thins out into feelers at its edge.

uniform float now = 0.0;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D moss_was : filter_linear, repeat_disable;
uniform sampler2D moss_now : filter_linear, repeat_disable;
uniform float moss_mix = 1.0;
varying vec3 at;
varying float deep;

float cover(vec2 p) {
	vec2 uv = p / land, t = 0.55 / land;
	float a = 0.0;
	for (int i = 0; i < 4; i++) {
		vec2 q = uv + t * vec2(float(i & 1) * 2.0 - 1.0, float(i >> 1) * 2.0 - 1.0);
		a += mix(textureLod(moss_was, q, 0.0).r, textureLod(moss_now, q, 0.0).r, moss_mix);
	}
	return a * 0.25;
}

float bumps(vec2 p) {
	return textureLod(grain, p * 0.13, 0.0).r * 0.6 + textureLod(grain, p * 0.31 + 0.4, 0.0).r * 0.4;
}

float thick(vec2 p) {
	float n = textureLod(grain, p * 0.21, 0.0).r;
	return cover(p) - 0.42 + (n - 0.5) * 0.85 * smoothstep(1.0, 0.55, cover(p));
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float t = thick(w.xz);
	w.y = land_y(w.xz) + 0.03 + smoothstep(0.0, 0.45, t) * (0.05 + 0.12 * bumps(w.xz));
	at = w;
	deep = t;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

void fragment() {
	float t = thick(at.xz);
	if (t < 0.0) {
		discard;
	}
	float e = 0.09;
	float h0 = bumps(at.xz), hx = bumps(at.xz + vec2(e, 0.0)), hy = bumps(at.xz + vec2(0.0, e));
	float fine = texture(grain, at.xz * 0.9).r;
	float fx = texture(grain, at.xz * 0.9 + vec2(0.02, 0.0)).r - fine, fy = texture(grain, at.xz * 0.9 + vec2(0.0, 0.02)).r - fine;
	float ex = thick(at.xz + vec2(e, 0.0)) - t, ey = thick(at.xz + vec2(0.0, e)) - t;
	float lip = smoothstep(0.3, 0.0, t);
	vec3 up = normalize(vec3(-(hx - h0) * 8.0 - fx * 1.5 - ex * lip * 3.0, 1.0, -(hy - h0) * 8.0 - fy * 1.5 - ey * lip * 3.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	float vein = smoothstep(0.05, 0.0, abs(texture(grain, at.xz * 0.17 + 0.7).r - 0.5));
	vec3 c = mix(vec3(0.035, 0.052, 0.018), vec3(0.13, 0.16, 0.045), smoothstep(0.35, 0.68, h0 * 0.85 + fine * 0.15));
	c *= 0.65 + 0.7 * smoothstep(0.35, 0.65, texture(grain, at.xz * 0.035).r); // broad stains
	c = mix(c, mix(vec3(0.115, 0.034, 0.010), vec3(0.27, 0.115, 0.018), smoothstep(0.55, 1.0, vein)), smoothstep(0.0, 0.5, vein) * 0.58); // sap: rust at its banks, amber in the middle. No violet, that is the Blight's
	c = mix(c, vec3(0.3, 0.33, 0.1), smoothstep(0.12, 0.03, t) * 0.8); // young at the edge
	float beat = 0.5 + 0.5 * sin(now * 1.3 - length(at.xz) * 0.6);
	ALBEDO = fogged(c, at.xz);
	EMISSION = fogged(vec3(0.30, 0.115, 0.012) * vein * vein * beat * 0.22, at.xz);
	ROUGHNESS = mix(0.85, 0.42, smoothstep(0.5, 0.7, fine));
	SPECULAR = 0.35 * fog_at(at.xz).r;
}
