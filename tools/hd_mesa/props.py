"""What people brought and what grows: python3.13 tools/hd_mesa/props.py [set ...]. Modelled with tools/hd_map/kit.py, in
materials and with a paint of its own. In cloth, red of a point is how freely it moves in the wind."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hd_map"))
import kit
from kit import Nodes, Piece, bake, lin
from mathutils import Matrix, Vector

kit.target("mesa")
C, S, R = math.cos, math.sin, math.radians
# as in kit: colour, other tone, metal, roughness, worn edge, how worn, how much patina, how dirty, glow
kit.MATERIALS.update({
    "bronze": ("#8f6337", "#6a4629", 0.75, 0.45, "#dcae6c", 0.9, 0.75, 0.8, 0),
    "bronze_dark": ("#5d4530", "#43352a", 0.7, 0.55, "#a88250", 0.8, 0.9, 0.8, 0),
    "stone_s": ("#a78a69", "#8b6d55", 0.0, 0.9, "#e2c9a2", 0.8, 0.0, 0.9, 0),
    "plank": ("#80644c", "#604938", 0.0, 0.86, "#b39674", 0.7, 0.0, 0.85, 0),
    "plank_dark": ("#59443a", "#42332d", 0.0, 0.86, "#8e745c", 0.6, 0.0, 0.8, 0),
    "clay_pot": ("#99563a", "#7a4230", 0.0, 0.8, "#c98c66", 0.7, 0.0, 0.8, 0),
    "pot_band": ("#43342f", "#352a28", 0.0, 0.8, "#866553", 0.6, 0.0, 0.7, 0),
    "red_cloth": ("#8a3a2e", "#6a2d28", 0.0, 0.92, "#b06a52", 0.5, 0.0, 0.6, 0.5),
    "ochre_cloth": ("#a97c42", "#875f36", 0.0, 0.92, "#cfab76", 0.5, 0.0, 0.6, 0.5),
    "white_cloth": ("#ac9a80", "#8d7c66", 0.0, 0.92, "#cbbb9f", 0.4, 0.0, 0.6, 0.5),
    "indigo": ("#4a4a5c", "#3a3a4a", 0.0, 0.92, "#7c7a86", 0.5, 0.0, 0.6, 0.5),
    "rope": ("#8e7450", "#6d583e", 0.0, 0.9, "#b89d74", 0.5, 0.0, 0.7, 0),
    "cactus": ("#5b6b48", "#46563c", 0.0, 0.75, "#9a9f70", 0.9, 0.0, 0.8, 0),
    "agave": ("#6f7d62", "#56664f", 0.0, 0.75, "#a9ad84", 0.8, 0.0, 0.7, 0),
    "straw": ("#94805a", "#766345", 0.0, 0.9, "#b8a47a", 0.6, 0.0, 0.7, 0),
    "sage": ("#7a7a5c", "#5d6048", 0.0, 0.9, "#a09d78", 0.6, 0.0, 0.7, 0),
    "bloom": ("#a5583f", "#8a4634", 0.0, 0.8, "#cc8a62", 0.5, 0.0, 0.5, 0),
    "coal": ("#ff8a3a", "#e8581e", 0.0, 0.6, "#ffd08a", 0.4, 0.0, 0.0, 1),
    "gas": ("#4f9f72", "#2f7552", 0.0, 0.5, "#8fd8a8", 0.4, 0.0, 0.0, 1),
})
kit.NAMES[:] = list(kit.MATERIALS)


def paint(mat, spec, what, image):
    a, b, metal, rough, worn, wear, patina, dirt, glow = spec
    k = Nodes(mat)
    out = k.n("OutputMaterial")
    n2 = k.noise(7.0, 5)
    if what == "normal":
        s = k.n("BsdfDiffuse")
        u = k.n("Bump")
        u.inputs["Strength"].default_value = 0.0 if glow == 1 else 0.25
        u.inputs["Distance"].default_value = 0.03
        k.put(k.noise(6.0, 4), u.inputs["Height"])
        v = k.n("Bevel", samples=8)
        v.inputs["Radius"].default_value = 0.02
        k.put(v.outputs[0], u.inputs["Normal"])
        k.put(u.outputs[0], s.inputs["Normal"])
        k.put(s.outputs[0], out.inputs[0])
    else:
        near, far = k.ao(0.22), k.ao(1.3)
        green = k.math("MULTIPLY", k.range(k.math("ADD", k.math("MULTIPLY", k.noise(2.0, 5, (2.0, 2.0, 0.5)), 0.7), k.math("MULTIPLY", k.math("SUBTRACT", 1.0, near), 0.5)), 0.40, 0.62), patina)
        edge = k.math("MULTIPLY", k.math("MULTIPLY", k.edge(0.028), k.range(n2, 0.3, 0.6, 0.35, 1.0)), wear)
        if what == "colour":
            c = k.mix(lin(a), lin(b), k.range(k.noise(1.6), 0.35, 0.65))
            c = k.mix(c, lin(b), k.range(k.noise(4.0, 4, (4.0, 4.0, 0.6) if "plank" in mat.name else None), 0.45, 0.6, 0.0, 0.6))
            c = k.mix(c, k.mix(lin("#4f6f62"), lin("#7d9a86"), k.range(n2, 0.4, 0.65)), green)
            c = k.mix(c, lin(worn), edge)
            up = k.n("SeparateXYZ")
            k.put(k.n("NewGeometry").outputs["Normal"], up.inputs[0])
            if glow < 1:  # 0.5 marks cloth, which moves
                shade = k.math("MULTIPLY", k.range(near, 0.0, 0.95, 1 - dirt * 0.8, 1.0), k.range(far, 0.0, 0.9, 1 - dirt * 0.55, 1.0))
                shade = k.math("MULTIPLY", shade, k.range(up.outputs[2], -0.6, 0.9, 0.66, 1.0))
                g = k.n("CombineColor")
                for i in range(3):
                    k.put(k.math("POWER", shade, (1.12, 1.0, 0.86)[i]), g.inputs[i])
                c = k.mix(c, g.outputs[0], 1.0, "MULTIPLY")
        else:
            g = k.n("CombineColor")
            r = k.math("ADD", k.math("MULTIPLY", green, 0.4), k.math("ADD", rough - 0.05, k.math("MULTIPLY", n2, 0.1)))
            k.put(k.math("SUBTRACT", r, k.math("MULTIPLY", edge, 0.12)), g.inputs[0])
            k.put(k.math("MULTIPLY", metal, k.math("SUBTRACT", 1.0, green)), g.inputs[1])
            k.put(float(glow), g.inputs[2])
            c = g.outputs[0]
        e = k.n("Emission")
        k.put(c, e.inputs[0])
        k.put(e.outputs[0], out.inputs[0])
    i = k.n("TexImage")
    i.image = image
    k.t.nodes.active = i


kit.paint = paint


# --- the bell ---

def bell():
    """3.4 m across, hung from z = 0 at its crown, so 4 m below it ends."""
    p = Piece("bell")
    out = [(0.0, -0.55), (0.55, -0.60), (0.88, -0.80), (1.05, -1.15), (1.12, -1.6), (1.20, -2.2), (1.34, -2.8), (1.55, -3.35), (1.74, -3.75), (1.78, -3.95), (1.70, -4.02)]
    p.lathe(out, (0, 0, 0), "bronze", 36)
    p.lathe([(1.66, -4.0), (1.40, -3.4), (1.1, -2.6), (0.98, -1.4), (0, -0.9)], (0, 0, 0), "bronze_dark", 36, caps=False)
    for z, r, w in ((-1.22, 1.075, 0.05), (-1.42, 1.10, 0.035), (-2.55, 1.29, 0.045), (-2.72, 1.33, 0.035), (-3.62, 1.70, 0.06)):
        p.lathe([(r - 0.02, z - w), (r + 0.05, z - w), (r + 0.05, z + w), (r - 0.02, z + w)], (0, 0, 0), "bronze", 36, caps=False)
    for i in range(12):  # signs round its waist
        a = i * 30
        x, y = C(R(a)), S(R(a))
        p.box((0.10, 0.34 if i % 2 else 0.20, 0.72), (x * 1.165, y * 1.165, -2.36), "bronze_dark", (0, -7, a), 0.03)
        if i % 2 == 0:
            p.lathe([(0.17, -0.03), (0.17, 0.05), (0.09, 0.09), (0, 0.09)], (x * 1.22, y * 1.22, -2.0), "bronze", 12, (0, 83, a))
    for i in range(18):
        a = i * 20 + 5
        p.lathe([(0.075, -0.02), (0.06, 0.045), (0, 0.065)], (C(R(a)) * 1.60, S(R(a)) * 1.60, -3.32), "bronze", 8, (0, 72, a))
    for a in (0, 90):  # the loops it hangs by
        p.pipe([(C(R(a)) * -0.34, S(R(a)) * -0.34, -0.65), (C(R(a)) * -0.30, S(R(a)) * -0.30, -0.05), (C(R(a)) * 0.30, S(R(a)) * 0.30, -0.05), (C(R(a)) * 0.34, S(R(a)) * 0.34, -0.65)], 0.09, "bronze", 8, False)
    p.rod((0, 0, -1.0), (0.12, 0, -3.9), 0.07, "bronze_dark", 8)
    p.lathe([(0, -0.28), (0.24, -0.18), (0.30, 0), (0.22, 0.2), (0, 0.28)], (0.13, 0, -4.0), "bronze_dark", 12)
    return p


def yoke():
    """The beam a bell hangs from, with chains: 5 m."""
    p = Piece("yoke")
    p.box((5.2, 0.55, 0.55), (0, 0, -0.1), "plank_dark", (0, 0, 0), 0.05)
    for x in (-2.0, -0.55, 0.55, 2.0):
        p.box((0.22, 0.65, 0.65), (x, 0, -0.15), "bronze", (0, 0, 0), 0.03)
    for x in (-0.55, 0.55):
        for i in range(3):
            p.box((0.10, 0.20, 0.26), (x * (1 - i * 0.22), 0, -0.36 - i * 0.20), "bronze_dark", (0, x * 18, 90 * (i % 2)), 0.03)
    return p


def gate():
    """Two bronze leaves, one ajar: 4 m wide, 4.6 m high."""
    p = Piece("gate")
    for s in (-1, 1):
        q = Piece("leaf")
        q.box((1.95, 0.22, 4.6), (s * -1.0, 0, 0), "bronze_dark", (0, 0, 0), 0.03)
        for z in (0.08, 1.45, 2.95, 4.32):
            q.box((1.97, 0.34, 0.2), (s * -1.0, 0, z), "bronze", (0, 0, 0), 0.03)
        for x in (-0.09, -1.89):
            q.box((0.18, 0.34, 4.6), (s * x, 0, 0), "bronze", (0, 0, 0), 0.03)
        for z in (0.9, 2.3, 3.7):
            q.lathe([(0.48, 0), (0.48, 0.10), (0.36, 0.14), (0.34, 0.08), (0.18, 0.10), (0.13, 0.22), (0, 0.24)], (s * -1.0, -0.10, z), "bronze", 20, (90, 0, 0))
        q.rivets([(s * x, -0.18, z) for x in (-0.09, -1.89) for z in (0.5, 1.0, 1.9, 2.4, 3.4, 3.9)], 0.06, "bronze")
        p.add(q, (s * 2.0, 0, 0), s * -(26 if s > 0 else 3))
    return p


def brazier():
    p = Piece("brazier")
    p.lathe([(0.30, 0), (0.14, 0.10), (0.11, 0.38), (0.30, 0.52), (0.52, 0.66), (0.58, 0.82), (0.50, 0.84), (0.44, 0.74), (0, 0.70)], (0, 0, 0), "bronze", 16)
    r = random.Random(3)
    for i in range(12):
        a, d = r.random() * 6.28, r.random() * 0.33
        p.box((0.17, 0.14, 0.12), (C(a) * d, S(a) * d, 0.72 + (0.33 - d) * 0.3), "coal" if i % 3 else "pot_band", (r.random() * 60, r.random() * 60, r.random() * 180), 0.02)
    return p


# --- a caravan that did not arrive ---

def wheel_into(p, at, r=0.62, turn=(90, 0, 0), broken=False):
    q = Piece("w")
    n = 14
    for i in range(n):
        if broken and i in (2, 3, 4):
            continue
        a = i * 360 / n
        q.box((0.11, r * 0.50, 0.13), (C(R(a)) * r, S(R(a)) * r, -0.065), "plank", (0, 0, a), 0.015)
    for i in range(7):
        a = i * 360 / 7 + 8
        if not (broken and i in (1, 3)):
            q.beam((0, 0, 0), (C(R(a)) * r * 0.95, S(R(a)) * r * 0.95, 0), 0.07, "plank_dark")
    q.lathe([(0.13, -0.15), (0.15, 0), (0.13, 0.15)], (0, 0, 0), "bronze_dark", 10)
    m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(R(turn[2]), 4, "Z") @ Matrix.Rotation(R(turn[1]), 4, "Y") @ Matrix.Rotation(R(turn[0]), 4, "X")
    q.bm.transform(m)
    p.add(q)


def cart():
    """Broken-backed, one wheel off, its hoops bare but for a rag. 4 m."""
    p = Piece("cart")
    q = Piece("body")
    r = random.Random(5)
    for i in range(6):
        if i != 4:
            q.box((3.2 - r.random() * 0.4, 0.25, 0.06), (r.uniform(-0.1, 0.1), -0.68 + i * 0.27, 0.70), "plank", (0, r.uniform(-1.5, 1.5), 0), 0.01)
    for s in (-1, 1):
        q.box((3.3, 0.12, 0.16), (0, s * 0.62, 0.55), "plank_dark", (0, 0, 0), 0.02)
        for i in range(2):
            q.box((3.0 - (0.9 if s < 0 and i else 0), 0.07, 0.24), (-0.45 if s < 0 and i else 0, s * 0.80, 0.78 + i * 0.28), "plank", (0, r.uniform(-1, 1), 0), 0.012)
        for x in (-1.4, 0, 1.4):
            q.box((0.10, 0.10, 0.75), (x, s * 0.75, 0.60), "plank_dark", (0, 0, 0), 0.015)
    for i, x in enumerate((-1.35, -0.45, 0.45, 1.35)):
        n = 9 if i != 2 else 5
        pts = [(x + (0.1 * k if i == 2 else 0) * 0.3, -0.75 * C(R(k * 180 / 9)), 1.30 + 1.05 * S(R(k * 180 / 9))) for k in range(n + 1)]
        q.pipe(pts, 0.035, "plank_dark", 6, False)
    q.beam((1.6, -0.35, 0.6), (3.0, -0.25, 0.35), 0.11, "plank_dark")
    q.beam((1.6, 0.35, 0.6), (2.7, 0.55, 0.15), 0.11, "plank_dark")
    q.bm.transform(Matrix.Rotation(R(-9), 4, "X") @ Matrix.Rotation(R(7), 4, "Y"))
    p.add(q, (0, 0, -0.02))
    wheel_into(p, (-0.95, 0.98, 0.55), 0.62, (90, 0, 0))
    wheel_into(p, (0.95, 0.98, 0.42), 0.62, (90, 0, 0))
    wheel_into(p, (-0.95, -1.05, 0.42), 0.62, (80, 0, 0))
    wheel_into(p, (1.35, -1.75, 0.10), 0.62, (6, 5, 20), True)
    for at, s in (((0.4, 0.2, 0.86), 0.42), ((-0.9, -0.2, 0.92), 0.5)):
        p.box((s * 1.3, s, s * 0.9), at, "plank_dark", (0, 0, r.uniform(-20, 20)), 0.03)
    return p


def wheel():
    p = Piece("wheel")
    wheel_into(p, (0, 0, 0.16), 0.66, (14, 0, 0), True)
    return p


def pot(p, at, h, mat="clay_pot", tip=0.0, turn=0.0, cut=False):
    r = h * 0.36
    prof = [(r * 0.45, 0), (r * 0.8, h * 0.2), (r, h * 0.48), (r * 0.86, h * 0.70), (r * 0.42, h * 0.86), (r * 0.40, h * 0.93), (r * 0.56, h), (r * 0.42, h), (r * 0.3, h * 0.88), (0, h * 0.8)]
    if cut:
        prof = prof[:3] + [(r * 0.9, h * 0.52), (r * 0.7, h * 0.2), (0, h * 0.1)]
    p.lathe(prof, at, mat, 14, (tip, 0, turn))
    if not cut and tip == 0:
        p.lathe([(r * 0.985, h * 0.42), (r * 1.025, h * 0.44), (r * 1.025, h * 0.54), (r * 0.97, h * 0.56)], at, "pot_band", 14, caps=False)


def jars():
    p = Piece("jars")
    pot(p, (-0.45, 0.2, 0), 1.05)
    pot(p, (0.20, 0.42, 0), 1.25)
    pot(p, (0.62, -0.10, 0), 0.8)
    pot(p, (-0.15, -0.42, 0.24), 0.8, tip=82, turn=-35)
    pot(p, (-0.95, -0.30, 0), 0.75, cut=True)
    p.box((0.32, 0.26, 0.05), (0.5, -0.78, 0.02), "clay_pot", (8, 12, 30), 0.01)
    p.box((0.2, 0.22, 0.05), (0.9, -0.62, 0.02), "clay_pot", (-10, 5, 70), 0.01)
    return p


def chests():
    p = Piece("chests")
    for x, y, z, sx, sy, sz, t in ((-0.45, 0.1, 0, 1.0, 0.7, 0.62, 8), (0.55, 0.25, 0, 0.8, 0.65, 0.5, -14), (-0.35, 0.15, 0.62, 0.75, 0.55, 0.42, 24)):
        q = Piece("c")
        q.box((sx, sy, sz), (0, 0, 0), "plank", (0, 0, 0), 0.02)
        q.box((sx + 0.05, sy + 0.05, 0.10), (0, 0, sz - 0.12), "plank_dark", (0, 0, 0), 0.02)
        for s in (-1, 1):
            q.box((0.09, sy + 0.07, sz + 0.02), (s * sx * 0.32, 0, 0), "bronze_dark", (0, 0, 0), 0.01)
        q.box((0.14, 0.05, 0.16), (0, -sy / 2 - 0.02, sz * 0.62), "bronze", (0, 0, 0), 0.01)
        p.add(q, (x, y, z), t)
    p.box((0.8, 0.55, 0.05), (0.75, -0.62, 0.05), "plank_dark", (4, -12, 35), 0.01)
    for i in range(3):
        p.lathe([(0.0, -0.42), (0.13, -0.42), (0.13, 0.42), (0.0, 0.42)], (-0.75 + i * 0.12, -0.62 - 0.02 * i, 0.13 + (0.22 if i == 2 else 0)), ("red_cloth", "ochre_cloth", "indigo")[i], 10, (90, 0, 80 + i * 6))
    return p


def scaffold():
    """Those who dug here left their poles standing."""
    p = Piece("scaffold")
    for x in (-1.3, 1.3):
        for y in (-0.6, 0.6):
            p.rod((x, y, -0.1), (x * 0.96, y * 0.9, 3.5 + 0.3 * x * y), 0.075, "plank_dark", 7)
    for z in (1.4, 2.7):
        for y in (-0.62, 0.6):
            p.rod((-1.6, y, z), (1.6, y, z + 0.05), 0.06, "plank_dark", 6)
        for i in range(4):
            if (z, i) != (2.7, 2):
                p.box((2.9, 0.26, 0.05), (0.05 * i, -0.42 + i * 0.28, z + 0.06), "plank", (0, 0, i * 1.2 - 1), 0.01)
    p.rod((-1.3, -0.62, 0.1), (1.3, -0.60, 1.4), 0.05, "plank_dark", 6)
    for x in (-1.3, 1.3):
        for z in (1.4, 2.7):
            p.lathe([(0.10, -0.10), (0.12, 0), (0.10, 0.10)], (x * 0.98, -0.60, z), "rope", 8)
    for i in range(9):
        p.rod((1.55, -0.95, 0.3 * i + 0.15), (1.95, -0.85, 0.3 * i + 0.15), 0.03, "plank", 5)
    for q in ((1.5, -0.97), (2.0, -0.85)):
        p.rod((q[0], q[1] - 0.25, 0), (q[0], q[1] + 0.2, 2.9), 0.045, "plank_dark", 6)
    return p


def bridge():
    """Three metres of old causeway, 3.4 m wide with its kerbs, its deck at z = 0."""
    p = Piece("bridge")
    r = random.Random(8)
    for i in range(3):
        y = -1.12
        while y < 1.2:
            w = r.uniform(0.55, 0.95)
            w = min(w, 1.45 - y - 0.0)
            p.box((0.97, w - 0.03, 0.34), (-1.0 + i, y + w / 2 - 0.22, -0.36 + r.uniform(-0.012, 0.0)), "stone_s", (r.uniform(-0.6, 0.6), 0, 0), 0.04)
            y += w
    for s in (-1, 1):
        for i in range(2):
            p.box((1.46, 0.36, 0.42), (-0.75 + i * 1.5, s * 1.62, -0.30), "stone_s", (0, r.uniform(-1, 1), r.uniform(-1, 1)), 0.05)
    p.box((3.0, 3.3, 0.5), (0, 0, -0.95), "stone_s", (0, 0, 0), 0.05)
    return p


def bridge_arch():
    """Holds up nine metres of it: two feet and a bow between them, 11 m down."""
    p = Piece("bridge_arch")
    n = 9
    for s in (-1, 1):
        for k in range(8):
            p.box((1.5 + 0.06 * k, 2.7 + 0.05 * k, 1.28), (s * 4.5, 0, -2.4 - k * 1.3), "stone_s", (0, 0, (k * 37 % 5 - 2) * 0.6), 0.07)
    for i in range(n):
        a0 = R(180 * i / n)
        a = a0 + R(90 / n)
        p.box((1.40, 2.7, 0.8), (-C(a) * 3.55, 0, -4.2 + S(a) * 2.7 - 0.4), "stone_s", (0, (90 - math.degrees(a)) * -0.82, 0), 0.06)
    return p


def collar():
    """What was built round a vent: a worn stone ring with a bronze lip."""
    p = Piece("collar")
    r = random.Random(12)
    for i in range(9):
        a = i * 40 + r.uniform(-3, 3)
        if i != 6:
            p.box((0.46, 0.80, 0.40 + r.uniform(-0.05, 0.08)), (C(R(a)) * 1.10, S(R(a)) * 1.10, -0.06), "stone_s", (0, r.uniform(4, 12), a), 0.06, (0.9, 0.9))
    p.lathe([(0.92, -0.05), (0.92, 0.42), (0.86, 0.52), (0.70, 0.52), (0.64, 0.42), (0.62, 0.05)], (0, 0, 0), "bronze", 20, caps=False)
    for i in range(6):
        a = i * 60 + 12
        p.box((0.34, 0.13, 0.12), (C(R(a)) * 0.86, S(R(a)) * 0.86, 0.46), "bronze", (0, 14, a), 0.02)
    p.lathe([(0.66, 0.30), (0.0, 0.32)], (0, 0, 0), "gas", 20)
    return p


# --- what grows ---

def cactus():
    p = Piece("cactus")

    def arm(path, r):
        for a, b in zip(path, path[1:]):
            a, b = Vector(a), Vector(b)
            d = b - a
            m = d.to_track_quat("Z", "Y").to_euler()
            n = 18
            import bmesh
            q = bmesh.new()
            rings = []
            for k in range(5):
                t = k / 4
                w = r * (1.0 if k < 4 else 0.94)
                rings.append([q.verts.new((C(6.28319 * i / n) * w * (1.0 if i % 2 else 0.80), S(6.28319 * i / n) * w * (1.0 if i % 2 else 0.80), t * d.length)) for i in range(n)])
            for x, y in zip(rings, rings[1:]):
                for i in range(n):
                    q.faces.new([x[i], x[(i + 1) % n], y[(i + 1) % n], y[i]])
            for h, w in ((0.45, 0.80), (0.75, 0.45)):
                ring = [q.verts.new((C(6.28319 * i / n) * r * w * (1.0 if i % 2 else 0.8), S(6.28319 * i / n) * r * w * (1.0 if i % 2 else 0.8), d.length + r * h)) for i in range(n)]
                for i in range(n):
                    q.faces.new([rings[-1][i], rings[-1][(i + 1) % n], ring[(i + 1) % n], ring[i]])
                rings.append(ring)
            q.faces.new(rings[-1])
            p._take(q, "cactus", a, [math.degrees(x) for x in m], 0)
    arm([(0, 0, -0.2), (0.03, 0, 2.7)], 0.27)
    arm([(0.1, 0, 1.15), (0.62, 0.05, 1.30)], 0.17)
    arm([(0.64, 0.05, 1.22), (0.70, 0.06, 2.15)], 0.18)
    arm([(-0.1, 0, 1.55), (-0.52, -0.08, 1.68)], 0.15)
    arm([(-0.54, -0.08, 1.60), (-0.58, -0.1, 2.25)], 0.16)
    for x, y, z in ((0.05, 0, 2.90), (0.70, 0.06, 2.31), (-0.58, -0.1, 2.39)):
        for i in range(4):
            p.lathe([(0.03, 0), (0.06, 0.06), (0, 0.10)], (x + C(i * 1.57) * 0.07, y + S(i * 1.57) * 0.07, z), "bloom", 6)
    return p


def barrel():
    """Three round ones in a clump."""
    p = Piece("barrel")
    import bmesh
    for x, y, r in ((0, 0, 0.36), (0.55, 0.18, 0.26), (0.18, -0.48, 0.22)):
        q = bmesh.new()
        n, rings = 20, []
        for h, w in ((-0.1, 0.75), (0.35, 1.0), (0.85, 0.98), (1.25, 0.72), (1.42, 0.35)):
            rings.append([q.verts.new((C(6.28319 * i / n) * r * w * (1.0 if i % 2 else 0.84), S(6.28319 * i / n) * r * w * (1.0 if i % 2 else 0.84), h * r)) for i in range(n)])
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                q.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]])
        q.faces.new(rings[-1])
        p._take(q, "cactus", (x, y, 0), (0, 0, 0), 0)
        for i in range(5):
            p.lathe([(0.03, 0), (0.05, 0.05), (0, 0.09)], (x + C(i * 1.26) * r * 0.26, y + S(i * 1.26) * r * 0.26, r * 1.40), "bloom", 5)
    return p


def blade(p, base, way, l, w, mat, bend=0.4):
    """A folded leaf of three pieces."""
    import bmesh
    b = bmesh.new()
    way = Vector(way).normalized()
    side = way.cross(Vector((0, 0, 1))).normalized()
    out = Vector((way.x, way.y, 0))
    rows = []
    for t, k in ((0, 0.6), (0.4, 1.0), (0.75, 0.65), (1.0, 0.0)):
        c = Vector(base) + way * l * t + out * (bend * l * t * t * 0.5) - Vector((0, 0, bend * l * t * t * 0.5))
        if k == 0:
            rows.append([b.verts.new(c)])
        else:
            rows.append([b.verts.new(c - side * w * k), b.verts.new(c - Vector((0, 0, w * 0.4 * k))), b.verts.new(c + side * w * k)])
    for r0, r1 in zip(rows, rows[1:]):
        if len(r1) == 3:
            b.faces.new([r0[0], r0[1], r1[1], r1[0]])
            b.faces.new([r0[1], r0[2], r1[2], r1[1]])
        else:
            b.faces.new([r0[0], r0[1], r1[0]])
            b.faces.new([r0[1], r0[2], r1[0]])
    b2 = b.copy()  # seen from both sides
    p._take(b, mat, (0, 0, 0), (0, 0, 0), 0)
    b2.free()


def agave():
    p = Piece("agave")
    r = random.Random(4)
    for i in range(17):
        a = i * 2.4
        up = 0.35 + 1.5 * (i / 17) ** 1.4
        blade(p, (C(a) * 0.05, S(a) * 0.05, 0.02), (C(a), S(a), up), r.uniform(0.62, 0.85), 0.085, "agave", 0.5 - 0.35 * i / 17)
    return p


def shrub(name, seed, mat, n=26, h=0.7):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(n):
        a = r.random() * 6.28
        blade(p, (C(a) * r.uniform(0, 0.16), S(a) * r.uniform(0, 0.16), 0), (C(a) * r.uniform(0.3, 1.1), S(a) * r.uniform(0.3, 1.1), 1), h * r.uniform(0.5, 1.05), r.uniform(0.025, 0.05), mat if r.random() < 0.8 else "straw", r.uniform(0.2, 0.9))
    return p


def thorn():
    """A dry thornbush: bare crooked wood with a few leaves."""
    p = Piece("thorn")
    r = random.Random(9)

    def grow(a, d, l, w, n):
        b = a + d * l
        p.rod(a, b, w, "plank", 5, w * 0.6)
        if n:
            for i in range(3 if n > 1 else 2):
                q = (d + Vector((r.gauss(0, 0.65), r.gauss(0, 0.65), r.gauss(0.15, 0.3)))).normalized()
                grow(b, q, l * r.uniform(0.6, 0.85), w * 0.62, n - 1)
        else:
            for i in range(2):
                blade(p, b, (r.gauss(0, 1), r.gauss(0, 1), 0.7), 0.17, 0.045, "sage", 0.3)
    for i in range(3):
        a = i * 2.1 + 0.4
        grow(Vector((0, 0, -0.05)), Vector((C(a) * 0.7, S(a) * 0.7, 1)).normalized(), 0.55, 0.055, 3)
    return p


def dead_tree():
    p = Piece("dead_tree")
    r = random.Random(21)

    def grow(a, d, l, w, n):
        b = a + d * l
        p.rod(a, b, w, "plank", 7, w * 0.68)
        if n:
            for i in range(2 if n < 4 else 3):
                q = (d + Vector((r.gauss(0, 0.55), r.gauss(0, 0.55), r.gauss(0.05, 0.25)))).normalized()
                grow(b, q, l * r.uniform(0.62, 0.86), w * 0.64, n - 1)
    grow(Vector((0, 0, -0.2)), Vector((0.18, -0.08, 1)).normalized(), 1.2, 0.22, 4)
    for i in range(4):
        a = i * 1.57 + 0.3
        p.rod((0, 0, 0.18), (C(a) * 0.6, S(a) * 0.6, -0.08), 0.12, "plank", 6, 0.05)
    return p


# --- cloth ---

def sheet(p, corners, nx, ny, mat, sag=0.3, torn=(), wave=0.0, thick=0.0):
    """Cloth between four corners (a, b along the top, d, c below), hanging through in the middle."""
    import bmesh
    b = bmesh.new()
    a_, b_, c_, d_ = (Vector(q) for q in corners)
    r = random.Random(len(p.bm.verts) + 3)
    g = {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            q = a_.lerp(b_, u).lerp(d_.lerp(c_, u), v)
            q.z -= sag * 4 * u * (1 - u) * (0.35 + 0.65 * 4 * v * (1 - v)) if sag > 0 else 0
            q.y += wave * math.sin(u * 9 + v * 2) * v
            if j == ny and torn:
                q += (a_.lerp(b_, u) - d_.lerp(c_, u)) * r.uniform(0, torn[0] if isinstance(torn, tuple) else torn)
            g[i, j] = b.verts.new(q)
    for j in range(ny):
        for i in range(nx):
            if isinstance(torn, tuple) and len(torn) > 1 and (i, j) in torn[1]:
                continue
            b.faces.new([g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]])
    p._take(b, mat, (0, 0, 0), (0, 0, 0), 0)


def banner(name, mat, trim, tear):
    p = Piece(name)
    p.rod((0, 0, -0.2), (0.03, 0, 4.1), 0.06, "plank_dark", 7)
    p.rod((-0.62, -0.02, 3.72), (0.62, -0.02, 3.76), 0.04, "plank_dark", 6)
    p.lathe([(0, 0), (0.12, 0.10), (0.05, 0.22), (0.10, 0.30), (0, 0.42)], (0.03, 0, 4.05), "bronze", 10)
    sheet(p, [(-0.52, -0.07, 3.70), (0.52, -0.07, 3.72), (0.50, -0.10, 1.55), (-0.50, -0.10, 1.5)], 6, 8, mat, 0, (tear,), 0.05)
    sheet(p, [(-0.30, -0.115, 3.3), (0.30, -0.115, 3.3), (0.26, -0.15, 2.45), (-0.26, -0.15, 2.45)], 2, 2, trim, 0, (), 0.04)
    return p


def awning(name, mat, holes):
    p = Piece(name)
    for x, y, z in ((-1.7, -1.2, 2.0), (1.7, -1.25, 1.8), (-1.6, 1.2, 2.6), (1.7, 1.2, 2.5)):
        p.rod((x * 1.04, y * 1.04, -0.15), (x, y, z), 0.06, "plank_dark", 7)
        p.rod((x, y, z - 0.05), (x * 1.5, y * 1.45, 0.0), 0.014, "rope", 4)
    sheet(p, [(-1.6, 1.2, 2.6), (1.7, 1.2, 2.5), (1.7, -1.25, 1.8), (-1.7, -1.2, 2.0)], 8, 6, mat, 0.38, (0.05, holes))
    sheet(p, [(-1.7, -1.21, 2.0), (1.7, -1.26, 1.8), (1.68, -1.36, 1.45), (-1.68, -1.32, 1.62)], 8, 2, "red_cloth", 0.22, (0.5,))
    return p


def pennants():
    """A line of rags, 6 m from pole to pole."""
    p = Piece("pennants")
    for s in (-1, 1):
        p.rod((s * 3.0, 0, -0.2), (s * 2.95, 0, 3.1), 0.06, "plank_dark", 7)
    last = None
    for i in range(13):
        u = i / 12
        q = (-2.95 + 5.9 * u, 0, 3.0 - 4 * 0.55 * u * (1 - u))
        if last:
            p.rod(last, q, 0.014, "rope", 4)
            if i not in (4, 9):
                x = (last[0] + q[0]) / 2
                z = (last[2] + q[2]) / 2
                sheet(p, [(x - 0.17, 0, z), (x + 0.17, 0, z), (x + 0.03, -0.05, z - 0.55), (x - 0.03, -0.05, z - 0.55)], 2, 3, ("red_cloth", "ochre_cloth", "white_cloth", "indigo")[i % 4], 0, (), 0.05)
        last = q
    return p


SETS = {
    "yard": lambda: [bell(), yoke(), gate(), brazier(), cart(), wheel(), jars(), chests(), scaffold(), bridge(), bridge_arch(), collar(), dead_tree()],
    "green": lambda: [cactus(), barrel(), agave(), shrub("shrub_a", 1, "sage"), shrub("shrub_b", 2, "straw", 20, 0.5), shrub("grass", 3, "straw", 12, 0.42), thorn()],
    "cloth": lambda: [banner("banner_a", "red_cloth", "ochre_cloth", 0.35), banner("banner_b", "ochre_cloth", "indigo", 0.6), awning("awning_a", "white_cloth", ((5, 3), (5, 4), (2, 1))), awning("awning_b", "ochre_cloth", ((1, 4), (2, 4), (1, 5), (6, 2))), pennants()],
}
if __name__ == "__main__":
    for n in sys.argv[1:] or SETS:
        for m in ("red_cloth", "ochre_cloth", "white_cloth", "indigo"):  # only there does it say what moves
            kit.MATERIALS[m] = kit.MATERIALS[m][:8] + (0.5 if n == "cloth" else 0,)
        bake(n, SETS[n](), 2048 if n == "yard" else 1024, 8, 38 if n != "cloth" else 60)
