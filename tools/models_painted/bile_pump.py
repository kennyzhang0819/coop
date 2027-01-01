"""The Bile Pump: of somebody very large the ribs and the heart were left, and the heart was never told. It hangs over the spring and
beats; what it draws up runs through the great vein into a stomach, tied down with straps, where the miners fill their sacks. Straps,
apron and pennant are the owner's."""
import math

import bile_pump_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from brush import *
from scipy.spatial import cKDTree

H = np.array((-0.36, 0.0, 1.16))      # the heart
BAG = np.array((0.80, 0.0, 0.82))
VEIN = np.array([(-0.30, 0.02, 1.66), (-0.24, 0.02, 2.06), (0.06, 0.02, 2.30), (0.46, 0.01, 2.22), (0.74, 0, 1.86), (0.80, 0, 1.40)])
RIBS = (28, 82, 138, -28, -82, -138)
LIGHT, MID_, DARK = "#d3d96a", "#8f9a26", "#4a5216"


def bile_pump(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import limb, loft
    m = Facing("bile_pump", "beasts")
    b = m.bone
    b("wall", (0, 0, 0))
    b("pool", (0, 0, 0.22), "wall")
    b("bubble0", (-0.40, -0.62, 0.24), "pool")
    b("bubble1", (0.10, 0.66, 0.24), "pool")
    b("bubble2", (-0.86, 0.40, 0.24), "pool")
    b("cage", (-0.36, 0, 0.20), "wall")
    b("heart", tuple(H + (0, 0, 0.52)), "cage")
    b("lobe.L", tuple(H + (0.06, 0.16, 0.12)), "heart")
    for i, t in enumerate((0.12, 0.36, 0.60, 0.84)):
        b(f"vein{i}", tuple(spline(VEIN, np.array([t]))[0]), "cage")
    b("bag", (0.80, 0, 0.36), "wall")
    b("apron", (1.12, 0, 0.98), "bag")
    b("flag", (-0.98, -0.72, 1.72), "cage")
    b("steam", (-0.36, 0, 0.45), "pool")
    b("tip", (0.8, 0, 1.0), "wall")
    rnd = np.random.default_rng(3)

    # the wall: stones, warm and mossy
    c = Clay(0.020)
    for k in range(6):
        a = math.pi * (k + 0.5) / 6
        s = rnd.uniform(0.88, 1.08)
        c.stone((1.10 * math.cos(a), 1.10 * math.sin(a), 0.15), (0.34 * s, 0.34 * s, 0.25 * rnd.uniform(0.85, 1.25)), 40 + k, k=0.02, bone="wall", tag="stone", sides=True)
    c.fire()

    def rock(t):
        P = t.P
        T = lambda k: tile(k, t.n)
        n = paint.noise(P, 0.40, 2, 11)
        up = t.N[:, 2] + 0.2 * (n - 0.5)
        a = mix(T("#37302c"), T("#51463e"), step(-0.05, 0.05, up))
        a = mix(a, T("#6f6252"), step(0.50, 0.60, up))
        moss = step(0.65, 0.69, paint.noise(P, 0.35, 2, 17)) * step(0.35, 0.50, t.N[:, 2]) * step(0.10, 0.20, P[:, 2])
        a = mix(a, T("#665c3e"), moss)
        r = np.hypot(P[:, 0], P[:, 1])
        a = mix(a, T("#6c7422"), step(0.92, 0.86, r + 0.06 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 9)) * step(0.34, 0.28, P[:, 2]))      # stained within
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.9)
    low = lambda v: np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0)])
    m.add(both(c.part(1150, [rock], off=0.004, regions=c.cuts).warp(low)))

    # the spring
    def bile(t):
        x, y = t.P[:, 0], t.P[:, 1]
        r = np.hypot(x + 0.36, y)
        w = np.sin(r * 26 + 1.2 * np.sin(np.arctan2(y, x + 0.36) * 4) * step(0.15, 0.4, r))
        a = mix(tile(DARK, t.n), tile("#737d1e", t.n), step(0.85, 0.25, r))
        a = mix(a, tile("#a9b23c", t.n), step(0.80, 0.95, w) * step(0.85, 0.5, r))
        foam = step(0.88, 0.94, np.hypot(x, y) + 0.05 * np.sin(np.arctan2(y, x) * 13))
        a = mix(a, tile("#c9cc78", t.n), foam * 0.8)
        d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.16 + 0.30 * step(0.9, 0.1, r)).astype(np.float32)
        return d

    def disc(u, v):
        a = 2 * np.pi * u
        return np.stack([1.02 * v * np.cos(a), 1.02 * v * np.sin(a), 0.205 + 0.006 * np.sin(v * 26)], -1)
    m.add(sheet(disc, (20, 3), (120, 60), 0.02, bile).on("pool").set(ghost=True, dens=0.8))

    def froth(t):
        up = t.N[:, 2]
        a = mix(tile(MID_, t.n), tile(LIGHT, t.n), step(0.1, 0.5, up))
        a = mix(a, tile("#f4f4c8", t.n), step(0.80, 0.88, up + 0.15 * t.N[:, 0]))
        d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.35
        return d
    for i, (x, y, r) in enumerate(((-0.40, -0.62, 0.11), (0.10, 0.66, 0.13), (-0.86, 0.40, 0.09))):
        m.add(globe((r, r, r * 0.9), (9, 6), (30, 20), froth).move(x, y, 0.24).on(f"bubble{i}").set(ghost=True))
        m.add(globe((r * 0.5, r * 0.5, r * 0.45), (7, 5), (20, 14), froth).move(x + r * 1.2, y + r * 0.5, 0.225).on(f"bubble{i}").set(ghost=True))

    # the heart
    h = Clay(0.013)
    f = (0, 0, -1)
    h.tube([H + (0.0, 0, 0.30), H + (-0.02, 0, 0.02), H + (0.03, 0, -0.30), H + (0.06, 0, -0.52)], [(0.36, 0.34), (0.50, 0.46), (0.35, 0.33), (0.09, 0.09)], k=0.05, bone="heart", flow=f, tag="left", up=(0, 1, 0))
    h.ball(H + (0.10, 0.27, 0.20), (0.30, 0.25, 0.27), k=0.022, bone="lobe.L", flow=f, tag="lobe", sides=True)
    h.tube([H + (0.04, 0, 0.25), H + (0.06, 0, 0.46), H + (0.05, 0, 0.60)], [0.20, 0.175, 0.165], k=0.04, bone="heart", flow=f, tag="ear")
    h.tube([H + (-0.10, 0.17, 0.30), H + (-0.16, 0.27, 0.50), H + (-0.22, 0.36, 0.60)], [0.12, 0.100, 0.095], k=0.03, bone="heart", flow=f, tag="ear", sides=True)
    h.ball(H + (-0.235, 0.385, 0.630), (0.055, 0.055, 0.055), k=0.01, bone="heart", cut=True, sides=True)
    h.fire()

    def flesh(t):
        q = t.P - H
        T = lambda k: tile(k, t.n)
        n = paint.noise(t.P, 0.30, 2, 21)
        a = mix(T("#3c211d"), T("#64382f"), step(-0.35, -0.05, t.N[:, 2] + 0.5 * (n - 0.5)))
        a = mix(a, T("#87513f"), step(0.30, 0.45, t.N[:, 2] + 0.35 * t.N[:, 0] + 0.5 * (n - 0.5)))
        an = np.arctan2(q[:, 1], q[:, 0])
        v = np.zeros(t.n)
        for a0, w in ((0.25, 1.0), (1.35, -0.8), (2.6, 0.9)):      # what runs in it shines through
            at = a0 + 0.45 * w * np.sin(q[:, 2] * 7 + a0)
            d = np.abs((an - at + np.pi) % (2 * np.pi) - np.pi) * np.hypot(q[:, 0], q[:, 1])
            v = np.maximum(v, step(0.040, 0.024, d + 0.03 * step(-0.1, -0.5, q[:, 2])))
            d2 = np.abs((an - at - 0.9 * np.clip(0.15 - q[:, 2], 0, 0.5) + np.pi) % (2 * np.pi) - np.pi) * np.hypot(q[:, 0], q[:, 1])
            v = np.maximum(v, step(0.020, 0.010, d2) * step(0.16, 0.12, q[:, 2]))
        v = v * step(0.46, 0.40, q[:, 2])
        a = mix(a, T("#a8a238"), v)
        d = paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.5)
        d["emit"] = (0.35 * v).astype(np.float32)
        d["h"] += 0.010 * v
        return d
    m.add(both(h.part(1000, [flesh], off=0.004, regions=h.cuts)))

    def drip(t):
        return froth(t)
    m.add(globe((0.050, 0.050, 0.085), (8, 6), (24, 18), drip).move(*(H + (0.07, 0, -0.58))).on("heart").set(ghost=True))

    # the ribs, and the spine they come from
    def ivory(long):
        def s(t):
            k = t.q[:, 0] / long + 0.02 * np.sin(t.q[:, 1] * 6)
            a = mix(tile("#6a6a2c", t.n), tile("#8d7c62", t.n), step(0.08, 0.16, k))
            a = mix(a, tile("#b3a488", t.n), step(0.32, 0.42, k))
            a = mix(a, tile("#d2c6aa", t.n), step(0.68, 0.76, k))
            ring = step(0.85, 0.97, np.abs(np.sin(k * long * 11)))
            return paint.plain(t, a * (1 - 0.13 * ring * step(0.7, 0.5, k))[:, None], 0.85, 0.0, 0.0, edgy=0.7)
        return s
    paths = []
    for i, a in enumerate(RIBS):
        t = math.radians(a)
        o = np.array((math.cos(t) * 0.92, math.sin(t), 0))
        long = 1.0 if abs(a) > 30 else 0.94
        p = np.array([(-0.36, 0, 0.10), (-0.36, 0, 0.62), (-0.36, 0, 1.22), (-0.36, 0, 1.74), (-0.36, 0, 2.02)]) + o * np.array([[0.78], [0.94], [0.88], [0.54], [0.20]])
        if abs(a) < 30:
            p[0] += (-0.03, 0, 0)
        p = p[: 5]
        paths.append(p)
        m.add(horn(p, 0.118, ivory(2.3), (8, 11), (34, 90), flat=0.78, blunt=2.6).on("cage").set(dens=0.8))

    # the owner's: sashes tied round four of them
    def dyed(t):
        a = tile((0.46, 0.45, 0.47), t.n) * (1 + 0.14 * np.sin(t.q[:, 1] * 40 + t.q[:, 0] * 9))[:, None]
        d = paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.4)
        d["team"][:] = 1.0
        return d
    for i, at in ((0, 0.30), (3, 0.36), (1, 0.34), (4, 0.28), (2, 0.38), (5, 0.33)):
        p, q = spline(paths[i], np.array([at, at + 0.085]))
        m.add(limb([p, (p + q) / 2, q], [0.135, 0.150, 0.132], (9, 3), (34, 30), dyed).on("cage").set(ghost=True))
        out = norm(((p - (-0.36, 0, p[2])) * (1, 1, 0))[None])[0]
        side = np.array((-out[1], out[0], 0))

        def rag(u, v, p=p, out=out, side=side, i=i):
            w = 0.055 + 0.035 * v
            cut = 0.05 * np.abs((u - 0.5) * 2) * step(0.8, 1, v)
            return p + out * (0.13 + 0.05 * np.sin(v * 3))[..., None] + side * ((u - 0.5) * 2 * w + 0.07 * v * (-1) ** i)[..., None] + np.array((0, 0, 1)) * (0.06 - 0.30 * v - cut)[..., None]
        m.add(sheet(rag, (2, 5), (18, 40), 0.012, dyed).on("cage").set(ghost=True))

    # the great vein
    line = spline(VEIN, np.linspace(0, 1, 100))
    tree = cKDTree(line)

    def along(P):
        t = tree.query(P)[1] / 99
        k = [step(0.18, 0.30, t), step(0.42, 0.54, t), step(0.66, 0.78, t)]
        return {"vein0": 1 - k[0], "vein1": k[0] * (1 - k[1]), "vein2": k[1] * (1 - k[2]), "vein3": k[2]}

    def gut(t):
        s, r = t.q[:, 0], t.q[:, 1]
        ring = np.abs(np.sin(s * 9.5))
        a = mix(tile("#452a24", t.n), tile("#6c4438", t.n), step(0.25, 0.5, ring))
        a = mix(a, tile("#8c5f4c", t.n), step(0.80, 0.93, ring) * step(0.0, 0.3, t.N[:, 2]))
        a = mix(a, tile("#9a9634", t.n), step(0.10, 0.06, np.abs(np.sin(r * 1.5 + 1.4 * np.sin(s * 3)))) * 0.9)
        return paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.4)
    p = limb(VEIN, [0.160, 0.165, 0.170, 0.165, 0.160, 0.175], (10, 15), (40, 130), gut, up=(0, 1, 0), bump=lambda u, v: 0.016 * np.abs(np.sin(v * 2.55 * 9.5)))
    p.bone = along
    m.add(p.set(ghost=True))

    # the stomach
    def sack(t):
        q = (t.P - BAG) / (0.50, 0.50, 0.46)
        T = lambda k: tile(k, t.n)
        full = q[:, 2] + 0.06 * np.sin(q[:, 0] * 5 + q[:, 1] * 4)
        a = mix(T("#5d6420"), T("#8a932c"), step(-0.55, -0.15, full))      # as high as it stands in there
        a = mix(a, T("#b5bb4a"), step(0.02, 0.10, full) * step(0.20, 0.14, full))
        a = mix(a, T("#8a6a48"), step(0.17, 0.22, full))
        a = mix(a, T("#a98a60"), step(0.50, 0.62, t.N[:, 2]) * step(0.17, 0.22, full))
        v = step(0.08, 0.04, np.abs(np.sin(np.arctan2(q[:, 1], q[:, 0]) * 3 + 1.6 * np.sin(q[:, 2] * 4))))
        a = mix(a, T("#5e4030"), v * 0.7)
        d = paint.plain(t, a, 0.55, 0.0, 0.0, edgy=0.2)
        d["emit"] = (0.30 * step(0.15, 0.05, full) * (1 - v)).astype(np.float32)
        return d
    BP = np.array([(0.004, -0.46), (0.26, -0.43), (0.47, -0.20), (0.50, 0.06), (0.40, 0.31), (0.22, 0.47), (0.175, 0.56), (0.20, 0.62)])

    def bag(u, v):
        q = spline(np.column_stack([BP, np.zeros(len(BP))]), v)
        a = 2 * np.pi * u
        r = np.maximum(q[..., 0], 0.003) * (1 + 0.035 * np.cos(4 * a) * step(0.3, 0.45, q[..., 0]))
        return BAG + np.stack([r * np.cos(a), r * np.sin(a), q[..., 1]], -1)
    m.add(loft(bag, (18, 11), (120, 90), sack).on("bag").set(soft=70, dens=1.3, ghost=True))
    ring = [BAG + (0.205 * math.cos(a), 0.205 * math.sin(a), 0.50) for a in np.linspace(0, 2 * math.pi, 15)]
    m.add(limb(ring, [0.045 + 0.006 * (i % 2) for i in range(15)], (6, 14), (20, 90), dyed, up=(0, 0, 1)).on("bag").set(ghost=True))
    for a0 in (45, 135):      # two straps over it, crosswise, pegged to the wall
        t = math.radians(a0)
        o = np.array((math.cos(t), math.sin(t), 0))
        for s in (1, -1):
            pts = [BAG + o * s * r + (0, 0, z) for r, z in ((0.20, 0.475), (0.37, 0.37), (0.485, 0.16), (0.525, -0.10), (0.46, -0.36), (0.40, -0.56))]
            m.add(limb(pts, [(0.050, 0.020)] * 6, (5, 9), (18, 60), lambda c_: paint.plain(c_, tile("#4a3222", c_.n), 0.9, 0.0, 0.0, edgy=0.8), up=tuple(np.cross((0, 0, 1), o))).on("bag").set(ghost=True))

    def apron(u, v):
        """A cloth before the tap, where hands are wiped."""
        a = (u - 0.5) * 2 * 0.62
        cut = 0.05 * np.abs(((u * 5) % 1) - 0.5) * 2 * step(0.9, 1, v)
        r = np.interp(v, (0, 0.3, 0.7, 1), (0.475, 0.530, 0.560, 0.545))
        return BAG + np.stack([r * np.cos(a) + 0.01 * np.sin(u * 20) * v, r * np.sin(a), 0.16 - 0.52 * v - cut], -1)
    m.add(sheet(apron, (7, 5), (60, 60), 0.014, dyed).on("apron").set(ghost=True))
    wood = lambda t: paint.plain(t, mix(tile("#4a3626", t.n), tile("#7c5f40", t.n), step(-0.1, 0.3, t.N[:, 2])), 0.95, 0.0, 0.0, edgy=0.7)
    m.add(horn([BAG + (0.44, 0.0, -0.16), BAG + (0.60, 0.0, -0.17), BAG + (0.655, 0.0, -0.27)], 0.060, wood, (7, 4), (24, 24), blunt=5.0).on("bag"))

    # the pennant on the last rib
    pole = np.array((-0.98, -0.66, 0))
    m.add(limb([pole + (0, 0, 0.10), pole + (-0.02, -0.02, 1.1), pole + (0, -0.04, 2.15)], [0.034, 0.030, 0.022], (6, 4), (18, 60), wood, up=(1, 0, 0)).on("cage"))

    def flag(u, v):
        w = 0.20 * (1 - 0.25 * v)
        cut = 0.14 * np.abs((u - 0.5) * 2) * step(0.75, 1.0, v)
        return np.stack([pole[0] + 0.02 + (0.62 - cut) * v, pole[1] - 0.04 + 0.05 * np.sin(v * 7), 1.88 + (u - 0.5) * 2 * w - 0.10 * v ** 2], -1)
    m.add(sheet(flag, (3, 8), (36, 90), 0.014, dyed).on("flag").set(ghost=True))
    bile_pump_moves.clips(m)
    m.build(textures)
    return m
