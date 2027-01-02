"""The Hunger as long as it has no body of its own: the one monster of the Long Hunger (docs/schemes.md), painted by hand in his colours: a black hide that is torn open over
the ribs and burns in there, a crown and spines of red horn, a throat of ember. Body, bones and clips are the Pack Alpha's; what he wore
of cloth is gone. A small accent at the tail and the ears is his player's."""
import math

import numpy as np

import brush
import paint
from beasts_brush import flames, painted, tile
from beasts_flies import both
from brush import mix, norm, step
from wolf_hunger import COLD, DEEP, EMBER, HIDE, NIGHT, RED, fire

LIGHT = "#ffd0a0"
EYE, LOOK = np.array((0.612, 0.070, 0.716)), np.array((0.74, 0.60, 0.30))
# where the hide is torn: three long wounds along the ribs, (x, z) above and below
RENTS = (((0.120, 0.755), (0.030, 0.500)), ((0.020, 0.725), (-0.055, 0.490)), ((-0.080, 0.670), (-0.135, 0.490)))
# a comb of horn along his back: root, way, length, thick, bone
COMB = ((0.350, 0.860, 0.22, 0.040, "neck"), (0.215, 0.905, 0.36, 0.052, "chest"), (0.065, 0.860, 0.44, 0.058, "chest"), (-0.085, 0.745, 0.37, 0.050, "chest"),
        (-0.215, 0.680, 0.27, 0.040, "body"), (-0.335, 0.645, 0.17, 0.030, "body"))
# his mane: few, long and dark; it leaves the flank free
MANE = []
for x, z, l, w, bone in ((0.17, 0.925, 0.36, 0.23, "mane"), (0.05, 0.895, 0.40, 0.24, "mane2"), (-0.10, 0.800, 0.34, 0.21, "mane2")):
    MANE += [((x, 0.085, z - 0.050), (-1, 0.22, 0.02), l, w, (0.3, 0.75, 1), bone), ((x + 0.01, 0, z - 0.02), (-1, 0, 0.16), l * 1.1, w, (0.4, 0, 1), bone)]
MANE.append(((0.17, 0.165, 0.800), (-1, 0.30, -0.35), 0.28, 0.20, (0.1, 1, 0.45), "mane"))


def seg(x, z, a, b):
    """(how far from the line a to b, how far along it)."""
    a, b = np.array(a), np.array(b)
    d = b - a
    k = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(x - a[0] - k * d[0], z - a[1] - k * d[1]), k


def rents(P):
    """0 on whole hide to 1 in the middle of a wound."""
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    w = np.zeros(len(P), np.float32)
    for a, b in RENTS:
        d, k = seg(x + 0.010 * np.sin(z * 60), z, a, b)
        w = np.maximum(w, 1 - d / (0.030 * np.sin(np.pi * np.clip(k, 0.06, 0.94)) + 0.003))
    return np.clip(w, 0, 1) * step(0.06, 0.09, y)


def hide(c):
    P = c.P
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    t = lambda col: tile(col, c.n)
    wob = 0.016 * np.sin(x * 19) + 0.010 * np.sin(x * 43 + y * 30)
    a = mix(t(HIDE), t("#2c2c36"), step(0.58, 0.72, z + wob))                                   # the sky on his back
    a = mix(a, t("#3b1118"), step(0.47, 0.39, z + wob) * step(0.27, 0.33, z) * 0.9)             # red from below
    a = mix(a, t(NIGHT), step(0.24, 0.12, z + wob))
    a = mix(a, t(DEEP), step(0.085, 0.045, z + wob * 0.5) * 0.85)
    H = step(0.44, 0.50, x) * step(0.54, 0.58, z)
    f = mix(t("#17121b"), t("#33333e"), step(0.70, 0.75, z))
    brow = step(0.018, 0.009, np.abs(y - 0.020 - 0.20 * np.clip(0.66 - x, 0, 1))) * step(0.70, 0.72, z) * step(0.74, 0.70, x)
    cheek = step(0.690, 0.672, z + 0.20 * (x - 0.60)) * step(0.032, 0.048, y) * step(0.53, 0.57, x)
    f = mix(f, mix(t(DEEP), t(RED), step(0.56, 0.66, x + 0.03 * np.sin(z * 90))), np.maximum(brow, cheek))
    a = mix(a, f, H)
    a = mix(a, t("#a3141a"), step(0.608, 0.596, z) * step(0.57, 0.60, x) * step(0.535, 0.55, z) * H)   # the throat
    scar = np.abs(x - 0.600 - 0.22 * np.abs(z - 0.735) - 0.006 * np.sin(z * 70)) + 0.5 * np.maximum(0, np.abs(z - 0.735) - 0.055)
    scar = step(0.012, 0.005, scar) * step(0.0, -0.01, P[:, 1]) * step(0.04, 0.055, y)           # over the eye that was put out
    a = mix(a, t(EMBER), scar)
    a = mix(a, t("#050306"), step(0.836, 0.845, x) * step(0.630, 0.636, z))
    a = mix(a, t(NIGHT), step(0.050, 0.034, np.linalg.norm(np.column_stack([x, y, z]) - EYE, axis=1)))
    ear = step(0.10, 0.115, y) * step(0.775, 0.79, z) * step(0.50, 0.48, x)
    tip = ear * step(0.160, 0.172, y)
    a = mix(a, t(NIGHT), ear)
    a = mix(a, tile((0.55, 0.55, 0.55), c.n), tip)
    d = paint.plain(c, a, 0.9, 0.0, 0.0, edgy=0.5)
    d["team"][:] = tip
    return d


def torn(old, skin, locks, where=None, **k):
    """The locks of his coat over the hide, and the wounds over the locks."""
    s = old(hide, locks, where, **dict(k, root=0.55, tip=1.75))

    def both_(c):
        d = s(c)
        w = rents(c.P)
        lit = mix(mix(tile("#5a0a10", c.n), tile(RED, c.n), step(0.18, 0.40, w)), tile(EMBER, c.n), step(0.52, 0.72, w))
        lit = mix(lit, tile(LIGHT, c.n), step(0.88, 1.0, w))
        on = step(0.02, 0.10, w)
        d["col"] = mix(d["col"], lit, on)
        d["edgy"] = d["edgy"] * (1 - on)
        d["emit"] = np.maximum(d["emit"], 0.9 * step(0.30, 0.60, w))
        return d
    return both_


def along(p, skin, *a):
    """A skin that runs along a part of this length."""
    p.skins = [skin(float(p.hi.q[:, 0].max()), *a)] * max(len(p.skins), 1)
    return p


def horned(long, at=(0.10, 0.34, 0.78, 0.92), rings=8):
    """Horn that is black where it breaks out of him, red, and ember at the point."""
    def s(c):
        k = np.clip(c.q[:, 0] / long, 0, 1)
        q = k + 0.03 * np.sin(c.q[:, 1] * 9 + k * 7)
        a = mix(tile("#17080c", c.n), tile(DEEP, c.n), step(at[0] * 0.4, at[0] * 1.5, q))
        a = mix(a, tile(RED, c.n), step(at[1] - 0.10, at[1] + 0.10, q))
        a = mix(a, tile(EMBER, c.n), step(at[2], at[3], q))
        ring = np.abs(((k * rings) % 1) - 0.5) * 2
        a = a * (1 - 0.30 * step(0.74, 0.95, ring) * step(0.85, 0.65, k))[:, None]
        under = step(0.0, -0.6, c.N[:, 2]) * (1 - step(at[2], at[3], q))
        a = mix(a, tile("#3c0910", c.n), under * 0.6)
        return paint.plain(c, a, 0.5, edge=RED, edgy=0.12)      # more, and the edge light takes the whole of a thin horn
    return s


def tooth(long):
    return lambda c: bone(c, np.clip(c.q[:, 0] / long, 0, 1))


def bone(c, k):
    return paint.plain(c, mix(tile("#7a1214", c.n), tile("#ffe2cc", c.n), step(0.06, 0.34, k)), 0.5, edgy=0.5)


def claw(long):
    return lambda c: nail(c, np.clip(c.q[:, 0] / long, 0, 1))


def nail(c, k):
    return paint.plain(c, mix(tile(DEEP, c.n), mix(tile(RED, c.n), tile(EMBER, c.n), step(0.70, 0.85, k)), step(0.05, 0.25, k)), 0.5, edgy=0.5)


def maw(c):
    """The under jaw: black outside, inside it burns toward the throat."""
    P = c.P
    inside = step(0.574, 0.582, P[:, 2] - 0.10 * (0.70 - P[:, 0])) * step(0.050, 0.040, np.abs(P[:, 1]))
    fire_ = mix(tile("#b3161c", c.n), tile(EMBER, c.n), step(0.70, 0.60, P[:, 0]))
    d = paint.plain(c, mix(mix(tile("#17121b", c.n), tile(DEEP, c.n), step(0.66, 0.78, P[:, 0])), fire_, inside), 0.9, 0.0, 0.0, edgy=0.5)
    d["emit"] = (inside * (0.45 + 0.45 * step(0.70, 0.60, P[:, 0]))).astype(np.float32)
    return d


def hunger_alpha(textures=True):
    from beasts_kit import horn
    from beasts_brush import glare
    from shapes import ball
    brush.TONES[:] = [0.045, 0.86]
    m = painted("pack_alpha", locked=torn, MANE=MANE)
    named = lambda p: [getattr(s, "__name__", "") for s in p.skins]
    gone = [p for p in m.parts if p.bone == "neck" and p.name != "ruff"]                        # rag, ring and the teeth on it
    m.parts = [p for p in m.parts if not any(p is g for g in gone)]
    hair = {"mane": fire(NIGHT, "#201b24", DEEP, (0.40, 0.60, 0.86, 0.97), lines=3), "ruff": fire(HIDE, "#3a1016", "#a3141c", (0.45, 0.6, 0.80, 0.92)), "cheek": fire(HIDE, DEEP, RED, (0.35, 0.5, 0.72, 0.85)),
            "ham": fire(HIDE, "#2a2831", "#4a101a", (0.3, 0.5, 0.80, 0.95)), "brush": fire(NIGHT, "#26222b", RED, (0.3, 0.5, 0.78, 0.9))}
    eyes = []
    for p in m.parts[1:]:
        b = p.bone if isinstance(p.bone, str) else ""
        if p.name in hair:
            p.skins = [hair[p.name]] * len(p.skins)
        elif b.startswith("crown"):
            along(p, horned, (0.14, 0.34, 0.80, 0.92), 5)
        elif b.startswith("paw"):
            along(p, claw)
        elif p.name == "horn":
            along(p, tooth)
        elif b == "head" and p.dens in (3.0, 4.0):
            eyes.append(p)
        elif b.startswith("jaw"):
            p.skins = [maw] * len(p.skins)
        elif b == "head":                                                                       # the old one's scar: painted on him instead
            eyes.append(p)
        elif b == "" and p.name not in hair and min(v[0] for v in p.lo.v) > 0.3:                # the under jaw
            p.skins = [maw] * len(p.skins)
    m.parts = [p for p in m.parts if not any(p is e for e in eyes)]
    look = dict(core="#fff2c0", rim="#ff5a2a", up=(0.45, -0.35, 1), high=0.90, wide=1.0)
    m.add(ball(0.0310, 8, 28, glare(EYE, LOOK, 0.0310, **look)).move(*EYE).on("head").set(dens=4.0, ghost=True))
    dead = EYE * (1, -1, 1)

    def coal(c):
        q = (c.P - dead) / 0.0285
        k = step(0.55, 0.20, np.hypot(q[:, 0], q[:, 2]))
        d = paint.plain(c, mix(tile("#1a0508", c.n), tile(RED, c.n), k), 0.6, 0.0, 0.0, edgy=0.0)
        d["emit"] = (k * 0.7).astype(np.float32)
        return d
    m.add(ball(0.0270, 8, 28, coal).move(*dead).on("head").set(dens=3.0, ghost=True))

    # the comb on his back, two rows that lean away from each other, the middle ones longest
    for i, (x, z, l, r, at) in enumerate(COMB):
        for s in (1, -1):
            lean = 0.34 + 0.06 * (i % 2)
            l1 = l * (1.0 if (i + (s > 0)) % 2 else 0.82)
            p = np.array((x - 0.02 * (s > 0), 0.040 * s, z - 0.045))
            q = [p, p + np.array((-0.16, lean * 0.55 * s, 0.52)) * l1, p + np.array((-0.62, lean * s, 0.92)) * l1]
            m.add(along(horn(q, r, None, (6, 5), (20, 34), rings=0.002, blunt=1.9), horned, (0.22, 0.50, 0.83, 0.95), 6).on(at).set(dens=1.1))
    # ribs that stand in the wounds
    for (a, b), l in zip(RENTS, (0.17, 0.16, 0.13)):
        p = np.array(((a[0] + b[0]) / 2 - 0.040, 0.175 if a[0] > 0.0 else 0.125, (a[1] + b[1]) / 2 + 0.035))
        m.add(both(along(horn([p - (0, 0.05, -0.02), p + (-0.02, 0.035, 0.0), p + (-0.045, 0.020, -l)], 0.016, None, (5, 4), (14, 20)), horned, (0.02, 0.10, 0.75, 0.9), 4).on("chest" if a[0] > 0 else "body")))
    # the neck he hid under the cloth
    NECK = [((0.43, 0.085, 0.815), (-1, 0.55, 0.20), 0.22, 0.13, (0.3, 0.7, 1), "neck"), ((0.40, 0.140, 0.735), (-1, 0.50, -0.25), 0.24, 0.14, (0.1, 1, 0.4), "neck"), ((0.40, 0.145, 0.650), (-0.9, 0.42, -0.60), 0.24, 0.14, (0.1, 1, 0), "neck"),
            ((0.30, 0.150, 0.770), (-1, 0.48, -0.10), 0.26, 0.16, (0.1, 1, 0.6), "neck"), ((0.28, 0.185, 0.670), (-1, 0.34, -0.50), 0.25, 0.15, (0.1, 1, 0.1), "neck")]
    m.add(flames(NECK, fire(NIGHT, "#2a1218", DEEP, (0.50, 0.68, 0.84, 0.96), lines=3), "ruff", seed=5))
    last = [p for p in m.parts if p.name == "brush"]
    for p in last:
        p.skins = [fire(NIGHT, "#22202a", "#8a8a8a", (0.3, 0.45, 0.50, 0.62), team=1.0)] * len(p.skins)
    m.name = "hunger_alpha"
    m.build(textures)
    return m
