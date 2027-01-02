extends RefCounted
## One who commands: 0 and 1 are allies (1 is nobody when one plays alone), 2 is the enemy.

const Defs := preload("res://sim/defs.gd")

var id := 0
var team := 0
var commander := ""
var c := {}
var name := ""
var kit := {} # piece -> its numbers: what changes the base kit for him
var ore := 50.0
var gas := 0.0
var supply := 0.0
var supply_max := 0
var ups := {} # upgrade -> level
var busy_ups := {} # upgrade -> true while it is researched
var power_at := {} # power -> tick it is ready
var kinds := {} # unit -> its numbers, where a node has changed them
var powers := {} # power -> its numbers, with the nodes
var shut := {} # late unit -> the node that opens it, as long as that is not taken
var mods := {} # what mastery points come to: dig, train, hero_back, guard; 1 if nothing
var hero := 0
var mate := 0 # the second Alpha, if there is one
var mate_back := 0
var coming := [] # who comes back by pod: [tick, kind, stripes]
var fallen := 0 # wolves since two came back for them
var hero_back := 0
var hero_kills := 0
var hero_level := 1 # the Hunger's size is the same number
var gorged := false # Gorge has just been called, and it runs wild as soon as it is there
var kills := 0
var lost := 0
var mined := 0.0
var plans := [] # drills and pumps that wait for ore: [{k, p}]
var pinged := -99 # the tick of the last ping


## Whether somebody commands it: without an ally the second player is an empty place.
func plays() -> bool:
	return team == 1 or commander != ""


func takes(piece: String, more := {}) -> void:
	kit[piece] = Defs.KITS[piece].duplicate()
	kit[piece].merge(more, true)


func mod(what: String) -> float:
	return mods.get(what, 1.0)


## How large his hero is drawn and how far it bites, beside one of its kind.
func hero_size() -> float:
	var s: Array = c.get("hero", {}).get("size", [1.0, 0.0])
	return s[0] + s[1] * (hero_level - 1)


## What the army has to kill, in supply, for the next level; 0 if there is none.
func hero_needs() -> int:
	var h: Dictionary = c.get("hero", {})
	return int(h.step) + int(h.more) * (hero_level - 1) if h.has("step") and hero_level < int(h.most) else 0


func up(what: String) -> int:
	return ups.get(what, 0)
