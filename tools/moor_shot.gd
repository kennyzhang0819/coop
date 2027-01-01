extends SceneTree
## Units on the painted moor at the game's camera: xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 -s tools/moor_shot.gd -- pack=0 map=moor <what> ...
## still=<out.png>,<kind>[+<kind>...]  each kind turned four ways in the sun and in a tree's shade, in colour, then in grey
## act=<folder>,<kind>,<foe>[,<how many>[,<foes>[,<frames>[,<ability>]]]]  they meet: a frame every second tick, cut round the fight; near=<metres> for the camera
## from=<folder> takes drafts from there. Frames of act: ffmpeg -framerate 10 -i <folder>/%03d.jpg out.mp4

const SUN := Vector2(64, 57)
const SHADE := Vector2(57.5, 61.5)
var board: Node
var near := 0.0

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var Hd: GDScript = load("res://view/hd.gd")
	for a in args:
		if a.begins_with("from="):
			_overlay(Hd, a.substr(5))
		if a.begins_with("near="):
			near = float(a.substr(5))
	board = load("res://scenes/main3d.tscn").instantiate()
	board.setup.ready = "1" # houses and a squad from the start
	root.add_child(board)
	await process_frame
	RenderingServer.render_loop_enabled = false # software drawing is slow: only what is saved is drawn
	board.set_process(false)
	board.play.show_all(false)
	board.reveal = true
	for a in args:
		var v := a.get_slice("=", 1).split(",")
		if a.begins_with("still="):
			await _still(v[0], v[1].split("+"))
		if a.begins_with("act="):
			await _act(v)
	quit()

## Drafts lie over the painted ones: a folder with links to both.
func _overlay(Hd: GDScript, from: String) -> void:
	var dir := OS.get_temp_dir().path_join("coop_overlay_%d" % OS.get_process_id())
	DirAccess.make_dir_recursive_absolute(dir)
	var d := DirAccess.open(dir)
	var taken := {}
	for f in DirAccess.get_files_at(from):
		d.create_link(from.path_join(f), dir.path_join(f))
		taken[f] = true
	for f in DirAccess.get_files_at("res://art3d/units_painted"):
		if not taken.has(f):
			d.create_link(ProjectSettings.globalize_path("res://art3d/units_painted/" + f), dir.path_join(f))
	Hd.PAINTED_DIR = dir + "/"

func _draw(at: Vector2) -> Image:
	board.cam.set_process(false)
	board.cam.loose = false
	board.cam.dist = near if near > 0.0 else board.cam.DIST
	board.cam.look_at_place(at)
	board.look_now()
	RenderingServer.render_loop_enabled = true
	await process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var i := root.get_texture().get_image()
	i.convert(Image.FORMAT_RGB8)
	return i

func _still(out: String, kinds: PackedStringArray) -> void:
	var rows: Array[Image] = []
	for place: Vector2 in [SUN, SHADE]:
		var all: Array = []
		for k in kinds.size():
			for i in 4:
				var u: RefCounted = board.world.spawn(kinds[k], [0, 2][k % 2] if kinds.size() > 1 else [0, 2, 1, 0][i], place + Vector2((i - 1.5) * 2.6, (k - (kinds.size() - 1) / 2.0) * 2.4))
				u.born = -999
				if u.air: # drawn three metres up, it stands higher in the picture
					u.pos = place + Vector2((i - 1.5) * maxf(2.6, float(board.Units.facts_of(u.d.art).wide) * 0.95), u.pos.y - place.y + 2.9)
				u.face = [2.2, 0.7, 2.2 + PI, 0.2 + PI][i]
				all.append(u)
		for i in 2: # the camera goes there first: who is out of the picture is not put up
			await _draw(place)
			for j in all.size():
				board.units.show_all(board.world, 1.0, true, 0.05)
		if rows.is_empty(): # the fog lifts
			for i in 5:
				await _draw(place)
		var pic := await _draw(place)
		var w := mini(1000, pic.get_width())
		var h := mini(210 + 160 * kinds.size(), pic.get_height())
		rows.append(pic.get_region(Rect2i((pic.get_width() - w) / 2, (pic.get_height() - h) / 2, w, h)))
		for u: RefCounted in all:
			u.hp = 0.0
			board.world.units.erase(u)
			board.units._drop(u.id)
	var w := rows[0].get_width()
	var h := rows[0].get_height()
	var sheet := Image.create(w * 2, h * 2, false, Image.FORMAT_RGB8)
	for i in 2:
		sheet.blit_rect(rows[i], Rect2i(0, 0, w, h), Vector2i(0, h * i))
		rows[i].convert(Image.FORMAT_L8)
		rows[i].convert(Image.FORMAT_RGB8)
		sheet.blit_rect(rows[i], Rect2i(0, 0, w, h), Vector2i(w, h * i))
	sheet.save_png(out)

func _act(v: PackedStringArray) -> void:
	DirAccess.make_dir_recursive_absolute(v[0])
	var n := int(v[3]) if v.size() > 3 else 3
	var m := int(v[4]) if v.size() > 4 else 2
	var frames := int(v[5]) if v.size() > 5 else 40
	var w: RefCounted = board.world
	var mine: Array = []
	var foes: Array = []
	for i in n:
		mine.append(w.spawn(v[1], 0, w.near_free(SUN + Vector2(-5.5 - i / 4 * 1.5, (i % 4 - (mini(n, 4) - 1) / 2.0) * 1.8))))
	for i in m:
		foes.append(w.spawn(v[2], 2, w.near_free(SUN + Vector2(4.5 if w.units.back().air else 2.5, (i - (m - 1) / 2.0) * 2.2))))
	w.command(0, {"c": "order", "units": mine.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": SUN + Vector2(2, 0)}})
	w.command(2, {"c": "order", "units": foes.map(func(u: RefCounted) -> int: return u.id), "o": {"t": "amove", "p": SUN}})
	for i in frames * 2:
		if v.size() > 6 and i == 6:
			for u: RefCounted in mine:
				u.energy = 200.0
				print(v[6], ": ", w.command(0, {"c": "order", "units": [u.id], "o": {"t": "cast", "a": v[6], "p": foes[0].pos, "u": foes[0].id, "id": foes[0].id}}))
		w.step()
		board.fx.take(w)
		board.units.show_all(w, 1.0, true, 0.05)
		board.fx.show_all(w, 1.0, true, 0.05)
		for o: Dictionary in board.units.by_id.values():
			if o.get("play") != null:
				o.play.advance(0.05)
		if i == 0:
			for k in 5:
				await _draw(SUN)
		if i % 2 == 0:
			var pic := await _draw(SUN)
			pic.get_region(Rect2i(pic.get_width() / 2 - 480, pic.get_height() / 2 - 270, 960, 540)).save_jpg("%s/%03d.jpg" % [v[0], i / 2], 0.9)
