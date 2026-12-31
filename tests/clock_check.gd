extends SceneTree
## godot --headless --path . -s tests/clock_check.gd
## Ticks computed while a frame is drawn give the same game as ticks one after the other, at any frame rate.

const Clock := preload("res://view/clock.gd")
const Scenes := preload("res://tools/sim_scenes.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	for fps: float in [144.0, 60.0, 24.0, 9.0]:
		var a := Scenes.new("march")
		var b := Scenes.new("march")
		var clock := Clock.new()
		clock.take(a.world)
		var ticks := 0
		var heard := [0]
		clock.heard = func() -> void: heard[0] += 1
		var fair := true
		for owner in 2: # the first orders, so that there is something to do
			a.order(owner, Scenes.at(66, 57), "amove")
			b.order(owner, Scenes.at(66, 57), "amove")
		for i in int(fps * 3.0):
			ticks += clock.advance(1.0 / fps)
			fair = fair and clock.part() >= 0.0 and clock.part() <= 1.0 and absf(ticks * 0.05 - (i + 1) / fps) < 0.051
			clock._begin()
			clock._end()
		clock.advance(0.0)
		clock.advance(1.0, true)
		while b.world.tick < a.world.tick:
			b.world.step()
		ok(a.world.tick >= 58 and a.world.print_of() == b.world.print_of(), "%d fps: the same game after %d ticks, %d of them aside" % [fps, a.world.tick, clock.aside])
		ok(heard[0] == a.world.tick, "each is told of once")
		ok(fair, "and none much too early or late")
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
