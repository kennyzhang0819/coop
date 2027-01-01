extends RefCounted
## One who commands: 0 and 1 are allies (1 is nobody when one plays alone), 2 is the enemy.

const Defs := preload("res://sim/defs.gd")

var id := 0
var team := 0
var commander := ""
var c := {}
var name := ""
var ore := 50.0
var gas := 0.0
var supply := 0.0
var supply_max := 0
var ups := {} # upgrade -> level
var busy_ups := {} # upgrade -> true while it is researched
var power_at := {} # power -> tick it is ready
var hero := 0
var hero_back := 0
var hero_kills := 0
var hero_level := 1
var kills := 0
var lost := 0
var mined := 0.0
var pinged := -99 # the tick of the last ping


## Whether somebody commands it: without an ally the second player is an empty place.
func plays() -> bool:
	return team == 1 or commander != ""


func up(what: String) -> int:
	return ups.get(what, 0)
