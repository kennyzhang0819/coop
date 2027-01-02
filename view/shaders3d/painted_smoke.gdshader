shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
#include "painted_mist.gdshaderinc"

// smoke and steam as a painter has them: round puffs in two tones with an edge, that rise, go with the wind, and are eaten
// away from their rim. INSTANCE_CUSTOM: its turn in the round, seconds it lives, how high it rises, its size; COLOR: tint, how dense
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
instance uniform float thick = 1.0; // less where a fire dies down (view/hd_painted/gate.gd)
uniform vec2 wind = vec2(0.62, -0.20);
varying float age;
varying float own;
varying vec4 tint;
varying vec2 at;

void vertex() {
	float round_ = TIME / INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x;
	age = fract(round_);
	own = fract(sin((floor(round_) + INSTANCE_CUSTOM.x * 37.0) * 12.99) * 43758.5);
	tint = COLOR;
	vec3 o = MODEL_MATRIX[3].xyz;
	float up = INSTANCE_CUSTOM.z * (1.0 - (1.0 - age) * (1.0 - age));
	o += vec3(wind.x, 0.0, wind.y) * INSTANCE_CUSTOM.z * 1.5 * age * age + vec3(own - 0.5, 0.0, own * 0.6 - 0.3) * INSTANCE_CUSTOM.w * 0.4 * age;
	o.y += up;
	float s = INSTANCE_CUSTOM.w * (0.35 + 0.90 * sqrt(age));
	at = o.xz;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(o + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * s, 1.0);
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float d = -1.0;
	float up = -1.0;
	for (int i = 0; i < 5; i++) { // balls that lie on each other
		float a = float(i) * 1.257 + own * 6.28 + age * 0.9;
		float r = i == 0 ? 0.55 : 0.30 + 0.10 * fract(own * 7.0 + float(i) * 0.37);
		vec2 c = i == 0 ? vec2(0.0) : vec2(cos(a), sin(a)) * 0.45;
		float k = r - length(p - c);
		if (k > d) {
			d = k;
			up = dot(normalize(p - c + 0.001), vec2(-0.5, -0.85)) * length(p - c) / r;
		}
	}
	float n = texture(clouds, p * 0.11 + own).r - 0.5;
	d += n * 0.5 - 0.62 * smoothstep(0.25, 1.0, age);
	float k = smoothstep(0.0, 0.05, d) * smoothstep(0.0, 0.10, age);
	vec3 c = mix(tint.rgb * 0.72, tint.rgb, smoothstep(0.02, 0.10, up + n * 0.6));
	ALBEDO = fogged(nightly(c), at);
	ALPHA = k * thick * tint.a * (1.0 - 0.75 * smoothstep(0.2, 1.0, age));
}
