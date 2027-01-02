"""Underneath: there is only one of it. A cap as wide as a hut walks on its veil and its roots, and the light is under it. The player
sees it from above, so the cap is the silhouette: black green, rays that run out into a lip of light, a bite gone from the edge; the hem
of the veil lies round it as a second, torn ring. Three colours and no others: black green, acid green, and the light. No face.
Eight sectors with two joints each: it beats like a jellyfish, and can turn itself inside out. In the cap sleeps the same again, small.
docs/sketches.md, docs/stand.md. It looks along +x."""
import brush
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain, follow

NIGHT, ACID, LIGHT = "#16241c", "#a8e815", "#e6ff9a"
DEEP, MOSS_ = "#0c1410", "#22341c"
N = 8
CC = V(0, 0, 2.30)            # where the stem meets the cap
R = 1.34
TALL = 0.74
JOINT, LIP = 0.36, 0.75       # of the radius: where a sector bends
FOOT = 1.42                   # the hem


def angle(i, n=N):
    return TAU * i / n


def out_(a):
    return V(math.cos(a), math.sin(a), 0)


def lobes(a):
    bite = np.exp(-(((a - 2.2 + math.pi) % TAU - math.pi) / 0.16) ** 2)
    return 1 + 0.050 * np.sin(2 * a + 1.1) + 0.040 * np.sin(3 * a + 0.4) + 0.022 * np.sin(7 * a + 2.0) - 0.13 * bite


def dome(a, r):
    """Height of the cap's back over where the stem meets it, r from 0 to 1."""
    droop = 0.30 * (0.62 + 0.22 * np.sin(2 * a + 2.6) + 0.20 * np.sin(5 * a + 0.9))
    return TALL * np.maximum(1 - r ** 2.2, 0) ** 0.78 - droop * smooth((r - 0.60) / 0.46) ** 1.5 + 0.05 * np.exp(-(r / 0.15) ** 2)


def cap_fn(k=1.0, at=CC, turned=0.0):
    def fn(u, v):
        a = -TAU * np.asarray(u) + turned
        v = np.asarray(v, float) * np.ones_like(a)
        top, t, s = v <= 0.56, v / 0.56, np.clip((v - 0.56) / 0.44, 0, 1)
        r = np.where(top, 0.008 + 0.992 * t ** 0.88, 0.985 - 0.855 * s ** 0.92)
        z = dome(a, np.minimum(r, 1.0))
        thick = 0.06 + 0.26 * np.sin(math.pi * np.clip(r, 0, 1) ** 1.3) ** 0.8 + 0.10 * np.clip(0.4 - r, 0, 1)
        z = np.where(top, z, z - thick * smooth(s / 0.10 + 0.15))
        w = r * (1 + (lobes(a) - 1) * r ** 2) * R
        return np.asarray(at) + np.stack([w * np.cos(a), w * np.sin(a), z], -1) * k
    return fn


def sectors(P, at=CC):
    """Shares of the eight, soft from one to the next."""
    a = np.arctan2(P[:, 1] - at[1], P[:, 0] - at[0])
    out = []
    for i in range(N):
        d = np.abs((a - angle(i) + math.pi) % TAU - math.pi) / (TAU / N)
        out.append(smooth(np.clip(1 - d, 0, 1)))
    t = sum(out)
    return [x / t for x in out]


def cap_bones(P):
    r = np.hypot(P[:, 0] - CC[0], P[:, 1] - CC[1]) / R
    k, l = smooth(np.clip((r - 0.20) / 0.32, 0, 1)), smooth(np.clip((r - 0.60) / 0.28, 0, 1))
    out = {"cap": 1 - k}
    for i, w in enumerate(sectors(P)):
        out[f"rim{i}"] = k * (1 - l) * w
        out[f"lip{i}"] = k * l * w
    return out


def cap_skin(at=CC, k=1.0, small=False):
    def skin(c):
        p = (c.P - np.asarray(at)) / k
        a, r = np.arctan2(p[:, 1], p[:, 0]), np.hypot(p[:, 0], p[:, 1]) / R
        r = r / (1 + (lobes(a) - 1) * np.clip(r, 0, 1) ** 2)
        under = step(0.50, 0.52, c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6) * 1.0 + 0 * r) if False else (p[:, 2] < dome(a, np.clip(r, 0, 1)) - 0.030).astype(np.float32)
        n = hand(c.P, 0.30, 4)
        m = 9 if small else 23
        ray = np.sin(a * m + 1.6 * np.sin(a * 3 + 0.5) + 0.5 * n)
        # its back
        g = tile(c, NIGHT)
        g = mix(g, tile(c, DEEP), step(0.05, -0.25, ray) * step(0.14, 0.40, r))
        g = mix(g, tile(c, MOSS_), step(0.35, 0.60, ray) * step(0.26, 0.62, r + 0.10 * n) * 0.85)
        start = 0.52 + 0.20 * np.sin(a * 5) + 0.10 * np.sin(a * 11 + 1)        # no two begin at the same place
        vein = step(0.93, 0.975, ray) * step(start, start + 0.10, r)
        g = mix(g, tile(c, ACID), vein * 0.9)
        old = step(0.16, 0.26, hand(c.P * (1, 1, 1.5), 0.34, 11)) * step(0.80, 0.62, r) * step(0.05, 0.12, r)        # skin that stayed on
        g = mix(g, tile(c, "#26361f"), old * 0.6)
        edge = step(0.935, 0.955, r + 0.014 * ray)
        g = mix(g, tile(c, ACID), step(0.885, 0.915, r + 0.030 * ray))
        g = mix(g, tile(c, LIGHT), edge)
        shine = np.clip(0.55 * vein * step(0.4, 0.9, r) + 0.45 * step(0.885, 0.915, r + 0.030 * ray) + 0.95 * edge, 0, 1)
        # the gills
        gill = np.sin(a * (22 if small else 56) + 2.0 * np.sin(a * 4))
        b = mix(tile(c, ACID), tile(c, LIGHT), step(0.72, 0.42, r + 0.10 * gill))
        b = mix(b, tile(c, "#36561f"), step(-0.05, -0.45, gill) * step(0.18, 0.40, r))
        lit = np.where(gill > -0.25, 1.0, 0.25) * (0.95 - 0.25 * np.clip(r, 0, 1))
        d = plain(c, mix(g, b, under), 0.55, 0.0, 0.0, edge=ACID, edgy=0.12 * (1 - under))
        d["emit"] = np.clip(shine * (1 - under) + lit * under, 0, 1).astype(np.float32)
        d["h"] = (0.010 * np.clip(ray, -0.6, 0.6) * step(0.2, 0.5, r) * (1 - under) + 0.012 * gill * under).astype(np.float32)
        return d
    return skin


def cap():
    return [loft(cap_fn(), (48, 24), (300, 130), cap_skin()).on(cap_bones).set(name="cap", dens=1.5, soft=70, alone=True)]


# The veil

def hem(a, v):
    w = a + 0.45 * v ** 1.3
    fold = np.sin(w * 11 + 1.5 * np.sin(w * 2 + 0.7))
    r = 0.20 + 0.12 * smooth(v / 0.2) + 0.28 * v + (FOOT - 0.60) * v ** 3.0 * (1 + 0.13 * np.sin(2 * a + 0.4) + 0.07 * np.sin(5 * a + 2))
    return r + (0.018 + 0.085 * v) * fold * smooth(v / 0.15), fold


def veil():
    top, low = CC[2] + 0.10, 0.05

    def fn(u, v):
        a = TAU * np.asarray(u)
        v = np.asarray(v, float) * np.ones_like(a)
        outer = v <= 0.62
        t = np.where(outer, v / 0.62, 1 - (v - 0.62) / 0.38 * 0.75)
        r, fold = hem(a, t)
        torn = 0.16 * np.maximum(0, np.sin(a * 6 + 1.3) * np.sin(a * 2.5 + 0.3)) * t ** 6
        z = top + (low - top) * t + torn
        r = np.where(outer, r, r - 0.045 - 0.03 * t)
        z = np.where(outer, z, z + 0.01)
        return np.stack([r * np.cos(a), r * np.sin(a), z], -1)

    def skin(c):
        a, z = np.arctan2(c.P[:, 1], c.P[:, 0]), c.P[:, 2]
        t = np.clip((top - z) / (top - low), 0, 1)
        r = np.hypot(c.P[:, 0], c.P[:, 1])
        base, fold = hem(a, t)
        inner = (r < base - 0.022).astype(np.float32)
        n = hand(c.P, 0.30, 7)
        f = fold + 0.25 * n
        g = mix(tile(c, NIGHT), tile(c, "#2c4416"), step(0.0, 0.25, f))
        g = mix(g, tile(c, ACID), step(0.45, 0.62, f) * 0.9)
        g = mix(g, tile(c, LIGHT), step(0.80, 0.92, f) * (0.35 + 0.65 * step(0.95, 0.70, t)))
        foot = step(0.80, 0.94, t + 0.05 * f)
        g = mix(g, tile(c, NIGHT), foot * 0.85)
        glow = np.clip(step(0.40, 0.7, f) * (0.90 - 0.45 * t) + 0.15 * step(0.30, 0.1, t), 0, 1) * (1 - foot)
        g = mix(g, mix(tile(c, ACID), tile(c, LIGHT), step(0.0, 0.5, f)), inner)
        glow = np.where(inner > 0.5, 0.75 * (1 - 0.5 * foot), glow)
        d = plain(c, g, 0.6, 0.0, 0.0, edge=LIGHT, edgy=0.15)
        d["emit"] = glow.astype(np.float32)
        return d

    def bones(P):
        z = P[:, 2]
        k, l = smooth(np.clip((2.05 - z) / 0.5, 0, 1)), smooth(np.clip((1.10 - z) / 0.5, 0, 1))
        o = {"neck": 1 - k}
        for i, w in enumerate(sectors(P)):
            o[f"veil{i}"] = k * (1 - l) * w
            o[f"hem{i}"] = k * l * w
        return o
    return [loft(fn, (60, 20), (330, 120), skin).on(bones).set(name="veil", dens=1.1, soft=70, alone=True)]


def stem():
    def skin(c):
        a = np.arctan2(c.P[:, 1], c.P[:, 0])
        f = np.sin(a * 7 + c.P[:, 2] * 2)
        d = plain(c, mix(tile(c, ACID), tile(c, LIGHT), step(-0.2, 0.3, f)), 0.6, edgy=0.0)
        d["emit"][:] = 0.9
        return d
    return [limb([(0, 0, 0.25), (0.03, 0, 1.0), (0, 0, 1.7), CC + V(0, 0, 0.12)], [0.30, 0.20, 0.16, 0.22], (12, 8), (48, 60), skin, up=(1, 0, 0)).on(chain(["body", "neck"], [(0, 0, 0.2), (0, 0, 1.5), CC])).set(name="stem", dens=0.5, alone=True)]


# Its roots: under the hem, and out

def root_at(i):
    return angle(i) + TAU / 16


def root_path(i):
    a = root_at(i)
    d, s = out_(a), V(-math.sin(a), math.cos(a), 0) * (1 if i % 2 else -1)
    far = (1.98, 1.80, 2.06, 1.76, 1.94, 1.84, 2.04, 1.78)[i]
    return [d * 0.62 + V(0, 0, 0.16), d * 1.05 + s * 0.05 + V(0, 0, 0.11), d * 1.44 + s * 0.15 + V(0, 0, 0.12), d * (far - 0.16) + s * 0.03 + V(0, 0, 0.055), d * far - s * 0.12 + V(0, 0, 0.045)]


def roots():
    def skin(c):
        t = np.clip((np.hypot(c.P[:, 0], c.P[:, 1]) - 1.0) / 0.95, 0, 1)
        k = np.sin(c.q[:, 1] * 30 + 8 * t) if c.q.shape[1] > 1 else 0 * t
        g = mix(tile(c, DEEP), tile(c, NIGHT), step(-0.2, 0.3, c.N[:, 2] + 0.3 * hand(c.P, 0.15, 3)))
        g = mix(g, tile(c, MOSS_), step(0.62, 0.80, c.N[:, 2] + 0.15 * k))
        tip = step(0.80, 0.92, t)
        g = mix(g, tile(c, ACID), tip)
        d = plain(c, g, 0.7, edge=MOSS_, edgy=0.4)
        d["emit"] = (0.8 * tip).astype(np.float32)
        return d
    out = []
    for i in range(N):
        p = root_path(i)
        out.append(limb(p, [0.09, 0.10, 0.085, 0.048, 0.016], (7, 10), (26, 90), skin).on(chain([f"root{i}", f"tip{i}"], [p[0], p[2], p[4]])).set(name="root", dens=0.7))
    return out


def strands():
    """Threads that hang from the lip, each with a drop of light."""
    out = []

    def drop(c):
        d = plain(c, tile(c, LIGHT), 0.4, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    for i in range(N):
        a = angle(i) + (0.16 if i % 2 else -0.13)
        l = (0.52, 0.34, 0.60, 0.38, 0.48, 0.30, 0.56, 0.42)[i]
        o = cap_fn()(np.array([-a / TAU]), np.array([0.59]))[0]
        out.append(limb([o + V(0, 0, 0.03), o + out_(a) * 0.01 - V(0, 0, l * 0.5), o - V(0, 0, l)], [0.016, 0.012, 0.012], (4, 4), (10, 30), lambda c: plain(c, tile(c, ACID), 0.5, edgy=0.0), up=(1, 0, 0)).on(f"thread{i}").set(name="thread", dens=0.5, alone=True))
        out.append(ball(0.050, 7, 20, drop).scale(1, 1, 1.25).move(*(o - V(0, 0, l + 0.03))).on(f"thread{i}").set(name="drop", dens=0.5, alone=True))
    return out


IN = CC + V(0, 0, 0.66)       # where the small one comes out
K = 0.46


def inner():
    """The same again."""
    at = IN + V(0, 0, 0.62)

    def skin(c):
        f = np.sin(np.arctan2(c.P[:, 1], c.P[:, 0]) * 6)
        d = plain(c, mix(tile(c, ACID), tile(c, LIGHT), step(-0.3, 0.2, f)), 0.6, edgy=0.0)
        d["emit"][:] = 0.9
        return d
    return [loft(cap_fn(K, at, 0.9), (20, 14), (120, 70), cap_skin(at, K, True)).on("inner").set(name="inner cap", dens=1.1, soft=70, ghost=True, alone=True),
            limb([IN - V(0, 0, 0.10), IN + V(0, 0, 0.10), IN + V(0, 0, 0.35), at + V(0, 0, 0.08)], [0.34, 0.17, 0.09, 0.08], (12, 7), (40, 50), skin, up=(1, 0, 0)).on("inner").set(name="inner veil", dens=0.9, ghost=True, alone=True)]


def underneath(textures=True):
    brush.TONES = (0.05, 0.84)      # black green is to be black
    m = Model("underneath", "plants", size=1024)
    m.bone("body", (0, 0, 0.30))
    m.bone("neck", (0, 0, 1.55), "body")
    m.bone("cap", CC, "neck")
    m.bone("tip", CC + V(0.9, 0, 0.30), "cap")
    m.bone("inner", IN - V(0, 0, 0.20), "cap")
    for i in range(N):
        d = out_(angle(i))
        a = np.array([angle(i)])
        m.bone(f"rim{i}", CC + d * R * JOINT + V(0, 0, float(dome(a, np.array([JOINT]))[0]) - 0.10), "cap")
        m.bone(f"lip{i}", CC + d * R * LIP + V(0, 0, float(dome(a, np.array([LIP]))[0]) - 0.08), f"rim{i}")
        m.bone(f"veil{i}", d * 0.36 + V(0, 0, 1.80), "neck")
        m.bone(f"hem{i}", d * 0.62 + V(0, 0, 0.84), f"veil{i}")
        p = root_path(i)
        m.bone(f"root{i}", p[0], "body")
        m.bone(f"tip{i}", p[2], f"root{i}")
        b = angle(i) + (0.16 if i % 2 else -0.13)
        m.bone(f"thread{i}", cap_fn()(np.array([-b / TAU]), np.array([0.59]))[0], f"lip{i}")
    m.add(cap(), veil(), stem(), roots(), strands(), inner())
    import underneath_motion
    underneath_motion.clips(m)
    m.build(textures)
    return m
