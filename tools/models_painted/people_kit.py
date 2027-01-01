"""People from the hips up, large: the commanders. A head of clay with eyes that look, lids that blink, brows that move; what the three
have in common so that they are one set. Eyes at z = 1.72, hips at 0, crown about 2.0. Pictures: tools/hud/people.gd."""
import math
import os

import model
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from beasts_kit import Clay, horn
from brush import *
from shapes import limb, loft

V = lambda *a: np.array(a, float)
EYE = 1.72


class Face:
    """at: between the eyes' level and the ears. wide: of the jaw; heavy: brow and cheeks; eye: size; gap: eyes from the middle."""

    def __init__(self, m, at=(0.02, 0, EYE), wide=1.0, heavy=1.0, eye=0.060, gap=0.092, nose=1.0, hook=0.0, chin=1.0, lips=1.0, neck=0.135, up="chest", long=1.0, smile=0.0, hollow=0.0, edge=1.0):
        self.m, self.at, self.eye, self.gap, self.up = m, V(*at), eye, gap, up
        self.long, self.smile = long, smile
        o = self.at
        m.bone("neck", tuple(o + (-0.10, 0, -0.42)), up)
        m.bone("head", tuple(o + (-0.07, 0, -0.18)), "neck")
        self.E = o + (0.150, gap, 0.0)
        m.bone("eye.L", tuple(self.E), "head")
        m.bone("lid.L", tuple(self.E), "head")
        m.bone("brow.L", tuple(self.E + (0.05, 0.01, 0.07)), "head")
        c = self.clay = Clay(0.0052)
        A = lambda x, y, z: tuple(o + (x, y, z * (long if z < 0 else 1)))
        h = dict(bone="head")
        c.ball(A(-0.055, 0, 0.085), (0.262, 0.215, 0.235), k=0.08, tag="a", **h)
        c.ball(A(0.050, 0, -0.060), (0.170, 0.172, 0.250), k=0.10, tag="a", **h)
        c.tube([A(-0.060, 0.150 * wide, -0.120), A(0.020, 0.142 * wide, -0.215), A(0.120, 0.070 * wide, -0.292), A(0.150, 0.0, -0.300)], [0.050, 0.058, 0.056 * chin, 0.056 * chin], k=0.10 - 0.05 * edge, sides=True, tag="a", **h)
        c.ball(A(0.182, 0, -0.292), (0.052 * chin, 0.064 * chin, 0.050 * chin), k=0.07, tag="a", **h)
        c.ball(A(0.122, 0.128, -0.078), (0.066, 0.054 * heavy, 0.036 * heavy), k=0.045 - 0.018 * edge, sides=True, tag="a", **h)
        if hollow:
            c.ball(A(0.135, 0.165, -0.165), (0.060, 0.030 + 0.03 * hollow, 0.060), k=0.07, sides=True, cut=True, **h)
        c.tube([A(0.195, 0.0, 0.062), A(0.196, 0.070, 0.082), A(0.140, 0.158, 0.060)], [0.030 * heavy, 0.036 * heavy, 0.028 * heavy], k=0.05, sides=True, tag="a", **h)
        c.ball((self.E + (0.062, 0, 0.002)), (0.055, eye * 1.06, eye * 0.80), k=0.040, sides=True, cut=True, **h)
        z = -0.110 * nose
        c.tube([A(0.196, 0, 0.040), A(0.236 + 0.022 * hook, 0, -0.010), A(0.268 * (0.5 + 0.5 * nose) + 0.012 * hook, 0, z + 0.030), A(0.272 * (0.5 + 0.5 * nose) - 0.010 * hook, 0, z - 0.018 * hook)], [0.026, 0.029, 0.037 * nose, 0.034 * nose], k=0.030, tag="a", **h)
        c.ball(A(0.228, 0.036 * nose, z - 0.006), (0.032, 0.022 * nose, 0.022 * nose), k=0.018, sides=True, tag="a", **h)
        c.ball(A(0.236, 0.016 * nose, z - 0.034), (0.016, 0.010, 0.007), k=0.010, sides=True, cut=True, **h)
        L = self.lip = A(0.212, 0, -0.203)
        m.bone("corner.L", tuple(L + V(-0.036, 0.080, 0)), "head")
        u, w, hc = smile, 0.076 + 0.016 * smile, dict(bone="corner.L")
        top = [L + V(0.002, 0, 0.012), L + V(-0.008, 0.034, 0.016 + 0.006 * u), L + V(-0.042, w, 0.006 + 0.032 * u)]
        low_ = [L + V(0, 0, -0.024 - 0.014 * u), L + V(-0.012, 0.034, -0.021 - 0.006 * u), L + V(-0.042, w - 0.006, 0.000 + 0.026 * u)]
        for path, r0 in ((top, 0.014), (low_, 0.018)):
            c.tube(path[:2], [r0 * lips, r0 * 0.94 * lips], k=0.016, sides=True, tag="a", **h)
            c.tube(path[1:], [r0 * 0.94 * lips, 0.006], k=0.016, sides=True, tag="a", **hc)
        gap = 0.0045 + 0.0135 * u
        mid = [L + V(0.016, 0, -0.005 - 0.004 * u), L + V(0.004, 0.036, -0.002 + 0.000 * u), L + V(-0.030, w + 0.008, 0.004 + 0.032 * u)]
        c.tube(mid, [(0.030, gap), (0.030, gap * 0.9), (0.020, 0.004)], k=0.006, sides=True, cut=True, n=12, **h)
        if u:
            self.mid = mid
        for p, r in (((-0.045, 0.214, -0.020), (0.018, 0.018, 0.060)), ((-0.070, 0.225, 0.006), (0.030, 0.015, 0.050)), ((-0.050, 0.208, -0.068), (0.018, 0.015, 0.024))):
            c.ball(A(*p), r, k=0.022, sides=True, tag="e", **h)
        c.ball(A(-0.052, 0.236, -0.004), (0.014, 0.010, 0.032), k=0.014, sides=True, cut=True, **h)
        c.tube([A(-0.080, 0, -0.140), A(-0.100, 0, -0.380), A(-0.120, 0, -0.560)], [neck, neck * 0.98, neck * 1.25], k=0.06, bone="neck", tag="n")

    def parts(self, skin, iris="#7a5a2c", tris=3200, lid_rest=24, lash=0.5):
        c = self.clay
        c.fire()
        soften(c, 1.0)
        out = [*both(even(c.part(tris, [skin], off=0.003, regions=c.cuts).set(dens=3.2, name="face")))]
        E, r = self.E, self.eye

        def ball(t):
            q = (np.where(t.P[:, 1:2] < 0, t.P * (1, -1, 1), t.P) - E) / r
            d = np.hypot(q[:, 1] + 0.02, q[:, 2])
            a = mix(tile("#c9b9a4", t.n), tile("#efe6d6", t.n), step(-0.1, -0.5, q[:, 2] - 0.3))
            ring = d + 9 * (q[:, 0] < 0)
            a = mix(a, tile("#2a1a16", t.n), step(0.60, 0.57, ring))
            a = mix(a, mix(tile(iris, t.n) * 0.62, tile(iris, t.n) * 1.25, step(0.25, -0.30, q[:, 2])), step(0.53, 0.50, ring))
            a = mix(a, tile("#120c0e", t.n), step(0.27, 0.24, ring))
            return paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        if self.smile:
            L = V(*self.lip)

            def row(z0, z1, deep):
                def fn(u, v):
                    y = (u - 0.5) * 2 * 0.092
                    rise = 0.032 * self.smile * (np.abs(y) / 0.085) ** 1.8
                    return np.stack([L[0] - 0.016 - deep - 3.4 * y ** 2, y, L[2] + rise + z0 + (z1 - z0) * v], -1)
                return fn

            def ivory_(t):
                n = np.round((t.P[:, 1] + 0.008) / 0.0215)
                edge_ = np.abs((t.P[:, 1] + 0.008) / 0.0215 - n - 0.0)
                a = mix(tile("#e6dabd", t.n), tile("#a8937a", t.n), step(0.43, 0.48, edge_))
                a = mix(a, tile("#2a1412", t.n), (n == 2).astype(np.float32))      # the one that is missing
                return paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.1)
            dark = lambda t: paint.plain(t, tile("#2a1412", t.n), 0.9, 0.0, 0.0, edgy=0.0)
            out.append(sheet(lambda u, v: row(-0.034, 0.030, 0.0)(1 - u, v), (14, 2), (90, 16), 0.006, ivory_).on("head").set(name="teeth", dens=2.2))
            out.append(sheet(lambda u, v: row(-0.050, 0.030, 0.014)(1 - u, v), (12, 3), (50, 20), 0.006, dark).on("head").set(name="mouth", dens=0.8))
        out += both(globe((r, r, r), (14, 10), (70, 50), ball).move(*E).on("eye.L").set(ghost=True, dens=2.4, name="eye"))

        def glint(t):
            d = paint.plain(t, tile("#fffdf4", t.n), 0.3, 0.0, 0.0, edgy=0.0)
            d["emit"][:] = 0.9
            return d
        for s in (1, -1):      # the same side in both, or it is no light
            out.append(globe((0.005, 0.0085, 0.0085), (8, 6), (16, 12), glint).move(E[0] + r * 0.955, E[1] * s + 0.016, E[2] + 0.020).on("head").set(ghost=True, name="glint"))

        def lid(lo, hi, k, edge):
            def fn(u, v):
                a = np.radians(-112 + 224 * u)
                e = np.radians(lo + (hi - lo) * v)
                open_ = np.cos(a * 0.80) ** 0.6 if lo > 0 else np.cos(a * 0.80) ** 0.8
                e0 = np.radians(lo) * open_ + np.radians(2) * (1 - open_)
                e = e0 + (np.radians(hi) - e0) * v
                R = r * k
                return E + np.stack([R * np.cos(e) * np.cos(a), R * np.cos(e) * np.sin(a), R * np.sin(e)], -1)

            def s(t):
                d = skin(t)
                v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
                d["col"] = mix(d["col"] * 0.93, tile("#2a1815", t.n), step(edge, edge * 0.6, v)).astype(np.float32)
                d["team"] = d["team"] * step(edge * 0.6, edge, v).astype(np.float32)
                return d
            return sheet(fn if lo < 0 else (lambda u, v: fn(1 - u, v)), (12, 4), (80, 30), 0.010, s)
        out += both(lid(lid_rest, 105, 1.10, 0.16 * lash * 2).on("lid.L").set(ghost=True, dens=2.0, name="lid"))
        out += both(lid(-24, -100, 1.08, 0.08).on("head").set(ghost=True, dens=2.0, name="lower lid"))
        return out

    def rel(self, P):
        """Places of texels, in the face's own frame, both halves as the left."""
        q = np.where(P[:, 1:2] < 0, P * (1, -1, 1), P) - self.at
        q[:, 2] = np.where(q[:, 2] < 0, q[:, 2] / self.long, q[:, 2])
        return q


def size():
    """Of the pictures; drafts are quicker with half."""
    return 1024 if model.DRAFT and not os.environ.get("FINE") else 2048


def soften(c, by=1.5):
    """A face has no grid."""
    from scipy import ndimage
    c.F = ndimage.gaussian_filter(c.F, by)
    c.G = np.stack([ndimage.gaussian_filter(g, 1.6) for g in np.gradient(c.F, c.cell)], 0).astype(np.float32)


def even(part, laps=14):
    """Takes the steps of the grid out of clay."""
    from scipy.sparse import coo_matrix, diags
    g = part.hi
    F = np.array(g.f)
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    n = len(g.v)
    A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
    A.data[:] = 1
    once = coo_matrix((np.ones(len(e)), (np.minimum(e[:, 0], e[:, 1]), np.maximum(e[:, 0], e[:, 1]))), (n, n)).tocsr()
    rim = np.zeros(n, bool)
    o = once.tocoo()
    lone = o.data == 1
    rim[o.row[lone]] = rim[o.col[lone]] = True
    W = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    v = g.v
    for k in range(laps):
        for f in (0.55, -0.57):
            v = np.where(rim[:, None], v, v + f * (W @ v - v))
    g.v = v
    return part


def flesh(f, base="#a88168", deep="#7b5a4d", high="#c9a68c", red="#a8685a", lip="#8f564c", age=0.5, beard=None, more=None):
    """Skin in few flat tones: lit forehead and nose, warm cheeks, hollow temples, lines of age."""
    def s(t):
        q = f.rel(t.P)
        x, y, z = q.T
        T = lambda k: tile(k, t.n)
        front = step(0.02, 0.10, x)
        N = t.N * np.where(t.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        n1 = 0.03 * (paint.noise(t.P, 0.12, 2, 8) - 0.5)
        side_ = N[:, 1] - 0.55 * N[:, 0] + n1      # how far a plane has turned to the side
        a = mix(T(base), T(high), step(0.36, 0.44, 0.85 * N[:, 2] + 0.22 * N[:, 0] - 0.10 * np.abs(N[:, 1])) * step(-0.14, -0.11, z))
        a = mix(a, T(deep), 0.75 * step(0.66, 0.74, side_ - 0.20 * N[:, 2]))
        a = mix(a, T(deep), 0.60 * step(0.42, 0.50, -N[:, 2] + n1) * front)      # what looks down
        a = mix(a, T(deep), 0.8 * step(0.35, 0.47, N[:, 1] + n1) * step(0.190, 0.205, x) * step(0.060, 0.050, y))      # the nose's side
        a = mix(a, T(red), 0.42 * step(1.0, 0.75, np.hypot((y - 0.122) / 0.066, (z + 0.088) / 0.046)) * front)
        a = mix(a, T(red), 0.70 * step(1.0, 0.7, np.hypot(y / 0.048, (z + 0.108) / 0.038)) * step(0.215, 0.230, x))
        a = mix(a, T(red), 0.75 * step(0.0, 0.03, y - 0.205) * step(0.05, 0.02, x))      # ears
        a = mix(a, T(deep), 0.75 * step(1.0, 0.8, np.hypot((y - f.gap - 0.006) / 0.080, (z - 0.006) / 0.054)) * step(0.212, 0.195, x) * front)
        L = V(*f.lip) - f.at
        bow = 0.032 * f.smile * (y / 0.085) ** 1.8 + 0.004
        zz = z * f.long - L[2] - bow
        m_ = np.hypot(y / (0.078 + 0.016 * f.smile), (zz + 0.006) / (0.026 + 0.012 * f.smile))
        a = mix(a, T(lip), (0.85 - 0.35 * f.smile) * step(1.0, 0.90, m_) * step(0.12, 0.14, x))
        a = mix(a, mix(T(lip), T(high), np.full(t.n, 0.45)), step(1.0, 0.85, np.hypot(y / 0.040, (zz + 0.022 + 0.014 * f.smile) / 0.007)) * step(0.14, 0.16, x))      # light on the lower lip
        a = mix(a, T("#3c2220"), step(0.0060, 0.0042, np.abs(zz + 0.004)) * step(0.098 + 0.012 * f.smile, 0.090 + 0.012 * f.smile, y) * step(0.11, 0.13, x))

        def line(path, w):
            d, k = _near(np.column_stack([y, z]), path)
            return step(w, w * 0.70, d / (0.25 + 0.75 * np.sin(np.pi * np.clip(k, 0.03, 0.97)))) * front
        if age:
            k = line([(0.050, -0.096), (0.078, -0.134), (0.098 + 0.012 * f.smile, -0.196)], 0.0085)
            k = np.maximum(k, line([(f.gap + 0.072, 0.008), (f.gap + 0.100, 0.024)], 0.005))
            k = np.maximum(k, line([(f.gap + 0.074, -0.006), (f.gap + 0.104, -0.014)], 0.005))
            k = np.maximum(k, line([(f.gap - 0.040, -0.062), (f.gap + 0.005, -0.076), (f.gap + 0.050, -0.062)], 0.005))
            k = np.maximum(k, line([(0.0, 0.148), (0.05, 0.154), (0.105, 0.144)], 0.005) * 0.8)
            k = np.maximum(k, line([(0.0, 0.186), (0.045, 0.190), (0.090, 0.180)], 0.005) * 0.8)
            a = mix(a, T(deep) * 0.50, k * min(1.0, 0.35 + age))
        if beard:
            b = step(0.0, 0.03, -(z + 0.135) + 0.25 * np.maximum(0, 0.06 - y) * 0 + 0.4 * (y - 0.06) * (y > 0.06)) * step(0.0, 0.03, x + 0.10)
            a = mix(a, T(beard), 0.55 * b * (1 - step(1.15, 0.95, m_)))
        d = paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.0)
        d["seamy"] = np.zeros(t.n, np.float32)
        if more is not None:
            d = more(t, q, d)
        return d
    return s


def _near(P, path):
    """Distance to a line of points, and how far along."""
    q = spline(np.column_stack([np.asarray(path, float), np.zeros(len(path))]), np.linspace(0, 1, 4 * len(path)))[:, :2]
    best, along = np.full(len(P), 9.0), np.zeros(len(P))
    for i, (a, b) in enumerate(zip(q, q[1:])):
        d = b - a
        t = np.clip((P - a) @ d / (d @ d), 0, 1)
        e = np.linalg.norm(P - a - t[:, None] * d, axis=1)
        along = np.where(e < best, (i + t) / (len(q) - 1), along)
        best = np.minimum(best, e)
    return best, along


def rows(items, skin, name, **k):
    """Big flat locks: (path of points, width, which way its flat side looks, bone). y above 0 stands on both sides unless one=True."""
    from beasts_kit import lock
    out = []
    one = k.pop("one", False)
    for i, (path, w, o, bone) in enumerate(items):
        q = lock(path, w, o, k.get("thick", 0.42), skin, k.get("lo", (6, 7)), (40, 48), strands=k.get("strands", 3), seed=i + k.get("seed", 0), root=k.get("root", 0.7), taper=k.get("taper", 1.9)).on(bone).set(name=name, ghost=True, dens=1.3)
        out += [q] if one or abs(path[0][1]) < 1e-6 else both(q)
    return out


def blink(p, k, squint=0.0):
    """k: 0 open, 1 shut."""
    a = 52 * max(0.0, k) + 14 * squint
    for s in "LR":
        p.turn(f"lid.{s}", y=a)


def gaze(p, side=0.0, up=0.0):
    for s in "LR":
        p.turn(f"eye.{s}", y=-up, z=side)


def grip(skin, nail=None, open_=0.0, index=0.0):
    """A hand closed round something: in its own frame as archer.fist, 0.11 long; what it holds runs up through (0.05, -0.016, 0). Each finger
    is of its own length and bend, knuckles stand out, the thumb lies over. open_: how loosely; index: how far that one is off."""
    palm = limb([(-0.034, 0.000, 0), (0.000, 0.005, 0.001), (0.036, 0.013, 0.002), (0.056, 0.014, 0.002)], [(0.027, 0.020), (0.034, 0.023), (0.041, 0.021), (0.039, 0.014)], (16, 8), (80, 70), skin, up=(0, 1, 0), power=2.7)
    p = [palm]
    #        height   long  first bend  second  thick
    for z, l, lift, curl, r in ((0.0315, 0.95, 0.005, 0.10, 0.0122), (0.0105, 1.06, 0.002, 0.0, 0.0130), (-0.0110, 1.00, -0.003, -0.06, 0.0124), (-0.0310, 0.80, -0.008, -0.16, 0.0106)):
        o = open_ * (1 + 6 * abs(curl)) + (index if z > 0.03 else 0)
        k = [(0.046, 0.021 + lift, z), (0.071 * (0.55 + 0.45 * l) + 0.010, 0.026 + lift, z * 1.03), (0.092 * l + 0.012 * o, 0.007 + lift * 0.5 + 0.006 * o, z * 1.05 + 0.006 * (o if z > 0.03 else 0)), (0.088 * l + 0.028 * o, -0.021 + 0.005 * o, z * 1.02 - 0.001 + 0.010 * (o if z > 0.03 else 0)), (0.062 * l + 0.046 * o, -0.043 - 0.004 * curl * 10, z * 0.97 + 0.012 * (o if z > 0.03 else 0)), (0.041 + 0.056 * o, -0.039 - 0.014 * o, z * 0.94 + 0.013 * (o if z > 0.03 else 0))]
        f = limb(k, [r * 1.05, r * 1.16, r * 0.98, r * 1.06, r * 0.94, r * 0.66], (10, 14), (44, 90), skin, bump=lambda u, v: 0.0011 * (np.exp(-((v - 0.22) / 0.05) ** 2) + np.exp(-((v - 0.60) / 0.05) ** 2)) - 0.0007 * (np.exp(-((v - 0.40) / 0.02) ** 2)))
        p.append(f)
        p.append(globe((r * 0.95, r * 0.70, r * 1.00), (9, 7), (24, 20), skin).move(k[1][0] - 0.012, k[1][1] + 0.0035, k[1][2]))
        if nail is not None:
            p.append(globe((0.0075, 0.0030, 0.0066), (8, 5), (20, 14), nail).move(k[4][0] - 0.008, k[4][1] - r * 0.80, k[4][2]))
    t = [(-0.010, -0.006, 0.026), (0.014, -0.027, 0.044), (0.046, -0.053, 0.043), (0.070, -0.061, 0.027), (0.078, -0.058, 0.012)]
    p.append(limb(t, [0.0185, 0.0175, 0.0142, 0.0140, 0.0085], (11, 11), (44, 80), skin, bump=lambda u, v: 0.0011 * np.exp(-((v - 0.52) / 0.06) ** 2)))
    if nail is not None:
        p.append(globe((0.0088, 0.0034, 0.0078), (8, 5), (20, 14), nail).move(0.068, -0.0735, 0.026))
    return [q.set(name="hand", dens=1.5) for q in p]


def put(parts, size, way, up, at, bone, flip=False):
    """Sets a hand at a wrist. flip: a right one."""
    return [q.scale(size, -size if flip else size, size).aim(way, up, at).on(bone) for q in parts]


def dab(t, tone=1.0):
    """The owner's paint on skin: opaque, in one flat tone."""
    d = paint.plain(t, tile((0.56, 0.55, 0.57), t.n) * tone, 0.9, 0.0, 0.0, edgy=0.0)
    d["team"][:] = 1.0
    return d


def stuff(col, light=1.18, dark=0.72, team=0.0, size=0.10, seed=3, edge=0.3):
    """Cloth or hide in three flat tones: lit from above, folds darker."""
    def s(t):
        c = (0.46, 0.45, 0.47) if team else col
        n = paint.noise(t.P, size, 2, seed)
        a = mix(tile(c, t.n) * dark, tile(c, t.n), step(-0.45, 0.0, t.N[:, 2] + 0.6 * (n - 0.5)))
        a = mix(a, tile(c, t.n) * light, step(0.35, 0.6, t.N[:, 2] + 0.5 * (n - 0.5)))
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=edge)
        d["team"][:] = team
        return d
    return s


def together(m):
    """All throw their baked shade on each other, as they hardly move; only what slides over an eye does not. (A ghost costs a bake of its own.)"""
    for p in m.parts:
        p.alone = p.name in ("glint", "pup spark", "lid", "gear1", "gear2")
        p.ghost = False
    return m


def tufts(items, skin, name, seed=0, split=0.34, **k):
    """Fur in tufts: each of a long point and two or three shorter ones that lean away from it. items as in rows()."""
    rnd = np.random.default_rng(seed)
    out = []
    for path, w, o, bone in items:
        P = np.array([tuple(x) for x in path], float)
        o = norm(np.asarray(o, float)[None])[0]
        d = norm((P[-1] - P[0])[None])[0]
        side = np.cross(d, o)
        L = np.linalg.norm(P[-1] - P[0])
        out.append((P, w * 0.72, o, bone))
        for s in ((1, -1) if rnd.random() < 0.75 else (rnd.choice((1, -1)),)):
            g, turn = rnd.uniform(0.58, 0.88), rnd.uniform(0.6, 1.2) * split * s
            t = np.linspace(0, 1, len(P))[:, None]
            Q = P[0] + (P - P[0]) * g + side * (t ** 1.3) * L * g * turn + side * s * w * 0.16 - o * 0.012 * (1 + t) + np.array((0, 0, 1.0)) * 0.0
            out.append((Q, w * rnd.uniform(0.48, 0.66), tuple(o), bone))
    return rows([([tuple(x) for x in P], w, tuple(o), b) for P, w, o, b in out], skin, name, one=True, seed=seed * 50, **k)
