extends SceneTree
## godot --headless --path . -s tests/stones_check.gd
## The stones and tufts of the painted ground: there, under every mark, and none where it is not needed.

const World := preload("res://sim/world.gd")
const Ground := preload("res://view/ground.gd")
const Looks := preload("res://view/looks3d.gd")
const Stones := preload("res://view/hd_painted/stones.gd")
const ART := {"moor": "painted/", "moor_wide": "painted_moor/"}
const MARKS := 0.07 # marks3d.gd, LIFT
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	for name: String in ART:
		var w := World.new()
		w.begin({"mission": name, "commanders": ["marshal", "gardener"], "seed": 1})
		var g := Ground.new(w.map, Looks.of(name))
		var s := Stones.new(ART[name], g)
		var t := Time.get_ticks_msec()
		var made := s.build()
		t = Time.get_ticks_msec() - t
		ok(made.size() == 2 and s.stones > 500 and s.tufts > 500, "%s: %d stones and %d tufts in %d ms" % [name, s.stones, s.tufts, t])
		var high := 0.0
		var flat := true
		var tris := 0
		for key: Vector2i in made[0]:
			var v: PackedVector3Array = made[0][key][Mesh.ARRAY_VERTEX]
			tris += made[0][key][Mesh.ARRAY_INDEX].size() / 3
			for p in v:
				if g.cell(floori(p.x), floori(p.z)) == 0:
					continue
				var up: float = p.y - g.height_at(Vector2(p.x, p.z))
				high = maxf(high, up)
				flat = flat and up > 0.0
		ok(high < MARKS and flat, "stones lie on the ground and %.3f high, under marks at %.2f" % [high, MARKS])
		ok(tris < 900000, "%d triangles on the whole map, in %d regions" % [tris, made[0].size()])
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
