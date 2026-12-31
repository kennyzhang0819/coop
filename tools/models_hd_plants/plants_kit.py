"""What the Plants need beside the kit: wood that flows from limb to limb (`grown`), leaves, petals and thorns, and
their skins. Same rules as shapes.py: `lo` for the game, `hi` to bake from."""
import hashlib
import math
import os
import tempfile

import bpy
import numpy as np
from mathutils import Vector
from scipy import ndimage
from skimage.measure import marching_cubes

from paint import _vol, light, mix, noise, plain, rgb, step
from shapes import Geo, Part, TAU, ball, limb, loft, norm, sheet, smooth, spline

V = lambda *a: np.array(a, float)


# Wood

class Limb:
    """A root, trunk or arm: a path with a radius a point. bark: how deep its ridges are, in cells."""

    def __init__(self, path, radii, bark=0.012, twist=2.0, grain=0.055, flat=None, n=14):
        self.path, self.bark, self.twist, self.grain = np.asarray(path, float), bark, twist, grain
        t = np.linspace(0, 1, n)
        self.p, self.r = spline(self.path, t), np.maximum(spline(np.asarray(radii, float), t)[:, 0], 0.002)
        self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))])
        self.flat = None if flat is None else (norm(np.asarray(flat[0], float)), flat[1])
        d = norm(self.p[-1] - self.p[0])
        self.a = norm(np.cross(d, V(0, 0, 1) if abs(d[2]) < 0.8 else V(1, 0, 0)))
        self.b = np.cross(d, self.a)
        self.seed = int(np.abs(np.round(self.path.ravel() * 1000)).sum()) % 97

    def look(self, x, full=False):
        """Distance, and with full where along and round."""
        best, st, off = np.full(len(x), 1e9), np.zeros(len(x)), np.zeros((len(x), 3))
        for i in range(len(self.p) - 1):
            a, d = self.p[i], self.p[i + 1] - self.p[i]
            t = np.clip((x - a) @ d / max(d @ d, 1e-12), 0, 1)
            o = x - a - t[:, None] * d
            q = o
            if self.flat is not None:       # squeezed along one direction
                ax, k = self.flat
                q = o + (o @ ax)[:, None] * ax * (1 / k - 1)
            dist = np.linalg.norm(q, axis=1) - (self.r[i] + (self.r[i + 1] - self.r[i]) * t)
            m = dist < best
            best = np.where(m, dist, best)
            if full:
                st = np.where(m, self.s[i] + (self.s[i + 1] - self.s[i]) * t, st)
                off = np.where(m[:, None], o, off)
        return (best, st, off) if full else best

    def ridges(self, st, off):
        """0 in a crack, 1 on a ridge: long strands that wind round."""
        a = np.arctan2(off @ self.b, off @ self.a) + self.twist * st
        r = float(self.r.mean())
        q = np.column_stack([np.cos(a) * r, np.sin(a) * r, st * 0.2]) / 0.07 + self.seed * 3.1
        n = ndimage.map_coordinates(_vol, q.T, order=1, mode="grid-wrap")
        many = max(4, round(TAU * r / self.grain))
        rope = np.abs(np.sin(many * a / 2 + 5.5 * n + self.seed))        # strands side by side
        fine = np.abs(np.sin(many * a * 1.5 + 7.0 * n))
        return np.clip(0.78 * rope ** 0.75 + 0.22 * fine ** 0.7 - 0.5 * np.clip(0.34 - n, 0, 1), 0, 1)


def _field(limbs, x, k, most=0.4):
    d = np.stack([l.look(x) for l in limbs])
    m = d.min(0)
    return m - k * np.log(np.exp(-np.minimum((d - m) / k, 40)).sum(0))


def _surface(limbs, h, k, cut):
    """Kept in the temporary folder, as it is most of the time a draft takes. A cut is known by its values."""
    probe = np.random.default_rng(3).random((400, 3)) * 2 - 0.5
    key = hashlib.md5(repr((h, k, 1)).encode())
    for l in limbs:
        for x in (l.p, l.r, *(() if l.flat is None else (l.flat[0], np.array([l.flat[1]])))):
            key.update(np.round(x, 6).tobytes())
    if cut is not None:
        key.update(np.round(cut(probe), 5).tobytes())
    path = os.path.join(tempfile.gettempdir(), "models_hd_grown", key.hexdigest() + ".npz")
    if os.path.exists(path):
        d = np.load(path)
        return d["v"], d["t"]
    v, t = _march(limbs, h, k, cut)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez(path, v=v, t=t)
    return v, t


def _march(limbs, h, k, cut):
    lo = np.min([(l.p - l.r[:, None]).min(0) for l in limbs], 0) - 0.05
    hi = np.max([(l.p + l.r[:, None]).max(0) for l in limbs], 0) + 0.05
    H = h * 4
    n = np.ceil((hi - lo) / H).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * H for i in range(3)], indexing="ij"), -1)
    f = lambda x: _field(limbs, x, k) if cut is None else np.maximum(_field(limbs, x, k), cut(x))
    c = f(g.reshape(-1, 3)).reshape(n).astype(np.float32)
    m = (n - 1) * 4 + 1
    ax = [np.arange(m[i]) / 4 for i in range(3)]
    fine = ndimage.map_coordinates(c, np.stack(np.meshgrid(*ax, indexing="ij")), order=1)
    at = np.flatnonzero(np.abs(fine).ravel() < H * 1.3)
    x = np.column_stack([a.ravel()[at] for a in np.unravel_index(np.arange(fine.size), fine.shape)]) * h + lo
    fine.ravel()[at] = f(x)
    v, t, _, _ = marching_cubes(fine, 0.0)
    return v * h + lo, t


def _thin(v, t, most):
    """Blender's decimation, then a cut into patches of texture."""
    me = bpy.data.meshes.new("t")
    me.from_pydata(v.tolist(), [], t.tolist())
    ob = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    mod = ob.modifiers.new("d", "DECIMATE")
    mod.ratio = min(1.0, most / len(t))
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    me = ob.data
    P = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3)
    F = [tuple(p.vertices) for p in me.polygons]
    U = np.zeros(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", U)
    U = U.reshape(-1, 3, 2)
    bpy.data.objects.remove(ob)
    A = P[np.array(F)]
    world = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1).sum()
    e, g = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    U = U * math.sqrt(world / max(np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]).sum(), 1e-9))
    return Geo(P, F, None, [[tuple(c) for c in u] for u in U])


def grown(limbs, tris=2000, blend=0.02, fine=0.008, skin=None, cut=None, extra=None):
    """Limbs melted into one body. Only the high one has bark. q = (ridge, how far along its limb, how young).
    cut(x) > 0 takes away, extra(x, ridge) lifts more."""
    v, t = _surface(limbs, 0.022, blend, cut)
    lo = _thin(v, t[:, ::-1] if _inside_out(v, t) else t, tris)
    v, t = _surface(limbs, fine, blend, cut)
    if _inside_out(v, t):
        t = t[:, ::-1]
    looks = [l.look(v, True) for l in limbs]
    d = np.stack([x[0] for x in looks])
    w = np.exp(-(d - d.min(0)) / (blend * 0.6))
    w /= w.sum(0)
    ridge = sum(w[i] * l.ridges(looks[i][1], looks[i][2]) for i, l in enumerate(limbs))
    # young wood between the old: there the furrows close
    young = np.clip((noise(v, 0.26, 2, 57) - 0.55) * 5, 0, 1) * 0.85
    ridge = ridge + (0.82 - ridge) * young
    deep = sum(w[i] * l.bark for i, l in enumerate(limbs))
    end = sum(w[i] * looks[i][1] / l.s[-1] for i, l in enumerate(limbs))
    n = np.zeros_like(v)
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    for i in range(3):
        np.add.at(n, t[:, i], fn)
    lift = deep * (ridge - 0.6)
    if extra is not None:
        lift = lift + extra(v, ridge)
    hi = Geo(v + norm(n) * lift[:, None], t, np.column_stack([ridge, end, young]))
    return Part(lo, hi, skin).set(soft=80, reach=0.04)


def _inside_out(v, t):
    c = v.mean(0)
    a, b, d = (v[t[:, i]] - c for i in range(3))
    return (a * np.cross(b, d)).sum() < 0


def follow(segs, soft=0.03):
    """Weights by the nearest bones: name -> (from, to[, radius])."""
    def bone(v):
        out = {}
        for n, s in segs.items():
            a, b = np.asarray(s[0], float), np.asarray(s[1], float)
            d = b - a
            t = np.clip((v - a) @ d / max(d @ d, 1e-9), 0, 1)
            out[n] = np.linalg.norm(v - a - t[:, None] * d, axis=1) - (s[2] if len(s) > 2 else 0)
        m = np.min(list(out.values()), 0)
        out = {n: np.exp(-(x - m) / soft) for n, x in out.items()}
        out = {n: np.where(w < 0.06, 0, w) for n, w in out.items()}
        t = sum(out.values())
        return {n: w / t for n, w in out.items()}
    return bone


def chain(names, points, soft=0.35):
    """Weights along a leaf or vine that has several bones: points are the bones' places and the end."""
    p = np.asarray(points, float)

    def bone(v):
        at = np.full(len(v), 0.0)
        best = np.full(len(v), 1e9)
        for i in range(len(p) - 1):
            d = p[i + 1] - p[i]
            t = np.clip((v - p[i]) @ d / (d @ d), 0, 1)
            e = np.linalg.norm(v - p[i] - t[:, None] * d, axis=1)
            at, best = np.where(e < best, i + t, at), np.minimum(e, best)
        out = {}
        for i, n in enumerate(names):      # full in the middle of its stretch, shared round the joints
            a = 1.0 if i == 0 else smooth((at - i) / (2 * soft) + 0.5)
            b = 0.0 if i == len(names) - 1 else smooth((at - i - 1) / (2 * soft) + 0.5)
            out[n] = np.asarray(a - b) * np.ones(len(v))
        return out
    return bone


# Leaves

PROFILES = {
    "leaf": [0.10, 0.62, 0.95, 1.0, 0.86, 0.60, 0.30, 0.0],
    "broad": [0.30, 0.92, 1.0, 0.94, 0.80, 0.58, 0.30, 0.0],
    "petal": [0.22, 0.55, 0.82, 0.98, 1.0, 0.86, 0.52, 0.0],
    "blade": [0.35, 0.62, 0.85, 1.0, 0.98, 0.82, 0.50, 0.0],
    "long": [0.45, 0.85, 1.0, 0.96, 0.84, 0.66, 0.38, 0.0]}


def leaf(path, wide, out, cup=0.6, keel=0.0, profile="leaf", thick=0.012, wave=0.0, lo=(5, 7), skin=None, puff=0.004, veins=7, phase=0.0, tooth=0.0, hi=(64, 88), torn=None):
    """A leaf, petal or husk along a path, facing `out` (one direction, or one a point). wide is half its width.
    cup bends the sides back (degrees in radians at the edge), negative makes a bowl.
    torn: (side, where along) of a tear; put it on a row of the low mesh."""
    path = np.asarray(path, float)
    outs = np.asarray(out, float)
    if outs.ndim == 1:
        outs = np.tile(outs, (len(path), 1))
    prof = np.asarray(PROFILES[profile] if isinstance(profile, str) else profile, float)
    long = np.linalg.norm(np.diff(spline(path, np.linspace(0, 1, 60)), axis=0), axis=1).sum()

    def half(t):
        w = np.maximum(spline(prof, t)[..., 0], 0) * wide
        if tooth:
            w = w * (1 + tooth * ((t * (lo[1] - 1) / 2) % 1.0 < 0.5 - 1e-6) * (t < 0.95))
        return w

    def fn(u, v):
        s = 2 * u - 1
        p = spline(path, v)
        e = 1e-3
        d = norm(spline(path, np.minimum(v + e, 1)) - spline(path, np.maximum(v - e, 0)))
        o = spline(outs, v)
        o = norm(o - d * (o * d).sum(-1, keepdims=True))
        side = np.cross(d, o)
        W = half(v)
        if torn:
            W = W * (1 - 0.62 * np.exp(-((v - torn[1]) / 0.075) ** 2) * smooth((s * torn[0] - 0.05) / 0.4))
        c = cup if abs(cup) > 1e-3 else 1e-3
        x = np.sin(c * np.abs(s)) / c * W * np.sign(s)
        z = -(1 - np.cos(c * s)) / c * W - keel * np.abs(s) * W + wave * W * np.sin(v * TAU * 1.5 + phase + (s > 0) * 1.3) * s * s
        return p + side * x[..., None] + o * z[..., None]

    def bump(u, v):     # the flesh between the veins stands up
        s = np.abs(2 * u - 1)
        vein = np.abs(((v * veins - s * 1.1) % 1.0) - 0.5) * 2
        near = np.minimum(np.clip((1 - vein) * 2.4, 0, 1), np.clip(s * 7, 0, 1)) * np.clip((1 - s) * 6, 0, 1)
        return puff * (near ** 0.7 - 0.5)
    p = sheet(fn, lo, hi, thick, skin, bump if puff else None)
    info = dict(half=half, long=long, veins=veins, torn=torn)
    p.skins = [None if skin is None else (lambda c, f=skin: f(c, info))]
    return p.set(reach=0.025 + thick)


def _where(c, info):
    t = np.clip(c.q[:, 1] / info["long"], 0, 1)
    w = np.maximum(info["half"](t), 0.004)
    s = np.clip(np.abs(c.q[:, 0]) / w, 0, 1.1)
    return t, s, w


def painted(c, d, glow, col):
    """Lets a part shine through by itself and keep its shade: finish() leaves what shines alone."""
    lit = 0.45 + 0.6 * np.clip(c.sky / max(np.percentile(c.sky, 97), 1e-6), 0, 1)
    d["col"] = np.where((glow > 0.02)[:, None], col * lit[:, None], d["col"])
    d["emit"] = glow
    return d


GREEN, GREEN_DARK, GREEN_PALE = "#2f7a45", "#143d33", "#8cc152"


def leafy(base=GREEN, dark=GREEN_DARK, pale=GREEN_PALE, team=0.0, rough=0.42, tip=None, rim=0.5, through=0.0):
    """team: the owner's colour on it (0 to 1). tip: another colour toward the end."""
    def skin(c, info):
        t, s, w = _where(c, info)
        x = s * w
        n = c.noise(0.12, 3, 61)
        mid = 1 - step(0.10, 0.26, x / np.maximum(0.022 + 0.05 * w, 1e-3) / 2.2 + 0.0)
        mid = 1 - step(0.0045 + 0.006 * (1 - t), 0.0085 + 0.009 * (1 - t), x)
        v = np.abs(((t * info["veins"] - s * 1.1) % 1.0) - 0.5) * 2
        side = step(0.86, 0.97, v) * step(1.0, 0.7, s)
        col = mix(np.tile(rgb(dark), (c.n, 1)), np.tile(rgb(base), (c.n, 1)), step(0.0, 0.75, s * 0.75 + 0.35 * t + 0.35 * (n - 0.5)))
        col = mix(col, np.tile(rgb(pale), (c.n, 1)), 0.42 * step(0.45, 1.0, t) * step(0.2, 0.9, s) + 0.2 * step(0.6, 0.0, v) * step(0.9, 0.4, s))
        if tip is not None:
            col = mix(col, np.tile(rgb(tip), (c.n, 1)), step(0.45, 1.0, t + 0.25 * (s - 0.5) + 0.2 * (n - 0.5)))
        k = np.zeros(c.n, np.float32)
        if team:
            grey = 0.20 + 0.54 * step(0.0, 0.85, s * 0.30 + 0.80 * t) + 0.14 * (n - 0.5)
            col = mix(col, np.repeat(grey[:, None], 3, 1), np.full(c.n, team))
            k = np.full(c.n, team, np.float32) * (1 - 0.75 * mid)
        if info["torn"]:      # dry round the tear
            e, at = info["torn"]
            x_ = np.sign(c.q[:, 0]) * e * s
            dry = np.exp(-((t - at) / 0.10) ** 2) * step(0.0, 0.35, x_ + 0.25 * (n - 0.5))
            col = mix(col, np.tile(rgb("#6e4a24"), (c.n, 1)), dry * 0.85)
            k = k * (1 - dry)
        lines = np.clip(mid + 0.55 * side, 0, 1)
        col = mix(col, np.tile(rgb(pale) * (1.0 if not team else 1.05), (c.n, 1)), lines * (0.55 if not team else 0.45) * (0.45 + 0.55 * mid))
        edge = step(w - 0.008, w - 0.003, x)
        col = mix(col, np.tile(rgb(pale) if not team else np.array((0.86, 0.82, 0.62), np.float32), (c.n, 1)), edge * rim)
        k *= 1 - 0.8 * edge * rim
        behind = c.q[:, 2] < -0.5
        col = np.where(behind[:, None], col * 0.62, col)
        d = plain(c, col, rough + 0.2 * (n - 0.5), 0.0, 0.0, edge=np.clip(col * 1.25 + 0.05, 0, 1), edgy=0.45, dirt=0.35, team=k)
        d["h"] = 0.0035 * mid + 0.0014 * side
        if through:
            d = painted(c, d, through * (0.25 + 0.75 * step(0.3, 1.0, s)) * (1 - lines) * ~behind, col)
        return d
    return skin


# Skins of wood

BARK, BARK_DARK, BARK_PALE, IVORY, AMBER = "#5d3a25", "#22130f", "#a87a4a", "#e9dcb8", "#ffb52e"


def bark(col=BARK, dark=BARK_DARK, pale=BARK_PALE, moss=0.0, sap=0.0, ends=0.0, rough=0.78, lichen=0.8):
    """For `grown`: cracks dark, ridges pale. sap: light in the deepest cracks; ends: from where on it is claw."""
    def skin(c):
        r, e = c.q[:, 0], c.q[:, 1]
        n, f = c.noise(0.2, 3, 71), c.noise(0.014, 2, 72, (1, 1, 5))
        a = mix(np.tile(rgb(dark), (c.n, 1)), np.tile(rgb(col), (c.n, 1)), step(0.1, 0.6, r))
        a = mix(a, np.tile(rgb(pale), (c.n, 1)), step(0.62, 1.05, r + 0.25 * (n - 0.5)) * 0.62)
        a = a * (0.80 + 0.28 * n + 0.22 * (f - 0.5))[:, None]
        y = c.q[:, 2] * step(0.2, 0.5, r)
        a = mix(a, mix(np.tile(rgb(col), (c.n, 1)), np.tile(rgb(pale), (c.n, 1)), 0.42) * (0.88 + 0.22 * n)[:, None], y * 0.75)
        if lichen:      # on the side the weather comes from, in crusts with a paler rim
            k = c.noise(0.055, 3, 75) * 0.62 + c.noise(0.20, 2, 76) * 0.38 + 0.16 * np.clip(c.N @ np.array((-0.45, 0.80, 0.40), np.float32), -1, 1)
            a = mix(a, np.tile(rgb("#8d9a78"), (c.n, 1)) * (0.75 + 0.5 * f)[:, None], step(0.63, 0.66, k) * 0.72 * lichen)
            a = mix(a, np.tile(rgb("#c3caa4"), (c.n, 1)), step(0.63, 0.645, k) * step(0.675, 0.66, k) * 0.6 * lichen)
        if moss:
            m = step(0.62, 0.85, c.N[:, 2] * 0.5 + 0.45 * n) * moss
            a = mix(a, np.tile(rgb("#5f7f35"), (c.n, 1)) * (0.7 + 0.6 * f)[:, None], m)
        if ends:
            a = mix(a, np.tile(rgb(IVORY), (c.n, 1)), step(ends, ends + 0.12, e))
        d = plain(c, a, rough, 0.0, 0.3, edge=np.clip(rgb(pale) * 1.12, 0, 1), edgy=0.4, dirt=0.7)
        d["h"] += 0.0012 * (f - 0.5)
        d["rough"] -= 0.22 * y
        if sap:
            g = step(0.16, 0.03, r) * step(0.52, 0.62, c.noise(0.22, 2, 73)) * sap
            d["emit"] = g
            d["col"] = mix(d["col"], np.tile(rgb(AMBER), (c.n, 1)), step(0.0, 0.3, g))
        return d
    return skin


def heartwood(col="#8a5a32", dark="#4a2b1a", trim="#c99b5e", line=0.016, team=0.0, sap=0.0, rough=0.36):
    """Polished wood for a leaf-shaped plate: grain along it, a pale bevelled rim, a cut line inside, maybe filled with light."""
    def skin(c, info):
        t, s, w = _where(c, info)
        x = s * w
        n = c.noise(0.16, 3, 81)
        g = noise(np.column_stack([c.q[:, 0] + 0.02 * np.sin(c.q[:, 1] * 14), c.q[:, 1] * 0.10, c.q[:, 2]]), 0.016, 3, 82)
        a = mix(np.tile(rgb(dark), (c.n, 1)), np.tile(rgb(col), (c.n, 1)), step(0.2, 0.7, g) * 0.7 + 0.3 * n)
        k = np.full(c.n, float(team), np.float32)
        if team:
            a = mix(a, np.repeat((0.46 + 0.26 * step(0.2, 0.7, g) + 0.14 * (n - 0.5))[:, None], 3, 1), k)
        rim = w - x
        edge = step(line, line - 0.004, rim)
        a = mix(a, np.tile(rgb(trim), (c.n, 1)) * (0.8 + 0.4 * g)[:, None], edge)
        k = k * (1 - edge)
        cut = 1 - step(0.002, 0.0055 + 0.004 * (sap > 0), np.abs(rim - line - 0.004 - 0.004 * (sap > 0)))
        mid = 1 - step(0.002, 0.006, x)
        d = plain(c, a, rough + 0.2 * (n - 0.5), 0.05, 0.5, edge="#e8c894", edgy=0.6, dirt=0.6, team=k)
        d["h"] = 0.004 * edge - 0.005 * cut + 0.0010 * (g - 0.5)
        behind = c.q[:, 2] < -0.5
        d["col"] = np.where(behind[:, None], d["col"] * 0.45, d["col"])
        if sap:
            q = np.maximum(cut * step(0.05, 0.25, t) * step(0.97, 0.8, t), 0) * ~behind
            d["emit"] = q * sap
            d["col"] = mix(d["col"], np.tile(rgb(AMBER), (c.n, 1)), step(0.1, 0.6, q))
        return d
    return skin


def thorny(col=IVORY, dark="#7c5a3c", base=0.35, rings=0.0):
    """Horn-pale thorns, dark where they come out of the wood. For `limb`: q.x is along."""
    def skin(c):
        t = c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6)
        n = c.noise(0.05, 3, 91, (1, 1, 3))
        a = mix(np.tile(rgb(dark), (c.n, 1)), np.tile(rgb(col), (c.n, 1)), step(0.02, base + 0.1, t + 0.18 * (n - 0.5)))
        d = plain(c, a * (0.86 + 0.24 * n)[:, None], 0.42, 0.0, 0.0, edge="#fff6dc", edgy=0.4, dirt=0.4)
        if rings:
            d["h"] += 0.003 * np.sin(c.q[:, 0] / rings * TAU) * step(0.75, 0.2, t)
        return d
    return skin


def sappy(core="#ffe68a", rim="#f07c10", heat=1.0):
    """Light in sap: white where one looks straight in, amber at the rim."""
    return light(core, rim, heat, lambda c: step(0.55, 1.05, c.noise(0.05, 2, 95) * 0.35 + 0.75 * np.clip(c.sky / max(np.percentile(c.sky, 95), 1e-6), 0, 1)))


def thorn(path, r, skin=None, lo=(6, 4), base=0.35, rings=0.0, power=2.0):
    n = len(path)
    rad = [r * (1 - (i / (n - 1)) ** 1.4) + 0.0015 for i in range(n)]
    rad[-1] = 0.0
    return limb(path, rad, lo, (28, 48), skin or thorny(base=base, rings=rings), power).set(soft=75)


def vine(path, r0, r1, skin=None, lo=(6, 8)):
    n = len(path)
    return limb(path, [r0 + (r1 - r0) * i / (n - 1) for i in range(n)], lo, (28, 90), skin or stem(), up=(1, 0.13, 0)).set(soft=80)


def stem(col="#5f8f3a", pale="#a9cc62", dark="#2c4a26", knots=0.0):
    def skin(c):
        n = c.noise(0.08, 3, 97)
        g = np.sin(c.q[:, 2] * TAU * 6 + 3 * n)
        a = mix(np.tile(rgb(col), (c.n, 1)), np.tile(rgb(pale), (c.n, 1)), step(0.2, 1.0, g) * 0.22)
        a = mix(a, np.tile(rgb(dark), (c.n, 1)), step(0.1, 0.9, -g) * 0.28)
        d = plain(c, a * (0.8 + 0.4 * n)[:, None], 0.5, 0.0, 0.0, edge=pale, edgy=0.4, dirt=0.5)
        d["h"] = 0.002 * g
        if knots:
            k = np.exp(-((((c.q[:, 0] / knots) % 1.0) - 0.5) / 0.07) ** 2)
            d["h"] += 0.004 * k
            d["col"] = mix(d["col"], np.tile(rgb(pale), (c.n, 1)), k * 0.6)
            d["col"] *= (1 - 0.45 * np.exp(-((((c.q[:, 0] / knots) % 1.0) - 0.66) / 0.05) ** 2))[:, None]
        return d
    return skin


def seed(axis, wide, deep, front=(1, 0, 0), slit=(0.0, 0.0), lip=0.012, heat=1.0, col="#7d4c28", dark="#3a1f13", trim="#c08a4a", lo=(16, 9), core="#fff3b0", glow="#ff8a10", belly=1.0):
    """A pod along an axis (chin to tip) whose front is cloven, with light in it. wide, deep: half its size at each point
    of the axis; slit: half its width in radians, and how deep it goes."""
    axis = np.asarray(axis, float)
    gap, down = slit
    f0 = np.asarray(front, float)

    def angle(u):       # columns gather at the slit, which lies at u = 0.5
        x = (u - 0.5) * 2
        k = 2.0 / (lo[0] / 2)
        a = np.abs(x)
        out = np.where(a < k / 2, a / (k / 2) * gap, np.where(a < k, gap + (a - k / 2) / (k / 2) * gap * 0.55, gap * 1.55 + (a - k) / (1 - k) * (math.pi - gap * 1.55)))
        return np.sign(x) * out, a / (k / 2)

    def fn(u, v):
        p = spline(axis, v)
        e = 1e-3
        d = norm(spline(axis, np.minimum(v + e, 1)) - spline(axis, np.maximum(v - e, 0)))
        s = norm(np.cross(d, f0))
        f = np.cross(s, d)
        a, k = angle(u)
        open_ = smooth((v - 0.06) / 0.16) * smooth((0.90 - v) / 0.25)
        inn = down * open_ * np.clip(2 - k, 0, 1) ** 0.7
        w, t = np.maximum(spline(np.asarray(wide, float), v)[..., 0], 0), np.maximum(spline(np.asarray(deep, float), v)[..., 0], 0)
        t = np.where(np.cos(a) > 0, t, t * belly)
        return p + s * (np.sin(a) * w)[..., None] + f * (np.cos(a) * np.maximum(t - inn, 0))[..., None]

    def bump(u, v):
        a, k = angle(u)
        open_ = smooth((v - 0.06) / 0.16) * smooth((0.90 - v) / 0.25)
        ribs = np.abs(np.sin(a * 3.5 + 0.4 * np.sin(v * 5)))
        return lip * open_ * np.exp(-((k - 2.6) / 0.55) ** 2) + 0.005 * (ribs ** 0.4 - 1) * np.clip(k - 3.5, 0, 1)

    def skin(c):
        u = c.q[:, 2]
        a, k = angle(u)
        v = np.clip(c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6), 0, 1)
        open_ = step(0.05, 0.2, v) * step(0.92, 0.70, v)
        n = c.noise(0.14, 3, 83)
        g = noise(np.column_stack([a * 0.13 + 0.01 * np.sin(v * 9), v * 0.05, np.zeros(c.n)]), 0.012, 3, 84)
        col_ = mix(np.tile(rgb(dark), (c.n, 1)), np.tile(rgb(col), (c.n, 1)), step(0.15, 0.7, g) * 0.65 + 0.35 * n)
        ribs = np.abs(np.sin(a * 3.5 + 0.4 * np.sin(v * 5)))
        col_ = mix(col_, np.tile(rgb(dark) * 0.6, (c.n, 1)), step(0.22, 0.05, ribs) * step(3.4, 4.2, k) * 0.8)
        rim = step(1.6, 2.0, k) * step(3.5, 3.1, k) * open_
        col_ = mix(col_, np.tile(rgb(trim), (c.n, 1)) * (0.85 + 0.3 * g)[:, None], rim)
        d = plain(c, col_, 0.34 + 0.2 * (n - 0.5), 0.05, 0.45, edge="#f3d9a4", edgy=0.6, dirt=0.4)
        lit = step(1.75, 1.35, k) * step(0.35, 0.6, open_) * heat
        inside = step(1.9, 1.6, k) * step(0.2, 0.5, open_)
        d["col"] = mix(d["col"], np.tile(rgb("#1a0d08"), (c.n, 1)), inside * (1 - np.clip(lit, 0, 1)))
        d["col"] = mix(d["col"], mix(np.tile(rgb(glow), (c.n, 1)), np.tile(rgb(core), (c.n, 1)), step(0.95, 0.15, k)), np.clip(lit, 0, 1))
        d["emit"] = lit
        return d
    return loft(fn, lo, (128, 90), skin, bump=bump).set(soft=70, reach=0.05)


def cushion(at, r, h, n=60, rim=13, leaf_=0.17, skin=None, skins=None, seed_=1, tilt=(0, 0, 1), lo=(14, 5), under="#0f2e27"):
    """A tier of foliage as gardeners cut it: a dome shingled with leaves (baked), and a ring of real ones for its outline."""
    rng = np.random.default_rng(seed_)
    calm = dict(rim=0.12, rough=0.62)
    skins = skins or [leafy("#357d45", "#1a4a38", "#68a552", **calm), leafy("#419050", "#1f5540", "#74b25a", **calm), leafy("#2b6e42", "#143f33", "#5b9a50", **calm)]
    up = norm(np.asarray(tilt, float))
    X = norm(np.cross(up, V(0.1, 1, 0)))
    Y = np.cross(up, X)
    dome = lambda a, c: (X * math.cos(a) + Y * math.sin(a)) * r * math.sin(c) + up * h * math.cos(c)

    def fn(u, v):
        c = v * math.pi
        z = np.where(c < math.pi / 2, np.cos(c) * h, np.cos(c) * h * 0.35)
        lump = 1 + 0.07 * np.sin(3 * TAU * u + seed_) + 0.04 * np.sin(5 * TAU * u + 2 * seed_)
        return np.asarray(at, float) + X * (np.cos(TAU * u) * np.sin(c) * r * lump)[..., None] + Y * (np.sin(TAU * u) * np.sin(c) * r * lump)[..., None] + up * z[..., None]
    base = loft(fn, lo, (48, 32), lambda c: plain(c, under, 0.8, edgy=0.1)).set(soft=80, reach=0.09, name="cushion", dens=1.25)
    base.hi.v = np.asarray(at) + (base.hi.v - at) * 0.88
    base.lo.v = np.asarray(at) + (base.lo.v - at) * 1.03
    for k in range(n):
        c = math.acos(1 - (k + 0.5) / n * 1.04)
        a = k * 2.39996 + rng.normal() * 0.15
        w = leaf_ * rng.uniform(0.85, 1.15)
        p = [at + dome(a, max(c - w / r * 0.7, 0.0)) * 0.97, at + dome(a + 0.05, c) * 1.03, at + dome(a, min(c + w / r * 0.7, 1.9)) * 1.05]
        o = [norm((x - at) / (r, r, h)) for x in p]
        base.add(leaf(p, w * 0.48, o, cup=0.5, keel=0.15, thick=0.004, puff=0.002, veins=4, hi=(12, 14), skin=skins[k % len(skins)]), lo=False)
    out = [base]
    for k in range(rim):
        a = TAU * (k + rng.uniform(-0.2, 0.2)) / rim
        w = leaf_ * rng.uniform(1.0, 1.35)
        d = X * math.cos(a) + Y * math.sin(a)
        p = [at + d * r * 0.88 + up * h * 0.20, at + d * (r + w * 0.30) + up * h * 0.12, at + d * (r + w * 0.75) - up * w * 0.35]
        out.append(leaf(p, w * 0.36, [up + d * 0.2, up + d * 0.6, up * 0.7 + d], cup=0.6, keel=0.12, thick=0.007, puff=0.003, veins=4, lo=(3, 4), hi=(24, 32), skin=skins[k % len(skins)]).set(name="spray"))
    return out


def blossom(at, r, out_, petals=5, team=1.0, base="#e77fae", heart=True, turn=0.0, lo=(3, 4), open_=0.35):
    """An open flower. In the owner's colour unless team is 0."""
    o = norm(np.asarray(out_, float))
    X = norm(np.cross(o, V(0.13, 0.2, 1) if abs(o[2]) < 0.9 else V(1, 0.1, 0)))
    Y = np.cross(o, X)
    res = []
    for k in range(petals):
        a = TAU * k / petals + turn
        d = X * math.cos(a) + Y * math.sin(a)
        p = [at + d * r * 0.10, at + d * r * 0.55 + o * r * open_, at + d * r * 1.0 + o * r * open_ * 0.8]
        res.append(leaf(p, r * 0.42, [o, o - d * open_, o + d * 0.1], cup=0.45, keel=0.08, profile="petal", thick=0.006, puff=0.003, veins=5, lo=lo, hi=(28, 32),
                        skin=leafy(base, "#8a2f5a", "#ffd9e6" if not team else "#a89c88", team=team, rim=0.25)).set(name="petal"))
    if heart:
        res.append(ball(r * 0.2, 6, 20, sappy()).move(*(at + o * r * 0.12)))
    return res
