"""Ore: four heaps of crystals, two cells by one, art3d/hd/ore.glb: python3.13 tools/hd_map/ore.py
No textures; colour is red: a crystal's own number, green: how far up it, blue: the rock it stands in."""
import math
import os
import random

import bpy  # before bmesh, which it brings
import bmesh
from mathutils import Matrix, Vector

import kit


def crystal(b, lay, at, way, tall, r, rnd):
    sides = 6
    up = way.normalized()
    s = up.orthogonal().normalized()
    t = up.cross(s)
    own = rnd.random()
    flat = rnd.uniform(0.6, 0.85)
    spin = rnd.random() * 6
    rs = [rnd.uniform(0.78, 1.1) for _ in range(sides)]
    top = tall * rnd.uniform(0.66, 0.8)
    tip = at + up * tall + (s * rnd.uniform(-0.4, 0.4) + t * rnd.uniform(-0.4, 0.4)) * r

    def ring(h, w, tilt=0.0):
        o = []
        for i in range(sides):
            a = spin + 6.28319 * i / sides
            o.append(b.verts.new(at + up * (h + tilt * math.cos(a - 1) * r) + (s * math.cos(a) + t * math.sin(a) * flat) * r * w * rs[i]))
        return o
    rings = [ring(-0.15, 0.7), ring(tall * 0.25, 0.95), ring(top, 1.0, 0.45)]
    end = b.verts.new(tip)
    k = [0.0, 0.25, 0.75, 1.0]
    fs = []
    for q in range(2):
        for i in range(sides):
            j = (i + 1) % sides
            fs.append((b.faces.new([rings[q][i], rings[q][j], rings[q + 1][j], rings[q + 1][i]]), [k[q], k[q], k[q + 1], k[q + 1]]))
    for i in range(sides):
        fs.append((b.faces.new([rings[2][i], rings[2][(i + 1) % sides], end]), [k[2], k[2], 1.0]))
    for f, ks in fs:
        for l, g in zip(f.loops, ks):
            l[lay] = (own, g, 0, 1)


def heap(seed):
    r = random.Random(seed)
    b = bmesh.new()
    lay = b.loops.layers.float_color.new("Color")
    for i, x in enumerate((-0.55, 0.08, 0.6)):  # three lead, the rest crowd round them
        tall = (0.95, 1.45, 1.1)[(i + seed) % 3] * r.uniform(0.92, 1.12)
        crystal(b, lay, Vector((x, r.uniform(-0.05, 0.12), 0)), Vector((x * 0.42 + r.gauss(0, 0.06), r.gauss(-0.05, 0.1), 1)), tall, 0.155 * tall ** 0.6 * 1.15, r)
    for i in range(13):
        x, y = r.uniform(-0.88, 0.88), r.uniform(-0.36, 0.36)
        tall = r.uniform(0.28, 0.72) * (1.15 - abs(x) * 0.4)
        crystal(b, lay, Vector((x, y, 0)), Vector((x * 0.75 + r.gauss(0, 0.16), y * 1.5 + r.gauss(0, 0.12), 1)), tall, r.uniform(0.07, 0.125), r)
    for i in range(16):
        x, y, s = r.uniform(-0.92, 0.92), r.uniform(-0.42, 0.42), r.uniform(0.13, 0.27)
        vs = [b.verts.new(Vector((x, y, 0.02)) + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.7))).normalized() * s * Vector((1, 1, 0.8)).length / 1.62) for _ in range(9)]
        res = bmesh.ops.convex_hull(b, input=vs)
        g = r.uniform(0.3, 1)
        for f in res["geom"]:
            if isinstance(f, bmesh.types.BMFace):
                for l in f.loops:
                    l[lay] = (g, max(0, min(1, l.vert.co.z / 0.3)), 1, 1)
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new("ore_" + "abcd"[seed])
    b.to_mesh(me)
    me.color_attributes.active_color_index = 0
    me.color_attributes.render_color_index = 0
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
    o.select_set(True)
    print(me.name, len(me.polygons))


bpy.ops.wm.read_factory_settings(use_empty=True)
for i in range(4):
    heap(i)
m = bpy.data.materials.new("ore")
for o in bpy.data.objects:
    o.data.materials.append(m)
bpy.ops.export_scene.gltf(filepath=os.path.join(kit.OUT, "ore.glb"), export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=True)
