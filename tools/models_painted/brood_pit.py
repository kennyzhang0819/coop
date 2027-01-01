"""The Brood Pit: a nest for what will be wolves, woven of branches and of whoever had ribs to spare. Somebody old sits on it. She has
hatched none of them herself, but nobody tells her that; she wears her headscarf in the owner's colour, and the shawl that goes with it."""
import math

import brood_pit_moves
from beasts_brush import flames, glare, strands, tile
from beasts_flies import both, globe, sheet, spline
from brush import *
from scipy.spatial import cKDTree

NECK = np.array([(-0.86, 0, 0.98), (-1.04, 0, 1.30), (-1.00, 0, 1.64), (-0.76, 0, 1.86), (-0.50, 0, 1.90)])
EGGS = ((0.42, 0.40, 0.70, 0.36), (0.44, -0.42, 0.68, 0.35), (-0.20, 0.02, 0.80, 0.38))      # place and size; she looks after each in turn
SMALL = ((0.90, 0.02, 0.60, 0.20), (-0.02, 0.76, 0.66, 0.21), (-0.06, -0.78, 0.66, 0.20), (0.34, 0.00, 0.98, 0.17))
EYE, LOOK = np.array((-0.285, 0.135, 1.985)), np.array((0.62, 0.75, 0.12))


def brood_pit(textures=True):
    from beasts_kit import Facing, horn
    from shapes import ball, limb, loft
    m = Facing("brood_pit", "beasts")
    b = m.bone
    b("nest", (0, 0, 0))
    b("fence", (0, 0, 0.3), "nest")
    for i, (x, y, z, r) in enumerate(EGGS):
        b(f"egg{i}", (x, y, z - r * 0.8), "nest")
    b("small", (0.1, 0, 0.5), "nest")
    b("matron", (-0.86, 0, 0.60), "nest")
    b("neck", tuple(NECK[0]), "matron")
    b("neck2", (-1.05, 0, 1.38), "neck")
    b("neck3", (-0.92, 0, 1.75), "neck2")
    b("head", (-0.52, 0, 1.90), "neck3")
    b("jaw", (-0.28, 0, 1.84), "head")
    b("ends", (-0.33, 0, 1.73), "head")
    b("lid", (-0.285, 0, 2.03), "head")
    b("tip", (0.3, 0, 1.2), "nest")
    rnd = np.random.default_rng(12)

    # the bowl, earth and hair
    PROF = np.array([(1.36, 0.0), (1.38, 0.16), (1.28, 0.40), (1.12, 0.58), (0.96, 0.60), (0.80, 0.44), (0.40, 0.34), (0.004, 0.32)])

    def litter(c):
        a = np.arctan2(c.P[:, 1], c.P[:, 0])
        r = np.hypot(c.P[:, 0], c.P[:, 1])
        straw = np.abs(np.sin(a * 23 + 5 * np.sin(r * 9 + a * 3)))
        x = mix(tile("#3a2b20", c.n), tile("#5e4730", c.n), step(0.35, 0.6, straw))
        x = mix(x, tile("#a08550", c.n), step(0.93, 0.98, straw) * step(0.5, 0.45, np.abs(r - 0.7)))
        x = mix(x, tile("#241a16", c.n), step(0.80, 0.55, r) * 0.7)
        x = mix(x, tile("#3c4026", c.n), step(0.58, 0.64, paint.noise(c.P, 0.35, 2, 5)) * step(1.05, 1.15, r))
        return paint.plain(c, x, 0.95, 0.0, 0.0, edgy=0.4)

    def bowl(u, v):
        p = spline(np.column_stack([PROF, np.zeros(len(PROF))]), v)
        a = 2 * np.pi * u
        r = np.maximum(p[..., 0], 0.003) * (1 + 0.025 * np.sin(5 * a + 1) * step(0.7, 1.0, p[..., 0]))
        return np.stack([r * np.cos(a), r * np.sin(a), np.maximum(p[..., 1], 0)], -1)
    m.add(loft(bowl, (26, 9), (180, 90), litter).on("nest").set(soft=60, dens=0.8))

    # what it is woven of
    def bark(tone):
        def s(c):
            s_, r = c.q[:, 0], c.q[:, 1]
            a = mix(tile(tone[0], c.n), tile(tone[1], c.n), step(-0.2, 0.3, c.N[:, 2] + 0.25 * np.sin(s_ * 16 + r * 5)))
            a = mix(a, tile("#b59a6c", c.n), np.maximum(step(0.045, 0.030, s_), step(0.035, 0.020, np.abs(s_ - s_.max()))))      # broken ends
            return paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.7)
        return s
    TONES = (("#3c2c22", "#6b5038"), ("#4a3a2c", "#806546"), ("#33292a", "#5a4a42"))
    for row, (z, r, n) in enumerate(((0.14, 1.37, 12), (0.32, 1.33, 13), (0.49, 1.22, 13), (0.61, 1.06, 12))):
        for k in range(n):
            a0 = 2 * math.pi * (k + rnd.uniform(-0.25, 0.25)) / n + row * 0.3
            long = rnd.uniform(0.62, 0.85)
            tilt = rnd.uniform(-0.07, 0.13)
            at = [(min(1.43, r * (1 + e)) * math.cos(a0 + long * t), min(1.43, r * (1 + e)) * math.sin(a0 + long * t), z + tilt * (t - 0.5) * 2 + 0.02) for t, e in ((0, 0.05), (0.33, 0.005), (0.67, 0.0), (1.0, 0.06))]
            w = rnd.uniform(0.050, 0.074)
            m.add(limb(at, [w, w * 1.05, w * 0.95, w * 0.65], (5, 4), (16, 34), bark(TONES[(k + row) % 3]), up=(0, 0, 1)).on("nest").set(dens=0.55))

    def ivory(long):
        def s(c):
            k = c.q[:, 0] / long + 0.02 * np.sin(c.q[:, 1] * 6)
            a = mix(tile("#54422f", c.n), tile("#968266", c.n), step(0.10, 0.20, k))
            a = mix(a, tile("#b8aa8c", c.n), step(0.35, 0.44, k))
            a = mix(a, tile("#d6cab0", c.n), step(0.70, 0.78, k))
            return paint.plain(c, a, 0.85, 0.0, 0.0, edgy=0.7)
        return s
    for k, a in enumerate((34, 62, 92, 120, 146, -38, -66, -94, -124, -150)):      # open where the young will go out
        t = math.radians(a + rnd.uniform(-4, 4))
        h = 0.42 + 0.50 * (abs(a) / 150) + rnd.uniform(-0.05, 0.08)
        o = np.array((math.cos(t), math.sin(t), 0))
        m.add(horn([o * 1.16 + (0, 0, 0.18), o * 1.37 + (0, 0, 0.50), o * 1.42 + (0, 0, 0.52 + h * 0.5), o * 1.26 + (0, 0, 0.52 + h)], 0.088, ivory(h + 0.5), (7, 6), (26, 50), flat=0.8, blunt=2.4 if k % 4 else 5.0).on("fence").set(dens=0.8))

    # eggs: one sees who is in them
    def amber(mid, r, seed, pup=True):
        mid = np.array(mid)
        look = norm(np.array([[0.55 + 0.1 * seed, 0.12 * (seed - 1), 0.82]]))[0]
        side = norm(np.cross((0, 0, 1.0), look)[None])[0]
        high = np.cross(look, side)

        def s(c):
            q = (c.P - mid) / r
            up = q[:, 2]
            a = mix(tile("#5c2a16", c.n), tile("#8c4a20", c.n), step(-0.35, -0.05, up + 0.1 * np.sin(q[:, 0] * 5)))
            a = mix(a, tile("#b4742e", c.n), step(0.20, 0.42, up + 0.06 * np.sin(q[:, 1] * 7)))
            x, y, f = q @ side / 1.28, q @ high / 1.28, q @ look
            glow = 0.22 * step(-0.2, 0.6, up)
            if pup:
                x, y = x * math.cos(seed * 2.1) + y * math.sin(seed * 2.1), -x * math.sin(seed * 2.1) + y * math.cos(seed * 2.1)
                an, rr = np.arctan2(y, x), np.hypot(x, y)
                thick = np.interp(an, (-3.15, -2.2, -0.5, 1.3, 2.4, 3.15), (0.05, 0.17, 0.20, 0.15, 0.10, 0.05))
                body = step(0.02, -0.02, np.abs(rr - 0.40) - thick)
                head = step(0.03, -0.01, np.hypot((x + 0.20) * 0.9, y - 0.33) - 0.175)
                nose = step(0.02, -0.02, np.hypot((x + 0.30) * 1.5, (y - 0.14) * 0.8) - 0.12)
                ear = step(0.02, -0.02, np.hypot((x + 0.06) * 1.6, (y - 0.52) * 0.8) - 0.11)
                who = np.maximum(np.maximum(body, head), np.maximum(nose, ear)) * (f > 0.15)
                a = mix(a, tile("#3e1c12", c.n), who)
                a = mix(a, tile("#a86428", c.n), step(0.045, 0.03, np.abs(np.hypot(x + 0.215, (y - 0.33) * 1.0) - 0.05)) * (y < 0.34) * who)      # an eye, shut
                glow = glow * (1 - 0.75 * who)
            shine = step(0.16, 0.12, np.linalg.norm(q - norm(np.array([[0.35, -0.5, 0.80]]))[0], axis=1))
            a = mix(a, tile("#fff0c0", c.n), shine)
            d = paint.plain(c, a, 0.5, 0.0, 0.0, edgy=0.0)
            d["emit"] = np.maximum(glow, 0.8 * shine).astype(np.float32)
            return d
        return s
    for i, (x, y, z, r) in enumerate(EGGS):
        m.add(globe((r, r, r * 1.10), (18, 11), (60, 44), amber((x, y, z), r, i)).move(x, y, z).on(f"egg{i}").set(ghost=True, dens=1.5))
    for i, (x, y, z, r) in enumerate(SMALL):
        m.add(globe((r, r, r * 1.08), (11, 7), (36, 26), amber((x, y, z), r, i, False)).move(x, y, z).on("small").set(ghost=True))

    # the old one
    def plume(c):
        a = mix(tile("#2c2524", c.n), tile("#4a3d36", c.n), step(-0.1, 0.3, c.N[:, 2]))
        return paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.3)
    m.add(globe((0.38, 0.45, 0.36), (14, 9), (50, 36), plume).move(-0.86, 0, 0.76).on("matron").set(ghost=True))
    rows = []
    for a, z in ((180, 0.84), (156, 0.82), (130, 0.80), (104, 0.79), (78, 0.78), (168, 0.68), (118, 0.66)):
        t = math.radians(a)
        o = np.array((math.cos(t), math.sin(t), 0))
        o[1] = 0 if a == 180 else o[1]
        rows.append((tuple(np.array((-0.86, 0, z)) + o * (0.40, 0.46, 0)), tuple(o + (0, 0, -0.75)), 0.36, 0.25, tuple(o * 0.5 + (0, 0, 1)), "matron"))
    m.add(flames(rows, strands("#3c312c", tip=2.0, root=0.55), "plume", hook=0.05, side=0))

    S_ = spline(NECK, np.linspace(0, 1, 80))
    tree = cKDTree(S_)

    def along(P):
        t = tree.query(P)[1] / 79
        k1, k2 = step(0.26, 0.42, t), step(0.56, 0.72, t)
        return {"neck": 1 - k1, "neck2": k1 * (1 - k2), "neck3": k2}

    def bald(c):
        s = c.q[:, 0]
        ring = np.abs(np.sin(s * 30 + 0.6 * np.sin(c.q[:, 1] * 2)))
        a = mix(tile("#8c6250", c.n), tile("#b08a70", c.n), step(0.35, 0.6, ring))
        return paint.plain(c, a, 0.9, 0.0, 0.0, edgy=0.3)
    p = limb(NECK, [0.17, 0.135, 0.120, 0.115, 0.120], (9, 11), (34, 90), bald, up=(0, 1, 0))
    p.bone = along
    m.add(p.set(ghost=True))

    def face(c):
        q = c.P * np.where(c.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        a = mix(tile("#8c6250", c.n), tile("#b48e74", c.n), step(1.86, 1.94, q[:, 2]))
        a = mix(a, tile("#4a302c", c.n), step(0.085, 0.060, np.linalg.norm(q - EYE, axis=1)))
        return paint.plain(c, a, 0.9, 0.0, 0.0, edgy=0.3)
    m.add(globe((0.210, 0.165, 0.160), (14, 9), (50, 36), face).move(-0.38, 0, 1.935).on("head").set(ghost=True, dens=1.6))

    def beak(long):
        def s(c):
            k = c.q[:, 0] / long
            a = mix(tile("#6e5230", c.n), tile("#a08a5e", c.n), step(0.15, 0.3, k + 0.1 * c.N[:, 2]))
            a = mix(a, tile("#2f2624", c.n), step(0.60, 0.68, k))
            return paint.plain(c, a, 0.6, 0.0, 0.0, edgy=0.5)
        return s
    m.add(horn([(-0.27, 0, 1.935), (-0.05, 0, 1.945), (0.075, 0, 1.850), (0.060, 0, 1.705)], 0.098, beak(0.46), (9, 8), (34, 50), flat=0.85, blunt=2.2).on("head").set(dens=1.6))
    m.add(horn([(-0.27, 0, 1.855), (-0.10, 0, 1.840), (0.015, 0, 1.800)], 0.066, beak(0.42), (7, 5), (26, 30), flat=1.1).on("jaw").set(dens=1.2))
    m.add(both(ball(0.050, 8, 28, glare(EYE, LOOK, 0.050, core="#fff3b0", rim="#d89a24", lid="#3a2622", up=(0.0, 0.10, 1), high=0.95, wide=1.0, slit=0.24)).move(*EYE).on("head").set(dens=3.0, ghost=True)))

    def lid(c):
        return paint.plain(c, mix(tile("#6e4a3e", c.n), tile("#9a7460", c.n), step(0.0, 0.4, c.N[:, 2])), 0.9, 0.0, 0.0, edgy=0.3)
    m.add(both(globe((0.056, 0.028, 0.026), (8, 5), (24, 16), lid).rot("z", 50).move(-0.285, 0.143, 2.036).on("lid").set(ghost=True)))

    def dyed(dots):
        def s(c):
            u, v = c.q[:, 0], c.q[:, 1]
            k = np.zeros(c.n)
            a = tile((0.46, 0.45, 0.47), c.n) * (1 + 0.10 * np.sin(u * 15 + v * 11))[:, None]
            if dots:
                x, y = u / dots, v / dots
                y_ = np.round(y)
                x_ = np.round(x - 0.5 * (y_ % 2)) + 0.5 * (y_ % 2)
                k = step(0.24, 0.17, np.hypot(x - x_, y - y_)) * (c.q[:, 2] > -0.5)
                a = mix(a, tile("#d8cba8", c.n), k)
            d = paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.4)
            d["team"] = (1 - k).astype(np.float32)
            return d
        return s

    def scarf(u, v):
        a = (u - 0.5) * 2 * 2.15
        k = np.abs(a) / 2.15
        x = -0.235 - 0.345 * v - 0.050 * k * (1 - v) + 0.03 * np.cos(a) * (1 - v)
        r = 0.198 - 0.030 * v ** 2
        drop = 0.16 * step(0.75, 1.0, v) * np.clip(np.cos(a), 0, 1)
        return np.stack([x - 0.04 * drop, np.sin(a) * r * 0.97, 1.935 + np.cos(a) * r * (1 - 0.10 * v) - drop], -1)
    m.add(sheet(scarf, (14, 5), (110, 46), 0.016, dyed(0.085)).on("head").set(ghost=True, dens=1.5))
    m.add(globe((0.045, 0.050, 0.038), (8, 5), (20, 14), dyed(0)).move(-0.325, 0, 1.752).on("head").set(ghost=True))

    def end(u, v):
        w = 0.035 + 0.045 * v
        return np.stack([-0.32 + 0.02 * np.sin(v * 5) + 0.02 * v, 0.025 + 0.085 * v + (u - 0.5) * 2 * w * 0.8, 1.745 - 0.20 * v + (u - 0.5) * 0.06], -1)
    m.add(both(sheet(end, (2, 4), (20, 40), 0.011, dyed(0)).on("ends").set(ghost=True)))

    def woven(t):
        """Cream lozenges in two rows, a hem, and under it the fringe."""
        u, v = ((t.q[:, i] - t.q[:, i].min()) / np.ptp(t.q[:, i]) for i in (0, 1))
        k = np.zeros(t.n)
        for mid, half, n in ((0.34, 0.13, 13), (0.62, 0.10, 26)):
            k = np.maximum(k, step(1.0, 0.9, np.abs(v - mid) / half + np.abs((u * n) % 1 - 0.5) / 0.40))
            k = np.minimum(k, 1 - step(0.45, 0.35, np.abs(v - mid) / half + np.abs((u * n) % 1 - 0.5) / 0.40))
        fringe = step(0.855, 0.865, v)
        k = np.maximum(k, np.maximum(fringe, step(0.030, 0.022, np.abs(v - 0.79))))
        a = mix(tile((0.46, 0.45, 0.47), t.n), tile("#c9b88f", t.n), k)
        a = mix(a, tile("#6a5440", t.n), fringe * step(0.16, 0.10, np.abs((u * 54) % 1 - 0.5)))
        d = paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.4)
        d["team"] = (1 - k).astype(np.float32)
        return d

    def shawl(u, v):
        a = math.pi + 2 * np.pi * u
        front = np.clip(np.cos(a), 0, 1)
        r = 0.165 + 0.470 * v ** 0.70 + 0.05 * v * np.sin(a * 2) ** 2
        tooth = 0.045 * np.abs(((u * 18) % 1) - 0.5) * 2 * step(0.85, 1.0, v)
        return np.stack([-0.86 + r * np.cos(a) * (0.86 - 0.04 * front) + 0.0 * v, r * np.sin(a) * 1.02, 1.190 - 0.36 * v ** 1.7 - 0.08 * v * np.abs(np.sin(a)) ** 2 - tooth + 0.05 * v * front], -1)
    m.add(sheet(shawl, (26, 5), (200, 50), 0.020, woven).on("matron").set(ghost=True, dens=1.0))
    swell(m, {"head": 1.24, **{k: (1.24, "head") for k in ("jaw", "ends", "lid")}})
    brood_pit_moves.clips(m)
    m.build(textures)
    return m
