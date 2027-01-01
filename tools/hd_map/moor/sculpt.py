"""Shapes of the moor that are worn and grown, not built: parts melted into one, weathered, then baked onto a light mesh.
A set is a list of (name, bmesh, triangles, how it weathers); see stones.py, ruins.py, trees.py. Blender's axes: the camera is at -y."""
import math
import os
import random
import sys
import time

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit
from kit import Nodes, lin

kit.target("moor")

SOFT = 2  # how round everything is worn
FINE = 0.055 if kit.QUICK else 0.034


def hewn(bm, r, at, size, turn=0.0, lean=0.0, cut=0.5, wear=0.14):
    """A block: its corners pulled in, a few cut off."""
    pts = []
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                p = Vector((x * r.uniform(1 - wear * 2, 1), y * r.uniform(1 - wear * 2, 1), z * r.uniform(1 - wear, 1)))
                if r.random() < cut:
                    a = r.randrange(3)
                    q = p.copy()
                    q[a] *= 0.6
                    p[(a + 1) % 3] *= 0.65
                    pts.append(q)
                pts.append(p)
    m = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(r.gauss(0, lean), 4, "X") @ Matrix.Rotation(r.gauss(0, lean * 0.8), 4, "Y")
    hull(bm, [m @ Vector((p.x * size[0] / 2, p.y * size[1] / 2, p.z * size[2] / 2)) for p in pts])


def hull(bm, pts):
    b = bmesh.new()
    bmesh.ops.convex_hull(b, input=[b.verts.new(p) for p in pts])
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    me = bpy.data.meshes.new("t")
    b.to_mesh(me)
    b.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def limb(bm, path, radii, sides=9, flat=1.0):
    """A closed tube through points."""
    b = bmesh.new()
    last, up = None, None
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        up = t.orthogonal().normalized() if up is None else (up - t * up.dot(t)).normalized()
        s = t.cross(up)
        ring = [b.verts.new(p + (up * math.cos(6.28319 * j / sides) + s * math.sin(6.28319 * j / sides) * flat) * radii[i]) for j in range(sides)]
        if last:
            for j in range(sides):
                b.faces.new([last[j], last[(j + 1) % sides], ring[(j + 1) % sides], ring[j]])
        else:
            b.faces.new(ring)
        last = ring
    b.faces.new(last)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new("t")
    b.to_mesh(me)
    b.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


# --- weather: how far out a point of the fine mesh is moved ---

def slate(v, n):  # thin beds, joints, grain
    warp = noise.noise(v * 0.7) * 0.6
    z = (v.z + warp * 0.5 + v.x * 0.10) * 4.6
    bed = z % 1
    who = noise.noise(Vector((math.floor(z) * 7.3, v.x * 0.9, v.y * 0.9)))
    joint = abs(noise.noise(Vector((v.x * 1.7, v.y * 1.7, math.floor(z) * 0.6))))
    side = 1 - 0.7 * abs(n.z)
    return side * (0.075 * who - 0.055 * max(0, 1 - min(bed, 1 - bed) * 9) - 0.05 * max(0, 1 - joint * 14)) + 0.022 * noise.fractal(v * 3.0, 1.0, 2.0, 4)


def smooth_stone(v, n):
    return 0.03 * noise.fractal(v * 1.6, 1.0, 2.0, 5) - 0.03 * max(0, 1 - abs(noise.noise(v * 1.3 + Vector((3, 8, 1)))) * 22)


def masonry(v, n):
    return 0.016 * noise.fractal(v * 3.4, 1.0, 2.0, 4) - 0.02 * max(0, 1 - abs(noise.noise(v * 1.5 + Vector((5, 2, 7)))) * 30)


def bark(v, n):  # twisted cords; what is long and thin runs up the trunk
    a = math.atan2(v.y, v.x)
    q = Vector((math.cos(a + v.z * 0.25) * 2.6, math.sin(a + v.z * 0.25) * 2.6, v.z * 0.45))
    return 0.055 * (abs(noise.noise(q)) * 2 - 0.5) + 0.02 * (abs(noise.noise(Vector((v.x * 7, v.y * 7, v.z * 1.3)))) * 2 - 0.5)


def earth(v, n):
    return 0.05 * noise.fractal(v * 2.2, 1.0, 2.0, 4)


def finish(name, bm, tris, weather, fine=None, keep_under=False):
    """The fine mesh and the light one."""
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name + "_high", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size, m.adaptivity = "VOXEL", (fine or FINE) * (1 if not kit.QUICK or not fine else 1.6), 0
    s = ob.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, SOFT
    d = bpy.context.evaluated_depsgraph_get()
    hi = bpy.data.meshes.new_from_object(ob.evaluated_get(d))
    ob.modifiers.clear()
    ob.data = hi
    n = len(hi.vertices)
    co, no = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    hi.vertices.foreach_get("co", co)
    hi.vertices.foreach_get("normal", no)
    co, no = co.reshape(-1, 3), no.reshape(-1, 3)
    off = np.fromiter((weather(Vector(p), Vector(q)) for p, q in zip(co.tolist(), no.tolist())), np.float32, n)
    co += no * off[:, None]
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
    b = bmesh.new()  # what nobody sees
    b.from_mesh(lo.data)
    if not keep_under:
        bmesh.ops.delete(b, geom=[f for f in b.faces if max(v.co.z for v in f.verts) < -0.15 or (f.normal.z < -0.8 and f.calc_center_median().z < 0.3) or (f.normal.y > 0.75 and name.startswith(("step", "cliff", "wall", "quay", "bank")))], context="FACES")
    b.to_mesh(lo.data)
    b.free()
    lo.data.validate()
    return ob, lo


# colours: body, its other tone, its third, worn edge, crack, how much moss grows, how wet it runs
STONE = ("#4f565e", "#747b80", "#73695b", "#a9aeab", "#23272d", 0.55, 0.8)
HEWN = ("#5d6064", "#7c7d79", "#776c5c", "#aeb0a8", "#262a2f", 0.60, 0.55)
BARK = ("#4d463f", "#6b6156", "#565d4a", "#958b7b", "#1d1b1a", 0.55, 0.3)


def paint(mat, spec, what):
    a, b, c3, worn, crack, moss, wet = spec
    k = Nodes(mat)
    out = k.n("OutputMaterial")
    g = k.n("NewGeometry")
    n2 = k.noise(7.0, 6)
    if what == "normal":
        s = k.n("BsdfDiffuse")
        bump = k.n("Bump")
        bump.inputs["Strength"].default_value = 0.4
        bump.inputs["Distance"].default_value = 0.03
        k.put(k.math("ADD", k.math("MULTIPLY", k.noise(7.0, 5), 0.7), k.math("MULTIPLY", k.noise(26.0, 3), 0.25)), bump.inputs["Height"])
        k.put(bump.outputs[0], s.inputs["Normal"])
        k.put(s.outputs[0], out.inputs[0])
        return
    z = k.n("SeparateXYZ")
    k.put(g.outputs["Normal"], z.inputs[0])
    up = z.outputs[2]
    near, far = k.ao(0.30), k.ao(1.5)
    grows = k.math("ADD", k.range(up, 0.25, 0.85, 0.0, 0.52), k.math("ADD", k.math("MULTIPLY", k.noise(1.1, 4), 0.75), k.math("MULTIPLY", k.noise(6.0, 4), 0.25)))
    mossy = k.math("MULTIPLY", k.range(grows, 0.84, 0.98), moss)
    runs = k.math("MULTIPLY", k.math("MULTIPLY", k.range(k.noise(1.6, 4, (2.6, 2.6, 0.22)), 0.50, 0.62), k.range(up, 0.55, 0.15)), wet)
    if what == "rough":
        q = k.n("CombineColor")
        r = k.math("SUBTRACT", k.math("ADD", 0.70, k.math("MULTIPLY", n2, 0.12)), k.math("MULTIPLY", runs, 0.40))
        k.put(k.math("ADD", r, k.math("MULTIPLY", mossy, 0.2)), q.inputs[0])
        e = k.n("Emission")
        k.put(q.outputs[0], e.inputs[0])
        k.put(e.outputs[0], out.inputs[0])
        return
    bed = k.noise(1.0, 5, (0.3, 0.3, 2.6) if spec is not BARK else (3.0, 3.0, 0.3))
    c = k.mix(lin(a), lin(b), k.range(bed, 0.38, 0.62))
    c = k.mix(c, lin(c3), k.math("MULTIPLY", k.range(k.noise(0.9, 3), 0.5, 0.66), 0.7))
    c = k.mix(c, lin(worn), k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.515, 0.60), 0.75))
    c = k.mix(c, lin(crack), k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.49, 0.43), 0.75))
    c = k.mix(c, lin("#9aa08a"), k.math("MULTIPLY", k.range(k.noise(3.2, 6), 0.62, 0.68), 0.45))  # lichen
    c = k.mix(c, k.mix(lin("#ffffff"), lin("#3a424c"), k.math("MULTIPLY", runs, 0.75)), 1.0, "MULTIPLY")
    green = k.mix(lin("#434c2e"), lin("#62693d"), k.range(k.noise(3.0, 5), 0.35, 0.68))
    c = k.mix(c, green, k.math("MULTIPLY", mossy, 0.92))
    c = k.mix(c, k.mix(lin("#ffffff"), lin("#000000"), k.range(n2, 0.75, 0.25, 0.0, 0.18)), 1.0, "MULTIPLY")
    shade = k.math("MULTIPLY", k.range(near, 0.0, 1.0, 0.25, 1.0), k.range(far, 0.0, 0.9, 0.42, 1.0))
    shade = k.math("MULTIPLY", shade, k.range(up, -0.6, 0.9, 0.62, 1.0))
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


def bake(set_name, made, spec, size=2048, samples=8, reach=0.12):
    """made: (name, bmesh, triangles, weather[, voxel])."""
    t0 = time.time()
    kit.engine(samples)
    if kit.QUICK:
        size //= 2
    hi, lo = [], []
    for name, bm, tris, weather, *more in made:
        a, b = finish(name, bm, tris, weather, *more)
        hi.append(a)
        lo.append(b)
        print(f"  {name} {len(a.data.vertices)} -> {len(b.data.polygons)} {time.time() - t0:.0f}s", flush=True)
    hi, lo = join(hi), join(lo)
    lo.data.shade_smooth()
    kit.unwrap(lo, 0.0025)
    mh, ml = bpy.data.materials.new("high"), bpy.data.materials.new("low")
    hi.data.materials.append(mh)
    lo.data.materials.append(ml)
    b = bpy.context.scene.render.bake
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, reach, reach * 2.5
    got = {}
    for what in ("colour", "normal", "rough"):
        img = kit.image(what, size)
        k = Nodes(ml)
        i = k.n("TexImage")
        i.image = img
        k.t.nodes.active = i
        paint(mh, spec, what)
        bpy.context.scene.cycles.samples = 1 if what == "rough" else (4 if kit.QUICK else samples)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active = lo
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT", use_clear=True)
        got[what] = kit.pixels(img)
        print(f"  {what} {time.time() - t0:.0f}s", flush=True)
    c, n, r = kit.srgb(got["colour"][..., :3]), got["normal"], got["rough"][..., 0]
    zero = np.zeros(c.shape[:2])
    kit.write(set_name, np.dstack([c, zero]))
    kit.write(set_name + "_n", np.dstack([n[..., 0], n[..., 1], r, zero]))
    kit.export(set_name, kit.split(lo, [m[0] for m in made]))
    print(f"{set_name} done {time.time() - t0:.0f}s", flush=True)


def begin():
    bpy.ops.wm.read_factory_settings(use_empty=True)
