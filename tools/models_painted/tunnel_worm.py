"""The Rhino Cavern: a hill of slates like the back of him who lives in it, for it was made to measure. He sleeps in the door, as he does
not fit through it to the end; on his horn lives a small bird and makes remarks. Blanket and ribbon are the owner's."""
import math

import tunnel_worm_moves
from beasts_brush import flames, furrows, strands, tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *

HORN = np.array([(1.08, 0, 0.42), (1.24, 0, 0.66), (1.30, 0, 0.98), (1.20, 0, 1.32)])
BIRD = np.array((1.215, 0.0, 1.345))
EYE = np.array((0.80, 0.265, 0.52))


def tunnel_worm(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import limb, loft
    m = Facing("tunnel_worm", "beasts")
    b = m.bone
    b("hill", (0, 0, 0))
    b("roof", (-0.30, 0, 0.8), "hill")
    b("him", (0.30, 0, 0.30), "hill")
    b("jaw", (0.62, 0, 0.22), "him")
    b("lid", (0.80, 0, 0.56), "him")
    b("ear.L", (0.50, 0.24, 0.72), "him")
    b("steam", (1.22, 0, 0.24), "him")
    b("blanket", (0.25, 0, 0.9), "him")
    b("bird", tuple(BIRD), "him")
    b("bhead", tuple(BIRD + (0.03, 0, 0.09)), "bird")
    b("bwing.L", tuple(BIRD + (0, 0.05, 0.06)), "bird")
    b("btail", tuple(BIRD + (-0.06, 0, 0.03)), "bird")
    b("tip", (1.0, 0, 1.0), "hill")

    # the hill
    c = Clay(0.021)
    c.ball((-0.42, 0, 0.30), (0.98, 1.16, 1.12), k=0.06, bone="hill", tag="h")
    for k, (x, y, z, s, h) in enumerate(((0.52, 0.96, 0.10, 0.40, 0.52), (0.30, 0.72, 0.85, 0.40, 0.40), (0.22, 0.26, 1.24, 0.40, 0.28), (-0.05, 1.22, 0.05, 0.28, 0.36), (-0.62, 1.16, 0.08, 0.32, 0.40), (-1.10, 0.72, 0.08, 0.36, 0.44), (-1.24, 0.22, 0.05, 0.24, 0.34), (0.95, 1.06, 0.02, 0.24, 0.22))):
        c.stone((x, y, z), (s, s, h), 170 + k, k=0.025, bone="hill", tag="s", sides=True)
    c.tube([(-0.30, 0, 0.42), (1.20, 0, 0.42)], [(0.56, 0.60), (0.64, 0.68)], k=0.05, bone="hill", cut=True)
    c.fire()

    def stone(t):
        d = rock(6, 0.68)(t)
        y, z = np.abs(t.P[:, 1]), t.P[:, 2]
        hole = step(1.06, 0.98, np.hypot(y / 0.62, (z - 0.42) / 0.66)) * step(-0.4, -0.2, t.P[:, 0])
        d["col"] = mix(d["col"], tile("#171010", t.n), hole).astype(np.float32)
        return d
    m.add(both(c.part(1500, [stone], off=0.004, regions=c.cuts).warp(low)))

    # slates over it, as on his own back
    def slate(seed):
        def s(t):
            u, v = t.q[:, 0], t.q[:, 1]
            v = (v - v.min()) / np.ptp(v)
            line = v + 0.04 * np.sin(u * 13 + seed)
            a = mix(tile("#2f2a29", t.n), tile("#4d4540", t.n), step(0.20, 0.25, line))
            a = mix(a, tile("#695f54", t.n), step(0.52, 0.57, line))
            groove = np.maximum(step(0.018, 0.006, np.abs(line - 0.225)), step(0.018, 0.006, np.abs(line - 0.545)))
            a = a * (1 - 0.35 * groove)[:, None]
            a = mix(a, tile("#96866f", t.n), step(0.92, 0.95, v + 0.02 * np.sin(u * 31)))
            a = mix(a, tile("#57503a", t.n), step(0.67, 0.71, paint.noise(t.P, 0.22, 2, 30 + seed)) * step(0.3, 0.5, t.N[:, 2]))
            return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.8)
        return s
    MID = np.array((-0.42, 0, 0.30))
    for i, (x0, wide, high) in enumerate(((0.44, 0.94, 1.02), (0.10, 1.13, 1.20), (-0.28, 1.24, 1.26), (-0.68, 1.18, 1.18), (-1.02, 0.92, 0.98))):
        def plate(u, v, x0=x0, wide=wide, high=high, i=i):
            a = (u - 0.5) * 2 * 1.22
            k = np.abs(a) / 1.22
            x = x0 + 0.16 - 0.50 * v * (1 - 0.35 * k ** 3) - 0.10 * k ** 2 - 0.02 * np.sin(a * 5 + i)
            grow = 1 + 0.045 * v + 0.012 * np.sin(a * 7 + i * 2)
            return np.stack([x, np.sin(a) * wide * grow, 0.34 + np.cos(a) * (high - 0.02) * grow - 0.16 * np.clip(-(x + 0.55), 0, 1)], -1)
        m.add(sheet(plate, (13, 4), (130, 46), 0.045, slate(i)).on("roof").set(ghost=True, dens=0.9))
    for i, (x, h) in enumerate(((0.18, 0.34), (-0.20, 0.44), (-0.60, 0.40), (-0.96, 0.30))):
        z = (1.50, 1.58, 1.50, 1.26)[i]
        m.add(horn([(x, 0, z - 0.10), (x - 0.06, 0, z + h * 0.5), (x - 0.20, 0, z + h)], 0.115, ivory(h + 0.15), (8, 6), (30, 40), blunt=2.2).on("roof"))
    m.add(both(horn([(0.84, 0.86, 0.02), (0.98, 0.94, 0.46), (0.96, 0.80, 0.92), (0.86, 0.44, 1.22)], 0.125, ivory(1.5), (9, 9), (34, 80), blunt=2.4).on("hill")))

    # he
    h = Clay(0.011)
    f = (-1, 0, 0)
    h.tube([(0.10, 0, 0.44), (0.45, 0, 0.44), (0.72, 0, 0.40)], [(0.44, 0.40), (0.38, 0.35), (0.30, 0.27)], k=0.05, bone="him", flow=f, tag="k")
    h.tube([(0.70, 0, 0.38), (0.95, 0, 0.31), (1.16, 0, 0.26)], [(0.27, 0.23), (0.225, 0.185), (0.205, 0.160)], k=0.05, bone="him", flow=f, tag="k")
    h.ball((1.10, 0, 0.38), (0.15, 0.14, 0.11), k=0.05, bone="him", flow=f, tag="k")
    h.tube([(0.98, 0.14, 0.44), (0.80, 0.24, 0.60), (0.62, 0.26, 0.66)], [(0.045, 0.045), (0.060, 0.055), (0.050, 0.050)], k=0.04, bone="him", flow=f, tag="k", sides=True)
    h.ball((0.86, 0.19, 0.28), (0.15, 0.09, 0.12), k=0.04, bone="him", flow=f, tag="k", sides=True)
    h.ball((1.27, 0.095, 0.29), (0.045, 0.035, 0.030), k=0.015, bone="him", cut=True, sides=True)
    h.ball(EYE + np.array((0.01, 0.03, 0.0)), (0.060, 0.045, 0.045), k=0.015, bone="him", cut=True, sides=True)
    h.tube([(0.70, 0, 0.13), (1.34, 0, 0.145)], [(0.34, 0.022), (0.30, 0.018)], k=0.015, bone="him", cut=True)
    h.fire()
    line = furrows(h, 0.02, ("k",))

    def hide(t):
        q = t.P * np.where(t.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        x, y, z = q.T
        T = lambda k: tile(k, t.n)
        n = paint.noise(t.P, 0.25, 2, 4)
        a = mix(T("#3b3333"), T("#5a4e49"), step(-0.05, 0.12, t.N[:, 2] + 0.4 * (n - 0.5)))
        a = mix(a, T("#7c6c60"), step(0.55, 0.68, t.N[:, 2] + 0.2 * (n - 0.5)) * step(0.55, 0.7, x))
        wr = np.maximum(step(0.16, 0.06, np.abs(np.sin(x * 15 + 1.5 * np.sin(y * 7)))) * step(0.66, 0.55, x), step(0.14, 0.05, np.abs(np.sin(x * 24 + 3 * z))) * step(1.00, 1.06, x) * step(0.34, 0.38, z))
        a = mix(a, T("#2a2325"), wr * 0.7)
        a = mix(a, T("#6a4540"), step(0.165, 0.150, z) * step(0.68, 0.72, x))
        a = mix(a, T("#1d1617"), step(0.075, 0.055, np.linalg.norm((q - EYE) * (1, 0.8, 1.2), axis=1)))
        a = mix(a, T("#1d1617"), step(0.060, 0.045, np.linalg.norm(q - (1.285, 0.095, 0.29), axis=1)))
        a = a * (1 - 0.3 * line(t.P))[:, None]
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.6)
    m.add(both(h.part(1150, [hide], off=0.003, regions=h.cuts)))

    def chin(u, v):
        x = 0.62 + 0.66 * v
        w = np.interp(v, (0, 0.5, 0.85, 1), (0.24, 0.185, 0.165, 0.10))
        a = 2 * np.pi * u
        return np.stack([x + 0 * u, w * np.cos(a), 0.085 + 0.062 * np.sin(a) * np.interp(v, (0, 0.9, 1), (1, 1, 0.6))], -1)
    m.add(loft(chin, (10, 6), (40, 40), hide).on("jaw").set(ghost=True, soft=60))

    def iris(t, at=EYE):
        q = (t.P * np.where(t.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1)) - at) / 0.05
        a = mix(tile("#d8a050", t.n), tile("#1a1112", t.n), step(0.50, 0.38, np.hypot(q[:, 0] - 0.1, q[:, 2])))
        a = mix(a, tile("#fff4d8", t.n), step(0.28, 0.18, np.hypot(q[:, 0] - 0.35, q[:, 2] - 0.35)))
        d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.15
        return d
    m.add(both(globe((0.055, 0.050, 0.050), (9, 6), (28, 20), iris).move(*EYE).on("him").set(ghost=True, dens=2.0)))
    m.add(both(globe((0.066, 0.050, 0.048), (8, 5), (24, 16), hide).move(*(EYE + (0.0, 0.016, 0.042))).on("lid").set(ghost=True)))
    m.add(both(horn([(0.50, 0.25, 0.70), (0.44, 0.36, 0.86), (0.40, 0.40, 0.97)], 0.085, hide, (7, 5), (24, 24), flat=0.55, blunt=2.0).on("ear.L")))
    m.add(horn(HORN, 0.150, ivory(1.05, "#3a2e2a"), (11, 11), (40, 100), rings=0.006, blunt=2.0).on("him").set(dens=1.3), horn([(0.84, 0, 0.56), (0.92, 0, 0.72), (0.90, 0, 0.88)], 0.090, ivory(0.36, "#3a2e2a"), (8, 5), (30, 30), blunt=2.0).on("him"))
    for s in (1, -1):      # his toes stand under his chin
        for k in range(3):
            m.add(globe((0.085, 0.060, 0.060), (7, 5), (20, 14), lambda t: paint.plain(t, mix(tile("#6a5c4e", t.n), tile("#a8987e", t.n), step(0.1, 0.4, t.N[:, 2])), 0.8, 0.0, 0.0, edgy=0.5)).move(0.86 - 0.02 * abs(k - 1), s * (0.40 + 0.105 * (k - 1)), 0.05).on("hill"))

    # his mane, and the blanket he was given
    rows = []
    for k in range(5):
        a = k * 0.38
        o = np.array((0.35, math.sin(a), math.cos(a)))
        rows.append(((0.50, 0.37 * math.sin(a), 0.44 + 0.345 * math.cos(a)), (-0.55, 0.9 * math.sin(a), 0.75 * math.cos(a) + 0.05), 0.36, 0.20, tuple(o), "him"))
    m.add(flames(rows, strands("#5c4030", tip=1.8, root=0.45), "mane", hook=0.12, side=0))

    def cover(u, v):
        a = (u - 0.5) * 2 * 1.75
        k = np.abs(a) / 1.75
        x = 0.58 - 0.62 * v + 0.05 * np.sin(a * 4) * (1 - v)
        r = 0.455 + 0.05 * v + 0.012 * np.sin(a * 9 + v * 5)
        return np.stack([x, np.sin(a) * r * 1.06, np.maximum(0.46 + np.cos(a) * r - 0.02 * k, 0.06)], -1)

    def quilt(t):
        """Every other patch is the owner's, the rest what was there."""
        d = dyed()(t)
        u, v = ((t.q[:, i] - t.q[:, i].min()) / np.ptp(t.q[:, i]) for i in (0, 1))
        i, j = np.floor(u * 7 - 1e-6), np.floor(v * 4 - 1e-6)
        edge = np.minimum(np.abs(u * 7 - np.round(u * 7)) / 7 * 1.9, np.abs(v * 4 - np.round(v * 4)) / 4 * 0.8)
        own = ((i + j) % 2 == 1).astype(np.float32)
        tone = np.stack([rgb(c) for c in ("#6e5a42", "#85704e", "#5a4a40")])[((i * 2 + j) % 3).astype(int)]
        d["col"] = mix(d["col"], tone, own)
        stitch = step(0.030, 0.022, edge) * step(0.008, 0.014, edge) * step(-0.1, 0.2, np.sin((u * 1.9 + v * 0.8) * 130))
        d["col"] = mix(d["col"], tile("#c4b086", t.n), stitch).astype(np.float32)
        d["team"] = ((1 - own) * (1 - stitch)).astype(np.float32)
        d["h"] -= 0.006 * step(0.012, 0.0, edge)
        return d
    m.add(sheet(lambda u, v: cover(1 - u, v), (15, 5), (120, 50), 0.022, quilt).on("blanket").set(ghost=True))
    def thrown(u, v):
        """A second one, over the roof: he was cold, and it was no use inside."""
        a = (u - 0.5) * 2 * (0.80 + 0.06 * np.sin(v * 5)) - 0.10
        x = 0.06 - 0.74 * v + 0.05 * np.sin(a * 6) * v + 0.06 * a
        wide = np.interp(-x, (-0.44, -0.10, 0.28, 0.68, 1.02), (0.94, 1.13, 1.24, 1.18, 0.92)) * 1.075
        high = np.interp(-x, (-0.44, -0.10, 0.28, 0.68, 1.02), (1.02, 1.20, 1.26, 1.18, 0.98)) * 1.075
        return np.stack([x, np.sin(a) * wide, 0.345 + np.cos(a) * high - 0.16 * np.clip(-(x + 0.55), 0, 1) + 0.010 * np.sin(a * 17) * np.sin(v * 9)], -1)
    m.add(sheet(lambda u, v: thrown(1 - u, v), (13, 6), (120, 70), 0.022, quilt).on("roof").set(ghost=True))
    at = spline(HORN, np.array([0.34, 0.50]))
    m.add(limb([at[0], (at[0] + at[1]) / 2 + (0.01, 0, 0), at[1]], [0.140, 0.136, 0.118], (10, 4), (36, 30), dyed(), up=(0, 1, 0)).on("him").set(ghost=True))

    def tail_(s):
        def fn(u, v):
            w = 0.040 + 0.030 * v
            cut = 0.05 * np.abs((u - 0.5) * 2) * step(0.8, 1, v)
            return np.stack([1.17 + 0.03 * np.sin(v * 5 + s), s * (0.12 + 0.14 * v), 0.78 - 0.26 * v - cut + (u - 0.5) * 2 * w * 0.6], -1) + np.array((1.0, 0, 0)) * ((u - 0.5) * 2 * w * 0.5)[..., None]
        return fn
    m.add(both(sheet(tail_(1), (2, 5), (18, 40), 0.011, dyed()).on("him").set(ghost=True)))

    # the bird
    B = lambda *p: BIRD + np.array(p)

    def down(t):
        q = t.P - BIRD
        a = mix(tile("#4a3c34", t.n), tile("#7c6450", t.n), step(-0.1, 0.3, t.N[:, 2]))
        a = mix(a, tile("#d8c8a4", t.n), step(0.02, 0.05, q[:, 0]) * step(0.085, 0.06, q[:, 2]))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.3)
    dark = lambda t: paint.plain(t, tile("#1a1213", t.n), 0.4, 0.0, 0.0, edgy=0.0)
    red = lambda t: paint.plain(t, mix(tile("#a8642a", t.n), tile("#dc9a4a", t.n), step(0.0, 0.4, t.N[:, 2])), 0.6, 0.0, 0.0, edgy=0.3)
    m.add(globe((0.095, 0.075, 0.075), (10, 7), (30, 24), down).rot("y", -18).move(*B(0, 0, 0.045)).on("bird").set(ghost=True, dens=1.6))
    m.add(globe((0.062, 0.060, 0.058), (9, 6), (28, 20), down).move(*B(0.055, 0, 0.130)).on("bhead").set(ghost=True, dens=1.8), horn([B(0.10, 0, 0.128), B(0.165, 0, 0.112)], 0.026, red, (6, 3), (20, 16)).on("bhead"))
    m.add(both(globe((0.014, 0.010, 0.014), (6, 4), (14, 10), dark).move(*B(0.088, 0.046, 0.145)).on("bhead").set(dens=1.5)))
    m.add(both(horn([B(0.045, 0.066, 0.065), B(-0.03, 0.086, 0.045), B(-0.11, 0.070, 0.020)], 0.050, lambda t: paint.plain(t, mix(tile("#3a2e2a", t.n), tile("#6a5444", t.n), step(0.0, 0.4, t.N[:, 2])), 0.9, 0.0, 0.0, edgy=0.5), (5, 5), (20, 24), flat=0.35, blunt=3.0).on("bwing.L")))
    m.add(horn([B(-0.07, 0, 0.035), B(-0.15, 0, 0.030), B(-0.21, 0, 0.045)], 0.034, lambda t: paint.plain(t, tile("#4a3a30", t.n), 0.9, 0.0, 0.0, edgy=0.5), (5, 4), (18, 20), flat=0.4, blunt=5.0).on("btail"))
    m.add(both(limb([B(0.0, 0.025, -0.01), B(0.005, 0.03, -0.055)], [0.009, 0.009], (4, 3), (10, 12), red, up=(1, 0, 0)).on("bird")))
    swell(m, {"bird": 1.35, **{k: (1.35, "bird") for k in ("bhead", "btail", "bwing.L", "bwing.R")}})
    tunnel_worm_moves.clips(m)
    m.build(textures)
    return m
