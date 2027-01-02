"""The Gnawer: what becomes of an Ore Beetle that has found a good place and means to stay. It squats behind its crystals on four rooted
feet and reaches over between them with a nose that bores by itself. The blaze down its back is the owner's, as it always was."""
import math

import gnawer_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from brush import *

BODY, R = np.array((-0.36, 0.0, 0.66)), np.array((0.40, 0.47, 0.43))
HEAD = np.array((0.02, 0.0, 0.84))
NOSE = np.array([(0.09, 0, 0.86), (0.27, 0, 0.98), (0.44, 0, 0.90), (0.50, 0, 0.66), (0.51, 0, 0.46)])
EYE = np.array((0.095, 0.135, 0.915))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def gnawer(textures=True):
    from beasts_kit import Facing, horn
    from shapes import lathe, limb
    m = Facing("gnawer", "beasts")
    b = m.bone
    b("feet", (0, 0, 0))
    b("body", (-0.30, 0, 0.30), "feet")
    b("case.L", (-0.06, 0.03, 0.92), "body")
    b("head", (-0.04, 0, 0.80), "body")
    b("lid.L", tuple(EYE), "head")
    b("horn.L", (0.06, 0.07, 0.98), "head")
    b("nose", (0.12, 0, 0.88), "head")
    b("nose2", (0.46, 0, 0.84), "nose")
    b("bit", (0.51, 0, 0.44), "nose2")
    b("spark", (0.50, 0, 0.16), "feet")
    b("tip", (-0.3, 0, 1.0), "feet")

    # belly, banded
    def belly(t):
        k = np.abs(np.sin(t.P[:, 2] * 24))
        a = mix(tile("#6b4a38", t.n), tile("#a5815f", t.n), step(0.25, 0.45, k))
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.4)
    m.add(globe(tuple(R * 0.95), (16, 11), (70, 50), belly).move(*BODY).on("body"))

    # wing cases: two halves of a dome, a seam between them
    def case(u, v):
        a = np.radians(4 + 88 * u)                      # from the seam down the side
        e = math.pi * (0.10 + 0.86 * v)                 # from the shoulder to the tail
        r = R * 1.07
        return BODY + np.stack([np.cos(e) * r[0] - 0.01, np.sin(e) * np.sin(a) * r[1] * 1.02 + 0.006, np.sin(e) * np.cos(a) * r[2] * 1.06 + 0.02], -1)

    def lacquer(t):
        P = (fold(t.P) - BODY) / R
        v = np.clip(0.5 - 0.47 * P[:, 0], 0, 1)
        y = P[:, 1]
        a = mix(tile("#2a1f24", t.n), tile("#3d2d30", t.n), step(0.10, 0.20, P[:, 2] + 0.05 * np.sin(P[:, 0] * 7)))
        a = mix(a, tile("#64504c", t.n), step(0.70, 0.78, P[:, 2] - 0.25 * y))
        edge = 0.44 * np.clip(1 - np.clip((v - 0.20) / 0.70, 0, 1) ** 1.8, 0, 1)
        team = step(0.012, -0.012, y - edge) * step(0.030, 0.045, y)
        rim = step(0.040, 0.030, np.abs(y - edge - 0.040)) * step(0.97, 0.90, v)
        a = mix(a, tile("#d3c09a", t.n), rim)
        a = mix(a, tile((0.47, 0.46, 0.48), t.n) * (1 - 0.20 * step(0.50, 0.56, v))[:, None], team)
        a = mix(a, tile("#21171a", t.n), step(0.030, 0.018, y))
        under = t.q[:, 2] < -0.5
        d = paint.plain(t, np.where(under[:, None], rgb("#2a1d1e"), a), 0.75, 0.0, 0.0, edgy=0.7)
        d["team"] = np.where(under, 0, team * (1 - rim)).astype(np.float32)
        return d
    m.add(both(sheet(case, (9, 11), (80, 90), 0.030, lacquer).on("case.L").set(dens=1.2)))

    # head, eyes, the two bent feelers such a one has
    def face(t):
        q = (fold(t.P) - HEAD) / 0.17
        a = mix(tile("#5b3a31", t.n), tile("#8e5f48", t.n), step(-0.10, 0.10, q[:, 2]))
        a = mix(a, tile("#b98a63", t.n), step(0.62, 0.72, q[:, 2] + 0.2 * q[:, 0]))
        return paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.3)
    m.add(globe((0.165, 0.175, 0.160), (14, 10), (56, 44), face).move(*HEAD).on("head").set(dens=1.3))

    def eye(t):
        q = (fold(t.P) - EYE) / 0.066
        g = q @ norm(np.array([[0.80, 0.42, 0.42]]))[0]
        a = mix(tile("#d8c08a", t.n), tile("#f0dfb0", t.n), step(0.0, 0.3, q[:, 2]))
        a = mix(a, tile("#1a1113", t.n), step(0.72, 0.80, g))
        a = mix(a, tile("#fffbe8", t.n), step(0.34, 0.24, np.linalg.norm(q - (0.62, 0.20, 0.74), axis=1)))
        d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.25 * step(0.80, 0.72, g)).astype(np.float32)
        return d
    m.add(both(globe((0.066, 0.066, 0.066), (11, 8), (40, 30), eye).move(*EYE).on("head").set(ghost=True, dens=2.0)))
    lid = globe((0.073, 0.073, 0.073), (11, 8), (40, 30), face)
    m.add(both(lid.scale(1, 1, 0.62).move(*(EYE + (-0.010, 0, 0.040))).on("lid.L").set(ghost=True, dens=1.2)))
    feel = lambda t: paint.plain(t, tile("#4a302a", t.n), 0.8, 0.0, 0.0, edgy=0.5)
    F = [(0.05, 0.075, 0.97), (0.10, 0.20, 1.13), (0.15, 0.24, 1.16), (0.28, 0.27, 1.08)]
    m.add(both(limb(F, [0.019, 0.016, 0.017, 0.016], (6, 7), (18, 40), feel).on("horn.L").set(ghost=True), globe((0.046, 0.034, 0.034), (8, 6), (24, 18), lambda t: paint.plain(t, tile("#c08a58", t.n), 0.8, 0.0, 0.0, edgy=0.4)).move(0.305, 0.274, 1.065).on("horn.L").set(ghost=True)))

    # the nose: bands of horn down to the bit, which turns
    def hide(t):
        s = t.q[:, 0]
        k = np.abs(np.sin(s * 30))
        a = mix(tile("#6a4334", t.n), tile("#a87452", t.n), step(0.22, 0.42, k))
        a = mix(a, tile("#c99a70", t.n), step(0.60, 0.75, k) * step(0.1, 0.5, t.N[:, 2] + 0.5 * t.N[:, 0]))
        return paint.plain(t, a, 0.75, 0.0, 0.0, edgy=0.4)
    nose = limb(NOSE, [0.105, 0.092, 0.086, 0.080, 0.090], (13, 15), (60, 130), hide, up=(0, 1, 0), bump=lambda u, v: 0.007 * np.abs(np.sin(v * 21)))

    def bends(P):
        k = step(0.30, 0.48, P[:, 0] + 0.35 * np.maximum(0, 0.86 - P[:, 2]))
        h = step(0.16, 0.06, P[:, 0])
        return {"head": h, "nose": (1 - h) * (1 - k), "nose2": (1 - h) * k}
    nose.bone = bends
    m.add(nose.set(ghost=True, dens=1.3))

    def screw(t):
        a_ = np.arctan2(t.P[:, 1], t.P[:, 0] - 0.51)
        w = np.sin(a_ * 2 + t.P[:, 2] * 34)
        a = mix(tile("#8d7a5e", t.n), tile("#d6c8a8", t.n), step(-0.15, 0.10, w))
        a = mix(a, tile("#5a4636", t.n), step(-0.75, -0.90, w))
        return paint.plain(t, a, 0.6, 0.0, 0.0, edgy=0.9)
    m.add(lathe([(0.02, 0.0), (0.06, 0.020), (0.22, 0.072), (0.36, 0.112), (0.45, 0.128), (0.49, 0.110), (0.50, 0.0)], 14, 70, screw, 0.006, "z").move(0.51, 0, 0).on("bit").set(ghost=True, dens=1.5))

    # four legs; where they stand they have taken root
    def leg(t):
        s = t.q[:, 0]
        a = mix(tile("#33262a", t.n), tile("#5d463e", t.n), step(-0.2, 0.25, t.N[:, 2] + 0.15 * np.sin(s * 20)))
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.6)
    for A, K, E in (((-0.16, 0.34, 0.50), (0.00, 0.68, 0.62), (0.16, 0.90, 0.0)), ((-0.46, 0.36, 0.46), (-0.44, 0.71, 0.50), (-0.42, 0.93, 0.0))):
        A, K, E = (np.array(x) for x in (A, K, E))
        m.add(both(limb([A, A * 0.45 + K * 0.55 + (0, 0, 0.05), K], [0.095, 0.115, 0.078], (9, 5), (34, 40), leg).on(lambda P, A=A, K=K: (lambda k: {"body": 1 - k, "feet": k})(step(0.25, 1.0, (fold(P) - A) @ (K - A) / ((K - A) @ (K - A))))).set(ghost=True),
                   limb([K, K * 0.45 + E * 0.55 + (0, 0.02, 0), E + (0, 0, 0.02)], [0.082, 0.064, 0.080], (9, 5), (34, 44), leg).on("feet").set(ghost=True),
                   globe((0.086, 0.086, 0.086), (9, 6), (26, 20), leg).move(*K).on("feet").set(ghost=True)))
        for d in ((0.13, 0.03), (-0.03, 0.10), (-0.10, -0.06)):
            m.add(both(horn([E + (0, 0, 0.055), E + (d[0] * 0.55, d[1] * 0.55, 0.045), E + (d[0], d[1], 0.0)], 0.042, leg, (6, 4), (16, 24), blunt=2.5).on("feet")))
    gnawer_moves.clips(m)
    m.build(textures)
    return m
