shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "colour.gdshaderinc"
#include "spell_tones.gdshaderinc"
#include "fog.gdshaderinc"
// The painted films of tools/fx_painted/films.py, cut into flat tones. One read a dot.
// columns: way (m/s), (half its size at first, at last, fall), (angle, drag, how it stands: 0 faces the eye, 1 along its way, 2 flat on the ground), place
// custom: born, life, film + 16 x paint + 512 x paint of what is burnt out, seed. color: what it is multiplied with, and how much covers

uniform bool lies = false; // in the fog of war
uniform float now = 0.0;
uniform sampler2DArray films : filter_linear_mipmap, repeat_disable;

varying flat vec4 tint;
varying flat vec4 kind; // film, paint, cold paint, flip
varying float p;
varying float age;
varying vec2 spot;

void vertex() {
	age = now - INSTANCE_CUSTOM.x;
	p = age / max(INSTANCE_CUSTOM.y, 0.001);
	int code = int(INSTANCE_CUSTOM.z + 0.5);
	tint = COLOR;
	kind = vec4(float(code % 16), float(code / 16 % 32), float(code / 512), step(0.5, INSTANCE_CUSTOM.w));
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 way = MODEL_MATRIX[0].xyz, size = MODEL_MATRIX[1].xyz, more = MODEL_MATRIX[2].xyz;
		float drag = max(more.y, 0.01), a = more.x;
		vec3 at = MODEL_MATRIX[3].xyz + way * (1.0 - exp(-drag * age)) / drag;
		at.y -= 0.5 * size.z * age * age;
		spot = at.xz;
		float s = mix(size.x, size.y, 1.0 - (1.0 - p) * (1.0 - p));
		vec2 q = VERTEX.xy * 2.0;
		if (more.z > 1.5) {
			q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * q * s;
			vec3 v = (VIEW_MATRIX * vec4(at + vec3(q.x, 0.0, -q.y), 1.0)).xyz;
			VERTEX = v * (1.0 - 0.22 / length(v));
		} else {
			if (more.z > 0.5) {
				vec2 d = (VIEW_MATRIX * vec4(way, 0.0)).xy;
				a = atan(d.y, d.x);
				q.x += 0.88;
			} else if (int(kind.x) == 2 || int(kind.x) == 12) {
				q.y += 0.66; // a flame stands on its foot, and so does earth
			}
			q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * q * s;
			vec3 mid = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
			mid *= 1.0 - (0.35 + s * 0.8) / length(mid);
			VERTEX = mid + vec3(q, 0.0);
		}
	}
}

vec3 film(vec2 uv, float f) {
	vec2 cell = vec2(mod(f, 8.0), floor(f / 8.0));
	return texture(films, vec3((cell + clamp(uv, 0.01, 0.99)) / vec2(8.0, 4.0), kind.x)).rgb;
}

void fragment() {
	vec2 uv = UV;
	int which = int(kind.x + 0.5);
	if (which != 9) {
		uv.x = mix(uv.x, 1.0 - uv.x, kind.w * step(0.5, abs(float(which) - 5.0))); // the light falls a little otherwise then, and nobody sees
	}
	float f = p * 30.99;
	float over = 31.0;
	if (which == 2 || which == 8) { // they go on
		f = mod(age * 26.0 + kind.w * 11.0, 32.0);
		over = 32.0;
	}
	float a = floor(f);
	vec3 t = mix(film(uv, a), film(uv, which == 2 || which == 8 ? mod(a + 1.0, 32.0) : min(a + 1.0, 31.0)), f - a);
	float edge = t.g - 0.5;
	if (which == 2 || which == 8) { // they come and go by size
		edge -= (1.0 - smoothstep(0.0, 0.12, p)) * 0.5 + smoothstep(0.75, 1.0, p) * 0.5;
	}
	float w = max(fwidth(t.g) * 0.7, 0.02);
	float cover = smoothstep(-w, w, edge) * tint.a;
	if (cover < 0.01) {
		discard;
	}
	float soft = which == 1 || which == 6 || which == 12 ? 0.09 : 0.035; // clouds are softer within
	vec3 c = paint(int(kind.y + 0.5), t.r, soft);
	if (which == 0 || which == 9) {
		c = mix(paint(int(kind.z + 0.5), t.r, 0.035), c, smoothstep(0.36, 0.42, t.b));
	}
	c = shine(pow(c * tint.rgb, vec3(2.2)), int(kind.y + 0.5), t.r, lies ? 0.0 : (which == 0 || which == 9 ? smoothstep(0.36, 0.42, t.b) : 1.0) * (1.0 + 0.9 * exp(-p * 9.0)));
	ALBEDO = lies ? fogged(c, spot) : c;
	ALPHA = cover;
	ALBEDO = vivid(ALBEDO);
}
