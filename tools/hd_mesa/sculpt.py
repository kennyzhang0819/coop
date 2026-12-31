"""Stone carved from distance fields: a form says how far a point lies outside it, marching cubes turn it into a fine mesh, a
light copy of that goes into the game and Cycles bakes the fine one onto it. See docs/art-maps.md, The mesa.
Blender's axes: x right, y away from the camera, z up. A field is negative inside."""
import os
import sys
import time

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage import measure

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hd_map"))
import kit
from kit import Nodes, lin

kit.target("mesa")
QUICK = kit.QUICK
STEP = 0.05 if QUICK else 0.028
_G = np.random.default_rng(7).random((64, 64, 64)).astype(np.float32)


def noise(x, y, z, f, seed=0):
    """Smooth, 0 to 1, about one wave to 1/f metres."""
    s = np.random.default_rng(seed + 1000).random(3) * 64
    q = [np.asarray(a, np.float32) * f + b for a, b in zip((x, y, z), s)]
    q = np.broadcast_arrays(*q)
    fl = [np.floor(a) for a in q]
    c = [a + b * b * (3 - 2 * b) for a, b in zip(fl, (a - b for a, b in zip(q, fl)))]
    return nd.map_coordinates(_G, [a.ravel() for a in c], order=1, mode="grid-wrap").reshape(q[0].shape)


def fbm(x, y, z, f, seed=0, turns=3):
    o, k, n = 0, 0.5, 0
    for i in range(turns):
        o = o + noise(x, y, z, f * 2.03 ** i, seed + i) * k
        n += k
        k *= 0.5
    return o / n


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def box(x, y, z, cx, cy, cz, hx, hy, hz, r=0.05):
    q = [np.abs(x - cx) - hx + r, np.abs(y - cy) - hy + r, np.abs(z - cz) - hz + r]
    out = np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q))
    return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def capsule(x, y, z, a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1)
    r = ra if rb is None else ra + (rb - ra) * t
    return np.sqrt((x - a[0] - d[0] * t) ** 2 + (y - a[1] - d[1] * t) ** 2 + (z - a[2] - d[2] * t) ** 2) - r


def turned(x, y, a, cx=0.0, cy=0.0):
    c, s = np.cos(a), np.sin(a)
    return (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c


def hexes(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def mix(a, b, t):
    t = np.asarray(t)
    return a + (b - a) * (t[..., None] if np.ndim(t) else t)


# --- the beds, the same at one height in every piece, so that neighbours carry on each other's lines ---

TONES = ["#8a5846", "#a67e61", "#73493d", "#b89a79", "#8f644e", "#65474a", "#9d7359", "#7d574a"]


def _beds():
    r = np.random.default_rng(11)
    z, out, i = -14.0, [], 0
    while z < 16:
        hard = i % 2 == 0
        t = r.choice([0.45, 0.6, 0.8, 1.3, 1.9], p=[0.2, 0.25, 0.2, 0.2, 0.15]) * r.uniform(0.9, 1.1) if hard else r.uniform(0.14, 0.45)
        out.append((z, z + t, r.uniform(0.55, 1.0) if hard else r.uniform(0.0, 0.25), hexes(TONES[(i * 3 + r.integers(3)) % len(TONES)]), r.uniform(0.8, 1.7) if hard else 3.0))
        z += t
        i += 1
    return out


BEDS = _beds()
_LOW = np.array([b[0] for b in BEDS])
_PTS = [np.random.default_rng(100 + k).random((900, 2)) * 30 - 15 for k in range(len(BEDS))]


def bed_of(x, y, z):
    w = z + (noise(x, y, z * 0.2, 0.35, 3) - 0.5) * 0.22 + (noise(x, y, z, 1.6, 4) - 0.5) * 0.06
    k = np.clip(np.searchsorted(_LOW, w) - 1, 0, len(BEDS) - 1)
    lo = _LOW[k]
    hi = np.array([b[1] for b in BEDS])[k]
    return k, (w - lo) / (hi - lo), hi - lo, w


def jut(x, y, z, seed=0, amount=1.0):
    """How far a bed stands out: hard ones as split blocks, soft ones worn back between them."""
    k, t, thick, w = bed_of(x, y, z)
    hard = np.array([b[2] for b in BEDS])[k]
    round_ = np.clip(1 - np.abs(2 * t - 1) ** 5, 0, 1) ** 0.5
    o = hard * (0.20 + 0.16 * np.minimum(thick, 1.2)) * round_ - 0.05 * step(0.14, 0.0, np.minimum(t, 1 - t) * thick)
    split = np.zeros_like(o)
    for b in np.unique(k):
        on = k == b
        size = BEDS[b][4]
        p = _PTS[(b + seed) % len(_PTS)] * size
        d, i = cKDTree(p).query(np.stack([x[on] + seed * 1.7, y[on]], -1), k=2, workers=-1)
        luck = np.random.default_rng(b * 31 + seed).random(len(p))
        e = d[:, 1] - d[:, 0]
        split[on] = ((luck[i[:, 0]] - 0.5) * 0.34 - 0.16 * step(0.12, 0.0, e)) * (0.35 + 0.65 * BEDS[b][2])
    o += split
    o += (fbm(x, y, z, 1.1, 20 + seed) - 0.5) * 0.30 + (fbm(x, y, z, 4.0, 30 + seed) - 0.5) * 0.09
    o += np.sin(w * 46) * 0.006 * (1 - hard)
    return o * amount


def bed_colour(p, n, seed=0):
    x, y, z = p.T
    k, t, _, w = bed_of(x, y, z)
    c = np.array([b[3] for b in BEDS])[k]
    fine = np.array([hexes(q) for q in TONES])[(np.floor(w * 9) * 7 % len(TONES)).astype(int)]
    c = mix(c, fine, 0.18)
    c = mix(c, hexes("#5b3a34"), step(0.55, 0.75, fbm(x, y, z * 0.25, 1.3, 50 + seed)) * 0.55 * (np.abs(n[:, 2]) < 0.6))  # streaks run down
    c = mix(c, hexes("#c39a70"), step(0.55, 0.8, fbm(x, y, z, 0.8, 60 + seed)) * 0.35)
    return c


# --- from a field to a mesh ---

def carve(name, field, low, high, colour, tris, cut=(), step_=None):
    """`field(x, y, z)` in the box from low to high. `cut` names sides left open: 'back', 'foot', 'top'."""
    t0 = time.time()
    s = step_ or STEP
    if QUICK and step_:
        s = step_ * 1.7
    n = [int(np.ceil((b - a) / s)) + 1 for a, b in zip(low, high)]
    ax = [np.linspace(a, a + s * (k - 1), k, dtype=np.float32) for a, k in zip(low, n)]
    wide = [np.append(a[::4], a[-1] + s * 4) for a in ax]  # first roughly, then finely where the surface may be
    d = field(*np.meshgrid(*wide, indexing="ij")).astype(np.float32)
    for i in range(3):
        at = np.arange(n[i]) / 4
        k = np.minimum(at.astype(int), d.shape[i] - 2)
        t = (at - k).astype(np.float32).reshape([-1 if j == i else 1 for j in range(3)])
        d = np.take(d, k, i) * (1 - t) + np.take(d, k + 1, i) * t
    near = np.nonzero(np.abs(d) < s * 10 + 0.15)  # wide enough for what is thinner than a rough step
    d[near] = field(*(a[i] for a, i in zip(ax, near)))
    v, f, _, _ = measure.marching_cubes(d, 0.0, spacing=(s, s, s))
    v = v + np.array(low)
    _, part = connected_components(coo_matrix((np.ones(len(f)), (f[:, 0], f[:, 1])), (len(v), len(v))) + coo_matrix((np.ones(len(f)), (f[:, 1], f[:, 2])), (len(v), len(v))), False)
    size = np.bincount(part)
    keep = size[part] >= size.max() * 0.02  # crumbs go
    f = f[keep[f[:, 0]]]
    v, f = v[keep], (np.cumsum(keep) - 1)[f]
    me = bpy.data.meshes.new(name + "_high")
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(len(f) * 3)
    me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3, dtype=np.int32))
    me.update()
    ob = bpy.data.objects.new(name + "_high", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m = len(me.vertices)
    co, no = np.empty(m * 3, np.float32), np.empty(m * 3, np.float32)
    me.vertices.foreach_get("co", co)
    me.vertices.foreach_get("normal", no)
    c = colour(co.reshape(-1, 3), no.reshape(-1, 3))
    c = np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.hstack([c, np.ones((m, 1))]).astype(np.float32).ravel())
    me.shade_smooth()
    lo = bpy.data.objects.new(name, me.copy())
    bpy.context.scene.collection.objects.link(lo)
    b = bmesh.new()
    b.from_mesh(lo.data)
    e = s * 1.6
    gone = []
    for q in b.faces:
        p = q.calc_center_median()
        if ("back" in cut and p.y > high[1] - e) or ("foot" in cut and p.z < low[2] + e) or ("top" in cut and p.z > high[2] - e):
            gone.append(q)
    bmesh.ops.delete(b, geom=gone, context="FACES")
    b.to_mesh(lo.data)
    b.free()
    k = lo.modifiers.new("d", "DECIMATE")
    k.ratio = min(1.0, tris / max(1, len(lo.data.polygons)))
    k.use_collapse_triangulate = True
    lo.data = bpy.data.meshes.new_from_object(lo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    lo.modifiers.clear()
    print(f"  {name} {m} -> {len(lo.data.polygons)}  {time.time() - t0:.0f}s", flush=True)
    return ob, lo


def paint(mat, what, warm):
    """Light and shade a painter would lay on, over the colour of the points."""
    k = Nodes(mat)
    out = k.n("OutputMaterial")
    if what == "normal":
        s = k.n("BsdfDiffuse")
        b = k.n("Bump")
        b.inputs["Strength"].default_value = 0.35
        b.inputs["Distance"].default_value = 0.03
        k.put(k.noise(9.0, 4), b.inputs["Height"])
        k.put(b.outputs[0], s.inputs["Normal"])
        k.put(s.outputs[0], out.inputs[0])
        return
    g = k.n("NewGeometry")
    c = k.n("Attribute", attribute_name="Col").outputs["Color"]
    edge = k.range(g.outputs["Pointiness"], 0.52, 0.60)
    c = k.mix(c, lin(warm), k.math("MULTIPLY", edge, 0.55))
    c = k.mix(c, lin("#3a2320"), k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.485, 0.41), 0.7))
    c = k.mix(c, k.mix(lin("#ffffff"), lin("#000000"), k.range(k.noise(6.0, 4), 0.75, 0.25, 0.0, 0.16)), 1.0, "MULTIPLY")
    z = k.n("SeparateXYZ")
    k.put(g.outputs["Normal"], z.inputs[0])
    shade = k.math("MULTIPLY", k.range(k.ao(0.35), 0.0, 1.0, 0.22, 1.0), k.range(k.ao(1.6), 0.0, 0.9, 0.42, 1.0))
    shade = k.math("MULTIPLY", shade, k.range(z.outputs[2], -0.5, 0.9, 0.70, 1.0))
    m = k.n("CombineColor")
    for i in range(3):
        k.put(k.math("POWER", shade, (1.12, 1.0, 0.84)[i]), m.inputs[i])  # shade is cool
    c = k.mix(c, m.outputs[0], 1.0, "MULTIPLY")
    e = k.n("Emission")
    k.put(c, e.inputs[0])
    k.put(e.outputs[0], out.inputs[0])


def _join(obs):
    bm = bmesh.new()
    l = bm.faces.layers.int.new("piece")
    for i, o in enumerate(obs):
        n = len(bm.faces)
        o.data.transform(kit.Matrix.Translation((kit.SPREAD * i, 0, 0)))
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


def begin():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit.engine(8)


def finish(set_name, made, size=2048, warm="#d9b48a", rough=0.92):
    """Bakes the pairs of `carve` onto one sheet."""
    t0 = time.time()
    names = [m[1].name for m in made]
    hi, lo = _join([m[0] for m in made]), _join([m[1] for m in made])
    lo.data.shade_smooth()
    kit.unwrap(lo, 0.0025)
    mh, ml = bpy.data.materials.new("high"), bpy.data.materials.new("low")
    hi.data.materials.append(mh)
    lo.data.materials.append(ml)
    b = bpy.context.scene.render.bake
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, 0.10, 0.25
    if QUICK:
        size //= 2
    got = {}
    for what in ("colour", "normal"):
        img = kit.image(what, size)
        k = Nodes(ml)
        i = k.n("TexImage")
        i.image = img
        k.t.nodes.active = i
        paint(mh, what, warm)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active = lo
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT", use_clear=True)
        got[what] = kit.pixels(img)
    c, n = kit.srgb(got["colour"][..., :3]), got["normal"]
    one = np.ones(c.shape[:2])
    kit.write(set_name, np.dstack([c, one * 0]))
    kit.write(set_name + "_n", np.dstack([n[..., 0], n[..., 1], one * rough, one * 0]))
    kit.export(set_name, kit.split(lo, names))
    print(f"{set_name}: {sum(len(o.data.polygons) for o in [lo])} triangles, baked in {time.time() - t0:.0f}s", flush=True)
