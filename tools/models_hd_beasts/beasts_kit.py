"""What living things need on top of the kit: bodies modelled as clay (distance fields that melt into one another), fur
laid in clumps along a flow, locks and horns, wet eyes. A Clay gives a Part like any other; its left half is the game mesh
and carries the texture, the right one mirrors it."""
import math

import bpy  # before bmesh, which it brings
import bmesh
import numpy as np
from mathutils import Vector
from scipy import ndimage
from skimage import measure

import bake
import paint
from paint import Texels, _blur, _picture, _slopes, mix, noise, plain, rgb, step
from shapes import Geo, Part, limb, norm, spline


class Low(bake.Low):
    """Clay knows its normals better than the triangles do, and needs them for its middle line."""

    def __init__(self, parts):
        super().__init__(parts)
        for p in parts:
            vn = getattr(p.twin or p, "vn", None)
            if vn is not None:
                if p.twin is not None and p.turned:
                    vn = vn * (1, -1, 1)
                p.N = vn[p.T]


bake.Low = Low


class Skin(Part):
    """A Clay's: near the middle both sides' bones hold it, so mirroring swaps them."""

    def copy(self):
        p = Skin(self.lo.copy(), self.hi.copy())
        p.__dict__.update({k: x for k, x in super().copy().__dict__.items()})
        return p

    def mirror(self):
        p = super().mirror()
        b, swap = self.bone, {".L": ".R", ".R": ".L"}
        p.bone = lambda v: {(k[:-2] + swap[k[-2:]] if k[-2:] in swap else k): w for k, w in b(v * (1, -1, 1)).items()}
        return p


def v3(*a):
    return np.array(a, float)


def _frame(d, up):
    d = d / np.linalg.norm(d)
    s = np.cross(up, d)
    if np.linalg.norm(s) < 1e-3:
        s = np.cross((1.0, 0, 0), d)
    s /= np.linalg.norm(s)
    return d, s, np.cross(d, s)


class Clay:
    """Lumps are laid one on another; k is how softly each melts into what is there."""

    def __init__(self, cell=0.006):
        self.cell = cell
        self.lumps = []      # (points, radii (n, 2), up, k, bone, flow, sign, tag)
        self.F = None

    # building

    def tube(self, path, radii, k=0.04, bone="root", flow=(-1, 0, -0.3), up=(0, 0, 1), sides=False, cut=False, n=9, tag=None):
        """A lump along a path; a radius is a number or (side, up). sides: also at -y, with the bone's .R."""
        path = np.asarray(path, float)
        rad = np.array([(r, r) if np.isscalar(r) else r for r in radii], float)
        if len(path) > 2:
            t = np.linspace(0, 1, n)
            path, rad = spline(path, t), np.maximum(spline(rad, t), 1e-3)
        self.lumps.append((path, rad, np.asarray(up, float), k, bone, np.asarray(flow, float), -1 if cut else 1, tag))
        if sides:
            m = np.array((1, -1, 1.0))
            b = bone[:-2] + ".R" if bone.endswith(".L") else bone
            self.lumps.append((path * m, rad, np.asarray(up, float) * m, k, b, np.asarray(flow, float) * m, -1 if cut else 1, tag))
        return self

    def muscle(self, a, b, r, flat=0.8, belly=0.45, **kw):
        """A spindle between two places, thickest at `belly`."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        t = np.array((0, 0.2, belly, 0.8, 1.0))
        w = np.array((0.35, 0.8, 1.0, 0.68, 0.3)) * r
        return self.tube([a + (b - a) * x for x in t], [(x, x * flat) for x in w], **kw)

    def ball(self, at, r, k=0.03, d=(1, 0, 0), **kw):
        """An egg: r = (along d, side, up)."""
        r = (r, r, r) if np.isscalar(r) else r
        d = np.asarray(d, float) / np.linalg.norm(d)
        at = np.asarray(at, float)
        m = (r[1] + r[2]) / 2
        e = max(r[0] - m, 0.002)
        return self.tube([at - d * e, at + d * e], [r[1:], r[1:]], k, **kw)

    # measuring

    @staticmethod
    def _dist(P, lump):
        path, rad, up = lump[:3]
        best = np.full(len(P), 9.0, np.float32)
        for a, b, ra, rb in zip(path[:-1], path[1:], rad[:-1], rad[1:]):
            d, s, w = _frame(b - a, up)
            l = np.linalg.norm(b - a)
            q = P - a.astype(np.float32)
            x = q @ d.astype(np.float32)
            t = np.clip(x / l, 0, 1)
            r = ra + (rb - ra) * t[:, None]
            mid = r.mean(1)
            c = np.stack([(x - t * l) / mid, (q @ s.astype(np.float32)) / r[:, 0], (q @ w.astype(np.float32)) / r[:, 1]], 1)
            k0 = np.linalg.norm(c, axis=1)
            k1 = np.linalg.norm(c / np.stack([mid, r[:, 0], r[:, 1]], 1), axis=1)
            best = np.minimum(best, np.where(k0 < 1e-3, -mid, k0 * (k0 - 1) / np.maximum(k1, 1e-6)))
        return best

    def fire(self, extra=0.05):
        """Works out the field."""
        c = self.cell
        lo = np.min([l[0].min(0) - l[1].max() for l in self.lumps if l[6] > 0], 0) - extra
        hi = np.max([l[0].max(0) + l[1].max() for l in self.lumps if l[6] > 0], 0) + extra
        lo[1] = -(math.ceil(max(-lo[1], hi[1]) / c) * c)   # y = 0 lies on the grid
        n = np.ceil((hi - lo) / c).astype(int) + 1
        n[1] = 2 * round(-lo[1] / c) + 1
        self.lo, self.n = lo, n
        F = np.full(tuple(n), 0.3, np.float32)
        ax = [np.float32(lo[i] + np.arange(n[i]) * c) for i in range(3)]
        for l in self.lumps:
            k, sign = l[3], l[6]
            m = l[1].max() + k + 3 * c + (0.06 if sign > 0 else 0)
            a = np.maximum(((l[0].min(0) - m - lo) / c).astype(int), 0)
            b = np.minimum(((l[0].max(0) + m - lo) / c).astype(int) + 2, n)
            if (b <= a).any():
                continue
            g = np.stack(np.meshgrid(*[ax[i][a[i]:b[i]] for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
            s = tuple(slice(a[i], b[i]) for i in range(3))
            d = self._dist(g, l).reshape(F[s].shape)
            f = F[s]
            if sign > 0:
                h = np.maximum(k - np.abs(f - d), 0) / k
                F[s] = np.minimum(f, d) - h * h * k / 4
            else:
                h = np.maximum(k - np.abs(f + d), 0) / k
                F[s] = np.maximum(f, -d) + h * h * k / 4
        self.F = ndimage.gaussian_filter(F, 0.8)
        self.G = np.stack(np.gradient(self.F, c), 0).astype(np.float32)
        return self

    def at(self, P):
        return ndimage.map_coordinates(self.F, ((P - self.lo) / self.cell).T, order=1, mode="nearest")

    def normal(self, P):
        x = ((P - self.lo) / self.cell).T
        return norm(np.stack([ndimage.map_coordinates(g, x, order=1, mode="nearest") for g in self.G], 1))

    def onto(self, P, off=0.0, laps=3):
        """Brings points onto the skin, or `off` above it."""
        for _ in range(laps):
            P = P - self.normal(P) * (self.at(P) - off)[:, None]
        return P

    def _near(self, P, soft):
        """How much each lump has a say at each point."""
        on = [l for l in self.lumps if l[6] > 0]
        D = np.stack([self._dist(P.astype(np.float32), l) for l in on], 1)
        W = np.exp(-np.maximum(D - D.min(1, keepdims=True), 0) / soft)
        return on, W / W.sum(1, keepdims=True)

    def weights(self, soft=0.022):
        """For Part.bone."""
        def f(P):
            on, W = self._near(np.asarray(P, float), soft)
            out = {}
            for l, w in zip(on, W.T):
                out[l[4]] = out.get(l[4], 0) + w
            names = list(out)
            M = np.stack([out[n] for n in names], 1)
            if M.shape[1] > 4:   # a corner hangs on four bones at most
                cut = np.sort(M, 1)[:, -4][:, None]
                M = np.where(M >= cut, M, 0)
            M = np.where(M < 0.03, 0, M)
            M /= M.sum(1, keepdims=True)
            return {n: M[:, i] for i, n in enumerate(names)}
        return f

    def cuts(self, P, N):
        """Patches of texture: a number a lump's tag; limbs (tags that begin with "limb") are cut into outside and inside."""
        on = [l for l in self.lumps if l[6] > 0 and l[7] is not None and l[4][-2:] != ".R"]
        D = np.stack([self._dist(P.astype(np.float32), l) for l in on], 1)
        who = D.argmin(1)
        names = sorted({l[7] for l in on})
        out = np.zeros(len(P), int)
        for i, l in enumerate(on):
            s = who == i
            if not s.any():
                continue
            out[s] = names.index(l[7]) * 2
            if l[7].startswith("limb"):
                best, y = np.full(s.sum(), 9.0), np.zeros(s.sum())
                for a, b in zip(l[0][:-1], l[0][1:]):
                    t = np.clip((P[s] - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                    A = a + (b - a) * t[:, None]
                    d = np.linalg.norm(P[s] - A, axis=1)
                    y = np.where(d < best, P[s, 1] - A[:, 1], y)
                    best = np.minimum(best, d)
                out[s] += y < 0
        return out

    def flow(self, P, N=None):
        on, W = self._near(P, 0.03)
        d = W @ np.stack([l[5] for l in on])
        N = self.normal(P) if N is None else N
        return norm(d - N * (d * N).sum(1, keepdims=True))

    # meshes

    def _march(self, F, step_=1):
        v, f, _, _ = measure.marching_cubes(F, 0.0, step_size=step_)
        return v * self.cell + self.lo, f[:, ::-1]

    def high(self, bump=None, slot=0):
        v, f = self._march(self.F)
        f = f[(v[f][:, :, 1] > -0.03).all(1)]      # the mirrored half brings its own
        used, back = np.unique(f, return_inverse=True)
        v, f = v[used], back.reshape(-1, 3)
        n = self.normal(v)
        if bump is not None:
            v = v + n * bump(v, n)[:, None]
        g = Geo(v, f, v.copy(), None, slot)
        nn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        if (nn * n[f[:, 0]]).sum() < 0:
            g.flip()
        return g

    def low(self, tris, off=0.008, dens=None, keep=None, regions=None, big=None):
        """The left half, thinned to so many triangles. off: how far over the skin it lies, a number or f(P);
        keep(P): 0 to 1, where to spend them; regions(P, N) -> a number each, where the texture is cut; big(P) scales texels."""
        c = self.cell
        # thinner than the field it comes from
        F = self.F
        if callable(off):
            ax = [np.float32(self.lo[i] + np.arange(self.n[i]) * c) for i in range(3)]
            F = F - off(np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)).reshape(F.shape)
        else:
            F = F - off
        F = ndimage.gaussian_filter(F, 1.0)
        v, f = self._march(F, 2 if c < 0.008 else 1)
        if _vol(v, f) < 0:
            f = f[:, ::-1]
        me = bpy.data.meshes.new("clay")
        me.from_pydata(v.tolist(), [], f.tolist())
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=c * 0.4, plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        # crumbs
        left = set(bm.verts)
        while left:
            one, stack = [], [left.pop()]
            while stack:
                x = stack.pop()
                one.append(x)
                for e in x.link_edges:
                    o = e.other_vert(x)
                    if o in left:
                        left.discard(o)
                        stack.append(o)
            if len(one) < 60:
                for x in one:
                    bm.verts.remove(x)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("clay", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        P = np.array([x.co[:] for x in me.vertices])
        mod = ob.modifiers.new("d", "DECIMATE")
        mod.ratio = min(1.0, tris / len(me.polygons))
        if keep is not None:
            g = ob.vertex_groups.new(name="k")
            w = np.clip(keep(P), 0, 1)
            for i, x in enumerate(w):
                g.add([i], float(x), "REPLACE")
            mod.vertex_group = "k"
            mod.invert_vertex_group = True
            mod.vertex_group_factor = 1.0
        bpy.ops.object.modifier_apply(modifier="d")
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for e in bm.edges:
            if e.is_boundary:
                for x in e.verts:
                    x.co.y = 0
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-4)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        bm.normal_update()
        mid = np.array([x.calc_center_median()[:] for x in bm.faces])
        nor = np.array([x.normal[:] for x in bm.faces])
        lab = np.zeros(len(mid), int) if regions is None else np.asarray(regions(mid, nor), int)
        # no lone faces at the borders
        for _ in range(4):
            new = lab.copy()
            for x in bm.faces:
                near = [lab[o.index] for e in x.edges for o in e.link_faces if o is not x]
                if near and near.count(lab[x.index]) <= len(near) - 2:
                    new[x.index] = max(set(near), key=near.count)
            lab = new
        for e in bm.edges:
            e.seam = bool(len(e.link_faces) == 2 and lab[e.link_faces[0].index] != lab[e.link_faces[1].index])
        bm.to_mesh(me)
        bm.free()
        me.uv_layers.new(name="uv")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.01)
        bpy.ops.object.mode_set(mode="OBJECT")
        V = np.array([x.co[:] for x in me.vertices])
        T = np.array([x.vertices[:] for x in me.polygons])
        uv = np.zeros(len(T) * 6)
        me.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 3, 2)
        bpy.data.objects.remove(ob)
        # each patch in cells, apart from the others
        for m, l in enumerate(_pieces(T, uv)):
            a3 = np.linalg.norm(np.cross(V[T[l, 1]] - V[T[l, 0]], V[T[l, 2]] - V[T[l, 0]]), axis=1).sum()
            e, h = uv[l, 1] - uv[l, 0], uv[l, 2] - uv[l, 0]
            a2 = np.abs(e[:, 0] * h[:, 1] - e[:, 1] * h[:, 0]).sum()
            s = math.sqrt(a3 / max(a2, 1e-12)) * (1 if big is None else float(np.mean(big(V[T[l]].mean(1)))))
            uv[l] = (uv[l] - uv[l].reshape(-1, 2).min(0)) * s + (m * 40.0, 0)
        g = Geo(V, T, V.copy(), [[tuple(q) for q in u] for u in uv])
        n = self.normal(V)
        n[np.abs(V[:, 1]) < 1e-6, 1] = 0
        # small cavities (mouth, nostrils) may turn the field's normal from the thinned faces
        fn = np.zeros_like(V)
        fc = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        for k in range(3):
            np.add.at(fn, T[:, k], fc)
        fn = norm(fn)
        n = norm(np.where((n * fn).sum(1, keepdims=True) < 0.5, fn, n * 0.5 + fn * 0.5))
        n[np.abs(V[:, 1]) < 1e-6, 1] = 0
        return g, norm(n)

    def part(self, tris, skins, fur=None, bump=None, off=0.008, soft=0.022, reach=0.05, **kw):
        """The left half as a Part (mirror it with both()). fur: Geos to bake on, in slot 1 and up."""
        if self.F is None:
            self.fire()
        lo, vn = self.low(tris, off, **kw)
        hi = self.high(bump)
        for i, g in enumerate(fur or []):
            hi.join(g, i + 1)
        p = Skin(lo, hi, None)
        p.skins = list(skins)
        p.outlines = [None] * len(p.skins)
        p.vn = vn
        p.reach = reach
        p.bone = self.weights(soft)
        return p

    # fur

    def fur(self, count, length, width, lift=0.02, where=None, seed=0, seg=6, flow=None, wild=0.25, sink=0.004):
        """Clumps over the skin along the flow, roots under tips like tiles. length, width, lift: numbers or f(P);
        where(P, N): 0 to 1, how thick it grows. q = (a number per clump, across -1..1, root 0 to tip 1)."""
        rnd = np.random.default_rng(seed)
        v, f = self._march(self.F, 2)
        a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
        many = count * 6
        t = rnd.choice(len(f), many, p=a / a.sum())
        b = rnd.random((many, 2))
        b = np.where(b.sum(1, keepdims=True) > 1, 1 - b, b)
        P = v[f[t, 0]] * (1 - b.sum(1))[:, None] + v[f[t, 1]] * b[:, :1] + v[f[t, 2]] * b[:, 1:]
        P = self.onto(P)
        P = P[P[:, 1] > -0.025]
        if where is not None:
            P = P[rnd.random(len(P)) < where(P, self.normal(P))]
        # even spacing: drop those too close to an earlier one
        val = lambda x, q: np.broadcast_to(x(q) if callable(x) else x, (len(q),)).astype(float)
        P = _spread(P, count, rnd)
        n = len(P)
        L, W, H = (val(x, P) * rnd.uniform(0.78, 1.25, n) for x in (length, width, lift))
        turn = rnd.normal(0, wild, n)
        tone = rnd.random(n)
        path, nor, side = [P - self.normal(P) * sink], [self.normal(P)], []
        x = P
        way = None
        for i in range(seg):
            N = self.normal(x)
            d = self.flow(x, N) if flow is None else norm(flow(x) - N * (flow(x) * N).sum(1, keepdims=True))
            s = np.cross(N, d)
            d = norm(d * np.cos(turn)[:, None] + s * np.sin(turn)[:, None])
            way = d if way is None else norm(way * 0.55 + d * 0.45)
            side.append(np.cross(N, way))
            x = self.onto(x + way * (L / seg)[:, None], 0.0, 1)
            u = (i + 1) / seg
            path.append(x + self.normal(x) * (H * math.sin(math.pi * min(u * 0.78, 1)) ** 0.8)[:, None])
            nor.append(self.normal(x))
        side = [side[0]] + side
        across = np.array((-1, -0.55, 0, 0.55, 1.0))
        ridge = np.array((-0.55, 0.42, 0.22, 0.48, -0.55))
        V, Q = [], []
        for i in range(seg + 1):
            u = i / seg
            w = W * (0.55 + 0.45 * smooth01(u / 0.35)) * (1 - max(0, (u - 0.35) / 0.65) ** 1.5) * 0.5
            for c, r in zip(across, ridge):
                V.append(path[i] + side[i] * (w * c)[:, None] + nor[i] * (w * r * 0.9)[:, None])
                Q.append(np.stack([tone, np.full(n, c), np.full(n, u)], 1))
        V, Q = np.stack(V, 1), np.stack(Q, 1)                     # (clumps, rows * 5, 3)
        m = len(across)
        face = []
        for i in range(seg):
            for j in range(m - 1):
                a0, a1, b0, b1 = i * m + j, i * m + j + 1, (i + 1) * m + j, (i + 1) * m + j + 1
                face += [(a0, b0, b1), (a0, b1, a1)] if i < seg - 1 else [(a0, b0, a1)]
        face = np.array(face)
        F = (face[None] + (np.arange(n) * V.shape[1])[:, None, None]).reshape(-1, 3)
        V, Q = V.reshape(-1, 3), Q.reshape(-1, 3)
        nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if (nn * self.normal(V[F[:, 0]])).sum() < 0:
            F = F[:, ::-1]
        return Geo(V, F, Q)


def smooth01(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


def _spread(P, count, rnd):
    from scipy.spatial import cKDTree
    if len(P) <= count:
        return P
    # thin out by the nearest neighbour until few enough are left
    area = 1.0
    r = 0.002
    order = rnd.permutation(len(P))
    P = P[order]
    while len(P) > count:
        tree = cKDTree(P)
        gone = np.zeros(len(P), bool)
        for i, j in sorted(tree.query_pairs(r)):
            if not gone[i] and not gone[j]:
                gone[j] = True
        P = P[~gone]
        r *= 1.15
    return P


def _vol(v, f):
    return float(np.einsum("ij,ij->", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])))


def _pieces(T, uv):
    parent = list(range(len(T)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    ids = {}
    for i in range(len(T)):
        for k in range(3):
            j = ids.setdefault((int(T[i][k]), round(float(uv[i][k][0]), 5), round(float(uv[i][k][1]), 5)), i)
            parent[find(i)] = find(j)
    r = np.array([find(i) for i in range(len(T))])
    return [np.flatnonzero(r == x) for x in np.unique(r)]


# Things stuck on

def horn(path, r, skin=None, lo=(7, 5), hi=(28, 40), rings=0.0, flat=1.0, tip=0.0, up=(0, 0, 1), blunt=1.5):
    """Horn, claw, tusk, tooth: thins to a point along the path. rings: growth rings so deep. q as limb's."""
    k = 8
    path = spline(np.asarray(path, float), np.linspace(0, 1, k + 1))
    rr = [(max(r * (1 - (i / k) ** blunt), tip), max(r * flat * (1 - (i / k) ** blunt), tip)) for i in range(k + 1)]
    b = None
    if rings:
        def b(u, v):
            x = np.abs(np.sin(v * math.pi * 9 + 0.6 * np.sin(u * 2 * math.pi)))
            return -rings * (1 - x) ** 3 * (1 - v) + rings * 0.5 * np.sin(u * 2 * math.pi * 5 + v * 3) * (1 - v)
    return limb(path, rr, lo, hi, skin, up=up, caps=(False, False), bump=b).set(soft=80, reach=0.02)


def lock(path, width, out, thick=0.4, skin=None, lo=(4, 5), hi=(28, 28), strands=3, seed=0, root=0.6):
    """A thick lock of hair: a flat leaf that lies along a path, parted into strands. out: where its flat side looks.
    q = (a number for this lock, across -1..1, root 0 to tip 1)."""
    path = np.asarray(path, float)
    rnd = np.random.default_rng(seed)
    ph = rnd.random(4) * 6.28
    tone = rnd.random()

    def make(nu, nv, high):
        u = np.arange(nu) / nu * 2 * math.pi + (math.pi if nu > 5 else 0)
        v = np.linspace(0, 1, nv)
        P = spline(path, v)
        d = norm(np.gradient(P, axis=0))
        s = norm(np.cross(np.asarray(out, float), d))
        w = np.cross(d, s)
        V, Q = [], []
        for j in range(nv):
            x = v[j]
            wd = width * 0.5 * (root + (1 - root) * smooth01(x / 0.3)) * max(1 - max(0, (x - 0.3) / 0.7) ** 1.7, 0.0)
            c, q = np.cos(u), np.sin(u)
            h = q * thick
            if high:
                g = np.abs(np.sin(c * strands * math.pi * 0.5 * 1.02 + ph[0] + 0.5 * math.sin(x * 4 + ph[1])))
                h = h * (0.62 + 0.55 * g ** 0.6) + 0.05 * np.sin(c * strands * 7 + ph[2] + x * 5) * np.sign(q)
            V.append(P[j] + s[j] * (wd * c)[:, None] + w[j] * (wd * h)[:, None])
            Q.append(np.stack([np.full(nu, tone), c, np.full(nu, x)], 1))
        V, Q = np.array(V), np.array(Q)
        f = []
        for j in range(nv - 1):
            for i in range(nu):
                k = (i + 1) % nu
                a = (j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i)
                f.append(a if j < nv - 2 else (a[0], a[1], a[3]))
        g = Geo(V.reshape(-1, 3), f, Q.reshape(-1, 3))
        a = g.v
        if sum(np.dot(a[x[0]] - a.mean(0), np.cross(a[x[1]] - a.mean(0), a[x[2]] - a.mean(0))) for x in g.f) < 0:
            g.flip()
        # laid flat as two sides
        if not high:
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            uvs = []
            back = g.f[0] != f[0]
            for t, x in enumerate(g.f):
                j, i = t // nu, t % nu
                q0 = f[t]
                m = {}
                for c_ in q0:
                    jj, ii = divmod(c_, nu)
                    an = u[ii] if not (ii == 0 and i == nu - 1) else u[0] + 2 * math.pi
                    m[c_] = (L[jj], (an - u[0]) / (2 * math.pi) * width * 2.0 * (0.25 + 0.75 * max(1 - max(0, (v[jj] - 0.3) / 0.7) ** 1.7, 0)))
                uvs.append([m[c_] for c_ in x])
            g.uv = uvs
        return g
    p = Part(make(*lo, False), make(*hi, True), skin)
    p.soft, p.reach = 85, width * 0.3
    return p


# Skins

def _ramp(c, deep, mid, tip, t):
    return mix(mix(np.tile(rgb(deep), (c.n, 1)), np.tile(rgb(mid), (c.n, 1)), step(0.0, 0.45, t)), np.tile(rgb(tip), (c.n, 1)), step(0.45, 1.0, t))


def fur(col, tip=1.16, root=0.76, team=0.0, vary=0.16, rough=0.86, streak=0.22, calm=0.85):
    """col: a colour or f(P) -> colours. Reads q of Clay.fur and lock."""
    def skin(c):
        a = col(c.P) if callable(col) else np.tile(rgb(col) if isinstance(col, str) else col, (c.n, 1))
        t = team(c.P) if callable(team) else np.full(c.n, float(team), np.float32)
        a = mix(a, np.tile(np.array((0.66, 0.64, 0.66), np.float32), (c.n, 1)), t)
        s, tone, x = c.q[:, 2], c.q[:, 0], c.q[:, 1]
        k = root + (1 - root) * step(0.0, 0.5, s) + (tip - 1) * step(0.45, 1.0, s)
        k = k * (1 + vary * (tone - 0.5)) * (0.9 + 0.2 * c.noise(0.25, 2, 61))
        st = noise(np.column_stack([x * 0.05 + tone * 7, s * 0.008, tone * 3]), 0.012, 2, 62)
        k = k * (1 - streak * 0.5 + streak * st)
        a = np.clip(a * k[:, None], 0, 1)
        d = plain(c, a, rough, 0.0, 0.0, edge=np.clip(a * 1.35 + 0.05, 0, 1), edgy=0.45, dirt=0.55)
        d["team"] = t
        d["calm"] = np.full(c.n, calm, np.float32)
        d["h"] += 0.0012 * (st - 0.5)
        return d
    return skin


def hide(col, rough=0.7, folds=0.0015, spots=0.3, dirt=0.7, edge=1.3, grain=0.0012, wet=None):
    """Bare skin with pores and fine creases. wet(P): where it is moist."""
    def skin(c):
        a = col(c.P) if callable(col) else np.tile(rgb(col) if isinstance(col, str) else col, (c.n, 1))
        n = c.noise(0.12, 4, 71)
        f = c.noise(0.012, 2, 72)
        cr = 1 - np.abs(c.noise(0.035, 2, 73, (1, 1, 0.5)) * 2 - 1)
        a = np.clip(a * (1 - spots * 0.5 + spots * n)[:, None] * (0.92 + 0.16 * f)[:, None], 0, 1)
        a = a * (1 - 0.25 * step(0.86, 1.0, cr))[:, None]
        d = plain(c, a, rough + 0.1 * (f - 0.5), 0.0, 0.0, edge=np.clip(a * edge + 0.04, 0, 1), edgy=0.5, dirt=dirt)
        d["h"] += grain * f - folds * step(0.8, 1.0, cr)
        if wet is not None:
            d["rough"] = d["rough"] + (0.22 - d["rough"]) * wet(c.P)
        return d
    return skin


def bone(col="#d9c9a2", root="#6b4a30", tip=None, long=1.0, rough=0.5, cracks=0.8, dark=0.45, dirt=0.7):
    """Horn, tusk, claw: stained at the root, worn pale toward the point. long: length in cells (q.x)."""
    def skin(c):
        t = np.clip(c.q[:, 0] / long, 0, 1)
        n = c.noise(0.06, 3, 81)
        g = noise(np.column_stack([c.q[:, 0] * 0.12, c.q[:, 1], np.zeros(c.n)]), 0.012, 3, 82)      # runs along
        a = mix(np.tile(rgb(root), (c.n, 1)), np.tile(rgb(col), (c.n, 1)), step(0.0, dark, t + 0.25 * (n - 0.5)))
        if tip:
            a = mix(a, np.tile(rgb(tip), (c.n, 1)), step(0.72, 1.0, t))
        a = a * (0.76 + 0.3 * g + 0.2 * n)[:, None]
        crack = step(0.80, 0.87, noise(np.column_stack([c.q[:, 0] * 0.16, c.q[:, 1], np.zeros(c.n)]), 0.016, 2, 83)) * step(0.4, 0.7, n) * cracks
        a = mix(a, a * 0.4, crack)
        d = plain(c, np.clip(a, 0, 1), rough + 0.2 * (n - 0.5), 0.0, 0.0, edge=np.clip(a * 1.25 + 0.08, 0, 1), edgy=0.6, dirt=dirt)
        d["h"] += 0.0014 * g - 0.003 * crack
        return d
    return skin


def iris(at, look, r, core="#fff3a8", rim="#ff9a14", slit=0.22, heat=1.0, ring=0.62, up=(0, 0, 1)):
    """An eye that burns: looks along `look` from its middle. slit: half the pupil's width."""
    at, look = np.asarray(at, float), norm(np.asarray(look, float)[None])[0]
    s = norm(np.cross(np.asarray(up, float), look)[None])[0]
    w = np.cross(look, s)

    def skin(c):
        q = c.P - at
        x, y = (q @ s) / r, (q @ w) / r
        d = np.hypot(x, y)
        a = mix(np.tile(rgb(core), (c.n, 1)), np.tile(rgb(rim), (c.n, 1)), step(0.15, ring, d))
        pupil = 1 - step(0.75, 1.0, np.hypot(x / slit, y / (ring * 0.95)))
        white = step(ring + 0.05, ring + 0.2, d)
        a = mix(a, np.tile(rgb("#120a08"), (c.n, 1)), np.maximum(pupil, white))
        glint = 1 - step(0.10, 0.17, np.hypot(x + 0.25, y - 0.3))
        a = mix(a, np.ones((c.n, 3), np.float32), glint)
        k = plain(c, a, 0.12, 0.0, 0.0, edgy=0.0, dirt=0.0)
        k["emit"] = np.maximum((1 - np.maximum(pupil, white)) * heat, glint * 0.9).astype(np.float32)
        return k
    return skin


def finish(low, m, top, floor=0.0, glow_reach=True):
    """paint.finish for hides: where a skin says calm, seams and edges are only hinted at, or fur turns to noise. All skins, then light and wear. Gives the three pictures at half the baked size:
    colour + team, normal, and (shade, rough, metal, light)."""
    n = len(m.at)
    keys = dict(col=3, edge=3, rough=1, metal=1, wear=1, h=1, emit=1, team=1, edgy=1, dirt=1, calm=1)
    a = {k: np.zeros((n, 3) if w == 3 else n, np.float32) for k, w in keys.items()}
    for k, p in enumerate(low.base):
        mine = m.part == k
        for s, skin in enumerate(p.skins):
            at = np.flatnonzero(mine & (m.slot == s))
            if len(at):
                d = skin(Texels(m, at, p, s))
                for key in keys:
                    a[key][at] = d.get(key, 0.0)
                a["col"][at] *= p.shade
    idx = np.full(m.size * m.size, -1, np.int64)
    idx[m.at] = np.arange(n)
    ways = _slopes(m, idx)
    # height into the normal
    g = np.zeros((n, 3), np.float32)
    for i, j, d, dd, ok in ways:
        g += ((a["h"][i] - a["h"][j]) / dd * ok)[:, None] * d
    m.Nd = norm(m.N - g)
    # bent outward (edges) or inward (seams), in 1 / cells
    bend = np.zeros(n, np.float32)
    for i, j, d, dd, ok in ways:
        bend += ((m.Nd[i] - m.Nd[j]) * d).sum(1) / dd * ok
    fine = _blur(m, np.clip(bend, -260, 260), 1.0)
    wide = _blur(m, np.clip(bend, -160, 160), 5.0)
    edge = step(14, 90, fine) * 0.85 + step(6, 34, wide) * 0.4
    seam = step(10, 90, -fine) * 0.8 + step(6, 40, -wide) * 0.5
    edge, seam = edge * (1 - 0.75 * a["calm"]), seam * (1 - 0.8 * a["calm"])
    shine = a["emit"] > 0.02
    grain = noise(m.P, 0.05, 3, 41)
    big = noise(m.P, 0.22, 3, 42)
    col = a["col"]
    # paint rubbed off along edges
    rub = np.clip(edge, 0, 1) * step(0.40, 0.62, grain * 0.6 + big * 0.4 + 0.12) * a["wear"]
    col = mix(col, a["edge"], np.clip(rub * 1.1, 0, 0.9))
    a["team"] *= 1 - np.clip(rub * 1.1, 0, 0.85)
    a["rough"] -= 0.12 * rub
    a["metal"] = np.clip(a["metal"] + 0.4 * rub * (a["metal"] > 0.05), 0, 1)
    # painted light: from above, cool in the shade
    sky = np.clip(m.sky / np.percentile(m.sky, 97), 0, 1.05)
    # in fur the light lies on the mass, not on each hair
    k = a["calm"]
    sky = sky + (_blur(m, sky, 9.0) - sky) * 0.75 * k
    shade = m.ao + (_blur(m, m.ao, 9.0) - m.ao) * 0.6 * k
    up = 0.5 + 0.5 * mix(m.Nd, norm(np.stack([_blur(m, m.Nd[:, i], 7.0) for i in range(3)], 1)), k)[:, 2]
    high = np.clip((m.P[:, 2] - floor) / (top - floor), 0, 1)
    lit = (0.36 + 0.58 * sky + 0.24 * up ** 1.5) * (0.60 + 0.40 * step(0.05, 0.75, shade)) * (0.80 + 0.26 * high)
    tint = mix(np.array((0.80, 0.86, 1.10), np.float32), np.array((1.05, 1.01, 0.94), np.float32), step(0.25, 0.95, lit))
    col = col * lit[:, None] * tint
    col = mix(col, np.clip(a["edge"] * (0.45 + 0.6 * lit)[:, None], 0, 1), np.clip(edge, 0, 1) * a["edgy"] * 0.8)
    col = mix(col, col * np.array((0.34, 0.32, 0.36), np.float32), np.clip(seam, 0, 1) * 0.85)
    # dirt: in corners, and dust from the ground up
    grime = np.clip(step(0.75, 0.25, shade) * (0.35 + 0.8 * big) + 0.0, 0, 1) * a["dirt"] * 0.42
    col = mix(col, np.tile(rgb("#1c1815"), (n, 1)), np.clip(grime, 0, 0.7))
    # rain has run down what stands upright
    runs = step(0.52, 0.78, noise(m.P, 0.014, 2, 43, (1, 1, 14)) * (1 - a['calm'])) * step(0.75, 0.3, np.abs(m.Nd[:, 2])) * (0.3 + 0.7 * big) * a["dirt"] * 0.30
    col = mix(col, np.tile(rgb("#211b17"), (n, 1)), np.clip(runs, 0, 0.5))
    # and the paint has chipped here and there
    chip = step(0.71, 0.73, noise(m.P, 0.016, 2, 44)) * step(0.55, 0.8, big * 0.7 + 0.5 * np.clip(_blur(m, edge, 9.0) * 2.0, 0, 1)) * (a["wear"] > 0.45)
    col = mix(col, a["edge"] * lit[:, None] * 0.55, chip * 0.75)
    a["team"] *= 1 - 0.8 * chip
    dust = step(0.30, 0.0, high + 0.25 * (big - 0.5)) * a["dirt"] * 0.38 * (0.5 + 0.5 * grain)
    col = mix(col, np.tile(rgb("#6e5a48") * 0.72, (n, 1)), np.clip(dust, 0, 0.6))
    a["rough"] += 0.25 * np.clip(grime + dust, 0, 1)
    col = np.where(shine[:, None], a["col"], col)
    # tangent space
    T, N0 = m.T0, m.N0
    B = np.cross(N0, T) * m.sign[:, None]
    k = np.stack([(m.Nd * T).sum(1), (m.Nd * B).sum(1), (m.Nd * N0).sum(1)], 1)
    k = norm(np.maximum(k, (-1, -1, 0.05)))
    ao = np.clip(0.25 + 0.75 * m.ao, 0, 1) * (1 - 0.35 * np.clip(seam, 0, 1))
    one = _picture(m, np.column_stack([np.clip(col, 0, 1), np.clip(a["team"], 0, 1)]))
    two = _picture(m, k * 0.5 + 0.5)
    three = _picture(m, np.column_stack([ao, np.clip(a["rough"], 0.08, 1), np.clip(a["metal"], 0, 1), np.clip(a["emit"], 0, 1)]))
    return one, two, three


paint.finish = finish
