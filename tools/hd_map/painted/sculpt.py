"""Shapes that are worn and grown, not built: parts melted into one, weathered, then baked onto a light mesh.
A set is a list of (name, bmesh, triangles, how it weathers); see stones.py, flora.py. How they are coloured: brush.py. Blender's axes: the camera is at -y."""
import math
import os
import random
import sys
import time

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit
from kit import Nodes, lin

kit.target("painted")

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

def finish(name, bm, tris, weather, fine=None, keep_under=False):
    """The fine mesh and the light one."""
    of = [f.material_index for f in bm.faces]  # what it is made of, kept through the new mesh by nearness
    near = BVHTree.FromBMesh(bm) if any(of) else None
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
    if near:
        made = [of[near.find_nearest(p.center)[2]] for p in hi.polygons]
        hi.polygons.foreach_set("material_index", made)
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
paint = None  # brush.py puts its own here


def join(obs, keep=False):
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
            f.material_index = f.material_index if keep else 0
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("all")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("all", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def bake(set_name, made, spec, size=2048, samples=8, reach=0.12):
    """made: (name, bmesh, triangles, weather[, voxel]). spec: one palette, or a list of them, by material_index."""
    specs = spec if isinstance(spec, list) else [spec]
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
    hi, lo = join(hi, True), join(lo)
    lo.data.shade_smooth()
    kit.unwrap(lo, 0.0025)
    mh, ml = [bpy.data.materials.new("high") for _ in specs], bpy.data.materials.new("low")
    index = [p.material_index for p in hi.data.polygons]
    for m in mh:
        hi.data.materials.append(m)
    hi.data.polygons.foreach_set("material_index", index)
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
        for m, s in zip(mh, specs):
            paint(m, s, what)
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
