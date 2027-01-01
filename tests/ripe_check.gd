extends SceneTree
## godot --headless --path . -s tests/ripe_check.gd
## What ripens with an ability's cooldown (view/ripe3d.gd): gone as it is thrown, grows all the while, whole when he may cast again.

const Defs := preload("res://sim/defs.gd")
const Ripe := preload("res://view/ripe3d.gd")
const Units := preload("res://view/units3d.gd")
const Hd := preload("res://view/hd.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	Defs.load_all()
	var found := 0
	for kind: String in Defs.UNITS:
		var art: String = Defs.UNITS[kind].art
		var facts: Dictionary = Units.facts_of(art)
		if not facts.has("ripe"):
			continue
		found += 1
		var a: String = facts.ripe.of
		ok(a in Defs.UNITS[kind].abilities and facts.clips.has(a), "%s casts %s and has a clip of it" % [kind, a])
		var o := {"n": Hd.make(art, Color.RED)}
		Ripe.on(o, facts)
		ok(o.has("ripe") and o.ripe.bone >= 0, "%s has a bone %s" % [kind, facts.ripe.bone])
		var whole: float = Defs.ABILITIES[a].cd
		ok(o.ripe.ripeness(0.0, whole) == 1.0 and o.ripe.ripeness(o.ripe.hit + 0.05, whole) == 0.0, "it leaves with the throw")
		var grows := true
		var was := 0.0
		for i in range(int(facts.ripe.from * 10.0), int(whole * 10.0)):
			var now: float = o.ripe.ripeness(i / 10.0, whole)
			grows = grows and now >= was and now < 1.0
			was = now
		ok(grows and was > 0.8, "it grows all the while and is not whole too soon")
		ok(is_equal_approx(o.ripe.ripeness(whole + 1.0, whole), 1.0), "then it is whole")
		o.n.free()
	ok(found > 0, "somebody bears such a thing")
	print("all good" if bad == 0 else "%d wrong" % bad)
	quit(mini(bad, 1))
