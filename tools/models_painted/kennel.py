"""The Kennel: a hut of earth and ribs, thatched with what its people shed. In front a nose comes out, smells who is there and goes back
in; at the side, out of the other hole, the tail that belongs to it gives away what it thinks of them."""
import math

import kennel_moves
from beasts_brush import flames, glare, strands, tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *

TAIL = np.array((0.16, 1.00, 0.46))
EYE, LOOK = np.array((1.005, 0.105, 0.535)), np.array((0.80, 0.45, 0.38))


def kennel(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import ball, limb, loft
    m = Facing("kennel", "beasts")
    b = m.bone
    b("hut", (0, 0, 0))
    b("thatch", (-0.20, 0, 1.10), "hut")
    b("awning", (0.72, 0, 1.18), "hut")
    b("guest", (0.55, 0, 0.42), "hut")
    b("nose", (0.95, 0, 0.44), "guest")
    b("jaw", (0.95, 0, 0.36), "guest")
    b("lid", (1.005, 0, 0.585), "guest")
    b("tail", tuple(TAIL), "hut")
    b("tail2", tuple(TAIL + (0.06, 0.24, 0.10)), "tail")
    b("tip", (1.2, 0, 0.5), "hut")
    rnd = np.random.default_rng(7)

    # the hut
    c = Clay(0.018)
    c.ball((-0.20, 0, 0.35), (1.06, 1.10, 1.02), k=0.05, bone="hut", tag="h")
    c.tube([(0.30, 0, 0.45), (0.78, 0, 0.44)], [(0.66, 0.62), (0.56, 0.54)], k=0.10, bone="hut", tag="h")
    for k, (x, y, sz, hh) in enumerate(((0.92, 0.66, 0.26, 0.28), (0.62, 1.04, 0.24, 0.22), (0.16, 1.22, 0.24, 0.13), (-0.24, 1.22, 0.24, 0.22), (-0.55, 1.12, 0.34, 0.36), (-1.02, 0.76, 0.32, 0.30), (-1.20, 0.40, 0.20, 0.20))):
        c.stone((x, y, hh * 0.35), (sz, sz, hh), 50 + k, k=0.02, bone="hut", tag="s", sides=True)
    c.tube([(0.10, 0, 0.42), (1.50, 0, 0.44)], [(0.40, 0.42), (0.42, 0.43)], k=0.05, bone="hut", cut=True)
    c.tube([TAIL + (-0.02, -0.35, -0.02), TAIL + (0.06, 0.60, 0.02)], [(0.20, 0.20), (0.24, 0.24)], k=0.04, bone="hut", cut=True, sides=True)
    c.fire()

    def mud(t):
        q = t.P * np.where(t.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        x, y, z = q.T
        T = lambda k: tile(k, t.n)
        d = rock(7)(t)
        n = paint.noise(t.P, 0.30, 2, 21)
        away = np.linalg.norm((q - (-0.20, 0, 0.35)) / (1.06, 1.10, 1.02), axis=1)
        earth = step(1.10, 1.06, np.where(x > 0.6, 1.0 + np.clip(y - 0.60, 0, 1), away))
        e = mix(T("#4a3526"), T("#6e523a"), step(0.44, 0.54, n + 0.2 * t.N[:, 2]))
        e = mix(e, T("#866a4c"), step(0.62, 0.68, n + 0.1 * t.N[:, 2]))
        a = mix(d["col"], e, earth)
        r = np.hypot(y / 0.42, (z - 0.43) / 0.44)
        front, back = step(0.15, 0.2, x) * step(0.70, 0.60, y), step(0.60, 0.70, y)
        a = mix(a, T("#1c1210"), step(1.06, 0.97, r) * front * step(0.02, -0.02, x - 0.95))
        a = mix(a, T("#1c1210"), step(1.10, 0.98, np.hypot(x - TAIL[0], z - TAIL[2]) / 0.235) * back)
        d["col"] = a.astype(np.float32)
        return d
    m.add(both(c.part(1700, [mud], off=0.004, regions=c.cuts).warp(low)))

    # ribs that hold it, outside
    for x, h, w, r in ((0.44, 1.52, 0.98, 0.085), (-0.16, 1.66, 1.20, 0.095), (-0.74, 1.46, 1.06, 0.085)):
        m.add(both(horn([(x + 0.02, w * 1.02, 0.02), (x, w * 1.06, 0.55), (x - 0.03, w * 0.78, 1.08), (x - 0.06, w * 0.34, h * 0.93), (x - 0.10, -0.08, h)], r, ivory(2.0), (7, 11), (28, 90), flat=0.8, blunt=2.6).on("hut").set(dens=0.8)))
    m.add(limb([(0.62, 0, 1.46), (-0.15, 0, 1.64), (-0.92, 0, 1.40)], [0.060, 0.066, 0.055], (7, 7), (24, 60), wood()).on("hut"))      # ridge pole

    # thatch: their own
    def quill(t):
        s, x = t.q[:, 2], np.abs(t.q[:, 1])
        v = s - 0.06 * x
        a = mix(tile("#2c1e18", t.n), tile("#573a28", t.n), step(0.16, 0.26, v))
        a = mix(a, tile("#a8977a", t.n), step(0.46, 0.50, v))
        a = mix(a, tile("#33221b", t.n), step(0.64, 0.68, v))
        a = mix(a, tile("#c9b894", t.n), step(0.84, 0.88, v))
        a = a * ((1 + 0.22 * (t.q[:, 0] - 0.5)) * (1 - 0.18 * step(0.12, 0.0, x)))[:, None]
        return paint.plain(t, np.clip(a, 0, 1), 0.9, 0.0, 0.0, edgy=0.45)
    rows = []
    for j, x in enumerate((-0.98, -0.72, -0.44, -0.16, 0.12, 0.40, 0.62)):
        for k in range(6):
            a = (k + 0.5 * (j % 2)) * 0.30
            o = np.array((0.0, math.sin(a), math.cos(a)))
            girth = math.sqrt(max(0.12, 1 - ((x + 0.20) / 1.14) ** 2)) if x < 0.3 else (0.86, 0.72)[int(x > 0.5)]
            at = np.array((x, 0, 0.35)) + o * np.array((1, 1.13, 1.06)) * girth
            l = (0.74 - 0.03 * k) * rnd.uniform(0.90, 1.12) * (0.80, 1, 1, 1, 1, 1, 1)[j]
            lift = 0.34 if j > 1 else 0.10
            if k > 3 and abs(x - 0.05) < 0.25:      # room for the hole
                continue
            rows.append((tuple(at), (-0.95, (lift + 0.10) * math.sin(a), lift * math.cos(a) - 0.16 * math.sin(a)), l, 0.30, tuple(o * (1, 1, 1) + np.array((0.25, 0, 0))), "thatch"))
    m.add(flames(rows, quill, "quill", thick=0.20, hook=0.10, lo=(3, 5), root=0.62, taper=1.35, side=0))

    # the door: two tusks and what hangs between them, the owner's
    m.add(both(horn([(0.98, 0.56, 0.02), (1.06, 0.66, 0.45), (1.02, 0.52, 0.88), (0.98, 0.20, 1.12), (0.98, -0.06, 1.16)], 0.095, ivory(1.4), (8, 10), (30, 80), blunt=2.6).on("hut")))
    m.add(globe((0.075, 0.085, 0.075), (8, 6), (24, 18), wood("#3a281c", "#6a4a30")).move(0.985, 0, 1.145).on("hut"))

    def awning(u, v):
        y = (u - 0.5) * 2 * (0.70 + 0.10 * v)
        tooth = 0.07 * np.abs(((u * 5) % 1) - 0.5) * 2 * step(0.80, 1.0, v)
        sag = 0.05 * np.sin(np.pi * v)
        return np.stack([0.72 + 0.40 * v, y, 1.42 - 0.30 * y ** 2 - 0.16 * v - sag - 0.12 * step(0.85, 1, v) - tooth], -1)

    def striped(t):
        d = dyed()(t)
        k = step(0.28, 0.34, np.abs((t.P[:, 1] / 0.36) % 1 - 0.5)) * (t.q[:, 2] > -0.5)
        d["col"] = mix(d["col"], tile("#b9a57c", t.n), k).astype(np.float32)
        d["team"] = (1 - k).astype(np.float32)
        return d
    m.add(sheet(lambda u, v: awning(1 - u, v), (15, 4), (120, 50), 0.016, striped).on("awning").set(ghost=True))
    m.add(both(limb([(0.72, 0.68, 1.28), (0.95, 0.74, 1.16), (1.13, 0.76, 1.08)], [0.026, 0.026, 0.022], (5, 4), (14, 30), wood()).on("hut")))

    # who lives there: not a whole one, only what comes out
    def hide(t):
        q = t.P * np.where(t.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        a = mix(tile("#5e4230", t.n), tile("#8d745a", t.n), step(0.36, 0.44, q[:, 2] + 0.02 * np.sin(q[:, 0] * 40)))
        a = mix(a, tile("#33211b", t.n), step(0.70, 0.62, q[:, 0]))
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.3)
    m.add(globe((0.30, 0.215, 0.205), (14, 9), (50, 36), hide).move(0.78, 0, 0.47).on("guest").set(ghost=True))
    m.add(limb([(0.96, 0, 0.44), (1.10, 0, 0.415), (1.24, 0, 0.395)], [(0.115, 0.095), (0.080, 0.068), (0.055, 0.050)], (10, 6), (36, 40), hide, up=(0, 0, 1)).on("nose").set(ghost=True, dens=1.3))
    m.add(limb([(0.86, 0, 0.335), (1.05, 0, 0.325), (1.19, 0, 0.335)], [(0.090, 0.035), (0.062, 0.028), (0.036, 0.020)], (9, 5), (30, 30), hide, up=(0, 0, 1)).on("jaw").set(ghost=True))
    wet = lambda t: paint.plain(t, mix(tile("#120c0c", t.n), tile("#6a5a5a", t.n), step(0.75, 0.85, t.N[:, 2])), 0.3, 0.0, 0.0, edgy=0.0)
    m.add(globe((0.046, 0.056, 0.042), (8, 6), (24, 18), wet).move(1.285, 0, 0.415).on("nose").set(dens=1.6))

    def mask(u, v):
        """The bone over the brow they all wear."""
        y = (u - 0.5) * 2
        x = 0.84 + 0.36 * v
        w = np.interp(v, (0, 0.35, 0.75, 1), (0.20, 0.185, 0.085, 0.045))
        z = np.interp(v, (0, 0.35, 0.75, 1), (0.690, 0.665, 0.525, 0.475)) - 0.55 * (y * w) ** 2 / 0.15
        return np.stack([x, y * w, z], -1)
    bone_ = lambda t: paint.plain(t, mix(tile("#a3947a", t.n), tile("#cdc0a4", t.n), step(0.3, 0.55, t.N[:, 2])), 0.85, 0.0, 0.0, edgy=0.9)
    m.add(sheet(lambda u, v: mask(1 - u, v), (6, 5), (50, 50), 0.030, bone_).on("nose").set(ghost=True))
    m.add(both(ball(0.046, 8, 28, glare(EYE, LOOK, 0.046, core="#ffe08a", rim="#d86a1a", lid="#160c0a", up=(0.25, -0.35, 1), high=0.9, wide=1.0)).move(*EYE).on("guest").set(dens=3.0, ghost=True)))
    m.add(both(globe((0.050, 0.040, 0.026), (8, 5), (24, 14), hide).move(1.000, 0.108, 0.588).on("lid").set(ghost=True)))
    m.add(both(horn([(1.17, 0.032, 0.385), (1.18, 0.045, 0.335), (1.16, 0.040, 0.290)], 0.016, ivory(0.1), (5, 3), (14, 14)).on("nose")))
    rows = []
    for k, (a, l) in enumerate(((0.0, 0.34), (0.55, 0.32), (1.10, 0.30))):
        rows.append(((0.70, 0.17 * math.sin(a), 0.50 + 0.17 * math.cos(a)), (-0.5, math.sin(a) * 0.9, math.cos(a) * 0.9), l, 0.16, (0.9, math.sin(a) * 0.3, 0.3), "guest"))
    m.add(flames(rows, quill, "quill", thick=0.22, lo=(3, 4), taper=1.4, side=0))

    # and its other end
    m.add(limb([TAIL + (-0.03, -0.25, -0.05), TAIL, TAIL + (0.05, 0.20, 0.08)], [0.125, 0.100, 0.080], (8, 5), (28, 30), hide).on("tail").set(ghost=True))
    T = []
    for k, (y, z) in enumerate(((0.0, 1.0), (0.55, 0.75), (0.85, 0.15), (0.0, -0.5))):
        T += [(tuple(TAIL + (0.05 + 0.03 * y * s, 0.19, 0.08 + 0.03 * z)), (0.75 * y * s + 0.15, 1 - 0.35 * abs(z), 0.85 * z + 0.25), 0.40, 0.160, (y * s + 1e-3, -0.2, z), "tail2") for s in ((1, -1) if y else (1,))]
    for q in T:      # one tail, on one side only
        m.add(flames([q], quill, "quill", thick=0.22, lo=(3, 4), taper=1.4, side=0)[0])
    lid = lambda u, v: np.stack([TAIL[0] + 0.30 * np.sqrt(v) * np.cos(2 * np.pi * u), -1.10 - 0.10 * (1 - 0) + 0.14 * np.sqrt(v) * np.sin(2 * np.pi * u) - 0.0 * v, TAIL[2] - 0.04 + 0.30 * np.sqrt(v) * np.sin(2 * np.pi * u)], -1)
    m.add(sheet(lid, (12, 2), (60, 20), 0.05, lambda t: paint.plain(t, mix(tile("#4a3626", t.n), tile("#7c5f40", t.n), step(0.15, 0.35, np.abs(np.sin(t.P[:, 0] * 24)))), 0.95, 0.0, 0.0, edgy=0.8)).on("hut"))      # the other hole has a lid

    # before the door: a bowl, bones, one of them nearly finished
    def dish(u, v):
        pr = np.array([(0.004, 0.10), (0.13, 0.10), (0.175, 0.175), (0.215, 0.170), (0.200, 0.02), (0.004, 0.0)])
        k = np.linspace(0, 1, len(pr))
        r, z = np.interp(v, k, pr[:, 0]), np.interp(v, k, pr[:, 1])
        a = -2 * np.pi * u
        return np.stack([1.16 + r * np.cos(a), -0.66 + r * np.sin(a), z], -1)
    m.add(loft(dish, (14, 7), (70, 60), lambda t: paint.plain(t, mix(mix(tile("#5b4a3c", t.n), tile("#8b7760", t.n), step(0.1, 0.4, t.N[:, 2])), tile("#6e3a24", t.n), step(0.150, 0.140, np.hypot(t.P[:, 0] - 1.16, t.P[:, 1] + 0.66)) * step(0.5, 0.8, t.N[:, 2])), 0.9, 0.0, 0.0, edgy=0.8)).on("hut").set(soft=40))
    for x, y, a, l in ((1.16, -0.66, 30, 0.34), (1.22, 0.58, -50, 0.36), (-1.05, -0.98, 15, 0.30)):
        t = math.radians(a)
        d = np.array((math.cos(t), math.sin(t), 0)) * l / 2
        z = 0.17 if x == 1.16 else 0.06
        p = np.array((x, y, z))
        m.add(limb([p - d, p - d * 0.72, p, p + d * 0.72, p + d], [0.056, 0.032, 0.026, 0.032, 0.056], (6, 6), (20, 36), bone_).on("hut"))
    swell(m, {"guest": 1.20, **{k: (1.20, "guest") for k in ("nose", "jaw", "lid")}})
    m.zoom = 0.985      # no wider than its plot
    kennel_moves.clips(m)
    m.build(textures)
    return m
