shader_type spatial;
// Units of tools/models_hd: one surface, three pictures. See docs/art-units.md.

uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic; // colour, a = where the owner's goes
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D stuff : filter_linear_mipmap_anisotropic; // shade, rough, over 0.5 metal and under it how much light comes through, light
uniform vec3 owner : source_color = vec3(0.18, 0.5, 0.94);
uniform float tone = 1.0;
uniform float glow = 1.35;
instance uniform float life = 1.0; // to 0 as it withers, set by units3d.gd
instance uniform float charred = 0.0; // burnt: 0 to 1, set by fx_hd.gd

// There are no reflections on the board, and metal without any is black: a sky, a horizon and the ground.
vec3 around(vec3 d, float rough) {
	float soft = mix(0.08, 0.7, rough);
	vec3 c = mix(vec3(0.10, 0.09, 0.09), vec3(0.34, 0.40, 0.52), smoothstep(-soft, soft, d.y));
	return c + vec3(1.0, 0.93, 0.8) * 0.8 * smoothstep(0.86 - soft * 0.7, 1.0, dot(d, normalize(vec3(0.45, 0.75, 0.5)))) * (1.0 - rough * 0.7);
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 s = texture(stuff, UV);
	vec2 b = texture(bumps, UV).xy;
	vec2 xy = b * 2.0 - 1.0;
	NORMAL_MAP = vec3(b, 0.5 + 0.5 * sqrt(max(1.0 - dot(xy, xy), 0.0)));
	float grey = dot(owner, vec3(0.3, 0.6, 0.1));
	vec3 mine = c.rgb * max(mix(vec3(grey), owner, 1.5), vec3(0.0)) * 1.45 + pow(c.rgb, vec3(3.0)) * 0.05;
	vec3 col = mix(c.rgb, mine, c.a);
	col = mix(vec3(dot(col, vec3(0.3, 0.6, 0.1))) * vec3(0.62, 0.52, 0.42), col, life);
	col = mix(col, vec3(0.012, 0.010, 0.009) + col * 0.07, charred);
	ALBEDO = col * tone * 1.18 * (1.0 - s.a) + col * 0.35 * s.a * (1.0 - life); // what shone goes dark, not black
	s.a *= mix(0.04, 1.0, life);
	ROUGHNESS = s.g;
	float metal = max(s.b - 0.51, 0.0) * 2.04;
	float thin = max(0.49 - s.b, 0.0) * 2.04;
	METALLIC = metal * 0.6;
	BACKLIGHT = ALBEDO * thin * 1.4;
	SPECULAR = 0.45;
	AO = s.r;
	AO_LIGHT_AFFECT = 0.35;
	vec3 n = normalize(TANGENT * xy.x + BINORMAL * xy.y + NORMAL * max(NORMAL_MAP.z * 2.0 - 1.0, 0.2));
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz;
	float edge = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 4.0);
	vec3 shine = around(r, s.g) * mix(vec3(0.05 + 0.25 * edge), col * 1.1, metal);
	EMISSION = c.rgb * s.a * glow + shine * s.r * (1.0 - 0.55 * c.a) * (1.0 - s.a) * tone * 0.8;
	if (charred > 0.0) { // coals in the folds, that go out
		float coal = smoothstep(0.75, 0.35, s.r + 0.35 * c.g) * charred * (1.0 - 0.8 * charred);
		EMISSION = EMISSION * (1.0 - 0.85 * charred) + vec3(2.6, 0.55, 0.07) * coal;
	}
}
