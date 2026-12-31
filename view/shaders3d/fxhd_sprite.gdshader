shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
// Fire, smoke, dust, splashes: the films of tools/fx_hd/sheets.py, played once.
// columns: way (m/s), (half its size at first, at last, fall), (angle, drag, how it stands: 0 faces the eye, 1 along its way, 2 flat on the ground), place
// custom: born, life, sheet + 16 x palette, seed. color: smoke or liquid, and how much covers

uniform float now = 0.0;
uniform sampler2DArray films : filter_linear_mipmap, repeat_disable;
uniform vec3 sun : source_color = vec3(1.0, 0.9, 0.76);
uniform vec3 sky : source_color = vec3(0.50, 0.52, 0.66);

varying flat vec4 tint;
varying flat vec4 kind; // sheet, palette, seed, seconds old
varying float p;

const float UPRIGHT[16] = float[](0.0, 0.0, 0.80, 0.0, 0.0, 0.0, 0.74, 0.0, 0.0, 0.0, 0.20, 0.0, 0.0, 0.0, 0.0, 0.0);

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	p = age / max(INSTANCE_CUSTOM.y, 0.001);
	float sheet = mod(INSTANCE_CUSTOM.z + 0.01, 16.0);
	int s_ = int(sheet);
	tint = COLOR;
	kind = vec4(floor(sheet), floor((INSTANCE_CUSTOM.z + 0.01) / 16.0), INSTANCE_CUSTOM.w, age);
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 way = MODEL_MATRIX[0].xyz, size = MODEL_MATRIX[1].xyz, more = MODEL_MATRIX[2].xyz;
		float drag = max(more.y, 0.01);
		vec3 at = MODEL_MATRIX[3].xyz + way * (1.0 - exp(-drag * age)) / drag;
		at.y -= 0.5 * size.z * age * age;
		float s = mix(size.x, size.y, 1.0 - (1.0 - p) * (1.0 - p));
		vec2 q = VERTEX.xy * 2.0;
		if (more.z > 1.5) {
			float a = more.x;
			q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * q * s;
			vec3 v = (VIEW_MATRIX * vec4(at + vec3(q.x, 0.0, -q.y), 1.0)).xyz; // at an angle of a, it looks that way
			VERTEX = v * (1.0 - 0.25 / length(v));
		} else {
			float a = more.x;
			if (more.z > 0.5) {
				vec2 d = (VIEW_MATRIX * vec4(way, 0.0)).xy;
				a = atan(d.y, d.x);
				q.x += 0.86;
			}
			q.y += UPRIGHT[s_];
			q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * q * s;
			vec3 mid = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
			mid *= 1.0 - (0.35 + s * 0.8) / length(mid); // clear of the ground it lies on
			VERTEX = mid + vec3(q, 0.0);
		}
	}
}

vec3 film(vec2 uv, float f) {
	vec2 cell = vec2(mod(f, 8.0), floor(f / 8.0));
	return texture(films, vec3((cell + clamp(uv, 0.008, 0.992)) / 8.0, kind.x)).rgb;
}

// what burns, from a glimmer to white
vec3 burn(float h, int pal) {
	vec3 deep, mid, high;
	if (pal == 7) {
		return vec3(0.0);
	}
	if (pal == 0) { deep = vec3(0.55, 0.05, 0.004); mid = vec3(1.55, 0.36, 0.03); high = vec3(2.3, 1.15, 0.32); }
	else if (pal == 1) { deep = vec3(0.42, 0.13, 0.005); mid = vec3(1.4, 0.68, 0.06); high = vec3(2.1, 1.65, 0.6); }
	else if (pal == 2) { deep = vec3(0.01, 0.10, 0.26); mid = vec3(0.08, 0.72, 1.25); high = vec3(0.9, 1.9, 2.2); }
	else if (pal == 3) { deep = vec3(0.05, 0.14, 0.01); mid = vec3(0.32, 0.92, 0.10); high = vec3(1.2, 1.9, 0.62); }
	else if (pal == 4) { deep = vec3(0.12, 0.01, 0.20); mid = vec3(0.62, 0.11, 1.10); high = vec3(1.6, 0.95, 2.2); }
	else if (pal == 6) { deep = vec3(0.16, 0.12, 0.09); mid = vec3(0.85, 0.72, 0.52); high = vec3(1.7, 1.55, 1.25); }
	else { deep = vec3(0.30, 0.01, 0.01); mid = vec3(1.25, 0.10, 0.05); high = vec3(2.0, 0.9, 0.5); }
	vec3 c = deep * smoothstep(0.05, 0.35, h);
	c = mix(c, mid, smoothstep(0.28, 0.62, h));
	return mix(c, high, smoothstep(0.62, 1.0, h));
}

void fragment() {
	vec2 uv = UV;
	if (kind.z > 0.5 && (kind.x < 10.5 || kind.x > 12.5) && (kind.x < 1.5 || kind.x > 2.5) && kind.x != 5.0) {
		uv.x = 1.0 - uv.x; // twice as many films
	}
	float f = p * 62.99;
	if (kind.x == 9.0 || kind.x == 10.0) { // at first it is only a ball
		f = 5.0 + p * 57.99;
	}
	if (kind.x == 6.0) { // the flame goes on
		f = mod(kind.w * 30.0 + kind.z * 64.0, 63.0);
	}
	float a = floor(f);
	vec3 t = mix(film(uv, a), film(uv, min(a + 1.0, 63.0)), f - a);
	float cover = t.g * tint.a;
	int pal = int(kind.y + 0.5);
	vec3 c;
	if (pal == 8) { // a liquid: its own colour, and where it shines
		c = tint.rgb * tint.rgb * (0.30 + 1.15 * t.b) * mix(sky, sun, t.b) * 1.5 + vec3(0.8) * sun * t.r * 0.8;
		cover *= smoothstep(1.0, 0.85, p);
	} else {
		float h = t.r;
		vec3 light = mix(sky * 0.65, sun * 1.25, smoothstep(0.15, 0.95, t.b)) * (0.35 + 0.85 * t.b);
		c = tint.rgb * tint.rgb * light;
		c += burn(0.55, pal) * 0.30 * exp(-kind.w * 7.0) * (1.05 - t.b); // lit from within while it burns
		float own = pal == 7 ? 0.0 : smoothstep(0.04, 0.30, h); // 7: dust, that never burns
		cover *= mix(0.62, 1.0, own); // who stands in smoke is still seen
		if (kind.x == 6.0) {
			float env = smoothstep(0.0, 0.12, p) * smoothstep(1.0, 0.6, p);
			cover *= env;
		}
		c = mix(c, burn(h * 1.12, pal), own);
		if (kind.x == 8.0 || (kind.x > 10.5 && kind.x < 13.5)) { cover = own * tint.a; c = burn(h * 1.12, pal) * 1.15; }
	}
	if (cover < 0.004) {
		discard;
	}
	ALBEDO = c * cover;
	ALPHA = cover * ((kind.x == 8.0 || (kind.x > 10.5 && kind.x < 13.5)) ? 0.35 : 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
}
