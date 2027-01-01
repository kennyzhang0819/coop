shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"
#include "painted_near.gdshaderinc"

// a stone of the ground, painted as tools/hd_map/painted/drawn.py does: UV2.x is how far one is from its edge, NORMAL.xz the way out of it
uniform sampler2D sheet : filter_linear_mipmap_anisotropic, repeat_disable;
const vec2 SUN = vec2(-0.81, 0.58);
const vec3 MOSS = vec3(0.314, 0.408, 0.247);
varying vec3 at;
varying vec2 out_;
varying flat float size; // of iron and boards, see stones.gd

// Iron riveted down, a tread plate, a board, as `metal` in drawn.py: p where one is on it in metres from its middle.
vec3 metal(vec3 t, vec2 p, float d, float kind, float px) {
	vec3 tone = t;
	float code = size - 2.0;
	vec2 half_ = vec2(mod(code, 1000.0), floor(code / 1000.0)) * 0.01;
	float near;
	if (kind < 0.35) { // a board
		float grain = sin(p.y * 23.0 + 0.8 * sin(p.x * 1.7 + at.x)) * sin(p.x * 0.9 + 1.3);
		t *= 1.0 - 0.07 * smoothstep(0.55, 0.8, grain) * smoothstep(0.03, 0.008, px);
		near = length(vec2(abs(abs(p.x) - (half_.x - 0.22)), abs(abs(p.y) - half_.y * 0.45)));
	} else {
		vec2 every = 2.0 * half_ / max(vec2(1.0), round(2.0 * half_ / 1.25));
		vec2 on = (fract((p + half_) / every) - 0.5) * every;
		vec2 to = abs(p) - (half_ - 0.20);
		near = min(min(length(vec2(to.x, on.y)), length(vec2(to.y, on.x))), length(to));
		if (kind < 0.6) { // a tread
			vec2 m = vec2(p.x + p.y, p.x - p.y) / 0.46;
			vec2 f = fract(m) - 0.5;
			float bar = mod(floor(m.x) + floor(m.y), 2.0) < 0.5 ? length(vec2(f.x * 0.35, f.y)) : length(vec2(f.x, f.y * 0.35));
			float inner = smoothstep(0.34, 0.42, min(half_.x - abs(p.x), half_.y - abs(p.y))) * smoothstep(0.10, 0.03, px);
			float soft = px / 0.46;
			t *= 1.0 + 0.16 * smoothstep(0.17 + 0.03 + soft, 0.17 - 0.03 - soft, bar) * inner;
			t *= mix(vec3(1.0), vec3(0.80, 0.84, 0.88), smoothstep(0.23 + 0.03 + soft, 0.23 - 0.03 - soft, bar) * smoothstep(0.19 - 0.03 - soft, 0.19 + 0.03 + soft, bar) * inner);
		} else { // where feet have polished it
			t *= 1.0 + 0.07 * smoothstep(0.10, 0.28, sin(p.x * 1.1 + at.x * 0.1) * sin(p.y * 1.3 + at.z * 0.1) * 0.5) * step(0.2, d);
		}
	}
	t = mix(t, tone * vec3(0.55, 0.60, 0.66), smoothstep(0.090 + 0.010 + px, 0.090 - 0.010 - px, near) * 0.9);
	return mix(t, min(vec3(1.0), tone * vec3(1.25, 1.22, 1.14)), smoothstep(0.050 + 0.008 + px, 0.050 - 0.008 - px, near) * 0.9);
}

void vertex() {
	at = VERTEX;
	out_ = NORMAL.xz;
	size = UV2.y;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	float d = UV2.x;
	float px = max(fwidth(d), 0.0005);
	float sun = length(out_) > 0.01 ? dot(normalize(out_), SUN) : 0.0;
	sun *= mix(1.0, -0.8, step(0.5, size) * step(size, 1.5)); // sunk: shade falls in on the side of the sun
	bool iron = size > 1.5;
	vec4 s = texture(sheet, iron ? vec2(0.125) + UV * 0.03 : UV);
	vec3 t = COLOR.rgb;
	if (iron) {
		s = vec4(0.0, 0.0, mix(0.5, s.b, 0.5), 0.0);
		t = metal(t, UV, d, COLOR.a, max(fwidth(UV.x), fwidth(UV.y)) * 0.5);
	}
	t *= 1.0 + (s.b - 0.5) * 0.50;
	float rim = smoothstep(0.165, 0.060, d);
	t *= mix(vec3(1.0), vec3(0.66, 0.74, 0.82), rim * smoothstep(0.15, 0.85, -sun));
	t *= mix(vec3(1.0), vec3(1.24, 1.20, 1.06), rim * smoothstep(0.15, 0.80, sun));
	t = mix(t, MOSS * (0.72 + 0.42 * s.a), smoothstep(0.30, 0.55, s.a));
	float edge = smoothstep(0.050 + px, 0.050 - px, d) * smoothstep(0.014 - px, 0.014 + px, d);
	t *= mix(vec3(1.0), vec3(1.34, 1.30, 1.14), edge * smoothstep(0.20, 0.70, sun));
	t *= mix(vec3(1.0), vec3(0.72, 0.78, 0.86), edge * smoothstep(0.20, 0.70, -sun));
	t *= mix(vec3(1.0), vec3(1.30, 1.27, 1.14), s.g * 0.85);
	t *= mix(vec3(1.0), vec3(0.46, 0.54, 0.58), s.r * 0.90);
	t *= mix(vec3(1.0), vec3(0.50, 0.55, 0.60), smoothstep(0.014 + px, 0.014 - px, d) * 0.85); // ink
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(as_ground(min(t, vec3(1.0)) * light_on(at.xz)), at.xz, 1.0, ALBEDO, EMISSION);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
