"""How the painted pieces are coloured: light in two or three clear tones, tops warm, undersides cool, one light edge, no grain.
Shapes and baking are sculpt.py's."""
import sculpt
from sculpt import Nodes, bpy, kit, lin

sculpt.SOFT = 9
# top, body, under, edge, moss (or none), its light
ROCK = ("#a89d84", "#777674", "#4f5370", "#cdbf9f", "#5f8244", "#96ac54")
HEWN = ("#b3a98f", "#8b8577", "#62607a", "#dccfae", "#6a7f40", "#97a351")
TURF = ("#9fb058", "#759149", "#42694e", "#bccb6c", None, None)
LEAF = ("#86a854", "#5f8a4c", "#355f56", "#a9c068", None, None)
WOOD = ("#b3946a", "#86694f", "#54465e", "#d9bd8c", None, None)
BARK = ("#a58d6a", "#7a654f", "#4e4560", "#c9b083", "#64793f", "#8f9c50")
CAP = ("#a8765a", "#c2b292", "#6f6386", "#cfa583", None, None)
TOP = [0.70, 0.98]  # how far up a side looks that has the top's colour
ROUND = False  # bark: furrows that run away from the trunk's middle, x = y = 0
EVEN = False  # no patches on large flat tops
BANDS = ""  # sandstone: the colour of its other beds
PALE = []  # from which height to which a break shows, and its colour
HIGH = []  # from which height to which a piece grows lighter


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
    hand = k.noise(2.6, 1.5, (0.7, 0.7, 1.8))  # where the brush changed its tone
    wob = k.math("MULTIPLY", hand, 0.55)
    c = k.mix(lin(under), lin(body), k.range(k.math("ADD", up, wob), -0.28, 0.12))
    c = k.mix(c, lin(top), k.range(k.math("ADD", up, wob), *TOP))
    tone = k.range(k.noise(1.1, 1.0), *((0.20, 0.80) if EVEN else (0.44, 0.56)))
    c = k.mix(c, k.mix(lin("#e4e0ea"), lin("#fffaf0"), tone), 1.0, "MULTIPLY")
    c = k.mix(c, lin(edge), k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.520, 0.545), 0.70))
    if BANDS:
        q, v = k.n("SeparateXYZ"), k.n("CombineXYZ")
        k.put(g.outputs["Position"], q.inputs[0])
        k.put(k.math("SUBTRACT", q.outputs[2], k.math("MULTIPLY", k.noise(0.5, 1.0), 0.35)), v.inputs[2])
        t = k.n("TexNoise")
        k.put(v.outputs[0], t.inputs["Vector"])
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 1.7, 0.5
        c = k.mix(c, lin(BANDS), k.math("MULTIPLY", k.range(t.outputs[0], 0.50, 0.56), k.range(up, 0.45, 0.75, 0.75, 0.0)))
    if moss:
        # out of the joints, over a few large places, its edge soft, in one tone
        joint = k.math("MULTIPLY", k.range(k.ao(0.9), 0.45, 0.93, 1.0, 0.0), 0.60)
        grows = k.math("ADD", k.range(up, 0.30, 0.90, 0.0, 0.32), k.math("ADD", joint, k.math("MULTIPLY", k.noise(0.30, 0.0), 0.50)))
        c = k.mix(c, k.mix(lin(moss), lin(mosslit), k.range(up, 0.5, 1.0, 0.2, 0.75)), k.math("MULTIPLY", k.range(grows, 0.66, 0.84), 0.92))
    if ROUND:
        q = k.n("SeparateXYZ")
        k.put(g.outputs["Position"], q.inputs[0])
        x, y = q.outputs[0], q.outputs[1]
        flat = k.n("CombineXYZ")
        k.put(x, flat.inputs[0])
        k.put(y, flat.inputs[1])
        length = k.n("VectorMath", operation="LENGTH")
        k.put(flat.outputs[0], length.inputs[0])
        far = length.outputs["Value"]  # k.math would stop at 1
        v = k.n("CombineXYZ")
        k.put(k.math("DIVIDE", x, far), v.inputs[0])
        k.put(k.math("DIVIDE", y, far), v.inputs[1])
        k.put(k.math("ADD", k.math("DIVIDE", far, 30.0), k.math("DIVIDE", q.outputs[2], 30.0)), v.inputs[2])
        for scale, wide, dark in ((6.0, 0.034, "#74667e"),):  # few and broad
            t = k.n("TexNoise")
            k.put(v.outputs[0], t.inputs["Vector"])
            t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, 1.0
            off = k.math("ABSOLUTE", k.math("SUBTRACT", t.outputs[0], 0.5))
            off = k.math("ADD", off, k.range(far, 2.4, 4.0, 0.0, 0.06))  # thinner out on the roots, which have cords of their own
            c = k.mix(c, k.mix(lin(dark), lin("#ffffff"), k.range(off, wide * 0.4, wide)), 1.0, "MULTIPLY")
            c = k.mix(c, lin(top), k.math("MULTIPLY", k.math("SUBTRACT", k.range(off, wide, wide * 1.3), k.range(off, wide * 1.6, wide * 2.2)), 0.35))  # a light lip beside each
    if PALE:  # fresh wood where it broke
        q = k.n("SeparateXYZ")
        k.put(g.outputs["Position"], q.inputs[0])
        c = k.mix(c, lin(PALE[2]), k.math("MULTIPLY", k.range(k.math("ADD", q.outputs[2], k.math("MULTIPLY", k.noise(1.6, 1.0), 0.5)), PALE[0], PALE[1]), 0.75))
    if HIGH:
        p = k.n("SeparateXYZ")
        k.put(g.outputs["Position"], p.inputs[0])
        c = k.mix(c, k.mix(lin("#838cab"), lin("#ffffff"), k.range(p.outputs[2], *HIGH)), 1.0, "MULTIPLY")
    shade = k.math("MULTIPLY", k.range(k.ao(0.35), 0.15, 0.95, 0.38, 1.0), k.range(k.ao(1.4), 0.1, 0.9, 0.62, 1.0))
    m = k.n("CombineColor")
    for i in range(3):
        k.put(k.math("POWER", shade, (1.25, 1.1, 0.72)[i]), m.inputs[i])  # shade leans to violet
    k.put(k.mix(c, m.outputs[0], 1.0, "MULTIPLY"), e.inputs[0])


sculpt.paint = paint


def plain(v, n):
    return 0.0


def worn(v, n):
    return 0.035 * sculpt.noise.noise(v * 0.9) - 0.05 * max(0, 1 - abs(sculpt.noise.noise(v * 1.1 + sculpt.Vector((3, 8, 1)))) * 12)
