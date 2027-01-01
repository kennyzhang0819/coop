"""The Moor Bull: the Rhino's wild grandfather. Nobody ever painted him; what colour he has grew on him. Horns as wide as a gate, one of
them broken on something that is not there any more."""
import math

from beasts_brush import flames, heath, painted, strands, tile
from beasts_flies import both
from brush import *


def coat(old, hd):
    """Stone, in three greys, and moss that has crept down from the slates."""
    def g(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        t = lambda c: tile(c, len(P))
        wob = 0.05 * np.sin(x * 7 + z * 4) + 0.03 * np.sin(x * 17 + y * 9)
        a = mix(t("#4a4a47"), t("#6a6962"), step(0.72, 0.95, z + wob) * step(0.20, 0.34, y))
        a = mix(a, t("#2c2d2c"), step(0.50, 0.28, z + wob))
        a = mix(a, t("#2c2d2c"), step(0.34, 0.20, y) * step(0.72, 0.60, z) * step(0.75, 0.6, x))
        face = step(0.84, 0.94, x)
        a = mix(a, t("#55544f"), face)
        a = mix(a, t("#8b887c"), face * np.maximum(step(0.94, 1.02, z + wob * 0.3) * step(0.05, 0.10, y), step(1.16, 1.28, x) * step(0.60, 0.66, z)))
        a = mix(a, t("#353532"), face * step(0.70, 0.60, z))
        n = paint.noise(P, 0.20, 2, 31)
        a = mix(a, t("#3f4430"), step(0.53, 0.57, n + 0.22 * (z - 0.95)) * (1 - face) * step(0.55, 0.65, z))
        a = mix(a, t("#8f9a86"), step(0.64, 0.66, paint.noise(P, 0.085, 2, 37)) * step(0.35, 0.45, z) * 0.7)      # lichen
        return mix(a, t("#151714"), step(0.13, 0.080, np.linalg.norm(np.column_stack([x, y, z]) - hd.EYE, axis=1)))
    return g


def slate(old, seed, paint_):
    bare = old(seed, False)

    def s(c):
        d = bare(c)
        grey = d["col"].mean(1, keepdims=True)
        d["col"] = d["col"] * 0.30 + grey * np.array((1.02, 1.02, 0.95)) * 0.90
        a, k = heath(c.P, c.N, 0.06 if paint_ else -0.10, 0.60, seed)
        k = k * (c.q[:, 2] > -0.3)
        d["col"] = mix(d["col"], a, k).astype(np.float32)
        d["h"] += 0.012 * k
        d["edgy"] = d["edgy"] * (1 - 0.7 * k)
        return d
    return s


def moor_bull(textures=True):
    import moor_bull_moves
    from beasts_kit import horn
    from shapes import limb
    m = painted("rhino", coat=coat, slate=slate,
                strands=lambda old, *a, **k: old(lambda P: mix(tile("#303526", len(P)), tile("#4a4e33", len(P)), step(0.9, 1.3, P[:, 2])), tip=1.5, root=0.42, lines=4),
                glare=lambda old, at, look, r, **k: old(at, look, r, **{**k, "core": "#f4ffd0", "rim": "#a8d84a"}),
                swell=lambda old, m, sizes: old(m, sizes))
    m.name = "moor_bull"
    # off with the two horns on the nose, and the spikes that were a young beast's
    def nose(p):
        v = p.lo.v
        return p.name == "horn" and (p.bone == "horn" or (p.bone == "head" and v[:, 2].max() > 1.25))

    def flag(p):
        x, y, z = p.lo.v.mean(0)
        return z > 1.48 and abs(y) < 0.15 and -1.0 < x < -0.10 and (p.bone == "slate2" or not isinstance(p.bone, str))
    m.parts = [p for p in m.parts if not nose(p) and not flag(p)]
    for p in m.parts:      # the club at his tail is a stone by now
        if not isinstance(p.bone, str) and len(p.lo.f) < 130 and p.lo.v[:, 0].max() < -1.1:
            p.skins = [lambda t: paint.plain(t, mix(tile("#5c5a52", t.n), heath(t.P, t.N, 0.1)[0], heath(t.P, t.N, 0.1)[1]), 0.9, 0.0, 0.0, edgy=0.6)]

    def ivory(t):
        s, w = t.q[:, 0], t.q[:, 1]
        a = mix(tile("#4b4640", t.n), tile("#8f8570", t.n), step(0.10, 0.22, s + 0.03 * np.sin(w * 20)))
        a = mix(a, tile("#c2b798", t.n), step(0.52, 0.62, s + 0.04 * np.sin(w * 16)))
        a = mix(a, tile("#ddd4ba", t.n), step(0.92, 1.0, s))
        for at in (0.20, 0.30, 0.41):
            a = a * (1 - 0.35 * step(0.016, 0.007, np.abs(s - at - 0.02 * np.sin(w * 12))))[:, None]
        g, k = heath(t.P, t.N, -0.22 * step(0.45, 0.70, s), 0.64, 5)
        a = mix(a, g, k)
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.7)

    def stump(t):
        d = ivory(t)
        torn = step(0.50, 0.53, t.q[:, 0] + 0.03 * np.sin(t.q[:, 1] * 30))
        d["col"] = mix(d["col"], tile("#7d6444", t.n), torn)
        return d
    left = [(0.86, 0.13, 1.16), (0.84, 0.42, 1.30), (0.98, 0.78, 1.34), (1.30, 0.98, 1.42), (1.58, 0.94, 1.72)]
    m.bones["horn"] = ((0.84, 0.42, 1.30), "head")
    m.add(horn(left, 0.150, ivory, (9, 10), (44, 110), rings=0.010, flat=1.05, blunt=2.0).on("horn").set(dens=1.05))
    right = [(x, -y, z) for x, y, z in left]
    from beasts_flies import spline
    cut = spline(np.array(right), np.linspace(0, 0.44, 4))
    jag = lambda u, v: 0.05 * np.sin(u * 2 * math.pi * 4) * np.clip((v - 0.80) * 5, 0, 1)
    m.add(limb(cut, [0.150, 0.146, 0.128, 0.098], (9, 7), (44, 70), stump, caps=(False, True), bump=jag).on("head").set(dens=1.05, soft=60))
    m.add(limb([(0.875, -0.36, 1.285), (0.90, 0, 1.235), (0.875, 0.36, 1.285)], [(0.115, 0.10), (0.150, 0.125), (0.115, 0.10)], (9, 6), (40, 60), ivory, up=(0, 0, 1)).on("head").set(dens=1.0))      # the boss they grow from

    # heather, in tufts on the slates and the crown
    def stems(t):
        k, no = t.q[:, 2], t.q[:, 0]
        a = mix(tile("#2e3324", t.n), tile("#53583a", t.n), step(0.15, 0.45, k))
        bloom = step(0.50, 0.58, k + 0.06 * np.sin(t.q[:, 1] * 14 + no * 9))
        a = mix(a, mix(tile("#7c5470", t.n), tile("#a87a98", t.n), step(0.72, 0.85, k)), bloom)
        a = a * (1 + 0.26 * (no - 0.5))[:, None]
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.1)
    rnd = np.random.default_rng(8)
    rows = []
    for x, y, z, b, n, l in ((0.42, 0.16, 1.49, "slate0", 7, 0.25), (0.05, -0.18, 1.46, "slate1", 8, 0.28), (-0.20, 0.12, 1.43, "slate1", 6, 0.22), (-0.42, -0.10, 1.36, "slate2", 7, 0.27), (-0.70, 0.10, 1.22, "slate3", 6, 0.22), (0.96, -0.02, 1.33, "head", 5, 0.17)):
        for i in range(n):
            a = i * 2.4 + rnd.uniform(-0.3, 0.3)
            r = 0.035 + 0.030 * math.sqrt(i)
            o = np.array((math.cos(a), math.sin(a), 0))
            rows.append((tuple(np.array((x, y, z - 0.05)) + o * r), tuple(o * 0.55 + (-0.10, 0, 1.0)), l * rnd.uniform(0.75, 1.15), 0.085, tuple(o + (0, 0, 0.2)), b))
    one = flames([(tuple(np.array(p) * (1, 1, 1)), d, l, w, o, b) for p, d, l, w, o, b in rows], stems, "heather", hook=0.20, lo=(3, 4), side=0, thick=0.5)
    keep = []      # flames mirrors what stands beside the middle; heather does not grow by mirrors
    for p in one:
        if not any(abs(p.lo.v[:, 1].mean() - q[0][1]) < 0.16 and abs(p.lo.v[:, 0].mean() - q[0][0]) < 0.25 for q in rows):
            continue
        keep.append(p)
    m.add(keep)
    m.zoom = 1.10
    moor_bull_moves.clips(m)
    m.build(textures)
    return m
