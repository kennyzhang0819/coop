extends SceneTree
## Commanders' colours (docs/schemes.md): who has a scheme wears it, with a mask or painted by hand in it; nobody else is touched.

const Defs := preload("res://sim/defs.gd")
const Hd := preload("res://view/hd.gd")
const BY_HAND: Array[String] = ["hunger_alpha", "hunger_it"]
var bad := 0


func _init() -> void:
	Defs.load_all()
	var worn := 0
	for k: String in Defs.UNITS:
		var d: Dictionary = Defs.UNITS[k]
		var s := Hd.Schemes.of(d)
		if d.scheme == "":
			ok(s.is_empty() and d.face == d.art, k + ": plain, with the portrait of its body")
			continue
		if s.is_empty():
			continue # a commander without colours of his own
		worn += 1
		var colours: Dictionary = Defs.COMMANDERS[d.scheme].scheme
		ok(s.second == Color(colours.second), k + ": the colours of data/commanders.json")
		ok(d.face != d.art or d.art == k, k + ": a portrait of its own")
		ok(d.art in BY_HAND or FileAccess.file_exists("res://art3d/units_painted/%s_s.dds" % d.art), k + ": no mask, run tools/scheme_masks.py " + d.art)
		var plain: ShaderMaterial = Hd.paint(d.art, Color.YELLOW)
		ok(plain.shader != Hd.Schemes.SHADER, d.art + ": without a scheme as it is painted")
		if not d.art in BY_HAND:
			ok(Hd.paint(d.art, Color.YELLOW, 1.0, s).shader == Hd.Schemes.SHADER, k + ": wears it")
	ok(worn > 0, "somebody wears one")
	print("%d kinds in a scheme, %d wrong" % [worn, bad])
	quit(1 if bad else 0)


func ok(fine: bool, what: String) -> void:
	if not fine:
		bad += 1
		printerr("FAIL ", what)
