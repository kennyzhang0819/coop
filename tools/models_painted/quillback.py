"""The Quillback, painted: five tiers of broad blades like a rising sun, pale with one dark band and the owner's colour on the
points; under them a shaggy digger with a badger's stripes, dark hands and the mask of bone."""
import math

from beasts_brush import Locks, flames, furrows, glare, locked, strands, tile
from brush import *
from shapes import norm


def v3(*a):
    return np.array(a, float)


def tiers():
    """(place along the back, how far it leans back, length, blades to a side, how far round, bone), the front one upright."""
    out = []
    for i, (x, lean, l, n, spread, bone) in enumerate(((0.03, 24, 0.54, 3, 74, "fan0"), (-0.11, 42, 0.70, 3, 80, "fan1"), (-0.21, 66, 0.44, 1, 42, "fan1"), (-0.30, 60, 0.64, 3, 78, "fan2"), (-0.45, 80, 0.50, 2, 62, "fan2"))):
        for k in range(n + 1):
            a = math.radians(spread * (k + (0.28 if i in (1, 4) and k else 0)) / n)
            ln = math.radians(lean + 9 * math.sin(a))
            p = (x, 0.19 * math.sin(a), 0.50 + 0.17 * math.cos(a) - (0, 0, 0.03, 0.07, 0.15)[i])
            d = (-math.sin(ln), math.sin(a) * math.cos(ln) * 1.05, math.cos(a) * math.cos(ln) + 0.10)
            out.append((p, d, l * (1 - 0.30 * math.sin(a) ** 2), (0.15, 0.19, 0.18, 0.19, 0.18)[i] - 0.012 * k, (0.9, 0.25 * math.sin(a), 0.55), "shot" if i == 1 and k % 2 else bone))
    return out


def quill(c):
    """Dark root, pale blade, one dark band, and the owner's point over more than a third of it."""
    s, x = c.q[:, 2], np.abs(c.q[:, 1])
    t = s - 0.06 * x
    a = mix(np.tile(rgb("#4a2f20"), (c.n, 1)), np.tile(rgb("#b9a587"), (c.n, 1)), step(0.20, 0.32, t))
    a = mix(a, np.tile(rgb("#3a241a"), (c.n, 1)), step(0.42, 0.45, t))
    team = step(0.49, 0.52, t)
    a = mix(a, np.tile(np.array((0.52, 0.51, 0.53), np.float32), (c.n, 1)) * (1 + 0.45 * step(0.74, 0.86, s))[:, None], team)
    a = a * ((1 + 0.14 * (c.q[:, 0] - 0.5)) * (1 - 0.18 * step(0.12, 0.0, x)))[:, None]
    d = paint.plain(c, np.clip(a, 0, 1), 0.8, 0.0, 0.0, edgy=0.45)
    d["team"] = team
    return d


def form(hd):
    """His own clay: a hump of shoulder over a low head, haunches like a bear's, forearms made to dig."""
    from beasts_kit import Clay
    c = Clay(0.0075)
    f = (-1, 0, -0.45)
    c.tube([(0.40, 0, 0.47), (0.22, 0, 0.50), (0.04, 0, 0.48)], [(0.18, 0.17), (0.235, 0.225), (0.235, 0.215)], bone="chest", flow=f, tag="trunk")
    c.tube([(0.08, 0, 0.48), (-0.18, 0, 0.47), (-0.42, 0, 0.41), (-0.60, 0, 0.35)], [(0.235, 0.215), (0.255, 0.230), (0.235, 0.205), (0.09, 0.09)], bone="body", flow=f, tag="trunk")
    h = dict(bone="head", tag="head")
    c.tube([(0.34, 0, 0.52), (0.50, 0, 0.535), (0.62, 0, 0.505)], [(0.185, 0.175), (0.160, 0.145), (0.110, 0.105)], k=0.06, flow=(-1, 0, 0.05), **h)
    c.tube([(0.60, 0, 0.500), (0.76, 0, 0.445), (0.90, 0, 0.400)], [(0.100, 0.085), (0.060, 0.055), (0.040, 0.040)], k=0.05, flow=(-1, 0, 0), **h)
    c.ball((0.535, 0.128, 0.450), (0.10, 0.050, 0.070), k=0.022, d=(1, -0.3, 0.1), flow=(-1, 0.35, -0.4), sides=True, **h)
    c.ball((0.912, 0, 0.408), (0.030, 0.040, 0.032), k=0.008, **h)
    c.ball((0.938, 0.018, 0.408), 0.012, k=0.006, bone="head", cut=True, sides=True)
    c.ball(hd.EYE + norm(hd.LOOK[None])[0] * 0.012, 0.030, k=0.010, bone="head", cut=True, sides=True)
    c.tube([(0.62, 0, 0.385), (0.86, 0, 0.350)], [(0.060, 0.026), (0.030, 0.016)], k=0.014, bone="head", cut=True)
    e = dict(bone="ear.L", up=(0.9, 0.3, 0.3), sides=True)
    c.tube([(0.440, 0.140, 0.615), (0.400, 0.190, 0.690), (0.350, 0.215, 0.745)], [(0.050, 0.020), (0.052, 0.016), (0.012, 0.008)], k=0.016, flow=(-0.4, 0.3, 1), tag="limbear", **e)
    c.tube([(0.466, 0.156, 0.635), (0.425, 0.198, 0.692), (0.380, 0.216, 0.728)], [(0.033, 0.012), (0.034, 0.010), (0.006, 0.005)], k=0.005, cut=True, **e)
    t = dict(sides=True, tag="trunk")
    c.muscle((0.10, 0.10, 0.70), (0.29, 0.245, 0.38), 0.135, 0.62, k=0.020, bone="legF.L", flow=(-0.5, 0, -1), **t)
    c.muscle((0.36, 0.05, 0.42), (0.28, 0.17, 0.30), 0.085, 0.85, k=0.022, bone="chest", flow=(-0.4, 0, -1), **t)
    c.muscle((-0.18, 0.11, 0.64), (-0.35, 0.255, 0.32), 0.165, 0.64, k=0.020, bone="legB.L", flow=(-0.5, 0, -1), **t)
    fl = dict(sides=True, tag="limbF")
    c.muscle((0.27, 0.225, 0.46), (0.14, 0.265, 0.25), 0.108, 0.9, k=0.022, bone="legF.L", flow=(-0.4, 0, -1), **fl)
    c.tube([(0.155, 0.265, 0.29), (0.205, 0.278, 0.21), (0.235, 0.276, 0.145), (0.25, 0.275, 0.10)], [(0.070, 0.078), (0.082, 0.086), (0.060, 0.060), (0.058, 0.056)], k=0.024, bone="foreF.L", flow=(-0.25, 0, -1), **fl)
    c.tube([(0.25, 0.275, 0.10), (0.30, 0.275, 0.055)], [(0.066, 0.056), (0.078, 0.050)], k=0.020, bone="pawF.L", flow=(0.3, 0, -1), **fl)
    bl = dict(sides=True, tag="limbB")
    c.muscle((-0.31, 0.205, 0.45), (-0.19, 0.265, 0.23), 0.130, 0.85, k=0.022, bone="legB.L", flow=(-0.4, 0, -1), **bl)
    c.tube([(-0.205, 0.265, 0.26), (-0.30, 0.275, 0.18), (-0.36, 0.275, 0.12)], [(0.080, 0.088), (0.066, 0.074), (0.048, 0.054)], k=0.024, bone="shinB.L", flow=(-0.5, 0, -1), **bl)
    c.tube([(-0.36, 0.275, 0.12), (-0.29, 0.275, 0.055)], [(0.054, 0.052), (0.074, 0.048)], k=0.020, bone="pawB.L", flow=(0.4, 0, -1), **bl)
    for b, x in (("pawF.L", 0.30), ("pawB.L", -0.285)):
        for dy, dx in hd.TOES:
            c.tube([(x, 0.275 + dy * 0.6, 0.060), (x + dx * 0.7, 0.275 + dy, 0.060), (x + dx, 0.275 + dy * 1.05, 0.038)], [(0.028, 0.034), (0.032, 0.039), (0.027, 0.028)], k=0.009, bone=b, flow=(1, 0, -0.5), sides=True, tag="limbF" if b == "pawF.L" else "limbB", n=4)
    return c.fire()


def mask(hd):
    """A skull grown over the face: brows that end in spurs, deep sockets the eyes burn in, a split down the keel."""
    from beasts_kit import Clay
    c = Clay(0.006)
    h = dict(bone="head", tag="mask")
    c.tube([(0.44, 0, 0.640), (0.60, 0, 0.600), (0.74, 0, 0.500), (0.905, 0, 0.428)], [(0.110, 0.080), (0.118, 0.075), (0.070, 0.054), (0.046, 0.034)], k=0.02, **h)
    c.tube([(0.690, 0.045, 0.610), (0.610, 0.120, 0.660), (0.500, 0.185, 0.700), (0.400, 0.225, 0.770)], [(0.026, 0.024), (0.036, 0.028), (0.028, 0.022), (0.005, 0.005)], k=0.030, sides=True, **h)
    c.tube([(0.60, 0.118, 0.560), (0.68, 0.112, 0.490), (0.76, 0.078, 0.455)], [(0.020, 0.020), (0.022, 0.022), (0.012, 0.016)], k=0.030, sides=True, **h)
    c.tube([(0.52, 0, 0.705), (0.70, 0, 0.585), (0.88, 0, 0.466)], [(0.020, 0.018), (0.016, 0.016), (0.014, 0.010)], k=0.022, **h)
    c.ball(hd.EYE + v3(0.010, 0.012, 0.004), (0.050, 0.040, 0.034), k=0.008, d=(1, -0.5, -0.25), cut=True, sides=True, **h)
    c.ball((0.895, 0.020, 0.448), (0.030, 0.011, 0.018), k=0.005, d=(1, 0.1, -0.4), cut=True, sides=True, **h)
    c.tube([(0.30, 0, 0.42), (0.62, 0, 0.440), (0.95, 0, 0.345)], [(0.30, 0.095), (0.30, 0.070), (0.2, 0.055)], k=0.006, cut=True, **h)
    c.ball((0.325, 0, 0.58), (0.11, 0.17, 0.30), k=0.02, cut=True, **h)
    return c.fire()


def skull(hd):
    """Old bone: greyish, brown where it meets the hide, two cracks, sockets dark."""
    def s(c):
        P = c.P * np.where(c.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        x, y, z = P.T
        a = mix(tile("#c9bda6", c.n), tile("#8d7a66", c.n), step(0.53, 0.44, x + 0.03 * np.sin(y * 60)) * step(0.20, 0.15, y))
        crack = lambda d, w: step(w, w * 0.45, np.abs(d))
        k = crack(y - 0.030 - 0.42 * (0.66 - x) - 0.010 * np.sin(x * 80), 0.0055) * step(0.45, 0.47, x) * step(0.66, 0.64, x)
        k = np.maximum(k, crack((x - 0.76) + 0.5 * (z - 0.49) + 0.010 * np.sin(y * 110), 0.006) * step(0.085, 0.07, y))
        k = np.maximum(k, step(0.070, 0.046, np.linalg.norm(P - hd.EYE, axis=1)))
        d = paint.plain(c, mix(a, tile("#2a1a18", c.n), k * 0.92), 0.8, 0.0, 0.0, edgy=0.8)
        d["h"] -= 0.004 * k
        return d
    return s


def coat(hd):
    """A pale hood with a badger's dark stripe through eye and ear, russet flanks, a dark back under the quills, dark hands."""
    def g(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        t = lambda c: tile(c, len(P))
        wob = 0.020 * np.sin(x * 21 + y * 9) + 0.012 * np.sin(z * 37)
        a = t("#5e4230")
        a = mix(a, t("#806148"), step(0.47, 0.40, z + wob) * step(0.20, 0.28, z) * step(-0.5, -0.1, x))
        a = mix(a, t("#a08a6e"), step(0.25, 0.30, x + 0.25 * (z - 0.45) + wob))
        a = mix(a, t("#33211b"), step(0.25, 0.16, z + wob))
        a = mix(a, t("#2b1a17"), step(0.55, 0.60, z + wob + 0.12 * np.clip(-x, 0, 1)) * step(0.19, 0.14, x + wob))
        stripe = step(0.050, 0.030, np.abs(y - 0.128 - 0.14 * (0.64 - x)) * 0.8 + np.maximum(0.50 - z, 0)) * step(0.36, 0.41, x) * step(0.47, 0.50, z)
        a = mix(a, t("#2b1a17"), np.maximum(stripe, step(0.640, 0.665, z) * step(0.11, 0.13, y) * step(0.33, 0.35, x)) * 0.95)
        return mix(a, t("#1a0f0c"), step(0.088, 0.060, np.linalg.norm(np.column_stack([x, y, z]) - hd.EYE, axis=1)))
    return g


RUFF = [((0.43, 0, 0.690), (-1, 0, 0.30), 0.32, 0.17, (0.4, 0, 1), "chest"), ((0.42, 0.095, 0.670), (-1, 0.25, 0.16), 0.33, 0.17, (0.3, 0.6, 1), "chest"), ((0.41, 0.165, 0.600), (-1, 0.34, -0.10), 0.34, 0.17, (0.3, 1, 0.5), "chest"),
        ((0.40, 0.195, 0.500), (-1, 0.34, -0.42), 0.32, 0.17, (0.2, 1, 0), "chest"), ((0.40, 0.165, 0.400), (-0.8, 0.22, -0.75), 0.28, 0.16, (0.2, 1, -0.3), "chest"), ((0.42, 0.055, 0.350), (-0.5, 0.15, -0.9), 0.20, 0.14, (1, 0.5, -0.4), "chest")]
CHEEK = [((0.56, 0.155, 0.47), (-1, 0.40, -0.15), 0.21, 0.11, (0.1, 1, 0.1), "head"), ((0.57, 0.140, 0.41), (-1, 0.32, -0.55), 0.20, 0.10, (0.1, 1, -0.2), "head")]
HAM = [((-0.27, 0.295, 0.47), (-0.9, 0.16, -0.50), 0.26, 0.16, (0, 1, 0), "legB.L"), ((-0.24, 0.318, 0.32), (-0.9, 0.12, -0.35), 0.21, 0.13, (0, 1, 0), "legB.L"), ((0.16, 0.315, 0.36), (-0.95, 0.12, -0.30), 0.20, 0.13, (0, 1, 0), "legF.L"),
       ((0.06, 0.245, 0.34), (-0.9, 0.10, -0.50), 0.22, 0.15, (0, 1, -0.4), "chest"), ((-0.10, 0.245, 0.33), (-0.9, 0.10, -0.40), 0.20, 0.15, (0, 1, -0.4), "body"), ((-0.58, 0, 0.40), (-1, 0, -0.30), 0.22, 0.15, (-0.3, 0, 1), "body"),
       ((-0.55, 0.09, 0.37), (-1, 0.20, -0.45), 0.20, 0.13, (-0.3, 1, 0.2), "body")]


def quillback(textures=True):
    import quillback as hd
    hd.EYE = v3(0.648, 0.108, 0.578)
    hd.LOOK = v3(0.66, 0.60, 0.42)
    col = hd.coat = coat(hd)
    hd.mask = lambda: mask(hd)
    clay = form(hd)
    hd.body = lambda: clay
    hd.iris = lambda at, look, r, *a, **k: glare(at, look, r, core="#ffd27a", rim="#ff3c10", lid="#160c0a", up=(0.35, -0.5, 1), high=0.8, wide=1.0)
    m = take("quillback")
    without(m, "lock", "0", "1", "2", "3")
    fold = lambda P: P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    head = lambda P: step(0.42, 0.52, P[:, 0])
    leg = lambda P: step(0.32, 0.22, P[:, 2])
    size = lambda P: 0.23 - 0.10 * head(P) - 0.09 * leg(P)
    bare = lambda P, N: (1 - step(0.68, 0.74, P[:, 0])) * (1 - step(0.075, 0.055, np.linalg.norm(fold(P) - hd.EYE, axis=1))) * (1 - 0.9 * step(0.10, 0.06, P[:, 2])) * (1 - step(0.635, 0.655, P[:, 2]) * step(0.34, 0.36, P[:, 0]) * step(0.11, 0.13, fold(P)[:, 1]))
    locks = Locks(clay, 560, size, lambda P: size(P) * 0.42, lambda P, N: 0.4 + 0.6 * np.maximum(head(P), leg(P)), 5)
    line = furrows(clay, 0.012, ("trunk", "limbF", "limbB"))

    def skin(c):
        q = fold(c.P)
        a = mix(col(c.P), tile("#6a4038", c.n), step(0.66, 0.74, q[:, 0]) * 0.9)
        a = mix(a, tile("#0c0708", c.n), step(0.893, 0.900, q[:, 0]))
        return paint.plain(c, a * (1 - 0.35 * line(c.P) * (1 - head(c.P)))[:, None], 0.9, 0.0, 0.0, edgy=0.5)
    m.parts[0].skins[0] = locked(skin, locks, bare, root=0.58, tip=1.32)
    gum = lambda c: paint.plain(c, mix(tile("#4a3226", c.n), tile("#7a3434", c.n), step(0.375, 0.385, c.P[:, 2] + 0.25 * (c.P[:, 0] - 0.7)) * step(0.60, 0.64, c.P[:, 0])), 0.9, 0.0, 0.0, edgy=0.5)
    for p in m.parts[2:4]:
        p.skins = [gum]
    for p in m.parts[4:6]:
        p.skins = [skull(hd)]
    m.add(flames(tiers(), quill, "quill", thick=0.24, hook=0.06, lo=(4, 6), root=0.5, taper=1.45, side=0.0),
          flames(RUFF, strands("#97826a", tip=1.45), "ruff"), flames(CHEEK, strands("#ab987f"), "cheek", side=0.5), flames(HAM, strands("#5c4332", tip=1.6), "ham"))
    swell(m, {"head": 1.12, "jaw": (1.12, "head"), "ear.L": (1.12, "head"), "ear.R": (1.12, "head"), "pawF.L": 1.22, "pawF.R": 1.22, "pawB.L": 1.14, "pawB.R": 1.14})
    m.build(textures)
    return m
