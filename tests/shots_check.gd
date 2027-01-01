extends "res://tests/effects_check.gd"
## godot --headless --path . -s tests/shots_check.gd [-- part=data|kinds|battle]
## Shots, hits and deaths (view/fx_hd.gd): the same as effects_check.gd, and its own data.

const Units := preload("res://view/units3d.gd")
const Spells := preload("res://view/fx_spells.gd")
const FxHd := preload("res://view/fx_hd.gd")
const Shots := preload("res://view/shots_hd.gd")
const Bodies := preload("res://view/fx_bodies.gd")


func _init() -> void:
	if not Array(OS.get_cmdline_user_args()).any(func(a: String) -> bool: return a in ["part=kinds", "part=battle"]):
		data()
		if "part=data" in OS.get_cmdline_user_args():
			quit(1 if bad > 0 else 0)
			return
	super()


func data() -> void:
	var has: Array = (FxHd as GDScript).get_script_method_list().map(func(m: Dictionary) -> String: return m.name)
	var styles: Array = Shots.WHO.values() + [Shots.SPIT, Shots.THORN, Shots.LIGHT, Shots.WHIRL]
	ok(styles.all(func(s: Dictionary) -> bool: return "loose_" + s.loose in has and "hit_" + s.hit in has), "every shot has a way to leave and to hit")
	ok(styles.all(func(s: Dictionary) -> bool: return s.body == "" or (s.body in FxHd.BODIES and Bodies.get_mesh(s.body).get_surface_count() > 0)), "and a body")
	ok(Spells.FILMS.size() <= 16, "the shader tells sixteen films apart")
	ok(FxHd.PAINTED.all(func(f: int) -> bool: return f < Spells.FILMS.size()) and FxHd.PAINT.all(func(f: int) -> bool: return f < Spells.PAINTS.size()), "whatever a fight asks for is a painted film")
	ok(Shots.WHAT.values().all(func(k: String) -> bool: return Shots.WHO.has(k)), "every weapon named has a style")
	ok(Spells.films().get_layers() == Spells.FILMS.size() and Spells.films().get_width() == 1024 and Spells.films().get_height() == 512, "every film is there")
	var means: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art3d/fx/ground.json"))
	for t in DirAccess.get_files_at("res://data/land/themes"):
		var theme: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/land/themes/" + t))
		ok(theme.ground.values().all(func(g: String) -> bool: return means.has(g)), "dust knows the colours of %s (else run tools/fx_painted/ground.py)" % t.get_basename())


## Who has three deaths dies the one that fits what killed him.
func kinds() -> void:
	await super()
	w.sees.fill(255)
	for a: Array in [["howitzer", "blast"], ["sun_reed", "burn"], ["archer", "pierce"]]:
		clear() # or a power or tower of the tests before kills it first
		w.zones.clear()
		var u := put(a[0], 0, Vector2(-2.5, 0))
		var t := put("brute", 2, Vector2(2.5, 0))
		t.hp = 1.0
		t.buffs.clear()
		tick(1)
		u.face = 0.0
		w.fire(u, 0, t)
		var how := ""
		for i in 30:
			w.step()
			board.fx.take(w)
			how = board.units.how.get(t.id, how)
			board.units.show_all(w, 1.0, true, 0.05)
			board.fx.show_all(w, 1.0, true, 0.05)
		ok(t.hp <= 0.0 and how == a[1], "a Brute killed by %s dies of it (%s)" % [a[0], how])
		clear()
	for k: String in ["archer", "howitzer", "rhino", "thornblade", "brute"]: # what a body is made of comes off it
		var t := put(k, 2, Vector2(2.5, 0))
		tick(1)
		for size in 3:
			var was := put_in()
			board.fx.splash(FxHd.stuff(t), board.fx.body_of(t), Vector3.RIGHT, size)
			ok(put_in() > was, "%s, size %d" % [FxHd.stuff(t), size])
		clear()
	var coal := put("brute", 2, Vector2(2.5, 0))
	tick(1)
	var skin: MeshInstance3D = board.units.by_id[coal.id].meshes[0]
	board.fx._char(coal.id, 1.0)
	await create_timer(0.55).timeout
	var most: float = skin.get_instance_shader_parameter("coals")
	await create_timer(1.8).timeout
	ok(most > 0.5 and skin.get_instance_shader_parameter("coals") < 0.01 and skin.get_instance_shader_parameter("charred") > 0.99, "coals come up and go out, and the body stays black (%.2f)" % most)
	clear()
	var light := put("archer", 2, Vector2(2.5, 0))
	light.hp = 1.0
	tick(1)
	var from: Vector3 = board.units.by_id[light.id].n.position
	var body: Node3D = board.units.by_id[light.id].n
	var gun := put("howitzer", 0, Vector2(-2.5, 0))
	tick(1)
	w.fire(gun, 0, light)
	tick(14)
	await create_timer(0.7).timeout
	ok(is_instance_valid(body) and body.position.distance_to(from) > 0.3, "a shell throws an Archer")
	clear()
	board.fx._clouds.clear()
	var hits := [Vector3.ZERO, Vector3(1, 0, 0), Vector3(9, 0, 0), Vector3(18, 0, 0), Vector3(27, 0, 0), Vector3(36, 0, 0)].map(func(p: Vector3) -> bool: return board.fx._dusty(p))
	ok(hits == [false, true, false, false, false, true], "shells on one spot raise one cloud, and there are four at most %s" % [hits])
	board.free()
	board = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("foundry") # land that knows what lies where
	var fx: Node3D = board.fx
	ok(board.dresser != null and not fx._grounds.is_empty() or fx.earth(Vector3(91, 0, 98)) != FxHd.EARTH, "dust takes the colour of the land")
	ok(fx._hard(Vector3(91, 0, 98)), "a bridge is hard")
	var soft := 0
	for i in 200:
		soft += int(not fx._hard(Vector3(30 + i % 20 * 5, 0, 30 + i / 20 * 9)))
	ok(soft > 40, "and earth is not (%d of 200)" % soft)
	board.open("bell") # what follows plays there
	w = board.world
	board.reveal = true
	board.cam.look_at_place(MID)
