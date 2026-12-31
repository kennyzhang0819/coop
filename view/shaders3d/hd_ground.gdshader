shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"

// 0 earth, 1 loose, 2 crust, 3 dark, 4 rock, 5 floor (whole plates), 6 paving, 7 junk. Colour with height; normal x, y, roughness, hollow
uniform sampler2DArray skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray bump : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lies_0 : filter_linear, repeat_disable; // gravel, crust, ash, rock
uniform sampler2D lies_1 : filter_linear, repeat_disable; // plates, stone, scrap, shade
uniform sampler2D lies_2 : filter_linear, repeat_disable; // ways, scorch, light of lamps, by a chasm
uniform vec2 lies_from;
uniform vec2 lies_size;
uniform float calm = 0.82; // how bright ground is beside units
uniform float even = 0.0; // 1: hardly any stains, the smooth look
uniform bool fine = true; // reads normals; off at quality low
uniform vec3 lamp_col : source_color = vec3(1.0, 0.70, 0.42);
#ifdef COUNT
#define READ reads_++;
#else
#define READ
#endif
uniform vec3 tint_low : source_color = vec3(1.0);
uniform vec3 tint_high : source_color = vec3(1.0);
const float TILE = 6.0;
uniform float plate = 1.5; // metres of a whole plate of `floor`; its tile holds 4 x 4
uniform float wet = 0.0; // how much lies in puddles
uniform vec3 puddle : source_color = vec3(0.05, 0.07, 0.09);

varying vec3 at;
varying vec2 kind; // high ground, heaped rock
varying vec3 way;

void vertex() {
	at = VERTEX;
	kind = COLOR.rg;
	way = NORMAL;
}

float luck(vec2 q) {
	return fract(sin(dot(q, vec2(12.99, 78.23))) * 43758.5);
}

void fragment() {
	vec2 p = at.xz;
	vec2 on = (p - lies_from) / lies_size;
	vec4 a = texture(lies_0, on), b = texture(lies_1, on), c = texture(lies_2, on);
	vec2 uv[8];
	uv[0] = p / TILE;
	uv[1] = p.yx / TILE * 1.13 + 0.21;
	uv[2] = (p + 0.35 * p.yx * vec2(1.0, -1.0)) / TILE * 0.86;
	uv[3] = (p.yx + 0.5 * p * vec2(-1.0, 1.0)) / TILE * 0.7;
	uv[4] = p / TILE * 0.5 + 0.4;
	uv[5] = p / TILE;
	uv[6] = p / TILE;
	uv[7] = (p.yx + 0.27 * p * vec2(1.0, -1.0)) / TILE * 1.1;
	// steep rock is painted from the side
	vec3 s = abs(way);
	if (kind.y > 0.5 && s.y < 0.62) {
		uv[4] = vec2(s.x > s.z ? at.z : at.x, -at.y) / TILE * 0.5;
	}
	// broad stains, so that no tile shows
	float broad = texture(skin, vec3(p / 47.0, 3.0)).a;
	float fray = texture(skin, vec3(p / 9.0, 0.0)).a;
#ifdef COUNT
	int reads_ = 13; // three maps, two stains, eight of the fog of war
#endif

	// iron lies in whole plates; the last ones are broken
	vec2 q = floor(p / plate);
	vec2 in_ = (p / plate - q);
	READ
	float paved = textureLod(lies_1, ((q + 0.5) * plate - lies_from) / lies_size, 0.0).r + (luck(q) - 0.5) * 0.55;
	float rim = min(min(in_.x, 1.0 - in_.x), min(in_.y, 1.0 - in_.y));
	float bite = (1.0 - smoothstep(0.42, 0.85, paved)) * 0.62;
	vec2 far = in_ - vec2(luck(q + 3.1), luck(q + 7.7));
	float torn = even > 0.5 ? 1.0 : length(far) + (fray - 0.5) * 0.7 - bite * 1.15;
	torn += smoothstep(0.55, 0.80, paved); // whole where the floor is meant to be whole
	float iron = step(0.42, paved) * smoothstep(0.0, 0.035, torn);
	float lip = step(0.42, paved) * smoothstep(-0.12, 0.0, torn) * (1.0 - smoothstep(0.0, 0.06, torn));

	float w[8];
	w[1] = a.r;
	w[2] = a.g * (1.0 - c.r * 0.7);
	w[3] = a.b * (1.0 - c.r * 0.8);
	w[4] = max(a.a, kind.y);
	w[5] = 0.0;
	w[6] = b.g;
	w[7] = b.b;
	w[0] = 0.62 + c.r * 0.35;
	// only what can show is read: height adds less than 0.55
	float most = 0.0;
	for (int i = 0; i < 8; i++) {
		most = max(most, w[i]);
	}
	float high = 0.0;
	vec4 col[8];
	float r[8];
	vec2 dx = dFdx(p) / TILE, dy = dFdy(p) / TILE;
	for (int i = 0; i < 8; i++) {
		r[i] = -9.0;
		if (w[i] > 0.12 && w[i] > most - 0.42) {
			READ
			col[i] = i == 4 ? texture(skin, vec3(uv[4], 4.0)) : textureGrad(skin, vec3(uv[i], float(i)), dx, dy);
			r[i] = w[i] * 1.3 + col[i].a * 0.55 + (broad - 0.5) * 0.4 * float(i != 0);
			high = max(high, r[i]);
		}
	}
	// earth lies two ways round, so that its marks do not come back every six metres
	float round_ = smoothstep(0.46, 0.54, broad + (fray - 0.5) * 0.3);
	vec2 uv_b = vec2(p.y, -p.x) / TILE * 0.87 + 0.37;
	vec2 dx_b = vec2(dx.y, -dx.x) * 0.87, dy_b = vec2(dy.y, -dy.x) * 0.87;
	if (round_ > 0.0 && r[0] > high - 0.16) {
		READ
		vec4 other = textureGrad(skin, vec3(uv_b, 0.0), dx_b, dy_b);
		col[0] = mix(col[0], other, round_);
	}
	vec3 albedo = vec3(0.0);
	vec4 n = vec4(0.0);
	float sum = 0.0, seen = 0.001;
	for (int i = 0; i < 8; i++) {
		float k = max(0.0, r[i] - high + 0.16);
		if (k > 0.0) {
			albedo += col[i].rgb * k;
			sum += k;
			if (fine && k > 0.04) {
				READ
				vec4 m = (i == 4 ? texture(bump, vec3(uv[4], 4.0)) : textureGrad(bump, vec3(uv[i], float(i)), dx, dy));
				if (i == 0 && round_ > 0.0) {
					READ
					vec4 o = textureGrad(bump, vec3(uv_b, 0.0), dx_b, dy_b);
					m = mix(m, vec4(1.0 - o.g, o.r, o.ba), round_); // turned with it
				}
				n += m * k;
				seen += k;
			}
		}
	}
	albedo /= sum;
	float col_top = clamp(high - most * 1.3, 0.0, 1.0);
	n = fine ? n / seen : vec4(0.5, 0.5, 0.9, 1.0);
	float metal = 0.0;
	if (iron + lip > 0.01) {
		READ
		READ
		vec4 k = textureGrad(skin, vec3(uv[5], 5.0), dx, dy);
		vec4 m = fine ? textureGrad(bump, vec3(uv[5], 5.0), dx, dy) : n;
		float dusty = smoothstep(0.60, 0.88, broad + (1.0 - k.a) * 0.22 + fray * 0.15) * 0.75 * (1.0 - even * 0.7);
		k.rgb = mix(k.rgb * (0.8 + 0.4 * luck(q + 1.7)), albedo * 0.9, dusty);
		albedo = mix(albedo * (1.0 - lip * 0.75), k.rgb * (1.0 + 0.9 * lip * iron), iron);
		n = mix(n, mix(m, n, dusty * 0.6), iron);
		metal = iron * (1.0 - dusty) * 0.45;
	}
	albedo *= mix(tint_low, tint_high, kind.x) * calm * mix(0.70 + broad * 0.60, 0.92 + broad * 0.16, even);
	albedo *= mix(vec3(1.0), vec3(0.52, 0.52, 0.62), kind.y); // heaped rock keeps back
	albedo = mix(albedo, albedo * mix(1.18, 1.10, even) + 0.008, c.r * (1.0 - iron) * smoothstep(0.35, 0.6, fray));
	albedo *= 1.0 - 0.72 * c.g * smoothstep(0.2, 0.6, fray + c.g * 0.4);
	albedo *= mix(vec3(1.0), vec3(0.36, 0.36, 0.44), b.a * (0.75 + 0.25 * fray));
	float pool = wet > 0.0 ? smoothstep(0.62, 0.70, broad + wet * 0.35 - fray * 0.18 - col_top * 0.16) * (1.0 - kind.y) * smoothstep(0.97, 0.995, way.y) : 0.0;
	albedo = mix(albedo, puddle, pool * 0.8);
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec2 t = n.rg * 2.0 - 1.0;
	up = normalize(up + vec3(t.x, 0.0, t.y) * 1.25 * (1.0 - pool));
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	ALBEDO = fogged(albedo, p);
	EMISSION = ALBEDO * lamp_col * c.b * 1.8; // baked: lamps do not light the ground themselves
	ROUGHNESS = mix(max(n.b, 0.78), 0.12, pool);
	METALLIC = metal * 0.3;
	SPECULAR = mix(0.14 * n.a, 0.6, pool);
	AO = mix(0.6, 1.0, n.a);
#ifdef COUNT
	ALBEDO = vec3(0.0);
	SPECULAR = 0.0;
	EMISSION = vec3(float(reads_) / 64.0);
#endif
}
