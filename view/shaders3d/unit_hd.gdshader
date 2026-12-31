shader_type spatial;
// Units of tools/models_hd: one surface, three pictures. See docs/art-units.md.

uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic; // colour, a = where the owner's goes
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D stuff : filter_linear_mipmap_anisotropic; // shade, rough, metal, light
uniform vec3 owner : source_color = vec3(0.18, 0.5, 0.94);
uniform float tone = 1.0;
uniform float glow = 1.35;

// There are no reflections on the board, and metal without any is black: a sky, a horizon and the ground.
vec3 around(vec3 d, float rough) {
	float soft = mix(0.08, 0.7, rough);
	vec3 c = mix(vec3(0.10, 0.09, 0.09), vec3(0.34, 0.40, 0.52), smoothstep(-soft, soft, d.y));
	return c + vec3(1.0, 0.93, 0.8) * 0.8 * smoothstep(0.86 - soft * 0.7, 1.0, dot(d, normalize(vec3(0.45, 0.75, 0.5)))) * (1.0 - rough * 0.7);
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 s = texture(stuff, UV);
	NORMAL_MAP = texture(bumps, UV).xyz;
	float grey = dot(owner, vec3(0.3, 0.6, 0.1));
	vec3 mine = c.rgb * max(mix(vec3(grey), owner, 1.25), vec3(0.0)) * 1.45 + pow(c.rgb, vec3(3.0)) * 0.05;
	ALBEDO = mix(c.rgb, mine, c.a) * tone * 1.18 * (1.0 - s.a);
	ROUGHNESS = s.g;
	METALLIC = s.b * 0.6;
	SPECULAR = 0.45;
	AO = s.r;
	AO_LIGHT_AFFECT = 0.35;
	vec3 n = normalize(TANGENT * (NORMAL_MAP.x * 2.0 - 1.0) + BINORMAL * (NORMAL_MAP.y * 2.0 - 1.0) + NORMAL * max(NORMAL_MAP.z * 2.0 - 1.0, 0.2));
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz;
	float edge = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 4.0);
	vec3 shine = around(r, s.g) * mix(vec3(0.05 + 0.25 * edge), mix(c.rgb, mine, c.a) * 1.1, s.b);
	EMISSION = c.rgb * s.a * glow + shine * s.r * (1.0 - s.a) * tone * 0.8;
}
