extends "res://view/fx3d.gd"
## The effects of view/fx3d.gd in pixels: the same events, areas and states, drawn by the shaders of snap.gd, with sprites
## for eggs, pods and larvae, and bodies that fall. What is only here: `burst` adds drawn explosions, big ones shake the ground.

const Snap := preload("res://view/pixel3d/snap.gd")
const Nest := preload("res://view/pixel3d/brood.gd")
const Atlas := preload("res://view/pixel3d/atlas.gd")
const Batch := preload("res://view/pixel3d/batch.gd")

var _drawn: Array = [] # explosions as sprites: {s, row, at, t, v, left}


func _init(g: Ground, u: Node3D, c: Camera3D) -> void:
	super(g, u, c)
	for p: Pool in [marks, marks_now, zones.pool, shells, streaks, streaks_now, puffs, puffs_now]:
		p.mat.shader = Snap.shader(p.mat.shader.resource_path.get_file().get_basename())
	moss.mat.shader = Snap.shader("fx_moss")
	chips.mat.shader = load("res://view/pixel3d/chip.gdshader")
	chips.multimesh.mesh = QuadMesh.new()
	chips.multimesh.custom_aabb = Pool.EVERYWHERE
	for p: Pool in [solids, crystals]:
		p.mat.shader = load("res://view/pixel3d/solid.gdshader")
		p.mat.set_shader_parameter("gem", 1.0 if p == crystals else 0.0)
		p.multimesh.mesh = QuadMesh.new()
	materials.append(chips.mat)
	brood.free()
	brood = Nest.new(self)
	add_child(brood)
	units.extra = [brood.draw, _draw_bursts]
	units.thud = _thud


## Out of a chimney.
func smoke(at: Vector3, much: float) -> void:
	puff(Looks.SMOKE, at + spread(0.15, 0.1), Vector3(0.7, 1.5, -0.1) + spread(0.2, 0.3), 0.25 + much * 0.12, 0.9 + much * 0.4, 2.6 + much * 0.5, Color(0.36, 0.33, 0.36, 0.7), -0.1, 0.25, 0.3)
	if luck() < 0.15:
		puff(Looks.SPARK, at, Vector3(0.5, 2.2, 0) + spread(0.7, 0.8), 0.04, 0.03, 1.2, Looks.tone("fire"), 0.4, 0.3, 0, 0.3)


## Where the grid of texels stands on the screen.
func grid(px: float, at: Vector2) -> void:
	for p: Pool in _pools():
		p.mat.set_shader_parameter("px", px)
		p.mat.set_shader_parameter("grid", at)
	moss.mat.set_shader_parameter("px", px)
	moss.mat.set_shader_parameter("grid", at)


func show_all(w: RefCounted, part: float, all: bool, delta: float) -> void:
	super(w, part, all, delta)
	cam.h_offset = snappedf(cam.h_offset, 1.0 / 24.0) # by whole texels
	cam.v_offset = snappedf(cam.v_offset, 1.0 / 24.0)
	units.finish()


## Somebody big hits the ground.
func _thud(at: Vector3, r: float) -> void:
	if not sees(Vector2(at.x, at.z)):
		return
	_dust(at, 9, 0.5 + r * 0.7)
	mark(Looks.SHOCK, at, 0.4, r * 1.9, 0.3, Color(0.9, 0.8, 0.6, 0.6))
	jolt(at, 0.10 + r * 0.05)


const DRAWN := {"fire": "fire", "gold": "gold", "leaf": "leaf", "bile": "leaf", "rot": "purple", "purple": "purple", "cyan": "cyan", "pink": "pink"}


func burst(at: Vector3, r: float, tone: String, wait := 0.0) -> void:
	super(at, r, tone, wait)
	if r >= 0.55 and _drawn.size() < 60:
		var sheet := "boom_s" if r < 1.0 else ("boom_m" if r < 2.0 else "boom_l")
		_drawn.append({"s": sheet, "row": Atlas.fx[sheet].names.find(DRAWN.get(tone, "fire")), "at": at, "t": now + wait, "v": 0.055 + r * 0.008, "left": luck() < 0.5})


func _draw_bursts(b: RefCounted) -> void:
	for i in range(_drawn.size() - 1, -1, -1):
		var d: Dictionary = _drawn[i]
		var k := int(floorf((now - d.t) / d.v))
		var many: int = Atlas.fx[d.s].frames
		if k >= many:
			_drawn.remove_at(i)
		elif k >= 0:
			var f: Array = Atlas.sheets["fx/" + d.s][d.row * many + k]
			if f[2] > 0.0:
				var g := land_at(Vector2(d.at.x, d.at.z)) # what would be in the ground lies on it
				var over: float = maxf(0.0, d.at.y - g.y)
				b.add(f, g + Vector3(0, 0, 0.3), d.left, Color.WHITE, minf(over * 24.0 / units.up, f[5] + f[3]), 0.0, 0.0, 0.9, 2.0, 0.0)
