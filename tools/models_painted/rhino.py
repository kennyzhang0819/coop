"""The Rhino, painted: a dark hill of folded hide under slates daubed with war paint in the owner's colour, a mane like a fire round
a small furious eye, and the horn, pale as the moon, the brightest thing on him."""
import math

from beasts_brush import flames, furrows, glare, strands, tile
from brush import *


def coat(hd):
    """Slate-brown hide, dark below and in every fold, ashen on brow and snout."""
    def g(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        t = lambda c: tile(c, len(P))
        wob = 0.05 * np.sin(x * 7 + z * 4) + 0.03 * np.sin(x * 17 + y * 9)
        a = t("#3f383c")
        a = mix(a, t("#544a4a"), step(0.72, 0.95, z + wob) * step(0.20, 0.34, y))
        a = mix(a, t("#241f25"), step(0.52, 0.30, z + wob))
        a = mix(a, t("#241f25"), step(0.34, 0.20, y) * step(0.72, 0.60, z) * step(0.75, 0.6, x))      # belly
        face = step(0.84, 0.94, x)
        a = mix(a, t("#4b4244"), face)
        a = mix(a, t("#786a63"), face * np.maximum(step(0.94, 1.02, z + wob * 0.3) * step(0.05, 0.10, y), step(1.16, 1.28, x) * step(0.60, 0.66, z)))
        a = mix(a, t("#332b30"), face * step(0.70, 0.60, z))
        return mix(a, t("#171015"), step(0.13, 0.080, np.linalg.norm(np.column_stack([x, y, z]) - hd.EYE, axis=1)))
    return g


def slate(seed, paint_):
    """A plate that grew year after year: three broad bands, a pale worn rim, and across the middle ones a broad daub of the owner's colour."""
    def s(c):
        q = c.q
        w = 0.5 * np.ptp(q[:, 0]) + 1e-6
        x, y = q[:, 0] / w, q[:, 1]
        n = c.noise(0.3, 2, 41 + seed)
        line = y + 0.05 * np.cos(x * 2.2) + 0.03 * np.sin(q[:, 0] * 13 + seed)
        a = mix(tile("#2c2629", c.n), tile("#4a4140", c.n), step(-0.16, -0.10, line))
        a = mix(a, tile("#625651", c.n), step(0.06, 0.11, line))
        a *= (0.88 + 0.24 * n)[:, None]
        a = mix(a, a * 0.55, step(-0.10, -0.24, y))      # under the one before it
        groove = np.maximum(step(0.014, 0.004, np.abs(line + 0.13)), step(0.014, 0.004, np.abs(line - 0.085)))
        a = a * (1 - 0.35 * groove)[:, None]
        team = np.zeros(c.n, np.float32)
        if paint_:      # laid on with two hands: it runs out in fingers to the rear
            f = 0.055 * np.abs(np.sin(q[:, 0] * 15 + seed * 2)) + 0.03 * np.sin(q[:, 0] * 41)
            team = step(0.03, 0.0, np.abs(y - 0.03) - 0.17 - f) * step(0.94, 0.84, np.abs(x))
            dry = step(0.60, 0.72, c.noise(0.12, 1, 77 + seed)) * step(0.08, 0.16, np.abs(y - 0.02))
            team = team * (1 - 0.85 * dry)
            a = mix(a, tile((0.47, 0.46, 0.48), c.n) * (0.86 + 0.28 * n)[:, None] * (1 - 0.25 * groove)[:, None], team)
        rim = step(0.040, 0.020, c.rim + 0.012 * np.sin(q[:, 0] * 23 + q[:, 1] * 31))
        a = mix(a, tile("#94826f", c.n), rim * 0.9)
        team = team * (1 - rim)
        a = np.where((q[:, 2] < -0.3)[:, None], rgb("#2a2228"), a)
        d = paint.plain(c, np.clip(a, 0, 1), 0.9, 0.0, 0.0, edgy=0.8)
        d["team"] = np.where(q[:, 2] < -0.3, 0, team).astype(np.float32)
        d["h"] -= 0.006 * groove
        return d
    return s


def ivory(long, foot="#4b3a36", body="#b3a58d", tip="#d8cfbd", bands=0):
    """Horn: dark and ringed at the root, one clean step to pale."""
    def s(c):
        t = c.q[:, 0] / long
        w = t + 0.03 * np.sin(c.q[:, 1] * 9 + 1)
        a = mix(tile(foot, c.n), tile(body, c.n), step(0.10, 0.24, w))
        a = mix(a, tile(tip, c.n), step(0.55, 0.72, w))
        if bands:
            k = np.zeros(c.n)
            for i in range(bands):
                at = 0.07 + 0.065 * i
                k = np.maximum(k, step(0.014, 0.006, np.abs(w - at)) * (1 - i / (bands + 1)))
            a = a * (1 - 0.55 * k)[:, None]
        return paint.plain(c, a, 0.8, 0.0, 0.0, edgy=0.7)
    return s


def collars(hd, clay):
    """Three rings of fire round the neck, the front one short, the last one lying on the first slate."""
    out = []
    for r, (x, ry, rz, z0, L, w, n, lift) in enumerate(((0.84, 0.30, 0.31, 0.93, 0.34, 0.15, 6, 0.95), (0.72, 0.39, 0.38, 0.95, 0.56, 0.22, 6, 0.60), (0.60, 0.45, 0.45, 0.98, 0.62, 0.24, 6, 0.10))):
        for k in range(n):
            if k < (0, 1, 2)[r]:      # there the head turns, and the first slate lies
                continue
            a = (k + 0.5 * (r == 1)) * 0.44
            on = clay.onto(np.array([[x, (ry + 0.1) * math.sin(a), z0 + (rz + 0.1) * math.cos(a)]]), 0.0, 5)[0]
            if abs(on[1]) < 0.02:
                on[1] = 0.0
            o = (0.35, math.sin(a), math.cos(a))
            d = (-0.85, math.sin(a) * 0.62, lift * math.cos(a) - 0.55 * max(0.0, a - 0.9) - 0.10)
            out.append((tuple(on), d, L * (1.0 if a < 1.6 else 0.9), w, o, "mane"))
    for x, y, L in ((0.86, 0.06, 0.30), (0.76, 0.16, 0.34), (0.70, 0.06, 0.36)):
        on = clay.onto(np.array([[x, y, 0.50]]), 0.0, 5)[0]
        out.append((tuple(on + (0, 0, 0.03)), (-0.35, 0.15, -1), L, 0.17, (0.7, 0.7, 0), "mane"))
    return out


def rhino(textures=True):
    import rhino as hd
    hd.EYE, hd.LOOK = hd.v3(1.090, 0.192, 0.890), hd.v3(0.55, 0.74, 0.42)
    col = hd.coat = coat(hd)
    clay = {}
    made = hd.body

    def body():
        clay["c"] = made()
        return clay["c"]
    hd.body = body
    hd.iris = lambda at, look, r, *a, **k: glare(at, look, r, core="#fff0a0", rim="#ff8a10", up=(0.55, -0.35, 1), high=0.85, wide=1.0)
    m = take("rhino")
    c = clay["c"]
    line = furrows(c, 0.030, ("trunk", "limbF", "limbB"))

    def hide_(t):
        q = hd.fold(t.P)
        a = col(t.P)
        a = mix(a, tile("#5e3a3a", t.n), step(0.58, 0.55, q[:, 2]) * step(0.95, 1.02, q[:, 0]) * 0.8)
        deep = step(-0.013, -0.027, hd.wrinkles(t.P, t.N))
        a = a * (1 - 0.45 * deep)[:, None] * (1 - 0.35 * line(t.P) * step(0.95, 0.85, q[:, 0]))[:, None]
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.55)
        for p, e, wd in (((0.30, 0.55, 0.84), (0.62, 0.50, 0.58), 0.016), ((0.40, 0.56, 0.84), (0.70, 0.47, 0.56), 0.012), ((-0.74, 0.42, 0.90), (-0.40, 0.55, 0.66), 0.018)):
            p, e = np.array(p), np.array(e)
            s = np.clip((q - p) @ (e - p) / ((e - p) @ (e - p)), 0, 1)
            r = np.linalg.norm(q - p - (e - p) * s[:, None], axis=1)
            d["col"] = mix(d["col"], tile("#857068", t.n), step(wd * 1.3, wd * 0.8, r) * (np.sin(math.pi * s) > 0.12))
        return d
    m.parts[0].skins = m.parts[1].skins = [hide_]
    without(m, "lock")
    for p in m.parts[2:]:
        b = p.bone if isinstance(p.bone, str) else ""
        if b.startswith(("slate", "side")) and p.outlines and p.outlines[0] is not None:
            p.skins = [slate(int(b[5] if b[:5] == "slate" else b[4]), b.startswith("slate"))]
            p.name = "slate"
        elif p.name == "horn":
            long = float(np.linalg.norm(np.ptp(p.lo.v, 0)))
            p.skins = [ivory(1.9, bands=6)] if b == "horn" else [ivory(long * 1.05)]
            if b.startswith("side"):
                p.name = "thorn"
    without(m, "thorn")
    for p in m.parts:
        if not isinstance(p.bone, str) and len(p.lo.f) < 130 and p.name != "slate" and p.lo.v[:, 0].max() < -1.1:
            p.skins = [ivory(1.0, body="#6d5d55", tip="#6d5d55")]
    m.add(flames(collars(hd, c), strands("#a0a0a0", team=1.0, tip=1.75, root=0.36, lines=4), "mane", hook=0.12, lo=(4, 6), side=0.55, thick=0.26))
    for p in m.parts:
        if p.name == "mane":
            p.ghost = True
    swell(m, {"head": 1.07, "jaw": (1.07, "head"), "ear.L": (1.16, "head"), "ear.R": (1.16, "head"), "horn": (1.07, "head"), "tip": (1.07, "head"), "pawF.L": 1.10, "pawF.R": 1.10, "pawB.L": 1.08, "pawB.R": 1.08, "tail2": 1.15})
    m.build(textures)
    return m
