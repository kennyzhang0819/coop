extends RefCounted
## What each map looks like in 3D. `sunk` lists boxes of cells whose rock falls away instead of rising.

const ALL := {
	"trains": {"seed": 3, "sunk": [[-20, 70, 88, 130], [88, 80, 160, 130]], "deep": -9.0, "tall": 2.6, "wall": "columns", "void": Color("0d0b12"),
		"tint_low": Color(1.0, 0.95, 0.9), "tint_high": Color(1.02, 1.02, 1.06),
		"sun": Color("ffd2a0"), "sun_power": 1.55, "sun_way": Vector3(-0.62, 0.95, 0.42), "fill": Color("7f8fd8"), "ambient": Color("8c88b8"), "ambient_power": 0.62},
	"nights": {"seed": 8, "sunk": [[18, 28, 106, 90]], "deep": -2.6, "water": -0.75, "tall": 2.3, "wall": "boulders", "void": Color("070d10"),
		"tint_low": Color(1.0, 1.0, 1.0), "tint_high": Color(1.0, 1.0, 1.0),
		"sun": Color("cfe2ff"), "sun_power": 1.35, "sun_way": Vector3(-0.55, 0.95, 0.5), "fill": Color("4d8f9c"), "ambient": Color("7fa3b0"), "ambient_power": 0.62},
	"bell": {"seed": 5, "sunk": [[-20, 96, 160, 140]], "deep": -9.0, "tall": 2.7, "wall": "beds", "void": Color("170d09"),
		"tint_low": Color(1.0, 1.0, 1.0), "tint_high": Color(1.0, 1.0, 1.0),
		"sun": Color("fff0d2"), "sun_power": 1.7, "sun_way": Vector3(-0.6, 0.95, 0.45), "fill": Color("8fa8d8"), "ambient": Color("b0a0a8"), "ambient_power": 0.6},
}
