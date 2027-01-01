"""The Great Den, painted: a heap of boulders with moss on its shoulders and a throat that is warm. The roof is sewn from the hides of
all who ever lived here, no two alike. Two of them are dyed for the owner, and the paw on the front one, the hair over the gate
and the pennants on the tusks are the owner's too."""
import math

from beasts_brush import furrows, strands, tile
from beasts_flies import both, sheet, spline
from brush import *


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def bump(P, N):
    """Broad chips, and the grooves where claws have gone up and down for years."""
    q = fold(P)
    out = 0.07 * (paint.noise(q, 0.55, 1, 3) - 0.5)
    gate = np.linalg.norm(q - (1.75, 1.05, 0.75), axis=1)
    claws = np.abs(((q[:, 0] - q[:, 1]) * 0.75 + 0.05 * q[:, 2]) / 0.15 % 1 - 0.5) * 2
    out -= 0.045 * step(0.40, 0.0, claws) * step(0.55, 0.30, gate)
    return np.where(q[:, 2] < 0.05, 0, out)


def rock(c):
    P = fold(c.P)
    T = lambda k: tile(k, c.n)
    n = paint.noise(P, 0.60, 2, 11)
    up = c.N[:, 2] + 0.25 * (n - 0.5)
    a = mix(T("#37302c"), T("#51463e"), step(-0.05, 0.05, up))
    a = mix(a, T("#6f6252"), step(0.48, 0.58, up))
    a = mix(a, T("#4a3a30"), step(0.34, 0.22, P[:, 2] + 0.22 * (n - 0.5)) * 0.85)
    moss = step(0.56, 0.61, paint.noise(P, 0.45, 2, 13)) * step(0.42, 0.56, c.N[:, 2]) * step(0.15, 0.35, P[:, 2])
    a = mix(a, T("#57503a"), moss)
    a = mix(a, T("#716745"), moss * step(0.62, 0.67, paint.noise(P, 0.30, 2, 13) + 0.1 * c.N[:, 2]))
    # the throat: warm at the lips, nothing behind
    r = np.hypot(P[:, 1] / 0.86, (P[:, 2] - 0.70) / 0.98)
    inside = step(1.10, 1.00, r) * step(0.2, 0.35, P[:, 0])
    fold_ = step(0.55, 0.75, np.abs(np.sin(P[:, 0] * 15 + 2 * n)))
    red = mix(mix(T("#6a2c26"), T("#8a4232"), fold_), T("#150c10"), step(1.95, 1.60, P[:, 0]))
    a = mix(a, red, inside)
    d = paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.9)
    d["h"] += 0.02 * moss
    return d


HIDES = ("#6e4a30", "#8c7658", "#4c3d38", "#7a5234", "#9a8466", "#5a4232", "#80603e")      # one to each lobe, from the gate round


def roof(c):
    x, y = c.P[:, 0], c.P[:, 1]
    T = lambda k: tile(k, c.n)
    ang, r = np.arctan2(y, x - 0.02), np.hypot(y, x - 0.02)
    k = ang / (2 * math.pi) * 7
    who = np.round(k).astype(int) % 7
    lobe = np.abs((k + 0.5) % 1 - 0.5) * 2
    n = paint.noise(c.P, 0.35, 2, 31)
    a = np.stack([rgb(h) for h in HIDES])[who]
    # what each was: spots, stripes, a dark spine
    spots = step(0.60, 0.66, paint.noise(c.P, 0.20, 1, 37))
    bars = step(0.25, 0.45, np.sin(r * 15 + 3 * np.sin(ang * 9)))
    a = np.where(((who == 1) | (who == 4))[:, None], mix(a, a * 0.55, spots), a)
    a = np.where(((who == 3) | (who == 6))[:, None], mix(a, a * 0.62, bars * step(0.25, 0.5, lobe)), a)
    a = mix(a, a * 0.66, step(0.16, 0.10, lobe) * step(0.3, 0.45, r))
    a = mix(a, a * 1.22, step(0.56, 0.62, n))
    a = mix(a, a * 0.70, step(1.22, 1.34, r + 0.10 * (n - 0.5)))
    dyed = ((who == 2) | (who == 5)) * step(1.30, 1.20, r + 0.10 * (n - 0.5))
    a = mix(a, tile((0.45, 0.44, 0.46), c.n) * (0.92 + 0.22 * step(0.56, 0.62, n))[:, None], dyed)
    seam = step(0.955, 0.985, lobe)
    a = mix(a, T("#2c211c"), seam)
    near = np.abs(lobe - 0.90) < 0.055
    st = near * step(-0.1, 0.25, np.sin(r * 52)) * step(0.25, 0.3, r)
    a = mix(a, T("#c9b58c"), st)
    px, py = x - 0.80, y
    paw = step(0.30, 0.275, np.hypot((px + 0.16) / 0.85, py / 1.15))
    for yy, xx in ((-0.36, 0.13), (-0.13, 0.27), (0.13, 0.27), (0.36, 0.13)):
        paw = np.maximum(paw, step(0.118, 0.100, np.hypot((px - xx) / 1.35, py - yy)))
    under = step(0.0, -0.2, c.N[:, 2])
    paw = paw * (1 - under)
    a = mix(a, tile((0.47, 0.46, 0.48), c.n), paw)
    a = mix(a, T("#3a2c26"), under)
    team = np.maximum(paw, dyed * (1 - seam) * (1 - st) * (1 - under))
    d = paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.4)
    d["team"] = team.astype(np.float32)
    d["h"] -= 0.02 * seam
    return d


def old(long, tip="#cfc2a6"):
    def s(c):
        t = c.q[:, 0] / long + 0.02 * np.sin(c.q[:, 1] * 6)
        a = mix(tile("#4d3c32", c.n), tile("#8d7a62", c.n), step(0.10, 0.20, t))
        a = mix(a, tile("#b3a488", c.n), step(0.34, 0.42, t))
        a = mix(a, tile(tip, c.n), step(0.70, 0.78, t))
        ring = step(0.80, 0.95, np.abs(np.sin(t * 34)))
        a = a * (1 - 0.16 * ring * step(0.7, 0.5, t))[:, None]
        return paint.plain(c, a, 0.85, 0.0, 0.0, edgy=0.6)
    return s


def great_den(textures=True):
    import great_den as hd
    hd.stone = bump
    hd.rock_skin = rock
    hd.bone = lambda a, b, tip=None, long=1.0, *r, **k: old(long)
    plain_ = lambda col: (lambda c: paint.plain(c, tile(col, c.n), 0.9, 0.0, 0.0, edgy=0.7))
    hd.hide = lambda col, *a, **k: plain_("#4d3222" if col == "#5b3820" else "#94703a")
    m = take("great_den")

    def amber(c):
        up = np.clip(c.N[:, 2], -1, 1)
        a = mix(tile("#b4501a", c.n), tile("#e8942c", c.n), step(-0.25, 0.05, up))
        a = mix(a, tile("#ffe7a0", c.n), step(0.66, 0.74, up))
        curl = step(0.60, 0.66, paint.noise(c.P, 0.13, 1, 82))
        a = mix(a, tile("#7a2c10", c.n), curl * 0.7)
        d = paint.plain(c, a, 0.5, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.7 * (1 - 0.7 * curl)).astype(np.float32)
        return d

    def sill(c):
        a = mix(tile("#120b0e", c.n), tile("#4a2c26", c.n), step(1.50, 1.95, c.P[:, 0] + 0.1 * np.sin(c.P[:, 1] * 11)))
        return paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.1)
    for p in m.parts:
        b = p.bone if isinstance(p.bone, str) else ""
        if callable(p.bone) and p.reach == 0.10:
            p.skins = [roof]
        elif b == "brood":
            p.skins = [amber]
        elif b == "rocks" and p.ghost and p.dens == 0.4:
            p.skins = [sill]
    # hair: fewer, broader
    m.parts = [p for p in m.parts if not (isinstance(p.bone, str) and (p.bone == "fringe" or p.bone.startswith("flap")))]
    rnd = np.random.default_rng(5)
    from beasts_brush import flames
    rows = []
    for row, (cnt, z0, L) in enumerate(((5, 1.80, 0.52), (4, 1.95, 0.46))):
        for k in range(cnt):
            y = (k + (0.5 if row else 0)) * 0.215
            z = z0 - 0.42 * y ** 2.2
            rows.append(((2.04 - 0.10 * row - 0.16 * y ** 2, y, z + 0.06), (0.10, 0.10 * y, -1), L * rnd.uniform(0.85, 1.15), 0.27, (1, 0.25 * y, 0.35), "fringe"))
    m.add(flames(rows, strands("#a0a0a0", team=1.0, tip=1.6, root=0.40), "fringe", hook=0.05, side=0))

    def pennant(c):
        d = paint.plain(c, tile((0.46, 0.45, 0.47), c.n) * (1 + 0.12 * np.sin(c.q[:, 1] * 9))[:, None], 0.95, 0.0, 0.0, edgy=0.4)
        d["team"][:] = 1.0
        return d
    TUSK = np.array([(1.10, 1.02, 1.55), (1.28, 1.52, 1.80), (1.34, 1.94, 2.35), (1.24, 1.98, 3.10), (1.02, 1.62, 3.80)])
    at = spline(TUSK, np.array([0.73]))[0]

    def flag(u, v):
        w = 0.26 * (1 - 0.35 * v)
        cut = 0.16 * np.abs((u - 0.5) * 2) * step(0.8, 1.0, v)
        return np.stack([at[0] + 0.02 + (u - 0.5) * 2 * w * 0.45 - 0.06 * v, at[1] + 0.22 + 0.10 * np.sin(v * 2.4) + (u - 0.5) * 2 * w * 0.25, at[2] + 0.05 - 0.95 * v - cut + 0.03 * np.sin(u * 7)], -1)
    m.add(both(sheet(flag, (3, 8), (30, 80), 0.022, pennant).on("tusk.L").set(ghost=True, dens=0.9)))
    m.build(textures)
    return m
