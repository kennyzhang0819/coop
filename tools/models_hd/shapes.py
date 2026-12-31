"""Shapes of the HD kit. Every shape is made twice from one description: `lo` goes into the game, `hi` is only
baked from. Axes: x is the front, y the left, z up; a unit is a cell. Read docs/art-units.md first.

A vertex also carries q: where it lies on its own shape (along, across, ...). Skins paint trim, rivets and weave by it.
"""
import math

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

TAU = 2 * math.pi


class Geo:
    """Points, faces, q per point, uv per corner in cells (or None), slot per face."""

    def __init__(self, v, f, q=None, uv=None, slot=0):
        self.v = np.asarray(v, float).reshape(-1, 3)
        self.f = [tuple(int(i) for i in x) for x in f]
        self.q = self.v.copy() if q is None else np.asarray(q, float).reshape(-1, 3)
        self.uv = uv                       # list per face of [(u, v), ...] or None per face
        if self.uv is None:
            self.uv = [None] * len(self.f)
        self.slot = [slot] * len(self.f) if isinstance(slot, int) else list(slot)

    def copy(self):
        return Geo(self.v.copy(), self.f, self.q.copy(), list(self.uv), list(self.slot))

    def join(self, o, shift=0):
        n = len(self.v)
        self.v = np.vstack([self.v, o.v])
        self.q = np.vstack([self.q, o.q])
        self.f += [tuple(i + n for i in x) for x in o.f]
        self.uv += o.uv
        self.slot += [s + shift for s in o.slot]
        return self

    def flip(self):
        self.f = [x[::-1] for x in self.f]
        self.uv = [None if u is None else u[::-1] for u in self.uv]


class Part:
    def __init__(self, lo, hi, skin=None):
        self.lo, self.hi = lo, hi
        self.skins = [skin]
        self.outlines = [None]     # of plates, one a skin
        self.bone = "root"         # a name, or f(points) -> {bone: weights}
        self.dens = 1.0            # texels a cell, against the others
        self.twin = None           # the part whose texture this one shares
        self.name = ""
        self.soft = 62.0           # degrees over which the game mesh still shades as one surface
        self.reach = 0.035         # how far off the low mesh the high one may lie
        self.shade = 1.0           # tone of the whole part
        self.alone = False         # baked as if nothing were round it: for what slides out of something
        self.atlas = False         # let xatlas cut and flatten it: for clay
        self.use = 1.0             # how much it is worn: a number, or f(points) -> 0 to 1 and more (hands, soles, a rim)
        self.through = 0.0         # how much light comes through: leaves, ears, membranes
        self.grain = 0             # along which q hair and fibres run, where the shape has no flow of its own
        self.leaf = None
        self.ghost = False         # throws no baked shade on others: for what does not stay where it is

    def copy(self):
        p = Part(self.lo.copy(), self.hi.copy())
        p.__dict__.update({k: x for k, x in self.__dict__.items() if k not in ("lo", "hi", "skins", "outlines")})
        p.skins, p.outlines = list(self.skins), list(self.outlines)
        return p

    def _each(self, fn):
        if hasattr(self.hi, "flow"):
            self.hi.flow = norm(fn(self.hi.v + self.hi.flow * 1e-3) - fn(self.hi.v))
        self.lo.v, self.hi.v = fn(self.lo.v), fn(self.hi.v)
        return self

    def move(self, x=0, y=0, z=0):
        return self._each(lambda v: v + (x, y, z))

    def scale(self, x, y=None, z=None):
        s = np.array((x, x if y is None else y, x if z is None else z), float)
        self._each(lambda v: v * s)
        if s.prod() < 0:
            self.lo.flip()
            self.hi.flip()
        return self

    def rot(self, axis, deg, at=(0, 0, 0)):
        m = np.array(Matrix.Rotation(math.radians(deg), 3, axis.upper() if isinstance(axis, str) else Vector(axis)))
        return self._each(lambda v: (v - at) @ m.T + at)

    def basis(self, x, y, z, at=(0, 0, 0)):
        """Stands what was built in its own frame into the model's: where its x, y and z point."""
        m = np.array([x, y, z], float)
        return self._each(lambda v: v @ m + np.asarray(at, float))

    def face(self, out, up=(0, 0, 1), at=(0, 0, 0)):
        """For plates: `out` is where the plate looks, `up` where its y goes."""
        z = Vector(out).normalized()
        y = Vector(up)
        y = (y - z * y.dot(z)).normalized()
        return self.basis(y.cross(z), y, z, at)

    def aim(self, d, up=(0, 0, 1), at=(0, 0, 0)):
        """For what was built along +x."""
        x = Vector(d).normalized()
        u = Vector(up)
        z = (u - x * u.dot(x)).normalized()
        return self.basis(x, z.cross(x), z, at)

    def warp(self, fn):
        """fn takes and gives an array of points."""
        return self._each(fn)

    def on(self, bone):
        self.bone = bone
        return self

    def set(self, **k):
        self.__dict__.update(k)
        return self

    def skin(self, *s):
        self.skins = list(s)
        return self

    def add(self, *others, lo=True):
        """Melts other parts into this one: one patch of texture, one bone. lo=False: they are only baked on."""
        for o in others:
            n = len(self.skins)
            self.skins += o.skins
            self.outlines += o.outlines
            self.hi.join(o.hi, n)
            if lo:
                self.lo.join(o.lo, n)
        return self

    def mirror(self):
        p = self.copy()
        p.scale(1, -1, 1)
        p.twin = self.twin or self
        if isinstance(self.bone, str):
            if self.bone.endswith(".L"):
                p.bone = self.bone[:-2] + ".R"
        else:
            b = self.bone
            p.bone = lambda v: {(k[:-2] + ".R" if k.endswith(".L") else k): w for k, w in b(v * (1, -1, 1)).items()}
        return p

    def again(self):
        """The same thing once more somewhere else, with the same texture."""
        p = self.copy()
        p.twin = self.twin or self
        return p


def both(*parts):
    out = []
    for p in parts:
        out += [p, p.mirror()]
    return out


# Curves

def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def spline(pts, t):
    """Catmull-Rom through pts (n, k), read at t (0 to 1, any shape)."""
    p = np.asarray(pts, float)
    if p.ndim == 1:
        p = p[:, None]
    n = len(p) - 1
    t = np.clip(np.asarray(t, float), 0, 1) * n
    i = np.minimum(t.astype(int), n - 1)
    f = (t - i)[..., None]
    a, b, c, d = p[np.maximum(i - 1, 0)], p[i], p[i + 1], p[np.minimum(i + 2, n)]
    a = np.where((i == 0)[..., None], 2 * b - c, a)
    d = np.where((i + 2 > n)[..., None], 2 * c - b, d)
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


# Grids

def _grid(P, Q, closed, flip=False, uv=None, slot=0):
    """A skin over a grid of points (nu, nv, 3). closed joins the last column to the first."""
    nu, nv = P.shape[:2]
    f, uvs = [], []
    U = Q[..., :2] if uv is None else uv
    for i in range(nu if closed else nu - 1):
        j = (i + 1) % nu
        for k in range(nv - 1):
            c = [(i, k), (j, k), (j, k + 1), (i, k + 1)]
            u = [tuple(U[a, b]) for a, b in c]
            if closed and j == 0:
                u[1], u[2] = tuple(U[nu, k]), tuple(U[nu, k + 1])
            if flip:
                c, u = c[::-1], u[::-1]
            # points that fall together (a tip) leave a triangle
            keep = [m for m in range(4) if np.linalg.norm(P[c[m]] - P[c[m - 1]]) > 1e-7]
            if len(keep) >= 3:
                f.append(tuple(c[m][0] * nv + c[m][1] for m in keep))
                uvs.append([u[m] for m in keep])
    return Geo(P.reshape(-1, 3), f, Q[:nu].reshape(-1, 3), uvs, slot)


def weld(g, d=1e-6):
    """Points that lie together become one, so that shading runs through."""
    key = np.round(g.v / d).astype(np.int64)
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    back = back.ravel()
    g.v, g.q = g.v[first], g.q[first]
    f, uv, slot = [], [], []
    for x, u, s in zip(g.f, g.uv, g.slot):
        y = [int(back[i]) for i in x]
        keep = [i for i in range(len(y)) if y[i] != y[i - 1]]
        if len(set(y)) >= 3 and len(keep) >= 3:
            f.append(tuple(y[i] for i in keep))
            uv.append(None if u is None else [u[i] for i in keep])
            slot.append(s)
    g.f, g.uv, g.slot = f, uv, slot
    return g


def loft(fn, lo=(10, 4), hi=(72, 48), skin=None, caps=(True, True), seam=0.0, bump=None):
    """A closed skin: fn(u, v) -> points, u once round (counter-clockwise seen from the end), v along.
    bump(u, v) lifts only the high one, along its normal. q = (along, round in cells, how far round 0..1)."""
    def make(nu, nv, high):
        u = (np.arange(nu + 1) / nu + seam)[:, None] * np.ones(nv)
        v = np.ones(nu + 1)[:, None] * (np.arange(nv) / (nv - 1))
        P = fn(u, v)
        if high and bump is not None:
            e = 1e-3
            n = norm(np.cross(fn(u + e, v) - fn(u - e, v), fn(u, np.minimum(v + e, 1)) - fn(u, np.maximum(v - e, 0))))
            P = P + n * bump(u, v)[..., None]
        mid = P[:-1].mean(0)
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1) + 1e-9)])
        # a ring that narrows quickly has its length along the skin, not along the axis
        skinlen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:-1], axis=1), axis=2).mean(0))])
        rnd = np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0)
        t = (np.arange(nu + 1) / nu)[:, None]
        Q = np.stack([np.broadcast_to(skinlen, P.shape[:2]), (t - 0.5) * rnd, np.broadcast_to(t, P.shape[:2])], -1)
        g = _grid(P[:-1], Q, True)
        for end, on in ((0, caps[0]), (nv - 1, caps[1])):
            if on and rnd[end] > 1e-5:
                ring = [i * nv + end for i in range(nu)]
                if high:   # a rounded lid
                    c = len(g.v)
                    g.v = np.vstack([g.v, P[:-1, end].mean(0)])
                    g.q = np.vstack([g.q, Q[:-1, end].mean(0)])
                    for i in range(nu):
                        a, b = ring[i], ring[(i + 1) % nu]
                        g.f.append((a, c, b) if end == 0 else (a, b, c))
                        g.uv.append(None)
                        g.slot.append(0)
                else:
                    g.f.append(tuple(ring[::-1]) if end == 0 else tuple(ring))
                    g.uv.append(None)
                    g.slot.append(0)
        g = weld(g)
        if _volume(g) < 0:
            g.flip()
        return g
    return Part(make(*lo, False), make(*hi, True), skin)


def _volume(g):
    s, c = 0.0, g.v.mean(0)
    for f in g.f:
        a = g.v[list(f)] - c
        for i in range(1, len(f) - 1):
            s += np.dot(a[0], np.cross(a[i], a[i + 1]))
    return s


def limb(path, radii, lo=(9, 4), hi=(64, 48), skin=None, power=2.0, up=(0, 0, 1), caps=(True, True), bump=None, seam=0.0):
    """A soft tube along a path; a radius is a number or (side, up). power over 2 squares it off, or one per point."""
    path = np.asarray(path, float)
    rad = np.array([(r, r) if np.isscalar(r) else r for r in radii], float)
    pw = np.array([power] * len(path) if np.isscalar(power) else power, float)

    def fn(u, v):
        p = spline(path, v)
        e = 1e-3
        d = norm(spline(path, np.minimum(v + e, 1)) - spline(path, np.maximum(v - e, 0)))
        s = norm(np.cross(np.asarray(up, float), d))
        w = np.cross(d, s)
        r = np.maximum(spline(rad, v), 0)
        k = 2 / spline(pw, v)[..., 0]
        c, q = np.cos(TAU * u), np.sin(TAU * u)
        c, q = np.sign(c) * np.abs(c) ** k, np.sign(q) * np.abs(q) ** k
        return p + s * (c * r[..., 0])[..., None] + w * (q * r[..., 1])[..., None]
    return loft(fn, lo, hi, skin, caps, seam, bump)


def sheet(fn, lo=(8, 5), hi=(72, 56), thick=0.012, skin=None, bump=None, rim=True):
    """Cloth or bent metal with two sides: fn(u, v) -> points, u from side to side, v down. The side looks along du x dv.
    q = (from side to side, down, 0 on the face and -1 behind)."""
    def make(nu, nv, high):
        u = np.linspace(0, 1, nu)[:, None] * np.ones(nv)
        v = np.ones(nu)[:, None] * np.linspace(0, 1, nv)
        e = 2e-3
        P = fn(u, v)
        n = norm(np.cross(fn(np.minimum(u + e, 1), v) - fn(np.maximum(u - e, 0), v), fn(u, np.minimum(v + e, 1)) - fn(u, np.maximum(v - e, 0))))
        if high and bump is not None:
            P = P + n * bump(u, v)[..., None]
        across = np.concatenate([np.zeros((1, nv)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), axis=0)])
        across -= across[-1:] / 2
        down = np.concatenate([np.zeros((nu, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
        down = down.mean(0)[None] * np.ones((nu, 1))
        Q = np.stack([across, down, np.zeros_like(u)], -1)
        front = _grid(P, Q, False)
        Qb = Q.copy()
        Qb[..., 2] = -1
        back = _grid(P - n * thick, Qb, False, True, uv=Q[..., :2] * (-1, 1))
        g = front
        k = len(g.v)
        g.join(back)
        if rim:
            loop = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
            c = Q[..., :2].reshape(-1, 2).mean(0)
            for (a, b), (x, y) in zip(loop, loop[1:] + loop[:1]):
                i, j = a * nv + b, x * nv + y
                if np.linalg.norm(P[a, b] - P[x, y]) < 1e-6:
                    continue
                ua, ub = Q[a, b, :2], Q[x, y, :2]
                d = ub - ua
                o = np.array([d[1], -d[0]]) / max(np.linalg.norm(d), 1e-9) * thick
                if np.dot(o, (ua + ub) / 2 - c) < 0:
                    o = -o
                g.f.append((j, i, k + i, k + j))
                g.uv.append([tuple(ub), tuple(ua), tuple(ua + o), tuple(ub + o)])
                g.slot.append(0)
        return weld(g)
    return Part(make(*lo, False), make(*hi, True), skin).set(reach=0.03)


# Plates

def rounded(out, r, seg):
    """An outline with its corners cut (seg 1) or rounded. A corner may have its own radius as a third number."""
    out = [tuple(p) for p in out]
    area = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
    if area < 0:
        out = out[::-1]
    res = []
    for i, p in enumerate(out):
        rr = p[2] if len(p) > 2 else r
        a, b, c = np.array(out[i - 1][:2]), np.array(p[:2]), np.array(out[(i + 1) % len(out)][:2])
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        k = min(rr, la * 0.45, lc * 0.45)
        if k < 1e-5:
            res.append(b)
            continue
        p0, p1 = b + (a - b) / la * k, b + (c - b) / lc * k
        for s in range(seg + 1):
            t = s / seg
            res.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1)
    return np.array(res)


def _split(loop, most):
    out = []
    for i, p in enumerate(loop):
        q = loop[(i + 1) % len(loop)]
        n = max(1, math.ceil(np.linalg.norm(q - p) / most))
        out += [p + (q - p) * k / n for k in range(n)]
    return np.array(out)


def _outward(loop):
    a, b = np.roll(loop, 1, 0), np.roll(loop, -1, 0)
    e0, e1 = norm(loop - a), norm(b - loop)
    n0, n1 = np.stack([e0[:, 1], -e0[:, 0]], 1), np.stack([e1[:, 1], -e1[:, 0]], 1)
    m = norm(n0 + n1)
    return m / np.maximum((m * n0).sum(1), 0.5)[:, None]


def inside(p, loop):
    x, y = p[:, 0:1], p[:, 1:2]
    a, b = loop, np.roll(loop, -1, 0)
    cond = (a[None, :, 1] > y) != (b[None, :, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        xx = (b[None, :, 0] - a[None, :, 0]) * (y - a[None, :, 1]) / (b[None, :, 1] - a[None, :, 1]) + a[None, :, 0]
    return (cond & (x < xx)).sum(1) % 2 == 1


def rim_distance(p, loop):
    """How far points (n, 2) lie from an outline."""
    p = np.asarray(p, np.float32)
    best = np.full(len(p), 1e9, np.float32)
    for a, b in zip(loop, np.roll(loop, -1, 0)):
        a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
        d = b - a
        t = np.clip(((p - a) @ d) / max(float(d @ d), 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - a - t[:, None] * d, axis=1))
    return best


def _fill(loop, step, keep):
    """Triangles over an outline with points every `step` inside."""
    lo, hi = loop.min(0), loop.max(0)
    nx, ny = max(1, round((hi[0] - lo[0]) / step)), max(1, round((hi[1] - lo[1]) / step))
    gx, gy = np.meshgrid(lo[0] + (np.arange(nx) + 0.5) * (hi[0] - lo[0]) / nx, lo[1] + (np.arange(ny) + 0.5) * (hi[1] - lo[1]) / ny)
    pts = np.stack([gx.ravel(), gy.ravel()], 1)
    pts = pts[inside(pts, loop)]
    if len(pts):
        pts = pts[rim_distance(pts, loop) > keep]
    allp = np.vstack([loop, pts])
    n = len(loop)
    v, _, f, src, _, _ = delaunay_2d_cdt([Vector(p) for p in allp], [], [list(range(n))], 1, 1e-7)
    where = [s[0] if s else -1 for s in src]
    v = np.array([p[:] for p in v])
    if -1 in where or len(v) != len(allp):
        return v, [tuple(x) for x in f], None
    return allp, [tuple(where[i] for i in x) for x in f], n


def plate(out, thick=0.02, rx=None, ry=None, keel=0.0, bulge=0.0, corner=0.02, rim=0.008, lo=0.09, hi=0.012, dz=None, skin=None, back=True, shape=None):
    """Armour: an outline in its own x (right) and y (up), looking along z, bent round radii rx (about its y) and ry.
    keel folds it down the middle, dz(x, y) lifts it as wished. q = (x, y, 0 on the face and -1 behind)."""
    def bend(p, d):
        x, y = p[:, 0], p[:, 1]
        z = d - keel * (np.sqrt(x * x + 1.5e-4) - 0.012) + (0 if dz is None else dz(x, y))
        if bulge:
            z = z + bulge * (1 - np.exp(-rim_distance(p, base) / 0.05))
        X, Y, Z = x, y, z
        if rx:
            X, Z = (rx + z) * np.sin(x / rx), (rx + z) * np.cos(x / rx) - rx
        if ry:
            Y, Z = (ry + Z) * np.sin(y / ry), (ry + Z) * np.cos(y / ry) - ry
        return np.stack([X, Y, Z], 1)
    base = rounded(out, corner, 6)

    def make(high):
        loop = _split(rounded(out, corner, 6 if high else 1), hi * 1.2 if high else lo * 1.35)
        o = _outward(loop)
        n = len(loop)
        steps = [(math.sin(a), 1 - math.cos(a)) for a in np.linspace(0, math.pi / 2, 6)] if high else [(0.0, 0.0), (1.0, 1.0)]
        # from the edge inward: (how far in, how deep)
        rings = [(rim * (1 - math.cos(a)) if high else rim * s[0], -rim * (1 - math.sin(a)) if high else -rim * (1 - s[1])) for a, s in zip(np.linspace(0, math.pi / 2, len(steps)), steps)]
        V, Q, U, F, UV = [], [], [], [], []
        V.append(bend(loop, np.full(n, -thick)))
        Q.append(np.column_stack([loop, np.full(n, -0.5)]))
        U.append(loop + o * (thick - rim))
        for inn, dep in rings:
            p = loop - o * inn
            V.append(bend(p, np.full(n, dep)))
            Q.append(np.column_stack([p, np.zeros(n)]))
            U.append(p)
        for r in range(len(rings)):
            for i in range(n):
                j = (i + 1) % n
                F.append((r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i))
                UV.append([tuple(U[r][i]), tuple(U[r][j]), tuple(U[r + 1][j]), tuple(U[r + 1][i])])
        inner = loop - o * rim
        p, f, same = _fill(inner, hi if high else lo, hi * 0.6 if high else lo * 0.42)
        k = sum(len(x) for x in V)
        V.append(bend(p, np.zeros(len(p))))
        Q.append(np.column_stack([p, np.zeros(len(p))]))
        for t in f:
            F.append(tuple(k + i for i in t))
            UV.append([tuple(p[i]) for i in t])
        if back:
            p, f, same = _fill(loop, 0.03 if high else lo * 1.6, 0.02 if high else lo * 0.7)
            k = sum(len(x) for x in V)
            V.append(bend(p, np.full(len(p), -thick)))
            Q.append(np.column_stack([p, np.full(len(p), -1.0)]))
            for t in f:
                F.append(tuple(k + i for i in t[::-1]))
                UV.append([(-p[i][0] * 0.5 + 50, p[i][1] * 0.5) for i in t[::-1]])
        return weld(Geo(np.vstack(V), F, np.vstack(Q), UV))
    q = Part(make(False), make(True), skin)
    q.outlines = [base]
    return q


# Blocks

def _to_bm(v, f):
    bm = bmesh.new()
    vs = [bm.verts.new(x) for x in v]
    for x in f:
        bm.faces.new([vs[i] for i in x])
    bm.normal_update()
    return bm


def _from_bm(bm):
    bm.verts.index_update()
    g = Geo([v.co[:] for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces])
    bm.free()
    return g


def _bevelled(v, f, w, seg, angle=20):
    bm = _to_bm(v, f)
    if w:
        e = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
        bmesh.ops.bevel(bm, geom=e, offset=w, offset_type="OFFSET", segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-6)
    return _from_bm(bm)


def poly(v, f, bevel=0.012, skin=None, seg=3, cut=1, angle=20):
    """Any closed shape with flat faces. cut=0 leaves the low one with sharp edges, for small things."""
    g = _bevelled(v, f, 0, 0)
    if _volume(g) < 0:
        f = [x[::-1] for x in f]
    return Part(_bevelled(v, f, bevel if cut else 0, 1, angle), _bevelled(v, f, bevel, seg, angle), skin).set(soft=62 if cut else 30)


def block(points, bevel=0.012, skin=None, both=False, seg=3, cut=1, flat=4):
    """The chiselled block round some points. both adds them at -y too."""
    pts = [tuple(p) for p in points]
    if both:
        pts += [(x, -y, z) for x, y, z in pts if abs(y) > 1e-6]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=list({g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(flat), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g = _from_bm(bm)
    return poly(g.v, g.f, bevel, skin, seg, cut)


def box(x, y, z, bevel=0.01, skin=None, top=(1, 1), shift=(0, 0), cut=1):
    """A block round the origin, its top scaled and shifted."""
    a, b, c = x / 2, y / 2, z / 2
    low = [(-a, -b, -c), (a, -b, -c), (a, b, -c), (-a, b, -c)]
    hi = [(p[0] * top[0] + shift[0], p[1] * top[1] + shift[1], c) for p in low]
    return poly(low + hi, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], bevel, skin, cut=cut)


def slab(out, depth, bevel=0.01, skin=None, corner=0.0, cut=1):
    """An outline in x and z with thickness along y."""
    o = rounded(out, corner, 2) if corner else np.array(out, float)
    n = len(o)
    v = [(p[0], -depth / 2, p[1]) for p in o] + [(p[0], depth / 2, p[1]) for p in o]
    f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return poly(v, f, bevel, skin, cut=cut)


def lathe(profile, lo=14, hi=64, skin=None, bevel=0.006, axis="x", turn=0.0, cut=1, flute=None):
    """Turned things along +x (or y, z). profile: (along, radius[, bevel]). q = (along, round in cells, radius).
    flute(angle, along, radius) -> radius cuts only the high one."""
    prof = [tuple(p) for p in profile]

    def corners(seg):
        out = []
        for i, p in enumerate(prof):
            b = p[2] if len(p) > 2 else bevel
            a = np.array(p[:2], float)
            if i in (0, len(prof) - 1) or b <= 0 or seg == 0:
                out.append(a)
                continue
            x, y = np.array(prof[i - 1][:2], float), np.array(prof[i + 1][:2], float)
            lx, ly = np.linalg.norm(x - a), np.linalg.norm(y - a)
            if min(lx, ly) < 1e-6 or np.dot((a - x) / lx, (y - a) / ly) > 0.985:
                out.append(a)
                continue
            k = min(b, lx * 0.45, ly * 0.45)
            p0, p1 = a + (x - a) / lx * k, a + (y - a) / ly * k
            out += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * a + t * t * p1 for t in np.linspace(0, 1, seg + 1)]
        return np.array(out)

    def make(n, seg, high):
        pr = corners(seg)
        if high:   # rows enough for flutes and an even mesh
            pr = np.vstack([[pr[i] + (pr[i + 1] - pr[i]) * t for t in np.arange(k) / k] for i in range(len(pr) - 1) for k in [max(1, math.ceil(abs(pr[i + 1][0] - pr[i][0]) / 0.02) if flute else 1)]] + [pr[-1:]])
        m = len(pr)
        ang = TAU * (np.arange(n + 1) + turn) / n
        A = ang[:, None] * np.ones(m)
        al, ra = np.ones(n + 1)[:, None] * pr[:, 0], np.ones(n + 1)[:, None] * pr[:, 1]
        if high and flute is not None:
            ra = np.where(ra > 1e-6, flute(A, al, ra), ra)
        P = np.stack([al, np.cos(A) * ra, np.sin(A) * ra], -1)
        Q = np.stack([al, (A - ang.mean()) * ra, ra], -1)
        v, q, f, uv = P[:-1].reshape(-1, 3), Q[:-1].reshape(-1, 3), [], []
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))])
        # runs of the profile that go along are strips, those that go out or in are discs
        kind = ["disc" if abs(pr[i + 1][1] - pr[i][1]) > 1.2 * abs(pr[i + 1][0] - pr[i][0]) and np.linalg.norm(pr[i + 1] - pr[i]) > 0.012 else "strip" for i in range(m - 1)]
        run = 0
        for i in range(m - 1):
            if i and kind[i] != kind[i - 1]:
                run += 1
            for k in range(n):
                c = [(k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)]
                if kind[i] == "disc":
                    u = [(run * 9 + pr[b][1] * math.cos(ang[a]), pr[b][1] * math.sin(ang[a])) for a, b in c]
                    if pr[i + 1][1] > pr[i][1]:
                        u = [(run * 9 - (x - run * 9), y) for x, y in u]
                else:
                    seg_r = max(pr[i][1], pr[i + 1][1])
                    run_r = max(pr[j][1] for j in range(m - 1) if kind[j] == "strip" and abs(j - i) < 40)
                    u = [(run * 9 + s[b], (ang[a] - ang[0]) * run_r) for a, b in c]
                keep = [x for x in range(4) if pr[c[x][1]][1] > 1e-6 or x in (0, 2)]
                idx = [(c[x][0] % n) * m + c[x][1] for x in keep]
                f.append(tuple(idx))
                uv.append([u[x] for x in keep])
        g = Geo(v, f, q, uv)
        for end in (0, m - 1):
            if pr[end][1] > 1e-6:
                ring = [k * m + end for k in range(n)]
                g.f.append(tuple(ring[::-1]) if end == 0 else tuple(ring))
                g.uv.append(None)
                g.slot.append(0)
        weld(g)
        if _volume(g) < 0:
            g.flip()
        return g
    p = Part(make(lo, 1 if cut else 0, False), make(hi, 4, True), skin)
    if not cut:
        p.soft = 40
    if axis == "z":
        p._each(lambda v: v[:, [1, 2, 0]])
    elif axis == "y":
        p._each(lambda v: v[:, [2, 0, 1]])
    return p


def strap(path, out, width, thick=0.012, skin=None, closed=False, lo=8, hi=80, bevel=0.35):
    """A band along a path, lying flat against `out` (one direction a point). q = (along, across, 0)."""
    path, out = np.asarray(path, float), norm(np.asarray(out, float))
    if closed:
        path, out = np.vstack([path, path[:1]]), np.vstack([out, out[:1]])

    def make(n, high):
        if closed:   # wrapped so that the join is as smooth as the rest
            m = len(path) - 1
            ext = lambda a: np.vstack([a[m - 2:m], a, a[1:3]])
            t = (np.linspace(0, 1, n + 1) * m + 2) / (m + 4)
            P, O = spline(ext(path), t), norm(spline(ext(out), t))
        else:
            t = np.linspace(0, 1, n + 1)
            P, O = spline(path, t), norm(spline(out, t))
        d = norm(np.gradient(P, axis=0))
        if closed:
            d[0] = d[-1] = norm((P[1] - P[-2])[None])[0]
        s = np.cross(O, d)
        s = norm(s)
        w, h = width / 2, thick
        b = min(thick * bevel, width * 0.2)
        if high:
            sec = [(-w, -h * 0.5)] + [(-w + b * (1 - math.cos(a)), h - b * (1 - math.sin(a))) for a in np.linspace(0, math.pi / 2, 4)] + \
                  [(x, h) for x in np.linspace(-w + b, w - b, 6)[1:-1]] + [(w - b * (1 - math.sin(a)), h - b * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 4)] + [(w, -h * 0.5)]
        else:
            sec = [(-w, -h * 0.5), (-w, h * 0.7), (-w + b, h), (w - b, h), (w, h * 0.7), (w, -h * 0.5)]
        sec = np.array(sec)
        a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        G = P[:, None] + s[:, None] * sec[None, :, 0:1] + O[:, None] * sec[None, :, 1:2]
        c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sec, axis=0), axis=1))])
        c -= c[-1] / 2
        Q = np.stack([a[:, None] * np.ones(len(sec)), np.ones(len(a))[:, None] * sec[:, 0], np.zeros((len(a), len(sec)))], -1)
        U = np.stack([Q[..., 0], np.ones(len(a))[:, None] * c], -1)
        g = _grid(G, Q, False, False, uv=U)
        if not closed:
            for k, fl in ((0, False), (len(a) - 1, True)):
                r = [k * len(sec) + i for i in range(len(sec))]
                g.f.append(tuple(r if fl else r[::-1]))
                g.uv.append(None)
                g.slot.append(0)
        return weld(g)
    return Part(make(lo, False), make(hi, True), skin)


def around(z, a, b, n=16, x=0.0, y=0.0, tilt=None, power=2.0):
    """Points and outward directions once round an upright body: for belts and collars. tilt(angle) lifts it."""
    t = TAU * np.arange(n) / n
    k = 2 / power
    c, s = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** k, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** k
    P = np.stack([x + a * c, y + b * s, np.full(n, z) + (0 if tilt is None else np.array([tilt(q) for q in t]))], 1)
    O = np.stack([np.cos(t) / a, np.sin(t) / b, np.zeros(n)], 1)
    return P, norm(O)


def ball(r, lo=6, hi=24, skin=None):
    t = np.linspace(0, math.pi, 5)
    return lathe([(-r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi, 4 if lo < 7 else 6)], lo, hi, skin, bevel=0.0).set(soft=80)


def rivet(at, out, r=0.008, h=0.006, skin=None):
    """Only for hi: a rivet's head."""
    p = lathe([(0, r), (h * 0.5, r * 0.95), (h * 0.9, r * 0.6), (h, 0)], 6, 14, skin, bevel=0.0)
    u = (1, 0, 0) if abs(Vector(out).normalized().z) > 0.9 else (0, 0, 1)
    return p.aim(out, u, at)
