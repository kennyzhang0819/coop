extends SceneTree
## godot --headless --path . -s tools/sound/pack.gd -- <folder of .wav> <folder for .qoa>: Godot's own packing, a fifth of the size. Called by build.py.


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for f in DirAccess.get_files_at(a[0]):
		if f.ends_with(".wav"):
			var s := AudioStreamWAV.load_from_file(a[0].path_join(f), {"compress/mode": 2, "edit/trim": false, "edit/normalize": false})
			assert(s.format == AudioStreamWAV.FORMAT_QOA)
			var out := FileAccess.open(a[1].path_join(f.get_basename() + ".qoa"), FileAccess.WRITE)
			out.store_buffer(s.data)
	quit()
