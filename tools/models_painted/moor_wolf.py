"""The Moor Wolf: what becomes of a Dire Wolf whom nobody feeds. All bone under grey hair, and where the others carry their owner's
colour he carries the moor."""
from beasts_brush import painted, strands as hair, tile
from brush import *


def form(old, hd):
    """The same clay, with a third less on it."""
    from beasts_kit import Clay
    tube, muscle = Clay.tube, Clay.muscle
    thin = lambda r, k: [(x * k, y * k) if np.ndim((x, y)) and True else x for x, y in (q if np.ndim(q) else (q, q) for q in r)]

    def lean(self, path, radii, *a, **k):
        x = np.asarray(path, float)[:, 0].mean()
        return tube(self, path, thin(radii, 0.86 if x > 0.05 else 0.78) if k.get("tag") == "trunk" and k.get("bone") in ("chest", "body") else radii, *a, **k)

    def dry(self, a, b, r, *w, **k):
        return muscle(self, a, b, r * 0.84 if str(k.get("tag")) in ("trunk", "limbF", "limbB") else r, *w, **k)
    Clay.tube, Clay.muscle = lean, dry
    try:
        return old(hd)
    finally:
        Clay.tube, Clay.muscle = tube, muscle


def coat(old, hd):
    g0 = old(hd)

    def g(P):
        a = g0(P)
        grey = a.mean(1, keepdims=True)
        a = (a * 0.25 + grey * np.array((1.0, 1.0, 0.95)) * 0.86 + 0.020).astype(np.float32)
        n = paint.noise(P, 0.085, 2, 21)
        return mix(a, tile("#404531", len(P)), step(0.56, 0.60, n + 0.5 * (P[:, 2] - 0.52)) * step(0.36, 0.30, P[:, 0]) * step(0.40, 0.46, P[:, 2]))
    return g


def embers(old):
    moss = lambda P: mix(mix(tile("#2f3425", len(P)), tile("#494e32", len(P)), step(0.42, 0.52, paint.noise(P, 0.10, 2, 5))), tile("#64663f", len(P)), step(0.60, 0.66, paint.noise(P, 0.05, 2, 6)))
    return hair(moss, tip=1.45, root=0.40)


def strands(old, col, tip=1.5, root=0.42, team=0.0, **k):
    c = rgb(col)
    return old(tuple(c * 0.3 + c.mean() * 0.72), tip=tip, root=root, **k)


def flames(old, rows, skin, name, **k):
    """Mangy: every third lock is gone, the rest are short."""
    if name == "mane":
        rows = [(p, d, l * (0.66 + 0.10 * (i % 3)), w * 0.82, o, b) for i, (p, d, l, w, o, b) in enumerate(rows) if i % 4 != 1]
    return old(rows, skin, name, **k)


def moor_wolf(textures=True):
    m = painted("wolf", form=form, coat=coat, strands=strands, embers=embers, war=lambda old, P: np.zeros(len(P)), brow=lambda old, P: np.zeros(len(P)), flames=flames, glare=lambda old, at, look, r, **k: old(at, look, r, **{**k, "core": "#f4ffd0", "rim": "#a8d84a"}))
    m.name = "moor_wolf"
    m.build(textures)
    return m
