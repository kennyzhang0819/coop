extends "res://view/stand/hero.gd"
## The screen of Last Stand round the hero one steers: what is on it is bar.gd, tree.gd and top.gd. docs/stand.md, docs/hud.md

const Bar := preload("res://view/stand/bar.gd")
const Tree_ := preload("res://view/stand/tree.gd")
const Top := preload("res://view/stand/top.gd")

var bar: Bar
var tree: Tree_
var top: Top
var _flash := {} # skill -> when it was used


func _screen() -> void:
	bar = Bar.new(self)
	tree = Tree_.new(self)
	top = Top.new(self)
	parts = [tree, bar, top]


func buy_next(col: String, side: int) -> void:
	tree.buy_next(col, side)


func heard() -> void:
	super()
	for e: Dictionary in w.events:
		match e.e:
			"skill":
				_flash[e.k] = Time.get_ticks_msec()
			"cracks", "breaks":
				top.struck(e.id, e.e == "breaks", e.pos)


func mark(on: Node) -> void:
	var h: RefCounted = m.it(w)
	if h != null:
		_life(on, h)
	super(on)


## His health round him, so that one need not look away from the fight.
func _life(on: Node, h: RefCounted) -> void:
	var part: float = clampf(h.hp / h.hp_max, 0.0, 1.0)
	var r: float = h.r + 0.55
	var n := 40
	for i in n:
		var a: Vector2 = h.pos + Vector2.from_angle(-PI / 2.0 + TAU * i / n) * r
		var b: Vector2 = h.pos + Vector2.from_angle(-PI / 2.0 + TAU * (i + 1) / n) * r
		on._line(a, b, 0.24, Color(0.04, 0.03, 0.04, 0.55))
		if i < part * n:
			on._line(a, b, 0.15, Color(Brush.life(part), 0.95))
