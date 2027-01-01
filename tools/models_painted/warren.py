"""The Warren: a small town of those who carry their roof with them, and leave it standing when they grow out of it. One lifts a shell
and looks; the neighbour looks too; then both would rather not have been seen. Painted scutes and the washing are the owner's."""
import math

import warren_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *
from scipy.spatial import cKDTree

HOMES = ((-0.42, 0.0, 0.72, 0.74, 0.0), (0.56, 0.64, 0.24, 0.52, 14.0), (0.58, -0.62, 0.22, 0.50, -12.0), (-0.66, 0.96, 0.20, 0.44, 40.0), (-0.70, -0.96, 0.20, 0.42, -38.0))      # where, how large, how turned
WHO = (0, 1, 2)      # somebody is in


def warren(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import ball, limb, loft
    m = Facing("warren", "beasts")
    b = m.bone
    b("base", (0, 0, 0))

    def place(i):
        x, y, z, R, turn = HOMES[i]
        t = math.radians(turn)
        f, s = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))
        return np.array((x, y, z)), f, s, R
    for i in range(5):
        o, f, s, R = place(i)
        b(f"roof{i}", tuple(o - f * R * 0.90 + (0, 0, 0.04)), "base")
    for i in WHO:
        o, f, s, R = place(i)
        b(f"neck{i}", tuple(o + f * R * 0.10 + (0, 0, 0.02)), "base")
        b(f"head{i}", tuple(o + f * R * 0.62 + (0, 0, 0.10 * R)), f"neck{i}")
        b(f"jaw{i}", tuple(o + f * R * 0.70 + (0, 0, 0.02 * R)), f"head{i}")
        b(f"lid{i}", tuple(o + f * R * 0.80 + (0, 0, 0.30 * R)), f"head{i}")
    b("wash0", (-1.02, 0.26, 1.62), "base")
    b("wash1", (-1.02, -0.20, 1.60), "base")
    b("tip", (0, 0, 1.2), "base")

    # the hill they stand on
    c = Clay(0.022)
    c.ball((-0.42, 0, 0.10), (0.84, 0.78, 0.64), k=0.10, bone="base", tag="e")
    for x, y, r, h in ((0.52, 0.60, 0.58, 0.24), (-0.64, 0.92, 0.46, 0.22)):
        c.ball((x, y, 0.0), (r, r, h), k=0.08, bone="base", tag="e", sides=True)
    for k, (x, y, s, h) in enumerate(((1.10, 0.12, 0.20, 0.13), (1.06, 1.02, 0.20, 0.15), (0.12, 1.26, 0.22, 0.17), (-1.16, 0.44, 0.22, 0.26), (-1.24, 1.02, 0.15, 0.13), (0.20, 0.20, 0.20, 0.30))):
        c.stone((x, y, h * 0.35), (s, s, h), 260 + k, k=0.02, bone="base", tag="s", sides=True)
    c.fire()

    def earth(t):
        d = rock(12, 0.58)(t)
        r_ = np.min([np.hypot(t.P[:, 0] - x, np.abs(t.P[:, 1]) - y) / r for x, y, r in ((-0.42, 0, 0.80), (0.52, 0.60, 0.50), (-0.64, 0.92, 0.40))], axis=0)
        n = paint.noise(t.P, 0.25, 2, 8)
        e = mix(tile("#4a3526", t.n), tile("#6e543c", t.n), step(0.42, 0.52, n + 0.3 * t.N[:, 2]))
        e = mix(e, tile("#454a2a", t.n), step(0.60, 0.65, paint.noise(t.P, 0.30, 2, 19)) * step(0.5, 0.7, t.N[:, 2]))
        d["col"] = mix(d["col"], e, step(1.02, 0.94, r_)).astype(np.float32)
        return d
    m.add(both(c.part(1100, [earth], off=0.004, regions=c.cuts).warp(low)))

    # roofs
    def scutes(i, o, f, s, R):
        pts = [(0, 0)] + [(0.47 * math.cos(a), 0.47 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]] + [(0.90 * math.cos(a), 0.90 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1] + 0.26]
        tree = cKDTree(np.array(pts))

        def skin(t):
            q = t.P - o
            x, y = (q @ f) / R, (q @ s) / R
            d, k = tree.query(np.column_stack([x, y]), k=2)
            wall = d[:, 1] - d[:, 0]
            who = k[:, 0]
            T = lambda c_: tile(c_, t.n)
            tone = ("#54492e", "#5c4430", "#4f4a34", "#574a38", "#50402e")[i]
            light = ("#7d7048", "#86684a", "#767052", "#806e54", "#775f44")[i]
            a = mix(T(tone), T(light), step(0.10, 0.16, wall))
            a = mix(a, T("#9a8c64"), step(0.30, 0.36, wall) * 0.6)
            ring = step(0.5, 0.8, np.abs(np.sin(wall * 42)))
            a = a * (1 - 0.14 * ring)[:, None]
            dye = np.isin(who, (1, 3, 5) if i == 0 else ((0,) if i in (1, 2) else ())).astype(np.float32) * step(0.10, 0.13, wall)
            a = mix(a, tile((0.46, 0.45, 0.47), t.n) * (1 - 0.10 * ring)[:, None], dye)
            a = mix(a, T("#2c241c"), step(0.055, 0.030, wall))
            rim = step(1.01, 1.03, np.hypot(x, y))
            a = mix(a, T("#a8987a"), rim)
            dye = dye * (1 - rim) * step(0.055, 0.075, wall)
            a = mix(a, T("#454a2a"), step(0.66, 0.70, paint.noise(t.P, 0.22, 2, 40 + i)) * (1 - dye) * step(0.3, 0.5, t.N[:, 2]))
            under = t.q[:, 2] < -0.5
            a = np.where(under[:, None], rgb("#2a1f1a"), a)
            e = paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.6)
            e["team"] = np.where(under, 0, dye).astype(np.float32)
            e["h"] += 0.022 * step(0.02, 0.14, wall)
            return e
        return skin
    for i in range(5):
        o, f, s, R = place(i)

        def dome(u, v, o=o, f=f, s=s, R=R, i=i):
            a = 2 * np.pi * u
            r = np.interp(v, (0, 0.80, 1), (0.003, 1.0, 1.14)) * (1 + 0.025 * np.cos(12 * a) * step(0.80, 1.0, v))
            z = 0.74 * np.sqrt(np.clip(1 - np.minimum(r, 1) ** 2, 0, 1)) - 0.10 * np.clip((v - 0.80) / 0.2, 0, 1)
            return o + (f * (r * np.cos(a))[..., None] + s * (r * 0.94 * np.sin(a))[..., None] + np.array((0, 0, 1.0)) * z[..., None]) * R
        m.add(sheet(lambda u, v, d=dome: d(u, 1 - v), (20 if i == 0 else 15, 7 if i == 0 else 5), (150, 90) if i == 0 else (110, 60), 0.045 * (R / 0.5), scutes(i, o, f, s, R)).on(f"roof{i}").set(ghost=True, dens=1.0))

    # who lives there
    for i in WHO:
        o, f, s, R = place(i)
        z = np.array((0, 0, 1.0))
        k = R / 0.74 * (1.0 if i == 0 else 1.16)
        H = o + f * R * 0.62 + z * 0.14 * R
        W = lambda x, y, h, H=H, f=f, s=s, k=k: H + (f * x + s * y + z * h) * k

        def skin(t, H=H, f=f, s=s, k=k):
            q = t.P - H
            x, y, h = (q @ f) / k, (q @ s) / k, q[:, 2] / k
            a = mix(tile("#54452f", t.n), tile("#7a6748", t.n), step(-0.05, 0.05, h + 0.02 * np.sin(x * 40 + y * 30)))
            a = mix(a, tile("#9a8660", t.n), step(0.13, 0.17, h))
            a = mix(a, tile("#3d3226", t.n), step(0.64, 0.69, paint.noise(t.P, 0.09, 1, 4)) * step(0.05, 0.1, h))
            return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.4)
        bone_ = lambda t: paint.plain(t, mix(tile("#8d7e66", t.n), tile("#c9bda2", t.n), step(-0.1, 0.35, t.N[:, 2])), 0.85, 0.0, 0.0, edgy=0.8)
        m.add(limb([W(-0.52, 0, -0.10), W(-0.25, 0, -0.06), W(0.02, 0, 0.0)], [0.165 * k, 0.155 * k, 0.150 * k], (9, 5), (34, 40), skin, up=tuple(s)).on(f"neck{i}").set(ghost=True))
        g = globe((0.215 * k, 0.190 * k, 0.165 * k), (13, 9), (46, 34), skin).basis(tuple(f), tuple(s), (0, 0, 1), tuple(W(0.08, 0, 0.03)))
        m.add(g.on(f"head{i}").set(ghost=True, dens=1.4))
        m.add(horn([W(0.20, 0, 0.055), W(0.34, 0, 0.045), W(0.405, 0, -0.015), W(0.390, 0, -0.085)], 0.115 * k, bone_, (8, 6), (30, 36), flat=0.9, blunt=2.0).on(f"head{i}").set(dens=1.3))
        m.add(horn([W(0.14, 0, -0.085), W(0.27, 0, -0.095), W(0.345, 0, -0.085)], 0.095 * k, bone_, (7, 4), (24, 24), flat=0.6, blunt=2.5).on(f"jaw{i}"))
        for d in (1, -1):
            at = W(0.155, 0.125 * d, 0.130)

            def eye(t, at=at, f=f, s=s, k=k, d=d):
                q = (t.P - at) / (0.062 * k)
                x, y, h = q @ f, q @ s, q[:, 2]
                e = np.hypot(y - 0.28 * d, h - 0.10) + 9 * (x < 0)
                a = mix(tile("#e0d6b4", t.n), tile("#c98a34", t.n), step(0.66, 0.58, e))
                a = mix(a, tile("#16100f", t.n), step(0.38, 0.30, e))
                return paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
            m.add(globe((0.062 * k, 0.062 * k, 0.062 * k), (9, 6), (34, 24), eye).move(*at).on(f"head{i}").set(ghost=True, dens=2.2))
            m.add(globe((0.074 * k, 0.070 * k, 0.040 * k), (8, 5), (24, 14), skin).move(*(at + (0, 0, 0.050 * k) - f * 0.012 * k)).on(f"lid{i}").set(ghost=True))

    # the washing
    for y in (0.56, -0.52):
        m.add(horn([(-0.98, y, 0.10), (-1.10, y * 1.06, 0.70), (-1.10, y * 1.02, 1.25), (-1.00, y * 0.98, 1.74)], 0.085, ivory(1.7), (7, 7), (26, 70), blunt=2.6).on("base"))
    L = np.array([(-1.02, 0.55, 1.66), (-1.02, 0.02, 1.57), (-1.02, -0.51, 1.66)])
    m.add(limb(L, [0.014] * 3, (4, 8), (10, 60), wood()).on("base"))
    for i, (y, w, l) in enumerate(((0.26, 0.15, 0.42), (-0.20, 0.17, 0.34))):
        def rag(u, v, y=y, w=w, l=l, i=i):
            yy = y + (u - 0.5) * 2 * w
            top = np.interp(yy, (-0.51, 0.02, 0.55), (1.66, 1.575, 1.66))
            return np.stack([-1.02 + 0.03 * np.sin(u * 7 + v * 3), yy, top - l * v - 0.02 * np.sin(u * np.pi * 3) * v], -1)
        m.add(sheet(lambda u, v, r=rag: r(1 - u, v), (4, 4), (34, 40), 0.011, dyed(0.14 if i else 0.0)).on(f"wash{i}").set(ghost=True))
    warren_moves.clips(m)
    m.build(textures)
    return m
