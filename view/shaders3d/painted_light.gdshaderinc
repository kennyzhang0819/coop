// One light for all that is painted: units, cliffs, trees, props, ground. docs/painted.md, "One light".
// The numbers are the map's: "paint" in its theme (data/land/themes/), set by view/light3d.gd. Render mode: ambient_light_disabled.
//
// fragment():  painted(col, hollow, metal, ALBEDO, EMISSION);     // col: linear; hollow: 1 open .. 0 deep; metal 0 .. 1
// light():     DIFFUSE_LIGHT += painted_sun(NORMAL, LIGHT, LIGHT_COLOR, ATTENUATION, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);

#include "colour.gdshaderinc"
global uniform vec3 paint_sun; // the way to the sun, in the world
global uniform vec3 paint_lit; // what a colour is multiplied with on the sunny side
global uniform vec3 paint_shade; // and on the other, and in a shadow
global uniform vec4 paint_how; // x: how soft the borders between the tones are, y: how bright the darkest thing is, z: how much a hollow dims, w: free

float paint_grey(vec3 c) {
	return dot(c, vec3(0.3, 0.6, 0.1));
}

// The colour in shade: never black, and what is darker than the floor takes on the shade's own hue.
vec3 paint_shaded(vec3 col, float hollow) {
	vec3 c = col * paint_shade * mix(1.0, hollow, paint_how.z);
	float need = max(paint_how.y - paint_grey(c), 0.0);
	return c + paint_shade / max(paint_grey(paint_shade), 0.01) * need * 0.8;
}

void painted(vec3 col, float hollow, float metal, out vec3 albedo, out vec3 emission) {
	emission = paint_shaded(col, hollow);
	vec3 lit = col * paint_lit * mix(1.0, hollow, paint_how.z * 0.5) * (1.0 + 0.25 * metal) + vec3(0.05) * metal;
	albedo = max(lit + vec3(paint_how.y * 0.6) - emission, vec3(0.0));
}

// A unit's or a house's, with the numbers of view/colour.gd: its planes further apart, and the sun tans it less.
void painted_unit(vec3 col, float hollow, float metal, out vec3 albedo, out vec3 emission) {
	col = graded(col * 1.24, paint_unit.x, paint_unit.y, 0.0, 0.41, 0.0) / 1.24; // the sunny side is made that much brighter (unit_painted.gdshader)
	hollow = pow(max(hollow, 0.001), 1.0 / paint_unit.z);
	float tan_ = paint_unit.w * (1.0 - paint_night);
	vec3 sun = mix(paint_lit, vec3(paint_grey(paint_lit)), tan_);
	emission = col * paint_shade * paint_unit.z * mix(1.0, hollow, paint_how.z);
	float need = max(paint_how.y * paint_unit.z * paint_unit.z - paint_grey(emission), 0.0);
	emission += paint_shade / max(paint_grey(paint_shade), 0.01) * need * 0.8;
	vec3 lit = col * sun * mix(1.0, hollow, paint_how.z * 0.5) * (1.0 + 0.25 * metal) + vec3(0.05) * metal;
	albedo = max(lit + vec3(paint_how.y * 0.6) - emission, vec3(0.0));
}

// 0 away from the sun, 0.62 beside it, 1 toward it, with soft borders.
float paint_side(float d) {
	float s = paint_how.x;
	return 0.60 * smoothstep(0.10 - s, 0.10 + s, d) + 0.40 * smoothstep(0.58 - s, 0.58 + s, d);
}

// Lamps that are not the sun (a shot, a vent) add what they always did; the map's fill light adds nothing.
vec3 painted_sun(vec3 normal, vec3 light, vec3 color, float attenuation, bool directional, mat4 view) {
	if (directional) {
		vec3 sun = normalize((view * vec4(paint_sun, 0.0)).xyz);
		return dot(light, sun) > 0.97 ? vec3(paint_side(dot(normal, light)) * attenuation) : vec3(0.0);
	}
	return color / PI * attenuation * clamp(dot(normal, light) * 0.5 + 0.5, 0.0, 1.0);
}

// How much sun the painted shade of trees and cliffs leaves at a place: 1 all, 0 none. "open" of the map's look; white where a map
// has no such picture. What flies high is above it. Cheap enough for each vertex.
global uniform sampler2D paint_open_map : filter_linear, repeat_disable;
global uniform vec4 paint_open_box; // x0, y0, x1, y1

float paint_open(vec3 world) {
	vec2 uv = (world.xz - paint_open_box.xy) / (paint_open_box.zw - paint_open_box.xy);
	return mix(textureLod(paint_open_map, uv, 0.0).r, 1.0, smoothstep(4.0, 6.0, world.y));
}
