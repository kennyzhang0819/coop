shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

// smoke, gas, mist: puffs that rise, grow and thin. INSTANCE_CUSTOM: its turn, seconds it lives, how high it rises, size;
// COLOR: tone and strength
uniform sampler2D puff : filter_linear_mipmap, repeat_disable;
uniform vec2 wind = vec2(0.5, 0.12);
varying vec3 at;
varying float age;
varying vec4 tone;
uniform float hurry = 1.0; // above 1 a puff lives only that part of its round, and all come in one burst
varying flat float pick;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	vec4 k = INSTANCE_CUSTOM;
	age = fract(TIME / k.y + k.x) * hurry;
	float s = age > 1.0 ? 0.0 : k.w * (0.45 + age * 1.3);
	float turn = k.x * 40.0 + age * (fract(k.x * 7.0) - 0.5) * 2.0;
	vec2 v = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * VERTEX.xy;
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	at = o + vec3(wind.x, 0.0, wind.y) * age * k.z * 0.6 + vec3(0.0, age * k.z, 0.0) + vec3(sin(k.x * 50.0 + age * 3.0), 0.0, cos(k.x * 31.0)) * 0.12 * k.w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (r * v.x + u * v.y) * s, 1.0);
	tone = COLOR;
	pick = floor(fract(k.x * 13.7) * 4.0);
}

void fragment() {
	vec4 c = texture(puff, (vec2(mod(pick, 2.0), floor(pick / 2.0)) + clamp(UV, 0.01, 0.99)) * 0.5);
	ALBEDO = fogged(tone.rgb * (0.55 + 0.6 * c.r), at.xz);
	ALPHA = c.a * tone.a * smoothstep(0.0, 0.18, age) * pow(clamp(1.0 - age, 0.0, 1.0), 1.3) * fog_at(at.xz).g;
}
