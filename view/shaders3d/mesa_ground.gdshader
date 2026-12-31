shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

// 0 pan, 1 ripple, 2 clay, 3 gravel, 4 rock, 5 court, 6 bed, 7 red. Colour with height; normal x, y, roughness, hollow.
// Of the eight only those that lie here are read, seldom more than three.
uniform sampler2DArray skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray bump : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lies_0 : filter_linear, repeat_disable; // ripple, clay, gravel, rock
uniform sampler2D lies_1 : filter_linear, repeat_disable; // court, bed, red, shade
uniform sampler2D lies_2 : filter_linear, repeat_disable; // ways, scorch, stairs, light of fires
uniform sampler2D tints : filter_linear, repeat_disable; // what tone a part of the map has
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform float calm = 0.62; // how bright ground is beside units
uniform bool fine = true; // reads normals
const float TILE = 9.0;

varying vec3 at;
varying vec2 kind; // high ground, rock
varying vec3 way;

void vertex() {
	at = VERTEX;
	kind = COLOR.rg;
	way = NORMAL;
}

void fragment() {
	vec2 p = at.xz;
	vec2 on = (p - lies_from) / lies_size;
	vec4 a = texture(lies_0, on), b = texture(lies_1, on), c = texture(lies_2, on);
	// broad stains, so that no tile shows
	float broad = texture(skin, vec3(p / 71.0, 7.0)).a;
	float fray = texture(skin, vec3(p.yx / 23.0, 0.0)).a;
	vec2 uv[8];
	uv[0] = (p + 0.3 * p.yx * vec2(1.0, -1.0)) / TILE;
	uv[1] = (p + 0.12 * p.yx * vec2(1.0, -1.0)) / TILE * 0.8;
	uv[2] = (p.yx + 0.2 * p * vec2(-1.0, 1.0)) / TILE;
	uv[3] = p / TILE * 1.1 + 0.3;
	uv[4] = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * p / TILE * 0.66 + 0.4;
	uv[5] = p / TILE;
	uv[6] = (p + 0.22 * p.yx * vec2(1.0, -1.0)) / TILE * 0.68;
	uv[7] = (p.yx + 0.35 * p * vec2(1.0, -1.0)) / TILE;
	vec3 s = abs(way);
	if (kind.y > 0.5 && s.y < 0.6) { // steep rock is painted from the side
		uv[4] = vec2((s.x > s.z ? at.z : at.x) * 0.25, -at.y * 0.9) / TILE;
	}
	float made = smoothstep(0.35, 0.6, c.b); // worn steps where a ramp was built
	float rise = at.y / 0.2;
	if (made > 0.0) { // every step its own slabs
		float k = floor(rise);
		uv[5] += vec2(fract(sin(k * 12.9) * 437.5), fract(sin(k * 78.2) * 137.5));
	}
	float w[8] = {0.50 + c.r * 0.30, a.r * (1.0 - c.r * 0.6), a.g, a.b * (1.0 - c.r * 0.6), a.a, b.r, b.g * (0.62 + 0.75 * fray), b.b * (1.0 - c.r * 0.3)};
	float high = 0.0;
	vec4 col[8];
	float r[8];
	for (int i = 0; i < 8; i++) {
		r[i] = -1.0;
		if (w[i] > 0.14) {
			col[i] = texture(skin, vec3(uv[i], float(i)));
			r[i] = w[i] * 1.5 + col[i].a * 0.42 + (fray - 0.5) * (i == 0 ? 0.0 : 0.35);
			high = max(high, r[i]);
		}
	}
	vec3 albedo = vec3(0.0);
	vec4 n = vec4(0.0);
	float sum = 0.0;
	for (int i = 0; i < 8; i++) {
		float k = max(0.0, r[i] - high + 0.14);
		if (k > 0.0) {
			albedo += col[i].rgb * k;
			if (fine) {
				n += texture(bump, vec3(uv[i], float(i))) * k;
			}
			sum += k;
		}
	}
	albedo /= sum;
	n = fine ? n / sum : vec4(0.5, 0.5, 0.92, 1.0);
	// a broad breath of warm and cool, light and dark
	albedo *= mix(vec3(0.80, 0.80, 0.86), vec3(1.16, 1.12, 1.04), smoothstep(0.25, 0.75, broad));
	albedo = mix(albedo, albedo * vec3(1.05, 0.97, 0.90), smoothstep(0.35, 0.75, fray) * 0.6);
	albedo *= calm * (1.0 + 0.10 * c.r) * texture(tints, on).rgb * 2.0;
	vec3 up = way;
	if (made > 0.0) {
		float t = fract(rise);
		float soft = 0.02 + 0.03 * fray;
		float riser = smoothstep(0.80 - soft, 0.82, t); // the front of the next one, in its own shade
		float foot = smoothstep(0.55, 0.80, t) * (1.0 - riser);
		float lip = smoothstep(0.0, 0.05, t) * smoothstep(0.20, 0.07, t);
		albedo *= 1.0 + made * (lip * 0.28 - riser * 0.42 - foot * 0.22);
		up = normalize(up + vec3(way.x, 0.0, way.z) * 9.0 * riser * made);
	}
	albedo *= mix(vec3(1.0), vec3(0.90, 0.86, 0.88), kind.y);
	albedo *= 1.0 - 0.65 * c.g * smoothstep(0.2, 0.6, fray + c.g * 0.4);
	albedo *= mix(vec3(1.0), vec3(0.40, 0.41, 0.50), b.a * 0.85);
	vec2 t = n.rg * 2.0 - 1.0;
	up = normalize(up + vec3(t.x, 0.0, -t.y) * 1.1);
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	ALBEDO = fogged(albedo, p);
	EMISSION = fogged(albedo * vec3(1.0, 0.56, 0.24) * c.a * 1.5 * (0.92 + 0.08 * sin(TIME * 9.0 + p.x)), p);
	ROUGHNESS = n.b;
	SPECULAR = 0.25 * n.a;
	AO = mix(0.65, 1.0, n.a);
}
