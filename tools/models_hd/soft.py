"""Bodies: clay. Round shapes run into one another (Soft), are sculpted on, and come out as a Part like any other, with the
weights at the joints blended. Then what grows on them: locks of fur, leaves, horns. See docs/art-units.md, "Something soft".
"""
import math

import bpy
import numpy as np
from scipy import ndimage
from skimage import measure

from shapes import TAU, Geo, Part, limb, norm, sheet, smooth, spline


class Clay(Geo):
    """A Geo of very many triangles, kept as arrays. flow: which way the hair, bark or muscle runs at each point."""

    def __init__(self, v, T, q, flow):
        self.v, self.T, self.q, self.flow = v, T, q, flow
        self.f, self.uv, self.slot = [], [], []

    def copy(self):
        return Clay(self.v.copy(), self.T.copy(), self.q.copy(), self.flow.copy())

    def flip(self):
        self.T = self.T[:, ::-1]

    def join(self, o, shift=0):
        raise TypeError("a soft part cannot take others in: add them to the model beside it")


class Soft:
    """round things that melt together. blend: how far apart they begin to (cells)."""

    def __init__(self, blend=0.05):
        self.blend, self.items = blend, []

    def tube(self, path, radii, bone="root", squash=1.0, blend=None, steps=3):
        """A limb, a tail, a trunk. bone: one name, or one a point of the path (then the joint bends softly there).
        squash < 1 flattens it sideways (y)."""
        P, R = np.asarray(path, float), np.asarray(radii, float)
        n = len(P)
        t = np.linspace(0, 1, (n - 1) * steps + 1)
        p, r = spline(P, t), np.maximum(spline(R, t)[:, 0], 0.002)
        names = [bone] * n if isinstance(bone, str) else list(bone)
        for i in range(len(p) - 1):
            k = min(int((i + 0.5) / steps + 0.5), n - 1)
            self.items.append(dict(a=p[i], b=p[i + 1], ra=r[i], rb=r[i + 1], bone=names[k], s=np.array((1, 1 / squash, 1)), k=self.blend if blend is None else blend, cut=False))
        return self

    def egg(self, at, radii, bone="root", turn=(0, 0, 0), blend=None, cut=False, flow=(-1, 0, 0)):
        """A muscle, a skull, a belly; cut=True takes it away instead: an eye socket, a mouth. turn in degrees about x, y, z."""
        from mathutils import Euler
        m = np.array(Euler([math.radians(a) for a in turn]).to_matrix())
        self.items.append(dict(at=np.asarray(at, float), r=np.asarray(radii, float), m=m, bone=bone, k=self.blend if blend is None else blend, cut=cut, flow=m @ np.asarray(flow, float)))
        return self

    def bell(self, rings, bone="root", at=(0, 0), wide=1.0, blend=None):
        """Turned about the upright: (height, radius) from the top down, wide > 1 stretches it sideways. For what cloth hangs on."""
        z, r = np.array(sorted(rings), float).T
        at = np.array(at, float)
        def d(p):
            R = np.interp(p[:, 2], z, r)
            slope = (np.interp(p[:, 2] + 0.01, z, r) - np.interp(p[:, 2] - 0.01, z, r)) / 0.02
            side = (np.hypot(p[:, 0] - at[0], (p[:, 1] - at[1]) / wide) - R) / np.sqrt(1 + slope ** 2)
            return np.maximum(side, np.maximum(p[:, 2] - z[-1], z[0] - p[:, 2]))
        big = np.array([r.max(), r.max() * wide])
        self.items.append(dict(fn=d, lo=np.array([*(at - big), z[0]]), hi=np.array([*(at + big), z[-1]]), bone=bone, k=self.blend if blend is None else blend, cut=False, flow=np.array((0, 0, -1.0))))
        return self

    def both(self, fn):
        """fn(self, side) once for each side, side 1 (left, .L) and -1."""
        fn(self, 1)
        fn(self, -1)
        return self

    def _one(self, it, p):
        if "fn" in it:
            return it["fn"](p)
        if "at" in it:
            q = (p - it["at"]) @ it["m"] / it["r"]
            l = np.linalg.norm(q, axis=1)
            g = np.linalg.norm(q / it["r"], axis=1)
            return np.where(l < 1e-4, -it["r"].min(), l * (l - 1) / np.maximum(g, 1e-6))
        s = it["s"]
        a, d = it["a"] * s, (it["b"] - it["a"]) * s
        q = p * s - a
        t = np.clip(q @ d / max(d @ d, 1e-9), 0, 1)
        return (np.linalg.norm(q - t[:, None] * d, axis=1) - (it["ra"] + (it["rb"] - it["ra"]) * t)) / s.max() ** 0.5

    def field(self, p):
        out = None
        for it in sorted(self.items, key=lambda i: i["cut"]):
            d, k = self._one(it, p), max(it["k"], 1e-4)
            if out is None:
                out = d
            elif it["cut"]:
                h = np.maximum(k - np.abs(-d - out), 0) / k
                out = np.maximum(out, -d) + h * h * k * 0.25
            else:
                h = np.maximum(k - np.abs(d - out), 0) / k
                out = np.minimum(out, d) - h * h * k * 0.25
        return out

    def _facts(self, p, soft):
        """Weights of the bones, the way the grain runs, and q, at points."""
        its = [i for i in self.items if not i["cut"]]
        D = np.stack([self._one(i, p) for i in its], 1)
        W = np.exp(-(D - D.min(1, keepdims=True)) / soft)
        W /= W.sum(1, keepdims=True)
        F = np.array([i["flow"] if "flow" in i else norm((i["b"] - i["a"])[None])[0] for i in its])
        flow = norm(W @ F + 1e-6)
        bones = {}
        for k, i in enumerate(its):
            bones[i["bone"]] = bones.get(i["bone"], 0) + W[:, k]
        near = D.argmin(1)
        return bones, flow, near

    def part(self, skin, tris=1200, cell=None, sculpt=None, soft=0.025, relax=1):
        """sculpt(p, n) -> how far each point is moved out (cells): see crease, swell, wrinkles below.
        tris: of the game's mesh. cell: grain of the clay; unset, the longest side / 150."""
        v, T = self._cut(self.field, cell)
        nrm = vertex_normals(v, T)
        if sculpt is not None:
            d = np.asarray(sculpt(v, nrm), float)
            v = v + nrm * d[:, None]
        bones, flow, near = self._facts(v, soft)
        nrm = vertex_normals(v, T)
        flow = norm(flow - nrm * (flow * nrm).sum(1, keepdims=True))
        part = Part(_thin(v, T, tris, relax), Clay(v, T, np.column_stack([v[:, 0], v[:, 2], near]), flow), skin)
        part.atlas, part.soft, part.reach = True, 180.0, max(0.03, (cell or 0) * 4)
        part.bone = lambda p: {b: w for b, w in self._facts(p, soft)[0].items()}
        return part

    def _cut(self, fn, cell=None):
        """The skin of a field, as points and triangles."""
        lo, hi = self._box()
        cell = cell or max(hi - lo) / 150
        n = np.ceil((hi - lo) / cell).astype(int) + 1
        axes = [lo[k] + np.arange(n[k]) * cell for k in range(3)]
        field = np.empty(tuple(n), np.float32)
        yz = np.stack(np.meshgrid(axes[1], axes[2], indexing="ij"), -1).reshape(-1, 2)
        for i in range(0, n[0], 8):    # in slices, for the memory's sake
            x = axes[0][i:i + 8]
            p = np.column_stack([np.repeat(x, len(yz)), np.tile(yz, (len(x), 1))])
            field[i:i + 8] = np.asarray(fn(p)).reshape(len(x), n[1], n[2])
        v, T, _, _ = measure.marching_cubes(field, 0.0, spacing=(cell,) * 3)
        v, T = v.astype(float) + lo, T.astype(np.int64)
        c = v[T] - v.mean(0)
        if np.einsum("ij,ij->i", c[:, 0], np.cross(c[:, 1], c[:, 2])).sum() < 0:
            T = T[:, ::-1]
        return v, T

    def snap(self, p, steps=9):
        """The nearest places on the skin, and which way is out there. (The Brute's; for stitches, straps, studs.)"""
        p = np.asarray(p, float).reshape(-1, 3).copy()
        d = np.vstack([np.eye(3), -np.eye(3)]) * 0.012
        out = lambda x: norm((lambda f: (f[:3] - f[3:]).T)(self.field((x[None] + d[:, None]).reshape(-1, 3)).reshape(6, -1)))
        for _ in range(steps):
            p -= out(p) * self.field(p)[:, None] * 0.8
        return p, out(p)

    def hit(self, at, way, far=1.5):
        """Where lines from outside, all going one way, first meet the skin; what misses keeps its nearest place."""
        p = np.asarray(at, float).reshape(-1, 3).copy()
        d = norm(np.asarray(way, float).reshape(1, 3))
        for _ in range(60):
            p += d * np.clip(self.field(p) * 0.7, 0, 0.1)[:, None]
            p = np.where((((p - at) @ d[0]) > far)[:, None], at, p)
        return self.snap(p, 4)

    def fit(self, part, out, up=(0, 0, 1), at=(0, 0, 0), rx=None, ry=None, lift=0.0, even=1.0):
        """Beats a flat plate onto this body. The plate keeps its outline and thickness, and takes the body's shape.
        out, up, at as in face(). rx, ry: about how far it goes round, so that its ends find the right side."""
        z = norm(np.asarray(out, float))
        y = np.asarray(up, float)
        y = norm(y - z * (y @ z))
        x = np.cross(y, z)
        lo, hi = part.hi.v.min(0) - 0.004, part.hi.v.max(0) + 0.004
        n = 13
        gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], n), np.linspace(lo[1], hi[1], n), indexing="ij")
        X, Y, Z = gx, gy, 0 * gx
        if rx:
            X, Z = rx * np.sin(gx / rx), rx * np.cos(gx / rx) - rx
        if ry:
            Y, Z = (ry + Z) * np.sin(gy / ry), (ry + Z) * np.cos(gy / ry) - ry
        s, _ = self.snap(np.asarray(at, float) + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y + Z.reshape(-1, 1) * z)
        s = ndimage.gaussian_filter(s.reshape(n, n, 3), (even, even, 0), mode="nearest") * 0.6 + s.reshape(n, n, 3) * 0.4
        m = norm(np.cross(np.gradient(s, axis=0), np.gradient(s, axis=1)))
        m = norm(ndimage.gaussian_filter(m, (even, even, 0), mode="nearest"))

        def onto(v):
            c = np.stack([(v[:, k] - lo[k]) / (hi[k] - lo[k]) * (n - 1) for k in (0, 1)])
            read = lambda g: np.stack([ndimage.map_coordinates(g[..., k], c, order=2, mode="nearest") for k in range(3)], 1)
            return read(s) + norm(read(m)) * (v[:, 2] + lift)[:, None]
        return part.warp(onto)

    def drape(self, skin, over, region, tris=900, cell=None, folds=None, soft=0.03, bone=None):
        """Cloth that lies on this body: its skin lifted by `over`, only where region(p) < 0 (a distance, roughly), with
        folds(p) -> how far it stands off more. The body need not be shown: a bell under the hem makes it hang free.
        q is the place itself, as it was cut. (The way the Brute's rag is made.)"""
        keep = lambda p: self.field(p) > -0.35 * over
        fine = lambda f: lambda p: np.maximum(self.field(p) - over - (0 if f is None else f(p)), region(p))

        def shell(fn):
            v, T = self._cut(fn, cell)
            T = T[keep(v[T].mean(1))]             # what lies on the body is never seen
            used, back = np.unique(T, return_inverse=True)
            return v[used], back.reshape(-1, 3)
        v, T = shell(fine(folds))
        bones, flow, near = self._facts(v, soft)
        nrm = vertex_normals(v, T)
        flow = norm(flow - nrm * (flow * nrm).sum(1, keepdims=True))
        part = Part(_thin(v, T, tris, 1), Clay(v, T, v.copy(), flow), skin)
        part.atlas, part.soft, part.reach = True, 180.0, 0.03
        part.bone = bone or (lambda p: {b: w for b, w in self._facts(p, soft)[0].items()})
        return part

    def _box(self):
        lo, hi = [], []
        for i in self.items:
            if i["cut"]:
                continue
            if "fn" in i:
                lo.append(i["lo"])
                hi.append(i["hi"])
            elif "at" in i:
                r = np.abs(i["m"]) @ i["r"]
                lo.append(i["at"] - r)
                hi.append(i["at"] + r)
            else:
                for p, r in ((i["a"], i["ra"]), (i["b"], i["rb"])):
                    lo.append(p - r)
                    hi.append(p + r)
        pad = 0.05 + self.blend * 0.4
        return np.min(lo, 0) - pad, np.max(hi, 0) + pad


def vertex_normals(v, T):
    c = v[T]
    n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
    out = np.stack([sum(np.bincount(T[:, k], n[:, a], len(v)) for k in range(3)) for a in range(3)], 1)
    return norm(out)


def _thin(v, T, tris, relax):
    """The game's mesh: the clay with few triangles left, even on both sides."""
    me = bpy.data.meshes.new("thin")
    me.from_pydata(v.tolist(), [], T.tolist())
    ob = bpy.data.objects.new("thin", me)
    bpy.context.scene.collection.objects.link(ob)
    if relax:
        s = ob.modifiers.new("s", "SMOOTH")
        s.factor, s.iterations = 0.5, relax * 2
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, tris / len(T))
    even = bool(abs(v[:, 1].max() + v[:, 1].min()) < 0.02)
    m.use_symmetry, m.symmetry_axis = even, "Y"
    got = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    g = Geo([x.co[:] for x in got.vertices], [tuple(f.vertices) for f in got.polygons])
    bpy.data.objects.remove(ob)
    return g


# Sculpting: each gives a height a point; add them up in sculpt(p, n).

def _path(p, path, steps=6):
    q = spline(np.asarray(path, float), np.linspace(0, 1, (len(path) - 1) * steps + 1))
    best, along = np.full(len(p), 1e9), np.zeros(len(p))
    for i, (a, b) in enumerate(zip(q, q[1:])):
        d = b - a
        t = np.clip((p - a) @ d / max(d @ d, 1e-12), 0, 1)
        e = np.linalg.norm(p - a - t[:, None] * d, axis=1)
        along = np.where(e < best, (i + t) / (len(q) - 1), along)
        best = np.minimum(best, e)
    return best, along


def both_sides(path):
    return [path, [(x, -y, z) for x, y, z in path]]


def crease(p, path, width=0.03, depth=0.012, lip=0.35):
    """A furrow along a path, with a soft lip on both sides: a mouth, the edge of a muscle, a brow. Ends run out."""
    d, t = _path(p, path)
    end = np.sin(math.pi * np.clip(t, 0.02, 0.98)) ** 0.5
    x = d / width
    return end * depth * (-np.exp(-x * x * 3) + lip * np.exp(-((x - 1.1) ** 2) * 5))


def ridge(p, path, width=0.03, height=0.015):
    """The other way round: a vein, a bone under the skin, a scar, a brow."""
    d, t = _path(p, path)
    return height * np.sin(math.pi * np.clip(t, 0.02, 0.98)) ** 0.5 * np.exp(-(d / width) ** 2 * 2)


def swell(p, at, radius, height):
    """A muscle, a knuckle, a boil; a hollow with height below 0."""
    d = np.linalg.norm((p - np.asarray(at, float)) / np.asarray(radius, float), axis=1)
    return height * smooth(1 - d)


def wrinkles(p, size=0.06, depth=0.006, along=(1, 1, 1), where=None, seed=0):
    """Folds of skin. along: stretched by so much each way ((1, 4, 1): they run across). where(p) -> 0 to 1."""
    from paint import noise
    w = np.abs(noise(p, size, 3, seed, along) - 0.5) * 2
    d = -depth * (1 - smooth(w * 3.2))
    return d if where is None else d * where(p)


def lumps(p, size=0.1, height=0.01, seed=0):
    from paint import noise
    return height * (noise(p, size, 3, seed) - 0.5) * 2


# What grows

def scatter(part, count, where=None, seed=1, apart=None):
    """Places on a soft part, evenly strewn: [(point, normal, flow, {bone: weight})]. where(p, n) -> bool array."""
    g = part.hi
    n = vertex_normals(g.v, g.T)
    ok = np.ones(len(g.v), bool) if where is None else np.asarray(where(g.v, n), bool)
    at = np.flatnonzero(ok)
    r = np.random.default_rng(seed)
    pick = [int(r.choice(at))]
    pool = r.choice(at, min(len(at), max(count * 25, 600)), replace=False)
    far = np.linalg.norm(g.v[pool] - g.v[pick[0]], axis=1)
    while len(pick) < count:             # the one farthest from all others, each time
        k = int(far.argmax())
        if apart and far[k] < apart:
            break
        pick.append(int(pool[k]))
        far = np.minimum(far, np.linalg.norm(g.v[pool] - g.v[pool[k]], axis=1))
    w = part.bone(g.v[pick])
    return [(g.v[i], n[i], g.flow[i], {b: float(x[j]) for b, x in w.items() if x[j] > 0.04}) for j, i in enumerate(pick)]


def seat(part, at, sink=0.0):
    """The place on a soft part's skin nearest to `at`, sunk in so far, and which way is out there: for eyes, ears, horns."""
    g = part.hi
    i = int(np.linalg.norm(g.v - np.asarray(at, float), axis=1).argmin())
    near = np.linalg.norm(g.v - g.v[i], axis=1) < 0.03
    n = norm(vertex_normals(g.v, g.T)[near].mean(0)[None])[0]
    return g.v[i] - n * sink, n


def lock(length=0.12, width=0.05, bend=30, skin=None, thick=0.35, lo=(4, 4)):
    """A tuft of fur, a feather, a flame, along +x, its tip bent down (-z). q = (along, round, round 0..1)."""
    a = math.radians(bend)
    t = np.linspace(0, 1, 5)
    path = [(length * (math.sin(a * x) / a if a else x), 0, -length * ((1 - math.cos(a * x)) / a if a else 0)) for x in t]
    w = width / 2 * np.array([0.55, 1.0, 0.92, 0.55, 0.02])
    # a groove or two between its strands
    return limb(path, [(x, x * thick) for x in w], lo, (32, 32), skin, bump=lambda u, v: 0.05 * width * np.sin(TAU * u * 5) * (1 - v), power=1.7).set(name="lock", ghost=True, soft=100.0)


def coat(part, spots, tuft, lift=22, size=None, turn=0.25, seed=2):
    """Lays copies of a tuft on the places scatter gave, along the grain. lift: degrees off the skin. size(p) -> scale."""
    r = np.random.default_rng(seed)
    out = []
    for i, (p, n, f, w) in enumerate(spots):
        side = np.cross(n, f)
        f = norm((f + side * r.uniform(-turn, turn))[None])[0]
        d = f * math.cos(math.radians(lift)) + n * math.sin(math.radians(lift))
        k = r.uniform(0.85, 1.15) * (1 if size is None else float(size(p)))
        q = tuft.copy()
        q.twin = None if i == 0 else out[0]
        q.scale(k).aim(d, n, p - n * 0.008)
        q.bone = lambda v, w=w: {b: np.full(len(v), x) for b, x in w.items()}
        out.append(q)
    return out


def leaf(length=0.3, width=0.14, bend=35, fold=0.3, curl=0.15, teeth=0, skin=None, lo=(5, 6), thick=0.008):
    """A leaf or petal along +x, its face up. fold: how far the halves rise, curl: the rim's wave, teeth along the rim.
    q = (across, down its length, 0 on the face and -1 below)."""
    a = math.radians(bend)

    def at(u, v):
        s = (u - 0.5) * 2
        w = width / 2 * np.sin(math.pi * np.clip(v * 0.985 + 0.01, 0, 1) ** 0.72) ** 0.85
        if teeth:
            w = w * (1 - 0.16 * ((v * teeth) % 1) * np.abs(s))
        x = length * (np.sin(a * v) / a if a else v)
        z = -length * ((1 - np.cos(a * v)) / a if a else 0 * v)
        z = z + w * fold * (np.abs(s) ** 1.4) + w * curl * np.sin(v * 13 + 2 * s) * np.abs(s) ** 2
        return np.stack([x, -s * w, z], -1)

    def ribs(u, v):
        s = np.abs(u - 0.5) * 2
        side = np.abs(((v - 0.32 * s) * 7) % 1 - 0.5) * 2
        return -0.03 * width * np.exp(-(s / 0.12) ** 2) + 0.014 * width * smooth(side * 1.5) * smooth(s * 4) * smooth((1 - v) * 5)
    return sheet(at, lo, (56, 72), thick, skin, bump=ribs).set(name="leaf", ghost=True, leaf=(length, width), soft=80.0)


def horn(path, radii, skin=None, rings=9, lo=(7, 7), twist=0.0):
    """A horn, claw, tooth, thorn: rings of growth that fade toward the tip."""
    return limb(path, radii, lo, (56, 120), skin, bump=lambda u, v: 0.06 * max(radii) * np.sin(TAU * (v ** 0.8 * rings + twist * u)) * (1 - v) ** 0.7).set(name="horn")


def claw(length=0.08, width=0.03, bend=60, skin=None, lo=(5, 3)):
    a = math.radians(bend)
    path = [(length * math.sin(a * t) / a, 0, -length * (1 - math.cos(a * t)) / a) for t in np.linspace(0, 1, 4)]
    return limb(path, [width / 2, width * 0.46, width * 0.28, 0.001], lo, (32, 32), skin).set(name="claw")
