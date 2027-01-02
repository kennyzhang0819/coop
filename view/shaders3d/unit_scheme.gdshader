shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_light.gdshaderinc"
// A painted unit in the two colours and the light of its commander (docs/schemes.md), else like unit_painted.gdshader. `skin` is the picture
// that tools/scheme_masks.py makes: light and shade, how much is the second colour, the light, and 1 less the player's accent; both full: cut away.

uniform sampler2D skin : filter_linear_mipmap_anisotropic;
uniform vec3 first[3] : source_color; // dark, itself, light
uniform vec3 second[3] : source_color;
uniform vec3 shines : source_color = vec3(1.0);
uniform float rim = 0.0; // a dark body catches the light of its scheme at the edge, or it is lost on dark ground
uniform float vary = 1.0; // how much a colour wanders from warm to cool, and from the feet to the head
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
varying vec3 place;
varying float open_; // how much sun the painted shade lets through

void vertex() {
	high = VERTEX.y / tall;
	place = VERTEX;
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

// A colour in the tones of the picture: 0.5 is itself, under it its own dark, over it its own light.
vec3 toned(vec3 dark, vec3 mid, vec3 bright, float t) {
	return t < 0.5 ? mix(dark, mid, smoothstep(0.10, 0.5, t)) : mix(mid, bright, smoothstep(0.5, 0.92, t));
}

void fragment() {
	vec4 c = texture(skin, UV);
	if (c.b > 0.5 && c.a < 0.5) {
		discard;
	}
	vec4 s = texture(stuff, UV);
	NORMAL_MAP = vec3(texture(bumps, UV).xy, 1.0);
	NORMAL_MAP_DEPTH = 1.5;
	float t = c.r + vary * 0.24 * (rough_noise(place.xy * 7.0 + place.z * 5.0) - 0.5) + vary * 0.28 * (smoothstep(0.05, 0.75, high) - 0.62);
	float more = smoothstep(0.38, 0.58, c.g);
	vec3 col = mix(toned(first[0], first[1], first[2], t), toned(second[0], second[1], second[2], t), more);
	float warm = rough_noise(place.zy * 4.0 + place.x * 6.0 + 9.0) - 0.5;
	col *= mix(vec3(1.0), vec3(1.0 + 0.50 * warm, 1.0 + 0.06 * warm, 1.0 - 0.50 * warm), vary);
	col = mix(col, owner * mix(0.5, 1.25, t), 1.0 - c.a);
	col = mix(col, shines * mix(0.75, 1.1, t), c.b);
	col *= mix(1.26, 1.44, smoothstep(0.45, 0.85, high)); // units are a step louder than the land, their heads most
	col = mix(vec3(paint_grey(col)) * vec3(0.66, 0.56, 0.50), col, life) * tone;
	float soot = 0.0, crumb = 0.0;
	if (charred > 0.0) {
		crumb = rough_noise(UV * 30.0);
		soot = clamp(charred * 1.7 - crumb * 0.95, 0.0, 1.0);
	}
	col = mix(col, vec3(0.030, 0.026, 0.034) + col * 0.10, soot);
	painted(col, s.r, s.g * (1.0 - soot), ALBEDO, EMISSION);
	ALBEDO *= 1.24; // and come off it on the sunny side
	float shine = s.a * mix(0.04, 1.0, life) * (1.0 - 0.8 * soot);
	ALBEDO *= 1.0 - shine;
	EMISSION = mix(EMISSION, shines * glow, shine);
	float edge = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	EMISSION += mix(second[1], shines, 0.35) * rim * 0.34 * smoothstep(0.55, 0.95, edge) * life * (1.0 - soot) * (1.0 - shine);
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
