"""From the high shapes to the game mesh's textures. Rays are Embree's (what Cycles bakes with), a second a million,
so that a whole unit takes under two minutes and every texel's place, normal and shade can be painted on by numpy.
"""
import math
import multiprocessing as mp

import bpy
import numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from scipy import ndimage

from shapes import norm


QUICK = False   # packs the patches loosely, for drafts


def tris(g):
    """Faces cut into triangles: (corners (t, 3), their uv or None, slot)."""
    if hasattr(g, "T"):
        return g.T, None, np.zeros(len(g.T), int)
    T, U, S = [], [], []
    for f, u, s in zip(g.f, g.uv, g.slot):
        if len(f) == 4:   # across the shorter diagonal
            a, b, c, d = (g.v[i] for i in f)
            cut = [(0, 1, 2), (0, 2, 3)] if np.linalg.norm(a - c) <= np.linalg.norm(b - d) + 1e-9 else [(0, 1, 3), (1, 2, 3)]
        elif len(f) == 3:
            cut = [(0, 1, 2)]
        else:
            cut = [(0, i, i + 1) for i in range(1, len(f) - 1)]
        for c in cut:
            T.append([f[i] for i in c])
            U.append(None if u is None else [u[i] for i in c])
            S.append(s)
    return np.array(T), U, np.array(S)


def face_normals(v, T):
    return np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]])


def corner_normals(v, T, degrees):
    """Normals a corner, from the faces round it that turn less than `degrees`, by their size and angle."""
    if degrees >= 180:
        n = face_normals(v, T)
        out = np.stack([sum(np.bincount(T[:, k], n[:, a], len(v)) for k in range(3)) for a in range(3)], 1)
        return norm(out)[T]
    big = face_normals(v, T)
    n = norm(big)
    lim = math.cos(math.radians(degrees))
    e = [norm(v[T[:, (k + 1) % 3]] - v[T[:, k]]) for k in range(3)]
    ang = np.stack([np.arccos(np.clip((e[k] * -e[k - 1]).sum(1), -1, 1)) for k in range(3)], 1)
    w = np.linalg.norm(big, axis=1)[:, None] * ang
    order = np.argsort(T.ravel(), kind="stable")
    who = T.ravel()[order]
    start = np.flatnonzero(np.r_[True, who[1:] != who[:-1], True])
    out = np.zeros((len(T) * 3, 3))
    for a, b in zip(start[:-1], start[1:]):
        c = order[a:b]
        fn = n[c // 3]
        ww = w.ravel()[c]
        ok = fn @ fn.T >= lim
        out[c] = (ok * ww[None]) @ fn
    out = norm(out)
    bad = np.linalg.norm(out, axis=1) < 0.5
    out[bad] = n[np.flatnonzero(bad) // 3]
    return out.reshape(-1, 3, 3)


def _islands(v, T, U, degrees=48):
    """uv for faces that brought none: neighbours that look nearly the same way are laid flat together."""
    todo = [i for i, u in enumerate(U) if u is None]
    if not todo:
        return
    n = norm(face_normals(v, T))
    size = np.linalg.norm(face_normals(v, T), axis=1)
    edge = {}
    for i in todo:
        for k in range(3):
            edge.setdefault(tuple(sorted((T[i][k], T[i][(k + 1) % 3]))), []).append(i)
    left = set(todo)
    lim = math.cos(math.radians(degrees))
    for seed in sorted(todo, key=lambda i: -size[i]):
        if seed not in left:
            continue
        left.discard(seed)
        group, stack, d = [seed], [seed], n[seed]
        while stack:
            i = stack.pop()
            for k in range(3):
                for j in edge[tuple(sorted((T[i][k], T[i][(k + 1) % 3])))]:
                    if j in left and n[j] @ d >= lim:
                        left.discard(j)
                        group.append(j)
                        stack.append(j)
        d = norm((n[group] * size[group][:, None]).sum(0)[None])[0]
        up = np.array((0.0, 0, 1)) if abs(d[2]) < 0.85 else np.array((1.0, 0, 0))
        a = norm(np.cross(up, d)[None])[0]
        b = np.cross(d, a)
        for i in group:
            U[i] = [(float(v[c] @ a) + 1000 + 10 * seed, float(v[c] @ b)) for c in T[i]]


def _atlas(v, T):
    """Few large patches with little stretch, in cells."""
    import xatlas
    a = xatlas.Atlas()
    a.add_mesh(v.astype(np.float32), T.astype(np.uint32), corner_normals(v, T, 180).reshape(-1, 3)[np.unique(T.ravel(), return_index=True)[1]].astype(np.float32) if len(np.unique(T)) == len(v) else None)
    c = xatlas.ChartOptions()
    c.max_iterations, c.normal_deviation_weight, c.max_cost = 4, 1.2, 4.0
    a.generate(c)
    _, F, uv = a[0]
    U = uv[F].astype(float) * (a.width, a.height)
    d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    flat = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()
    return U * math.sqrt(np.linalg.norm(face_normals(v, T), axis=1).sum() / max(flat, 1e-9))


class Low:
    """The game mesh of all parts: corners' places, normals, uv."""

    def __init__(self, parts):
        self.parts = parts
        self.base = [p for p in parts if p.twin is None]
        for p in self.base:
            T, U, _ = tris(p.lo)
            if p.atlas:
                U = _atlas(p.lo.v, T)
            else:
                _islands(p.lo.v, T, U)
            p.T, p.U = T, np.array(U, float) * p.dens
        for p in parts:
            if p.twin is not None:
                q = p.twin
                same = len(p.lo.f[0]) == len(q.lo.f[0]) and p.lo.f[0] == q.lo.f[0]
                p.T = q.T if same else q.T[:, ::-1]
                p.U = q.U if same else q.U[:, ::-1]
                p.turned = not same
        self.pack()
        for p in parts:
            p.N = corner_normals(p.lo.v, p.T, p.soft)

    def pack(self):
        """Blender's packer lays the islands out; what comes back is 0 to 1."""
        V, F, UV = [], [], []
        n = 0
        for k, p in enumerate(self.base):
            V.append(p.lo.v)
            F.append(p.T + n)
            # islands of different parts and of different kinds of faces must not touch
            UV.append(p.U + (k * 20000.0, 0))
            n += len(p.lo.v)
        V, F, UV = np.vstack(V), np.vstack(F), np.vstack(UV)
        me = bpy.data.meshes.new("pack")
        me.from_pydata(V.tolist(), [], F.tolist())
        lay = me.uv_layers.new(name="uv")
        lay.data.foreach_set("uv", _recentre(F, UV).ravel())
        ob = bpy.data.objects.new("pack", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION", margin=0.0035, shape_method="AABB" if QUICK else "CONCAVE")
        bpy.ops.object.mode_set(mode="OBJECT")
        out = np.zeros(len(F) * 6)
        me.uv_layers[0].data.foreach_get("uv", out)
        bpy.data.objects.remove(ob)
        out = out.reshape(-1, 3, 2)
        a = 0
        for p in self.base:
            p.uv = out[a:a + len(p.T)]
            a += len(p.T)
        for p in self.parts:
            if p.twin is not None:
                p.uv = p.twin.uv[:, ::-1] if p.turned else p.twin.uv

    def mesh(self):
        V, T, N, UV, who = [], [], [], [], []
        n = 0
        for k, p in enumerate(self.parts):
            V.append(p.lo.v)
            T.append(p.T + n)
            N.append(p.N)
            UV.append(p.uv)
            who.append(np.full(len(p.lo.v), k))
            n += len(p.lo.v)
        return np.vstack(V), np.vstack(T), np.vstack(N), np.vstack(UV), np.concatenate(who)


def _recentre(F, UV):
    """Brings far-off islands near 0, keeping apart what is apart, for float precision."""
    ids = {}
    parent = list(range(len(F)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(F)):
        for k in range(3):
            key = (int(F[i][k]), round(float(UV[i][k][0]), 5), round(float(UV[i][k][1]), 5))
            j = ids.setdefault(key, i)
            parent[find(i)] = find(j)
    root = np.array([find(i) for i in range(len(F))])
    out = UV.copy()
    for m, r in enumerate(np.unique(root)):
        s = root == r
        lo = UV[s].reshape(-1, 2).min(0)
        out[s] = UV[s] - lo + ((m % 40) * 3.0, (m // 40) * 3.0)
    return out


def tangents(low):
    """Blender's (MikkTSpace) for the whole mesh: the same the file is written with."""
    V, T, N, UV, _ = low.mesh()
    me = bpy.data.meshes.new("tan")
    me.from_pydata(V.tolist(), [], T.tolist())
    me.uv_layers.new(name="uv").data.foreach_set("uv", UV.ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(T))
    me.normals_split_custom_set(N.reshape(-1, 3).tolist())
    me.calc_tangents(uvmap="uv")
    t = np.zeros(len(T) * 9)
    s = np.zeros(len(T) * 3)
    me.loops.foreach_get("tangent", t)
    me.loops.foreach_get("bitangent_sign", s)
    bpy.data.meshes.remove(me)
    a = 0
    for p in low.parts:
        p.tan = t.reshape(-1, 3, 3)[a:a + len(p.T)]
        p.sign = s.reshape(-1, 3)[a:a + len(p.T)]
        a += len(p.T)


def _scene(v, T):
    s = rtcs.EmbreeScene()
    TriangleMesh(s, v[T].astype(np.float32))
    return s


class Maps:
    """What is known of every texel, as flat arrays over the covered ones (self.at = their index in the picture)."""


def raster(low, size):
    pic = np.full(size * size, -1, np.int32)
    bary = np.zeros((size * size, 3), np.float32)
    tri_of, k = [], 0
    for m, p in enumerate(low.base):
        for i, uv in enumerate(p.uv):
            a, b, c = uv * size
            x0, y0 = np.maximum(np.floor(uv.min(0) * size - 1).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(uv.max(0) * size + 1).astype(int), size)
            gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) > 1e-9:
                w1 = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d
                w2 = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / d
                w0 = 1 - w1 - w2
                ok = np.minimum(np.minimum(w0, w1), w2) >= -1e-6
                at = (gy[ok].astype(int) * size + gx[ok].astype(int))
                pic[at] = k
                bary[at] = np.stack([w0[ok], w1[ok], w2[ok]], 1)
            tri_of.append((m, i))
            k += 1
    return pic, bary, np.array(tri_of)


def bake(low, size, ground=True, rays=96, reach=0.45):
    tangents(low)
    pic, bary, tri_of = raster(low, size)
    m = Maps()
    m.size = size
    m.at = np.flatnonzero(pic >= 0)
    m.w = bary[m.at]
    t = tri_of[pic[m.at]]
    m.part, n = t[:, 0], len(m.at)
    P0, N0, T0 = (np.zeros((n, 3), np.float32) for _ in range(3))
    m.P, m.N, m.q = (np.zeros((n, 3), np.float32) for _ in range(3))
    sign = np.zeros(n, np.float32)
    m.slot = np.zeros(n, np.int32)
    m.F = np.zeros((n, 3), np.float32)      # which way the grain runs, 0 where the shape does not say
    miss = 0
    for k, p in enumerate(low.base):
        s = np.flatnonzero(m.part == k)
        if not len(s):
            continue
        ti, w = t[s, 1], m.w[s][:, :, None]
        P0[s] = (p.lo.v[p.T[ti]] * w).sum(1)
        N0[s] = norm((p.N[ti] * w).sum(1))
        T0[s] = (p.tan[ti] * w).sum(1)
        sign[s] = p.sign[ti][:, 0]
        # against the high one
        HT, _, HS = tris(p.hi)
        HN = corner_normals(p.hi.v, HT, 180 if hasattr(p.hi, "T") else 38)
        sc = _scene(p.hi.v, HT)
        o = (P0[s] + N0[s] * p.reach).astype(np.float32)
        d = (-N0[s]).astype(np.float32)
        r = sc.run(o, d, dists=np.full(len(s), p.reach * 2.2, np.float32), query="INTERSECT", output=True)
        hit = r["primID"] >= 0
        i = np.where(hit, r["primID"], 0)
        hw = np.stack([1 - r["u"] - r["v"], r["u"], r["v"]], 1)[:, :, None]
        hn = norm((HN[i] * hw).sum(1))
        ok = hit & ((hn * N0[s]).sum(1) > -0.2)
        m.P[s] = np.where(ok[:, None], (p.hi.v[HT[i]] * hw).sum(1), P0[s])
        m.N[s] = np.where(ok[:, None], hn, N0[s])
        m.q[s] = np.where(ok[:, None], (p.hi.q[HT[i]] * hw).sum(1), 0)
        m.slot[s] = np.where(ok, HS[i], 0)
        if hasattr(p.hi, "flow"):
            m.F[s] = norm((p.hi.flow[HT[i]] * hw).sum(1))
        if (~ok).any():   # take what the nearest texel that hit has
            grid = np.zeros(size * size, bool)
            grid[m.at[s[ok]]] = True
            if ok.any():
                _, near = ndimage.distance_transform_edt(~grid.reshape(size, size), return_indices=True)
                back = np.full(size * size, -1)
                back[m.at[s]] = s
                src = back[(near[0] * size + near[1]).ravel()[m.at[s[~ok]]]]
                m.q[s[~ok]], m.slot[s[~ok]] = m.q[src], m.slot[src]
            miss += (~ok).sum()
    m.N0, m.T0, m.sign = N0, T0, sign
    print(f"  {n / size / size:.0%} of the texture used, {miss / n:.1%} of the rays missed")
    m.ao, m.sky = _shade(low, m, ground, rays, reach)
    return m


def _shade(low, m, ground, rays, reach):
    """Soft shadow and light from above, against every part as the unit stands. On every fourth texel, then spread."""
    V, F, n = [], [], 0
    for k, p in enumerate(low.parts):
        if p.alone or p.ghost:
            continue
        T, _, _ = tris(p.hi)
        V.append(p.hi.v)
        F.append(T + n)
        n += len(p.hi.v)
    if ground:
        V.append(np.array([(-20, -20, -0.004), (20, -20, -0.004), (20, 20, -0.004), (-20, 20, -0.004)], float))
        F.append(np.array([(0, 1, 2), (0, 2, 3)]) + n)
    y, x = m.at // m.size, m.at % m.size
    pick = np.flatnonzero((x + y) % 2 == 0)
    P, N = m.P[pick], m.N[pick]
    a = norm(np.cross(N, np.where(np.abs(N[:, 2:]) < 0.9, (0.0, 0, 1), (1.0, 0, 0))))
    b = np.cross(N, a)
    o = (P + N * 0.004).astype(np.float32)
    vf = np.vstack(V), np.vstack(F)
    ao, sky = np.zeros(len(pick), np.float32), np.zeros(len(pick), np.float32)
    odd = [k for k, p in enumerate(low.base) if p.alone or p.ghost]
    own = m.part[pick]
    groups = [(~np.isin(own, odd), vf)]
    for k in odd:
        p = low.base[k]
        T = tris(p.hi)[0]
        groups.append((own == k, (p.hi.v, T) if p.alone else (np.vstack([vf[0], p.hi.v]), np.vstack([vf[1], T + len(vf[0])]))))
    global _job
    for on, shape in groups:
        _job = (shape, o[on], N[on], a[on], b[on], rays, reach)      # the workers get it by being forked
        with mp.get_context("fork").Pool(4) as pool:
            got = pool.map(_rays, range(4), chunksize=1)
        ao[on], sky[on] = sum(g[0] for g in got), sum(g[1] for g in got)
    out = []
    grid = np.zeros(m.size * m.size, np.float32)
    have = np.zeros(m.size * m.size, np.float32)
    have[m.at[pick]] = 1
    h = ndimage.gaussian_filter(have.reshape(m.size, m.size), 1.6)
    for x in (ao / rays, sky / rays):
        grid[:] = 0
        grid[m.at[pick]] = x
        g = ndimage.gaussian_filter(grid.reshape(m.size, m.size), 1.6) / np.maximum(h, 1e-6)
        out.append(g.ravel()[m.at].astype(np.float32))
    return out


_job = None


def _rays(k):
    (v, f), o, N, a, b, rays, reach = _job
    some = range(k, rays, 4)
    sc = _scene(v, f)
    n = len(o)
    ao, sky = np.zeros(n, np.float32), np.zeros(n, np.float32)
    for k in some:
        z = math.sqrt(1 - (k + 0.5) / rays)
        r = math.sqrt(1 - z * z)
        t = k * 2.399963 + np.random.default_rng(k).random(n, np.float32) * 2 * math.pi
        d = (a * (r * np.cos(t))[:, None] + b * (r * np.sin(t))[:, None] + N * z).astype(np.float32)
        far = sc.run(o, d, dists=np.full(n, 6.0, np.float32), query="DISTANCE")
        ao += np.clip(far / reach, 0, 1) ** 0.6
        # light comes from above; what is hit throws a little back
        w = 0.12 + 0.88 * np.clip(d[:, 2] * 0.5 + 0.5, 0, 1) ** 2.2
        sky += w * np.where(far > 5.9, 1.0, 0.25)
    return ao, sky
