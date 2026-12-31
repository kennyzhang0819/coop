shader_type spatial;
render_mode specular_disabled;
#include "texel.gdshaderinc"

// layers: 0 low, 1 high, 2 patch, 3 pad, 4 rock, 5 wall, 6 deck of a bridge, 7 its side
uniform sampler2DArray skin : source_color, filter_nearest, repeat_enable;
uniform sampler2D splat : filter_linear, repeat_disable; // patch, pad, shade, rubble
uniform vec2 splat_from;
uniform vec2 splat_size;
uniform sampler2D blocks : filter_nearest, repeat_disable; // how high each block is
uniform vec4 tracks = vec4(-999.0); // z of the rails
uniform float deep = -7.0;
uniform float wet = -999.0; // height of the water

varying vec3 at;
varying flat vec4 kind; // high ground, rock, wall, looks sideways
varying float shade;
varying float dots;
uniform sampler2D baked : source_color, filter_nearest, repeat_disable; // the tops as `top` makes them, a pixel a texel
uniform vec2 baked_from; // the texel of its corner
uniform float baked_sin = 0.0; // for which angle; 0: there is none
varying vec2 down; // metres under the edge above, metres over the foot

void vertex() {
	at = VERTEX;
	kind = COLOR;
	down = UV;
}

vec4 take(vec2 q, float layer) {
	return texelFetch(skin, ivec3(ivec2(mod(q, 128.0)), int(layer)), 0);
}

float high(vec2 p) {
	return texelFetch(blocks, ivec2(floor((p - splat_from - 0.25) * 2.0)), 0).r;
}

// 1 where a drop begins, below 0 at the foot of what rises
float brink(vec2 p) {
	float h = high(p), out_ = 0.0;
	vec2 t = vec2(T, T / pix_sin);
	for (int i = 0; i < 4; i++) {
		vec2 o = vec2(i == 0 ? 1.0 : (i == 1 ? -1.0 : 0.0), i == 2 ? 1.0 : (i == 3 ? -1.0 : 0.0));
		float one = high(p + o * t) - h, few = high(p + o * t * 3.0) - h, more = high(p + o * t * 6.0) - h;
		if (one < -0.2) {
			return i == 0 ? 0.7 : (i == 3 ? 1.5 : 1.0);
		}
		if (i == 3 && few < -0.2) {
			return 0.6;
		}
		if (few > 0.2) {
			out_ = -1.0;
		} else if (more > 0.2) {
			out_ = min(out_, -0.5);
		}
	}
	// a cliff that looks away from us is not seen: the ground beyond it lies in its shade
	for (int k = 0; k < 3; k++) {
		if (high(p + vec2(0.0, 1.9 + float(k) * 0.55)) - h > 1.0) {
			vec2 q = floor(p / t);
			out_ = min(out_, k == 0 ? -1.0 : (k == 1 ? -0.75 : -0.4 * mod(q.x + q.y, 2.0)));
			break;
		}
	}
	return out_;
}

vec3 top(vec2 q) {
	vec2 p = (q + 0.5) * vec2(T, T / pix_sin);
	float a = soft(p * 0.21), b0 = soft(p * 0.21 + 91.0);
	float broad0 = soft(p * 0.43 + 17.0) * 0.6 + soft(p * 1.3) * 0.25 + soft(p * 4.0) * 0.15;
	// where on the texture we are, by broad patches, so that it does not repeat
	vec2 m = q + vec2(a > 0.5 ? 47.0 : 0.0, b0 > 0.5 ? 71.0 : 0.0) + floor(p / 23.0) * 13.0;
	vec4 s = texture(splat, (p - splat_from) / splat_size);
	vec4 c = take(m, kind.x > 0.5 ? 1.0 : 0.0);
	float broad = take(floor(q / 5.0) + 31.0, 2.0).a;
	float rubble = max(kind.y, s.a * 0.9);
	vec4 patch_ = take(m + 40.0, 2.0);
	float w = s.r + (patch_.a - c.a) * 0.35 + (broad - 0.2) * 0.9 - 0.62;
	if (w > 0.0) {
		c = w < 0.05 ? vec4(patch_.rgb * 0.72, 0.3) : patch_;
	}
	vec2 slab = floor(q / 16.0);
	vec2 mid = (slab * 16.0 + 8.0) * vec2(T, T / pix_sin);
	float paved = texture(splat, (mid - splat_from) / splat_size).g + (luck(slab) - 0.5) * 0.5;
	c.rgb *= 0.84 + floor(broad0 * 5.0) * 0.085;
	if (paved > 0.55 && kind.y < 0.5) {
		c = take(q, 3.0);
	}
	vec4 rock = take(m, 4.0);
	w = rubble + (rock.a - 0.3) * 0.5 - 0.55;
	if (w > 0.0) {
		c = w < 0.06 && kind.y < 0.5 ? vec4(rock.rgb * 0.6, 0.3) : rock;
	}
	for (int i = 0; i < 4; i++) {
		float z = (p.y - tracks[i]) / T;
		if (abs(z) < 34.0) {
			float x = mod(q.x, 17.0);
			float bed = step(abs(z), 28.0);
			if (abs(z) < 31.0) {
				c.rgb = mix(c.rgb, take(m, 2.0).rgb * 0.8, 0.85);
			}
			if (x < 8.0 && bed > 0.5) {
				vec3 wood = mix(vec3(0.115, 0.052, 0.03), vec3(0.21, 0.105, 0.055), luck(vec2(floor(q.x / 17.0), 3.0)));
				c.rgb = wood * (x < 1.0 || x > 6.5 ? 0.45 : 0.85 + 0.35 * step(0.7, luck(vec2(floor(q.x / 3.0), q.y))));
			}
			float r = abs(abs(z) - 17.0);
			if (r < 2.4) {
				c.rgb = r < 0.9 ? vec3(0.56, 0.57, 0.64) : vec3(0.13, 0.12, 0.17);
			}
		}
	}
	if (kind.x > 0.4 && kind.x < 0.6) {
		return take(q, 6.0).rgb * (0.92 + floor(broad0 * 4.0) * 0.05);
	}
	if (kind.w > 0.5) { // ramps are steps, a line at every twelfth of their height
		c.rgb = mix(take(q, 3.0).rgb, c.rgb, 0.25);
		float rise = fract(at.y * 6.0);
		c.rgb *= rise > 0.8 ? 1.35 : (rise < 0.16 ? 0.62 : 1.0);
	}
	float b = kind.w > 0.5 ? 0.0 : brink(p);
	c.rgb *= at.y > 1.0 ? 1.07 : 0.93; // what lies high is lighter
	c.rgb *= b > 0.0 ? 1.0 + b * 0.75 : 1.0 + b * 0.5;
	return c.rgb * (1.0 - floor(s.b * 4.0) / 4.0 * 0.3);
}

vec3 wall(vec2 q, float under, float over) {
	bool bridge = kind.x > 0.4 && kind.x < 0.6;
	vec3 c = take(q, bridge ? 7.0 : 5.0).rgb;
	// what grows above hangs over the edge
	float rag = 2.0 + floor(luck(vec2(floor(q.x / 2.0), 5.0)) * 3.0) + floor(luck(vec2(floor(q.x / 7.0), 9.0)) * 3.0);
	float n = floor(under / (T / pix_cos));
	if (bridge) {
		c = n < 4.0 ? take(vec2(q.x, n), 6.0).rgb * (n < 1.0 ? 1.4 : 0.7) : c * step(under, 5.0 + luck(vec2(floor(q.x / 32.0), 2.0)) * 3.0);
	} else if (n < rag) {
		c = take(vec2(q.x, n * 3.0), kind.y > 0.5 ? 4.0 : (kind.x > 0.5 ? 1.0 : 0.0)).rgb * (n < 1.0 ? 1.5 : 1.0);
	} else if (n < rag + 2.0) {
		c *= 0.45;
	}
	c *= mix(0.5, 1.0, steps(smoothstep(0.0, 1.0, over), 4.0));
	float gone = smoothstep(-0.8, deep * 0.75, at.y);
	c = mix(c, void_col, steps(gone, 8.0));
	return c;
}

// What lies, out of the picture. A texel whose middle is on another block takes its neighbour's colour.
vec3 kept(vec2 q) {
	vec2 size = vec2(T, T / baked_sin);
	float h = high(at.xz);
	for (int i = 0; i < 3 && abs(high((q + 0.5) * size) - h) > 0.2; i++) {
		q += i == 0 ? vec2(0.0, (q.y + 0.5) * size.y > at.z ? -1.0 : 1.0) : (i == 1 ? vec2((q.x + 0.5) * size.x > at.x ? -1.0 : 1.0, 0.0) : vec2(0.0));
	}
	return texelFetch(baked, ivec2(q - baked_from), 0).rgb;
}

void fragment() {
	bool stands = kind.z > 0.5;
	bool known = !stands && baked_sin > 0.0; // also from the free camera, or the ground would change under it
	vec2 size = stands ? vec2(T, T / pix_cos) : vec2(T, T / (known ? baked_sin : pix_sin));
	vec2 p = stands ? (kind.w > 0.5 ? at.zy : at.xy) : at.xz;
	vec2 u = p / size, first, share;
	texels(u, fwidth(u), first, share);
	vec3 c = vec3(0.0);
	dots = dither(floor(u));
	for (int i = 0; i < 4; i++) {
		vec2 o = vec2(float(i & 1), float(i >> 1));
		float w = mix(1.0 - share.x, share.x, o.x) * mix(1.0 - share.y, share.y, o.y);
		if (w > 0.01) {
			c += w * (stands ? wall(first + o, down.x, down.y) : (known ? kept(first + o) : top(first + o)));
		}
	}
	vec2 mid = (floor(u) + 0.5) * size;
	vec3 centre = stands ? (kind.w > 0.5 ? vec3(at.x, mid.y, mid.x) : vec3(mid, at.z)) : vec3(mid.x, at.y, mid.y);
	shade = cloud(centre.xz, TIME);
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	LIGHT_VERTEX = (VIEW_MATRIX * vec4(centre + up * 0.06, 1.0)).xyz;
	if (at.y < wet) {
		c *= vec3(0.35, 0.6, 0.65);
	}
	ALBEDO = fogged(c, centre.xz);
	ROUGHNESS = 1.0;
}

void light() {
	float d = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float a = ATTENUATION;
	if (LIGHT_IS_DIRECTIONAL) {
		a *= shade;
	} else {
		a = floor(a * 6.0 + dots) / 6.0;
		d = d * 0.6 + 0.4;
	}
	DIFFUSE_LIGHT += d * a * LIGHT_COLOR / PI;
}
