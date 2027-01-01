"""What only the Beasts need to be painted: fur as locks of the brush on a smooth body, dark lines between muscles, hair in
strands. The body keeps its clean form; the locks are colour alone, so they cost no triangles."""
import numpy as np
from scipy.spatial import cKDTree

import paint
from brush import mix, norm, rgb, step


def tile(col, n):
    return np.tile(rgb(col) if isinstance(col, str) else np.asarray(col, np.float32), (n, 1)).astype(np.float32)


class Locks:
    """Locks of hair strewn over a Clay along its flow, each lying over the one behind it. length, width: f(P) or numbers."""

    def __init__(self, clay, count, length, width, where=None, seed=0, wild=0.22):
        from beasts_kit import _spread
        rnd = np.random.default_rng(seed)
        v, f = clay._march(clay.F, 2)
        a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
        t = rnd.choice(len(f), count * 8, p=a / a.sum())
        b = rnd.dirichlet((1, 1, 1), len(t))
        P = clay.onto((v[f[t]] * b[:, :, None]).sum(1))
        P = P[P[:, 1] > -0.04]
        val = lambda x, q: np.broadcast_to(x(q) if callable(x) else x, (len(q),)).astype(float)
        if where is not None:
            P = P[rnd.random(len(P)) < where(P, clay.normal(P))]
        P = self.at = _spread(P, count, rnd)
        n = len(P)
        N = self.N = clay.normal(P)
        d, s = clay.flow(P, N), None
        s = np.cross(N, d)
        w = rnd.normal(0, wild, n)[:, None]
        self.d = norm(d * np.cos(w) + s * np.sin(w))
        self.s = np.cross(N, self.d)
        self.L = val(length, P) * rnd.uniform(0.8, 1.25, n)
        self.W = val(width, P) * rnd.uniform(0.8, 1.2, n) * 0.5
        self.tone = rnd.random(n)
        self.tree = cKDTree(P + self.d * (self.L * 0.5)[:, None])

    def read(self, P, N, k=14):
        """Of each place: (along its lock 0 root to 1 tip, across -1 .. 1, the lock's own number, how deep under the edge of another 0 .. 1)."""
        n = len(P)
        u0, v0, t0, sh = np.zeros(n, np.float32), np.zeros(n, np.float32), np.full(n, 0.5, np.float32), np.zeros(n, np.float32)
        for a in range(0, n, 200000):
            s = slice(a, a + 200000)
            p = P[s]
            i = self.tree.query(p, k=min(k, len(self.at)), workers=-1)[1]
            q = p[:, None] - self.at[i]
            L, W = self.L[i], self.W[i]
            u = (q * self.d[i]).sum(2) / L
            v = (q * self.s[i]).sum(2) + 0.10 * W * np.sin(u * 7 + self.tone[i] * 40)
            wide = W * np.clip(0.55 + 1.6 * u, 0, 1) * np.clip(1 - np.clip((u - 0.45) / 0.55, 0, 1) ** 1.6, 0, 1)
            out = np.maximum(np.abs(v) - wide, np.maximum((u - 1) * L, -u * L))
            out = np.where((self.N[i] * N[s][:, None]).sum(2) < 0.2, 9.0, out)
            inside = out < 0
            best = np.where(inside, u, -1.0)
            j = best.argmax(1)
            r = np.arange(len(p))
            hit = best[r, j] > 0
            u0[s] = np.where(hit, u[r, j], 0.0)
            v0[s] = np.where(hit, v[r, j] / np.maximum(wide[r, j], 1e-4), 0.0)
            t0[s] = np.where(hit, self.tone[i[r, j]], 0.5)
            over = (out >= 0) & (u > u0[s][:, None] + 0.05) & (u < 1.25)
            sh[s] = np.where(over, np.clip(1 - out / (W * 0.55), 0, 1), 0).max(1)
        return u0, v0, t0, sh


def locked(skin, locks, where=None, root=0.66, tip=1.28, under=0.45, vary=0.18):
    """A skin with locks painted on it: dark at the root, a light point, a dark edge where one lies over another."""
    def s(c):
        d = skin(c)
        u, v, tone, sh = locks.read(c.P, c.N)
        k = root + (1 - root) * step(0.30, 0.52, u) + (tip - 1) * step(0.62, 0.86, u + 0.12 * (1 - np.abs(v)))
        k *= (1 + vary * (tone - 0.5) * 2) * (1 - under * step(0.05, 0.9, sh))
        m = np.ones(c.n, np.float32) if where is None else where(c.P, c.N)
        d["col"] = np.clip(d["col"] * (1 + (k - 1) * m)[:, None], 0, 1)
        d["edgy"] = d["edgy"] * (1 - 0.6 * m)
        return d
    return s


def furrows(clay, soft=0.012, tags=None):
    """f(P): 1 in the line where two muscles meet, 0 on them."""
    on = [l for l in clay.lumps if l[6] > 0 and (tags is None or l[7] in tags)]

    def f(P):
        D = np.sort(np.stack([clay._dist(P.astype(np.float32), l) for l in on], 1), 1)
        return step(soft, 0.0, D[:, 1] - D[:, 0]) * step(-0.03, 0.0, D[:, 0])
    return f


def strands(col, tip=1.5, root=0.42, team=0.0, vary=0.26, lines=3, seed=0):
    """Hair in big blades (brush.blades): dark at the root, strands that part toward the point, a light end to each.
    q = (the blade's number, across -1 .. 1, root 0 to tip 1)."""
    def skin(c):
        a = col(c.P) if callable(col) else tile(col, c.n)
        a = mix(a, tile((0.40, 0.39, 0.41), c.n), np.full(c.n, team, np.float32))
        t, x, no = c.q[:, 2], c.q[:, 1], c.q[:, 0]
        ph = no * 6.28
        y = x + 0.16 * np.sin(t * 4 + ph)
        g = np.abs(((y * lines * 0.5 + no * 3.1) % 1.0) - 0.5) * 2              # 1 on a parting, 0 in a strand's middle
        own = np.floor(y * lines * 0.5 + no * 3.1)
        lag = 0.10 * np.sin(own * 2.4 + ph)                                       # each strand's light begins elsewhere
        k = root + (1 - root) * step(0.14, 0.34, t + lag) + (tip - 1) * step(0.55, 0.78, t + lag - 0.12 * g)
        k *= 1 - 0.42 * step(0.72, 0.98, g) * step(0.05, 0.25, t)
        k *= 1 + vary * (no - 0.5) * 2
        d = paint.plain(c, np.clip(a * k[:, None], 0, 1), 0.9, 0.0, 0.0, edgy=0.25)
        d["team"][:] = team
        d["h"] = d["h"] - 0.003 * step(0.6, 1.0, g)
        return d
    return skin


def flames(rows, skin, name, thick=0.30, hook=0.10, lo=(4, 6), root=0.62, taper=1.15, side=0.6, seed=0):
    """Hair that ends in points: each row of brush.blades as a long lock that bends up at its end, and beside it a smaller one that
    parts from it (side: how long, 0 for none). rows: (root, way, length, width, where the flat side looks, bone)."""
    from beasts_kit import lock
    from shapes import both
    rnd = np.random.default_rng(seed)
    out = []
    for i, (p, d, l, w, o, bone) in enumerate(rows):
        p, d, o = np.array(p, float), norm(np.array(d, float)[None])[0], norm(np.array(o, float)[None])[0]
        s = np.cross(o, d)
        one = [(p, d, l, w, 1.0)]
        if side:
            a = (1 if i % 2 else -1) * rnd.uniform(0.34, 0.50)
            one.append((p + s * w * 0.30 * np.sign(a) + o * 0.006, norm((d + s * a)[None])[0], l * side * rnd.uniform(0.85, 1.15), w * 0.62, 1.0))
        for j, (r, e, L, W, _) in enumerate(one):
            bend = o * hook * L
            path = [r - e * 0.04 - o * 0.025, r + e * L * 0.35 + o * 0.030, r + e * L * 0.70 + o * 0.030 + bend * 0.15, r + e * L + bend]
            q = lock(path, W, o, thick, skin, lo, strands=2, seed=seed + i * 2 + j, root=root, taper=taper).on(bone).set(name=name)
            out += [q] if p[1] == 0 and j == 0 else both(q)
    return out


def glare(at, look, r, core="#fff3a0", rim="#ff9d12", lid="#120d12", up=(0, 0, 1), wide=0.95, high=0.55, slit=0.16):
    """A beast's eye: a slanted almond that burns, black lids painted round it, the upper one cut off flat in anger."""
    at, look = np.asarray(at, float), norm(np.asarray(look, float)[None])[0]
    s = norm(np.cross(np.asarray(up, float), look)[None])[0]
    w = np.cross(look, s)

    def skin(c):
        q = c.P - at
        x, y = (q @ s) / r, (q @ w) / r
        top, low = high * 0.72 * np.clip(1 - np.abs(x / wide) ** 2.6, 0, 1), high * np.clip(1 - (x / wide) ** 2, 0, 1)
        open_ = step(0.0, 0.10, np.minimum(top - y, y + low)) * step(wide, wide - 0.1, np.abs(x))
        a = mix(tile(core, c.n), tile(rim, c.n), step(0.10, 0.62, np.hypot(x * 0.8, y + 0.10)))
        pupil = step(1.0, 0.72, np.hypot(x / slit, y / 0.62))
        glint = step(0.17, 0.10, np.hypot(x + 0.26, y - 0.14))
        a = mix(mix(a, tile("#170a06", c.n), pupil), np.ones((c.n, 3), np.float32), glint)
        a = mix(tile(lid, c.n), a, open_)
        k = paint.plain(c, a, 0.5, 0.0, 0.0, edgy=0.0)
        k["emit"] = (open_ * np.maximum(1 - pupil, glint)).astype(np.float32)
        return k
    return skin


def painted(name, **over):
    """Another unit of this folder with all its parts and clips, not yet baked. over: what of its script is done otherwise,
    by name; a function gets the old one as its first word."""
    import functools

    import model
    from brush import find
    f = find(name)
    g = f.__globals__
    for k, v in over.items():
        g[k] = functools.partial(v, g[k]) if callable(v) else v
    got = []
    build = model.Model.build
    model.Model.build = lambda self, *a, **k: got.append(self)
    try:
        f(True)
    finally:
        model.Model.build = build
    return got[0]


def heath(P, N, tall=0.0, bare=0.45, seed=0):
    """(colour, how much) of what grows on an old beast of the moor: moss where rain lies, heather in flower on its crowns."""
    n = paint.noise(P, 0.16, 2, 71 + seed)
    f = paint.noise(P, 0.045, 2, 73 + seed)
    k = step(bare, bare + 0.05, n * 0.55 + 0.45 * np.clip(N[:, 2], 0, 1) + tall)
    a = mix(tile("#2f3425", len(P)), tile("#4b5032", len(P)), step(0.45, 0.55, f))
    a = mix(a, tile("#6d6d48", len(P)), step(0.66, 0.72, f))
    return a, k
