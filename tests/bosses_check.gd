extends SceneTree
## Foes with a name: whoever has a body of his own has a clip for each thing he does, and its blow falls when the circle on the ground does.

const Bosses := preload("res://sim/missions/bosses.gd")
const Defs := preload("res://sim/defs.gd")
const Hd := preload("res://view/hd.gd")
var bad := 0


func ok(yes: bool, what: String) -> void:
	print("ok    " if yes else "FAIL  ", what)
	bad += 0 if yes else 1


func _init() -> void:
	load("res://view/units3d.gd").thrifty = false
	Defs.load_all()
	var board: Node = load("res://scenes/main3d.tscn").instantiate()
	root.add_child(board)
	await process_frame
	board.set_process(false)
	board.open("bell")
	board.reveal = true
	var w: RefCounted = board.world
	var mid := Vector2(62, 58)
	board.cam.look_at_place(mid)
	var told: Dictionary = Defs.read("res://data/missions/bosses.json")
	for kind: String in told:
		var art: String = Defs.UNITS[kind].art
		if art != kind:
			continue
		var clips: Dictionary = Hd.facts[art].clips if Hd.has(art) else {}
		if told[kind].has("burst"):
			ok(absf(float(Hd.facts[art].clips.death.get("bursts", 0.0)) - float(told[kind].burst.wait)) < 0.06, "%s bursts in the clip when the circle does" % kind)
		for i in told[kind].acts.size():
			var wait: float = told[kind].acts[i].wait
			var clip := "act%d" % i
			ok(clips.has(clip) and absf(float(clips.get(clip, {}).get("hit", 0.0)) / wait - 1.0) < 0.3, "%s has a clip for act %d, made for about its %.1f s" % [kind, i, wait])
			if not clips.has(clip):
				continue
			w.sees.fill(255)
			var bosses := Bosses.new()
			var boss: RefCounted = w.spawn(kind, 2, mid)
			var mark: RefCounted = w.spawn("archer", 0, mid + Vector2(5, 0))
			mark.hp_max = 9999.0
			mark.hp = 9999.0
			mark.orders = [{"t": "hold"}]
			var b: Dictionary = bosses.add(w, boss)
			for j in b.next.size():
				b.next[j] = w.tick + 5 if j == i else 1 << 40
			var began := -1
			var blow := -1
			var at := -1.0
			for n in 120:
				var hp: float = mark.hp
				w.step()
				bosses.step(w)
				for e: Dictionary in w.events:
					if e.e == "act":
						began = w.tick
				board.fx.take(w)
				board.units.show_all(w, 1.0, true, 0.05)
				board.fx.show_all(w, 1.0, true, 0.05)
				var p: AnimationPlayer = board.units.by_id[boss.id].play
				p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
				p.advance(0.05)
				if began >= 0 and blow < 0 and w.tick - began >= Defs.ticks(wait):
					blow = w.tick
					at = p.current_animation_position if p.current_animation == clip else -1.0
					break
			ok(at >= 0.0 and absf(at - float(clips[clip].hit)) < 0.16, "%s strikes as it falls (%.2f, its clip says %.2f)" % [kind, at, clips[clip].hit])
			w.gone(boss)
			w.gone(mark)
			w.zones.clear()
			w.step()
	for kind: String in ["brute", "hulk"] + told.keys(): # a heavy blow is begun before its cooldown ends, and lands with the damage
		var foe: RefCounted = w.spawn(kind, 2, mid)
		var mark: RefCounted = w.spawn("archer", 0, mid + Vector2(foe.r + 0.6, 0))
		mark.hp_max = 99999.0
		mark.hp = 99999.0
		mark.orders = [{"t": "hold"}]
		mark.cds.fill(99999.0)
		foe.orders = [{"t": "hold"}]
		var p: AnimationPlayer = null
		var last: int = foe.fire_tick
		var blows := 0
		var worst := 0.0
		for n in 160:
			w.sees.fill(255)
			w.step()
			board.fx.take(w)
			board.units.show_all(w, 1.0, true, 0.05)
			board.fx.show_all(w, 1.0, true, 0.05)
			if p == null and board.units.by_id.has(foe.id):
				p = board.units.by_id[foe.id].play
				p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			if foe.fire_tick != last:
				last = foe.fire_tick
				blows += 1
				if blows > 1:
					var here: String = p.current_animation
					worst = maxf(worst, absf(p.current_animation_position - float(Hd.facts[foe.d.art].clips[here].hit)) if here.begins_with("attack") else 9.0)
			if p != null:
				p.advance(0.05)
		ok(blows > 2 and worst < 0.12, "%s: %d plain blows, the worst %.2f s beside the damage" % [kind, blows, worst])
		w.gone(foe)
		w.gone(mark)
		w.step()
	print("all good" if bad == 0 else "%d failed" % bad)
	quit(1 if bad > 0 else 0)
