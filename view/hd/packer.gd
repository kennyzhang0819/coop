extends Node
## Packs pictures of the land into user:// while the game goes on, so that the first start need not wait for it. A band at a
## time: a tick of the sim uses the same workers and must not wait for a whole picture. See docs/speed-maps.md.

const BAND := 128 # rows, a multiple of 4
const REST := 4 # ms after each

static var _one: Node

var _todo: Array = [] # [folder and name of the picture, file to write, what older ones begin with]
var _lock := Mutex.new()
var _thread: Thread
var _stop := false


static func add(from: String, to: String, old: String) -> void:
	if not is_instance_valid(_one):
		var tree := Engine.get_main_loop() as SceneTree
		if tree == null: # a check that is still in its _init
			return
		_one = new()
		tree.root.add_child.call_deferred(_one)
	_one._add([from, to, old])


static func left() -> int:
	return _one._todo.size() if is_instance_valid(_one) else 0


func _add(q: Array) -> void:
	_lock.lock()
	if not _todo.any(func(o: Array) -> bool: return o[1] == q[1]):
		_todo.append(q)
	_lock.unlock()


func _process(_delta: float) -> void:
	if _thread != null and not _thread.is_alive():
		_thread.wait_to_finish()
		_thread = null
	if _thread == null and not _todo.is_empty():
		_thread = Thread.new()
		_thread.start(_work, Thread.PRIORITY_LOW)


func _exit_tree() -> void:
	_stop = true
	if _thread != null:
		_thread.wait_to_finish()


func _work() -> void:
	while not _stop and not _todo.is_empty():
		var q: Array = _todo[0]
		if not FileAccess.file_exists(q[1]):
			var i := plain(FileAccess.get_file_as_bytes(q[0]))
			var data := pack(i, func() -> bool: OS.delay_msec(REST); return _stop)
			if not data.is_empty():
				write(q[1], q[2], i.get_width(), data)
		_lock.lock()
		_todo.pop_front()
		_lock.unlock()


static func plain(raw: PackedByteArray) -> Image:
	var i := Image.new()
	var err := i.load_webp_from_buffer(raw)
	assert(err == OK, "no picture")
	i.convert(Image.FORMAT_RGBA8)
	i.generate_mipmaps()
	return i


## What compress() makes of the whole, but for the padding of the level of 2 by 2. `pause` is called after each band and says whether to give up.
static func pack(i: Image, pause: Callable) -> PackedByteArray:
	var out := PackedByteArray()
	var all := i.get_data()
	for level in i.get_mipmap_count() + 1:
		var w := maxi(1, i.get_width() >> level)
		var h := maxi(1, i.get_height() >> level)
		var from := i.get_mipmap_offset(level)
		for y in range(0, h, BAND):
			var rows := mini(BAND, h - y)
			var b := Image.create_from_data(w, rows, false, Image.FORMAT_RGBA8, all.slice(from + y * w * 4, from + (y + rows) * w * 4))
			if b.compress(Image.COMPRESS_BPTC) != OK or b.get_format() != Image.FORMAT_BPTC_RGBA:
				return PackedByteArray()
			out.append_array(b.get_data())
			if pause.call():
				return PackedByteArray()
	return out


static func write(to: String, old: String, size: int, data: PackedByteArray) -> void:
	var dir := to.get_base_dir()
	DirAccess.make_dir_recursive_absolute(dir)
	for f in DirAccess.get_files_at(dir):
		if f.begins_with(old) and f.trim_prefix(old).trim_suffix(".bin").is_valid_hex_number():
			DirAccess.remove_absolute(dir.path_join(f))
	var half := "%s.%d.tmp" % [to, OS.get_thread_caller_id()] # one may be stopped half way
	var f := FileAccess.open(half, FileAccess.WRITE)
	if f == null:
		return
	f.store_32(size)
	f.store_buffer(data)
	f.close()
	DirAccess.rename_absolute(half, to)
