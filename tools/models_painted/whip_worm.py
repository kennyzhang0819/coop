"""The Whip Worm: he sits in his hole as others sit at table, a napkin round his neck, and waits for somebody to walk by. The eyes go each
where it likes. The napkin is the owner's."""
import math

import whip_worm_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *
from scipy.spatial import cKDTree

BODY = np.array([(-0.16, 0, 0.02), (-0.30, 0, 0.45), (-0.30, 0, 0.90), (-0.12, 0, 1.28), (0.10, 0, 1.46)])
HEAD = np.array((0.20, 0.0, 1.50))
FLY = np.array((0.62, 0.0, 1.95))


def whip_worm(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import limb, loft
    m = Facing("whip_worm", "beasts")
    b = m.bone
    b("base", (0, 0, 0))
    b("low", (-0.20, 0, 0.15), "base")
    b("mid", (-0.31, 0, 0.72), "low")
    b("neck", (-0.20, 0, 1.15), "mid")
    b("head", tuple(HEAD - (0.10, 0, 0.02)), "neck")
    b("jaw", tuple(HEAD + (-0.06, 0, -0.08)), "head")
    b("tongue", tuple(HEAD + (0.12, 0, -0.09)), "jaw")
    b("tip", tuple(HEAD + (0.42, 0, -0.03)), "head")
    b("eye.L", tuple(HEAD + (0.02, 0.24, 0.20)), "head")
    b("bib", tuple(HEAD + (-0.06, 0, -0.34)), "neck")
    b("fly", tuple(FLY), "base")
    b("fwing.L", tuple(FLY + (0, 0.015, 0.025)), "fly")

    c = Clay(0.017)
    for k in range(6):
        a = math.pi * (k + 0.5) / 6
        s = (0.20, 0.23, 0.26, 0.25, 0.28, 0.25)[k]
        c.stone((0.72 * math.cos(a), 0.72 * math.sin(a), 0.08), (s, s, 0.20 + 0.03 * k), 200 + k, k=0.02, bone="base", tag="s", sides=True)
    c.fire()
    m.add(both(c.part(800, [rock(8, 0.66)], off=0.004, regions=c.cuts).warp(low)))
    soil = lambda t: paint.plain(t, mix(tile("#2c201a", t.n), tile("#54402f", t.n), step(0.40, 0.60, np.hypot(t.P[:, 0] + 0.16, t.P[:, 1]) + 0.05 * np.sin(np.arctan2(t.P[:, 1], t.P[:, 0]) * 9))), 0.95, 0.0, 0.0, edgy=0.3)

    def heap(u, v):
        r = 0.72 * v
        return np.stack([r * np.cos(2 * np.pi * u), r * np.sin(2 * np.pi * u), 0.12 + 0.12 * np.exp(-((r - 0.48) / 0.12) ** 2)], -1)
    m.add(sheet(heap, (16, 4), (90, 40), 0.03, soil).on("base").set(ghost=True))

    # he
    def worm(t):
        s, r = t.q[:, 0], t.q[:, 1]
        ring = np.abs(np.sin(s * 12.5))
        front = t.N[:, 0]
        T = lambda k: tile(k, t.n)
        back = mix(T("#54302c"), T("#7d4c42"), step(0.28, 0.50, ring))
        back = mix(back, T("#94604f"), step(0.72, 0.88, ring) * step(-0.1, 0.3, t.N[:, 2] + 0.3))
        belly = mix(T("#9c7a62"), T("#c0a084"), step(0.30, 0.55, ring))
        a = mix(back, belly, step(0.30, 0.42, front))
        spots = step(0.64, 0.69, paint.noise(t.P, 0.15, 1, 7)) * step(0.25, 0.05, front)
        a = mix(a, T("#3c2422"), spots)
        return paint.plain(t, a, 0.75, 0.0, 0.0, edgy=0.3)
    line = cKDTree(spline(BODY, np.linspace(0, 1, 100)))

    def along(P):
        t = line.query(P)[1] / 99
        k = [step(0.24, 0.44, t), step(0.58, 0.76, t)]
        return {"low": 1 - k[0], "mid": k[0] * (1 - k[1]), "neck": k[1]}
    p = limb(BODY, [0.46, 0.42, 0.37, 0.33, 0.31], (14, 13), (60, 110), worm, up=(0, 1, 0), bump=lambda u, v: 0.022 * np.abs(np.sin(v * 21)))
    p.bone = along
    m.add(p.set(ghost=True, dens=1.1))
    for k, t in enumerate((0.30, 0.46, 0.62, 0.78)):
        q = spline(BODY, np.array([t]))[0]
        d = np.array((-1, 0, 0.45 - 0.9 * (t - 0.3) + 0.9 * max(0, t - 0.6) * 2))
        d = d / np.linalg.norm(d)
        l = (0.24, 0.30, 0.28, 0.20)[k]
        m.add(horn([q + d * 0.30, q + d * (0.34 + l * 0.55) + (0, 0, 0.03), q + d * (0.34 + l) + (0, 0, 0.10)], 0.075, ivory(l + 0.05), (7, 5), (26, 30), blunt=2.2).on(("low", "mid", "mid", "neck")[k]))

    # upper half of the head
    G = HEAD

    def face(t):
        q = t.P - G
        T = lambda k: tile(k, t.n)
        a = mix(T("#54302c"), T("#7d4c42"), step(0.0, 0.10, q[:, 2] + 0.02 * np.sin(q[:, 1] * 30)))
        a = mix(a, T("#96624f"), step(0.12, 0.17, q[:, 2]))
        a = mix(a, T("#3c2422"), step(0.64, 0.69, paint.noise(t.P, 0.13, 1, 9)) * step(0.10, 0.13, q[:, 2]))
        lip = step(0.055, 0.035, np.abs(q[:, 2] + 0.035)) * step(-0.12, 0.0, q[:, 0])
        a = mix(a, T("#b08a70"), lip)
        a = mix(a, T("#6e2f30"), step(-0.3, -0.6, t.N[:, 2]) * step(-0.02, -0.05, q[:, 2]))
        for s in (1, -1):
            a = mix(a, T("#241416"), step(0.028, 0.018, np.linalg.norm(q - (0.385, 0.055 * s, 0.075), axis=1)))
        return paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.3)

    def skull(u, v):
        a = 2 * np.pi * u
        pr = np.array([(0.004, 0.245), (0.20, 0.225), (0.36, 0.130), (0.425, 0.0), (0.405, -0.045), (0.34, -0.055), (0.004, -0.02)])
        q = spline(np.column_stack([pr, np.zeros(len(pr))]), v)
        r = np.maximum(q[..., 0], 0.003)
        x = np.cos(a)
        return G + np.stack([r * np.where(x > 0, x * 1.02, x * 0.85), r * np.sin(a) * 0.98, q[..., 1]], -1)
    m.add(loft(lambda u, v: skull(u, 1 - v), (20, 9), (110, 80), face).on("head").set(ghost=True, soft=60, dens=1.3))

    def chin(u, v):
        a = 2 * np.pi * u
        pr = np.array([(0.004, -0.065), (0.30, -0.055), (0.385, -0.050), (0.400, -0.085), (0.34, -0.190), (0.18, -0.260), (0.004, -0.275)])
        q = spline(np.column_stack([pr, np.zeros(len(pr))]), v)
        r = np.maximum(q[..., 0], 0.003)
        x = np.cos(a)
        return G + np.stack([r * np.where(x > 0, x * 1.0, x * 0.82), r * np.sin(a) * 0.96, q[..., 1]], -1)

    def under(t):
        q = t.P - G
        T = lambda k: tile(k, t.n)
        a = mix(T("#a07e66"), T("#c4a488"), step(-0.20, -0.12, q[:, 2]))
        a = mix(a, T("#6e2f30"), step(0.5, 0.7, t.N[:, 2]) * step(-0.08, -0.07, q[:, 2]) * step(0.36, 0.33, np.hypot(q[:, 0], q[:, 1])))
        return paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.3)
    m.add(loft(lambda u, v: chin(u, 1 - v), (20, 8), (100, 60), under).on("jaw").set(ghost=True, soft=60))
    for s, a in ((1, 0.30), (-1, 0.34), (1, 0.95), (-1, 0.88)):
        x, y = 0.365 * math.cos(a), 0.355 * math.sin(a) * s
        m.add(horn([G + (x, y, -0.07), G + (x * 1.03, y * 1.03, 0.0), G + (x * 1.0, y * 1.0, 0.065)], 0.030, ivory(0.14), (5, 4), (18, 20)).on("jaw"))

    # the tongue, rolled up
    roll = np.array([(0.05 + 0.10 * math.cos(a) * (1 - a / 16), 0, 0.01 + 0.085 * math.sin(a) * (1 - a / 16)) for a in np.linspace(-1.2, 7.5, 18)]) + G + np.array((0.12, 0, -0.055))
    wet = lambda t: paint.plain(t, mix(tile("#a85a50", t.n), tile("#d08a74", t.n), step(0.0, 0.3, t.N[:, 2])), 0.5, 0.0, 0.0, edgy=0.2)
    m.add(limb(roll, [(0.075, 0.022)] * 18, (6, 17), (18, 90), wet, up=(0, 1, 0)).on("tongue").set(ghost=True))

    # eyes like a chameleon's
    for s in (1, -1):
        at = G + np.array((0.02, 0.24 * s, 0.20))
        out = norm(np.array([[0.55, 0.62 * s, 0.35]]))[0]
        bn = "eye.L" if s > 0 else "eye.R"

        def turret(t, at=at, out=out):
            k = (t.P - at) @ out
            ring = np.abs(np.sin(k * 60))
            a = mix(tile("#6a3f36", t.n), tile("#9c6a56", t.n), step(0.3, 0.6, ring))
            r = np.linalg.norm((t.P - at) - k[:, None] * out, axis=1)
            front = k > 0.07
            a = mix(a, tile("#e8d49a", t.n), step(0.066, 0.058, r) * front)
            a = mix(a, tile("#1c1012", t.n), step(0.034, 0.026, r) * front)
            d = paint.plain(t, a, 0.5, 0.0, 0.0, edgy=0.0)
            d["emit"] = (0.25 * step(0.066, 0.058, r) * step(0.026, 0.034, r) * front).astype(np.float32)
            return d
        m.add(globe((0.130, 0.130, 0.130), (12, 8), (44, 32), turret).move(*at).on(bn).set(ghost=True, dens=1.9))

    # the napkin
    def napkin(u, v):
        a = (u - 0.5) * 2 * 1.9 * (1 - 0.35 * v)
        r = 0.345 + 0.10 * v
        x = np.cos(a) * r - 0.10 + 0.07 * v
        y = np.sin(a) * r * (1 - 0.12 * v)
        z = 1.275 + 0.17 * np.cos(a) * (1 - v) * 0.3 - 0.62 * v * (1 - 0.62 * np.abs((u - 0.5) * 2) ** 1.4)
        return np.stack([x, y, z], -1)

    def checks(t):
        d = dyed()(t)
        u, v = ((t.q[:, i] - t.q[:, i].min()) / np.ptp(t.q[:, i]) for i in (0, 1))
        k = (step(0.5, 0.56, np.abs((u * 6) % 1 - 0.5) * 2) + step(0.5, 0.56, np.abs((v * 4) % 1 - 0.5) * 2)) * 0.5
        k = np.where(k > 0.75, 1.0, np.where(k > 0.25, 0.45, 0.0))
        k = np.maximum(k, step(0.95, 0.97, v))
        d["col"] = mix(d["col"], tile("#cdbd98", t.n), k).astype(np.float32)
        d["team"] = np.where(k > 0.9, 0.0, 1.0).astype(np.float32)
        return d
    m.add(sheet(napkin, (12, 6), (100, 70), 0.016, checks).on("bib").set(ghost=True, dens=1.2))
    m.add(limb([p_ for p_ in ring_of((-0.10, 0, 1.285), 0.335, 17)], [0.040] * 17, (6, 16), (18, 80), dyed(), up=(0, 0, 1)).on("neck").set(ghost=True))
    def loop(u, v):
        r = np.sin(np.pi * np.clip(0.06 + 0.88 * v, 0, 1)) ** 0.7
        return np.stack([-0.47 - 0.10 * r + 0.04 * (u - 0.5), 0.02 + 0.30 * v, 1.36 + 0.07 * r + (u - 0.5) * 0.24 * (0.35 + 0.75 * v)], -1)

    def end(u, v):
        cut = 0.06 * np.abs((u - 0.5) * 2) * step(0.8, 1, v)
        return np.stack([-0.48 - 0.16 * np.sin(v * 2.0), 0.03 + 0.17 * v + (u - 0.5) * 2 * (0.045 + 0.04 * v), 1.33 - 0.36 * v - cut], -1)
    m.add(both(sheet(loop, (4, 5), (30, 40), 0.022, dyed()).on("neck").set(ghost=True), sheet(end, (2, 5), (20, 40), 0.012, dyed()).on("neck").set(ghost=True)))
    m.add(globe((0.060, 0.065, 0.060), (8, 5), (22, 16), dyed()).move(-0.475, 0, 1.345).on("neck").set(ghost=True))

    # the fly
    dark = lambda t: paint.plain(t, mix(tile("#1c1618", t.n), tile("#4c4a30", t.n), step(0.3, 0.6, t.N[:, 2])), 0.4, 0.0, 0.0, edgy=0.0)
    m.add(globe((0.050, 0.036, 0.034), (8, 5), (22, 16), dark).move(*FLY).on("fly").set(ghost=True), globe((0.024, 0.030, 0.024), (6, 4), (16, 12), lambda t: paint.plain(t, tile("#8a3c1c", t.n), 0.4, 0.0, 0.0, edgy=0.0)).move(*(FLY + (0.052, 0, 0.004))).on("fly").set(ghost=True))
    w = lambda u, v: FLY + np.stack([-0.06 * v + (u - 0.5) * 0.055 * np.sin(np.pi * np.clip(0.1 + 0.85 * v, 0, 1)), 0.012 + 0.085 * v, 0.028 + 0.02 * v], -1)
    m.add(both(sheet(w, (2, 3), (16, 18), 0.006, lambda t: paint.plain(t, tile("#b5ad98", t.n), 0.5, 0.0, 0.0, edgy=0.0)).on("fwing.L").set(ghost=True)))
    whip_worm_moves.clips(m)
    m.build(textures)
    return m
