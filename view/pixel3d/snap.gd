extends RefCounted
## The shaders of the effects (view/shaders3d/fx_*.gdshader) turned into pixel art as they are loaded: every pixel of a
## texel is worked out at the texel's middle, in few tones, with a dither where something is half there.
## `px` pixels a texel is wide, `grid` where the grid stands: both set for all by style.gd.

const HEAD := """
uniform float px = 2.0;
uniform vec2 grid = vec2(0.0);

float bayer(vec2 c) {
	vec2 q = mod(c, 4.0);
	int i = int(q.x) + int(q.y) * 4;
	int m[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5};
	return (float(m[i]) + 0.5) / 16.0;
}

// fragment
"""
const START := """	vec2 cell_ = floor((FRAGCOORD.xy - grid) / px);
	vec2 off_ = (cell_ + 0.5) * px + grid - FRAGCOORD.xy;
	vec2 uv_ = UV + dFdx(UV) * off_.x + dFdy(UV) * off_.y;
"""
const END := """
	{ // few tones
		float dots_ = bayer(cell_);
		float a_ = ALPHA, q_ = floor(a_ * TONES + dots_) / TONES;
		vec3 c_ = ALBEDO;
		float top_ = max(max(c_.r, c_.g), c_.b);
		if (a_ > 0.03) {
			c_ *= q_ / a_;
		} else {
			c_ *= floor(sqrt(top_) * 7.0 + dots_) / 7.0 / max(sqrt(top_), 0.001);
		}
		if (max(q_, max(max(c_.r, c_.g), c_.b)) < 0.004) {
			discard;
		}
		ALBEDO = c_ * GAIN;
		ALPHA = min(q_, 1.0);
	}
}
"""
static var _made := {}


static func shader(name: String) -> Shader:
	if not _made.has(name):
		var s := Shader.new()
		s.code = _turned(name, FileAccess.get_file_as_string("res://view/shaders3d/%s.gdshader" % name))
		_made[name] = s
	return _made[name]


static func _turned(name: String, code: String) -> String:
	code = code.replace('#include "', '#include "res://view/shaders3d/')
	var at := code.find("void fragment()")
	var before := code.substr(0, at)
	var body := code.substr(code.find("{", at) + 1).strip_edges(false, true).trim_suffix("}")
	body = _word(body, "UV", "uv_")
	var start := START
	var smooth_ := {"fx_zone": ["at"], "fx_shell": ["way"], "fx_moss": []}.get(name, []) as Array
	for v: String in smooth_:
		var kind := "vec2" if name == "fx_zone" else "vec3"
		start += "\t%s %s_ = %s + dFdx(%s) * off_.x + dFdy(%s) * off_.y;\n" % [kind, v, v, v, v]
		body = _word(body, v, v + "_")
	if name == "fx_puff": # smoke is clumps of a few greys that crumble, not a haze
		var from := body.find("a = smoothstep(0.0, 0.22, e)")
		var to := body.find("add = a;", from)
		assert(from > 0)
		body = body.substr(0, from) + """e -= p * 0.45;
		a = step(0.03 + bayer(cell_) * 0.16, e) * step(d, 1.0) * smoothstep(0.0, 0.5, tint.a) * 0.9;
		c *= 0.62 + 0.2 * floor(clamp(dot(q, vec2(-0.45, 0.6)) + (n - 0.5) * 1.6 + 0.4 + e * 0.3, 0.0, 0.99) * 4.0 + bayer(cell_) * 0.3);
		""" + body.substr(to)
	match name:
		"fx_zone":
			start += "\tvec3 vertex_ = VERTEX + dFdx(VERTEX) * off_.x + dFdy(VERTEX) * off_.y;\n"
			body = _word(body, "VERTEX", "vertex_")
			body = body.replace("discard;", "ALPHA = 0.0; ALBEDO = vec3(0.0);")
		"fx_shell":
			start += "\tvec3 normal_ = normalize(NORMAL + dFdx(NORMAL) * off_.x + dFdy(NORMAL) * off_.y);\n"
			body = body.replace("dot(NORMAL, VIEW)", "dot(normal_, VIEW)")
		"fx_puff", "fx_streak", "fx_mark": # shapes change a dozen times in their life, while they move freely
			var end := before.find("\n}", before.find("void vertex()"))
			before = before.substr(0, end) + "\n\tp = floor(p * 14.0) / 14.0;" + before.substr(end)
	if name == "fx_moss": # it is solid ground
		start += "\tvec3 at_ = at + dFdx(at) * off_.x + dFdy(at) * off_.y;\n"
		body = _word(body, "at", "at_")
		return before + HEAD + "void fragment() {\n" + start + body + """
	{
		float v_ = max(max(ALBEDO.r, ALBEDO.g), ALBEDO.b);
		ALBEDO *= (floor(sqrt(v_) * 16.0 + bayer(cell_) * 0.8) + 0.3) / 16.0 / max(sqrt(v_), 0.01) * 1.25;
		ROUGHNESS = 1.0;
		SPECULAR = 0.0;
	}
}
"""
	var tones := {"fx_puff": 5.0, "fx_shell": 6.0, "fx_zone": 8.0, "fx_mark": 5.0}.get(name, 5.0) as float
	return before + HEAD + "void fragment() {\n" + start + body + END.replace("TONES", "%.1f" % tones).replace("GAIN", "0.92" if name != "fx_mark" else "1.0")


## `was` as a whole word, and not after a dot.
static func _word(code: String, was: String, now: String) -> String:
	var r := RegEx.create_from_string("(?<![\\w.])%s(?!\\w)" % was)
	return r.sub(code, now, true)
