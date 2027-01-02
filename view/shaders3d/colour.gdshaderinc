// How strong colours come through: the numbers are view/colour.gd's, one place for units, land and effects. `now` leaves all as it is painted.
#ifndef COLOUR
#define COLOUR
global uniform vec4 paint_unit; // chroma, contrast, how deep its shade is, how much of the sun's tan goes
global uniform vec4 paint_land; // chroma, contrast, what counts as black, how much yellow goes from the greens
global uniform float paint_fx; // chroma of effects
global uniform vec3 paint_tone; // what the hour does to every colour of the land (view/daylight.gd)
global uniform float paint_night; // 0 by day to 1 (view/daylight.gd)

// A painted colour, linear, with more chroma and a wider range. Its hue stays; what is pale stays pale, skin does not turn orange, grass not
// acid, and light golds and whites keep their drawing. `mid` is the tone that stays as bright as it is.
vec3 graded(vec3 c, float chroma, float contrast, float black, float mid, float clean) {
	if (chroma == 1.0 && contrast == 1.0) {
		return c;
	}
	vec3 s = pow(max(c, vec3(0.0)), vec3(1.0 / 2.2));
	s.r -= clean * 0.34 * max(s.r - s.b, 0.0) * smoothstep(-0.03, 0.05, s.g - s.r); // what the warm light turns to mustard
	float g = dot(s, vec3(0.3, 0.6, 0.1));
	float to = max(g - black, 0.001) / (1.0 - black);
	to = to < mid ? mid * pow(to / mid, contrast) : mid + (to - mid) * mix(contrast, 1.0, smoothstep(mid, 1.05, to));
	to = to > 0.80 ? 0.80 + 0.20 * (1.0 - exp((0.80 - to) * 3.6)) : to; // nothing burns out
	vec3 d = s - g;
	float most = max(s.r, max(s.g, s.b)), width = most - min(s.r, min(s.g, s.b));
	float much = smoothstep(0.0, 0.09, width);
	float warm = smoothstep(0.0, 0.25, s.r - s.g) * smoothstep(0.02, 0.10, s.g - s.b) * smoothstep(0.50, 0.70, g) * (1.0 - smoothstep(0.26, 0.42, width)); // skin, bone, pale wood
	float leaf = smoothstep(0.02, 0.10, s.g - s.r) * smoothstep(0.10, 0.24, s.g - s.b); // young grass
	float sand = clean * smoothstep(0.02, 0.09, s.r - s.g); // the land's own warm tones
	float k = 1.0 + (chroma - 1.0) * much * (1.0 - 0.60 * warm) * (1.0 - 0.30 * leaf) * (1.0 - 0.75 * sand);
	d *= k * mix(1.0, clamp(to / max(g, 0.02), 0.5, 1.3), 0.45);
	float over = max(d.r, max(d.g, d.b)), under = -min(d.r, min(d.g, d.b)); // within what a screen can show, so that the hue does not turn
	d *= min(1.0, min(max(1.0 - to, 0.06) / max(over, 0.001), to / max(under, 0.001)));
	return pow(max(to + d, vec3(0.0)), vec3(2.2));
}

// Light that is drawn as light: its glow stays as bright, its colour comes through.
vec3 vivid(vec3 c) {
	return max(mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, paint_fx), vec3(0.0));
}
#endif
