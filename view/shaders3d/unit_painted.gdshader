shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_light.gdshaderinc"
// Units of tools/models_painted: in the pictures is only what does not turn with them; sun and shade are the map's. docs/painted.md

uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic; // colour, a = where the owner's goes
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic; // the larger forms only
uniform sampler2D stuff : filter_linear_mipmap_anisotropic; // hollows, metal, under 0.5 how much light comes through, light
uniform vec3 owner : source_color = vec3(0.18, 0.5, 0.94);
uniform float tone = 1.0;
uniform float tall = 2.0; // cells: the head is louder than the feet
uniform float glow = 1.25;
instance uniform float life = 1.0; // to 0 as it withers, set by units3d.gd
instance uniform float charred = 0.0; // burnt: 0 to 1, set by fx_hd.gd
instance uniform float veins = 0.0; // a stimulant runs under the skin, set by fx_spells.gd
instance uniform float coals = 0.0; // what still glows in it: comes and goes

varying float high;
varying float open_; // how much sun the painted shade lets through

void vertex() {
	high = VERTEX.y / tall;
	open_ = paint_open((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

float luck(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float rough_noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(luck(i), luck(i + vec2(1.0, 0.0)), f.x), mix(luck(i + vec2(0.0, 1.0)), luck(i + vec2(1.0, 1.0)), f.x), f.y);
}

// The owner's colour in the picture's tones.
vec3 dyed(vec4 c) {
	float grey = paint_grey(owner);
	vec3 dye = max(mix(vec3(grey), owner, 1.25), vec3(0.01));
	return mix(c.rgb, dye * c.rgb * 2.0, c.a);
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 s = texture(stuff, UV);
	NORMAL_MAP = vec3(texture(bumps, UV).xy, 1.0);
	NORMAL_MAP_DEPTH = 1.5;
	vec3 col = dyed(c);
	col = max(mix(vec3(paint_grey(col)), col, 1.12), vec3(0.0)) * mix(1.26, 1.44, smoothstep(0.45, 0.85, high)); // units are a step louder than the land, their heads most
	col = mix(vec3(paint_grey(col)) * vec3(0.66, 0.56, 0.50), col, life) * tone;
	float soot = 0.0, crumb = 0.0;
	if (charred > 0.0) {
		crumb = rough_noise(UV * 30.0);
		soot = clamp(charred * 1.7 - crumb * 0.95, 0.0, 1.0);
	}
	col = mix(col, vec3(0.030, 0.026, 0.034) + col * 0.10, soot);
	painted_unit(col, s.r, s.g * (1.0 - soot), ALBEDO, EMISSION);
	ALBEDO *= 1.24; // and come off it on the sunny side
	float shine = s.a * mix(0.04, 1.0, life) * (1.0 - 0.8 * soot);
	ALBEDO *= 1.0 - shine;
	EMISSION = mix(EMISSION, vivid(c.rgb) * glow, shine);
	BACKLIGHT = vec3(max(0.49 - s.b, 0.0) * 2.0);
	ROUGHNESS = 1.0;
	if (veins > 0.0) {
		float run = abs(rough_noise(UV * 11.0) - 0.5), beat = 0.65 + 0.35 * sin(TIME * 11.0 - UV.y * 40.0);
		EMISSION += vec3(2.6, 0.62, 0.10) * smoothstep(0.050, 0.012, run) * smoothstep(0.45, 0.60, rough_noise(UV * 5.0 + 3.0)) * veins * beat;
		EMISSION += vec3(1.1, 0.26, 0.05) * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5) * veins;
	}
	if (soot > 0.0) {
		float hot = smoothstep(0.55, 0.8, crumb) * soot * coals;
		EMISSION += vec3(2.0, 0.45, 0.07) * hot;
	}
}

void light() {
	float seen = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? open_ : 1.0);
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, seen, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
	if (LIGHT_IS_DIRECTIONAL) { // leaves let the sun through
		DIFFUSE_LIGHT += BACKLIGHT * 0.5 * clamp(-dot(NORMAL, LIGHT), 0.0, 1.0) * seen;
	}
}
