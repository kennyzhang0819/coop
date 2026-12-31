"""Clay for the Blight: bodies of blended volumes, cut out of a grid. The fine mesh is only baked from, the game's is
the same shape thinned by Blender. Bones follow from which volume a point lies next to."""
import math
from concurrent.futures import ThreadPoolExecutor

import bpy  # before numpy's friends, which it brings
import numpy as np
import xatlas
from scipy import ndimage
from skimage import measure

import model
from paint import noise
from shapes import Geo, Part, norm, spline


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


_threads = ThreadPoolExecutor(4)


class Vol:
    """One lump: d(P) is how far off its skin is."""

    def __init__(self, d, lo, hi, bone, k, cut=False):
        self.d, self.lo, self.hi, self.bone, self.k, self.cut = d, np.asarray(lo, float), np.asarray(hi, float), bone, k, cut


class Clay:
    def __init__(self):
        self.vols = []
        self.dent = None        # f(P) -> added to the distance: wrinkles and swellings of the whole skin

    def tube(self, path, radii, bone=None, k=0.05, fine=None, flat=None, cut=False, power=None):
        """A bent, tapering limb. flat=(direction, squeeze) presses it along a direction."""
        path, radii = np.asarray(path, float), np.asarray(radii, float)
        n = fine or max(2, 6 * (len(path) - 1))
        t = np.linspace(0, 1, n + 1)
        p, r = (spline(path, t), np.maximum(spline(radii, t)[:, 0], 0.001)) if len(path) > 2 else (path[0] + (path[1] - path[0]) * t[:, None], radii[0] + (radii[1] - radii[0]) * t)
        if flat is not None:
            ax, sq = norm(np.asarray(flat[0], float)), flat[1]
            press = lambda x: x + np.outer((x @ ax) * (1 / sq - 1), ax)
        else:
            sq, press = 1.0, lambda x: x
        q = press(p)

        def d(P):
            X = press(P)
            best = np.full(len(X), 1e9)
            for a, b, ra, rb in zip(q, q[1:], r, r[1:]):
                e = b - a
                s = np.clip((X - a) @ e / max(e @ e, 1e-12), 0, 1)
                best = np.minimum(best, np.linalg.norm(X - a - s[:, None] * e, axis=1) - ra - (rb - ra) * s)
            return best * min(sq, 1.0) ** 0.5
        self.vols.append(Vol(d, (p - r[:, None]).min(0), (p + r[:, None]).max(0), bone, k, cut))
        return self

    def ball(self, at, r, bone=None, k=0.05, turn=None, cut=False):
        """An ellipsoid; turn = a 3x3 whose rows are its own axes."""
        at, r = np.asarray(at, float), np.asarray((r, r, r) if np.isscalar(r) else r, float)
        m = np.eye(3) if turn is None else np.asarray(turn, float)

        def d(P):
            x = (P - at) @ m.T
            a, b = np.linalg.norm(x / r, axis=1), np.linalg.norm(x / (r * r), axis=1)
            return a * (a - 1) / np.maximum(b, 1e-9)
        big = np.abs(m.T) @ r
        self.vols.append(Vol(d, at - big, at + big, bone, k, cut))
        return self

    def field(self, fn, lo, hi, bone=None, k=0.05, cut=False):
        self.vols.append(Vol(fn, lo, hi, bone, k, cut))
        return self

    def both(self, name, *a, **kw):
        """The same lump on both sides."""
        getattr(self, name)(*a, **kw)
        v = self.vols[-1]
        m = np.array((1, -1, 1.0))
        bone = v.bone[:-2] + ".R" if v.bone and v.bone.endswith(".L") else v.bone
        self.vols.append(Vol(lambda P, d=v.d: d(P * m), (v.lo[0], -v.hi[1], v.lo[2]), (v.hi[0], -v.lo[1], v.hi[2]), bone, v.k, v.cut))
        return self

    def at(self, P):
        P = np.asarray(P, float).reshape(-1, 3)
        F = np.full(len(P), 1.0)
        lo, hi = P.min(0), P.max(0)
        for v in self.vols:
            m = v.k + 0.12
            if (lo > v.hi + m).any() or (hi < v.lo - m).any():
                continue
            d = v.d(P)
            F = -smin(-F, d, v.k) if v.cut else smin(F, d, v.k)
        return F + self.dent(P) if self.dent else F

    def normal(self, P, e=0.012):
        P = np.asarray(P, float).reshape(-1, 3)
        d = np.vstack([np.eye(3), -np.eye(3)]) * e
        F = self.at((P[None] + d[:, None]).reshape(-1, 3)).reshape(6, -1)
        return norm((F[:3] - F[3:]).T)

    def snap(self, P, steps=9):
        """The nearest points of the skin."""
        P = np.asarray(P, float).reshape(-1, 3).copy()
        for _ in range(steps):
            P -= self.normal(P) * self.at(P)[:, None] * 0.8
        return P

    def hit(self, at, d, far=4.0):
        """Where a line from outside first meets the skin, and the normal there."""
        d = norm(np.asarray(d, float))
        p = np.asarray(at, float).copy()
        go = 0.0
        while go < far:
            s = float(self.at(p)[0])
            if s < 0.0015:
                break
            s = min(max(s * 0.7, 0.001), 0.1)
            p += d * s
            go += s
        return p, self.normal(p)[0]

    def grid(self, h, extra=None, pad=0.06):
        """(corner, field) with only the lumps near a cell worked out."""
        add = [v for v in self.vols if not v.cut]
        lo = np.min([v.lo for v in add], 0) - pad
        n = np.ceil((np.max([v.hi for v in add], 0) + pad - lo) / h).astype(int) + 1
        F = np.full(n, 1.0, np.float32)

        def one(v):
            m = v.k + 3 * h + 0.02
            a, b = np.clip(np.floor((v.lo - m - lo) / h).astype(int), 0, n), np.clip(np.ceil((v.hi + m - lo) / h).astype(int) + 1, 0, n)
            if (b <= a).any():
                return None
            s = tuple(slice(x, y) for x, y in zip(a, b))
            P = np.stack(np.meshgrid(*[lo[i] + h * np.arange(a[i], b[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
            return s, v.d(P.astype(np.float32)).reshape(b - a).astype(np.float32)
        for v, got in zip(self.vols, _threads.map(one, self.vols)):
            if got is None:
                continue
            s, d = got
            F[s] = -smin(-F[s], d, v.k) if v.cut else smin(F[s], d, v.k)
        for fn in (self.dent, extra):
            if fn is not None:
                near = np.flatnonzero(np.abs(F.ravel()) < 0.16)
                P = lo + h * np.stack(np.unravel_index(near, F.shape), 1)
                F.ravel()[near] = fn(P, F.ravel()[near]) if fn is extra else F.ravel()[near] + fn(P)
        return lo, F

    def bind(self, soft=0.035, only=None):
        """Weights for points: what lies next to a bone's lumps goes with that bone."""
        by = {}
        for v in self.vols:
            if not v.cut and v.bone:
                by.setdefault(v.bone, []).append(v)

        def f(P):
            P = np.asarray(P, float)
            names = [b for b in by if only is None or b in only]
            D = np.stack([np.min([v.d(P) for v in by[b]], 0) for b in names], 1)
            w = np.exp(-(D - D.min(1, keepdims=True)) / soft)
            w[w < 0.03] = 0
            keep = np.sort(w, 1)[:, -min(4, w.shape[1])][:, None]
            w = np.where(w >= keep, w, 0)
            w /= w.sum(1, keepdims=True)
            return {b: w[:, i] for i, b in enumerate(names)}
        return f


def surface(lo, F, h):
    v, f, _, _ = measure.marching_cubes(F, 0.0)
    v = v * h + lo
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (np.einsum("ij,ij->i", v[f[:, 0]] - v.mean(0), n)).sum() < 0:
        f = f[:, ::-1]
    return v, f


def largest(v, f, least=0.02):
    """Drops crumbs: loose bits with less than so much of all faces."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.vstack([f[:, :2], f[:, 1:]])
    n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), False)
    count = np.bincount(lab[f[:, 0]], minlength=n)
    f = f[(count >= least * len(f))[lab[f[:, 0]]]]
    return tidy(v, f)


def tidy(v, f):
    used, back = np.unique(f, return_inverse=True)
    return v[used], back.reshape(-1, 3)


def relax(v, f, rounds=2, k=0.5):
    from scipy.sparse import coo_matrix
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))).tocsr()
    A = ((A + A.T) > 0).astype(float)
    d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
    for _ in range(rounds):
        v = v + (A @ v / d - v) * k
        v = v - (A @ v / d - v) * k * 0.98
    return v


def thin(v, f, count, keep=None):
    """Blender's collapse down to count triangles. keep(points) -> 0..1: where more of them stay."""
    me = bpy.data.meshes.new("thin")
    me.from_pydata(v.tolist(), [], f.tolist())
    ob = bpy.data.objects.new("thin", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = count / len(f)
    m.use_collapse_triangulate = True
    if keep is not None:
        g = ob.vertex_groups.new(name="k")
        w = np.clip(keep(v), 0.0, 1.0)
        for lev in np.unique(np.round(w, 1)):
            g.add(np.flatnonzero(np.round(w, 1) == lev).tolist(), float(1 - lev), "REPLACE")
        m.vertex_group = "k"
        m.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg).to_mesh()
    e.calc_loop_triangles()
    V = np.zeros(len(e.vertices) * 3)
    e.vertices.foreach_get("co", V)
    T = np.zeros(len(e.loop_triangles) * 3, int)
    e.loop_triangles.foreach_get("vertices", T)
    bpy.data.objects.remove(ob)
    return V.reshape(-1, 3), T.reshape(-1, 3)


def unwrap(v, f, cost=3.0):
    """uv a corner, in cells."""
    at = xatlas.Atlas()
    at.add_mesh(v.astype(np.float32), f.astype(np.uint32))
    o = xatlas.ChartOptions()
    o.max_cost = cost
    o.normal_deviation_weight = 1.2
    o.normal_seam_weight = 1.0
    p = xatlas.PackOptions()
    p.create_image = False
    p.padding = 2
    p.bruteForce = False
    at.generate(o, p)
    back, idx, uv = at[0]
    uv = np.asarray(uv, float) * (at.width, at.height)
    T, U = back[idx].astype(int), uv[idx]
    a3 = np.linalg.norm(np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]), axis=1).sum()
    d = (U[:, 1] - U[:, 0])[:, 0] * (U[:, 2] - U[:, 0])[:, 1] - (U[:, 1] - U[:, 0])[:, 1] * (U[:, 2] - U[:, 0])[:, 0]
    if d.sum() < 0:   # a mirrored picture would turn the light round
        U = U * (-1, 1)
    return T, U * math.sqrt(a3 / max(np.abs(d).sum(), 1e-12))


def mould(clay, tris, h=0.014, skin=None, extra=None, carve=None, keep=None, rough=None, soft=70, reach=0.05, drop=None, bind=0.035, q=None, crumbs=0.02, cost=3.0):
    """Clay into a part. carve(P) is added to the distance for the fine one alone; rough(P, N) lifts its points;
    drop(P) -> true for what lies hidden; q(P) -> what the skin wants to know of a place."""
    h *= 1.5 if model.DRAFT else 1.0       # drafts are cut from a wider grid
    lo, F = clay.grid(h, extra)
    lv, lf = surface(lo, ndimage.gaussian_filter(F, 0.8), h)
    if carve is not None:
        near = np.flatnonzero(np.abs(F.ravel()) < 0.09)
        F.ravel()[near] += carve(lo + h * np.stack(np.unravel_index(near, F.shape), 1))
    hv, hf = surface(lo, ndimage.gaussian_filter(F, 0.6), h)

    def hidden(v, f):
        f = f[~drop(v[f].mean(1))]
        return tidy(v, f)
    if drop is not None:
        (lv, lf), (hv, hf) = hidden(lv, lf), hidden(hv, hf)
    lv, lf = largest(lv, lf, crumbs)
    hv, hf = largest(hv, hf, crumbs)
    if rough is not None:
        n = np.zeros_like(hv)
        fn = np.cross(hv[hf[:, 1]] - hv[hf[:, 0]], hv[hf[:, 2]] - hv[hf[:, 0]])
        for i in range(3):
            np.add.at(n, hf[:, i], fn)
        hv = hv + norm(n) * rough(hv, norm(n))[:, None]
    lv, lf = thin(relax(lv, lf, 1), lf, tris, keep)
    T, U = unwrap(lv, lf, cost)
    low = Geo(lv, T, None if q is None else q(lv), [[tuple(c) for c in u] for u in U])
    high = Geo(hv, hf, None if q is None else q(hv))
    p = Part(low, high, skin).set(soft=soft, reach=reach)
    p.bone = clay.bind(bind)
    return p


def drape(clay, over, region, tris, h=0.014, skin=None, folds=None, inner=0.03, **kw):
    """Cloth or a crust lying on clay: its skin lifted by `over`, only where region(P) < 0 (a distance, roughly)."""
    def shape(P, F):
        lift = over if np.isscalar(over) else over(P)
        d = F - lift - (0 if folds is None else folds(P))
        return np.maximum(d, region(P)).astype(np.float32)
    hide = lambda P: clay.at(P) < -inner * 0.4
    return mould(clay, tris, h, skin, extra=shape, drop=hide, **kw)


def crystal(at, d, long, r, sides=6, seed=1, tip=0.3, skin=None, bend=0.0, root=0.12):
    """A splinter of growth: uneven sides, a chisel's point, bent a little. q.x runs from root (0) to tip (1)."""
    from mathutils import Vector
    from shapes import poly
    rnd = np.random.default_rng(seed)
    a = 2 * math.pi * (np.arange(sides) + rnd.uniform(-0.28, 0.28, sides)) / sides
    rr = r * rnd.uniform(0.72, 1.12, sides)
    rings, zs = [], (-root, 0.12 * long, (1 - tip) * long)
    for j, (z, s) in enumerate(zip(zs, (0.78, 1.0, 0.62))):
        rings.append(np.column_stack([np.cos(a) * rr * s, np.sin(a) * rr * s, np.full(sides, z) + (rnd.uniform(-0.1, 0.1, sides) * long if j == 2 else 0)]))
    v = np.vstack(rings + [np.array([[r * rnd.uniform(-0.3, 0.3), r * rnd.uniform(-0.3, 0.3), long]])])
    f = [tuple(range(sides))[::-1]]
    for j in range(2):
        f += [(j * sides + i, j * sides + (i + 1) % sides, (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i) for i in range(sides)]
    f += [(2 * sides + i, 2 * sides + (i + 1) % sides, 3 * sides) for i in range(sides)]
    # flat faces need three points each
    f = [t for x in f for t in ([x] if len(x) != 4 else [(x[0], x[1], x[2]), (x[0], x[2], x[3])])]
    p = poly(v, f, min(0.012, r * 0.16), skin, seg=2, cut=0, angle=8)
    p.soft = 25
    for g in (p.lo, p.hi):
        z = g.v[:, 2].copy()
        g.q = np.column_stack([np.clip(z / long, -1, 1), g.v[:, 0] / r, g.v[:, 1] / r])
        g.v[:, 0] += bend * long * np.clip(z / long, 0, 1) ** 2
    z = Vector(d).normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
    y = (up - z * up.dot(z)).normalized()
    return p.basis(y.cross(z), y, z, at)


def spur(path, radii, skin=None, lo=(6, 4), hi=(28, 40), seam=0.0, flat=1.0, groove=0.0):
    """A horn, tooth, claw or rib. q.x runs along, q.z round."""
    from shapes import TAU, limb
    rr = [(r, r * flat) for r in radii]
    b = (lambda u, v: -groove * np.abs(np.sin(TAU * u * 4 + 6 * v)) * (1 - v)) if groove else None
    return limb(path, rr, lo, hi, skin, bump=b, seam=seam).set(soft=75, reach=0.03)


def lace(clay, path, every=0.07, wide=0.055, r=0.009, skin=None, lift=0.4):
    """Stitches over a seam of the skin: only baked on."""
    P = clay.snap(spline(np.asarray(path, float), np.linspace(0, 1, 60)))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    out = []
    rnd = np.random.default_rng(len(path) * 7 + int(s[-1] * 100))
    for x in np.arange(every / 2, s[-1], every):
        c = np.array([np.interp(x, s, P[:, i]) for i in range(3)])
        d = norm(np.array([np.interp(min(x + 0.02, s[-1]), s, P[:, i]) - np.interp(max(x - 0.02, 0), s, P[:, i]) for i in range(3)]))
        n = clay.normal(c)[0]
        a = norm(np.cross(n, d) + d * rnd.uniform(-0.35, 0.35)) * wide * rnd.uniform(0.8, 1.15)
        ends = clay.snap([c - a, c - a * 0.5, c, c + a * 0.5, c + a])
        N = clay.normal(ends)
        ends = ends + N * (np.array([-0.6, 0.7, 1.0, 0.7, -0.6]) * r * 1.6)[:, None]
        out.append(spur(ends, [r * 0.8, r, r, r, r * 0.8], skin, (4, 2), (10, 14)))
    return out
