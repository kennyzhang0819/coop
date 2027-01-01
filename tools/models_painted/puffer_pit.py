"""The Puffer Pit: here they learn to fill themselves. One sits at the end of a gut, at the other end is a bellows of hide and ribs, and on
the bellows a toad, who jumps. The stripes of the bellows, the mat and his belt are the owner's."""
import math

import puffer_pit_moves
from beasts_brush import flames, glare, strands, tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *
from scipy.spatial import cKDTree

PUFF, PR = np.array((-0.30, 0.26, 0.66)), np.array((0.50, 0.48, 0.47))
HINGE = np.array((0.12, -0.62, 0.20))      # the bellows: hinged at the gut's end, open toward the gate
LONG, WIDE, OPEN = 1.02, 0.34, 25.0
TOAD = HINGE + (0.80, 0, 0.80 * math.tan(math.radians(OPEN)) + 0.05)
DOZE = ((0.62, 0.72, 0.30, 0.27), (-0.86, -0.56, 0.32, 0.29))


def puffer_pit(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import ball, limb, loft
    m = Facing("puffer_pit", "beasts")
    b = m.bone
    b("base", (0, 0, 0))
    b("mud", (0, 0, 0.14), "base")
    for i, (x, y) in enumerate(((0.10, 0.62), (-0.50, -0.34), (0.66, 0.20))):
        b(f"bubble{i}", (x, y, 0.15), "mud")
    b("fence", (0, 0, 0.2), "base")
    b("puff", tuple(PUFF - (0, 0, 0.40)), "base")
    b("phead", tuple(PUFF + (0.40, 0.04, 0.02)), "puff")
    b("pjaw", tuple(PUFF + (0.50, 0.04, -0.06)), "phead")
    for i, (x, y, z, r) in enumerate(DOZE):
        b(f"doze{i}", (x, y, z - r * 0.8), "base")
    b("gut0", tuple(HINGE + (-0.16, 0.02, 0.02)), "base")
    b("gut1", (-0.28, -0.44, 0.40), "base")
    b("steam", tuple(HINGE + (0.10, 0, 0.16)), "base")      # the game draws it, where the seam gives
    b("fold", tuple(HINGE), "base")
    b("board", tuple(HINGE), "base")
    b("toad", tuple(TOAD), "base")
    b("thead", tuple(TOAD + (0.06, 0, 0.16)), "toad")
    b("throat", tuple(TOAD + (0.14, 0, 0.10)), "thead")
    b("tl", tuple(TOAD + (-0.10, 0.15, 0.08)), "toad")
    b("tr", tuple(TOAD + (-0.10, -0.15, 0.08)), "toad")
    b("tip", tuple(PUFF), "base")

    # stones round it, tusks between them
    c = Clay(0.021)
    for k in range(6):
        a = math.pi * (k + 0.5) / 6
        s = (0.27, 0.30, 0.33, 0.32, 0.36, 0.34)[k]
        c.stone((1.16 * math.cos(a), 1.16 * math.sin(a), 0.14), (s, s, 0.24 + 0.05 * k * 0.5), 120 + k, k=0.02, bone="base", tag="s", sides=True)
    c.fire()
    m.add(both(c.part(1000, [rock(9, 0.60)], off=0.004, regions=c.cuts).warp(low)))
    for a, h in ((58, 0.95), (96, 1.10), (134, 1.22), (172, 1.28), (-148, 1.25), (-112, 1.05)):
        t = math.radians(a)
        o = np.array((math.cos(t), math.sin(t), 0))
        m.add(horn([o * 1.24 + (0, 0, 0.05), o * 1.36 + (0, 0, h * 0.45), o * 1.34 + (0, 0, h * 0.75), o * 1.14 + (0, 0, h * 1.15)], 0.105, ivory(1.3 * h), (7, 7), (26, 60), flat=0.85, blunt=2.5).on("fence").set(dens=0.8))

    # mud, warm, never quite still
    def mud(t):
        x, y = t.P[:, 0], t.P[:, 1]
        r = np.hypot(x, y)
        w = np.sin(np.hypot(x + 0.30, y - 0.26) * 22 + 0.8 * np.sin(np.arctan2(y - 0.26, x + 0.3) * 3))
        a = mix(tile("#3a3420", t.n), tile("#5a5228", t.n), step(0.95, 0.5, r))
        a = mix(a, tile("#7d7434", t.n), step(0.72, 0.92, w) * step(0.95, 0.75, r))
        return paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
    m.add(sheet(lambda u, v: np.stack([1.10 * v * np.cos(2 * np.pi * u), 1.10 * v * np.sin(2 * np.pi * u), 0.135 + 0 * u], -1), (20, 3), (110, 60), 0.02, mud).on("mud").set(ghost=True, dens=0.8))

    def gas(t):
        up = t.N[:, 2]
        a = mix(tile("#77752a", t.n), tile("#a9a548", t.n), step(-0.1, 0.35, up))
        a = mix(a, tile("#e8e4a8", t.n), step(0.84, 0.90, up + 0.15 * t.N[:, 0]))
        d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.18
        return d
    for i, (x, y, r) in enumerate(((0.10, 0.62, 0.11), (-0.50, -0.34, 0.09), (0.66, 0.20, 0.10))):
        m.add(globe((r, r, r * 0.85), (9, 6), (30, 20), gas).move(x, y, 0.15).on(f"bubble{i}").set(ghost=True))

    # pups that are too full
    def sac(mid, r):
        def s(t):
            q = (t.P - mid) / r
            a = mix(tile("#5f5d24", t.n), tile("#8c893a", t.n), step(-0.35, 0.05, q[:, 2] + 0.08 * np.sin(q[:, 0] * 6)))
            a = mix(a, tile("#b5b05c", t.n), step(0.45, 0.60, q[:, 2] + 0.06 * np.sin(q[:, 1] * 7)))
            v = np.abs(np.sin(q[:, 1] * 5 + 1.8 * np.sin(q[:, 0] * 4 + q[:, 2] * 3)))
            a = mix(a, tile("#5a4a26", t.n), step(0.10, 0.05, v) * 0.7)
            d = paint.plain(t, a, 0.5, 0.0, 0.0, edgy=0.0)
            d["emit"] = (0.12 + 0.12 * step(0.0, 0.6, q[:, 2])).astype(np.float32)
            return d
        return s

    def fur(t):
        a = mix(tile("#3a3130", t.n), tile("#62544c", t.n), step(-0.1, 0.15, t.N[:, 2] + 0.12 * np.sin(t.P[:, 0] * 40)))
        a = mix(a, tile("#8a7a6c", t.n), step(0.60, 0.72, t.N[:, 2]))
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.3)
    dark = lambda t: paint.plain(t, tile("#1c1415", t.n), 0.5, 0.0, 0.0, edgy=0.0)

    def pup(mid, r, bone, head, jaw, awake, yaw=0.0):
        mid, r = np.array(mid, float), np.array(r, float)
        k = r[0] / 0.50
        cy, sy = math.cos(yaw), math.sin(yaw)
        W = lambda x, y, z: mid + np.array((x * cy - y * sy, x * sy + y * cy, z)) * k
        out = [globe(tuple(r), (18, 12), (80, 56), sac(mid, r)).move(*mid).on(bone).set(ghost=True, dens=1.2)]
        for x in (0.16, -0.04, -0.24):      # his ribs, pushed apart
            h = math.sqrt(1 - (x / 0.50) ** 2)
            for s in (1, -1):
                out.append(horn([W(x, 0, 0.475 * h), W(x - 0.02, s * 0.36 * h, 0.35 * h), W(x - 0.03, s * 0.505 * h, 0.02), W(x - 0.02, s * 0.50 * h, -0.16)], 0.036 * k, ivory(0.9 * k), (5, 6), (18, 40), flat=0.7, blunt=3.0).on(bone))
        for x, y in ((0.22, 0.26), (-0.24, 0.26)):
            for s in (1, -1):
                out.append(limb([W(x, y * s, -0.36), W(x + 0.02, y * 1.15 * s, -0.46), W(x + 0.07, y * 1.2 * s, -0.50)], [0.070 * k, 0.062 * k, 0.050 * k], (6, 4), (18, 18), fur).on(bone))
        out.append(globe((0.195 * k, 0.185 * k, 0.165 * k), (12, 8), (40, 30), fur).move(*W(0.46, 0.04, 0.05)).on(head).set(ghost=True, dens=1.3))
        out.append(horn([W(0.56, 0.04, 0.02), W(0.72, 0.04, -0.02), W(0.80, 0.04, -0.03)], 0.095 * k, fur, (8, 5), (28, 26), blunt=3.0).on(head).set(ghost=True))
        out.append(globe((0.036 * k, 0.044 * k, 0.034 * k), (7, 5), (20, 14), dark).move(*W(0.815, 0.04, 0.00)).on(head))
        out.append(horn([W(0.56, 0.04, -0.07), W(0.68, 0.04, -0.10), W(0.75, 0.04, -0.09)], 0.062 * k, fur, (7, 4), (24, 20), blunt=3.0).on(jaw).set(ghost=True))
        for s in (1, -1):
            out.append(horn([W(0.40, 0.04 + 0.11 * s, 0.17), W(0.36, 0.04 + 0.20 * s, 0.28), W(0.30, 0.04 + 0.26 * s, 0.30)], 0.060 * k, fur, (5, 4), (18, 18), flat=0.5).on(head))
            at = W(0.60, 0.04 + 0.095 * s, 0.115)
            if awake:
                def round_(t, at=at, s=s):
                    q = (t.P - at) / 0.062
                    a = tile("#e6e2c4", t.n)
                    d = np.hypot(q[:, 1] - 0.10 * s, q[:, 2] - 0.05) + 9 * (q[:, 0] < 0)
                    a = mix(a, tile("#9a9a34", t.n), step(0.62, 0.55, d))
                    a = mix(a, tile("#18110f", t.n), step(0.34, 0.27, d))
                    return paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
                out.append(globe((0.062, 0.062, 0.062), (9, 6), (34, 24), round_).move(*at).on(head).set(ghost=True, dens=2.4))
            else:
                out.append(limb([W(0.63, 0.04 + 0.06 * s, 0.125), W(0.645, 0.04 + 0.10 * s, 0.105), W(0.61, 0.04 + 0.145 * s, 0.125)], [0.012 * k] * 3, (4, 4), (12, 16), dark).on(head))
        return out
    m.add(pup(PUFF, PR, "puff", "phead", "pjaw", True))
    def belt(u, v):
        a = 2 * np.pi * u
        x = 0.055 + 0.085 * (v - 0.5) * 2
        h = np.sqrt(1 - (x / 0.50) ** 2) + 0.075
        return PUFF + np.stack([x, np.sin(a) * PR[1] * h, np.cos(a) * PR[2] * h], -1)
    m.add(sheet(lambda u, v: belt(1 - u, v), (22, 2), (140, 20), 0.016, dyed()).on("puff").set(ghost=True))      # it has been let out twice
    m.add(globe((0.075, 0.085, 0.045), (8, 5), (22, 16), dyed()).move(*(PUFF + (0.055, 0, 0.535))).on("puff").set(ghost=True))
    for i, (x, y, z, r) in enumerate(DOZE):
        m.add(pup((x, y, z), (r, r * 0.96, r * 0.92), f"doze{i}", f"doze{i}", f"doze{i}", False, (0.5, -0.4)[i]))

    # the gut from the bellows to him
    G = np.array([HINGE + (0.06, 0, 0.03), HINGE + (-0.16, 0.02, 0.03), (-0.26, -0.50, 0.28), (-0.34, -0.38, 0.50), (-0.34, -0.20, 0.62)])
    line = cKDTree(spline(G, np.linspace(0, 1, 60)))

    def gut(t):
        r = np.abs(np.sin(t.q[:, 0] * 22))
        return paint.plain(t, mix(tile("#5c372c", t.n), tile("#9a6a54", t.n), step(0.25, 0.55, r)), 0.7, 0.0, 0.0, edgy=0.4)
    p = limb(G, [0.060, 0.072, 0.074, 0.070, 0.064], (8, 10), (28, 80), gut, up=(1, 0, 0))

    def along(P):
        k = step(0.35, 0.60, line.query(P)[1] / 59)
        return {"gut0": 1 - k, "gut1": k}
    p.bone = along
    m.add(p.set(ghost=True))

    # the bellows
    tan = math.tan(math.radians(OPEN))

    def plank(z0, up):
        def fn(u, v):
            x = LONG * v
            w = WIDE * (0.34 + 0.66 * np.sin(np.pi * np.clip(0.06 + 0.60 * v, 0, 1)) ** 0.8)
            return HINGE + np.stack([x, (u - 0.5) * 2 * w, z0 + up * x], -1)
        return fn
    grain = lambda t: paint.plain(t, mix(mix(tile("#4a3626", t.n), tile("#7c5f40", t.n), step(-0.1, 0.3, t.N[:, 2])), tile("#3a291c", t.n), step(0.06, 0.03, np.abs(np.sin(t.P[:, 1] * 14)))), 0.95, 0.0, 0.0, edgy=0.8)
    m.add(sheet(lambda u, v: plank(-0.035, 0.0)(1 - u, v), (5, 7), (40, 60), 0.05, grain).on("base"), sheet(lambda u, v: plank(0.035, tan)(1 - u, v), (5, 7), (40, 60), 0.05, grain).on("board"))

    def mat(u, v):
        x = 0.50 + 0.46 * v
        return HINGE + np.stack([x, (u - 0.5) * 2 * 0.235, 0.070 + tan * x + 0.006 * np.sin(v * 19)], -1)
    m.add(sheet(lambda u, v: mat(1 - u, v), (4, 4), (40, 40), 0.014, dyed()).on("board").set(ghost=True))

    def hide(u, v):
        """Round the edge of both boards, in folds. u: along the edge, v: from the lower to the upper."""
        e = (u - 0.5) * 2
        x = LONG * 0.97 * np.clip(1.22 * (1 - np.abs(e) ** 1.7), 0, 1)
        s = np.sign(e) * np.clip((np.abs(e) - 0.0) * 3.2, 0, 1)
        w = WIDE * 0.96 * (0.34 + 0.66 * np.sin(np.pi * np.clip(0.06 + 0.60 * x / LONG, 0, 1)) ** 0.8)
        pleat = 0.045 * np.abs(np.sin(v * np.pi * 3)) * np.clip(x / 0.4, 0.2, 1)
        front = np.clip(1 - np.abs(e) * 3.2, 0, 1)
        return HINGE + np.stack([x + (0.02 + pleat) * front, s * (w + pleat), x * tan * v + 0.0 * v], -1)

    def striped(t):
        d = dyed()(t)
        h = (t.P[:, 2] - HINGE[2]) / np.maximum((t.P[:, 0] - HINGE[0]) * tan, 0.02)
        k = step(0.22, 0.17, np.abs((h * 3) % 1 - 0.0) * 1.0) + step(0.78, 0.83, (h * 3) % 1)
        k = np.clip(k, 0, 1)
        d["col"] = mix(d["col"], tile("#b9a57c", t.n), k).astype(np.float32)
        d["team"] = (1 - k).astype(np.float32)
        return d
    m.add(sheet(hide, (20, 7), (130, 60), 0.014, striped).on("fold").set(ghost=True, dens=1.2))

    # the toad
    Q = lambda *p: TOAD + np.array(p)

    def wart(t):
        q = t.P - TOAD
        a = mix(tile("#4c3d30", t.n), tile("#77614a", t.n), step(0.06, 0.12, q[:, 2]))
        a = mix(a, tile("#9c8a6a", t.n), step(0.055, 0.035, q[:, 2]) * step(0.0, 0.08, q[:, 0]))
        a = mix(a, tile("#3c2f26", t.n), step(0.62, 0.68, paint.noise(t.P, 0.07, 1, 3)) * step(0.10, 0.14, q[:, 2]))
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.3)
    m.add(globe((0.215, 0.190, 0.135), (13, 8), (44, 30), wart).rot("y", -14).move(*Q(-0.03, 0, 0.125)).on("toad").set(ghost=True, dens=1.2))
    m.add(globe((0.150, 0.180, 0.095), (13, 8), (44, 30), wart).move(*Q(0.14, 0, 0.190)).on("thead").set(ghost=True, dens=1.2))
    m.add(globe((0.105, 0.130, 0.070), (11, 7), (34, 24), lambda t: paint.plain(t, mix(tile("#8a7a5a", t.n), tile("#b5a680", t.n), step(-0.2, 0.3, t.N[:, 0])), 0.7, 0.0, 0.0, edgy=0.0)).move(*Q(0.165, 0, 0.115)).on("throat").set(ghost=True))
    m.add(limb([Q(0.20, 0.155, 0.185), Q(0.275, 0.09, 0.170), Q(0.298, 0, 0.168), Q(0.275, -0.09, 0.170), Q(0.20, -0.155, 0.185)], [0.009] * 5, (4, 8), (12, 40), dark).on("thead"))
    for s in (1, -1):
        at = Q(0.13, 0.095 * s, 0.290)
        look = np.array((0.80, 0.45 * s, 0.35))
        m.add(globe((0.058, 0.056, 0.054), (9, 6), (26, 20), wart).move(*(at - look * 0.014)).on("thead").set(ghost=True), ball(0.050, 8, 26, glare(at, look, 0.050, core="#f4e6a0", rim="#c98a24", up=(0, 0, 1), high=0.9, wide=1.0, slit=0.5)).move(*at).on("thead").set(dens=2.4, ghost=True))
        q = "tl" if s > 0 else "tr"
        m.add(limb([Q(-0.14, 0.13 * s, 0.10), Q(0.02, 0.225 * s, 0.130), Q(0.06, 0.235 * s, 0.10)], [0.075, 0.070, 0.045], (7, 5), (22, 24), wart).on(q).set(ghost=True), limb([Q(0.05, 0.235 * s, 0.10), Q(-0.10, 0.235 * s, 0.035), Q(0.04, 0.260 * s, 0.014)], [0.042, 0.038, 0.034], (6, 5), (20, 24), wart).on(q).set(ghost=True))
        m.add(limb([Q(0.10, 0.13 * s, 0.11), Q(0.15, 0.175 * s, 0.06), Q(0.19, 0.160 * s, 0.012)], [0.046, 0.036, 0.030], (6, 4), (18, 20), wart).on("toad").set(ghost=True))

    # a pennant, so that it is known whose noise this is
    def flag(u, v):
        t = math.radians(172)
        at = np.array((math.cos(t) * 1.16, math.sin(t) * 1.16, 1.36))
        cut = 0.10 * np.abs((u - 0.5) * 2) * step(0.75, 1.0, v)
        return np.stack([at[0] + 0.03 + 0.02 * np.sin(v * 6), at[1] + (0.46 - cut) * v, at[2] - 0.02 + (u - 0.5) * 2 * 0.13 * (1 - 0.3 * v) - 0.06 * v], -1)
    m.add(sheet(flag, (3, 7), (30, 60), 0.014, dyed()).on("fence").set(ghost=True))
    puffer_pit_moves.clips(m)
    m.build(textures)
    return m
