"""The Shepherd (commander of the Beasts): broad, weathered, in no hurry. She has a horn that is heard over three valleys and a pup that
was to stay at home. What she is proud of: the pup. What is mended: everything else, by herself."""
from people_kit import *
from beasts_houses import ring_of
from model import Model
from paint import lay
import paint
import shepherd_moves

RINGS = np.array([(0.00, 0.34, 0.44), (0.18, 0.30, 0.385), (0.34, 0.285, 0.365), (0.62, 0.345, 0.420), (0.85, 0.385, 0.470), (1.02, 0.330, 0.460), (1.14, 0.240, 0.360), (1.23, 0.165, 0.220), (1.28, 0.140, 0.170)])
SKIN = dict(base="#a5806a", deep="#735448", high="#cba88f", red="#a8685a", lip="#8a5248")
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
    f = Face(m, wide=1.02, heavy=1.02, nose=0.94, hook=0.3, chin=0.98, lips=1.25, neck=0.138, eye=0.064)
    o = f.at
    H = lambda x, y, z: o + V(x, y, z)

    def war(t, q, d):
        """Across the nose and both cheeks with two fingers; freckles round it."""
        x, y, z = q.T
        w = 0.5 * np.sin(y * 60) * 0.004
        band = step(0.0245, 0.0205, np.abs(z + 0.058 + 0.10 * y + w)) * step(0.178, 0.168, y) * step(0.03, 0.06, x)
        two = step(0.0090, 0.0070, np.abs(z + 0.104 + 0.10 * y + w)) * step(0.160, 0.150, y) * step(0.072, 0.080, y)
        k = np.maximum(band, two)
        return lay(d, stuff("", team=1.0)(t), k.astype(np.float32))
    face = flesh(f, **SKIN, age=0.55, more=war)
    m.add(f.parts(face, iris="#a8763a", lid_rest=21, lash=0.8))

    # hair: back from the brow, heavy, one grey lock she calls Winter
    dark = hair(lambda P: mix(tile("#3d302b", len(P)), tile("#4d3d35", len(P)), step(1.55, 1.95, P[:, 2])), tip=1.45, root=0.58, vary=0.22)
    back = []
    for lap, (n, grow, w) in enumerate(((6, 0.0, 0.150), (5, 0.040, 0.135))):
        for i in range(n):
            a = (i + 0.5 * lap) * 1.62 / (n - 1)
            j = 0.022 * math.sin(i * 2.4 + lap)
            p = H((0.185 - 0.030 * lap) * math.cos(a * 0.92), (0.212 + 0.010 * lap) * math.sin(a), 0.180 - 0.050 * a + grow * 0.5)
            q = p + V(-0.09, 0.030 * math.sin(a), 0.125 + grow + j - 0.045 * a)
            r_ = p + V(-0.25 + j, 0.060 * math.sin(a), 0.110 + grow - 0.085 * a)
            back.append(([p, q, r_, p + V(-0.40, 0.075 * math.sin(a) + j, -0.10 - 0.12 * a)], w, (0.45 * math.cos(a), math.sin(a), 0.75), "head"))
    back += [([H(0.050, 0.212, 0.110), H(0.000, 0.262, 0.030), H(-0.030, 0.268, -0.120), H(0.020, 0.245, -0.270)], 0.140, (0.4, 1, 0), "head"),
             ([H(-0.060, 0.222, 0.100), H(-0.120, 0.270, -0.020), H(-0.140, 0.265, -0.200), H(-0.090, 0.240, -0.400)], 0.190, (0, 1, 0), "head"),
             ([H(-0.160, 0.180, 0.120), H(-0.235, 0.220, -0.040), H(-0.250, 0.210, -0.240), H(-0.200, 0.200, -0.460)], 0.210, (-0.7, 0.8, 0), "head"),
             ([H(-0.220, 0.060, 0.140), H(-0.310, 0.080, -0.040), H(-0.320, 0.080, -0.260), H(-0.270, 0.070, -0.480)], 0.240, (-1, 0.2, 0), "head")]
    m.add(rows(back, dark, "hair", strands=4, lo=(7, 7)))
    m.add(rows([([H(0.178, -0.062, 0.190), H(0.105, -0.085, 0.372), H(-0.060, -0.130, 0.395), H(-0.230, -0.160, 0.230)], 0.100, (0.3, -0.3, 0.9), "head")], hair("#a89c8c", tip=1.3, root=0.7), "winter", one=True, strands=2, seed=5))
    m.add(globe((0.262, 0.226, 0.235), (16, 10), (60, 40), stuff("#3a2c27")).move(*H(-0.070, 0, 0.100)).on("head").set(name="scalp"))
    brow = hair("#3a2c27", tip=1.25, root=0.7, vary=0.1)
    m.add(rows([([H(0.236, 0.026, 0.062), H(0.232, 0.085, 0.092), H(0.185, 0.155, 0.084), H(0.150, 0.190, 0.060)], 0.052, (1, 0.1, 0.25), "brow.L")], brow, "brow"))

    # the band, with what she found lying about: two tines and a tooth
    band = []
    for i in range(33):
        a = 2 * math.pi * i / 32
        band.append(H(-0.040 + 0.262 * math.cos(a), 0.232 * math.sin(a), 0.168 + 0.016 * math.cos(a)))
    m.add(limb(band, [(0.014, 0.034)] * 33, (8, 32), (24, 190), lambda t: woven(0, 1, 12)(_around(t, o)), up=(0, 0, 1)).on("head").set(name="band", dens=1.5))
    for q in (1, -1):
        m.add(horn([H(0.065, 0.215 * q, 0.150), H(0.075, 0.300 * q, 0.235), H(0.060, 0.325 * q, 0.370), H(0.105, 0.290 * q, 0.510 if q > 0 else 0.440)], 0.038, bone_(), (8, 9), (30, 70), blunt=2.2 if q > 0 else 4.5).on("head").set(name="tine", dens=1.3),
              horn([H(0.070, 0.312 * q, 0.290), H(0.115, 0.365 * q, 0.345), H(0.140, 0.380 * q, 0.420)], 0.024, bone_(), (7, 5), (24, 36), blunt=2.5).on("head").set(name="tine", dens=1.3),
              limb([H(0.060, 0.205 * q, 0.120), H(0.068, 0.232 * q, 0.165), H(0.070, 0.255 * q, 0.200)], [0.045, 0.050, 0.042], (9, 4), (30, 24), stuff("#6e4a34"), bump=lambda u, v: 0.006 * np.sin(v * 40)).on("head").set(name="lash"))
    m.add(horn([H(0.238, 0, 0.180), H(0.262, 0, 0.150), H(0.258, 0, 0.095)], 0.026, bone_(), (8, 5), (26, 36), blunt=2.0).on("head").set(name="tooth", dens=1.4))
    m.add(horn([H(-0.045, 0.246, -0.080), H(-0.035, 0.262, -0.130), H(-0.020, 0.255, -0.180)], 0.018, bone_(), (7, 5), (20, 30), blunt=2.0).on("head").set(name="earring", dens=1.2, ghost=True))

    # two plaits over the front
    for q, n, end in ((1, 8, 0.90), (-1, 9, 0.78)):
        s = "L" if q > 0 else "R"
        m.bones[f"plait.{s}"] = (tuple(H(0.030, 0.232 * q, -0.200)), "head")
        m.bones[f"plait2.{s}"] = ((0.285, 0.265 * q, 1.18), "chest")
        path = [H(-0.010, 0.235 * q, -0.110), H(0.055, 0.245 * q, -0.260), V(0.230, 0.270 * q, 1.290), V(0.365, 0.265 * q, 1.100), V(0.435, 0.245 * q, end)]
        P = spline(np.array(path), np.linspace(0, 1, n * 2 + 1))
        for i in range(n * 2):
            d = norm((P[i + 1] - P[i])[None])[0]
            side = norm(np.cross(d, V(1, 0, 0.3))[None])[0]
            k = 1 - 0.25 * i / (2 * n)
            z = (-1) ** i
            g = limb([P[i] + side * 0.030 * z * k - d * 0.022, P[i] + side * 0.020 * z * k + d * 0.016 + V(0.014, 0, 0), P[i + 1] - side * 0.018 * z * k + d * 0.022], [0.032 * k, 0.056 * k, 0.026 * k], (8, 5), (26, 30), stuff("#4a3a32", 1.45, 0.62, seed=i), up=(1, 0, 0.2))
            m.add(g.on(f"plait.{s}" if P[i][2] > 1.36 else f"plait2.{s}").set(name="plait", ghost=True))
        E = P[-1]
        m.add(lathe_ring(E, norm((P[-1] - P[-2])[None])[0], 0.050, woven(1, 0, 3)).on(f"plait2.{s}").set(name="tie", ghost=True))
        m.add(rows([([E, E + V(0.012, 0.006 * q, -0.06), E + V(0.0, 0.0, -0.135)], 0.075, (1, 0, 0), f"plait2.{s}")], dark, "tuft", one=True))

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
    tiers = ((1.00, 24, 0.340, 0.170, "#4f463f", 1.36), (0.80, 22, 0.330, 0.165, "#62574e", 1.40), (0.58, 20, 0.300, 0.160, "#776a5e", 1.38), (0.36, 17, 0.260, 0.150, "#93867a", 1.32), (0.15, 14, 0.215, 0.130, "#b9ac98", 1.22))
    for seed, (v, n, long, wide, col, tip) in enumerate(tiers):
        rnd = np.random.default_rng(seed + 4)
        items = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (seed % 2)) / n + rnd.uniform(-0.06, 0.06)
            p = under(np.array(a / (2 * math.pi)), np.array(v * 0.86))
            out = norm(V(math.cos(a) * 0.9, math.sin(a), 0.60 - 0.25 * v)[None])[0]
            side = V(-math.sin(a), math.cos(a), 0) * rnd.uniform(-0.05, 0.05)
            down = norm(V(math.cos(a) * (0.60 - 0.25 * v), math.sin(a) * (0.80 - 0.25 * v), -0.40 - 0.50 * v)[None])[0]
            l = long * rnd.uniform(0.80, 1.22)
            puff = 0.075 + 0.02 * rnd.random()
            items.append(([p + out * 0.005, p + down * l * 0.35 + out * puff, p + down * l * 0.72 + out * puff * 0.9 + side, p + down * l + out * 0.030 + side * 2], wide * rnd.uniform(0.85, 1.15), tuple(out), "chest"))
        for q in rows(items, hair(col, tip=tip, root=0.50, vary=0.26), "fur", one=True, strands=5, seed=seed * 31, lo=(6, 6), thick=0.55, taper=1.25, root=0.85):
            q.bone = bones
            m.add(q)
    # the same round her hips, short
    for lap, (n, z0, long, col) in enumerate(((15, 0.235, 0.300, "#4f463f"), (14, 0.250, 0.210, "#776a5e"))):
        rnd = np.random.default_rng(40 + lap)
        items = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * lap) / n
            p = trunk(z0, a, 0.0)
            out = norm(V(math.cos(a), math.sin(a), 0.1)[None])[0]
            l = long * rnd.uniform(0.85, 1.2)
            items.append(([p, p + out * 0.055 + V(0, 0, -0.35 * l), p + out * 0.075 + V(0, 0, -0.7 * l), p + out * 0.065 + V(0, 0, -l)], 0.190, tuple(out), "hips"))
        m.add(rows(items, hair(col, tip=1.36, root=0.52, vary=0.24), "hip fur", one=True, strands=5, seed=300 + lap * 20, lo=(6, 5), thick=0.45, taper=1.4, root=0.85))


JOINTS = {"L": [V(-0.03, 0.500, 1.060), V(0.020, 0.740, 0.690), V(0.420, 0.560, 0.590)], "R": [V(-0.03, -0.500, 1.060), V(-0.010, -0.740, 0.680), V(0.390, -0.470, 0.650)]}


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
        m.add(limb([S_ + (0, -0.05 * q, 0.02), S_ * 0.6 + E * 0.4 + (0.02, 0.012 * q, 0), S_ * 0.25 + E * 0.75, E, E * 0.72 + W * 0.28], [0.130, 0.136, 0.108, 0.100, 0.104], (14, 9), (80, 90), painted).on(lambda P, S_=S_, E=E, s=s: (lambda k: {f"arm.{s}": 1 - k, f"fore.{s}": k})(step(0.80, 1.02, (P - S_) @ (E - S_) / ((E - S_) @ (E - S_))))).set(name="arm", ghost=True))
        d = norm((W - E)[None])[0]
        L = np.linalg.norm(W - E)
        m.add(limb([E + d * L * 0.10, E + d * L * 0.35, E + d * L * 0.75, W + d * 0.02], [0.103, 0.112, 0.084, 0.070], (14, 7), (70, 70), bare).on(f"fore.{s}").set(name="forearm", ghost=True))
        m.add(limb([E + d * L * 0.34, E + d * L * 0.60, E + d * L * 0.90], [0.126, 0.116, 0.090], (16, 5), (80, 60), lambda t: stuff("#5c3f2e", 1.25, 0.7)(t)).on(f"fore.{s}").set(name="bracer", ghost=True))
        for k, r in ((0.38, 0.128), (0.62, 0.118), (0.86, 0.097)):
            up = norm(np.cross(d, V(0, 0, 1))[None])[0]
            w2 = np.cross(up, d)
            ring = [E + d * L * (k + 0.03 * math.sin(a * 2)) + up * r * math.cos(a) + w2 * r * math.sin(a) for a in np.linspace(0, 2 * math.pi, 17)]
            m.add(limb(ring, [0.0135] * 17, (6, 16), (14, 80), stuff("#b9a47a")).on(f"fore.{s}").set(name="cord", ghost=True))


def props(m):
    # the horn, in her right
    W = JOINTS["R"][2]
    at = V(0.545, -0.380, 0.690)
    way = norm((at - W)[None])[0]
    path = [V(0.560, 0.020, 0.930), V(0.590, -0.130, 0.760), V(0.560, -0.330, 0.685), V(0.540, -0.560, 0.760), V(0.560, -0.740, 0.960), V(0.600, -0.800, 1.130)]
    m.bones["horn"] = (tuple(at), "hand.R")

    def ivory_(t):
        k = t.q[:, 0] / np.ptp(t.q[:, 0])
        a = mix(tile("#6b5040", t.n), tile("#a08a6c", t.n), step(0.10, 0.24, k))
        a = mix(a, tile("#cbbd9f", t.n), step(0.50, 0.62, k + 0.05 * np.sin(t.q[:, 1] * 9)))
        cut = np.minimum(np.abs(k - 0.66), np.abs(k - 0.71))
        a = mix(a, tile("#4a3226", t.n), step(0.009, 0.005, cut))
        d = paint.plain(t, a, 0.6, 0.0, 0.0, edgy=0.7)
        for c0, w in ((0.300, 0.026), (0.845, 0.034), (0.985, 0.022)):
            d = lay(d, stuff("#7d6140", 1.45, 0.6)(t), (np.abs(k - c0) < w).astype(np.float32))
        return d
    m.add(limb(path, [0.026, 0.036, 0.055, 0.080, 0.108, 0.140], (16, 20), (80, 170), ivory_, up=(1, 0, 0)).on("horn").set(name="horn", ghost=True, dens=1.3, soft=60))
    d = norm((path[-1] - path[-2])[None])[0]
    m.add(limb([path[-1] - d * 0.02, path[-1] + d * 0.006], [0.112, 0.118], (18, 2), (60, 6), lambda t: paint.plain(t, tile("#2e1f1a", t.n), 0.9, 0.0, 0.0, edgy=0.0), up=(1, 0, 0)).on("horn").set(name="mouth of the horn", ghost=True))
    m.add(limb([V(0.560, 0.045, 0.962), V(0.562, 0.010, 0.920)], [0.040, 0.030], (12, 2), (40, 12), stuff("#7d6140", 1.45, 0.6)).on("horn").set(name="mouthpiece", ghost=True))
    k = 2.2
    roll = norm(V(-0.02, -0.97, 0.10)[None])[0]
    roll = norm((roll - way * (roll @ way))[None])[0]
    m.add(put(grip(m.bare), k, way, tuple(roll), W + way * 0.015, "hand.R", flip=True))
    strap_ = [V(0.585, -0.120, 0.720), V(0.600, -0.110, 0.560), V(0.570, -0.290, 0.430), V(0.560, -0.520, 0.480), V(0.560, -0.610, 0.720)]
    m.bones["strap"] = ((0.57, -0.36, 0.66), "horn")
    m.add(limb(strap_, [(0.009, 0.030)] * 5, (6, 14), (20, 120), lambda t: stuff("", team=1.0)(t), up=(1, 0, 0)).on(lambda P: (lambda k: {"horn": 1 - k, "strap": k})(step(0.70, 0.56, P[:, 2]))).set(name="strap", ghost=True))

    # her left lies under the pup
    W = JOINTS["L"][2]
    way = norm(V(0.62, -0.78, 0.02)[None])[0]
    m.add(put(grip(m.bare), k, way, (0.3, 0.1, 0.95), W + way * 0.01, "hand.L"))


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
        m.add(limb([A, A + (0.085, 0.0, -0.010), A + (0.120, 0.0, -0.065), A + (0.118, 0, -0.100)], [0.042, 0.042, 0.043, 0.012], (10, 7), (40, 50), lambda t: lay(stuff("#8a7868", 1.2, 0.75)(t), stuff("#c4b49a")(t), step(0.11, 0.14, t.q[:, 0]))).on("pup").set(name="paw", ghost=True))
