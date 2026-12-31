"""What the pieces of the land are modelled and baked with. See docs/art-maps.md.

A Piece is parts in a few of the MATERIALS below. `bake` lays all pieces of a set on one sheet, lets Cycles paint it (soft
shadow, worn edges, rust, dirt, all from the shape) and writes art3d/hd/<set>.glb, <set>.webp (colour, glow in alpha)
and <set>_n.webp (normal x and y, roughness, metal). Blender's axes: x right, y away from the camera, z up.
"""
import math
import os
import random
import time

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "art3d", "hd", "smooth" if os.environ.get("SMOOTH") == "1" else "")
SMOOTH = os.environ.get("SMOOTH") == "1"  # the look that goes with tools/models: one tone a surface and a light edge
QUICK = os.environ.get("QUICK") == "1"  # a quarter of the size and samples


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


# colour, its other tone, metal, roughness, colour of a worn edge, how worn, how rusty, how dirty, glow
MATERIALS = {
    "iron": ("#4a5160", "#343a47", 0.7, 0.55, "#a9b2bd", 0.9, 0.35, 0.8, 0),
    "dark": ("#2c303a", "#20232b", 0.6, 0.6, "#747d8a", 0.7, 0.2, 0.7, 0),
    "steel": ("#7d8590", "#5f6773", 0.85, 0.42, "#cfd6db", 0.8, 0.2, 0.7, 0),
    "polish": ("#b9c0c8", "#98a0aa", 0.9, 0.3, "#f2f6f8", 0.8, 0.05, 0.4, 0),
    "rock": ("#5a5560", "#46424d", 0.0, 0.9, "#a59d9e", 0.6, 0.1, 0.9, 0),
    "leaf": ("#6a6748", "#4f4d38", 0.0, 0.9, "#8f8b64", 0.4, 0.0, 0.8, 0),
    "oxide": ("#7a3b2a", "#592a22", 0.35, 0.65, "#b9a08c", 0.8, 0.45, 0.8, 0),
    "blue": ("#365468", "#294152", 0.35, 0.6, "#a5b4ba", 0.8, 0.45, 0.8, 0),
    "ochre": ("#a8772c", "#7f5620", 0.3, 0.6, "#cfc3a6", 0.9, 0.5, 0.8, 0),
    "bone": ("#a59880", "#83765f", 0.1, 0.75, "#d8cfb9", 0.6, 0.35, 0.9, 0),
    "brass": ("#9a6f35", "#6f4a24", 0.9, 0.4, "#f0cf8a", 0.9, 0.1, 0.8, 0),
    "stone": ("#62606c", "#494853", 0.0, 0.88, "#a49c9b", 0.7, 0.12, 0.9, 0),
    "rust": ("#7a4a2f", "#4f2f24", 0.3, 0.85, "#b98a5e", 0.6, 0.8, 0.8, 0),
    "wood": ("#5d4535", "#3c2d25", 0.0, 0.85, "#927258", 0.6, 0.0, 0.8, 0),
    "rubber": ("#1f1f23", "#17171a", 0.0, 0.7, "#4a4a50", 0.4, 0.0, 0.6, 0),
    "hollow": ("#0c0c10", "#08080a", 0.0, 0.95, "#0c0c10", 0.0, 0.0, 0.0, 0),
    "amber": ("#ffb14e", "#ff9430", 0.0, 0.4, "#ffe2a6", 0.5, 0.0, 0.0, 1),
    "ember": ("#ff6a22", "#e0441a", 0.0, 0.5, "#ffb050", 0.6, 0.0, 0.0, 1),
    "teal": ("#5fe6d6", "#39bdb8", 0.0, 0.4, "#c8fff4", 0.5, 0.0, 0.0, 1),
}
NAMES = list(MATERIALS)
# in the smooth look: the ramps of tools/models/kit.py, body and edge
CLEAN = {
    "iron": ("#5c6270", "#9aa2ae"), "dark": ("#3b404d", "#6d7481"), "steel": ("#6f7683", "#a4abb4"), "polish": ("#8a919b", "#bcc2c8"),
    "oxide": ("#8c4a36", "#c07a58"), "blue": ("#476a80", "#7fa0b0"), "ochre": ("#b5853a", "#e0b868"), "bone": ("#a89c86", "#d3c8b0"),
    "brass": ("#a87c3c", "#dcb468"), "stone": ("#5e5c69", "#8b8894"), "rust": ("#855641", "#b3805f"), "wood": ("#5f483c", "#87695a"),
    "rubber": ("#34343c", "#5a5a64"), "rock": ("#5f5b68", "#8d8892"), "leaf": ("#6f7050", "#9a9a70"),
}


def target(name):
    """From now on everything is written to art3d/hd/<name>/: a tileset of its own."""
    global OUT
    OUT = os.path.join(ROOT, "art3d", "hd", name)
    os.makedirs(OUT, exist_ok=True)


def material(name, spec):
    """One more material: (colour, other tone, metal, roughness, worn edge, how worn, how rusty, how dirty, glow)."""
    MATERIALS[name] = spec
    if name not in NAMES:
        NAMES.append(name)


SEAMS = 0.0  # metres of a sheet of metal: above 0 large surfaces are made of sheets, each a tone of its own
WEAR = False  # rust runs from under what juts out; soot by what glows, polish and oil where a Piece says so
STAIN = ["#6b3a22", "#94582f"]  # what the seventh number of a material lays on: rust here, moss or lichen elsewhere


class Piece:
    """Parts in one mesh. `at` moves, `turn` (degrees about x, y, z) turns what is added."""

    def __init__(self, name, seed=1):
        self.name = name
        self.bm = bmesh.new()
        self.r = random.Random(seed * 77 + len(name))
        self.feet = []  # (x, y, x, y, z, half its width): trodden or driven bright
        self.oil = []  # (x, y, z, reach)

    def _take(self, b, mat, at, turn, bevel, seg=1):
        if bevel > 0:
            es = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.6]
            bmesh.ops.bevel(b, geom=es, offset=bevel, segments=seg, affect="EDGES", profile=0.5, clamp_overlap=True)
        m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(turn[2]), 4, "Z") @ Matrix.Rotation(math.radians(turn[1]), 4, "Y") @ Matrix.Rotation(math.radians(turn[0]), 4, "X")
        b.transform(m)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        for f in b.faces:
            f.material_index = NAMES.index(mat)
        me = bpy.data.meshes.new("t")
        b.to_mesh(me)
        b.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        return self

    def box(self, size, at, mat="iron", turn=(0, 0, 0), bevel=0.02, slim=(1, 1)):
        """Stands on `at`; `slim` narrows its top."""
        b = bmesh.new()
        sx, sy, sz = size
        vs = [b.verts.new((x * sx / 2 * (slim[0] if z else 1), y * sy / 2 * (slim[1] if z else 1), z * sz)) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            b.faces.new([vs[i] for i in q])
        return self._take(b, mat, at, turn, min(bevel, min(size) * 0.3))

    def lathe(self, profile, at, mat="iron", sides=14, turn=(0, 0, 0), spin=0.0, scale=(1, 1), caps=True):
        """Rings of (radius, height)."""
        b = bmesh.new()
        rings = []
        for r, z in profile:
            rings.append([b.verts.new((math.cos(6.28319 * i / sides + spin) * r * scale[0], math.sin(6.28319 * i / sides + spin) * r * scale[1], z)) for i in range(sides)] if r > 0.001 else [b.verts.new((0, 0, z))])
        for p, q in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                f = [p[i % len(p)], p[j % len(p)], q[j % len(q)], q[i % len(q)]]
                f = list(dict.fromkeys(f))
                if len(f) > 2:
                    b.faces.new(f)
        for ring in (rings[0], rings[-1]) if caps else ():
            if len(ring) > 1:
                b.faces.new(ring)
        return self._take(b, mat, at, turn, 0)

    def rod(self, a, b, r, mat="iron", sides=8, r2=None):
        a, b = Vector(a), Vector(b)
        d = b - a
        m = d.to_track_quat("Z", "Y").to_euler()
        return self.lathe([(r, 0), (r if r2 is None else r2, d.length)], a, mat, sides, [math.degrees(x) for x in m])

    def beam(self, a, b, w, mat="iron", h=None, bevel=0.0):
        a, b = Vector(a), Vector(b)
        d = b - a
        m = d.to_track_quat("Z", "Y").to_euler()
        return self.box((w, h or w, d.length), a, mat, [math.degrees(x) for x in m], bevel)

    def pipe(self, path, r, mat="steel", sides=10, flange=True):
        """Through the points, its corners rounded."""
        pts = [Vector(p) for p in path]
        way = [pts[0]]
        for i in range(1, len(pts) - 1):
            u, v = (pts[i - 1] - pts[i]), (pts[i + 1] - pts[i])
            k = min(r * 2.2, u.length * 0.45, v.length * 0.45)
            s, e = pts[i] + u.normalized() * k, pts[i] + v.normalized() * k
            way += [s.lerp(pts[i], t).lerp(pts[i].lerp(e, t), t) for t in (0, 0.33, 0.67, 1)]
        way.append(pts[-1])
        b = bmesh.new()
        up = None
        last = None
        for i, p in enumerate(way):
            t = (way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]).normalized()
            if up is None:
                up = t.orthogonal().normalized()
            up = (up - t * up.dot(t)).normalized()
            s = t.cross(up)
            ring = [b.verts.new(p + (up * math.cos(6.28319 * j / sides) + s * math.sin(6.28319 * j / sides)) * r) for j in range(sides)]
            if last:
                for j in range(sides):
                    b.faces.new([last[j], last[(j + 1) % sides], ring[(j + 1) % sides], ring[j]])
            else:
                b.faces.new(ring)
            last = ring
        b.faces.new(last)
        self._take(b, mat, (0, 0, 0), (0, 0, 0), 0)
        if flange:
            for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
                d = (q - p).normalized()
                self.rod(p + d * 0.02, p + d * (0.02 + r * 0.45), r * 1.35, mat, sides)
        return self

    def prism(self, outline, depth, at=(0, 0, 0), mat="iron", turn=(0, 0, 0), bevel=0.0, holes=None):
        """An outline in x and z, `depth` thick towards the camera (-y). `holes` is one outline to leave open."""
        b = bmesh.new()

        def ring(o, y):
            return [b.verts.new((x, y, z)) for x, z in o]
        f, k = ring(outline, -depth), ring(outline, 0)
        n = len(outline)
        for i in range(n):
            j = (i + 1) % n
            b.faces.new([f[i], f[j], k[j], k[i]])
        if holes:
            hf, hk = ring(holes, -depth), ring(holes, 0)
            assert len(holes) == n
            for i in range(n):
                j = (i + 1) % n
                b.faces.new([hf[j], hf[i], hk[i], hk[j]])
                b.faces.new([f[j], f[i], hf[i], hf[j]])
                b.faces.new([k[i], k[j], hk[j], hk[i]])
        else:
            b.faces.new(f[::-1])
            b.faces.new(k)
        return self._take(b, mat, at, turn, bevel)

    def rivets(self, pts, r=0.028, mat="steel", way=(0, -1, 0)):
        t = Vector(way).to_track_quat("Z", "Y").to_euler()
        for p in pts:
            self.lathe([(r, -0.005), (r * 0.8, r * 0.5), (0, r * 0.7)], p, mat, 6, [math.degrees(x) for x in t])
        return self

    def add(self, other, at=(0, 0, 0), turn=0.0, scale=1.0):
        b = other.bm.copy()
        b.transform(Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(scale, 4))
        me = bpy.data.meshes.new("t")
        b.to_mesh(me)
        b.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        return self


def lancet(w, h, k=6):
    """A pointed arch, w wide and h high, from the bottom left round to the bottom right."""
    spring = h - w * 0.95
    r = w * 1.05
    left = []
    for i in range(k + 1):
        t = i / k
        a = math.acos((r - w / 2) / r) * t
        left.append((w / 2 - r + r * math.cos(a), spring + r * math.sin(a)))
    s = (h - spring) / (left[-1][1] - spring)
    right = [(x, spring + (z - spring) * s) for x, z in left]
    return [(-w / 2, 0)] + [(-x, z) for x, z in right] + [(x, z) for x, z in right[::-1][1:]] + [(w / 2, 0)]


# --- painting ---

class Nodes:
    def __init__(self, mat):
        mat.use_nodes = True
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.l = self.t.links

    def n(self, kind, **k):
        n = self.t.nodes.new("ShaderNode" + kind)
        for a, v in k.items():
            setattr(n, a, v)
        return n

    def put(self, v, to):
        if isinstance(v, bpy.types.NodeSocket):
            self.l.new(v, to)
        else:
            to.default_value = v

    def math(self, op, a, b=0.0, c=0.0):
        m = self.n("Math", operation=op, use_clamp=op not in ("SUBTRACT", "DIVIDE", "POWER"))
        for v, i in zip((a, b, c), m.inputs):
            self.put(v, i)
        return m.outputs[0]

    def range(self, v, a, b, c=0.0, d=1.0):
        m = self.n("MapRange", interpolation_type="SMOOTHSTEP")
        for x, i in zip((v, a, b, c, d), m.inputs):
            self.put(x, i)
        return m.outputs[0]

    def mix(self, a, b, t, blend="MIX"):
        m = self.n("Mix", data_type="RGBA", blend_type=blend)
        self.put(t, m.inputs[0])
        self.put(a, m.inputs[6])
        self.put(b, m.inputs[7])
        return m.outputs[2]

    def noise(self, scale, detail=4.0, stretch=None):
        p = self.n("NewGeometry").outputs["Position"]
        if stretch:
            v = self.n("VectorMath", operation="MULTIPLY")
            self.put(p, v.inputs[0])
            v.inputs[1].default_value = stretch
            p = v.outputs[0]
        m = self.n("TexNoise")
        self.put(p, m.inputs["Vector"])
        m.inputs["Scale"].default_value = scale
        m.inputs["Detail"].default_value = detail
        return m.outputs["Fac"]

    def under(self, dist):
        """1 right under what juts out of a wall, 0 on the open wall and on what lies flat."""
        g = self.n("NewGeometry")
        lean = self.n("VectorMath", operation="ADD")
        self.put(g.outputs["Normal"], lean.inputs[0])
        lean.inputs[1].default_value = (0, 0, 1.4)
        way = self.n("VectorMath", operation="NORMALIZE")
        self.put(lean.outputs[0], way.inputs[0])
        a = self.n("AmbientOcclusion", samples=8)
        a.inputs["Distance"].default_value = dist
        self.put(way.outputs[0], a.inputs["Normal"])
        z = self.n("SeparateXYZ")
        self.put(g.outputs["Normal"], z.inputs[0])
        return self.math("MULTIPLY", self.range(a.outputs["AO"], 0.62, 0.3), self.range(self.math("ABSOLUTE", z.outputs[2]), 0.6, 0.3))

    def ao(self, dist, samples=8):
        a = self.n("AmbientOcclusion", samples=samples)
        a.inputs["Distance"].default_value = dist
        return a.outputs["AO"]

    def edge(self, r):
        """1 on an outer edge."""
        g = self.n("NewGeometry")
        b = self.n("Bevel", samples=8)
        b.inputs["Radius"].default_value = r
        d = self.n("VectorMath", operation="DOT_PRODUCT")
        self.put(b.outputs[0], d.inputs[0])
        self.put(g.outputs["Normal"], d.inputs[1])
        return self.range(d.outputs["Value"], 0.985, 0.80)


def clean(k, name, spec, what, out):
    """One tone a surface, a broad light edge, soft shade in corners, darker towards the foot of what looks down."""
    glow = spec[8]
    if what == "normal":
        s = k.n("BsdfDiffuse")
        bev = k.n("Bevel", samples=8)
        bev.inputs["Radius"].default_value = 0.03
        k.put(bev.outputs[0], s.inputs["Normal"])
        k.put(s.outputs[0], out.inputs[0])
        return
    if what == "colour":
        body, lit = CLEAN.get(name, (spec[0], spec[4]))
        c = k.mix(lin(body), lin(lit), k.math("MULTIPLY", k.edge(0.04), 0.85))
        if glow == 0:
            up = k.n("SeparateXYZ")
            k.put(k.n("NewGeometry").outputs["Normal"], up.inputs[0])
            shade = k.math("MULTIPLY", k.range(k.ao(0.7), 0.0, 1.0, 0.42, 1.0), k.range(up.outputs[2], -0.4, 0.9, 0.72, 1.0))
            g = k.n("CombineColor")
            for i in range(3):
                k.put(k.math("POWER", shade, (1.1, 1.0, 0.85)[i]), g.inputs[i])
            c = k.mix(c, g.outputs[0], 1.0, "MULTIPLY")
    else:
        g = k.n("CombineColor")
        k.put(0.78, g.inputs[0])
        k.put(0.15 if spec[2] > 0.5 else 0.0, g.inputs[1])
        k.put(float(glow), g.inputs[2])
        c = g.outputs[0]
    e = k.n("Emission")
    k.put(c, e.inputs[0])
    k.put(e.outputs[0], out.inputs[0])


def paint(mat, spec, what, image):
    a, b, metal, rough, worn, wear, rust, dirt, glow = spec
    k = Nodes(mat)
    out = k.n("OutputMaterial")
    if SMOOTH:
        clean(k, mat.name, spec, what, out)
    elif what == "normal":
        s = k.n("BsdfDiffuse")
        bump = k.n("Bump")
        bump.inputs["Strength"].default_value = 0.22 if glow == 0 else 0
        bump.inputs["Distance"].default_value = 0.03
        k.put(k.math("ADD", k.math("MULTIPLY", k.noise(5.0, 3), 0.6), k.math("MULTIPLY", k.noise(38.0, 3), 0.22)), bump.inputs["Height"])
        bev = k.n("Bevel", samples=8)
        bev.inputs["Radius"].default_value = 0.018
        k.put(bev.outputs[0], bump.inputs["Normal"])
        k.put(bump.outputs[0], s.inputs["Normal"])
        k.put(s.outputs[0], out.inputs[0])
    else:
        near = k.ao(0.22)
        far = k.ao(1.3)
        n1, n2, n3 = k.noise(1.7), k.noise(9.0, 6), k.noise(2.2, 5, (3.0, 3.0, 0.35))
        fray = k.range(n2, 0.35, 0.62)
        edge = k.math("MULTIPLY", k.edge(0.022), k.math("ADD", k.math("MULTIPLY", fray, 0.75), 0.25))
        edge = k.math("MULTIPLY", edge, wear)
        rusty = k.math("MULTIPLY", k.range(k.math("ADD", k.math("MULTIPLY", n3, 0.75), k.math("MULTIPLY", k.math("SUBTRACT", 1.0, near), 0.42)), 0.45, 0.62), rust)
        if what == "colour":
            c = k.mix(lin(a), lin(b), k.range(n1, 0.35, 0.65))
            c = k.mix(c, k.mix(lin(STAIN[0]), lin(STAIN[1]), k.range(n2, 0.4, 0.6)), rusty)
            if SEAMS > 0 and glow == 0 and mat.name in ("oxide", "rust", "bone", "blue", "ochre", "iron", "steel", "dark"):
                p, nn = k.n("SeparateXYZ"), k.n("SeparateXYZ")
                k.put(k.n("NewGeometry").outputs["Position"], p.inputs[0])
                k.put(k.n("NewGeometry").outputs["Normal"], nn.inputs[0])
                line, cell = 0.0, k.n("CombineXYZ")
                for i in range(3):
                    q = k.n("Math", operation="DIVIDE")
                    k.put(p.outputs[i], q.inputs[0])
                    q.inputs[1].default_value = SEAMS * (1.0, 1.0, 0.8)[i]
                    f, fl = k.n("Math", operation="FRACT"), k.n("Math", operation="FLOOR")
                    k.put(q.outputs[0], f.inputs[0])
                    k.put(q.outputs[0], fl.inputs[0])
                    k.put(fl.outputs[0], cell.inputs[i])
                    e = k.math("MULTIPLY", k.range(k.math("ABSOLUTE", k.math("SUBTRACT", f.outputs[0], 0.5)), 0.478, 0.492), k.range(k.math("ABSOLUTE", nn.outputs[i]), 0.6, 0.4))
                    line = k.math("MAXIMUM", line, e)
                w = k.n("TexWhiteNoise", noise_dimensions="3D")
                k.put(cell.outputs[0], w.inputs["Vector"])
                c = k.mix(c, k.mix(lin("#ffffff"), lin("#000000"), k.range(w.outputs["Value"], 0.0, 1.0, 0.0, 0.30)), 1.0, "MULTIPLY")
                odd = k.range(w.outputs["Value"], 0.86, 0.88)  # a sheet put in later, of other stuff
                c = k.mix(c, k.mix(lin("#5f625f"), lin("#7b6450"), k.range(w.outputs["Value"], 0.93, 0.94)), k.math("MULTIPLY", odd, 0.6))
                # soot runs down roofs and walls
                c = k.mix(c, lin("#17141a"), k.math("MULTIPLY", k.range(k.noise(1.3, 4, (3.2, 0.5, 0.4)), 0.54, 0.74), 0.7))
                c = k.mix(c, lin("#1c181a"), k.math("MULTIPLY", line, 0.6))
            speck = k.noise(42.0, 3)
            if metal == 0 and glow == 0 and rough > 0.8:  # stone and wood: cracks, chips, grain
                v = k.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
                w = k.n("VectorMath", operation="ADD")
                k.put(k.n("NewGeometry").outputs["Position"], w.inputs[0])
                j = k.n("CombineXYZ")
                k.put(k.math("MULTIPLY", n2, 0.35), j.inputs[0])
                k.put(k.math("MULTIPLY", k.noise(4.0, 3), 0.35), j.inputs[2])
                k.put(j.outputs[0], w.inputs[1])
                k.put(w.outputs[0], v.inputs["Vector"])
                v.inputs["Scale"].default_value = 1.7
                line = k.math("MULTIPLY", k.range(v.outputs[0], 0.028, 0.004), k.range(k.noise(1.3, 2), 0.46, 0.56))
                c = k.mix(c, lin(b), k.range(k.noise(5.0, 5), 0.42, 0.68, 0.0, 0.85))
                c = k.mix(c, lin(worn), k.range(speck, 0.56, 0.74, 0.0, 0.45))
                c = k.mix(c, lin("#1d1b20"), k.math("MULTIPLY", line, 0.8))
            if WEAR and glow == 0 and mat.name not in ("hollow", "rubber", "wood"):
                runs = k.math("MULTIPLY", k.under(0.9), k.range(k.noise(1.0, 3, (7.0, 7.0, 0.55)), 0.46, 0.60))
                c = k.mix(c, k.mix(lin("#7a3d1f"), lin("#1e1a1c"), k.range(k.noise(0.9, 2), 0.42, 0.56)), k.math("MULTIPLY", runs, 0.8))
            c = k.mix(c, lin(worn), edge)
            c = k.mix(c, k.mix(lin("#ffffff"), lin("#000000"), k.range(speck, 0.7, 0.3, 0.0, 0.20)), 1.0, "MULTIPLY")
            c = k.mix(c, k.mix(lin("#ffffff"), lin("#000000"), k.range(n2, 0.8, 0.2, 0.0, 0.22)), 1.0, "MULTIPLY")
            up = k.n("SeparateXYZ")
            k.put(k.n("NewGeometry").outputs["Normal"], up.inputs[0])
            if glow == 0:
                shade = k.math("MULTIPLY", k.range(near, 0.0, 0.95, 1 - dirt * 0.85, 1.0), k.range(far, 0.0, 0.9, 1 - dirt * 0.6, 1.0))
                shade = k.math("MULTIPLY", shade, k.range(up.outputs[2], -0.6, 0.9, 0.62, 1.0))
                g = k.n("CombineColor")
                for i in range(3):
                    k.put(k.math("POWER", shade, (1.12, 1.0, 0.86)[i]), g.inputs[i])  # shade is cool
                c = k.mix(c, g.outputs[0], 1.0, "MULTIPLY")
        else:
            g = k.n("CombineColor")
            r = k.math("ADD", k.math("MULTIPLY", rusty, 0.35), k.math("ADD", rough - 0.06, k.math("MULTIPLY", n2, 0.14)))
            k.put(k.math("SUBTRACT", r, k.math("MULTIPLY", edge, 0.18)), g.inputs[0])
            k.put(k.math("MULTIPLY", metal, k.math("SUBTRACT", 1.0, rusty)), g.inputs[1])
            k.put(float(glow), g.inputs[2])
            c = g.outputs[0]
        e = k.n("Emission")
        k.put(c, e.inputs[0])
        k.put(e.outputs[0], out.inputs[0])
    i = k.n("TexImage")
    i.image = image
    k.t.nodes.active = i


def engine(samples):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 4 if QUICK else samples
    s.cycles.use_denoising = False
    s.render.bake.margin = 6
    s.render.bake.margin_type = "EXTEND"
    s.view_settings.view_transform = "Standard"
    if s.world is None:
        s.world = bpy.data.worlds.new("w")
    s.world.light_settings.distance = 1.5


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)[::-1]


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def write(name, a, q=None):
    from PIL import Image
    q = q or (80 if name.endswith("_n") else 90)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".webp"), quality=q, method=4, exact=True)


def unwrap(ob, margin):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION", margin=margin, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def image(name, size, data=True):
    i = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True, is_data=True)
    return i


def split(ob, names, layer="piece"):
    """One object a piece again, each back at the origin."""
    out = []
    for i, n in enumerate(names):
        b = bmesh.new()
        b.from_mesh(ob.data)
        l = b.faces.layers.int[layer]
        bmesh.ops.delete(b, geom=[f for f in b.faces if f[l] != i], context="FACES")
        b.transform(Matrix.Translation((-SPREAD * i, 0, 0)))
        me = bpy.data.meshes.new(n)
        b.to_mesh(me)
        b.free()
        me.materials.clear()
        o = bpy.data.objects.new(n, me)
        bpy.context.scene.collection.objects.link(o)
        out.append(o)
    return out


SPREAD = 60.0


def export(name, obs):
    bpy.ops.object.select_all(action="DESELECT")
    m = bpy.data.materials.new(name)
    for o in obs:
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_tangents=True, export_materials="PLACEHOLDER", export_animations=False, export_yup=True, export_vertex_color="NONE")


def weather(pieces, got, place, embers):
    """Soot round what glows, polish and oil: laid on the baked sheets, from where in the world each texel is."""
    from scipy.ndimage import map_coordinates
    from scipy.spatial import cKDTree
    c, r = got["colour"], got["rough"]
    on = (place[..., :3].sum(-1) > 0) & (r[..., 2] < 0.5)
    at = place[..., :3][on] * 2000.0 - 100.0
    box = np.random.default_rng(5).random((48, 48, 48), np.float32)

    def noise(scale):
        return map_coordinates(box, (at * scale).T % 47, order=1, mode="grid-wrap")
    rough_edge = noise(1.6) * 0.6 + noise(5.5) * 0.4
    col, rgh = c[..., :3][on], r[..., 0][on]
    if len(embers):
        squat = np.array([1, 1, 0.6])  # soot rises
        d, _ = cKDTree((embers + [0, 0, 0.25]) * squat).query(at * squat, distance_upper_bound=1.7, workers=-1)
        k = np.clip(1.15 - np.minimum(d, 9) / 1.5 + (rough_edge - 0.5) * 0.7, 0, 1) ** 1.3 * 0.78
        col += (np.array([0.010, 0.009, 0.011]) - col) * k[:, None]
        rgh += (0.92 - rgh) * k
    for i, p in enumerate(pieces):
        q = at - [SPREAD * i, 0, 0]
        for x0, y0, x1, y1, z, w in p.feet:
            a, v = np.array([x0, y0]), np.array([x1 - x0, y1 - y0])
            t = np.clip(((q[:, :2] - a) @ v) / max(v @ v, 1e-6), 0, 1)
            d = np.hypot(*(q[:, :2] - a - t[:, None] * v).T)
            k = np.clip(1.3 - d / w + (rough_edge - 0.5) * 1.3, 0, 1) * (np.abs(q[:, 2] - z) < 0.07) * 0.6
            grey = col.mean(1, keepdims=True)
            col += (grey * [1.7, 1.72, 1.78] + 0.03 - col) * k[:, None]
            rgh -= (rgh - 0.3) * k * 0.7
        for x, y, z, w in p.oil:
            d = np.hypot(q[:, 0] - x, q[:, 1] - y)
            k = np.clip((1.25 - d / w + (rough_edge - 0.5) * 1.5) * 3, 0, 1) * (np.abs(q[:, 2] - z) < 0.12) * 0.85
            col += (np.array([0.012, 0.010, 0.014]) - col) * k[:, None]
            rgh -= (rgh - 0.16) * k
    c[..., :3][on], r[..., 0][on] = col, rgh


def bake(name, pieces, size=2048, samples=8, sharp=38):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True) if not bpy.data.objects.get("keep") else None
    engine(samples)
    os.makedirs(OUT, exist_ok=True)
    if SMOOTH:  # flat tones need half the texels
        size, samples = size // 2, samples * 2
        engine(samples)
    if QUICK:
        size //= 2
    all_ = bmesh.new()
    lay = all_.faces.layers.int.new("piece")
    for i, p in enumerate(pieces):
        me = bpy.data.meshes.new("t")
        p.bm.transform(Matrix.Translation((SPREAD * i, 0, 0)))
        p.bm.to_mesh(me)
        n = len(all_.faces)
        all_.from_mesh(me)
        all_.faces.ensure_lookup_table()
        for f in all_.faces[n:]:
            f[lay] = i
    bmesh.ops.triangulate(all_, faces=all_.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    me = bpy.data.meshes.new(name)
    all_.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(sharp))
    mats = [bpy.data.materials.new(n) for n in NAMES]
    for m in mats:
        me.materials.append(m)
    unwrap(ob, 0.0018)
    area = sum(f.area for f in me.polygons)
    print(f"{name}: {len(pieces)} pieces, {sum(len(f.vertices) - 2 for f in me.polygons)} triangles, {area:.0f} m2, uv {time.time() - t0:.0f}s", flush=True)
    got = {}
    for what in ("colour", "rough", "normal"):
        img = image(what, size)
        for m in mats:
            paint(m, MATERIALS[m.name], what, img)
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT", use_clear=True)
        got[what] = pixels(img)
        print(f"  {what} {time.time() - t0:.0f}s", flush=True)
    if WEAR and not SMOOTH:
        img = image("place", size)
        for m in mats:
            k = Nodes(m)
            v, e, o, t = k.n("VectorMath", operation="MULTIPLY_ADD"), k.n("Emission"), k.n("OutputMaterial"), k.n("TexImage")
            k.put(k.n("NewGeometry").outputs["Position"], v.inputs[0])
            v.inputs[1].default_value = (0.0005,) * 3
            v.inputs[2].default_value = (0.05,) * 3
            k.put(v.outputs[0], e.inputs[0])
            k.put(e.outputs[0], o.inputs[0])
            t.image = img
            k.t.nodes.active = t
        bpy.context.scene.cycles.samples = 1
        bpy.ops.object.bake(type="EMIT", use_clear=True)
        hot = [f for f in me.polygons if mats[f.material_index].name == "ember" and f.area > 0.03]
        got["colour"], got["rough"] = got["colour"].copy(), got["rough"].copy()
        embers = np.array([v for f in hot for v in [f.center[:]] + [me.vertices[q].co[:] for q in f.vertices] + [me.vertices[q].co.lerp(f.center, 0.5)[:] for q in f.vertices]])
        weather(pieces, got, pixels(img), embers)
        print(f"  wear {time.time() - t0:.0f}s", flush=True)
    c, r, n = got["colour"], got["rough"], got["normal"]
    write(name, np.dstack([srgb(c[..., :3]), r[..., 2]]))
    write(name + "_n", np.dstack([n[..., 0], n[..., 1], r[..., 0], r[..., 1]]))
    if not SMOOTH or name == "rocks":  # the smooth look has its own rocks only
        export(name, split(ob, [p.name for p in pieces]))
    print(f"  done {time.time() - t0:.0f}s", flush=True)
