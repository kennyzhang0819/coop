"""How the painted pieces are coloured: light in two or three clear tones, tops warm, undersides cool, one light edge, no grain.
Shapes and baking are tools/hd_map/moor/sculpt.py's."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "moor"))
import sculpt
from sculpt import Nodes, bpy, kit, lin

kit.target("painted")
sculpt.SOFT = 9
# top, body, under, edge, moss (or none), its light
ROCK = ("#bdb8a0", "#838888", "#565b78", "#e4dcc0", "#5f8244", "#96ac54")
HEWN = ("#b3a98f", "#8b8577", "#62607a", "#dccfae", "#6a7f40", "#97a351")
TURF = ("#9fb058", "#759149", "#42694e", "#bccb6c", None, None)
LEAF = ("#9fb058", "#64874a", "#3a5f56", "#c0c66c", None, None)
CROWN = ("#a3b85c", "#658a4c", "#35595a", "#c3cc72", None, None)
BARK = ("#a58d6a", "#7a654f", "#4e4560", "#c9b083", "#64793f", "#8f9c50")
CAP = ("#c79a58", "#cbbd9c", "#77688a", "#e6c88d", None, None)
TOP = [0.70, 0.98]  # how far up a side looks that has the top's colour
BALLS = []  # clumps (x, y, z, radius): each is lit as one ball, its leaves only ripple that
SUN = (-0.50, -0.36, 0.79)
HIGH = []  # from which height to which a piece grows lighter


def ball(k, g):
    """How far the clump nearest to a point turns to the sun there."""
    near, lit = 9.0, 0.0
    for x, y, z, r in BALLS:
        d = k.n("VectorMath", operation="SUBTRACT")
        k.put(g.outputs["Position"], d.inputs[0])
        d.inputs[1].default_value = (x, y, z)
        l = k.n("VectorMath", operation="LENGTH")
        k.put(d.outputs[0], l.inputs[0])
        s = k.n("VectorMath", operation="DOT_PRODUCT")
        k.put(d.outputs[0], s.inputs[0])
        s.inputs[1].default_value = SUN
        far = k.math("DIVIDE", l.outputs["Value"], r)
        here = k.math("LESS_THAN", far, near)
        mine = k.math("DIVIDE", s.outputs["Value"], r)
        lit = k.math("ADD", k.math("MULTIPLY", here, mine), k.math("MULTIPLY", k.math("SUBTRACT", 1.0, here), lit))
        near = k.math("MINIMUM", far, near)
    return lit


def paint(mat, spec, what):
    top, body, under, edge, moss, mosslit = spec
    k = Nodes(mat)
    out = k.n("OutputMaterial")
    if what == "normal":
        s = k.n("BsdfDiffuse")
        k.put(s.outputs[0], out.inputs[0])
        return
    e = k.n("Emission")
    k.put(e.outputs[0], out.inputs[0])
    if what == "rough":
        e.inputs[0].default_value = (0.95, 0, 0, 1)
        return
    g = k.n("NewGeometry")
    z = k.n("SeparateXYZ")
    k.put(g.outputs["Normal"], z.inputs[0])
    up = z.outputs[2]
    if BALLS:
        up = k.math("ADD", k.math("MULTIPLY", ball(k, g), 0.95), k.math("MULTIPLY", up, 0.16))
    hand = k.noise(2.6, 1.5, (0.7, 0.7, 1.8))  # where the brush changed its tone
    wob = k.math("MULTIPLY", hand, 0.55)
    c = k.mix(lin(under), lin(body), k.range(k.math("ADD", up, wob), -0.28, 0.12))
    c = k.mix(c, lin(top), k.range(k.math("ADD", up, wob), *TOP))
    tone = k.range(k.noise(1.1, 1.0), 0.44, 0.56)
    c = k.mix(c, k.mix(lin("#e4e0ea"), lin("#fffaf0"), tone), 1.0, "MULTIPLY")
    c = k.mix(c, lin(edge), k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.520, 0.545), 0.70))
    if moss:
        grows = k.math("ADD", k.range(up, 0.45, 0.95, 0.0, 0.55), k.math("MULTIPLY", k.noise(0.75, 1.0), 0.80))
        green = k.mix(lin(moss), lin(mosslit), k.range(k.noise(3.0, 1.5), 0.47, 0.57))
        c = k.mix(c, green, k.range(grows, 0.985, 1.01))
    if HIGH:
        p = k.n("SeparateXYZ")
        k.put(g.outputs["Position"], p.inputs[0])
        c = k.mix(c, k.mix(lin("#9fa9c4"), lin("#ffffff"), k.range(p.outputs[2], *HIGH)), 1.0, "MULTIPLY")
    shade = k.math("MULTIPLY", k.range(k.ao(0.35), 0.15, 0.95, 0.55, 1.0), k.range(k.ao(1.4), 0.1, 0.9, 0.62, 1.0))
    m = k.n("CombineColor")
    for i in range(3):
        k.put(k.math("POWER", shade, (1.25, 1.1, 0.72)[i]), m.inputs[i])  # shade leans to violet
    k.put(k.mix(c, m.outputs[0], 1.0, "MULTIPLY"), e.inputs[0])


sculpt.paint = paint


def plain(v, n):
    return 0.0


def worn(v, n):
    return 0.035 * sculpt.noise.noise(v * 0.9) - 0.02 * max(0, 1 - abs(sculpt.noise.noise(v * 1.1 + sculpt.Vector((3, 8, 1)))) * 12)
