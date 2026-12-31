shader_type spatial;
render_mode specular_schlick_ggx;
#include "fog.gdshaderinc"
#include "mesa_sand.gdshaderinc"

// stone, bone and bronze, baked: colour with glow in alpha; normal x, y, roughness, metal
uniform float bury = 0.0; // 1 for cliffs and ledges
uniform vec3 haze : source_color = vec3(0.36, 0.22, 0.17);

void vertex() {
	vec3 v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	STAND(v)
	// a top that lies all but level with the land goes under it, or its cut edge shows
	float sinks = bury * smoothstep(0.55, 0.28, over) * smoothstep(0.60, 0.85, NORMAL.y) * step(-0.6, over);
	VERTEX.y -= sinks * (max(over, 0.0) + 0.05);
}

void fragment() {
	vec4 c = texture(skin, UV);
	vec4 n = texture(bump, UV);
	NORMAL_MAP = vec3(n.rg, 1.0);
	vec3 up = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float lies;
	vec3 a = sanded(c.rgb * tint, up, 1.0 - c.a, at, over, lies);
	float sunk = smoothstep(-1.5, -8.0, at.y);
	a = mix(a, haze * 0.5, sunk * 0.9);
	ALBEDO = fogged(a, at.xz);
	EMISSION = fogged(c.rgb * c.a * 2.6 + haze * sunk * 0.45, at.xz);
	METALLIC = n.a * 0.55 * (1.0 - lies) * (1.0 - sunk);
	ROUGHNESS = mix(n.b, 0.95, lies);
	SPECULAR = 0.35;
}
