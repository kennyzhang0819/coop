shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"
#include "moor_sky.gdshaderinc"

// 0 peat, 1 grass, 2 heath, 3 mud, 4 pebbles, 5 rock, 6 flags, 7 litter. Colour with height; normal x, y, roughness, hollow
uniform sampler2DArray skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray bump : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lies_0 : filter_linear, repeat_disable; // grass, heath, mud, pebbles
uniform sampler2D lies_1 : filter_linear, repeat_disable; // rock, flags, litter, shade
uniform sampler2D lies_2 : filter_linear, repeat_disable; // ways, wet, lamps
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform float calm = 0.80;
uniform vec3 tint_low : source_color = vec3(1.0);
uniform vec3 tint_high : source_color = vec3(1.0);
uniform vec3 lamp_col : source_color = vec3(1.0, 0.56, 0.22);
const float TILE = 6.0;

varying vec3 at;
varying vec2 kind; // high ground, heaped rock
varying vec3 way;

void vertex() {
	at = VERTEX;
	kind = COLOR.rg;
	way = NORMAL;
}

vec2 turned(vec2 p, float a, float s) {
	return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p / TILE * s;
}

void fragment() {
	vec2 p = at.xz;
	vec2 on = (p - lies_from) / lies_size;
	vec4 a = texture(lies_0, on), b = texture(lies_1, on), c = texture(lies_2, on);
	float broad = texture(skin, vec3(p / 53.0, 0.0)).a * 0.5 + texture(skin, vec3(p.yx / 31.0, 3.0)).a * 0.5;
	bool heap = kind.y > 0.5;
	float steep = heap ? smoothstep(0.80, 0.62, abs(way.y)) : 0.0;
	float w[8];
	w[0] = 0.60 + c.r * 0.30;
	w[1] = a.r * (1.0 - steep);
	w[2] = a.g * (1.0 - steep);
	w[3] = a.b;
	w[4] = a.a;
	w[5] = heap ? max(0.35, steep * 1.4) : b.r;
	w[6] = b.g;
	w[7] = b.b;
	float high = 0.0;
	vec4 col[8];
	float r[8];
	vec2 uv[8];
	vec2 dx = dFdx(p) / TILE, dy = dFdy(p) / TILE;
	for (int i = 0; i < 8; i++) {
		r[i] = 0.0;
		if (w[i] > 0.15) {
			uv[i] = i == 6 ? p / TILE : turned(p, float(i) * 0.83, 1.0 - 0.05 * float(i % 3));
			if (i == 5 && steep > 0.5) {
				vec3 s = abs(way);
				uv[i] = vec2(s.x > s.z ? at.z : at.x, -at.y) / TILE;
			}
			col[i] = textureGrad(skin, vec3(uv[i], float(i)), dx, dy);
			r[i] = w[i] * 1.25 + col[i].a * 0.60;
			high = max(high, r[i]);
		}
	}
	vec3 albedo = vec3(0.0);
	vec4 n = vec4(0.0);
	float sum = 0.0;
	for (int i = 0; i < 8; i++) {
		float k = max(0.0, r[i] - high + 0.20);
		if (k > 0.0) {
			albedo += col[i].rgb * k;
			n += textureGrad(bump, vec3(uv[i], float(i)), dx, dy) * k;
			sum += k;
		}
	}
	albedo /= sum;
	n /= sum;
	albedo *= mix(tint_low, tint_high, kind.x) * calm * (0.70 + broad * 0.62);
	// whole stretches turn to straw or to rust
	vec4 far = textureLod(clouds, p / 95.0 + 0.31, 1.0);
	float green = clamp((albedo.g - max(albedo.r, albedo.b)) * 30.0 + 0.6, 0.0, 1.0);
	albedo = mix(albedo, dot(albedo, vec3(0.3, 0.6, 0.1)) * vec3(1.42, 1.08, 0.52), smoothstep(0.42, 0.72, far.r) * 0.60 * green);
	albedo = mix(albedo, dot(albedo, vec3(0.3, 0.6, 0.1)) * vec3(1.26, 0.92, 0.66), smoothstep(0.52, 0.76, far.g) * 0.50 * green);
	albedo *= heap ? 0.72 : 1.0;
	albedo *= 1.0 - 0.28 * c.g * (1.0 - n.b); // soaked
	albedo *= mix(vec3(1.0), vec3(0.42, 0.46, 0.54), b.a);
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec2 t = n.rg * 2.0 - 1.0;
	up = normalize(up + vec3(t.x, 0.0, -t.y) * 0.95);
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	albedo *= drift_at(p, TIME);
	float pool = smoothstep(0.34, 0.16, n.b); // water stands here
	vec3 shine = night(p, t * 0.15, TIME) * pool * 0.8;
	ALBEDO = fogged(albedo * (1.0 - pool * 0.5), p);
	EMISSION = fogged(albedo * lamp_col * c.b * 2.6 + shine, p);
	ROUGHNESS = max(n.b, 0.3);
	SPECULAR = 0.10 * n.a * (1.0 - pool); // more, and the sky greys the peat
	AO = mix(0.6, 1.0, n.a);
}
