extends RefCounted
## What each map looks like in 3D. `sunk` lists boxes of cells whose rock falls away instead of rising.

const ALL := {
	"trains": {"seed": 3, "units": 0.76, "slabs": 1.0, "gloss": 0.2, "sunk": [[-20, 70, 88, 130], [88, 80, 160, 130]], "deep": -9.0, "tall": 2.6, "wall": "columns", "void": Color("0d0b12"),
		"tint_low": Color(1.12, 0.98, 0.84), "tint_high": Color(1.12, 1.1, 1.08),
		"sun": Color("ffdcb4"), "sun_power": 1.95, "sun_way": Vector3(-0.72, 0.85, 0.42), "fill": Color("7f8fd8"), "ambient": Color("8c88b8"), "ambient_power": 0.5},
	"nights": {"seed": 8, "units": 0.8, "sunk": [[18, 28, 106, 90]], "deep": -2.6, "water": -0.75, "tall": 2.3, "wall": "boulders", "void": Color("070d10"),
		"tint_low": Color(1.0, 1.0, 1.0), "tint_high": Color(1.0, 1.0, 1.0),
		"sun": Color("d8e4ff"), "sun_power": 1.35, "sun_way": Vector3(-0.7, 0.85, 0.45), "fill": Color("4d8f9c"), "ambient": Color("7fa3b0"), "ambient_power": 0.62},
	"bell": {"seed": 5, "units": 0.78, "sunk": [[-20, 96, 160, 140]], "deep": -9.0, "tall": 2.7, "wall": "beds", "void": Color("170d09"),
		"tint_low": Color(1.0, 1.0, 1.0), "tint_high": Color(1.0, 1.0, 1.0),
		"sun": Color("fff0d2"), "sun_power": 1.45, "sun_way": Vector3(-0.72, 0.85, 0.42), "fill": Color("8fa8d8"), "ambient": Color("b0a0a8"), "ambient_power": 0.45},
}
