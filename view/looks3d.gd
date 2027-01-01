extends RefCounted
## What each map looks like in 3D. `sunk` lists boxes of cells whose rock falls away instead of rising: whatever lies
## south of where one walks should. `sky` is the light from above, `bounce` that from below, `units` tones the models.

const ALL := {
	"trains": {"seed": 3, "exposure": 1.2, "units": 1.0, "slabs": 1.0, "gloss": 0.2, "sunk": [[-20, 86, 160, 130]], "deep": -9.0, "tall": 2.6, "wall": "columns", "void": Color("0d0b12"),
		"tint_low": Color(1.08, 0.98, 0.86), "tint_high": Color(1.2, 1.16, 1.12), "drift": Color(0.86, 0.94, 1.12), "swell": 0.55,
		"sun": Color("ffcf9c"), "sun_power": 2.6, "sun_way": Vector3(-0.72, 0.8, 0.42), "fill": Color("7a8cf0"), "fill_power": 0.55,
		"sky": Color("7f8cc8"), "bounce": Color("5a4038"), "ambient_power": 0.75},
	"nights": {"seed": 8, "units": 1.0, "sunk": [[18, 28, 106, 90]], "deep": -2.6, "water": -0.75, "tall": 2.3, "wall": "boulders", "void": Color("070d10"),
		"tint_low": Color(1.1, 1.1, 1.05), "tint_high": Color(0.82, 0.96, 0.92), "drift": Color(1.12, 1.02, 0.86), "swell": 0.6,
		"sun": Color("cfe0ff"), "sun_power": 2.0, "sun_way": Vector3(-0.7, 0.82, 0.45), "fill": Color("4fa0b8"), "fill_power": 0.5,
		"sky": Color("7aa6c8"), "bounce": Color("2c4438"), "ambient_power": 0.75},
	"bell": {"seed": 5, "units": 1.0, "sunk": [[-20, 101, 160, 140]], "deep": -9.0, "tall": 2.7, "wall": "beds", "void": Color("170d09"),
		"tint_low": Color(0.98, 0.95, 0.92), "tint_high": Color(1.0, 1.0, 0.98), "drift": Color(1.06, 0.92, 0.82), "swell": 0.75,
		"sun": Color("ffe9c4"), "sun_power": 2.5, "sun_way": Vector3(-0.72, 0.82, 0.42), "fill": Color("86a4e8"), "fill_power": 0.45,
		"sky": Color("9ab4e0"), "bounce": Color("8a5a3a"), "ambient_power": 0.7},
	# the large maps wear the older ones' textures and props (`skin`) until they have their own; what lies low there stands in the map's `scenery`
	"foundry": {"skin": "trains", "seed": 13, "exposure": 1.2, "units": 1.0, "slabs": 1.0, "gloss": 0.2, "sunk": [], "deep": -11.0, "tall": 2.6, "wall": "columns", "void": Color("0d0b12"),
		"tint_low": Color(1.08, 0.98, 0.86), "tint_high": Color(1.2, 1.16, 1.12), "drift": Color(0.86, 0.94, 1.12), "swell": 0.55,
		"sun": Color("ffcf9c"), "sun_power": 2.6, "sun_way": Vector3(-0.72, 0.8, 0.42), "fill": Color("7a8cf0"), "fill_power": 0.55,
		"sky": Color("7f8cc8"), "bounce": Color("5a4038"), "ambient_power": 0.75},
	"moor": {"skin": "nights", "seed": 18, "units": 1.0, "sunk": [], "deep": -2.6, "water": -0.75, "tall": 2.3, "wall": "boulders", "void": Color("070d10"),
		"tint_low": Color(1.1, 1.1, 1.05), "tint_high": Color(0.82, 0.96, 0.92), "drift": Color(1.12, 1.02, 0.86), "swell": 0.6,
		"sun": Color("cfe0ff"), "sun_power": 2.0, "sun_way": Vector3(-0.7, 0.82, 0.45), "fill": Color("4fa0b8"), "fill_power": 0.5,
		"sky": Color("7aa6c8"), "bounce": Color("2c4438"), "ambient_power": 0.75},
	"mesa": {"skin": "bell", "seed": 15, "units": 1.0, "sunk": [], "deep": -9.0, "tall": 2.7, "wall": "beds", "void": Color("170d09"),
		"tint_low": Color(0.98, 0.95, 0.92), "tint_high": Color(1.0, 1.0, 0.98), "drift": Color(1.06, 0.92, 0.82), "swell": 0.75,
		"sun": Color("ffe9c4"), "sun_power": 2.5, "sun_way": Vector3(-0.72, 0.82, 0.42), "fill": Color("86a4e8"), "fill_power": 0.45,
		"sky": Color("9ab4e0"), "bounce": Color("8a5a3a"), "ambient_power": 0.7},
}


## A map's look. The maps of 240x240 (`moor_wide`) look as the old ones do in the simple art until they are painted.
static func of(name: String) -> Dictionary:
	var l: Dictionary = ALL[name.trim_suffix("_wide")].duplicate()
	if name.ends_with("_wide"):
		l["title"] = "Large " + name.trim_suffix("_wide")
	return l


## The boxes of a map where rock falls away: its look's, and what its scenery calls chasm or water.
static func sunk(look: Dictionary, map: Dictionary) -> Array:
	var out: Array = look.get("sunk", []).duplicate()
	for s: Dictionary in map.get("scenery", []):
		if s.kind in ["chasm", "water"]:
			var b: Array = s.box.duplicate()
			for i in 4: # what touches the map's edge goes on beyond it
				if is_equal_approx(b[i], 0.0 if i < 2 else float(map.size[i - 2])):
					b[i] += -40.0 if i < 2 else 40.0
			out.append(b)
	return out
