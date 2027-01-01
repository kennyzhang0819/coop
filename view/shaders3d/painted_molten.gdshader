shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "painted_mist.gdshaderinc"

// the chasm's floor: a dark bed, and in it a river of iron with a clear edge, a bright middle and crusts that float on it.
// It is fed from mouths in the wall above it
uniform sampler2D clouds : filter_linear_mipmap, repeat_enable;
uniform vec3 course[2]; // the middle of each river, half its width, and up to where from there it counts
uniform vec3 mouths[16]; // x, where its wall stands, half its width
uniform vec3 bed_col : source_color = vec3(0.14, 0.14, 0.20);
uniform vec3 stone_col : source_color = vec3(0.20, 0.20, 0.27);
uniform vec3 warm_col : source_color = vec3(0.47, 0.17, 0.12);
const vec3 EDGE = vec3(0.56, 0.06, 0.02);
const vec3 BODY = vec3(0.95, 0.22, 0.03);
const vec3 BRIGHT = vec3(1.0, 0.56, 0.12);
const vec3 WHITE = vec3(1.0, 0.86, 0.45);
varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec2 luck(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

float middle(float x, float y) {
	return y + 2.3 * sin(x * 0.105) + 1.1 * sin(x * 0.27 + 1.3);
}

// cells that drift: how near their border, and their own number
vec3 cells(vec2 p) {
	vec2 i = floor(p);
	float a = 9.0, b = 9.0, own = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 c = i + vec2(float(x), float(y));
			vec2 l = luck(c);
			float d = length(c + 0.15 + 0.7 * l - p);
			if (d < a) {
				b = a;
				a = d;
				own = l.x * 0.7 + l.y * 0.3;
			} else if (d < b) {
				b = d;
			}
		}
	}
	return vec3(b - a, own, a);
}

void fragment() {
	vec2 p = at.xz;
	vec2 n = texture(clouds, p / 17.0).rg - 0.5;
	vec3 stone = cells(p / vec2(3.6, 2.5) + n * 0.8);
	vec3 c = mix(bed_col, stone_col, step(0.5, stone.y));
	c = mix(c, bed_col * 0.55, smoothstep(0.10, 0.05, stone.x));

	// how far inside the iron, in metres, and how far along it
	float d = -99.0;
	float along = p.x;
	float across = 0.0;
	for (int i = 0; i < 2; i++) {
		if (course[i].y <= 0.0 || abs(p.y - course[i].x) > course[i].z) {
			continue;
		}
		float w = course[i].y * (1.0 + 0.22 * sin(p.x * 0.19 + 2.0)) + n.x * 1.5;
		across = (p.y - middle(p.x, course[i].x)) / w;
		d = w * (1.0 - abs(across));
		for (int k = 0; k < 16; k++) {
			if (mouths[k].z <= 0.0) {
				break;
			}
			float end = middle(mouths[k].x, course[i].x);
			if (abs(mouths[k].y - course[i].x) > course[i].z + 2.0 || p.y > end || p.y < mouths[k].y - 1.0) {
				continue;
			}
			float reach = (p.y - mouths[k].y) / max(1.0, end - mouths[k].y);
			float mw = mouths[k].z * (0.85 + 0.5 * reach * reach) + n.y * 0.5;
			float md = mw - abs(p.x - mouths[k].x - 0.5 * sin(p.y * 0.55 + float(k) * 2.0) * reach);
			if (md > d && d < 0.45) {
				d = md;
				along = p.y * 1.6;
				across = (1.0 - md / mw) * sign(p.x - mouths[k].x);
			}
		}
	}
	// warm on the bed before it
	c = mix(c, warm_col, smoothstep(-3.4, -0.2, d) * 0.55);
	c = mix(c, warm_col * 1.5, smoothstep(-1.0, 0.0, d) * 0.6);
	vec3 glow = vec3(0.0);
	if (d > 0.0) {
		float t = TIME * 0.95;
		float s = texture(clouds, vec2(along / 15.0 - t / 15.0, across * 0.16 + 0.3)).r;
		float fine = texture(clouds, vec2(along / 6.5 - t / 5.2, across * 0.30 + 0.7)).g;
		vec3 hot = mix(EDGE, BODY, smoothstep(0.18, 0.30, d));
		float mid = 1.0 - abs(across + (s - 0.5) * 0.7);
		hot = mix(hot, BRIGHT, smoothstep(0.50, 0.58, mid * 0.75 + fine * 0.35));
		hot = mix(hot, WHITE, smoothstep(0.76, 0.82, mid * 0.80 + fine * 0.35));
		vec3 crust = cells(vec2((along - t) / 2.7, across * 2.1 + 10.0));
		float lies = step(0.66, crust.y) * smoothstep(0.16, 0.20, crust.x) * smoothstep(0.35, 0.6, d);
		hot = mix(hot, mix(EDGE * 0.9, vec3(0.13, 0.08, 0.09), smoothstep(0.22, 0.30, crust.x)), lies);
		c = vec3(0.0);
		glow = hot * 0.92;
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	lay(c, p, 1.0, ALBEDO, EMISSION);
	EMISSION += fogged(glow, p);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, 1.0, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
