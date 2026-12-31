shader_type spatial;
render_mode depth_draw_opaque, cull_back, skip_vertex_transform, specular_disabled;
// Debris: lumps that fly, tumble, land and sink away.
// columns: way, (size, floor under it, fall), (long, turn, 0), place. custom: born, life, shape, seed

uniform float now = 0.0;
varying float hot;

mat3 turn(vec3 k, float a) {
	float c = cos(a), s = sin(a);
	vec3 t = k * (1.0 - c);
	return mat3(vec3(t.x * k.x + c, t.x * k.y + s * k.z, t.x * k.z - s * k.y), vec3(t.y * k.x - s * k.z, t.y * k.y + c, t.y * k.z + s * k.x), vec3(t.z * k.x + s * k.y, t.z * k.y - s * k.x, t.z * k.z + c));
}

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	float p = age / max(INSTANCE_CUSTOM.y, 0.001);
	if (p < 0.0 || p >= 1.0) {
		VERTEX = vec3(0.0, 0.0, 1000.0);
	} else {
		vec3 way = MODEL_MATRIX[0].xyz, size = MODEL_MATRIX[1].xyz, more = MODEL_MATRIX[2].xyz, o = MODEL_MATRIX[3].xyz;
		// when it meets the ground, it lies there
		float h = max(0.0, o.y - size.y);
		float land = (way.y + sqrt(max(0.0, way.y * way.y + 2.0 * size.z * h))) / size.z;
		float t = min(age, land);
		vec3 at = o + way * t - vec3(0.0, 0.5 * size.z * t * t, 0.0);
		at += vec3(way.x, 0.0, way.z) * 0.12 * (1.0 - exp(-6.0 * max(0.0, age - land)));
		at.y -= smoothstep(0.75, 1.0, p) * size.x * 1.5;
		float s = INSTANCE_CUSTOM.w * 6.283;
		mat3 r = turn(normalize(vec3(sin(s * 3.0), cos(s * 5.0), sin(s * 7.0) + 0.1)), s + more.y * t);
		vec3 v = r * (VERTEX * vec3(size.x * more.x, size.x, size.x * 0.8));
		VERTEX = (VIEW_MATRIX * vec4(at + v, 1.0)).xyz;
		NORMAL = normalize((VIEW_MATRIX * vec4(r * NORMAL, 0.0)).xyz);
		hot = COLOR.a * smoothstep(0.5, 0.0, p);
	}
}

void fragment() {
	ALBEDO = pow(COLOR.rgb, vec3(2.2));
	ROUGHNESS = 0.9;
	EMISSION = vec3(1.0, 0.4, 0.1) * hot * 0.8;
}
