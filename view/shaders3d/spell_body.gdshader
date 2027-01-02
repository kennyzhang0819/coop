shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_opaque, cull_disabled, shadows_disabled;
#include "colour.gdshaderinc"
#include "spell_tones.gdshaderinc"
// Things with a body: thorns, crystals, bombs, buds. A real transform. custom: paint, glow from 0 to 1, how light as a whole, 0
// color of a corner: red how light it is painted, green 1 where it takes the second paint. color: what it is multiplied with, and how much covers

varying flat vec4 kind;
varying vec3 own;
varying flat vec4 tint;

void vertex() {
	kind = INSTANCE_CUSTOM;
	tint = COLOR;
	own = vec3(UV, UV2.x);
}

void fragment() {
	if (tint.a < 0.99 && kind.x > 15.5 && !FRONT_FACING) { // one sees into the ice, not its back
		discard;
	}
	vec3 n = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	float lit = dot(n, normalize(vec3(-0.50, 0.68, 0.53))) * 0.42 + 0.42;
	float rim = pow(1.0 - abs(dot(n, VIEW)), 3.0);
	float t = mix(lit * 0.8 + own.x * 0.45 - 0.12, 0.55 + own.x * 0.3 + rim * 0.4, kind.y) + kind.z;
	ALBEDO = pow(paint(int((own.y > 0.5 ? own.z : kind.x) + 0.5), clamp(t, 0.0, 1.0), 0.05) * tint.rgb, vec3(2.2));
	ALPHA = tint.a < 0.99 && (own.x > 0.97 || own.x < 0.03) ? 0.96 : tint.a; // the edges of ice do not let through
	ALBEDO = vivid(ALBEDO);
}
