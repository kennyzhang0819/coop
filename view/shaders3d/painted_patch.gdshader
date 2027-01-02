shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, depth_draw_never;
#include "painted_mist.gdshaderinc"
#include "painted_day.gdshaderinc"

// The ground round a stronghold of the Blight, laid over any ground (tools/hd_map/painted/blight_patch.py): rot at the rim, then flesh with roots, pools at the heart.
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D shape : filter_linear_mipmap_anisotropic, repeat_disable; // how it leans, how deep a pool is, how far it reaches
uniform vec2 heart; // where the hall stands
uniform float across = 24.0; // metres; the pictures hold 24
uniform vec2 turned = vec2(1.0, 0.0);
uniform float there = 1.0; // less than 1: it withers. Pools dry, flesh turns to ash and draws back, rot is the last to go
varying vec3 at;
varying vec3 light_here;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	light_here = day_at(at);
	vec3 seen_ = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(seen_ * (1.0 - 0.07 / max(length(seen_), 1.0)), 1.0); // a hand nearer to the eye: the middle stones of floors are higher than marks may lie
}

void fragment() {
	vec2 p = at.xz - heart;
	vec2 uv = vec2(p.x * turned.x + p.y * turned.y, p.y * turned.x - p.x * turned.y) / 24.0 + 0.5;
	vec3 c = texture(skin, uv).rgb;
	vec4 s = texture(shape, uv);
	float far = length(p), big = across * 0.5;
	float in_ = (big - 3.4) * mix(0.2, 1.0, smoothstep(0.1, 0.75, there)) + (s.a - 0.5) * 8.0 - far; // metres inside its edge
	float whole = smoothstep(big + 1.6, big + 0.6, far) * smoothstep(12.0, 11.3, far); // the mesh ends there
	float flesh = smoothstep(-0.12, 0.30, in_) * whole;
	float rot = smoothstep(-3.0, -0.4, in_ + 1.2 * sin(p.x * 1.3 + 1.7 * sin(p.y * 0.9)) * sin(p.y * 1.1 + 1.3)) * whole;

	vec2 lean = (s.rg - 0.5) * 2.0;
	lean = vec2(lean.x * turned.x - lean.y * turned.y, lean.x * turned.y + lean.y * turned.x);
	c *= 1.0 + 0.95 * dot(lean, normalize(paint_sun.xz));
	float alive = smoothstep(0.35, 0.85, there);
	c = mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))) * vec3(1.02, 0.94, 0.84) * 0.80, c, alive);
	c *= mix(0.62, 1.0, smoothstep(0.0, 1.1, in_)); // darker where it meets the ground

	float deep = (s.b - 0.5) * 2.0 - 1.1 * (1.0 - smoothstep(0.62, 1.0, there)) - smoothstep(0.52, 0.66, far / big) * 1.2;
	float wet = smoothstep(0.0, max(fwidth(deep), 0.05), deep) * flesh;
	float slow = TIME * 0.22;
	float drift = sin(p.x * 2.1 + 1.3 * sin(p.y * 1.7 + slow) + slow) * sin(p.y * 2.4 + 1.1 * sin(p.x * 1.9 - slow));
	vec3 pool = mix(vec3(0.20, 0.050, 0.46), vec3(0.065, 0.014, 0.18), smoothstep(0.03, 0.42, deep));
	pool = mix(pool, vec3(0.30, 0.095, 0.62), smoothstep(0.55, 0.62, drift) * smoothstep(0.12, 0.3, deep) * 0.6);
	pool = mix(pool, vec3(0.40, 0.17, 0.74), smoothstep(0.13, 0.05, deep));
	c = mix(c, pool, wet);

	vec3 dead = vec3(0.040, 0.030, 0.034) * (0.8 + 1.6 * c.g);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(mix(dead, c, flesh) * light_here * 1.25, at.xz, 1.0, ALBEDO, EMISSION);
	EMISSION += fogged(pool * 0.35 * wet, at.xz);
	ALPHA = mix(rot * 0.80, 1.0, flesh * 0.97) * smoothstep(0.0, 0.22, there) * COLOR.a;
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
