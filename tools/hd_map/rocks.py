"""Natural cliffs: blocks laid in beds, melted into one, worn, and baked onto a light mesh. python3.13 tools/hd_map/rocks.py
cliff_* have their face to the camera (-y), their foot at z = 0 and are about 3.4 m wide; what lies behind them is land."""
import math
import random
import time

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise

import kit
from kit import Nodes, lin

VOXEL = 0.055 if kit.QUICK else 0.035


def block(bm, r, at, size, turn, lean=0.12):
    """A hewn box: its corners pulled in, a few cut."""
    pts = []
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                p = Vector((x * r.uniform(0.72, 1), y * r.uniform(0.7, 1), z * r.uniform(0.86, 1)))
                if r.random() < 0.5:
                    a = r.randrange(3)
                    q = p.copy()
                    q[a] *= 0.55
                    p[(a + 1) % 3] *= 0.6
                    pts.append(q)
                pts.append(p)
    m = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(r.gauss(0, lean), 4, "X") @ Matrix.Rotation(r.gauss(0, lean * 0.7), 4, "Y")
    b = bmesh.new()
    vs = [b.verts.new(m @ Vector((p.x * size[0] / 2, p.y * size[1] / 2, p.z * size[2] / 2))) for p in pts]
    bmesh.ops.convex_hull(b, input=vs)
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    me = bpy.data.meshes.new("t")
    b.to_mesh(me)
    b.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def cliff(seed, w, h, deep=1.7, big=1.0):
    r = random.Random(seed)
    bm = bmesh.new()
    z = -0.5
    while z < h - 0.25:
        t = min(r.uniform(0.45, 1.25) * big, h - z + 0.1)
        k = z / h
        x = -w / 2
        while x < w / 2 - 0.2:
            l = r.uniform(0.7, 1.7) * (1 + (big - 1) * 0.6)
            edge = abs((x + l / 2) / (w / 2)) ** 2.5
            back = 0.45 * k + 0.5 * edge + r.uniform(-0.28, 0.28)
            top = t * r.uniform(0.95, 1.3) - edge * 0.25 * k
            block(bm, r, (x + l / 2, back + deep * 0.5, z + top / 2), (l * 1.25, deep, top * 1.12), r.gauss(0, 0.16))
            x += l * 0.86
        z += t * 0.88
    for i in range(3):  # fallen at its foot
        s = r.uniform(0.35, 0.7)
        block(bm, r, (r.uniform(-w / 2 + 0.3, w / 2 - 0.3), r.uniform(-0.15, 0.2), s * 0.2), (s * 1.3, s, s), r.random() * 6, 0.4)
    return bm


def boulder(seed, flat=0.75):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(4):
        a, d = r.random() * 6.28, (0 if i == 0 else 0.42)
        s = 1.45 if i == 0 else r.uniform(0.6, 1.0)
        block(bm, r, (math.cos(a) * d, math.sin(a) * d, s * flat * 0.3), (s, s * 0.9, s * flat), r.random() * 6, 0.25)
    return bm


def spire(seed, h=4.2):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(7):
        a, d = i * 1.05 + r.random() * 0.4, (0 if i == 0 else r.uniform(0.45, 0.85))
        t = h if i == 0 else h * r.uniform(0.25, 0.72)
        z = -0.4
        s = 1.25 if i == 0 else r.uniform(0.6, 0.95)
        while z < t:
            k = r.uniform(0.7, 1.3)
            q = s * (1 - 0.55 * max(0, z) / t)
            block(bm, r, (math.cos(a) * d + 0.06 * z, math.sin(a) * d, z + k / 2), (q, q, k * 1.25), a, 0.09)
            z += k * 0.85
    return bm


def finish(name, bm, tris):
    """The fine mesh and the light one."""
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name + "_high", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size, m.adaptivity = "VOXEL", VOXEL, 0
    s = ob.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, 2
    d = bpy.context.evaluated_depsgraph_get()
    hi = bpy.data.meshes.new_from_object(ob.evaluated_get(d))
    ob.modifiers.clear()
    ob.data = hi
    n = len(hi.vertices)
    co, no = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    hi.vertices.foreach_get("co", co)
    hi.vertices.foreach_get("normal", no)
    co, no = co.reshape(-1, 3), no.reshape(-1, 3)
    off = np.empty(n, np.float32)
    for i, p in enumerate(co):  # beds worn unevenly, cracks, grain
        v = Vector(p)
        warp = noise.noise(v * 0.9) * 0.5
        beds = abs(((v.z + warp + v.x * 0.08) * 3.3) % 1 - 0.5) * 2
        crack = abs(noise.noise(Vector((v.x * 1.5, v.y * 1.5, v.z * 0.45)) + Vector((9, 3, 1))))
        off[i] = -0.045 * max(0, 1 - beds * 4) - 0.07 * max(0, 1 - crack * 16) + 0.035 * noise.fractal(v * 3.1, 1.0, 2.0, 4) + 0.02 * abs(noise.noise(v * 9))
    side = 1 - 0.5 * np.abs(no[:, 2])
    co += no * (off * side)[:, None]
    hi.vertices.foreach_set("co", co.ravel())
    hi.update()
    hi.shade_smooth()
    lo = bpy.data.objects.new(name, hi.copy())
    bpy.context.scene.collection.objects.link(lo)
    k = lo.modifiers.new("d", "DECIMATE")
    k.ratio = min(1.0, tris / (len(hi.polygons) * 2))
    k.use_collapse_triangulate = True
    d = bpy.context.evaluated_depsgraph_get()
    lo.data = bpy.data.meshes.new_from_object(lo.evaluated_get(d))
    lo.modifiers.clear()
    b = bmesh.new()  # what lies under the ground nobody sees
    b.from_mesh(lo.data)
    bmesh.ops.delete(b, geom=[f for f in b.faces if max(v.co.z for v in f.verts) < -0.12 or (f.normal.z < -0.8 and f.calc_center_median().z < 0.3)], context="FACES")
    b.to_mesh(lo.data)
    b.free()
    return ob, lo


# bed, other bed, warm stain, worn edge, hollow; how far beds are stretched flat (3 is layered, 1 is not)
STONE = {"bed": "#454450", "other": "#6f6b78", "stain": "#7d5e4e", "edge": "#a59d9e", "hollow": "#2e2830", "layers": 3.2}


def paint(mat, what, tone=STONE):
    k = Nodes(mat)
    out = k.n("OutputMaterial")
    if what == "normal":
        s = k.n("BsdfDiffuse")
        b = k.n("Bump")
        b.inputs["Strength"].default_value = 0.5
        b.inputs["Distance"].default_value = 0.03
        k.put(k.math("ADD", k.math("MULTIPLY", k.noise(9.0, 6), 0.7), k.math("MULTIPLY", k.noise(45.0, 3), 0.25)), b.inputs["Height"])
        k.put(b.outputs[0], s.inputs["Normal"])
        k.put(s.outputs[0], out.inputs[0])
        return
    g = k.n("NewGeometry")
    n1, n2, bed = k.noise(0.9, 3), k.noise(8.0, 6), k.noise(1.1, 5, (0.8 / tone["layers"], 0.8 / tone["layers"], tone["layers"]))
    c = k.mix(lin(tone["bed"]), lin(tone["other"]), k.range(bed, 0.36, 0.64))
    c = k.mix(c, lin(tone["stain"]), k.math("MULTIPLY", k.range(k.math("ADD", k.math("MULTIPLY", n1, 0.5), k.math("MULTIPLY", bed, 0.5)), 0.5, 0.66), 0.75))
    c = k.mix(c, lin(tone["edge"]), k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.515, 0.60), 0.8))
    c = k.mix(c, lin(tone["hollow"]), k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.49, 0.42), 0.75))
    c = k.mix(c, k.mix(lin("#ffffff"), lin("#000000"), k.range(n2, 0.75, 0.25, 0.0, 0.3)), 1.0, "MULTIPLY")
    z = k.n("SeparateXYZ")
    k.put(g.outputs["Normal"], z.inputs[0])
    shade = k.math("MULTIPLY", k.range(k.ao(0.35), 0.0, 1.0, 0.2, 1.0), k.range(k.ao(1.6), 0.0, 0.9, 0.4, 1.0))
    shade = k.math("MULTIPLY", shade, k.range(z.outputs[2], -0.5, 0.9, 0.66, 1.0))
    m = k.n("CombineColor")
    for i in range(3):
        k.put(k.math("POWER", shade, (1.15, 1.0, 0.85)[i]), m.inputs[i])
    c = k.mix(c, m.outputs[0], 1.0, "MULTIPLY")
    e = k.n("Emission")
    k.put(c, e.inputs[0])
    k.put(e.outputs[0], out.inputs[0])


def join(obs):
    bm = bmesh.new()
    l = bm.faces.layers.int.new("piece")
    for i, o in enumerate(obs):
        n = len(bm.faces)
        o.data.transform(Matrix.Translation((kit.SPREAD * i, 0, 0)))
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]:
            f[l] = i
            f.smooth = True
            f.material_index = 0
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("all")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("all", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def blocks():
    """The smooth look: the same beds of fewer blocks, left as they are but for a cut edge."""
    made = []
    for name, bm in (("cliff_a", cliff(3, 3.0, 2.9, big=1.6)), ("cliff_b", cliff(8, 3.0, 3.4, big=1.6)), ("cliff_c", cliff(14, 3.2, 2.6, big=1.6)), ("cliff_d", cliff(21, 2.6, 3.9, big=1.6)),
            ("cliff_tall", cliff(33, 3.8, 5.6, 2.2, big=1.7)),
            ("cliff_e", cliff(41, 3.0, 3.1, big=1.8)), ("cliff_f", cliff(52, 3.8, 2.8, big=1.4)), ("cliff_g", cliff(63, 2.4, 3.6, big=2.0)), ("cliff_h", cliff(74, 3.6, 3.3, big=1.6)), ("cliff_low", cliff(85, 3.4, 1.7, big=1.3)),
            ("boulder_a", boulder(4)), ("boulder_b", boulder(5, 0.95)), ("boulder_c", boulder(9, 0.6)), ("spire_a", spire(2)), ("spire_b", spire(6, 3.2))):
        p = kit.Piece(name)
        bmesh.ops.dissolve_limit(bm, angle_limit=0.12, verts=bm.verts, edges=bm.edges)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.3], offset=0.045, segments=1, affect="EDGES", clamp_overlap=True)
        for f in bm.faces:
            f.material_index = kit.NAMES.index("rock")
        p.bm = bm
        made.append(p)
    kit.bake("rocks", made)


def bake_rocks(sheet, made, tone=STONE, size=2048):
    """Bakes [(name, bmesh of overlapping blocks, triangles of the light mesh)] onto one sheet, art3d/hd/.../<sheet>."""
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit.engine(8)
    size = size // 2 if kit.QUICK else size
    hi, lo = [], []
    for name, bm, tris in made:
        a, b = finish(name, bm, tris)
        hi.append(a)
        lo.append(b)
        print(f"  {name} {len(a.data.vertices)} -> {len(b.data.polygons)} {time.time() - t0:.0f}s", flush=True)
    hi, lo = join(hi), join(lo)
    lo.data.shade_smooth()
    kit.unwrap(lo, 0.003)
    mh, ml = bpy.data.materials.new("high"), bpy.data.materials.new("low")
    hi.data.materials.append(mh)
    lo.data.materials.append(ml)
    b = bpy.context.scene.render.bake
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, 0.12, 0.3
    got = {}
    for what in ("colour", "normal"):
        img = kit.image(what, size)
        k = Nodes(ml)
        i = k.n("TexImage")
        i.image = img
        k.t.nodes.active = i
        paint(mh, what, tone)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active = lo
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT", use_clear=True)
        got[what] = kit.pixels(img)
        print(f"  {what} {time.time() - t0:.0f}s", flush=True)
    c, n = kit.srgb(got["colour"][..., :3]), got["normal"]
    one = np.ones(c.shape[:2])
    kit.write(sheet, np.dstack([c, one * 0]))
    kit.write(sheet + "_n", np.dstack([n[..., 0], n[..., 1], one * 0.9, one * 0]))
    kit.export(sheet, kit.split(lo, [m[0] for m in made]))
    print(f"  done {time.time() - t0:.0f}s", flush=True)


def main():
    if kit.SMOOTH:
        return blocks()
    made = [("cliff_a", cliff(3, 3.6, 2.9), 900), ("cliff_b", cliff(8, 3.4, 3.4), 950), ("cliff_c", cliff(14, 3.8, 2.6), 900), ("cliff_d", cliff(21, 3.0, 3.9), 950),
            ("cliff_tall", cliff(33, 4.4, 5.6, 2.2), 1300),
            ("cliff_e", cliff(41, 3.2, 3.1, big=1.5), 700), ("cliff_f", cliff(52, 4.4, 2.8, big=0.75), 1000), ("cliff_g", cliff(63, 2.6, 3.6, big=1.9), 650), ("cliff_h", cliff(74, 4.0, 3.3), 950), ("cliff_low", cliff(85, 3.8, 1.7, big=0.8), 650), ("boulder_a", boulder(4), 320), ("boulder_b", boulder(5, 0.95), 320), ("boulder_c", boulder(9, 0.6), 280),
            ("spire_a", spire(2), 800), ("spire_b", spire(6, 3.2), 700)]
    bake_rocks("rocks", made)


if __name__ == "__main__":
    main()
