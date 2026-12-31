shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
#include "fog.gdshaderinc"

// sparks that fly up in bursts and fall. INSTANCE_CUSTOM: own number, seconds from burst to burst, how high, how wide
uniform float gain = 1.0;
varying vec3 at;
varying float heat;

vec3 path(vec3 o, vec4 k, float t) {
	float a = k.x * 251.0;
	vec3 v = vec3(cos(a) * k.w, k.z * (0.6 + 0.4 * fract(k.x * 17.0)), sin(a) * k.w) * (0.4 + 0.6 * fract(k.x * 31.0));
	return o + v * t * vec3(1.0, 4.0, 1.0) - vec3(0.0, 4.0 * k.z * t * t, 0.0);
}

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	vec4 k = INSTANCE_CUSTOM;
	float beat = TIME / k.y + fract(o.x * 0.37 + o.z * 0.21);
	float t = clamp(fract(beat) * k.y / 1.1 - fract(k.x * 7.0) * 0.35, 0.0, 1.2);
	at = path(o, k, t);
	vec3 way = normalize(at - path(o, k, t - 0.04) + vec3(0.0001));
	vec3 side = normalize(cross(way, INV_VIEW_MATRIX[2].xyz));
	heat = t > 0.0 && t < 1.2 ? 1.0 - t / 1.2 : 0.0;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + (side * VERTEX.x * 0.045 + way * VERTEX.y * 0.24) * step(0.001, heat), 1.0);
}

void fragment() {
	ALBEDO = fogged(vec3(3.2, 1.3, 0.35), at.xz) * heat * gain * smoothstep(0.5, 0.1, abs(UV.x - 0.5));
}
