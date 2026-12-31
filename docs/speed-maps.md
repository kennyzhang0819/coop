# Large maps, cheap

Shared pieces for every style: a map artist or the pixel board calls them, none has a look of its own. Check: `tests/bigmap_check.gd`.

| File | Use it for |
| --- | --- |
| `view/cache3d.gd` | whatever takes long to build: `Cache.keep("walls", [ground.key, look.seed, "res://view/hd/builder.gd"], func() -> Dictionary: ...)`. The second argument is what it hangs on: values, and files by their contents; name **every** script and table that shapes the result, or an old one comes back. Meshes go in without materials (set them after). `ground.key` stands for a map's cells and their shape. `cache=no` builds always. Kept in `user://built/`, the 40 newest. |
| `view/skins3d.gd` | textures: `Skins.texture(path, is_normal)`, `Skins.layers(paths)`. Packed to BC7, a quarter of the memory: 1024 with mipmaps 1.4 MB instead of 5.6. Sides must divide by 4. The first start packs (about 0.2 s for 1024), later ones read `user://skins/`. |
| `view/lod3d.gd` | `Lod.mesh(m)`, `Lod.under(node)`: coarser forms the engine picks by itself, skins too, some milliseconds a mesh. Needs an index: `Lod.welded(m)` gives one. `Lod.reach(node, 95.0)`: small growth is not drawn from high up. `Lod.seen(cam)`: the land in the picture. |
| `view/fog3d.gd` | `Fog.image(world, reveal)` instead of a loop over every cell |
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
