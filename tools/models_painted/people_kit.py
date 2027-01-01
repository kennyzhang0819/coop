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

    def __init__(self, m, at=(0.02, 0, EYE), wide=1.0, heavy=1.0, eye=0.060, gap=0.092, nose=1.0, hook=0.0, chin=1.0, lips=1.0, neck=0.135, up="chest", long=1.0):
        self.m, self.at, self.eye, self.gap, self.up = m, V(*at), eye, gap, up
        self.long = long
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
        c.tube([A(-0.060, 0.150 * wide, -0.120), A(0.020, 0.142 * wide, -0.215), A(0.120, 0.070 * wide, -0.292), A(0.150, 0.0, -0.300)], [0.050, 0.058, 0.056 * chin, 0.056 * chin], k=0.10, sides=True, tag="a", **h)
        c.ball(A(0.182, 0, -0.292), (0.052 * chin, 0.064 * chin, 0.050 * chin), k=0.07, tag="a", **h)
        c.ball(A(0.122, 0.128, -0.078), (0.070, 0.056 * heavy, 0.044 * heavy), k=0.045, sides=True, tag="a", **h)
        c.tube([A(0.195, 0.0, 0.062), A(0.196, 0.070, 0.082), A(0.140, 0.158, 0.060)], [0.030 * heavy, 0.036 * heavy, 0.028 * heavy], k=0.05, sides=True, tag="a", **h)
        c.ball((self.E + (0.062, 0, 0.002)), (0.055, eye * 1.06, eye * 0.80), k=0.040, sides=True, cut=True, **h)
        z = -0.110 * nose
        c.tube([A(0.196, 0, 0.040), A(0.236 + 0.022 * hook, 0, -0.010), A(0.268 * (0.5 + 0.5 * nose) + 0.012 * hook, 0, z + 0.030), A(0.272 * (0.5 + 0.5 * nose) - 0.010 * hook, 0, z - 0.018 * hook)], [0.026, 0.029, 0.037 * nose, 0.034 * nose], k=0.030, tag="a", **h)
        c.ball(A(0.228, 0.036 * nose, z - 0.006), (0.032, 0.022 * nose, 0.022 * nose), k=0.018, sides=True, tag="a", **h)
        c.ball(A(0.236, 0.016 * nose, z - 0.034), (0.016, 0.010, 0.007), k=0.010, sides=True, cut=True, **h)
        L = self.lip = A(0.212, 0, -0.203)
        c.tube([L + V(0, 0, 0.012), L + V(-0.010, 0.030, 0.016), L + V(-0.046, 0.076, 0.004)], [0.016 * lips, 0.016 * lips, 0.007], k=0.020, sides=True, tag="a", **h)
        c.tube([L + V(-0.002, 0, -0.022), L + V(-0.012, 0.030, -0.020), L + V(-0.044, 0.070, -0.002)], [0.020 * lips, 0.018 * lips, 0.007], k=0.020, sides=True, tag="a", **h)
        c.tube([L + V(0.018, 0, -0.005), L + V(0.006, 0.034, -0.003), L + V(-0.036, 0.088, 0.004)], [0.006, 0.006, 0.005], k=0.010, sides=True, cut=True, **h)
        for p, r in (((-0.045, 0.214, -0.020), (0.018, 0.018, 0.060)), ((-0.070, 0.225, 0.006), (0.030, 0.015, 0.050)), ((-0.050, 0.208, -0.068), (0.018, 0.015, 0.024))):
            c.ball(A(*p), r, k=0.022, sides=True, tag="e", **h)
        c.ball(A(-0.052, 0.236, -0.004), (0.014, 0.010, 0.032), k=0.014, sides=True, cut=True, **h)
        c.tube([A(-0.080, 0, -0.140), A(-0.100, 0, -0.380), A(-0.120, 0, -0.560)], [neck, neck * 0.98, neck * 1.25], k=0.06, bone="neck", tag="n")

    def parts(self, skin, iris="#7a5a2c", tris=3200, lid_rest=24, lash=0.5):
        c = self.clay
        c.fire()
        soften(c)
        out = [*both(even(c.part(tris, [skin], off=0.003, regions=c.cuts).set(dens=2.0, name="face")))]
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
        out += both(globe((r, r, r), (14, 10), (70, 50), ball).move(*E).on("eye.L").set(ghost=True, dens=2.4, name="eye"))

        def glint(t):
            d = paint.plain(t, tile("#fffdf4", t.n), 0.3, 0.0, 0.0, edgy=0.0)
            d["emit"][:] = 0.9
            return d
        for s in (1, -1):      # the same side in both, or it is no light
            out.append(globe((0.006, 0.0125, 0.0125), (7, 5), (16, 12), glint).move(E[0] + r * 0.955, E[1] * s + 0.016, E[2] + 0.020).on("head").set(ghost=True, name="glint"))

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
        a = mix(T(deep), T(base), step(-0.06, 0.05, x + 0.25 * t.N[:, 2] + 0.10 * np.minimum(z, 0.1)))
        a = mix(a, T(high), step(0.35, 0.62, t.N[:, 2] + 0.25 * t.N[:, 0]) * front)
        a = mix(a, T(red), 0.62 * step(1.0, 0.55, np.hypot((y - 0.125) / 0.062, (z + 0.095) / 0.055)) * front)      # cheeks
        a = mix(a, T(red), 0.55 * step(1.0, 0.5, np.hypot(y / 0.050, (z + 0.105) / 0.042)) * step(0.215, 0.235, x))      # and nose
        a = mix(a, T(deep), 0.70 * step(1.0, 0.7, np.hypot((y - f.gap - 0.006) / 0.080, (z - 0.006) / 0.056)) * step(0.212, 0.195, x) * front)      # round the eyes
        a = mix(a, T(deep), 0.55 * step(0.0, 0.5, -t.N[:, 2] - 0.15) * front)      # what looks down
        L = V(*f.lip) - f.at
        m_ = np.hypot(y / 0.074, (z * f.long - L[2] + 0.004 - 0.10 * y * (y > 0)) / 0.027)
        a = mix(a, T(lip), step(1.0, 0.86, m_) * step(0.14, 0.16, x))
        a = mix(a, T("#3c2220"), step(0.0055, 0.0035, np.abs(z * f.long - L[2] + 0.004 - 0.35 * y ** 2 / 0.07)) * step(0.086, 0.078, y) * step(0.13, 0.15, x))

        def line(path, w):
            d, k = _near(np.column_stack([y, z]), path)
            return step(w, w * 0.45, d / (0.35 + 0.65 * np.sin(np.pi * np.clip(k, 0.03, 0.97)))) * front
        if age:
            k = line([(0.050, -0.098), (0.072, -0.140), (0.084, -0.190)], 0.0075)
            k = np.maximum(k, line([(f.gap + 0.072, 0.008), (f.gap + 0.100, 0.024)], 0.005))
            k = np.maximum(k, line([(f.gap + 0.074, -0.006), (f.gap + 0.104, -0.014)], 0.005))
            k = np.maximum(k, line([(f.gap - 0.040, -0.062), (f.gap + 0.005, -0.076), (f.gap + 0.050, -0.062)], 0.005))
            k = np.maximum(k, line([(0.0, 0.148), (0.05, 0.154), (0.105, 0.144)], 0.005) * 0.8)
            k = np.maximum(k, line([(0.0, 0.186), (0.045, 0.190), (0.090, 0.180)], 0.005) * 0.8)
            a = mix(a, T(deep) * 0.72, k * age)
        if beard:
            b = step(0.0, 0.03, -(z + 0.135) + 0.25 * np.maximum(0, 0.06 - y) * 0 + 0.4 * (y - 0.06) * (y > 0.06)) * step(0.0, 0.03, x + 0.10)
            a = mix(a, T(beard), 0.55 * b * (1 - step(1.15, 0.95, m_)))
        d = paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.25)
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


def grip(skin, back=None):
    """A hand closed round something: in its own frame as archer.fist, 0.11 long; what it holds runs up through (0.05, -0.016, 0)."""
    p = [limb([(-0.030, 0.002, 0), (0.010, 0.006, 0), (0.050, 0.012, 0), (0.070, 0.012, 0)], [(0.030, 0.022), (0.036, 0.024), (0.040, 0.022), (0.034, 0.014)], (12, 5), (60, 50), skin, up=(0, 1, 0), power=2.5)]
    for i, z in enumerate((-0.031, -0.0105, 0.0100, 0.0300)):
        k = 1 - 0.07 * abs(i - 1.6)
        p.append(limb([(0.050, 0.022, z), (0.088 * k, 0.014, z), (0.096 * k, -0.018, z), (0.068, -0.046, z), (0.036, -0.040, z)], [0.0125, 0.0138, 0.0130, 0.0118, 0.0095], (9, 8), (36, 60), skin, bump=lambda u, v: 0.0012 * np.cos(v * 18)))
    p.append(limb([(0.000, -0.008, 0.032), (0.024, -0.036, 0.046), (0.056, -0.056, 0.030), (0.064, -0.058, 0.004)], [0.016, 0.0165, 0.0140, 0.0100], (9, 7), (36, 50), skin))
    if back is not None:
        p.append(back)
    return [q.set(name="hand", dens=1.5) for q in p]


def put(parts, size, way, up, at, bone, flip=False):
    """Sets a hand at a wrist. flip: a right one."""
    return [q.scale(size, -size if flip else size, size).aim(way, up, at).on(bone) for q in parts]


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
