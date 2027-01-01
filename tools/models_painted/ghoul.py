"""The Ghoul: what flies is its own winding sheet. The growth has stretched the shroud over its fingers and sails on it like a kite; the
corpse hangs below on what is left of its back and swings after, and a lamp on a short stalk searches the ground before it."""
from scipy.spatial import cKDTree

from blight_brush import *
from model import *

HEAD, JAW = V(0.20, 0, 0.90), V(0.25, 0, 0.84)
SH, EL, WR = V(0.06, 0.135, 0.84), V(0.10, 0.235, 0.655), V(0.235, 0.215, 0.515)
HIP, KNEE, ANKLE = V(-0.24, 0.06, 0.62), V(-0.27, 0.09, 0.41), V(-0.43, 0.095, 0.24)
ROOT, WRIST, TIP = V(-0.05, 0.07, 1.00), V(0.15, 0.48, 1.13), V(-0.06, 0.99, 1.03)
FINGERS = [TIP, V(-0.50, 0.83, 0.98), V(-0.69, 0.46, 0.93), V(-0.58, 0.10, 0.88)]      # where they end; the last is the root behind
STALK = [(0.02, 0.0, 1.02), (0.12, 0.03, 1.20), (0.36, 0.075, 1.255), (0.56, 0.11, 1.12)]
LAMP = V(0.63, 0.12, 0.92)


def lead(u):
    return spline(np.array([ROOT, (ROOT + WRIST) / 2 + (0.03, 0, 0.03), WRIST, (WRIST + TIP) / 2 + (0.02, 0.02, 0.03), TIP]), u)


def trail(u):
    """The hem: from finger to finger, drawn in between them, and torn."""
    at = np.array([0.0, 0.34, 0.68, 1.0])
    ends = np.array([FINGERS[3], FINGERS[2], FINGERS[1], FINGERS[0]])
    p = np.stack([np.interp(u, at, ends[:, i]) for i in range(3)], -1)
    k = np.zeros_like(u)
    for a, b in zip(at, at[1:]):
        t = np.clip((u - a) / (b - a), 0, 1)
        k += np.where((u >= a) & (u < b), np.sin(math.pi * t) ** 0.7, 0)
    torn = 0.13 * np.abs(((u * 8.5 + 0.3 * np.sin(u * 23)) % 2) - 1)
    return p + ((WRIST + ROOT) / 2 - p) * (0.17 * k + torn * (k > 0.05))[..., None]


def membrane(u, v):
    P = lead(u) * (1 - v)[..., None] + trail(u) * v[..., None]
    P[..., 2] += 0.075 * np.sin(math.pi * np.clip(v, 0, 1) ** 0.8) * np.sin(math.pi * np.clip(u * 0.9 + 0.08, 0, 1))
    return P


_U, _V = np.meshgrid(np.linspace(0, 1, 61), np.linspace(0, 1, 41), indexing="ij")
_TREE = cKDTree(membrane(_U, _V).reshape(-1, 3))


def uv_of(P):
    i = _TREE.query(P * (1, 1, 1) if P[:, 1].mean() > 0 else P * (1, -1, 1))[1]
    return _U.ravel()[i], _V.ravel()[i]


def wing():
    def who(P):
        u, v = uv_of(P)
        s = "L" if P[:, 1].mean() > 0 else "R"
        b = smooth((u - 0.34) / 0.30)
        h = smooth((v - 0.35) / 0.65) * 0.9 * smooth(u / 0.2)
        return {f"wing.{s}": (1 - b) * (1 - h * 0.7), f"tipw.{s}": b * (1 - h), f"hem.{s}": h * b + h * 0.7 * (1 - b)}

    def dyed(c):
        u, v = uv_of(c.P)
        n = c.noise(0.24, 2, 11)
        hem = step(0.80, 0.86, v + 0.10 * (n - 0.5))                                  # its edge has lain in the earth
        fold = np.abs(np.sin(u * 31 + 2.0 * n)) ** 3 * step(0.15, 0.6, v)
        a = tile(c, "#dccdb2") * (0.92 + 0.16 * n - 0.24 * fold)[:, None]                  # the winding sheet he was buried in
        a = mix(a, tile(c, "#a5845e"), step(0.56, 0.84, v + 0.26 * (n - 0.5)) * 0.9)     # drawn brown from below
        a = mix(a, tile(c, "#4d4034"), hem)
        mould_ = c.noise(0.13, 2, 23)
        a = mix(a, tile(c, "#8d8e78"), step(0.72, 0.76, mould_) * (1 - hem) * 0.85)
        under = c.q[:, 2] < -0.5
        d = plain(c, a * np.where(under, 0.66, 1.0)[:, None], 0.95, edge="#ddd3b4", edgy=0.45)
        return d
    out = []
    sheet_ = sheet(lambda u, v: membrane(1 - u, v), (17, 5), (120, 60), 0.014, dyed)
    out += both(sheet_.on(who).set(name="shroud wing", dens=1.0, through=0.35))

    def spar(c):
        t = np.clip(c.q[:, 0] / 0.9, 0, 1)
        return plain(c, mix(tile(c, "#341a6c"), tile(c, "#6a38b8"), step(0.1, 0.9, t)), 0.5, edge="#a078e8", edgy=0.6)
    up = V(0, 0, 0.018)
    out += both(limb([p + up for p in (ROOT - (0.02, 0.05, 0.02), (ROOT + WRIST) / 2 + (0.03, 0, 0.035), WRIST)], [0.056, 0.040, 0.034], (6, 4), (30, 60), spar).on(who).set(name="wing arm", soft=75, dens=0.9))
    for i, (u1, r) in enumerate(((1.0, 0.027), (0.68, 0.023), (0.34, 0.023))):
        end = FINGERS[i]
        mid = [membrane(np.array([[x]]), np.array([[y]]))[0, 0] for x, y in ((0.5 + (u1 - 0.5) * 0.5, 0.5 if i else 0.02), (0.5 + (u1 - 0.5) * 0.85, 0.8 if i else 0.0))]
        path = [WRIST, mid[0], mid[1], end + (end - mid[1]) * 0.10] if i else [WRIST, lead(np.array([0.72]))[0], lead(np.array([0.88]))[0], end + (-0.04, 0.03, -0.01)]
        out += both(limb([p + up for p in path], [r * 1.25, r, r * 0.8, 0.004], (5, 6), (24, 70), spar).on(who).set(name="wing finger", soft=75, dens=0.8))
    for top, low, name in ((WRIST, WR + (0.0, 0.0, 0.03), "hand"),):        # the strings he hangs by
        top, low = V(*top), V(*low)

        def tied(P, top=top, low=low, name=name):
            s = "L" if P[:, 1].mean() > 0 else "R"
            m_ = (1, 1 if s == "L" else -1, 1)
            t = np.clip(((P * m_ - top) @ (low - top)) / ((low - top) @ (low - top)), 0, 1)
            w = who(np.tile(top * m_, (len(P), 1)))
            return {**{k: x * (1 - t) for k, x in w.items()}, f"{name}.{s}": t}
        out += both(tight(top, low, 0.009, lambda c: plain(c, "#8a5ad8", 0.5, edgy=0.3)).on(tied).set(name="string", dens=0.5, ghost=True))
    a = WRIST + up
    out += both(spur([a, a + (0.10, 0.02, 0.05), a + (0.20, 0.0, 0.02)], [0.040, 0.030, 0.003], fang(), (5, 3)).on(who).set(name="wing claw", dens=0.9))
    return out


def body():
    c = Clay()
    c.ball((0.0, 0, 0.85), (0.135, 0.125, 0.115), "chest", 0.05)
    c.tube([(-0.02, 0, 0.84), (-0.13, 0, 0.74), (-0.22, 0, 0.655)], [0.10, 0.066, 0.072], "chest", 0.04)
    c.ball((-0.235, 0, 0.635), (0.075, 0.10, 0.072), "hips", 0.04)
    for j, t in enumerate((0.0, 0.055, 0.11)):
        w = 0.128 - 0.014 * j
        c.both("tube", [(-0.06 - t, w - 0.02, 0.885 - t), (0.02 - t, w + 0.006, 0.82 - t), (0.07 - t, 0.045, 0.755 - t)], [0.014, 0.019, 0.014], "chest", 0.013, fine=8)
    c.tube([(0.03, 0, 0.90), (0.11, 0, 0.92), (0.18, 0, 0.915)], [0.072, 0.054, 0.048], "chest", 0.03)
    c.both("ball", SH, 0.06, "arm.L", 0.03)
    c.both("tube", [SH, (SH + EL) / 2, EL], [0.050, 0.046, 0.036], "arm.L", 0.02)
    c.both("tube", [EL, EL * 0.6 + WR * 0.4, WR], [0.038, 0.050, 0.032], "fore.L", 0.018)
    c.both("tube", [WR, WR + (0.05, 0, -0.045)], [0.036, 0.044], "hand.L", 0.015)
    c.both("tube", [HIP, (HIP + KNEE) / 2 + (0.02, 0, 0), KNEE], [0.064, 0.056, 0.040], "thigh.L", 0.025)
    c.both("tube", [KNEE, (KNEE + ANKLE) / 2 + (-0.01, 0, 0.012), ANKLE], [0.040, 0.046, 0.028], "shin.L", 0.018)
    c.both("tube", [ANKLE, ANKLE + (-0.055, 0.004, -0.085), ANKLE + (-0.075, 0.008, -0.145)], [0.030, 0.034, 0.028], "foot.L", 0.016)
    c.dent = lambda P: -0.010 * (noise(P, 0.1, 2, 50) - 0.5)
    return c


def flesh(c):
    sick = [((-0.04, 0, 0.98), 0.17)]
    skin = hide("#7d8078", "#555853", "#a5a596", sick=sick, wounds=[((0.17, 0, 0.91), 0.035), ((-0.16, 0.05, 0.70), 0.045)], veins=0.0, rot=0.0, fold=0.2, size=0.9)
    out = [mould(c, 1700, 0.0075, skin, reach=0.022, bind=0.018).set(name="flesh")]
    palm = WR + (0.05, 0, -0.045)
    for y, l in ((0.030, 0.9), (0.0, 1.08), (-0.030, 0.95)):
        out += both(spur([palm + (-0.005, y, 0.005), palm + V(0.055, y * 1.8, -0.02) * l, palm + V(0.095, y * 2.1, -0.085) * l, palm + V(0.085, y * 2.0, -0.155) * l], [0.024, 0.021, 0.016, 0.002], fang(), (5, 4)).on("hand.L").set(name="finger", dens=0.9))
    for y in (-0.02, 0.006, 0.030):
        a = ANKLE + V(-0.075, y, -0.145)
        out += both(spur([a + (0, 0, 0.02), a + (-0.012, y * 0.4, -0.04), a + (0.004, y * 0.5, -0.085)], [0.018, 0.015, 0.002], fang(), (4, 2)).on("foot.L").set(name="toe"))
    return out


def hump():
    """Where the growth holds him: a knot over his shoulder blades, a few blades, the stalk with the lamp."""
    out = []
    c = Clay()
    c.ball((-0.06, 0, 0.99), (0.15, 0.12, 0.075), "chest", 0.03)
    c.both("tube", [(-0.05, 0.04, 1.0), ROOT + (0, 0.02, 0.01)], [0.06, 0.05], "chest", 0.03)
    c.tube([(-0.12, 0, 0.98), (-0.22, 0, 0.90), (-0.30, 0, 0.80)], [0.06, 0.045, 0.02], "chest", 0.03)

    def knot(c_):
        n = c_.noise(0.2, 2, 21)
        return plain(c_, mix(tile(c_, "#3a1d78"), tile(c_, "#6a36b8"), step(0.3, 0.7, n)), 0.5, edge="#b08af0", edgy=0.6)
    out.append(mould(c, 360, 0.0075, knot, reach=0.03).on("chest").set(name="knot", dens=0.9))
    for at, d, l, r in (((-0.10, 0.0, 1.03), (-0.9, 0.0, 1.0), 0.30, 0.055), ((-0.17, 0.045, 0.97), (-1, 0.5, 0.7), 0.22, 0.044), ((-0.17, -0.045, 0.97), (-1, -0.5, 0.7), 0.22, 0.044)):
        out.append(crystal(at, d, l, r, 5, int(l * 100), 0.4, growth(), 0.05, 0.05).on("chest").set(name="growth", dens=0.8))
    pts = np.array(STALK, float)

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 31)) - p, axis=1)) / 30 for p in P])
        b = smooth((t - 0.10) / 0.35)
        return {"chest": 1 - b, "stalk": b}

    def cane(c_):
        t = np.clip(c_.q[:, 0] / 0.6, 0, 1)
        return plain(c_, mix(tile(c_, "#3a1d78"), tile(c_, "#8048d4"), step(0.05, 0.9, t)), 0.5, edge="#b890f4", edgy=0.6)
    out.append(limb(pts, [0.050, 0.040, 0.030, 0.018], (5, 9), (28, 90), cane, up=(0, 1, 0)).on(who).set(name="stalk", soft=75, reach=0.02))
    out.append(limb([pts[-1], (pts[-1] + LAMP) / 2 + (0.012, 0, 0.01), LAMP + (0, 0, 0.045)], [0.018, 0.011, 0.012], (4, 3), (16, 20), cane).on("bud").set(name="thread", ghost=True))
    out.append(lamp(LAMP, 0.078))
    return out


def skull():
    """A long skull that is all mouth, hairless, the ears two torn flags of skin."""
    c, o = Clay(), V(0.265, 0, 0.945)
    c.ball(o + (-0.01, 0, 0.02), (0.115, 0.088, 0.085), "head", 0.03)
    c.tube([o + (0.02, 0, 0.0), o + (0.10, 0, -0.012), o + (0.155, 0, -0.03)], [0.07, 0.058, 0.045], "head", 0.03)
    c.tube([o + (0.045, -0.075, 0.045), o + (0.095, 0, 0.040), o + (0.045, 0.075, 0.045)], [0.022, 0.030, 0.022], "head", 0.016)
    c.both("tube", [o + (0.10, 0.050, -0.030), o + (0.03, 0.080, -0.028), o + (-0.04, 0.070, -0.01)], [0.017, 0.020, 0.014], "head", 0.014)
    c.both("ball", o + (0.088, 0.046, 0.010), (0.042, 0.032, 0.025), None, 0.012, cut=True)
    c.both("ball", o + (0.172, 0.014, -0.012), (0.018, 0.010, 0.014), None, 0.008, cut=True)
    bare = bone_face(o + (0.088, 0.046, 0.010), (0.050, 0.036, 0.028))
    out = [mould(c, 560, 0.0052, bare, reach=0.016).on("head").set(name="head", dens=1.4)]
    eye = ball(0.019, 8, 20, ember("#ffcf70", "#ff3c0a", 1.0, by=lambda c_: step(0.5, 0.95, c_.N[:, 0] * 0.7 + c_.N[:, 2] * 0.6)))
    out += both(eye.scale(0.8, 1.4, 0.7).rot("x", 20).move(*(o + (0.080, 0.046, 0.010))).on("head").set(name="eye", dens=2.4))
    out += both(spur([o + (-0.03, 0.062, 0.045), o + (-0.11, 0.125, 0.085), o + (-0.235, 0.165, 0.085)], [0.030, 0.032, 0.003], fang("#8f8a80", "#5f4f6e"), (5, 4), flat=0.4).on("head").set(name="ear", dens=0.9))
    j = Clay()
    j.both("tube", [o + (-0.03, 0.068, -0.040), o + (0.01, 0.070, -0.095), o + (0.10, 0.046, -0.120), o + (0.155, 0.0, -0.118)], [0.020, 0.027, 0.026, 0.028], "jaw", 0.016, fine=9)
    out.append(mould(j, 200, 0.0055, bone_face(None), reach=0.016).on("jaw").set(name="jaw", dens=1.1))
    low = [spur([o + (x, y, -0.105), o + (x + 0.016, y * 1.08, -0.045)], [0.0135, 0.003], fang("#d0c8b4"), (4, 2), (10, 8)) for x, y in ((0.158, 0.014), (0.158, -0.014), (0.118, 0.036), (0.118, -0.036))]
    top = [spur([o + (x, y, -0.050), o + (x + 0.008, y * 1.05, -0.050 - l)], [0.0140, 0.002], fang("#d0c8b4"), (4, 2), (10, 8)) for x, y, l in ((0.165, 0.024, 0.075), (0.165, -0.024, 0.075), (0.125, 0.046, 0.045), (0.125, -0.046, 0.045))]
    for group, b in ((low, "jaw"), (top, "head")):
        g = group[0]
        g.add(*group[1:])
        out.append(g.on(b).set(name="teeth"))
    out.append(ball(0.050, 5, 10, lambda c_: plain(c_, "#1a0d10", 0.6, edgy=0.1)).scale(1.7, 1.0, 0.7).move(*(o + (0.05, 0, -0.055))).on("head").set(name="maw", dens=0.3))
    out.append(spur([(0.08, 0, 0.905), (0.14, 0, 0.920), (0.19, 0, 0.920)], [0.022, 0.021, 0.014], fang(), (5, 2)).on("chest").set(name="neck bone", dens=0.6))
    return out


def rags():
    """What he was dressed in hangs from his hips, in the owner's colour, for who looks from the side."""
    def fn(u, v):
        s = (u - 0.5) * 2
        w = (0.155 + 0.080 * v) * (1 + 0.1 * np.cos(v * 8))
        tip = 1 - 0.28 * np.abs(((u * 3.0) % 1) * 2 - 1)
        return np.stack([-0.235 - 0.545 * v * tip, s * w, 0.715 - 0.15 * v * tip + 0.015 * np.cos(s * 4 + v * 5)], -1)

    def skin(c):
        d = plain(c, tile(c, "#9a9498") * (0.95 + 0.2 * c.noise(0.2, 2, 5))[:, None], 0.95, edgy=0.2)
        d["team"][:] = 1.0
        return d
    who = lambda P: (lambda t: {"hips": 1 - t, "tail": t})(smooth((-0.27 - P[:, 0]) / 0.14))
    out = [sheet(fn, (6, 6), (50, 70), 0.012, skin).on(who).set(name="rag", dens=0.9)]
    # and a scrap of the same round his neck, so that one shows from the front too
    a = np.linspace(0, TAU, 12, endpoint=False)
    o = np.stack([0 * a, np.cos(a), np.sin(a)], 1)
    out.append(strap(V(0.10, 0, 0.905) + o * (1, 0.078, 0.076) + np.stack([0.02 * np.sin(a), 0 * a, 0 * a], 1), o, 0.062, 0.016, skin, closed=True, lo=12, hi=60).on("chest").set(name="neckerchief", dens=0.9))

    def bib(u, v):
        s = (0.5 - u) * 2
        w = 0.082 * (1 - v) + 0.006
        return np.stack([0.118 + 0.035 * np.sin(v * 2.2) - 0.03 * s * s * (1 - v), s * w, 0.855 - 0.165 * v], -1)
    out.append(sheet(bib, (5, 5), (30, 40), 0.012, skin).on("chest").set(name="neckerchief", dens=0.9))
    return out


def ghoul(textures=True):
    m = Model("ghoul", "blight", ground=False)
    b = m.bone
    b("sail", (-0.05, 0, 1.02))                    # the growth and its wings: what flies
    b("chest", (-0.05, 0, 0.96), "sail")           # and what hangs from it
    b("hips", (-0.17, 0, 0.72), "chest")
    b("head", HEAD, "chest")
    b("jaw", JAW, "head")
    b("tip", (0.44, 0, 0.88), "head")
    b("arm.L", SH, "chest")
    b("fore.L", EL, "arm.L")
    b("hand.L", WR, "fore.L")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    b("tail", (-0.27, 0, 0.69), "hips")
    b("stalk", STALK[0], "chest")
    b("bud", STALK[3], "stalk")
    b("wing.L", ROOT, "sail")
    b("tipw.L", WRIST, "wing.L")
    b("hem.L", (-0.20, 0.45, 1.05), "wing.L")
    c = body()
    m.add(flesh(c), hump(), skull(), rags(), wing())
    import ghoul_moves
    ghoul_moves.clips(m)
    m.build(textures)
    return m
