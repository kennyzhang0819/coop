"""The kit every 3D model is built with. Read docs/models.md first.

Blender's axes: x is the front, y the left, z up; a unit is a cell. A Part is one shape in one colour ramp,
moved by one bone (or a few). A Model gathers parts, bones and clips and writes one skinned mesh as .glb.
"""
import json
import math
import os
import random

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "art3d", "units")
FPS = 20

# Five tones each, darkest first: hollow, shade, body, lit, edge.
RAMPS = {
    "mech": ["#2b2e39", "#464b59", "#6d7481", "#969da9", "#d3d8db"],
    "mech_dark": ["#23262f", "#383d49", "#545a67", "#747a87", "#a8aeb7"],
    "mech_pale": ["#454a57", "#6f7683", "#979eaa", "#bcc2ca", "#eef1f2"],
    "cloth": ["#2c2932", "#4a464f", "#6f6a74", "#928c95", "#bab4b8"],
    "leather": ["#3a2019", "#643a22", "#935d34", "#bd8549", "#e4b877"],
    "gold": ["#74430f", "#b57a1e", "#e8b133", "#ffd95c", "#fff4b8"],
    "ink": ["#08080c", "#0d0d13", "#14141c", "#1c1c26", "#2a2a36"],
    "parchment": ["#8f7657", "#c4a983", "#ead9b4", "#f8eed2", "#ffffff"],
    "hide_grey": ["#25222f", "#45404f", "#6b6577", "#928c9c", "#bdb8c2"],
    "hide_gold": ["#4a2810", "#81501a", "#c18428", "#e2ab3e", "#f8d673"],
    "hide_brown": ["#2f2222", "#54403c", "#7d645b", "#a1877a", "#c6b0a0"],
    "shell": ["#4a3428", "#806246", "#b8966a", "#dbc094", "#f6e6c2"],
    "bone": ["#6b5148", "#ab8c74", "#dcc7a2", "#f4e7c8", "#ffffff"],
    "rock": ["#2d2b30", "#4c494e", "#737074", "#989598", "#c2bfbf"],
    "mane": ["#3d140e", "#7a2c14", "#b8501c", "#e07c2c", "#ffb460"],
    "bark": ["#3f241c", "#6a4229", "#97663b", "#bf8d55", "#e6bf83"],
    "bark_dark": ["#2c1a15", "#4a2d20", "#6e472c", "#90653f", "#bb8e5c"],
    "bark_pale": ["#3e4234", "#6b705a", "#9da384", "#c4c9a6", "#ebeecb"],
    "leaf": ["#1b5040", "#2b7d4c", "#48ab5c", "#7dd072", "#c6f29c"],
    "leaf_dark": ["#143f38", "#1f6348", "#318a58", "#51b068", "#93d886"],
    "moss": ["#29361c", "#48602c", "#6f8f3e", "#98b854", "#cbe07e"],
    "petal": ["#6d1c4c", "#a93a72", "#e0689c", "#fb9dbd", "#ffd6e2"],
    "white": ["#6f6f74", "#a5a5a9", "#d8d8da", "#f0f0f0", "#ffffff"],  # what the team's colour is laid over
}
# The colour a team's parts have in the file, one per faction; the view replaces it.
TEAM = {"humans": "#c8323a", "beasts": "#d8641e", "plants": "#d8488c"}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c])


LIN = {k: np.array([lin(h) for h in v]) for k, v in RAMPS.items()}


def ramp(name, tones):
    """A ramp of one file's own: five tones in a string, darkest first."""
    RAMPS[name] = tones.split()
    LIN[name] = np.array([lin(h) for h in RAMPS[name]])


def tone(ramp, v):
    """The colour of a ramp at v from 0 to 1."""
    v = min(max(v, 0.0), 1.0) * 4
    i = min(int(v), 3)
    return LIN[ramp][i] * (1 - v + i) + LIN[ramp][i + 1] * (v - i)


class Part:
    def __init__(self, verts, faces, ramp="mech", smooth=35.0):
        self.v = np.array(verts, float).reshape(-1, 3)
        self.f = [tuple(f) for f in faces]
        self.ramp = ramp
        self.smooth = smooth      # degrees between faces that still shade as one surface
        self.edge = [False] * len(self.f)
        self.mat = "body"
        self.bone = "root"        # a name, or a function of a point giving {bone: weight}
        self.lift = 0.0           # added to the tone
        self.paint = None         # f(point, normal) -> ramp, or (ramp, lift)
        self.noise = 0.05
        self.flat_glow = None     # f(point) -> hex pair mix, for glow

    def copy(self):
        p = Part(self.v.copy(), self.f, self.ramp, self.smooth)
        p.__dict__.update({k: (list(x) if k in ("edge", "f") else x) for k, x in self.__dict__.items() if k != "v"})
        return p

    # Where it is
    def move(self, x=0, y=0, z=0):
        self.v += (x, y, z)
        return self

    def scale(self, x, y=None, z=None):
        s = (x, x if y is None else y, x if z is None else z)
        self.v *= s
        if s[0] * s[1] * s[2] < 0:
            self.f = [f[::-1] for f in self.f]
        return self

    def rot(self, axis, deg, at=(0, 0, 0)):
        m = np.array(Matrix.Rotation(math.radians(deg), 3, axis.upper() if isinstance(axis, str) else Vector(axis)))
        self.v = (self.v - at) @ m.T + at
        return self

    def aim(self, d, up=(0, 0, 1)):
        """Turns what was built along +x to point along d."""
        x = Vector(d).normalized()
        y = Vector(up).cross(x)
        y = y.normalized() if y.length > 1e-4 else Vector((0, 1, 0))
        m = np.array([x, y, x.cross(y)])
        self.v = self.v @ m
        return self

    def warp(self, fn):
        self.v = np.array([fn(*p) for p in self.v], float)
        return self

    def mirror(self):
        """A copy on the other side (y to -y)."""
        return self.copy().scale(1, -1, 1)

    # What it is
    def on(self, bone):
        self.bone = bone
        return self

    def set(self, **k):
        self.__dict__.update(k)
        return self

    def team(self):
        self.mat, self.ramp = "team", "white"
        return self

    def glow(self, inner, outer=None, at=None, reach=1.0):
        """Shines by itself: inner's colour at the point `at`, outer's `reach` away from it."""
        self.mat = "glow"
        a, b = lin(inner), lin(outer or inner)
        c = np.array(at if at is not None else (0, 0, 0), float)
        self.flat_glow = lambda p: a + (b - a) * min(1.0, float(np.linalg.norm(np.array(p) - c)) / reach) if outer else a
        return self

    def bevel(self, w=0.02, angle=25.0, seg=1):
        """Cuts the hard edges; the cuts are painted in the ramp's edge tone. This is what makes things look made."""
        bm = to_bm(self)
        bm.faces.ensure_lookup_table()
        old = bm.faces.layers.int.new("old")
        for i, f in enumerate(bm.faces):
            f[old] = 2 if self.edge[i] else 1
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
        r = bmesh.ops.bevel(bm, geom=sharp, offset=w, offset_type="OFFSET", segments=seg, profile=0.5,
                            affect="EDGES", clamp_overlap=True)
        cut = set(r["faces"])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bm.verts.index_update()
        self.v = np.array([v.co[:] for v in bm.verts])
        self.f, self.edge = [], []
        for f in bm.faces:
            self.f.append(tuple(v.index for v in f.verts))
            self.edge.append(f in cut or f[old] == 2)
        bm.free()
        return self

    def rough(self, amount, seed=1, only=None):
        """Pushes points about at random: stone, bark."""
        r = random.Random(seed)
        for i, p in enumerate(self.v):
            if only is None or only(p):
                self.v[i] = p + [r.uniform(-amount, amount) for _ in range(3)]
        return self


def to_bm(p):
    bm = bmesh.new()
    vs = [bm.verts.new(x) for x in p.v]
    for f in p.f:
        bm.faces.new([vs[i] for i in f])
    bm.normal_update()
    return bm


def from_bm(bm, ramp, smooth):
    bm.verts.index_update()
    p = Part([v.co[:] for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], ramp, smooth)
    bm.free()
    return p


# Shapes

def hull(points, ramp="mech", bevel=0.02, both=False, seg=1, smooth=30.0, flat=4):
    """The chiselled block round some points: armour, helms, rocks. both adds the same points at -y."""
    pts = [tuple(p) for p in points]
    if both:
        pts += [(x, -y, z) for x, y, z in pts if abs(y) > 1e-6]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=list({g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(flat), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    p = from_bm(bm, ramp, smooth)
    return p.bevel(bevel, seg=seg) if bevel else p


def box(x, y, z, ramp="mech", bevel=0.02, top=(1, 1), shift=(0, 0), seg=1):
    """A block standing on z=0, its top scaled by `top` and shifted."""
    a, b = x / 2, y / 2
    low = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)]
    hi = [(p[0] * top[0] + shift[0], p[1] * top[1] + shift[1], z) for p in low]
    p = Part(low + hi, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ramp, 30)
    return p.bevel(bevel, seg=seg) if bevel else p


def slab(outline, depth, ramp="mech", bevel=0.02, rim=1.0, plane="xz"):
    """A flat outline with thickness: outline in x and z, depth along y (or x and y, depth up).
    rim < 1 makes the two faces smaller than the middle, so that the plate has a crown."""
    o = np.array(outline, float)
    area = sum(o[i][0] * o[(i + 1) % len(o)][1] - o[(i + 1) % len(o)][0] * o[i][1] for i in range(len(o)))
    if area < 0:
        o = o[::-1]
    n, c = len(o), o.mean(0)
    layers = [(-depth / 2, rim), (depth / 2, rim)] if rim == 1.0 else [(-depth / 2, rim), (0, 1.0), (depth / 2, rim)]
    v = []
    for d, s in layers:
        v += [(*(c + (q - c) * s), d) for q in o]
    f = [tuple(range(n))[::-1], tuple(range(n * (len(layers) - 1), n * len(layers)))]
    for l in range(len(layers) - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append((l * n + i, l * n + j, l * n + n + j, l * n + n + i))
    p = Part(v, f, ramp, 30)
    if plane == "xz":
        p.v = p.v[:, [0, 2, 1]] * (1, -1, 1)
    return p.bevel(bevel) if bevel else p


def tube(path, radii, n=8, ramp="hide_grey", power=2.0, up=(0, 0, 1), smooth=60.0, twist=0.0, ridge=None):
    """Bodies, limbs, horns, trunks: a skin over rings along a path. A radius is a number or (side, up); 0 is a point.
    power over 2 squares the ring off. ridge = (count, depth) flutes it like bark."""
    P = [Vector(p) for p in path]
    v, rings, f = [], [], []
    s = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if s is None:
            s = Vector(up).cross(d)
            if s.length < 1e-3:
                s = Vector((0, 1, 0))
        else:
            s = s - d * s.dot(d)   # carried along, so that a horn does not turn over where it stands upright
        s.normalize()
        u = d.cross(s)
        r = radii[i]
        a, b = (r, r) if not isinstance(r, (tuple, list)) else r
        if a <= 1e-6:
            rings.append([len(v)])
            v.append(p[:])
            continue
        ring = []
        for k in range(n):
            t = 2 * math.pi * k / n + math.radians(twist) * i
            c, q = math.cos(t), math.sin(t)
            c, q = (abs(c) ** (2 / power) * (1 if c > 0 else -1), abs(q) ** (2 / power) * (1 if q > 0 else -1))
            m = 1 + (ridge[1] * math.cos(ridge[0] * t) if ridge else 0)
            ring.append(len(v))
            v.append((p + s * c * a * m + u * q * b * m)[:])
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(n):
            j = (k + 1) % n
            if len(a) == 1:
                f.append((a[0], b[j], b[k]))
            elif len(b) == 1:
                f.append((a[k], a[j], b[0]))
            else:
                f.append((a[k], a[j], b[j], b[k]))
    if len(rings[0]) > 1:
        f.append(tuple(rings[0][::-1]))
    if len(rings[-1]) > 1:
        f.append(tuple(rings[-1]))
    return Part(v, f, ramp, smooth)


def lathe(profile, n=12, ramp="mech", smooth=35.0, axis="x", turn=0.0, hoop=False):
    """Turned things along +x (or y, z): profile is a list of (along, radius) and may go back into itself.
    A hoop closes the profile on itself, with a hole in the middle, in place of two flat ends."""
    v, f, rings = [], [], []
    for a, r in profile:
        if r <= 1e-6:
            rings.append([len(v)])
            v.append((a, 0, 0))
            continue
        rings.append(list(range(len(v), len(v) + n)))
        for k in range(n):
            t = 2 * math.pi * (k + turn) / n
            v.append((a, math.cos(t) * r, math.sin(t) * r))
    for a, b in zip(rings, rings[1:] + rings[:1] if hoop else rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            if len(a) == 1:
                f.append((a[0], b[k], b[j])[::-1])
            elif len(b) == 1:
                f.append((a[k], a[j], b[0]))
            else:
                f.append((a[k], a[j], b[j], b[k]))
    if len(rings[0]) > 1 and not hoop:
        f.append(tuple(rings[0][::-1]))
    if len(rings[-1]) > 1 and not hoop:
        f.append(tuple(rings[-1]))
    p = Part(v, f, ramp, smooth)
    if axis == "z":
        p.v = p.v[:, [1, 2, 0]]
    elif axis == "y":
        p.v = p.v[:, [2, 0, 1]]
    return p


def leaf(length, width, ramp="leaf", thick=0.02, bend=0.0, fold=0.25, n=4, tip=1.0):
    """A leaf or petal along +x with its rib down the middle; bend droops the tip (degrees), fold raises the sides."""
    top, bot, v = [], [], []
    for i in range(n + 1):
        t = i / n
        w = width / 2 * math.sin(math.pi * min(1, (t * 0.92 + 0.08)) ** tip) if i < n else 0
        a = math.radians(bend) * t
        x = length * (math.sin(a) / math.radians(bend) if abs(bend) > 1e-3 else t)
        z = -length * ((1 - math.cos(a)) / math.radians(bend) if abs(bend) > 1e-3 else 0)
        row = [(x, 0, z)] if w < 1e-6 else [(x, -w, z + w * fold), (x, 0, z), (x, w, z + w * fold)]
        top.append([len(v) + k for k in range(len(row))])
        v += row
        bot.append([len(v)] if len(row) > 1 else top[-1])
        if len(row) > 1:
            v.append((x, 0, z - thick))
    f = []
    for i in range(n):
        a, b = top[i], top[i + 1]
        if len(b) == 1:
            f += [(a[0], b[0], a[1]), (a[1], b[0], a[2]), (a[0], bot[i][0], b[0]), (a[2], b[0], bot[i][0])]
        else:
            f += [(a[0], b[0], b[1], a[1]), (a[1], b[1], b[2], a[2]),
                  (a[0], bot[i][0], bot[i + 1][0], b[0]), (a[2], b[2], bot[i + 1][0], bot[i][0])]
    a = top[0]
    f += [(a[0], a[1], bot[0][0]), (a[1], a[2], bot[0][0])]
    return Part(v, f, ramp, 20).set(noise=0.08)


def fuse(parts, voxel=0.04, faces=900, relax=4, ramp=None, smooth=70.0):
    """Melts parts into one skin, as clay: the way to a beast's body. Each point keeps the bone of the part it came
    from, blended where they meet."""
    bm = bmesh.new()
    for p in parts:
        vs = [bm.verts.new(x) for x in p.v]
        for f in p.f:
            bm.faces.new([vs[i] for i in f])
    me = bpy.data.meshes.new("fuse")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("fuse", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    m = ob.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = 0.5, relax
    dg = bpy.context.evaluated_depsgraph_get()
    n = sum(len(f.vertices) - 2 for f in ob.evaluated_get(dg).to_mesh().polygons)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, faces / max(n, 1))
    m.use_symmetry, m.symmetry_axis = True, "Y"
    dg.update()
    got = ob.evaluated_get(dg).to_mesh()
    out = Part([v.co[:] for v in got.vertices], [tuple(f.vertices) for f in got.polygons], ramp or parts[0].ramp, smooth)
    bpy.data.objects.remove(ob)
    trees = [(BVHTree.FromPolygons([tuple(x) for x in p.v], p.f), p) for p in parts]

    def weights(q):
        d = sorted(((t.find_nearest(Vector(q))[3] or 0.0, i) for i, (t, _) in enumerate(trees)))
        w = {}
        for dist, i in d[:3]:
            k = 1 / (dist + voxel * 0.5) ** 2
            for b, x in bones_of(trees[i][1], q).items():
                w[b] = w.get(b, 0) + k * x
        s = sum(w.values())
        return {b: x / s for b, x in w.items() if x / s > 0.06}
    out.bone = weights
    return out


def bones_of(part, q):
    return {part.bone: 1.0} if isinstance(part.bone, str) else part.bone(q)


def both(*parts):
    """The parts and their mirror images; a bone ending in .L becomes .R."""
    out = []
    for p in parts:
        q = p.mirror()
        if isinstance(p.bone, str):
            q.bone = p.bone[:-2] + ".R" if p.bone.endswith(".L") else p.bone
        out += [p, q]
    return out


def rock(at, size, seed=1, ramp="rock", bevel=0.05, n=16):
    """A boulder: the block round random points on an egg."""
    r = random.Random(seed)
    pts = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.399963 + r.uniform(-0.4, 0.4)
        q = math.sqrt(1 - z * z)
        k = r.uniform(0.86, 1.08)
        pts.append((at[0] + size[0] * q * math.cos(a) * k, at[1] + size[1] * q * math.sin(a) * k, at[2] + size[2] * z * k))
    return hull(pts, ramp, bevel, flat=16)


def tuft(at, d, length, width, ramp, bend=25, up=(0, 0, 1), thick=0.03, tip=0.6):
    """A lock of fur or a petal from a place in a direction."""
    return leaf(length, width, ramp, thick, bend, 0.18, 3, tip).aim(d, up).move(*at)


def dome(at, radii, count, size, ramps, low=-0.15, droop=30, seed=3, tip=0.8, spread=0.55, team=0):
    """A crown of leaves or petals laid over an egg like tiles, lowest first. Every team-th one is the team's."""
    r = random.Random(seed)
    out = []
    for i in range(count):
        z = low + (1 - low) * (i + 0.5) / count
        a = i * 2.399963 + r.uniform(-0.15, 0.15)
        q = math.sqrt(max(0.0, 1 - z * z))
        n = Vector((q * math.cos(a) / radii[0], q * math.sin(a) / radii[1], z / radii[2])).normalized()
        down = Vector((math.cos(a), math.sin(a), -1.1 * q))
        d = (down - n * down.dot(n)).normalized() * spread + n * 0.45
        p = [at[k] + radii[k] * 0.86 * v for k, v in enumerate((q * math.cos(a), q * math.sin(a), z))]
        s = size * r.uniform(0.85, 1.15)
        l = tuft(p, d, s, s * 0.72, ramps[i % len(ramps)], droop, n, size * 0.07, tip)
        out.append(l.set(lift=0.12 * (z - 0.4)))
        if team and i % team == 0:
            out[-1].team()
    core = lathe([(-0.75, 0), (-0.6, 0.6), (0, 0.86), (0.5, 0.72), (0.86, 0)], 10, ramps[0], axis="z").scale(*radii).move(*at)
    return [core.set(lift=-0.3)] + out


# Movement

def wave(t, turns=1, phase=0.0):
    return math.sin(2 * math.pi * (t * turns + phase))


def curve(t, *keys):
    """A value through (time, value) keys, eased between them."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            s = (t - a) / max(b - a, 1e-6)
            s = s * s * (3 - 2 * s)
            return x + (y - x) * s
    return keys[-1][1]


def step(t, phase=0.0, stride=25.0, lift=30.0, stand=0.5):
    """A leg in a walk: (swing in degrees, forward is negative; bend of the knee). On the ground it goes back evenly."""
    t = (t + phase) % 1.0
    if t < stand:
        return -stride + 2 * stride * t / stand, 0.0
    s = (t - stand) / (1 - stand)
    return stride - 2 * stride * (s * s * (3 - 2 * s)), lift * math.sin(math.pi * s)


def mix(*poses):
    """Poses added up."""
    d = {}
    for p in poses:
        for b, x in p.items():
            x = {"r": x} if isinstance(x, tuple) else x
            o = d.setdefault(b, {"r": (0, 0, 0), "p": (0, 0, 0)})
            for c in ("r", "p"):
                o[c] = tuple(i + j for i, j in zip(o[c], x.get(c, (0, 0, 0))))
            if "s" in x:
                o["s"] = x["s"]
    return d


class Model:
    def __init__(self, name, faction, ground=True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.faction, self.ground = name, faction, ground
        self.parts, self.clips = [], []
        self.bones = {"root": ((0, 0, 0), None)}
        self.info = {}
        self.size = 1.0           # everything grows by this when it is built: bones, parts and moves

    def bone(self, name, at, parent="root"):
        self.bones[name] = (tuple(at), parent)
        if name.endswith(".L"):
            r = name[:-2] + ".R"
            pr = parent[:-2] + ".R" if parent.endswith(".L") else parent
            self.bones[r] = ((at[0], -at[1], at[2]), pr)

    def add(self, *parts, bone=None):
        for p in parts:
            if isinstance(p, (list, tuple)):
                self.add(*p, bone=bone)
                continue
            if bone:
                p.bone = bone
            self.parts.append(p)
        return parts[0] if len(parts) == 1 else parts

    def clip(self, name, seconds, fn, loop=False, **info):
        """fn(t) for t from 0 to 1 gives {bone: (rx, ry, rz)} in degrees, or a dict with r, p (move) and s (scale)."""
        self.clips.append((name, seconds, fn, loop, info))

    # Out

    def _mesh(self):
        V, F, normals, colors, mats, wts = [], [], [], [], [], []
        base, tri = 0, 0
        polys = []
        for p in self.parts:
            polys += [tuple(i + base for i in f) for f in p.f]
            V += [tuple(x) for x in p.v]
            base += len(p.v)
        floor = len(V)
        gv, gf = V, polys
        if any(getattr(p, "ghost", False) for p in self.parts):   # heaps of earth that are hidden most of the time throw no shade
            gf, b = [], 0
            for p in self.parts:
                gf += [] if getattr(p, "ghost", False) else [tuple(i + b for i in f) for f in p.f]
                b += len(p.v)
            polys = gf
        if self.ground:
            gv = V + [(-9, -9, -0.002), (9, -9, -0.002), (9, 9, -0.002), (-9, 9, -0.002)]
            gf = polys + [(floor, floor + 1, floor + 2, floor + 3)]
        tree = BVHTree.FromPolygons(gv, gf)
        size = float(max(np.ptp(np.array(V), axis=0)))
        rays = hemisphere(28)
        rnd = random.Random(7)
        names = ["body", "team", "glow"]
        base = 0
        top = max(x[2] for x in V)
        for p in self.parts:
            fn, area = [], []
            for f in p.f:
                n = Vector((0, 0, 0))
                a = p.v[list(f)]
                for i in range(1, len(f) - 1):
                    n += Vector(a[i] - a[0]).cross(Vector(a[i + 1] - a[0]))
                area.append(n.length)
                fn.append(n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)))
            at = {}
            for i, f in enumerate(p.f):
                for v in f:
                    at.setdefault(v, []).append(i)
            lim = math.cos(math.radians(p.smooth))
            cache = {}
            for v in p.v:
                wts.append(None)
            for i, x in enumerate(p.v):
                wts[base + i] = bones_of(p, x)
            for i, f in enumerate(p.f):
                F.append(tuple(v + base for v in f))
                mats.append(names.index(p.mat))
                jitter = rnd.uniform(-1, 1) * p.noise
                mid = p.v[list(f)].mean(0)
                for v in f:
                    n = Vector((0, 0, 0))
                    for j in at[v]:
                        if fn[j].dot(fn[i]) >= lim:
                            n += fn[j] * area[j] * (0.15 if p.edge[j] else 1.0)
                    n = n.normalized() if n.length > 1e-12 else fn[i]
                    normals.append(n)
                    q = p.v[v]
                    if p.mat == "glow":
                        colors.append(p.flat_glow(q))
                        continue
                    o = Vector(q * 0.9 + mid * 0.1) + fn[i] * size * 0.004
                    key = (v, tuple(round(x, 2) for x in fn[i]))
                    if key not in cache:
                        cache[key] = occlusion(tree, o, n if n.dot(fn[i]) > 0.5 else fn[i], rays, size * 0.35)
                    ao = cache[key]
                    ramp, lift = p.ramp, p.lift
                    if p.paint:
                        got = p.paint(q, n)
                        ramp, lift = got if isinstance(got, tuple) else (got, lift)
                    # Light from above is painted in: undersides fall into the shade tones by themselves.
                    t = 0.39 + 0.19 * n.z + 0.10 * (q[2] / top - 0.5) + lift + jitter
                    if p.edge[i]:
                        t += 0.27 if p.ramp != "rock" else 0.12
                    t *= 0.45 + 0.55 * ao
                    colors.append(tone(ramp, t) * (0.72 + 0.28 * ao))
            base += len(p.v)
        self.tris = sum(len(f) - 2 for f in F)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(V, [], F)
        for n in names:
            me.materials.append(material(n, self.faction))
        me.polygons.foreach_set("material_index", mats)
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        a = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        # Godot's Compatibility renderer shades in sRGB and takes these as they are, whatever glTF says.
        c = np.clip(np.array(colors), 0, 1)
        c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
        a.data.foreach_set("color", np.hstack([c, np.ones((len(c), 1))]).ravel())
        me.color_attributes.active_color = a
        me.normals_split_custom_set([n[:] for n in normals])
        self.box = (np.array(V).min(0), np.array(V).max(0))
        return me, wts

    def _grow(self):
        k = self.size
        if k == 1.0:
            return
        for p in self.parts:
            p.v = p.v * k
            for f in ("bone", "paint", "flat_glow"):
                old = getattr(p, f)
                if callable(old):
                    setattr(p, f, (lambda g: lambda q, *n: g(np.array(q) / k, *n))(old))
        self.bones = {n: (tuple(x * k for x in at), up) for n, (at, up) in self.bones.items()}
        if "stride" in self.info:
            self.info["stride"] = round(self.info["stride"] * k, 3)

    def build(self):
        self._grow()
        sc = bpy.context.scene
        sc.render.fps = FPS
        me, wts = self._mesh()
        ob = bpy.data.objects.new(self.name, me)
        sc.collection.objects.link(ob)
        ad = bpy.data.armatures.new("rig")
        arm = bpy.data.objects.new("rig", ad)
        sc.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        for n, (at, _) in self.bones.items():
            b = ad.edit_bones.new(n)
            b.head, b.tail, b.roll = at, (at[0], at[1] + 0.1, at[2]), 0   # so that a bone's axes are the model's
        for n, (_, up) in self.bones.items():
            if up:
                ad.edit_bones[n].parent = ad.edit_bones[up]
        bpy.ops.object.mode_set(mode="OBJECT")
        groups = {n: ob.vertex_groups.new(name=n) for n in self.bones}
        for i, w in enumerate(wts):
            for b, x in w.items():
                groups[b].add([i], x, "REPLACE")
        ob.parent = arm
        ob.modifiers.new("rig", "ARMATURE").object = arm
        arm.animation_data_create()
        for b in arm.pose.bones:
            b.rotation_mode = "QUATERNION"
        for name, seconds, fn, loop, info in self.clips:
            act = bpy.data.actions.new(name)
            act.use_fake_user = True
            arm.animation_data.action = act
            n = max(2, round(seconds * FPS))
            last = {}
            for k in range(n + 1):
                pose = fn(k / n)
                for bad in set(pose) - set(self.bones):
                    raise KeyError(f"{self.name} {name}: no bone {bad}")
                for b in arm.pose.bones:
                    x = pose.get(b.name, {})
                    x = {"r": x} if isinstance(x, tuple) else x
                    b.rotation_quaternion = Euler([math.radians(a) for a in x.get("r", (0, 0, 0))]).to_quaternion()
                    if b.name in last and last[b.name].dot(b.rotation_quaternion) < 0:
                        b.rotation_quaternion.negate()
                    last[b.name] = b.rotation_quaternion.copy()
                    b.location = [i * self.size for i in x.get("p", (0, 0, 0))]
                    s = x.get("s", 1.0)
                    b.scale = s if isinstance(s, tuple) else (s, s, s)
                    for ch in ("rotation_quaternion", "location", "scale"):
                        b.keyframe_insert(ch, frame=k)
        arm.animation_data.action = None
        for b in arm.pose.bones:
            b.rotation_quaternion, b.location, b.scale = (1, 0, 0, 0), (0, 0, 0), (1, 1, 1)
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, self.name + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_animations=True,
                                  export_animation_mode="ACTIONS", export_force_sampling=True, export_tangents=False,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_texcoords=False,
                                  export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=False,
                                  export_def_bones=False, export_skins=True, export_morph=False)
        lo, hi = self.box
        print(f"{self.name}: {self.tris} triangles, {len(self.bones)} bones, x {lo[0]:.2f}..{hi[0]:.2f}, "
              f"y {lo[1]:.2f}..{hi[1]:.2f}, z {lo[2]:.2f}..{hi[2]:.2f}, {os.path.getsize(path) // 1024} KB")
        self._index()

    def _index(self):
        """What the view may want to know and cannot read off the file."""
        path = os.path.join(OUT, "index.json")
        d = json.load(open(path)) if os.path.exists(path) else {}
        lo, hi = self.box
        d[self.name] = {"faction": self.faction, "height": round(float(hi[2]), 2), "wide": round(float(max(hi[0] - lo[0], hi[1] - lo[1])), 2), "tris": self.tris, **self.info,
                        "clips": {n: {"seconds": round(max(2, round(s * FPS)) / FPS, 2), "loop": l, **i} for n, s, _, l, i in self.clips}}
        json.dump(dict(sorted(d.items())), open(path, "w"), indent=1)


def hemisphere(n):
    out = []
    for i in range(n):
        z = math.sqrt(1 - (i + 0.5) / n)
        a = i * 2.399963
        r = math.sqrt(1 - z * z)
        out.append((r * math.cos(a), r * math.sin(a), z))
    return out


def occlusion(tree, o, n, rays, reach):
    t = n.orthogonal().normalized()
    b = n.cross(t)
    s = 0.0
    for x, y, z in rays:
        hit = tree.ray_cast(o, t * x + b * y + n * z, reach)
        s += 1.0 if hit[0] is None else (hit[3] / reach) ** 0.7
    return s / len(rays)


SURFACE = {"humans": (0.5, 0.15), "beasts": (0.85, 0.0), "plants": (0.75, 0.0)}  # roughness, metal


def material(name, faction):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    col = nt.nodes.new("ShaderNodeVertexColor")
    col.layer_name = "Color"
    if name == "glow":
        # A background shader is what the exporter writes as KHR_materials_unlit.
        bg = nt.nodes.new("ShaderNodeBackground")
        nt.links.new(col.outputs[0], bg.inputs[0])
        nt.links.new(bg.outputs[0], out.inputs[0])
        return m
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    rough, metal = SURFACE[faction]
    b.inputs["Roughness"].default_value = rough if name == "body" else 0.8
    b.inputs["Metallic"].default_value = metal if name == "body" else 0.0
    if name == "team":
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(col.outputs[0], mix.inputs[6])
        mix.inputs[7].default_value = (*lin(TEAM[faction]), 1)
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(col.outputs[0], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m
