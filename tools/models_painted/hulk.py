"""The Dread Hulk, painted: a hill that walks. Turf and four big gravestones on his back in place of many small things, one spire of
growth, a grave slab for a pauldron, and the bell half as large again."""
from blight_brush import *


def skin(old, base="#586663"):
    """An older corpse than the Brute: the grey of slate, so that cloth, stone, turf and lamp stand out on him."""
    def f(c):
        d = old(c)
        g = d["col"].mean(1, keepdims=True)
        green = step(-0.05, 0.0, d["col"][:, 1] - np.maximum(d["col"][:, 0], d["col"][:, 2]))
        cold = np.tile(rgb(base), (c.n, 1)) * (g / rgb(base).mean())
        d["col"] = mix(d["col"], mix(d["col"], cold, np.full(c.n, 0.92, np.float32)), green)
        return d
    return f


def folded(old, left):
    """Night in the valleys of his cloth, a little light along the ridges; the same lines as `fold` and `f2` of the HD script."""
    def f(c):
        d = old(c)
        P = c.P
        if left:
            x = np.arctan2(P[:, 1] - 1.25, P[:, 0] + 0.05) * 5.5 + 3 * noise(P, 0.6, 1, 79)
        else:
            x = (np.arctan2(P[:, 1] + 0.95, P[:, 0] - 0.02) * 0.9 + 0.35 * P[:, 2]) * 8.5 + 3.4 * noise(P, 0.7, 1, 75) + 0.9 * P[:, 1]
        k = np.abs(np.sin(x))
        d["col"] = np.clip(d["col"] * (1 - 0.48 * step(0.34, 0.08, k) + 0.14 * step(0.80, 0.97, k))[:, None], 0, 1)
        return d
    return f


def yard(c):
    """The graveyard: turf over his back with a ragged edge, and what stands in it."""
    def region(P):
        x, y, z = P.T
        t = 0.07 * np.sin(np.arctan2(y, x + 0.5) * 9) + 0.16 * (noise(P, 0.3, 1, 81) - 0.5)
        return np.maximum.reduce([x - 0.10 + 0.35 * np.abs(y) + t, 2.28 + 0.10 * np.abs(y) - z + 1.2 * t, np.abs(y) - 0.98])
    lump = lambda P: 0.07 * (noise(P, 0.4, 1, 82) - 0.35)
    g = drape(c, 0.10, region, 900, 0.021, turf(), folds=lump, reach=0.06, soft=60, inner=0.05, q=lambda P: np.column_stack([region(P), P[:, 0], P[:, 1]]))
    g.bone = "chest"
    out = [g.set(name="turf", dens=0.8)]
    for at, w, h, kind, lean, turn in (((-0.16, 0.66), 0.31, 0.84, "round", (18, 12), 10), ((-0.18, -0.52), 0.32, 0.80, "peak", (22, -10), -10), 
                                       ((-0.74, -0.74), 0.36, 1.05, "cross", (8, -14), -14)):
        out.append(stand(headstone(w, h, kind, 0.16), c, at, lean, turn, -0.05).on("chest"))
    return out


def pauldron(c):
    """His left shoulder wears a slab, its cross toward the sky, held by an iron band."""
    w, h = 0.38, 0.80
    p = headstone(w, h, "round", 0.17, moss="#6f6d6b")
    band = box(2 * w + 0.10, 0.25, 0.10, 0.02, rust("#57535a", amount=0.0)).move(0, 0, 0.02)
    at, _ = c.hit(np.array((0.02, 1.18, 4.0)), (0, 0, -1))
    out = (0.14, 0.66, 0.74)
    done = []
    for q, name in ((p, "pauldron"), (band, "pauldron band")):
        q.move(0, 0, -h * 0.40).rot("x", -90)        # its face up (+z), its top to +y
        done.append(q.face(out, (0, -0.74, 0.66), at + V(0, 0.10, -0.06)).on("arm.L").set(name=name, dens=1.0))
    return done


def drips(c):
    """Green where the rain ran down from each ring of the bell."""
    from hulk import BELL, BIG
    a = np.arctan2(c.P[:, 1] - BELL[1], c.P[:, 0] - BELL[0])
    z = c.P[:, 2] / BIG
    long = 0.10 + 0.17 * np.abs(np.sin(a * 2.0 + 0.6)) + 0.05 * np.sin(a * 7)
    run = np.sin(a * 6.5 + 0.8 * np.sin(a * 3))
    return 0.85 * step(0.25, 0.45, run) * step(0.57, 0.55, z) * step(0.57 - long, 0.60 - long, z)


def hulk(textures=True):
    import hulk as hd
    m = take("hulk")
    c = hd.body()
    without(m, "thorn", "growth 2", "growth 3", "growth 5", "growth 6", "growth 7", "growth 8", "rib", "railing", "headstone", "roof 0", "roof 1", "roof 2", "nail")
    m.add(yard(c), pauldron(c))
    for p in m.parts:
        if p.name in ("flesh", "forearm L", "forearm R", "jaw", "head"):
            p.skins = [skin(s) for s in p.skins]
        if p.name in ("claw", "toe", "teeth", "tusk", "door rib", "head"):      # after slate
            p.skins = [fang() if p.name in ("claw", "toe", "tusk", "door rib") else pale(s) for s in p.skins]
        if p.name == "altar cloth":
            big_piece(p)
        if p.name in ("altar cloth", "sleeve"):
            p.skins = [folded(s, p.name == "sleeve") for s in p.skins]
        if p.name == "bell":
            k = hd.BIG
            p.skins = [bronze(((0.16 * k, 0.045), (0.60 * k, 0.035)), drips)]
    grow(m, {"growth 0": (1.35, 1.35, 1.08), "growth 1": (1.3, 1.3, 0.9), "growth 4": 1.3, "eye": 1.7, "teeth": (1.05, 1.05, 1.3), "tusk": 1.35, "claw": (1.7, 1.7, 1.35), "toe": 1.3, "lamp": 1.25})
    swell(m, {"head": 1.24, "jaw": (1.24, "head"), "hand.L": 1.24, "foot.L": 1.12, "foot.R": 1.12, "tip": (1.24, "head")})
    m.build(textures)
    return m
