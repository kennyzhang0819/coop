"""The Shepherd, Who Walks With the Pack (commander of the Beasts): lean, weathered, of no clear age, with a great mane nobody has combed
since the last thaw and a smile with a gap in it. A cloak of the shed hides of a dozen beasts, a collar of claws, a crook of antler with
a bell, and a pup that was to stay at home. What they are proud of: the pup. What is mended: everything else.
"""
from people_kit import *
from beasts_houses import ring_of
from model import Model
from paint import lay
import paint
import shepherd_moves
from scipy.spatial import cKDTree

RINGS = np.array([(0.00, 0.31, 0.39), (0.18, 0.265, 0.325), (0.34, 0.245, 0.300), (0.62, 0.285, 0.350), (0.85, 0.325, 0.415), (1.02, 0.295, 0.420), (1.14, 0.220, 0.340), (1.23, 0.165, 0.220), (1.28, 0.140, 0.170)])
SKIN = dict(base="#b58a6e", deep="#85614f", high="#dcb799", red="#bb7a62", lip="#96594b")
PUP = V(0.540, 0.400, 1.000)
BIG = 1.38      # the pup


def trunk(z, a, out=0.0):
    rx, ry = np.interp(z, RINGS[:, 0], RINGS[:, 1]), np.interp(z, RINGS[:, 0], RINGS[:, 2])
    c, s = np.cos(a), np.sin(a)
    k = (np.abs(c) ** 2.2 + np.abs(s) ** 2.2) ** (-1 / 2.2)
    return np.stack([(rx + out) * k * c - 0.02, (ry + out) * k * s, z], -1)


def _waist(P):
    k = step(0.22, 0.46, P[:, 2])
    return {"hips": 1 - k, "chest": k}


def bone_(tip="#d9cdb0", root="#7d6248", long=None):
    def s(t):
        k = t.q[:, 0] / max(np.ptp(t.q[:, 0]), 1e-6)
        a = mix(tile(root, t.n), tile("#b5a283", t.n), step(0.10, 0.28, k))
        a = mix(a, tile(tip, t.n), step(0.55, 0.72, k))
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.7)
    return s


def woven(a, b, n=9):
    """The owner's band with a cream zigzag."""
    def s(t):
        x, y = t.q[:, a], t.q[:, b]
        w = (y - y.min()) / np.ptp(y)
        zig = np.abs(w - 0.5 - 0.22 * (2 * np.abs((x * n) % 1 - 0.5) * 2 - 1))
        d = stuff("", team=1.0)(t)
        k = np.maximum(step(0.085, 0.060, zig), step(0.40, 0.43, np.abs(w - 0.5)))
        return lay(d, stuff("#b9a986")(t), k.astype(np.float32))
    return s


def shepherd(textures=True):
    m = Model("shepherd", "beasts", size=size())
    b = m.bone
    b("hips", (0, 0, 0.10))
    b("chest", (0, 0, 0.45), "hips")
    f = Face(m, wide=0.96, heavy=1.06, nose=1.0, hook=0.45, chin=0.98, lips=0.85, neck=0.120, eye=0.062, smile=0.72, hollow=0.35)
    o = f.at
    H = lambda x, y, z: o + V(x, y, z)

    def war(t, q, d):
        """Across the nose and both cheeks with two fingers; freckles round it."""
        x, y, z = q.T
        w = 0.5 * np.sin(y * 60) * 0.004
        band = step(0.0235, 0.0215, np.abs(z + 0.058 + 0.10 * y + w)) * step(0.178, 0.168, y) * step(0.03, 0.06, x)
        two = step(0.0090, 0.0070, np.abs(z + 0.104 + 0.10 * y + w)) * step(0.160, 0.150, y) * step(0.072, 0.080, y)
        k = np.maximum(band, two)
        d = lay(d, dab(t, 0.62), np.maximum(step(0.0275, 0.0250, np.abs(z + 0.058 + 0.10 * y + w)) * step(0.181, 0.177, y) * step(0.03, 0.06, x), k).astype(np.float32))      # its edge
        return lay(d, dab(t), k.astype(np.float32))
    face = flesh(f, **SKIN, age=0.40, more=war)
    m.add(f.parts(face, iris="#b87a2c", lid_rest=17, lash=0.6))

    # hair: back from the brow, heavy, one grey lock she calls Winter
    dark = hair(lambda P: mix(tile("#3d302b", len(P)), tile("#4d3d35", len(P)), step(1.55, 1.95, P[:, 2])), tip=1.45, root=0.58, vary=0.22)
    rnd = np.random.default_rng(12)
    back = []
    # from the brow up and back, then fuller and fuller down to the shoulders
    for lap, (n, x0, z0, up_, far, drop, w) in enumerate(((5, 0.190, 0.175, 0.230, 0.38, 0.10, 0.230), (6, 0.100, 0.215, 0.215, 0.46, -0.04, 0.260), (6, 0.000, 0.215, 0.160, 0.50, -0.22, 0.280))):
        for i in range(n):
            a = (i / (n - 1) * 2 - 1) * 1.42
            j, k = rnd.uniform(-0.04, 0.04), rnd.uniform(0.85, 1.2)
            p = H(x0 * math.cos(a * 0.9), 0.208 * math.sin(a), z0 - 0.080 * abs(a))
            o_ = V(0.35 * math.cos(a), math.sin(a), 0.7)
            s_ = math.sin(a)
            back.append(([p, p + V(-0.06, 0.07 * s_ + j * 0.3, up_ * (1 - 0.35 * abs(s_)) * k), p + V(-0.22 * k, 0.17 * s_ + j, (up_ * 0.80 + drop * 0.3) * (1 - 0.5 * abs(s_))), p + V(-far * k, 0.24 * s_ + 1.5 * j, drop - 0.16 * abs(s_))], w * rnd.uniform(0.85, 1.15), tuple(o_), "head"))
    side_ = []
    for lap, (n, r_, z0, l, w, bulge) in enumerate(((4, 0.215, 0.120, 0.50, 0.280, 0.11), (5, 0.235, 0.170, 0.62, 0.330, 0.17), (5, 0.215, 0.215, 0.70, 0.350, 0.22))):
        for s_ in (1, -1):
            for i in range(n):
                a = (1.62 + 0.10 * lap + i * 1.50 / n + rnd.uniform(-0.08, 0.08))
                c_, q_ = math.cos(a), math.sin(a) * s_
                p = H(-0.045 + r_ * c_, r_ * 0.93 * q_, z0 - 0.03 * i * 0.3)
                k = l * rnd.uniform(0.80, 1.18)
                side_.append(([p, p + V(c_ * bulge * 0.75, q_ * bulge * 0.85, -0.16 * k), p + V(c_ * bulge * 0.9 - 0.10, q_ * bulge * 1.55 + 0.05 * s_, -0.50 * k), p + V(c_ * bulge * 1.0 - 0.20, q_ * bulge * (1.9 + rnd.uniform(-0.2, 0.6)) + 0.08 * s_, -0.86 * k)], w * rnd.uniform(0.85, 1.15), (c_, q_, 0.15), "mane"))
    m.bones["mane"] = (tuple(H(-0.08, 0, 0.0)), "head")
    m.add(tufts(back, dark, "hair", seed=1, split=0.20, strands=7, lo=(7, 11), thick=0.30, taper=1.7, root=0.85))
    m.add(tufts(side_, dark, "mane", seed=2, split=0.16, strands=7, lo=(7, 11), thick=0.27, taper=1.7, root=0.9))
    m.add(tufts([([H(0.180, -0.050, 0.188), H(0.140, -0.075, 0.370), H(-0.030, -0.130, 0.430), H(-0.230, -0.190, 0.300)], 0.120, (0.3, -0.3, 0.9), "head")], hair("#b3a797", tip=1.35, root=0.6), "winter", seed=5, strands=4, lo=(7, 9), thick=0.5, taper=1.5))
    m.add(tufts([([H(0.150, 0.110, 0.165), H(0.215, 0.160, 0.140), H(0.205, 0.215, 0.060), H(0.165, 0.245, -0.040)], 0.058, (1, 0.3, 0.3), "head")], dark, "forelock", seed=9, strands=3, lo=(7, 8), thick=0.5, taper=1.5))
    # one lock over the far shoulder, tied three times
    T_ = spline(np.array([H(-0.020, 0.215, -0.030), H(0.030, 0.265, -0.190), V(0.215, 0.290, 1.330), V(0.350, 0.255, 1.130), V(0.395, 0.215, 0.930)]), np.linspace(0, 1, 13))
    for k, w_ in ((0, 0.105), (1, 0.085), (2, 0.085)):
        off = [V(0, 0, 0), V(0.012, 0.030, 0), V(0.010, -0.030, 0)][k]
        q = rows([([tuple(x + off * math.sin(math.pi * min(1, i / 10))) for i, x in enumerate(T_)], w_, (1, 0.3, 0.3), "mane")], dark, "tied lock", one=True, strands=5, seed=80 + k, lo=(8, 14), thick=0.75, taper=2.6, root=0.9)[0]
        q.bone = lambda P: (lambda h: {"mane": h, "chest": 1 - h})(step(1.26, 1.50, P[:, 2]))
        m.add(q)
    for i in (4, 7, 10):
        d = norm((T_[i + 1] - T_[i - 1])[None])[0]
        for j in (-1, 0, 1):
            a1 = norm(np.cross(d, V(0, 1, 0))[None])[0]
            a2 = np.cross(d, a1)
            R_ = 0.060 - 0.0035 * (i - 4)
            ring = [T_[i] + d * 0.018 * j + a1 * R_ * 0.9 * math.cos(a) + a2 * R_ * math.sin(a) for a in np.linspace(0, 2 * math.pi, 15)]
            m.add(limb(ring, [0.0115] * 15, (6, 14), (12, 50), stuff("", team=1.0, seed=j + 2)).on("chest" if i > 5 else "mane").set(name="tie"))
    for P, r_ in ((H(-0.090, 0.345, -0.120), 0.034), (H(-0.100, -0.370, -0.060), 0.036), (H(0.020, -0.190, 0.390), 0.028)):
        m.add(globe((r_, r_, r_), (9, 7), (26, 20), stuff("#6d5a34", 1.3, 0.6)).move(*P).on("mane").set(name="burr"))
        for i in range(12):
            z_, a = 1 - 2 * (i + 0.5) / 12, i * 2.4
            d = V(math.sqrt(1 - z_ * z_) * math.cos(a), math.sqrt(1 - z_ * z_) * math.sin(a), z_)
            m.add(limb([P + d * r_ * 0.7, P + d * r_ * 1.25, P + d * r_ * 1.65 + V(0, 0, 0.006)], [0.0075, 0.005, 0.002], (4, 3), (8, 10), stuff("#8f7a48")).on("mane").set(name="burr hook", dens=0.5))
    m.add(globe((0.262, 0.226, 0.235), (16, 10), (60, 40), stuff("#3a2c27")).move(*H(-0.070, 0, 0.100)).on("head").set(name="scalp"))
    brow = hair("#3a2c27", tip=1.25, root=0.7, vary=0.1)
    m.add(rows([([H(0.244, 0.024, 0.052), H(0.240, 0.085, 0.090), H(0.192, 0.158, 0.088), H(0.140, 0.210, 0.062)], 0.066, (1, 0.1, 0.25), "brow.L")], brow, "brow"))

    # the band, with what she found lying about: two tines and a tooth
    band = []
    for i in range(33):
        a = 2 * math.pi * i / 32
        band.append(H(-0.040 + 0.262 * math.cos(a), 0.232 * math.sin(a), 0.168 + 0.016 * math.cos(a)))
    m.add(limb(band, [(0.014, 0.034)] * 33, (8, 32), (24, 190), lambda t: woven(0, 1, 12)(_around(t, o)), up=(0, 0, 1)).on("head").set(name="band", dens=1.5))
    m.add(horn([H(0.238, 0, 0.180), H(0.262, 0, 0.150), H(0.258, 0, 0.095)], 0.026, bone_(), (8, 5), (26, 36), blunt=2.0).on("head").set(name="tooth", dens=1.4))
    m.add(horn([H(-0.045, 0.246, -0.080), H(-0.035, 0.262, -0.130), H(-0.020, 0.255, -0.180)], 0.018, bone_(), (7, 5), (20, 30), blunt=2.0).on("head").set(name="earring", dens=1.2, ghost=True))

    # a collar of claws and honey-coloured beads
    n = 11
    for i in range(n * 2 - 1):
        a = (i - n + 1) / (n - 1) * 1.02
        P = V(0.345 * math.cos(a) + 0.030, 0.400 * math.sin(a), 1.165 - 0.215 * math.cos(a) ** 3)
        o_ = norm(V(math.cos(a), math.sin(a), 0.35)[None])[0]
        if i % 2:
            m.add(globe((0.030, 0.033, 0.030), (10, 8), (30, 24), stuff("#b5762c", 1.45, 0.6)).move(*(P + o_ * 0.125)).on("chest").set(name="bead", dens=1.2))
        else:
            k = 1.25 - 0.45 * abs(a)
            m.add(horn([P + o_ * 0.120 + V(0, 0, 0.02), P + o_ * 0.155 + V(0, 0, -0.045 * k), P + o_ * 0.125 + V(0, 0, -0.125 * k)], 0.038 * (0.6 + 0.4 * k), bone_(), (8, 6), (24, 40), blunt=1.9).on("chest").set(name="claw", dens=1.3))
    cord = [V(0.345 * math.cos(a) + 0.030, 0.400 * math.sin(a), 1.168 - 0.215 * math.cos(a) ** 3) + norm(V(math.cos(a), math.sin(a), 0.35)[None])[0] * 0.115 for a in np.linspace(-1.35, 1.35, 31)]
    m.add(limb(cord, [0.0105] * 31, (6, 30), (12, 160), stuff("#54402f")).on("chest").set(name="claw cord"))

    # the body: leather, laced over a wool shirt
    def vest(t):
        x, y, z = t.P.T
        d = stuff("#57503f", 1.25, 0.68, size=0.16)(t)
        d = lay(d, stuff("#b3a78f", 1.12, 0.78)(t), step(0.062 + 0.16 * np.clip(z - 0.62, 0, 1), 0.050 + 0.16 * np.clip(z - 0.62, 0, 1), np.abs(y)) * (x > 0) * step(0.34, 0.36, z))
        w = 0.056 + 0.16 * np.clip(z - 0.62, 0, 1)
        seam = step(0.011, 0.007, np.abs(np.abs(y) - w - 0.028)) * (x > 0) * step(0.34, 0.36, z)
        d["col"] = mix(d["col"], tile("#3a261c", t.n), seam * 0.9).astype(np.float32)
        return lay(d, stuff("#453a30", 1.2, 0.7, size=0.14)(t), step(0.31, 0.29, z))
    m.add(loft(lambda u, v: trunk(1.28 * v, 2 * math.pi * u), (36, 20), (180, 150), vest).on(_waist).set(name="vest", soft=60))
    for i in range(4):
        z = 0.44 + 0.115 * i
        w = 0.085 + 0.16 * max(0, z - 0.62)
        for q in (1, -1):
            A = [trunk(z + 0.075 * k, (w * q * (1 - 2 * k)) / np.interp(z, RINGS[:, 0], RINGS[:, 1]), 0.016) for k in np.linspace(0, 1, 5)]
            m.add(limb(A, [0.0115] * 5, (6, 4), (14, 40), stuff("#c0ab80")).on(_waist).set(name="lace", ghost=True))
    belt = [trunk(0.285 - 0.02 * math.cos(a), a, 0.030) for a in np.linspace(0, 2 * math.pi, 41)]
    m.add(limb(belt, [(0.022, 0.066)] * 41, (8, 40), (26, 220), lambda t: woven(0, 1, 11)(_around(t, V(0, 0, 0.285))), up=(0, 0, 1)).on("hips").set(name="belt", dens=1.2))
    K = trunk(0.285, -0.42, 0.060)
    b("knot", tuple(K), "hips")
    m.add(globe((0.050, 0.062, 0.055), (10, 7), (30, 24), stuff("", team=1.0)).move(*K).on("knot").set(name="knot"))
    for dy, l in ((-0.020, 0.30), (0.040, 0.24)):
        m.add(sheet(lambda u, v, dy=dy, l=l: K + np.stack([0.030 + 0.03 * np.sin(v * 3), dy + (u - 0.5) * (0.075 + 0.045 * v) + 0.02 * v * np.sign(dy), -l * v], -1), (3, 5), (30, 60), 0.012, lambda t: lay(stuff("", team=1.0)(t), stuff("#b9a986")(t), step(0.80, 0.84, (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])))).on("knot").set(name="belt end", ghost=True))

    mantle(m)
    cloak(m)
    arms(m, face)
    props(m)
    n = len(m.parts)
    pup(m)
    at = PUP + V(-0.060, 0.020, -0.28)
    for q in m.parts[n:]:
        q.warp(lambda v: at + (v - at) * BIG)
    for k in ("pup", "pup head", "tongue", "ear.L", "ear.R"):
        m.bones[k] = (tuple(at + (V(*m.bones[k][0]) - at) * BIG), m.bones[k][1])
    shepherd_moves.clips(m)
    together(m).build(textures)
    return m


def lathe_ring(at, d, r, skin):
    from shapes import lathe
    return lathe([(-0.030, 0.0), (-0.030, r), (0.030, r * 0.95), (0.030, 0.0)], 12, 50, skin, 0.008).aim(tuple(d), (1, 0, 0), tuple(at))


def _around(t, o):
    """Lets a band's pattern run by the angle round the head or the waist, and up."""
    import copy
    c = copy.copy(t)
    q = t.P - o
    c.q = np.column_stack([np.arctan2(q[:, 1], q[:, 0] + 0.04) / math.pi, q[:, 2] - 0.018 * np.cos(np.arctan2(q[:, 1], q[:, 0])), t.q[:, 2]])
    return c


def mantle(m):
    """A whole winter of fur: three rows of it, cream at the throat."""
    m.bones["fur.L"], m.bones["fur.R"] = ((-0.05, 0.40, 1.16), "chest"), ((-0.05, -0.40, 1.16), "chest")
    def bones(P):
        k = step(0.18, 0.42, np.abs(P[:, 1]))
        return {"chest": 1 - k, "fur.L": k * (P[:, 1] > 0), "fur.R": k * (P[:, 1] <= 0)}
    under = lambda u, v: np.stack([(lambda a, k: np.cos(a) * (0.165 + 0.235 * k))(2 * np.pi * u, v ** 0.9) - 0.05, (lambda a, k: np.sin(a) * (0.180 + 0.500 * k))(2 * np.pi * u, v ** 0.9), 1.300 - 0.30 * v ** 1.8 - 0.06 * np.abs(np.cos(2 * np.pi * u)) * v], -1)
    m.add(sheet(lambda u, v: under(1 - u, v), (28, 6), (120, 50), 0.030, stuff("#4a362a")).on(bones).set(name="under fur"))
    tiers = ((1.00, 15, 0.400, 0.230, "#5a4a3e", 1.42), (0.70, 13, 0.360, 0.220, "#7a6450", 1.45), (0.38, 11, 0.300, 0.190, "#a08a70", 1.40), (0.10, 9, 0.230, 0.170, "#b8a68a", 1.30))
    for seed, (v, n, long, wide, col, tip) in enumerate(tiers):
        rnd = np.random.default_rng(seed + 4)
        items = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (seed % 2)) / n + rnd.uniform(-0.10, 0.10)
            p = under(np.array(a / (2 * math.pi)), np.array(v * 0.86))
            out = norm(V(math.cos(a) * 0.9, math.sin(a), 0.60 - 0.25 * v)[None])[0]
            side = V(-math.sin(a), math.cos(a), 0) * rnd.uniform(-0.09, 0.09)
            down = norm(V(math.cos(a) * (0.60 - 0.25 * v), math.sin(a) * (0.85 - 0.25 * v), -0.40 - 0.45 * v + rnd.uniform(-0.1, 0.1))[None])[0]
            l = long * rnd.uniform(0.70, 1.30)
            puff = 0.085 + 0.03 * rnd.random()
            items.append(([p + out * 0.005, p + down * l * 0.35 + out * puff, p + down * l * 0.72 + out * puff * 0.9 + side, p + down * l + out * 0.030 + side * 2], wide * rnd.uniform(0.75, 1.20), tuple(out), "chest"))
        for q in tufts(items, hair(col, tip=tip, root=0.48, vary=0.30), "fur", strands=6, seed=seed + 7, lo=(7, 7), thick=0.52, taper=1.3, root=0.85):
            q.bone = bones
            m.add(q)
    # the same round her hips, short
    for lap, (n, z0, long, col) in enumerate(((10, 0.235, 0.310, "#5a4a3e"), (9, 0.250, 0.220, "#8a735a"))):
        rnd = np.random.default_rng(40 + lap)
        items = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * lap) / n
            p = trunk(z0, a, 0.0)
            out = norm(V(math.cos(a), math.sin(a), 0.1)[None])[0]
            l = long * rnd.uniform(0.85, 1.2)
            items.append(([p, p + out * 0.055 + V(0, 0, -0.35 * l), p + out * 0.075 + V(0, 0, -0.7 * l), p + out * 0.065 + V(0, 0, -l)], 0.235, tuple(out), "hips"))
        m.add(tufts(items, hair(col, tip=1.40, root=0.50, vary=0.28), "hip fur", strands=5, seed=30 + lap, lo=(6, 5), thick=0.45, taper=1.4, root=0.85))


JOINTS = {"L": [V(-0.03, 0.490, 1.050), V(0.030, 0.700, 0.680), V(0.430, 0.500, 0.610)], "R": [V(-0.03, -0.490, 1.080), V(0.050, -0.760, 0.760), V(0.400, -0.610, 0.960)]}


def arms(m, face):
    def bare(t):
        n = paint.noise(t.P, 0.14, 2, 9)
        a = mix(tile(SKIN["deep"], t.n), tile(SKIN["base"], t.n), step(-0.40, 0.0, t.N[:, 2] + 0.4 * t.N[:, 0]))
        a = mix(a, tile(SKIN["high"], t.n), step(0.45, 0.68, t.N[:, 2] + 0.35 * t.N[:, 0] + 0.3 * (n - 0.5)))
        return paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.25)
    m.bare = bare
    for s, q in (("L", 1), ("R", -1)):
        S_, E, W = JOINTS[s]
        m.bones[f"arm.{s}"] = (tuple(S_), "chest")
        m.bones[f"fore.{s}"] = (tuple(E), f"arm.{s}")
        m.bones[f"hand.{s}"] = (tuple(W), f"fore.{s}")

        def painted(t, S_=S_, E=E):
            d = bare(t)
            k = (t.P - S_) @ (E - S_) / ((E - S_) @ (E - S_))
            ring = np.maximum(step(0.045, 0.036, np.abs(k - 0.62)), step(0.018, 0.012, np.abs(k - 0.72)))
            return lay(d, stuff("", team=1.0)(t), ring.astype(np.float32))
        m.add(limb([S_ + (0, -0.05 * q, 0.02), S_ * 0.6 + E * 0.4 + (0.02, 0.012 * q, 0), S_ * 0.25 + E * 0.75, E, E * 0.72 + W * 0.28], [0.112, 0.118, 0.094, 0.086, 0.090], (14, 9), (80, 90), painted).on(lambda P, S_=S_, E=E, s=s: (lambda k: {f"arm.{s}": 1 - k, f"fore.{s}": k})(step(0.80, 1.02, (P - S_) @ (E - S_) / ((E - S_) @ (E - S_))))).set(name="arm", ghost=True))
        d = norm((W - E)[None])[0]
        L = np.linalg.norm(W - E)
        m.add(limb([E + d * L * 0.10, E + d * L * 0.35, E + d * L * 0.75, W + d * 0.02], [0.090, 0.098, 0.074, 0.060], (14, 7), (70, 70), bare).on(f"fore.{s}").set(name="forearm", ghost=True))
        m.add(limb([E + d * L * 0.34, E + d * L * 0.60, E + d * L * 0.90], [0.112, 0.102, 0.080], (16, 5), (80, 60), lambda t: stuff("#5c3f2e", 1.25, 0.7)(t)).on(f"fore.{s}").set(name="bracer", ghost=True))
        for k, r in ((0.38, 0.114), (0.62, 0.104), (0.86, 0.086)):
            up = norm(np.cross(d, V(0, 0, 1))[None])[0]
            w2 = np.cross(up, d)
            ring = [E + d * L * (k + 0.03 * math.sin(a * 2)) + up * r * math.cos(a) + w2 * r * math.sin(a) for a in np.linspace(0, 2 * math.pi, 17)]
            m.add(limb(ring, [0.0135] * 17, (6, 16), (14, 80), stuff("#b9a47a")).on(f"fore.{s}").set(name="cord", ghost=True))


def hoop_(at, r_, skin):
    return limb([at + V(0, r_ * math.cos(a), r_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], [0.008] * 15, (6, 14), (12, 50), skin, up=(1, 0, 0))


def cloak(m):
    """Every patch was somebody's, and was shed, not taken."""
    def fn(u, v):
        a = math.pi + (u - 0.5) * 2 * 2.30
        k = v ** 0.8
        rx, ry = 0.300 + 0.16 * k, 0.400 + 0.36 * k
        fold = 0.030 * k * np.sin(u * 40) + 0.02 * k * np.sin(u * 15 + 1)
        return np.stack([np.cos(a) * (rx + fold) - 0.03 - 0.05 * k, np.sin(a) * (ry + fold), 1.140 - 1.20 * v + 0.05 * np.sin(u * 31) * v], -1)
    pts = np.random.default_rng(8).random((46, 2)) * (1, 1)
    tree = cKDTree(pts * (3.4, 1.3))
    cols = ["#8a5230", "#a5683a", "#6e4630", "#7a5f45", "#93744e", "#5c4438"]

    def patched(t):
        u, v = ((t.q[:, i] - t.q[:, i].min()) / np.ptp(t.q[:, i]) for i in (0, 1))
        d2, who = tree.query(np.column_stack([u * 3.4, v * 1.3]), k=2)
        wall = d2[:, 1] - d2[:, 0]
        w = who[:, 0]
        d = stuff(cols[0], 1.3, 0.64, size=0.16)(t)
        for i, c_ in enumerate(cols[1:], 1):
            d = lay(d, stuff(c_, 1.3, 0.64, size=0.16, seed=i)(t), (w % 7 == i).astype(np.float32))
        own = (w % 7 == 6)
        d = lay(d, stuff("", team=1.0, size=0.16)(t), own.astype(np.float32))
        stitch = step(0.030, 0.022, wall) * (np.sin((u * 3.4 + v * 2.1) * 95) > -0.2)
        d["col"] = mix(d["col"], tile("#2f201a", t.n), step(0.018, 0.010, wall)).astype(np.float32)
        d = lay(d, stuff("#c9b48c")(t), (stitch * step(0.020, 0.024, wall)).astype(np.float32))
        return lay(d, stuff("#4a352a")(t), (t.q[:, 2] < -0.5).astype(np.float32))
    c = sheet(lambda u, v: fn(1 - u, v), (38, 10), (240, 120), 0.026, patched)
    m.bones["cloak"] = ((-0.25, 0, 0.95), "chest")
    c.bone = lambda P: (lambda k: {"chest": 1 - k, "cloak": k})(step(1.0, 0.45, P[:, 2]))
    m.add(c.set(name="cloak", dens=0.9))


def props(m):
    # the crook: one antler, and what hangs from it rings when the wind does
    W = JOINTS["R"][2]
    at = V(0.530, -0.520, 0.965)
    way = norm((at - W)[None])[0]
    m.bones["crook"] = (tuple(at), "chest")
    root = bone_("#cfc2a6", "#6e5843")

    def antler(t):
        k = t.q[:, 0] / max(np.ptp(t.q[:, 0]), 1e-6)
        groove = np.abs(np.sin(t.q[:, 1] * 9 + 1.5 * np.sin(t.q[:, 0] * 7)))
        a = mix(tile("#5f4a39", t.n), tile("#92795c", t.n), step(0.15, 0.45, k + 0.10 * (groove - 0.5)))
        a = mix(a, tile("#cdbf9f", t.n), step(0.62, 0.85, k + 0.10 * (groove - 0.5)))
        a = a * (1 - 0.22 * step(0.25, 0.12, groove))[:, None]
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.6)
    path = [V(0.600, -0.420, -0.14), V(0.565, -0.470, 0.45), at, V(0.500, -0.520, 1.42), V(0.470, -0.520, 1.74), V(0.450, -0.570, 1.97), V(0.455, -0.690, 2.07), V(0.470, -0.790, 1.97), V(0.480, -0.785, 1.82)]
    m.add(limb(path, [0.040, 0.039, 0.038, 0.040, 0.041, 0.040, 0.034, 0.024, 0.009], (12, 40), (60, 320), antler, up=(1, 0, 0), bump=lambda u, v: 0.0035 * np.sin(u * 2 * math.pi * 5 + v * 21)).on("crook").set(name="crook", dens=1.2, soft=60))
    for P, r0 in (([V(0.492, -0.520, 1.46), V(0.575, -0.475, 1.54), V(0.605, -0.480, 1.68)], 0.030), ([V(0.465, -0.530, 1.80), V(0.400, -0.450, 1.88), V(0.400, -0.420, 2.02)], 0.030), ([V(0.450, -0.590, 1.99), V(0.440, -0.575, 2.10), V(0.460, -0.530, 2.20)], 0.024)):
        m.add(horn(P, r0, bone_("#d6caae", "#92795c"), (9, 8), (30, 60), blunt=2.0).on("crook").set(name="point", dens=1.2))
    for z0, n_ in ((1.07, 5), (0.83, 4)):      # lashed where the hand goes
        for i in range(n_):
            P = at + (path[3] - at) * ((z0 + 0.022 * i - 0.965) / 0.455) if z0 > 0.96 else at + (path[1] - at) * ((0.965 - z0 + 0.022 * i) / 0.515)
            ring = [P + V(0.044 * math.cos(a), 0.044 * math.sin(a), 0.006 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)]
            m.add(limb(ring, [0.0115] * 15, (6, 14), (12, 60), stuff("", team=1.0, seed=i)).on("crook").set(name="lashing"))
    # the bell, and a strip of cloth
    tip_ = path[-1]
    m.bones["bell"] = (tuple(tip_ + (0, 0.0, 0.03)), "crook")
    brass = lambda t: paint.plain(t, mix(mix(tile("#6b4c26", t.n), tile("#9c7436", t.n), step(-0.3, 0.0, t.N[:, 1] * -0.5 + t.N[:, 2] + 0.3 * t.N[:, 0])), tile("#dcbf82", t.n), step(0.55, 0.68, -0.5 * t.N[:, 1] + 0.5 * t.N[:, 2] + 0.5 * t.N[:, 0])), 0.4, 0.5, 0.0, edgy=0.8)
    from shapes import lathe
    B = tip_ + (0, 0, -0.055)
    m.add(hoop_(tip_ + (0, 0, -0.008), 0.026, brass).on("bell").set(name="bell ring"))
    m.add(lathe([(-0.185, 0.0), (-0.178, 0.060), (-0.185, 0.098), (-0.165, 0.096), (-0.120, 0.070), (-0.060, 0.062), (-0.020, 0.044), (0.0, 0.0)], 20, 90, brass, 0.004, "z").move(*B).on("bell").set(name="bell", dens=1.4))
    m.add(globe((0.022, 0.022, 0.026), (9, 7), (24, 20), stuff("#4a3a2c")).move(*(B + (0, 0, -0.190))).on("bell").set(name="clapper"))
    for dy, l, c_ in ((-0.05, 0.34, 1), (0.02, 0.26, 0)):
        m.add(sheet(lambda u, v, dy=dy, l=l: V(0.445, -0.620, 2.030) + np.stack([0.035 + 0.02 * np.sin(v * 5), dy * v + (u - 0.5) * (0.040 + 0.030 * v), -0.02 - l * v], -1), (3, 7), (24, 70), 0.010, stuff("", team=1.0) if c_ else stuff("#a5683a")).on("crook").set(name="ribbon"))
    k = 2.05
    up = norm((path[3] - path[1])[None])[0]
    nail = lambda t: paint.plain(t, tile("#c9a88e", t.n), 0.5, 0.0, 0.0, edgy=0.1)
    m.add(put(grip(m.bare, nail, index=0.45), k, way, tuple(up), at - way * 0.055 * k - np.cross(up, way) * 0.016 * k, "hand.R", flip=True))
    m.add(limb([W - way * 0.10, W - way * 0.02, W + way * 0.03], [0.064, 0.060, 0.058], (12, 4), (50, 30), m.bare).on("hand.R").set(name="wrist"))

    # her left lies under the pup
    W = JOINTS["L"][2]
    way = norm(V(0.62, -0.78, 0.02)[None])[0]
    m.add(put(grip(m.bare, nail, 0.5), k, way, (0.3, 0.1, 0.95), W + way * 0.01, "hand.L"))


def _small(P):
    """Places on the grown pup, where they were before."""
    at = PUP + V(-0.060, 0.020, -0.28)
    return at + (P - at) / BIG


def pup(m):
    """Was to stay at home."""
    c = Clay(0.0052)
    h = dict(bone="root", tag="a")
    c.ball((0, 0, 0.02), (0.120, 0.118, 0.108), k=0.05, **h)
    c.tube([(0.06, 0, -0.005), (0.150, 0, -0.030), (0.205, 0, -0.034)], [(0.066, 0.056), (0.046, 0.042), (0.034, 0.030)], k=0.05, **h)
    c.ball((0.060, 0.066, -0.025), (0.060, 0.045, 0.045), k=0.04, sides=True, **h)
    c.ball((0.082, 0.040, 0.066), (0.030, 0.030, 0.018), k=0.03, sides=True, **h)
    c.tube([(0.10, 0, -0.068), (0.165, 0, -0.072), (0.190, 0, -0.066)], [(0.036, 0.018), (0.028, 0.014), (0.016, 0.010)], k=0.02, **h)
    c.ball((0.102, 0.056, 0.030), (0.022, 0.030, 0.028), k=0.015, sides=True, cut=True, bone="root")
    c.fire()
    soften(c, 1.2)
    eye = V(0.088, 0.053, 0.030)

    def coat(t):
        q = _small(t.P) - PUP
        x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]
        T = lambda k: tile(k, t.n)
        a = mix(T("#6a5a50"), T("#8a7868"), step(-0.02, 0.06, z + 0.02 * np.sin(y * 70 + x * 40)))
        a = mix(a, T("#c4b49a"), np.maximum(step(0.030, 0.015, z + 0.26 * (x - 0.10) * (x > 0.1) + 0.35 * (y - 0.04)) * step(0.02, 0.05, x), step(0.9, 0.7, np.hypot((y - 0.040) / 0.028, (z - 0.085) / 0.018))))
        a = mix(a, T("#4d4039"), step(0.016, 0.010, y) * step(0.0, 0.03, z - 0.02))
        a = mix(a, T("#3a2a26"), step(1.0, 0.8, np.hypot((y - 0.055) / 0.040, (z - 0.030) / 0.036)) * step(0.05, 0.07, x))
        a = mix(a, T("#3a2422"), step(0.0045, 0.003, np.abs(z + 0.055 + 0.10 * (0.2 - x))) * step(0.08, 0.10, x))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.4)
    m.bones["pup"] = (tuple(PUP + (-0.10, 0.02, -0.16)), "chest")
    m.bones["pup head"] = (tuple(PUP + (-0.05, 0, -0.05)), "pup")
    head = [q.move(*PUP).on("pup head").set(ghost=True, dens=1.9, name="pup") for q in both(even(c.part(1100, [coat], off=0.003, regions=c.cuts)))]
    m.add(head)

    def ball(t):
        q = (np.where((_small(t.P) - PUP)[:, 1:2] < 0, (_small(t.P) - PUP) * (1, -1, 1), _small(t.P) - PUP) - eye) / 0.030
        r = np.hypot(q[:, 1], q[:, 2]) + 9 * (q[:, 0] < 0)
        a = mix(tile("#e2d6bf", t.n), tile("#7a4f22", t.n), step(0.92, 0.84, r))
        a = mix(a, tile("#140d0d", t.n), step(0.62, 0.54, r))
        return paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
    m.add([q.move(*PUP).on("pup head").set(ghost=True, dens=2.2, name="pup eye") for q in both(globe((0.030, 0.030, 0.030), (10, 8), (40, 30), ball).move(*eye))])
    for s in (1, -1):
        def spark(t):
            d = paint.plain(t, tile("#fffdf4", t.n), 0.3, 0.0, 0.0, edgy=0.0)
            d["emit"][:] = 0.9
            return d
        m.add(globe((0.004, 0.0075, 0.0075), (6, 4), (14, 10), spark).move(*(PUP + eye * (1, s, 1) + (0.0285, 0.009, 0.010))).on("pup head").set(ghost=True, name="pup spark"))
    nose = globe((0.020, 0.026, 0.018), (9, 6), (30, 20), lambda t: paint.plain(t, mix(tile("#1c1415", t.n), tile("#5a4a4a", t.n), step(0.5, 0.7, t.N[:, 2])), 0.3, 0.0, 0.0, edgy=0.2)).move(*(PUP + (0.232, 0, -0.020)))
    m.add(nose.on("pup head").set(ghost=True, name="pup nose"))
    tongue = sheet(lambda u, v: PUP + np.stack([0.185 + 0.045 * np.sin(v * 1.6), 0.014 + (u - 0.5) * 0.036 * np.cos(v * 1.2), -0.062 - 0.060 * v ** 1.3], -1), (4, 4), (20, 24), 0.010, stuff("#a8625a", 1.2, 0.8))
    m.bones["tongue"] = (tuple(PUP + (0.18, 0.014, -0.06)), "pup head")
    m.add(tongue.on("tongue").set(ghost=True, name="tongue"))
    # ears: one stands, one has not yet learnt it
    def ear(s, path, w):
        fn = spline
        def g(u, v):
            p = spline(np.array(path), v)
            x = (u - 0.5) * 2
            k = w * np.sqrt(np.clip(1 - v ** 1.7, 0, 1)) * 0.5 + 0.002
            return PUP + p * (1, s, 1) + np.stack([-0.25 * k * (1 - x ** 2) * 1.0 + 0 * x, s * x * k, 0 * x], -1)
        fl = (lambda t: lay(stuff("#6a5a50", 1.3, 0.75)(t), stuff("#a8786a", 1.1, 0.8)(t), ((t.q[:, 2] > -0.5) & (np.abs(t.q[:, 0] - t.q[:, 0].mean()) < 0.30 * np.ptp(t.q[:, 0]))).astype(np.float32)))
        return sheet((lambda u, v: g(1 - u, v)) if s > 0 else g, (6, 6), (40, 50), 0.014, fl)
    m.bones["ear.L"], m.bones["ear.R"] = (tuple(PUP + (-0.01, 0.075, 0.095)), "pup head"), (tuple(PUP + (-0.01, -0.075, 0.095)), "pup head")
    m.add(ear(1, [(0.0, 0.068, 0.070), (-0.010, 0.092, 0.140), (-0.012, 0.108, 0.215)], 0.125).on("ear.L").set(ghost=True, name="ear"))
    m.add(ear(-1, [(0.0, 0.068, 0.070), (0.000, 0.110, 0.135), (0.045, 0.165, 0.130), (0.075, 0.190, 0.065)], 0.120).on("ear.R").set(ghost=True, name="ear"))
    # a tuft in the owner's colour, like the grown ones have; and his fluff
    m.add(rows([([PUP + (0.060, 0, 0.100), PUP + (0.040, 0.004, 0.160), PUP + (-0.020, 0.010, 0.205)], 0.046, (0.7, 0, 0.7), "pup head"), ([PUP + (0.020, 0, 0.115), PUP + (-0.030, -0.004, 0.180), PUP + (-0.110, -0.010, 0.190)], 0.052, (0.3, 0, 1), "pup head"), ([PUP + (-0.030, 0, 0.110), PUP + (-0.090, 0.004, 0.150), PUP + (-0.160, 0.010, 0.120)], 0.056, (0, 0, 1), "pup head")], hair("#8a8890", team=1.0, tip=1.3, root=0.62), "pup tuft", one=True))
    fluff = hair("#8a7868", tip=1.4, root=0.62, vary=0.2)
    cream = hair("#b5a58c", tip=1.25, root=0.7, vary=0.15)
    it = []
    for s in (1, -1):
        it += [([PUP + (0.03, 0.095 * s, -0.01), PUP + (-0.01, 0.145 * s, -0.045), PUP + (-0.03, 0.160 * s, -0.110)], 0.085, (0.3, s, 0.2), "pup head"), ([PUP + (-0.03, 0.100 * s, 0.05), PUP + (-0.07, 0.150 * s, 0.00), PUP + (-0.10, 0.165 * s, -0.08)], 0.100, (0, s, 0.3), "pup head")]
    m.add(rows(it, fluff, "pup cheek", one=True))
    m.add(rows([([PUP + (0.07, 0.03 * s, -0.07), PUP + (0.085, 0.045 * s, -0.140), PUP + (0.060, 0.050 * s, -0.225)], 0.110, (1, 0.2 * s, 0), "pup") for s in (1, -1)] + [([PUP + (0.085, 0, -0.10), PUP + (0.105, 0, -0.165), PUP + (0.075, 0, -0.260)], 0.100, (1, 0, 0), "pup")], cream, "bib", one=True))
    m.add(globe((0.135, 0.150, 0.190), (14, 10), (60, 44), stuff("#7d6c5e", 1.25, 0.72)).move(*(PUP + (-0.090, 0.040, -0.215))).on("pup").set(name="pup body", ghost=True))
    for s, x in ((1, 0.0), (-1, 0.03)):      # paws over her arm
        A = PUP + (0.02 + x, 0.085 * s + 0.02, -0.215)
        m.add(limb([A, A + (0.085, 0.0, -0.010), A + (0.120, 0.0, -0.065), A + (0.122, 0, -0.095)], [0.042, 0.042, 0.040, 0.036], (10, 7), (40, 50), lambda t: lay(stuff("#8a7868", 1.2, 0.75)(t), stuff("#c4b49a")(t), step(0.11, 0.14, t.q[:, 0]))).on("pup").set(name="paw", ghost=True))
        for dy in (-0.024, 0.0, 0.024):
            m.add(globe((0.030, 0.0165, 0.026), (9, 7), (26, 20), stuff("#c4b49a", 1.15, 0.72)).move(*(A + (0.130, dy, -0.088))).on("pup").set(name="toe"))
