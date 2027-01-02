extends AudioStreamPlayer
## The bed of music: layers of the same sixteen bars, made by tools/sound/music.py, that run side by side from the first moment. Danger only opens
## and shuts them, so nothing ever starts in the middle of a bar. Calm is always there; then the drums and low strings of a fight; then what a boss brings.

const LAYERS: Array[String] = ["calm", "fight", "boss"]
const DIR := "res://art/sound/music_%s.ogg"
const SHUT := -60.0
const UP := 14.0 # dB a second
const DOWN := 2.6
const PLAYS := 92.0 # in peace it plays for so many seconds
const RESTS := 50.0 # and then is silent for as many, or one would hear it go round
const HOLD := 7.0 # seconds a fight goes on after the last blow

var danger := 0 # index of LAYERS
var rest := false # the game waits

var _level := [0.0, SHUT, SHUT]
var _since := 0.0 # seconds since it was last as dangerous
var _hushed := 0.0
var _still := 0.0 # seconds without danger


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	bus = "Music"
	var all := AudioStreamSynchronized.new()
	all.stream_count = LAYERS.size()
	for i in LAYERS.size():
		var path: String = DIR % LAYERS[i]
		if not FileAccess.file_exists(path):
			return
		var s := AudioStreamOggVorbis.load_from_buffer(FileAccess.get_file_as_bytes(path))
		s.loop = true
		all.set_sync_stream(i, s)
		all.set_sync_stream_volume(i, _level[i])
	stream = all
	play()


func begin() -> void:
	danger = 0
	_since = 99.0
	_hushed = 0.0


## Silent for a while, so that an end is heard.
func hush(seconds: float) -> void:
	_hushed = seconds


## How many enemies are about, how much was shot of late, and whether a boss is there. Twice a second.
func feel(enemies: float, shots: float, boss: bool) -> void:
	var now := 2 if boss else 1 if shots > 5.0 and enemies > 6.0 or enemies > 60.0 else 0
	if now >= danger:
		danger = now
		_since = 0.0
	elif _since > HOLD:
		danger = now
		_since = 0.0


func _process(delta: float) -> void:
	_since += delta
	_still = 0.0 if danger > 0 else _still + delta
	_hushed = maxf(0.0, _hushed - delta)
	volume_db = move_toward(volume_db, SHUT if _hushed > 0.0 else -10.0 if rest else 0.0, delta * 20.0)
	if stream == null:
		return
	for i in LAYERS.size():
		var to := (SHUT if i == 0 and fmod(_still, PLAYS + RESTS) > PLAYS else 0.0 if i == 0 else 0.0 if danger >= i else SHUT) - (3.0 if i == 0 and danger > 0 else 0.0)
		if _level[i] != to:
			_level[i] = move_toward(_level[i], to, delta * (UP if to > _level[i] else DOWN * (1.0 if _level[i] > -24.0 else 5.0)))
			stream.set_sync_stream_volume(i, _level[i])
