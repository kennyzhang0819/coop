extends "res://view/demo/look_hd.gd"
## The HD land in its smooth paint with today's models. Only where a map has that land.


func build() -> bool:
	_own = _make(true)
	if _own == null:
		return false
	_take_own()
	_cams()
	return true


func wake(on: bool) -> void:
	super(on)
	Units.hd = false
