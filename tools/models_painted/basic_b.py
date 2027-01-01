"""The Slinger: an old soldier whose growth stands up behind him like the arm of a catapult, with the light in its cup. He bends it
back with both hands and lets go: what flies is his own light, and another grows. The body is the Shambler's (models_hd_blight/basic.py)."""
import basic as hd
from blight_brush import *
from blight_shambler import hided, louder
from model import *

STALK = [(-0.07, 0, 0.70), (-0.19, 0.0, 0.84), (-0.32, 0.0, 1.00), (-0.39, 0.0, 1.20), (-0.34, 0.0, 1.38), (-0.22, 0.0, 1.49)]
CUP = V(-0.14, 0, 1.535)                            # the middle of the light
GROW = 1.28                                         # his head, beside the one in basic.py
O = V(0.175, 0, 0.915)


def stalk():
    pts = np.array(STALK, float)

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 41)) - p, axis=1)) / 40 for p in P])
        a, b, e = 1 - smooth((t - 0.06) / 0.22), smooth((t - 0.42) / 0.28), smooth((t - 0.90) / 0.10)
        return {"chest": a, "stalk1": (1 - a) * (1 - b), "stalk2": (1 - a) * b * (1 - e), "cup": (1 - a) * b * e}

    def cane(c):
        t = np.clip(c.q[:, 0] / 1.1, 0, 1)
        ring = step(0.30, 0.0, np.abs(np.sin(c.q[:, 0] * 24)))
        return plain(c, mix(tile(c, "#3a1d78"), tile(c, "#8048d4"), step(0.05, 0.9, t)) * (1 - 0.3 * ring)[:, None], 0.5, edge="#b890f4", edgy=0.6)
    out = [limb(pts, [0.088, 0.078, 0.066, 0.054, 0.046, 0.050], (6, 13), (40, 150), cane, up=(0, 1, 0)).on(who).set(name="arm of the sling", dens=1.0, reach=0.025, soft=75)]
    d = norm(CUP - pts[-1])
    x, y = norm(np.cross(d, (0, 1, 0))), V(0, 1, 0)
    for i in range(4):                                                               # four fingers hold the light
        a = TAU * i / 4 + 0.4
        o = x * math.cos(a) + y * math.sin(a)
        b0 = CUP - d * 0.085
        out.append(spur([b0 + o * 0.015, CUP + o * 0.100 - d * 0.035, CUP + o * 0.112 + d * 0.055, CUP + o * 0.075 + d * 0.130], [0.030, 0.032, 0.022, 0.003], growth(glow=0.3), (4, 4), (14, 26)).on("cup").set(name="cup finger", dens=0.8, ghost=True))
    glow = ball(0.084, 7, 30, ember("#fff4ff", "#9a3dff", 1.0, by=lambda c: 0.35 + 0.65 * step(-0.3, 0.7, c.N @ d)))
    out.append(glow.move(*CUP).on("bud").set(name="light", soft=80, ghost=True))
    return out


def dress(c):
    """A soldier's coat in the owner's colour, belted, and a net of spare lights at his hip."""
    out = []
    tear = lambda P, n, s: 0.035 * np.abs(((np.arctan2(P[:, 1], P[:, 0] + 0.01) * n + s) % 2) - 1)
    hole = lambda P: 0.075 - np.linalg.norm((P - (-0.12, 0, 0.75)) * (0.6, 1, 0.8), axis=1)
    reg = lambda P: np.maximum.reduce([0.345 + 1.8 * tear(P, 2.2, 0.5) - P[:, 2], P[:, 2] - 0.855, hole(P), np.abs(P[:, 1]) - 0.245 + 0.5 * tear(P, 5, 0)])
    pleat = lambda P: -0.010 * (1 - 2 * np.abs(np.sin(np.arctan2(P[:, 1], P[:, 0] + 0.01) * 4.5)) ** 0.7) * np.clip((0.80 - P[:, 2]) * 6, 0.05, 1)
    only = Clay()
    only.vols, only.dent = [v for v in c.vols if v.bone in ("hips", "chest", "arm.L", "arm.R", "thigh.L", "thigh.R", None)], c.dent

    def dye(c_):
        n = c_.noise(0.2, 2, 11)
        hem = step(-0.030, -0.014, c_.q[:, 0]) * (c_.P[:, 2] < 0.5)
        d = plain(c_, mix(tile(c_, "#aaa4a8"), tile(c_, "#6b6360"), hem) * (0.94 + 0.2 * n)[:, None], 0.95, edgy=0.2)
        d["team"][:] = 1.0
        return d
    p = drape(only, 0.034, reg, 820, 0.0062, dye, folds=pleat, reach=0.026, soft=60, inner=0.02, q=lambda P: np.column_stack([reg(P), P[:, 0], P[:, 1]]))
    p.bone = only.bind(0.03, ("hips", "chest", "arm.L", "arm.R", "thigh.L", "thigh.R"))
    out.append(p.set(name="coat", dens=1.0))
    P, Out = around(0.53, 0.118, 0.148, 14, -0.012, 0, tilt=lambda a: -0.015 * math.cos(a))
    leather_ = lambda c_: plain(c_, tile(c_, "#4a3428") * (0.9 + 0.25 * c_.noise(0.2, 2, 3))[:, None], 0.8, edge="#86654a", edgy=0.6)
    out.append(strap(P, Out, 0.050, 0.020, leather_, closed=True, lo=12, hi=70).on("hips").set(name="belt", dens=0.9))
    out.append(ball(0.075, 7, 24, leather_).scale(1.0, 0.85, 0.95).move(-0.10, -0.165, 0.455).on("hips").set(name="bag", dens=0.9))
    for x, y, z, r in ((-0.13, -0.165, 0.525, 0.042), (-0.065, -0.185, 0.515, 0.038), (-0.10, -0.125, 0.530, 0.034)):
        out.append(ball(r, 6, 20, ember("#f4dcff", "#9a3dff", 0.9, by=lambda c_: 0.4 + 0.6 * step(-0.2, 0.8, c_.N[:, 2]))).move(x, y, z).on("hips").set(name="spare", dens=0.9))
    return out


def hat():
    """A kettle hat, its brim wide as his shoulders: what one knows him by from above."""
    def iron(c):
        r = np.hypot(c.P[:, 0] - 0.145, c.P[:, 1])
        n = c.noise(0.2, 2, 9)
        a = mix(tile(c, "#5b5d66"), tile(c, "#70503c"), step(0.60, 0.68, n) * 0.75)
        d = plain(c, a, 0.5, 0.2, edge="#a9acb8", edgy=0.35)
        band = step(0.030, 0.024, np.abs(c.P[:, 1])) * (c.P[:, 2] > 0.985)                # a stripe of the owner's over the crown
        d["col"] = mix(d["col"], tile(c, "#aaa4a8"), band)
        d["team"] = np.maximum(d["team"], band)
        return d
    dome = [(0.030 + 0.118 * math.sin(a), 0.112 * math.cos(a) ** 0.8) for a in np.linspace(0, math.pi / 2 - 0.02, 7)]
    prof = [(0.0, 0.0), (0.004, 0.150), (0.000, 0.172), (0.014, 0.182), (0.026, 0.168), (0.030, 0.125)] + dome + [(0.1485, 0.0)]
    k = lathe(prof, 14, 72, iron, 0.0, "z").set(soft=60).rot("y", -21).rot("x", 7).move(0.118, 0.0, 0.965)
    out = [k.set(name="hat", dens=1.2)]
    out.append(crystal((0.10, 0.045, 1.075), (-0.5, 0.5, 1), 0.115, 0.030, 5, 3, 0.5, growth(), 0.05, 0.05).set(name="growth", dens=0.8))
    return out


def basic_b(textures=True):
    m = Model("basic_b", "blight")
    b = m.bone
    b("hips", (0, 0, 0.47))
    b("chest", (-0.01, 0, 0.56), "hips")
    b("head", hd.HEAD, "chest")
    b("jaw", (0.17, 0, 0.88), "head")
    b("stalk1", STALK[1], "chest")
    b("stalk2", STALK[3], "stalk1")
    b("cup", STALK[5], "stalk2")
    b("bud", tuple(CUP), "cup")
    b("tip", tuple(CUP), "cup")
    b("arm.L", hd.SH, "chest")
    b("fore.L", hd.EL, "arm.L")
    b("hand.L", hd.WR, "fore.L")
    b("thigh.L", hd.HIP, "hips")
    b("shin.L", hd.KNEE, "thigh.L")
    b("foot.L", hd.ANKLE, "shin.L")
    c = hd.body(0)
    heads, _, _ = hd.head(0)
    heads = [p for p in heads if p.name != "neck bone"]
    top = [p.on("head") for p in hat()]
    for p in heads + top:
        for g in (p.lo, p.hi):
            g.v = (g.v - hd.HEAD) * (GROW if p in heads else 1.26) + hd.HEAD
    m.add(hd.flesh(c, 0), heads, top, stalk(), dress(c))
    for p in m.parts:
        if p.name in ("teeth", "head"):
            p.skins = [pale(s) for s in p.skins]
        if p.name in ("flesh", "finger", "thumb", "toe", "head", "jaw"):
            p.skins = [hided(s, "#6f6a3e", dark=1.2 if p.name in ("head", "jaw") else 0.45) for s in p.skins]
        if p.name == "eye":
            p.skins = [louder(s, True) for s in p.skins]
    swell(m, {"hand.L": 1.34, "hand.R": 1.34, "foot.L": 1.22, "foot.R": 1.22})
    grow(m, {"eye": 1.5})
    import basic_b_moves
    basic_b_moves.clips(m)
    m.zoom = 1.12
    m.build(textures)
    return m
