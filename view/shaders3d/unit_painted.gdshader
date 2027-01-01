shader_type spatial;
render_mode specular_disabled;
// Units of tools/models_painted: their light is in their colour already, the lamps only add a soft half. docs/painted.md

uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic; // colour, a = where the owner's goes
uniform sampler2D stuff : filter_linear_mipmap_anisotropic; // shade, rough, under 0.5 how much light comes through, light
uniform vec3 owner : source_color = vec3(0.18, 0.5, 0.94);
uniform float tone = 1.0;
uniform float glow = 1.25;
instance uniform float life = 1.0; // to 0 as it withers, set by units3d.gd
instance uniform float charred = 0.0; // burnt: 0 to 1, set by fx_hd.gd
instance uniform float coals = 0.0; // what still glows in it: comes and goes

float luck(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float rough_noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(luck(i), luck(i + vec2(1.0, 0.0)), f.x), mix(luck(i + vec2(0.0, 1.0)), luck(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 s = texture(stuff, UV);
	float grey = dot(owner, vec3(0.3, 0.6, 0.1));
	// the owner's colour takes the picture's light and shade: cooler in the dark, a little paler in the light
	vec3 dye = max(mix(vec3(grey), owner, 1.25), vec3(0.01));
	float v = dot(c.rgb, vec3(0.3, 0.6, 0.1));
	vec3 mine = dye * mix(vec3(0.80, 0.82, 1.12), vec3(1.06, 1.03, 0.97), smoothstep(0.05, 0.35, v)) * c.rgb * 1.75 + dye * 0.10 * smoothstep(0.35, 0.8, v);
	vec3 col = mix(c.rgb, mine, c.a);
	col = mix(vec3(dot(col, vec3(0.3, 0.6, 0.1))) * vec3(0.66, 0.56, 0.50), col, life);
	float soot = 0.0, crumb = 0.0;
	if (charred > 0.0) {
		crumb = rough_noise(UV * 30.0);
		soot = clamp(charred * 1.7 - crumb * 0.95, 0.0, 1.0);
	}
	col = mix(col, vec3(0.022, 0.018, 0.024) + col * 0.10, soot);
	float shine = s.a * mix(0.04, 1.0, life);
	ALBEDO = col * tone * 0.92 * (1.0 - shine * 0.9);
	ROUGHNESS = 1.0;
	AO = s.r;
	AO_LIGHT_AFFECT = 0.0;
	BACKLIGHT = ALBEDO * max(0.49 - s.b, 0.0) * 1.6;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	rim *= 0.35 + 0.65 * clamp(dot(NORMAL, up), 0.0, 1.0);
	// its own floor of cool light, so that no shade is black
	EMISSION = c.rgb * s.a * mix(0.04, 1.0, life) * glow + col * vec3(0.10, 0.115, 0.17) * tone + col * vec3(0.9, 0.95, 1.05) * rim * 0.45 * tone;
	EMISSION *= 1.0 - 0.8 * soot;
	if (soot > 0.0) {
		float hot = smoothstep(0.55, 0.8, crumb) * soot * coals;
		EMISSION += vec3(2.0, 0.45, 0.07) * hot;
	}
}

// Wrapped: the light goes round past the edge, and a shadow only halves it.
void light() {
	float l = clamp(dot(NORMAL, LIGHT) * 0.5 + 0.5, 0.0, 1.0);
	// maps have lamps of every strength; a painting must not bleach under one
	vec3 lamp = LIGHT_COLOR / PI;
	lamp *= 1.15 / (1.0 + 0.95 * max(lamp.r, max(lamp.g, lamp.b)));
	float seen = LIGHT_IS_DIRECTIONAL ? mix(0.42, 1.0, ATTENUATION) : ATTENUATION;
	DIFFUSE_LIGHT += lamp * seen * (LIGHT_IS_DIRECTIONAL ? 0.35 + 0.65 * smoothstep(0.1, 0.95, l) : l);
	float through = clamp(-dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION;
	DIFFUSE_LIGHT += lamp * BACKLIGHT * through;
}
