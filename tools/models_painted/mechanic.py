"""The Mechanic, painted: cap and goggles, a beard like a fire, and a wrench as long as he is. What he is proud of: the wrench;
what is mended: his apron, with a square of other hide."""
import math

from humans_kit import *
from paint import cloth
from shapes import both, smooth, strap
import mechanic as hd
import mechanic_moves

RED = "#b0521f"


def beard():
    """A few thick locks that hang like flames, the longest in the middle, and a moustache of two."""
    rows = []
    for y, z, l, w, x in ((0.0, 0.985, 0.235, 0.085, 0.135), (0.050, 0.985, 0.205, 0.080, 0.118), (0.092, 0.992, 0.165, 0.070, 0.080), (0.108, 1.01, 0.120, 0.060, 0.035), (0.026, 1.000, 0.150, 0.075, 0.150)):
        rows.append(((x, y, z), (0.30 - 1.2 * y, 1.4 * y, -1), l, w, (1, 2.2 * y, 0.25), "head"))
    out = blades(rows, hair(RED, tip=1.45, root=0.62, vary=0.10), "beard", thick=0.5, bow=0.035)
    out += blades([((0.150, 0.006, 1.008), (0.05, 1, -0.42), 0.125, 0.052, (1, 0.25, 0.5), "head")], hair("#cf7430", tip=1.35, root=0.75, vary=0.05), "moustache", thick=0.6, bow=0.02)
    return out


def mechanic(textures=True):
    m = take("mechanic")
    under = next(p for p in m.parts if p.name == "beard")       # the clay stays as a dark ground for the locks
    gone = [p for p in m.parts if p.name == "lock"]
    m.parts = [p for p in m.parts if p not in gone]
    without(m, "moustache", "brace", "brace below", "brace joint", "boot strap", "tool", "flap", "hose", "belt bag")
    under.skins = [lambda c: paint.plain(c, "#6a3012", 0.9, edgy=0.0)]
    sack = next(p for p in m.parts if p.name == "sack")
    m.add(beard())
    at, out = spot(sack, (-1, -0.45, 0.35))
    m.add(bolted([(-0.085, -0.07), (0.075, -0.08), (0.085, 0.07), (-0.07, 0.08)], at, out, (0.1, 0.1, 1), onto=sack, turn=-11, col="#6e5130", thick=0.010).on("sack"))
    for y in (-0.085, 0.085):       # two belts hold it
        a = np.linspace(math.radians(70), math.radians(236), 12)
        o = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
        m.add(strap(np.array((-0.275, y, 0.69)) + o * (0.127, 1, 0.200), o, 0.040, 0.012, leather("#4a2c1b"), lo=8).on("sack").set(name="sack belt"))
    # cap and goggles can fly off
    m.bone("cap", (0.0, 0, 1.06), "head")
    for p in m.parts:
        if p.name in ("cap", "goggle"):
            p.on("cap")
        if p.name == "blanket" or p.name == "scarf":
            p.skins = [_louder(s) for s in p.skins]
        if p.name == "goggle strap":
            p.on("cap")
        if p.name == "wrench head":
            p.skins = [steel("#827c77", more=_gilt)]
        if p.name == "goggle":
            p.skins = [lambda c: lay(gold()(c), light("#d8fbff", "#12a2dc", by=lambda c: step(0.032, 0.004, c.q[:, 2]))(c), ((c.q[:, 2] < 0.030) & (c.q[:, 0] > 0)).astype(np.float32))]
    dye(m, {"cap": (0.50, 0.50, 0.58), "goggle strap": 0.9, "apron": (0.62, 0.66, 0.74), "clothes": (0.86, 0.90, 1.05), "sack": (0.74, 0.74, 0.70), "shaft": 0.8, "belt": 0.8, "sabaton": (0.55, 0.58, 0.66), "bracer": (0.65, 0.68, 0.74), "jaw": 1.1})
    mechanic_moves.more(m)
    swell(m, {"head": 1.20, "cap": (1.20, "head"), "hand.R": 1.30, "fore.L": 1.16, "jaw0": (1.16, "fore.L"), "jaw1": (1.16, "fore.L"), "jaw2": (1.16, "fore.L"), "flame": (1.16, "fore.L"), "tip": (1.16, "fore.L"),
              "foot.L": 1.20, "foot.R": 1.20, "pad.L": 1.16, "pad.R": 1.16, "wrench": 1.06})
    grow(m, {"wrench head": (1.22, 1.30, 1.16), "light": (1.35, 1.12, 1.35), "goggle": 1.12, "buckle": 1.25, "knee pad": 1.1, "collar": 1.15})
    m.info["look"] = {"head": 0.8}
    m.build(textures)
    return m


def _gilt(c, d):
    """The maker's pride: gilt at the neck, a line along its back, and jaws worn dark."""
    x, z = c.q[:, 0], c.q[:, 2]
    jaw = (x > 0.0) & (z > 0.665) & (z < 0.845) & (np.abs(c.N[:, 2]) + np.abs(c.N[:, 0]) > 0.5) & (np.abs(c.q[:, 1]) < 0.040)
    d["col"] = mix(d["col"], np.tile(rgb(IRON_MID), (c.n, 1)), jaw.astype(np.float32))
    line = np.abs(np.hypot(x + 0.02, z - 0.72) - 0.135) < 0.011
    return lay(d, gold()(c), ((z < 0.555) | (line & (x < 0.03))).astype(np.float32))


def _louder(skin):
    def f(c):
        d = skin(c)
        d["col"] = np.clip(d["col"] * (1 + 0.25 * d["team"])[:, None], 0, 1)
        return d
    return f
