shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

// layers: 0 low, 1 high, 2 patch, 3 pad, 4 rock
uniform sampler2DArray skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray bump : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D splat : filter_linear, repeat_disable; // patch, pad, shade, rubble
uniform vec2 splat_from;
uniform vec2 splat_size;
uniform vec3 tint_low = vec3(1.0);
uniform vec3 tint_high = vec3(1.0);
uniform float gloss = 0.1;

varying vec3 at;
varying vec2 kind; // high ground, rock

void vertex() {
	at = VERTEX;
	kind = COLOR.rg;
}

void fragment() {
	vec2 p = at.xz;
	vec4 s = texture(splat, (p - splat_from) / splat_size);
	vec2 uv = p / 7.0;
	vec4 c0 = texture(skin, vec3(uv, 0.0));
	vec4 c1 = texture(skin, vec3(uv.yx * 0.93, 1.0));
	vec4 c2 = texture(skin, vec3(uv * 1.17 + 0.3, 2.0));
	vec4 c3 = texture(skin, vec3(p / 8.0, 3.0));
	vec4 c4 = texture(skin, vec3(uv * 0.8, 4.0));
	// broad stains keep the tiles from showing
	float broad = texture(skin, vec3(p / 53.0, 2.0)).a * 0.6 + texture(skin, vec3(p.yx / 31.0, 4.0)).a * 0.4;
	float hi = smoothstep(0.35, 0.65, kind.x + (c1.a - c0.a) * 0.35);
	float rubble = max(kind.y, s.a);
	// each layer fills the hollows of the one below first
	float w4 = smoothstep(0.42, 0.62, rubble + (c4.a - 0.5) * 0.5);
	float w2 = smoothstep(0.4, 0.62, s.r + (c2.a - mix(c0.a, c1.a, hi)) * 0.45 + (broad - 0.5) * 0.5) * (1.0 - w4);
	float w3 = smoothstep(0.42, 0.55, s.g + (c3.a - 0.55) * 0.35 + (broad - 0.5) * 0.45) * (1.0 - w4);
	vec3 c = mix(c0.rgb * tint_low, c1.rgb * tint_high, hi);
	c = mix(c, c2.rgb, w2);
	c = mix(c, c3.rgb, w3);
	c = mix(c, c4.rgb, w4);
	c *= 0.72 + broad * 0.56;
	c *= 1.0 - s.b * 0.62;
	vec2 n = mix(texture(bump, vec3(uv, 0.0)).rg, texture(bump, vec3(uv.yx * 0.93, 1.0)).gr, hi) * 2.0 - 1.0;
	n = mix(n, texture(bump, vec3(uv * 1.17 + 0.3, 2.0)).rg * 2.0 - 1.0, w2);
	n = mix(n, texture(bump, vec3(p / 8.0, 3.0)).rg * 2.0 - 1.0, w3);
	n = mix(n, texture(bump, vec3(uv * 0.8, 4.0)).rg * 2.0 - 1.0, w4);
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	up = normalize(up + vec3(n.x, 0.0, -n.y) * 1.15);
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	ALBEDO = fogged(c, p);
	ROUGHNESS = mix(0.95, 0.5, w3 * gloss * 4.0);
	SPECULAR = mix(0.12, 0.5, w3 * gloss * 4.0) * fog_at(p).r;
}
