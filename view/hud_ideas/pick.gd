extends RefCounted
## Which HUD: `hud=a`, `hud=b` or `hud=c` on the command line is one of the ideas of docs/hud-ideas.md, nothing is today's.

const TODAY := "res://view/hud.gd"


static func make(play: Node, name := "") -> CanvasLayer:
	if name == "":
		for a in OS.get_cmdline_user_args():
			if a.begins_with("hud="):
				name = a.substr(4)
	var path := "res://view/hud_ideas/%s.gd" % name
	return (load(path if name in ["a", "b", "c"] else TODAY) as GDScript).new(play)
