"""The Gravekite: somebody flew a kite in a graveyard, and it was made of what there was: one dead giant, arms spread, his own winding sheet sewn
over him, the bows of his tail out of other people's. It flew too well. Whoever held the string has never let go, and hangs there still."""
from scipy.spatial import cKDTree

from blight_bosses import *

Z = 2.30
NECK, END = V(0.74, 0, Z + 0.04), V(-1.30, 0, Z - 0.06)
SH, EL, WR = V(0.60, 0.13, Z + 0.06), V(0.52, 0.52, Z + 0.15), V(0.30, 0.86, Z + 0.13)
TIP = V(0.18, 0.95, Z + 0.10)
O = V(0.98, 0, Z + 0.05)                                 # the middle of his skull
LAMP = V(1.24, 0, Z - 0.02)
STALK = [O + V(-0.12, 0, 0.13), O + V(-0.10, 0, 0.36), O + V(0.08, 0, 0.48), O + V(0.24, 0, 0.38), O + V(0.27, 0, 0.20)]
TAIL = [END, V(-1.37, 0, Z - 0.34), V(-1.38, 0, Z - 0.74), V(-1.36, 0, Z - 1.14), V(-1.33, 0, Z - 1.50)]
TOP = V(0.10, 0, Z - 0.02)                               # where the string is tied
GRIP = V(-0.02, 0, 1.62)                                 # and where it is held


def lead(u):
    return spline(np.array([NECK + V(0.06, 0, 0), SH + V(0.05, 0, 0), EL + V(0.07, 0, 0), WR + V(0.05, 0.03, 0), TIP + V(-0.02, 0.02, 0)]), u)


def trail(u):
    """From the tail's root to the hand: three bays, drawn in, and torn."""
    at = np.array([0.0, 0.36, 0.70, 1.0])
    ends = np.array([END, V(-0.86, 0.40, Z + 0.00), V(-0.34, 0.70, Z + 0.05), TIP])
    p = np.stack([np.interp(u, at, ends[:, i]) for i in range(3)], -1)
    k = np.zeros_like(u)
    for a, b in zip(at, at[1:]):
        t = np.clip((u - a) / (b - a), 0, 1)
        k += np.where((u >= a) & (u < b), np.sin(math.pi * t) ** 0.8, 0)
    torn = 0.10 * np.abs(((u * 7.5 + 0.3 * np.sin(u * 19)) % 2) - 1)
    return p + (V(0.45, 0.25, Z) - p) * (0.15 * k + torn * (k > 0.05))[..., None]


def membrane(u, v):
    P = lead(u) * (1 - v)[..., None] + trail(u) * v[..., None]
    P[..., 2] += 0.13 * np.sin(math.pi * np.clip(v, 0, 1) ** 0.8) * np.sin(math.pi * np.clip(u * 0.85 + 0.06, 0, 1))
    return P


_U, _V = np.meshgrid(np.linspace(0, 1, 61), np.linspace(0, 1, 61), indexing="ij")
_M = membrane(_U, _V)
_TREE = cKDTree(_M.reshape(-1, 3))


def uv_of(P):
    i = _TREE.query(P * (1, np.where(P[:, 1].mean() > 0, 1, -1), 1))[1]
    return _U.ravel()[i], _V.ravel()[i]


def over(x, y, up=0.0):
    """A point of the upper side above (x, |y|)."""
    q = _M.reshape(-1, 3)
    return V(x, y, q[np.argmin((q[:, 0] - x) ** 2 + (q[:, 1] - abs(y)) ** 2)][2] + up)


def sails(P):
    """Who carries a point of the sheet or of what lies on it."""
    s = "L" if P[:, 1].mean() > 0 else "R"
    y = np.abs(P[:, 1])
    rear = smooth((-0.10 - P[:, 0]) / 0.80)
    out = smooth((y - 0.06) / 0.22)
    far = smooth((y - 0.42) / 0.26) * smooth((P[:, 0] + 0.45) / 0.35)
    flap = smooth((-0.15 - P[:, 0]) / 0.5) * smooth((y - 0.18) / 0.25) * (1 - far)
    w = {"sail": (1 - out) * (1 - rear), "back": (1 - out) * rear + out * rear * (1 - flap) * (1 - far) * 0.5}
    w[f"hem.{s}"] = out * flap
    w[f"tipw.{s}"] = out * far
    w[f"wing.{s}"] = np.clip(1 - sum(w.values()), 0, 1)
    return w


PATCHES = [((0.55, 0.30), "#c9bda3"), ((0.10, 0.18), "#b3a68c"), ((0.16, 0.62), "#8a7f86"), ((-0.38, 0.38), "#c4b596"), ((-0.55, 0.06), "#857b66"), ((-1.0, 0.12), "#b9ab92"),
           ((0.50, -0.34), "#a89b84"), ((0.18, -0.58), "#c9bda3"), ((0.05, -0.16), "#8a7f86"), ((-0.36, -0.44), "#9d9279"), ((-0.62, -0.10), "#c0b293"), ((-0.95, -0.14), "#7f7480")]


def sewn(c):
    """Pieces of many winding sheets, big stitches between them, the growth coming through along the spine."""
    x, y = c.P[:, 0], c.P[:, 1]
    n = c.noise(0.30, 2, 11)
    d = np.stack([np.hypot(x - a, (y - b)) + 0.05 * (n - 0.5) for (a, b), _ in PATCHES], 1)
    o = np.argsort(d, 1)
    first, second = np.take_along_axis(d, o[:, :1], 1)[:, 0], np.take_along_axis(d, o[:, 1:2], 1)[:, 0]
    cols = np.array([rgb(k) for _, k in PATCHES])
    a = cols[o[:, 0]]
    along = np.sin((x * 0.8 + y * 0.6 + 0.3 * o[:, 0]) * 62)
    a = a * (0.90 + 0.18 * n + 0.05 * np.sin((x * (1 + o[:, 0] % 3) + y * (2 - o[:, 0] % 2)) * 30))[:, None]
    gap = second - first
    a = mix(a, tile(c, "#4a3b3a"), step(0.030, 0.012, gap))
    a = mix(a, tile(c, "#e2d8c2"), step(0.085, 0.070, gap) * step(0.35, 0.6, along))
    u, v = uv_of(c.P)
    a = mix(a, tile(c, "#54463d"), step(0.86, 0.91, v + 0.10 * (n - 0.5)) * 0.9)
    a = mix(a, tile(c, "#5a3a86"), step(0.20, 0.06, np.abs(y) + 0.20 * (c.noise(0.18, 2, 5) - 0.5)) * step(0.5, 0.2, x) * 0.8)
    under = c.q[:, 2] < -0.5
    out = plain(c, a * np.where(under, 0.64, 1.0)[:, None], 0.95, edge="#e6dcc4", edgy=0.45)
    out["h"] += 0.012 * step(0.05, 0.02, gap)
    return out


def cloth():
    return both(sheet(lambda u, v: membrane(1 - u, v), (13, 8), (120, 120), 0.018, sewn).on(sails).set(name="shroud", dens=1.1, through=0.3))


def giant():
    """What the frame is: arms, spine, ribs."""
    old = bone_face(None, col="#b3aa96", shade="#756a5f")
    out = []
    k = Clay()
    up = V(0, 0, 0.045)
    k.both("ball", SH + up, 0.075, "wing.L", 0.03)
    k.both("tube", [SH + up, (SH + EL) / 2 + up, EL + up], [0.060, 0.044, 0.062], "wing.L", 0.02)
    k.both("ball", EL + up, 0.068, "tipw.L", 0.02)
    k.both("tube", [EL + up + V(0.022, 0, 0), (EL + WR) / 2 + up + V(0.045, 0, 0), WR + up], [0.040, 0.032, 0.040], "tipw.L", 0.015)
    k.both("tube", [EL + up + V(-0.030, 0, 0), (EL + WR) / 2 + up + V(-0.035, 0, 0), WR + up], [0.034, 0.028, 0.036], "tipw.L", 0.010)
    k.both("ball", WR + up, 0.058, "hand.L", 0.02)
    k.both("tube", [V(0.72, 0.03, Z + 0.09), V(0.68, 0.10, Z + 0.13), SH + up], [0.030, 0.034, 0.04], "sail", 0.02)
    out.append(mould(k, 900, 0.010, old, reach=0.03, bind=0.03).set(name="arms", dens=1.1))
    palm = WR + up + V(-0.05, 0.05, -0.01)
    k = Clay()
    k.both("tube", [WR + up, palm], [0.050, 0.064], "hand.L", 0.02, flat=((0, 0, 1), 0.5))
    out.append(mould(k, 260, 0.009, old, reach=0.03, bind=0.03).set(name="palm", dens=0.9))
    for a, l in ((62, 0.9), (88, 1.05), (114, 1.05), (140, 0.95), (185, 0.7)):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        o = palm + d * 0.035
        out += both(spur([o, o + d * 0.11 * l + V(0, 0, 0.02), o + d * 0.20 * l + V(0, 0, -0.01), o + d * 0.25 * l + V(0, 0, -0.10)], [0.028, 0.026, 0.021, 0.004], fang("#bdb39f", "#6d6257"), (5, 5)).on("hand.L").set(name="finger", dens=0.8))
    # the spine, each joint by itself
    for i in range(13):
        x = 0.66 - 0.155 * i
        r = 0.064 - 0.0022 * i
        z = Z + 0.085 + 0.015 * math.sin(i * 0.5) - 0.006 * i
        q = Clay()
        q.ball((x, 0, z), (r * 0.95, r * 1.25, r), None, 0.02)
        q.tube([(x, 0, z + 0.02), (x - 0.04, 0, z + 0.085), (x - 0.075, 0, z + 0.125)], [r * 0.6, r * 0.42, 0.010], None, 0.02)
        who = (lambda b: lambda P: {"sail": np.full(len(P), 1 - b), "back": np.full(len(P), b)})(float(smooth((-0.10 - x) / 0.8)))
        out.append(mould(q, 110, 0.009, old, reach=0.03).on(who).set(name="joint", dens=0.8))
    for i in range(5):
        x = 0.46 - 0.155 * i
        w = (0.30, 0.36, 0.36, 0.31, 0.22)[i]
        out += both(spur([(x, 0.03, Z + 0.10), (x - 0.03, w * 0.55, Z + 0.215), (x - 0.10, w * 0.98, over(x - 0.10, w * 0.98)[2] + 0.05), (x - 0.15, w * 1.12, over(x - 0.15, w * 1.12)[2] - 0.01)], [0.034, 0.034, 0.028, 0.010], fang("#b3aa96", "#756a5f"), (5, 5)).on(lambda P: (lambda s: {"sail": np.full(len(P), 0.55), s: np.full(len(P), 0.45)})("wing.L" if P[:, 1].mean() > 0 else "wing.R")).set(name="rib", dens=0.8))
    # lashings at shoulder and elbow
    for at, d, b in ((SH * 0.45 + EL * 0.55, norm(EL - SH), "wing.L"), (EL * 0.35 + WR * 0.65, norm(WR - EL), "tipw.L")):
        a_ = norm(np.cross(d, V(0, 0, 1)))
        b_ = np.cross(a_, d)
        t = TAU * np.arange(10) / 10
        ring = np.cos(t)[:, None] * a_ + np.sin(t)[:, None] * b_
        out += both(strap(at + up + V(0, 0, -0.015) + ring * 0.066, ring, 0.085, 0.026, hemp(turns=5), closed=True, lo=10, hi=40).on(b).set(name="lashing", dens=0.6))
    # the growth along the back
    for (x, y), d, l, r in (((0.52, 0.0), (-0.6, 0.0, 1.0), 0.30, 0.055), ((0.10, 0.05), (-0.7, 0.35, 1.0), 0.34, 0.060), ((-0.12, -0.05), (-0.8, -0.4, 1.0), 0.30, 0.052), ((-0.52, 0.02), (-0.9, 0.1, 0.9), 0.26, 0.044), ((-0.9, 0.0), (-1.0, 0.0, 0.7), 0.20, 0.036)):
        b = float(smooth((-0.10 - x) / 0.8))
        out.append(crystal((x, y, Z + 0.10), d, l, r, 5, int(l * 100), 0.4, growth(), 0.05, 0.05).on((lambda b: lambda P: {"sail": np.full(len(P), 1 - b), "back": np.full(len(P), b)})(b)).set(name="growth", dens=0.8))
    return out


def skull():
    """A giant's: heavy brow, a jaw that hangs open wider than a jaw can."""
    c, o = Clay(), O
    c.ball(o + (-0.06, 0, 0.055), (0.185, 0.155, 0.135), "head", 0.04)
    c.tube([o + (0.02, 0, -0.01), o + (0.13, 0, -0.04)], [0.10, 0.085], "head", 0.04)
    c.tube([o + (0.055, -0.13, 0.055), o + (0.145, 0, 0.045), o + (0.055, 0.13, 0.055)], [0.036, 0.050, 0.036], "head", 0.025)
    c.both("tube", [o + (0.13, 0.080, -0.055), o + (0.02, 0.140, -0.055), o + (-0.09, 0.125, -0.02)], [0.030, 0.036, 0.024], "head", 0.02)
    sock = o + V(0.122, 0.070, 0.000)
    c.both("ball", sock, (0.075, 0.054, 0.046), None, 0.015, cut=True)
    c.both("tube", [o + (0.215, 0.014, -0.030), o + (0.17, 0.022, -0.065)], [0.014, 0.022], None, 0.01, cut=True)
    out = [mould(c, 900, 0.009, bone_face(sock, (0.084, 0.058, 0.050), "#b9b09c", "#786d61"), reach=0.03).on("head").set(name="head", dens=1.5)]
    eye = ball(0.032, 8, 20, ember("#fff0ff", "#b04cff", 1.0))
    out += both(eye.scale(0.8, 1.2, 0.8).move(*(sock + (-0.010, 0, 0.0))).on("head").set(name="eye", dens=1.6))
    j = Clay()
    j.both("tube", [o + (-0.06, 0.120, -0.07), o + (-0.02, 0.118, -0.19), o + (0.09, 0.080, -0.235), o + (0.165, 0.0, -0.235)], [0.034, 0.042, 0.042, 0.050], "jaw", 0.025, fine=9)
    out.append(mould(j, 340, 0.009, bone_face(None, col="#b9b09c", shade="#786d61"), reach=0.03).on("jaw").set(name="jaw", dens=1.1))
    fan = lambda b, z, l, n, r, x0: [spur([o + (x0 + r * math.cos(a), 0.105 * math.sin(a), z), o + (x0 + (r + 0.012) * math.cos(a), 0.110 * math.sin(a), z + l * (1 - 0.3 * abs(math.sin(a * 2.3))))], [0.022, 0.006], fang("#d8cfba"), (4, 2), (10, 8)) for a in np.radians(np.linspace(-64, 64, n))]
    for b, g in (("head", fan("head", -0.085, -0.075, 8, 0.17, 0.0)), ("jaw", fan("jaw", -0.200, 0.070, 7, 0.155, 0.0))):
        p = g[0]
        p.add(*g[1:])
        out.append(p.on(b).set(name="teeth", dens=1.0))
    out.append(ball(0.085, 6, 12, lambda c_: plain(c_, "#1a0d10", 0.6, edgy=0.1)).scale(1.4, 1.1, 0.8).move(*(o + (0.02, 0, -0.10))).on("head").set(name="maw", dens=0.3))
    for s in (1, -1):                                                                     # the growth holds his jaw
        out.append(spur([o + (-0.05, 0.13 * s, -0.02), o + (-0.02, 0.165 * s, -0.11), o + (0.03, 0.14 * s, -0.20)], [0.030, 0.028, 0.006], growth(glow=0.3), (5, 4)).on("jaw").set(name="tendon", dens=0.6))
    pts = np.array(STALK)

    def who(P):
        b = smooth((P[:, 0] - (O[0] - 0.06)) / 0.16)
        return {"stalk1": 1 - b, "stalk2": b}

    def cane(c):
        ringed = step(0.30, 0.0, np.abs(np.sin(c.q[:, 0] * 18)))
        return plain(c, mix(tile(c, "#3a1d78"), tile(c, "#7540c4"), step(0.05, 0.8, c.q[:, 0])) * (1 - 0.3 * ringed)[:, None], 0.5, edge="#b890f4", edgy=0.6)
    out.append(limb(pts, [0.080, 0.066, 0.050, 0.036, 0.020], (7, 11), (30, 110), cane, up=(0, 1, 0)).on(who).set(name="stalk", dens=1.0, soft=70))
    out.append(tight(pts[-1] + (0, 0, 0.01), LAMP + (0, 0, 0.08), 0.014, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.4, ghost=True))
    out += lamp(LAMP, 0.110, "bud")
    return out


def tail():
    """Bows cut from winding sheets, and a stone to keep it straight."""
    pts = np.array(TAIL)

    def who(P):
        t = (TAIL[0][2] - P[:, 2]) / 0.38
        w = {f"tail{i + 1}": np.clip(1 - np.abs(t - i - 0.5), 0, 1) for i in range(4)}
        w["tail1"] = np.where(t < 0.5, 1.0, w["tail1"])
        w["tail4"] = np.where(t > 3.5, 1.0, w["tail4"])
        return w
    out = [limb(pts, [0.022] * 5, (5, 16), (16, 120), hemp(turns=40)).on(who).set(name="cord", dens=0.6)]
    for i, (col, dark, light) in enumerate((("#b9ab92", "#82745f", "#ddd1b8"), ("#7d6a86", "#54455f", "#a48fb0"), ("#a3977c", "#6f6450", "#c9bda0"), ("#75697c", "#4c4155", "#9a8ca4"))):
        at = spline(pts, np.array([0.16 + 0.235 * i]))[0]
        w = 0.30 - 0.022 * i
        skin = linen(col, dark, light, 0.035, along=2)
        for s in (1, -1):
            def wing_(u, v, s=s, at=at, w=w):
                y = 0.03 + w * v
                h = (u - 0.5) * (0.05 + 0.20 * v) * (1 - 0.18 * (v > 0.9) * np.abs(((u * 2) % 1) * 2 - 1))
                return np.stack([at[0] + 0.035 * np.sin(u * math.pi) * v + 0.03 * s * v, at[1] + s * y, at[2] + h + 0.05 * v], -1)
            out.append(sheet(wing_ if s > 0 else (lambda u, v, f=wing_: f(1 - u, v)), (4, 4), (30, 40), 0.020, skin).on(f"tail{i + 1}").set(name="bow", dens=0.8))
        out.append(ball(0.052, 6, 16, skin).scale(0.9, 1.1, 1.0).move(*at).on(f"tail{i + 1}").set(name="knot", dens=0.5))
    stone = lambda c: plain(c, mix(tile(c, "#6d6a72"), tile(c, "#97949a"), step(0.35, 0.6, c.noise(0.12, 2, 4) + 0.2 * c.N[:, 2])), 0.9, edge="#bdbabf", edgy=0.7)
    e = TAIL[-1]
    out.append(box(0.075, 0.095, 0.40, 0.014, stone).move(e[0], 0, e[2] - 0.19).on("tail4").set(name="cross", dens=0.9))
    out.append(box(0.073, 0.29, 0.090, 0.014, stone).move(e[0], 0, e[2] - 0.13).on("tail4").set(name="cross", dens=0.9))
    return out


def holder():
    """Small under it, in what is left of a coat, both hands at the string."""
    sh, el, wr = V(-0.06, 0.115, 1.26), V(0.00, 0.135, 1.44), V(-0.02, 0.030, 1.60)
    hip, kn, an = V(-0.08, 0.062, 0.86), V(-0.04, 0.085, 0.66), V(-0.12, 0.085, 0.45)
    k = Clay()
    k.ball((-0.08, 0, 1.17), (0.095, 0.115, 0.115), "holder", 0.04)
    k.tube([(-0.08, 0, 1.12), (-0.085, 0, 0.98), (-0.085, 0, 0.90)], [0.085, 0.07, 0.085], "holder", 0.04)
    k.tube([(-0.07, 0, 1.24), (-0.05, 0, 1.33)], [0.05, 0.035], "holder", 0.03)
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        k.tube([sh * m, el * m], [0.046, 0.038], f"harm.{s}", 0.02)
        k.tube([el * m, (el * 0.15 + wr * 0.85) * m], [0.040, 0.046], f"hfore.{s}", 0.02)
        k.tube([hip * m, kn * m], [0.056, 0.040], f"hleg.{s}", 0.03)
        k.tube([kn * m, an * m], [0.040, 0.034], f"hshin.{s}", 0.02)
    dark = linen("#4f4a5c", "#2e2a39", "#756f82", 0.04)

    def dressed(c):
        d = dark(c)
        b = plain(c, mix(tile(c, "#8f8472"), tile(c, "#c2b8a3"), step(0.2, 0.6, c.noise(0.08, 2, 4))), 0.8, edge="#e2d9c4", edgy=0.6)
        bare = step(0.72, 0.68, c.P[:, 2] + 0.03 * np.sin(np.arctan2(c.P[:, 1], c.P[:, 0]) * 6))
        d["col"] = mix(d["col"], b["col"], bare)
        belt = step(0.030, 0.022, np.abs(c.P[:, 2] - 0.945))
        d["col"] = mix(d["col"], tile(c, "#7a6044"), belt)
        return d
    out = [mould(k, 1000, 0.008, dressed, reach=0.03, bind=0.03).set(name="holder", dens=1.1)]
    bone = lambda c_: plain(c_, mix(tile(c_, "#8f8472"), tile(c_, "#c8beaa"), step(0.1, 0.5, c_.noise(0.06, 2, 4) + 0.3 * c_.N[:, 2])), 0.7, edge="#e2d9c4", edgy=0.7)
    for q, s, z in ((1, "L", 1.60), (-1, "R", 1.66)):
        f = Clay()
        f.ball((GRIP[0], 0.022 * q, z), (0.045, 0.046, 0.038), None, 0.02)
        for i in range(3):
            f.ball((GRIP[0] + 0.040, 0.016 * q, z - 0.024 + 0.024 * i), (0.022, 0.030, 0.014), None, 0.006)
        out.append(mould(f, 130, 0.006, bone, reach=0.02).on(f"hfore.{s}").set(name="fist", dens=0.9))
        foot = Clay()
        foot.tube([(-0.13, 0.085 * q, 0.44), (-0.08, 0.087 * q, 0.375), (-0.02, 0.09 * q, 0.345)], [0.030, 0.034, 0.020], None, 0.02)
        out.append(mould(foot, 110, 0.007, bone, reach=0.02).on(f"hshin.{s}").set(name="foot", dens=0.7))
    o = V(0.00, 0, 1.44)
    c = Clay()
    c.ball(o + (-0.02, 0, 0.02), (0.098, 0.080, 0.082), None, 0.02)
    c.ball(o + (0.045, 0, -0.045), (0.050, 0.050, 0.058), None, 0.03)
    sock = o + V(0.066, 0.034, 0.0)
    c.both("ball", sock, (0.036, 0.026, 0.026), None, 0.008, cut=True)
    out.append(mould(c, 420, 0.006, bone_face(sock, (0.042, 0.030, 0.030), "#c0b7a4", "#7d7263"), reach=0.02).move(-0.06, 0, -0.02).on("hhead").set(name="little head", dens=1.3))
    out += both(ball(0.014, 6, 14, ember("#fff0ff", "#b04cff", 1.0)).move(*(sock + (-0.066, 0, -0.02))).on("hhead").set(name="eye", dens=1.0))
    # a coat tail that flies
    def fn(u, v):
        a = math.radians(95) + math.radians(170) * u
        r = 0.085 + 0.07 * v
        return np.stack([-0.085 + r * np.cos(a) * 1.2 - 0.04 * v, r * np.sin(a) * 1.15, 0.94 - 0.33 * v * (1 - 0.2 * np.abs(((u * 3) % 1) * 2 - 1))], -1)
    out.append(sheet(lambda u, v: fn(1 - u, v), (8, 4), (60, 50), 0.016, dark).on(lambda P: (lambda t: {"holder": 1 - t, "hcoat": t})(smooth((0.93 - P[:, 2]) / 0.1))).set(name="coat", dens=0.8))
    # the string, with what is left of its length
    pts = [TOP, (TOP + GRIP) / 2 + V(0.02, 0, 0), GRIP + V(0.01, 0, 0.04), GRIP + V(0.01, 0, -0.12), GRIP + V(0.05, 0.02, -0.42), GRIP + V(0.02, 0.04, -0.75), GRIP + V(0.07, 0.03, -1.05)]
    out.append(limb(pts, [0.016] * 6 + [0.008], (5, 14), (14, 110), hemp(turns=50)).on(lambda P: (lambda t, e: {"string": (1 - t), "loose": t})(smooth((GRIP[2] - 0.05 - P[:, 2]) / 0.2), 0)).set(name="string", dens=0.6))
    return out


def lump():
    """What he brings up: a ball of rot, out of sight but for the spitting."""
    k = Clay()
    k.ball(O + V(0.10, 0, -0.14), (0.13, 0.12, 0.11), None, 0.05)
    for d in ((0.08, 0.06, 0.05), (0.02, -0.08, 0.04), (0.10, -0.03, -0.06), (-0.04, 0.05, -0.06)):
        k.ball(O + V(0.10, 0, -0.14) + V(*d), 0.065, None, 0.03)
    slime = lambda c: plain(c, mix(tile(c, "#3f4a26"), tile(c, "#74833a"), step(0.35, 0.6, c.noise(0.07, 2, 4) + 0.3 * c.N[:, 2])), 0.3, edge="#a9b860", edgy=0.7)
    return [mould(k, 260, 0.009, slime, reach=0.03).on("rock0").set(name="lump", dens=0.7)]


def gravekite(textures=True):
    m = Model("gravekite", "blight", size=2048, ground=False)
    m.zoom = 1.92
    b = m.bone
    b("sail", (0.10, 0, Z))
    b("back", (-0.20, 0, Z + 0.03), "sail")
    b("wing.L", tuple(SH), "sail")
    b("tipw.L", tuple(EL), "wing.L")
    b("hand.L", tuple(WR), "tipw.L")
    b("hem.L", (-0.30, 0.30, Z + 0.08), "wing.L")
    b("head", tuple(NECK + V(0.08, 0, 0.02)), "sail")
    b("jaw", tuple(O + V(-0.06, 0, -0.07)), "head")
    b("rock0", tuple(O + V(0.10, 0, -0.14)), "head")
    b("tip", tuple(O + V(0.20, 0, -0.10)), "head")
    b("stalk1", tuple(STALK[0]), "head")
    b("stalk2", tuple(STALK[1]), "stalk1")
    b("bud", tuple(STALK[-1]), "stalk2")
    for i in range(4):
        b(f"tail{i + 1}", tuple(TAIL[i]), f"tail{i}" if i else "back")
    b("string", tuple(TOP), "sail")
    b("loose", tuple(GRIP + V(0.01, 0, -0.06)), "string")
    b("holder", tuple(GRIP), "string")                # from the fists down
    b("harm.L", (-0.06, 0.115, 1.26), "holder")
    b("hfore.L", (0.00, 0.135, 1.44), "harm.L")
    b("hhead", (-0.05, 0, 1.33), "holder")
    b("hleg.L", (-0.08, 0.062, 0.87), "holder")
    b("hshin.L", (-0.04, 0.085, 0.66), "hleg.L")
    b("hcoat", (-0.10, 0, 0.94), "holder")
    m.add(cloth(), giant(), skull(), tail(), holder(), lump())
    import gravekite_moves
    gravekite_moves.clips(m)
    m.build(textures)
    return m
