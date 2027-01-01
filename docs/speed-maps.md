# Large maps, cheap

Shared pieces for every style: a map artist or the pixel board calls them, none has a look of its own. Check: `tests/bigmap_check.gd`.

| File | Use it for |
| --- | --- |
| `view/cache3d.gd` | whatever takes long to build: `Cache.keep("walls", [ground.key, look.seed, "res://view/hd/builder.gd"], func() -> Dictionary: ...)`. The second argument is what it hangs on: values, and files by their contents; name **every** script and table that shapes the result, or an old one comes back. Meshes go in without materials (set them after). `ground.key` stands for a map's cells and their shape. `cache=no` builds always. Kept in `user://built/`, the 40 newest. |
| `view/skins3d.gd` | textures: `Skins.texture(path, is_normal)`, `Skins.layers(paths)`. Packed to BC7, a quarter of the memory: 1024 with mipmaps 1.4 MB instead of 5.6. Sides must divide by 4. The first start packs (about 0.2 s for 1024), later ones read `user://skins/`. |
| `view/lod3d.gd` | `Lod.mesh(m)`, `Lod.under(node)`: coarser forms the engine picks by itself, skins too, some milliseconds a mesh. Needs an index: `Lod.welded(m)` gives one. `Lod.reach(node, 95.0)`: small growth is not drawn from high up. `Lod.seen(cam)`: the land in the picture. |
| `view/fog3d.gd` | `Fog.image(world, reveal)` instead of a loop over every cell |
| `view/fog_layer3d.gd` | the board's own: smooths and fades the fog once a frame in a small picture. A shader that includes `fog.gdshaderinc` reads one texel where it read eight, so `fogged` may be called freely |
| `view/loading3d.gd` | the picture while a map is built; `wait.say("Walls", 0.5)` between the long steps |

## Rules for who builds land

- **By region.** One MultiMesh a kind, variant and region of 24 to 32 metres; one over the whole map is never culled, and its shadow pass neither. The camera shows about 35 by 25 metres.
- Merge what stands still and shares a material into one mesh a region: a draw call costs more than a thousand triangles.
- No shadow from what is lower than half a metre, or lies flat.
- A light with a shadow of its own costs its surroundings drawn again: the sun alone has one.
- The sun's shadow reaches as far as the camera sees (`view/light3d.gd`): do not set it to a map's size.
- Nothing per cell in `_process`. A map has 28 160 cells: a GDScript loop over them takes about 3 ms.

## What it brought

`foundry stress=200`, headless on the 4-core cloud machine, before and after by turns:

| | before | after |
| --- | --- | --- |
| scripts of the view a frame | 4.3 to 4.6 ms | 2.5 ms |
| p99 of frames | 12.8 to 14.0 ms | 6.9 ms, which is as fast as headless goes |
| opening a large map | 5.5 to 6 s | the same the first time, then 1.0 s |
| triangles of the land, at its coarsest | 463 thousand | 65 thousand |

The plain board draws about 90 to 95 calls and 90 to 150 thousand triangles at an empty place of a large map, as on the small ones; 400 calls with 52 units fighting. What a graphics card says to this is not known here.

Units out of the picture stand still and are not drawn (`Units.thrifty`; tests that watch them turn it off). They come back in the right place, in the clip they should be in.

The sim needed nothing: a tick costs the same on 176x160 as on 132x108. `tools/sim_bench.gd -- map=moor` measures there:

| ms a tick, mean and p95 | trains | foundry | moor | mesa |
| --- | --- | --- | --- | --- |
| `battle` | 3.6, 4.5 | 4.1, 5.8 | 3.9, 6.6 | 4.2, 5.8 |
| `march` | 2.4, 3.2 | 2.6, 4.3 | 2.3, 3.6 | 3.5, 5.6 |
| `waves` | 2.0, 3.3 | 1.6, 2.5 | 1.8, 2.7 | 1.4, 2.0 |

## The detailed land (`hd=1`)

`Dresser` keeps what it built: `_build()` is the slow part and may make numbers and meshes only, no nodes or materials; `Kept.state(land)` and `Kept.state(builder)` hold it (`Kept` is `view/cache3d.gd` and comes with the parent; do not declare it again in a child, that does not parse). A dresser of its own does the same and names its folder and pieces in `built_from`. **What `_build` draws on and `built_from` does not name comes back old.**

**Starting.** `demo.tscn` with a renderer and an empty `user://`, on the cloud machine (four slow cores), seconds from the start of the program until the map stands:

| | first start | was | second start and on | was |
| --- | --- | --- | --- | --- |
| foundry | 15.0 | 41.8 | 4.5 | 5.5 |
| moor | 12.9 | 47.6 | 3.7 | 4.5 |
| mesa | 19.1 | 46.9 | 3.7 | 4.6 |

- Most of the first start went into packing textures, which **a headless run never shows**: it does not pack.
- `Kit.begin` reads a map's pictures on the idle cores while its land is built. Until a whole folder is packed they are shown as they are (430 to 480 MB instead of 107 to 120), and `packer.gd` packs them meanwhile, in bands, on a thread of its own. The next start takes the packed ones. An array of textures takes one format, so it is a folder or nothing.
- **Whoever measures packs first**: `stress=`, `measure=1`, `pack=now`, the demo's meter and `tools/cost3d.gd` do so by themselves.
- A start before all is packed waits one to two seconds more for the pictures.
- The pictures of effects are read once: they were read anew with every scene, restart and style, half a second each time.
- `Lod.all` makes coarser forms on all cores (the mesa's pieces: 4.6 s to 2.9 s). A worker must not ask the renderer for anything while the main thread waits for it: that hangs.
- Tried and left out: two grounds at once and the ground's steps side by side. GDScript on several threads gained a tenth.
- The loading picture shows after about two seconds, once the scripts are read; before it there is Godot's own.

What `tools/cost3d.gd` finds, shadows included:

| moor, at the game's distance | draws | thousand triangles |
| --- | --- | --- |
| its eleven sights | 118 to 197 | 100 to 256 |
| the busiest of them with an army of 200 asked for, as many as find room, in HD | 545 | 784 |
| mesa: its busiest sight, then with such an army | 107, 382 | 601, 976 |

- **Geometry is no worry**, and neither is the mirror: 215 nodes on the whole map, 37 draws at the lake, no second pass over the scene. Making it reach less far would gain nothing one can measure.
- **The mesa merges its pieces a region at a time**: a third of the draws of the moor, but twice the triangles and 170 MB of buffers against 36. Three fifths of its triangles are shadow; pieces that throw none worth seeing could leave it.
- **Memory**: 180 MB of textures at 800x450 with everything packed, the picture's own buffers included; full screen adds buffers. The limit of 1.5 GB is far off.
- **Armies**: an HD unit is one surface, so one draw and one of shadow (there is one shadow map, not several), and shows about a thousand triangles at the game's distance out of its 4 to 24 thousand. A crowd of 200 on every sight in turn, 800x450:

| | draws | thousand triangles | textures | buffers |
| --- | --- | --- | --- | --- |
| foundry | 412 to 1251 | 396 to 1454 | 191 MB | 40 MB |
| moor | 414 to 488 | 404 to 541 | 180 MB | 38 MB |
| mesa | 351 to 781 | 645 to 1434 | 180 MB | 173 MB |

- **Pixels are what costs.** Held against each other in software: SSAO and the sun's shadow the most, then the ground's shader. SSAO at quality medium is now left out on this land, whose pieces and ground have their shade painted in: the difference in the pictures cannot be seen. `ssao=0` leaves it out everywhere, to compare.

On a real graphics card, in milliseconds, part by part: `godot --path . -s tools/cost3d.gd -- map=moor hd=1 at=108,86 time=1`. Without `time=1` it goes through all sights and only counts.

## On a real card: M3 Pro, 1600x900, 200 units, `measure=1`, second run

Measured by the owner on `claude/demo` at ce77f50 with the slot mend, so Pixel still had its coloured lines, hidden outlines and shake. Frames a second / GPU ms / slowest 1 % of frames in ms:

| | foundry | moor | mesa | yard |
| --- | --- | --- | --- | --- |
| HD | 136 / 6.9 / 10.7 | 135 / 7.7 / 10.7 | 127 / 7.5 / 10.4 | 129 / 7.3 / 10.4 |
| Pixel | 177 / 6.3 / 9.5 | 190 / 5.1 / 6.6 | 193 / 5.0 / 6.3 | 182 / 5.4 / 6.5 |

Not measured: full screen, `bake=0`, Pixel without lines.
