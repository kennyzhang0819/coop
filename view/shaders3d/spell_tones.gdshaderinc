// The paints of spells: four tones each, dark edge, body, light, core. Written as seen. The order is that of `Spells.PAINTS`.
const vec3 PAINT[92] = vec3[](
	vec3(0.07, 0.17, 0.42), vec3(0.18, 0.46, 0.88), vec3(0.50, 0.82, 1.00), vec3(0.93, 0.99, 1.00), // 0 blue: Humans' light
	vec3(0.36, 0.09, 0.09), vec3(0.79, 0.25, 0.06), vec3(1.00, 0.61, 0.14), vec3(1.00, 0.94, 0.62), // 1 fire
	vec3(0.56, 0.57, 0.64), vec3(0.68, 0.69, 0.74), vec3(0.79, 0.79, 0.81), vec3(0.89, 0.88, 0.86), // 2 steam
	vec3(0.35, 0.22, 0.17), vec3(0.72, 0.55, 0.36), vec3(0.93, 0.83, 0.62), vec3(1.00, 0.97, 0.87), // 3 bone
	vec3(0.14, 0.22, 0.05), vec3(0.37, 0.52, 0.08), vec3(0.71, 0.84, 0.17), vec3(0.96, 1.00, 0.66), // 4 bile
	vec3(0.48, 0.39, 0.32), vec3(0.61, 0.51, 0.39), vec3(0.73, 0.63, 0.48), vec3(0.83, 0.74, 0.58), // 5 dust
	vec3(0.08, 0.25, 0.15), vec3(0.20, 0.52, 0.20), vec3(0.56, 0.82, 0.28), vec3(0.93, 1.00, 0.66), // 6 leaf
	vec3(0.44, 0.10, 0.22), vec3(0.88, 0.34, 0.50), vec3(1.00, 0.68, 0.79), vec3(1.00, 0.95, 0.94), // 7 petal
	vec3(0.55, 0.26, 0.05), vec3(0.94, 0.60, 0.10), vec3(1.00, 0.84, 0.35), vec3(1.00, 0.98, 0.78), // 8 sun
	vec3(0.18, 0.06, 0.33), vec3(0.47, 0.18, 0.78), vec3(0.76, 0.50, 1.00), vec3(0.97, 0.89, 1.00), // 9 rot: the Blight's crystal
	vec3(0.24, 0.21, 0.27), vec3(0.33, 0.30, 0.35), vec3(0.43, 0.40, 0.43), vec3(0.54, 0.50, 0.51), // 10 smoke
	vec3(0.04, 0.28, 0.33), vec3(0.11, 0.60, 0.62), vec3(0.45, 0.90, 0.82), vec3(0.92, 1.00, 0.95), // 11 dew
	vec3(0.04, 0.10, 0.24), vec3(0.14, 0.29, 0.52), vec3(0.62, 0.79, 0.94), vec3(0.97, 0.99, 1.00), // 12 night: the Plants' moonlight. No violet: that is the Blight's alone
	vec3(0.33, 0.04, 0.07), vec3(0.72, 0.13, 0.12), vec3(0.98, 0.40, 0.27), vec3(1.00, 0.86, 0.68), // 13 blood
	vec3(0.17, 0.11, 0.10), vec3(0.31, 0.21, 0.16), vec3(0.46, 0.34, 0.25), vec3(0.62, 0.49, 0.37), // 14 earth
	vec3(0.22, 0.25, 0.14), vec3(0.34, 0.37, 0.18), vec3(0.47, 0.50, 0.24), vec3(0.64, 0.66, 0.36), // 15 mire
	vec3(0.16, 0.34, 0.55), vec3(0.42, 0.68, 0.86), vec3(0.74, 0.91, 0.98), vec3(0.97, 1.00, 1.00), // 16 ice
	vec3(0.48, 0.13, 0.10), vec3(0.95, 0.43, 0.34), vec3(1.00, 0.74, 0.62), vec3(1.00, 0.97, 0.94), // 17 coral
	vec3(0.08, 0.06, 0.08), vec3(0.80, 0.07, 0.11), vec3(1.00, 0.45, 0.26), vec3(1.00, 0.90, 0.72), // 18 hunger: black, red, ember
	vec3(0.02, 0.20, 0.20), vec3(0.05, 0.62, 0.57), vec3(0.45, 1.00, 0.93), vec3(0.96, 1.00, 0.97), // 19 gaze: the Regard's light
	vec3(0.42, 0.38, 0.31), vec3(0.72, 0.69, 0.60), vec3(0.92, 0.90, 0.83), vec3(0.99, 0.98, 0.94), // 20 ivory: its lids
	vec3(0.06, 0.13, 0.08), vec3(0.33, 0.58, 0.04), vec3(0.63, 0.90, 0.10), vec3(0.92, 1.00, 0.62), // 21 spore: the light of Underneath
	vec3(0.05, 0.10, 0.07), vec3(0.10, 0.18, 0.13), vec3(0.19, 0.30, 0.20), vec3(0.36, 0.48, 0.28)  // 22 humus: its caps and threads
);

// t from 0 to 1, cut into the four tones; `soft` is how much one runs into the next
vec3 paint(int which, float t, float soft) {
	int i = which * 4;
	vec3 c = mix(PAINT[i], PAINT[i + 1], smoothstep(0.30 - soft, 0.30 + soft, t));
	c = mix(c, PAINT[i + 2], smoothstep(0.55 - soft, 0.55 + soft, t));
	return mix(c, PAINT[i + 3], smoothstep(0.82 - soft, 0.82 + soft, t));
}

// What is light shines: its core is over 1 and blooms, its light tone is near it. 0 for paint that is matter.
const float SHINES[23] = float[](1.0, 1.0, 0.0, 0.15, 0.1, 0.0, 0.15, 0.55, 1.0, 1.0, 0.0, 0.8, 0.9, 0.5, 0.0, 0.0, 0.5, 0.8, 0.8, 1.0, 0.1, 0.9, 0.0);

vec3 shine(vec3 c, int which, float t, float much) {
	return c * (1.0 + SHINES[which] * much * (0.35 * smoothstep(0.50, 0.60, t) + 1.9 * smoothstep(0.80, 0.86, t)));
}
