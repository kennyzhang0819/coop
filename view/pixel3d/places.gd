extends RefCounted
## What stands and lies at single places of the demo's maps in the pixel style, beside the landmarks of land.gd (BIG) and
## before them. Drawn by tools/pixel3d/scenes.py. docs/art-pixel3d.md, "Maps".

const STAND := { # [prop, x, y, which picture, metres over the water or the ground's level: then it stands in water or in a chasm]
	"foundry": [
		# down in the chasm, and across it
		["truss", 62, 95.5, 0, -6.4], ["truss", 14, 99, 1, -7.4], ["truss", 118, 98, 0, -7.4], ["truss", 134, 104, 1, -7.4], ["truss", 166, 99, 0, -7.4],
		["cooler", 51, 95, 0, -8.6], ["chimney", 73, 94, 0, -10.0], ["tank", 107, 94, 0, -7.6], ["chimney", 139, 95, 0, -10.0], ["chimney", 7, 94, 0, -10.0], ["tank", 162, 94, 0, -7.6], ["pylon", 128, 93, 0, -7.0],
		["truss", 112, 157, 1, -7.4], ["cooler", 128, 157, 0, -8.6], ["tank", 146, 157, 0, -7.6], ["chimney", 97, 156, 0, -10.0],
		# lamps at the heads of ramps
		["flood", 33, 45, 0], ["flood", 42.5, 45, 0], ["flood", 33, 58, 0], ["flood", 42.5, 58, 0], ["flood", 137, 62, 0], ["flood", 149, 62, 0], ["flood", 137, 74, 0], ["flood", 149.5, 74, 0], ["flood", 130, 136.5, 0], ["flood", 130, 147, 0],
		# the loading stage, the camp, the depot in the north
		["deadcar", 50, 120.5, 0], ["stack", 62, 120.5, 1], ["barrels", 68, 119, 0], ["tank", 134, 148.5, 1], ["stack", 135, 135, 1],
		["tank", 126, 18, 0], ["tank", 134, 18, 0], ["hall", 144, 18, 0], ["cooler", 155, 17, 0], ["tank", 162, 18, 1], ["stack", 168, 18, 0], ["hall", 92, 5.5, 1], ["chimney", 99, 5, 0], ["hall", 106, 5.5, 0], ["furnace", 116, 5.5, 0],
		["deadcar", 58, 65.5, 0], ["pylon", 3, 28, 0], ["pylon", 3, 46, 0], ["pylon", 3, 64, 0], ["pylon", 173.5, 40, 0], ["pylon", 173.5, 58, 0], ["pylon", 173.5, 74, 0], ["pylon", 173.5, 116, 0]],
	"moor": [
		["gate", 113, 81, 0, -0.5], ["sunken", 106, 80, 0, -0.1], ["mourner", 119, 82, 0, -0.9], ["mourner", 101, 86, 0, -0.9], ["arch", 110, 75, 1, -1.6], ["boat", 101, 91, 0, 0.0], ["boat", 80, 72, 0, 0.0], ["oldtree", 122, 78, 0, -0.4],
		["lilies", 104, 88, 0, 0.0], ["lilies", 110, 89, 1, 0.0], ["lilies", 117, 87, 0, 0.0], ["lilies", 76, 80, 1, 0.0], ["lilies", 98, 70, 0, 0.0], ["lilies", 72, 86, 0, 0.0],
		["pier", 141, 109.5, 0, -0.35], ["boat", 147, 111, 0, 0.0], ["lilies", 134, 113, 0, 0.0], ["lilies", 152, 113, 1, 0.0], ["lilies", 139, 116, 1, 0.0],
		["mourner", 51, 28.5, 0], ["mourner", 57, 28.5, 0], ["brazier", 54, 39, 0], ["brazier", 53.2, 54, 0], ["brazier", 53.2, 60.5, 0], ["brazier", 53.2, 67, 0], ["menhir", 53, 49, 1], ["gate", 84, 57, 0],
		["dolmen", 101, 126, 0], ["oldtree", 94, 127, 0], ["oldtree", 109, 127, 1], ["mourner", 115, 127, 0],
		["dolmen", 19.5, 60, 0], ["dolmen", 151, 53, 0], ["menhir", 138.5, 56, 2], ["menhir", 149.5, 57, 0], ["brazier", 138.5, 66, 0], ["brazier", 149.5, 66, 0],
		["boat", 45, 130, 0, 0.0], ["lilies", 38, 128, 0, 0.0], ["lilies", 43, 125, 1, 0.0], ["mourner", 34, 133, 0], ["brazier", 37, 133.5, 0], ["brazier", 47, 134, 0], ["graves", 31, 133.5, 1], ["dolmen", 41, 133.5, 0],
		["pier", 82, 153, 0, -0.35], ["boat", 89, 155, 0, 0.0], ["sunken", 66, 156, 0, -0.3], ["lilies", 76, 154, 0, 0.0], ["lilies", 108, 155, 1, 0.0], ["arch", 118, 156, 0, -1.5]],
	"mesa": [
		["greatgate", 48, 128.5, 0], ["statue", 40, 129, 0], ["obelisk", 57, 129, 0], ["urns", 60, 129, 0],
		["skull", 143, 128.5, 0], ["ribs", 120, 129, 0], ["dwelling", 133, 128, 0], ["dwelling", 124, 126, 1], ["obelisk", 157, 127, 0],
		["dwelling", 57, 56.5, 0], ["dwelling", 65, 56.5, 1], ["obelisk", 68.5, 64, 0], ["obelisk", 47, 63, 1], ["urns", 71, 66, 1],
		["rockarch", 44, 55, 0], ["dwelling", 47, 49, 1], ["dwelling", 17, 90, 0], ["dwelling", 19, 97, 1], ["dwelling", 46, 95.5, 1], ["cart", 45, 98, 0],
		["obelisk", 82, 55, 0], ["obelisk", 93.5, 55, 0], ["statue", 78, 53, 0], ["statue", 98, 53, 1], ["dwelling", 75, 84, 0], ["cart", 72, 78, 0], ["urns", 79, 78, 0],
		["obelisk", 109.5, 92, 0], ["obelisk", 121.5, 92, 0], ["dwelling", 104, 86, 1], ["tomb", 128, 90, 0],
		["cart", 90, 137, 0], ["obelisk", 85, 150.5, 1], ["urns", 8, 40, 0]],
}

const LIE := { # [mark, x, y, which picture, anything: mirrored]
	"foundry": [
		["bridge", 33, 99, 0], ["bridge", 91.5, 99, 1],
		["stripes", 37, 60.4, 0], ["stripes", 37, 42.6, 0], ["stripes", 140.5, 76, 0], ["stripes", 146.6, 76, 0], ["stripes", 143.5, 60.2, 0], ["stripes", 88.4, 87, 0], ["stripes", 94.6, 87, 0], ["stripes", 88.4, 110.6, 0], ["stripes", 94.6, 110.6, 0],
		["stripes", 29.6, 87, 0], ["stripes", 35.8, 87, 0], ["stripes", 153, 87, 0], ["stripes", 153, 110.6, 0],
		["plates", 144, 55, 0], ["plates", 151, 53, 1], ["scorch", 137, 53, 1], ["ruts", 146, 80.5, 0],
		["sign", 58, 111, 0], ["plates", 65, 106.5, 1], ["sign", 48, 113.5, 1, 1], ["oil", 63, 115, 0], ["sign", 150, 141, 0], ["plates", 145.5, 146.5, 0], ["sign", 142, 139, 1], ["ruts", 148, 134.5, 0], ["scorch", 158, 146, 0],
		["ruts", 50, 72.5, 0], ["plates", 58, 82.5, 0], ["sign", 44, 82, 1], ["oil", 47, 74, 0], ["scorch", 62, 71, 0], ["ruts", 56, 121.5, 0], ["ruts", 122, 131, 0], ["plates", 112, 132, 1],
		["scorch", 112, 147, 0], ["ruts", 124, 143, 0], ["oil", 118, 141, 0]],
	"moor": [
		["runes", 143, 72, 0], ["runes", 143.5, 42, 0], ["runes", 19.5, 61, 0], ["runes", 102, 114, 0], ["puddle", 57, 57, 0], ["ruts", 60, 62, 0], ["puddle", 63, 66, 1], ["ruts", 58, 52, 0, 1], ["roots", 55, 47, 0],
		["ruts", 38, 137.5, 0], ["puddle", 44, 140, 0], ["puddle", 33, 141.5, 1], ["roots", 47, 136, 0], ["ruts", 88, 146, 0], ["puddle", 96, 143, 0], ["roots", 94, 121.5, 0], ["roots", 108, 121, 0, 1], ["puddle", 101, 119.5, 1],
		["puddle", 137, 101, 0], ["puddle", 148, 100, 1], ["ruts", 142, 97, 0], ["ruts", 64, 34, 0], ["puddle", 60, 42, 0], ["roots", 72.5, 128.5, 0], ["puddle", 106, 38, 0], ["ruts", 100, 40, 0]],
	"mesa": [
		["sun", 81, 112, 0], ["beast", 57, 69, 0], ["beast", 150, 137.5, 2], ["beast", 92, 144, 1],
		["ripples", 52, 137, 0], ["ripples", 63, 141, 1], ["ripples", 41, 140, 1], ["bones", 58, 143, 0], ["gravel", 47, 143.5, 0], ["gravel", 67, 135.5, 1], ["gravel", 54, 133, 1],
		["ripples", 104, 145, 0], ["gravel", 82, 147, 0], ["ripples", 80, 140, 0], ["gravel", 104, 139, 1], ["tracks", 92.5, 143.5, 0],
		["ripples", 33, 98, 0], ["tracks", 31, 91, 0], ["gravel", 35, 88, 1], ["tracks", 86, 80, 0], ["gravel", 88, 74, 0], ["ripples", 87, 97, 1],
		["gravel", 143, 140, 0], ["bones", 150, 128.5, 0], ["ripples", 160, 141, 1], ["tracks", 144, 134, 0], ["ripples", 114, 99, 0], ["sun", 116, 69, 0]],
}

const SCATTER := { # and all over the open land, far enough apart
	"foundry": ["oil", "scorch", "ruts", "plates", "oil"], "moor": ["puddle", "roots", "puddle", "ruts"], "mesa": ["ripples", "gravel", "tracks", "ripples"]}

const ZONES := { # what grows and lies on open ground, by parts of the map: [prop, share]
	"foundry": [[["scrub", 0.016]], [["scrap", 0.008], ["pebbles", 0.008]], [["pebbles", 0.012]], [["scrub", 0.006], ["scrap", 0.010]]],
	"moor": [[["tuft", 0.075]], [["heather", 0.075], ["tuft", 0.015]], [["wetpebbles", 0.016], ["tuft", 0.012]], [["tuft", 0.04], ["mushroom", 0.002], ["heather", 0.012]]],
	"mesa": [[["drytuft", 0.035]], [["redpebbles", 0.022]], [["drytuft", 0.012], ["shards", 0.005]], [["redpebbles", 0.012], ["drytuft", 0.015]]],
}

const BASES := { # round every start and expansion: which border and which way in, and what may stand at the rim of its plateau
	"foundry": {"court": 0, "way": ["cables", 0], "rim": ["barrels", "flood", "stack", "barrels"]},
	"moor": {"court": 1, "way": ["path", 0], "rim": ["brazier", "menhir", "graves", "brazier"]},
	"mesa": {"court": 2, "way": ["path", 2], "rim": ["banner", "urns", "banner", "brazier"]},
}
