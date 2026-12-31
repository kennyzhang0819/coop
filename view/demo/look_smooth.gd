extends "res://view/demo/look_hd.gd"
## The dressed land in its smooth paint with today's models. Only where a map has it.


func build() -> bool:
	smooth = true
	if not _own_land():
		return false
	_cams()
	return true
