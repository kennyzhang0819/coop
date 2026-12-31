extends "res://view/fx_pool.gd"
## Health, shield, energy and progress over units and buildings, in whole pixels, all in one draw call.
## Shown over whoever is hurt, over all in `selected`, and over everybody while `all` is set (Alt).

const MANY := 768
const PER := 30.0 # health a part of the bar stands for

var all := false ## while Alt is held
var hurt := true ## the wounded always show theirs
var selected := {} ## ids of who is selected -> true


func _init() -> void:
	super(QuadMesh.new(), "fx_bar", MANY, true, 100)


func show_all(world: RefCounted, units: Node3D, cam: Camera3D) -> void:
	start()
	var high: float = cam.get_viewport().get_visible_rect().size.y if cam.is_inside_tree() else 900.0
	var metre: float = high / (2.0 * tan(deg_to_rad(cam.fov / 2.0)) * cam.dist) # pixels
	var line := clampf(roundf(high / 260.0), 3.0, 7.0)
	for u: RefCounted in world.units:
		if u.d.has("resource") or u.d.has("ghost") or not units.by_id.has(u.id) or u.hp <= 0.0:
			continue
		var mine: bool = u.team == 0
		var chosen: bool = all or selected.has(u.id)
		var rising: bool = u.structure and u.built < 1.0
		if not chosen and not rising and not (hurt and (u.hp < u.hp_max - 0.5 or u.shield < u.shield_max - 0.5 or u.extra > 0.0)):
			continue
		var n: Node3D = units.by_id[u.id].n
		var wide := clampf(roundf(u.r * 1.9 * metre), 24.0, 190.0)
		var part: float = clampf(u.hp / u.hp_max, 0.0, 1.0)
		var tint := Color(0.3, 0.9, 0.25) if part > 0.6 else (Color(0.98, 0.8, 0.15) if part > 0.3 else Color(0.98, 0.22, 0.12))
		tint.a = clampf(roundf(u.hp_max / PER), 1.0, 60.0) / 100.0
		var shield := -1.0
		if u.extra > 0.0:
			shield = clampf((u.shield + u.extra) / maxf(u.shield_max + u.extra, 100.0), 0.0, 1.0)
		elif u.shield_max > 0.0:
			shield = clampf(u.shield / u.shield_max, 0.0, 1.0)
		var energy: float = clampf(u.energy / u.energy_max, 0.0, 1.0) if chosen and mine and u.energy_max > 0.0 else -1.0
		var going := -1.0
		if rising:
			going = u.built
		elif mine and chosen and not u.queue.is_empty():
			going = clampf(u.queue[0].t / u.queue[0].total, 0.0, 1.0)
		elif mine and not u.channel.is_empty() and u.channel.end - u.channel.from > 20:
			going = clampf(float(world.tick - u.channel.from) / (u.channel.end - u.channel.from), 0.0, 1.0)
		elif mine and u.dies != 0 and u.dies > u.born:
			going = clampf(float(u.dies - world.tick) / (u.dies - u.born), 0.0, 1.0)
		var y: float = n.position.y + units.tall(u) + 0.3
		if rising:
			y = maxf(y, units.ground.height_at(u.pos) + 1.0)
		put(Transform3D(Vector3(wide, line, 0), Vector3.ZERO, Vector3.ZERO, Vector3(n.position.x, y, n.position.z)), Color(part, shield, energy, going), tint)
	show_now(0.0)
