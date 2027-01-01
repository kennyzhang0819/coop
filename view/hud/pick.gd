extends RefCounted
## The HUD: stroke.gd, or with `hud=today` the old one, until it goes.

const OLD := "res://view/hud.gd"


static func make(play: Node, name := "") -> CanvasLayer:
	var old := name == "today" or name == "" and "hud=today" in OS.get_cmdline_user_args()
	return (load(OLD if old else "res://view/hud/stroke.gd") as GDScript).new(play)
