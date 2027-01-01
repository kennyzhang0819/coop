"""The Dew Still: a stalk that winds up to three bells, and four cupped leaves that hand the dew on, one to the next, down into a bowl.
At the bowl drinks a fat ladybird; its wing cases are the owner's. It looks along -y, as all houses do."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

GREEN, GREEN_DARK, GREEN_PALE = "#4a7a4e", "#22432f", "#93b377"
DEW, DEW_CORE = "#8fdcae", "#f4fff2"
STEM = np.array([(0.02, 0.40, 0.0), (0.10, 0.44, 0.45), (-0.10, 0.46, 0.95), (0.10, 0.44, 1.45), (-0.02, 0.36, 1.95), (-0.02, 0.06, 2.30), (-0.02, -0.16, 2.24)])
# each leaf: where it leaves the stalk, where its hollow is, where it lets the drop go
CUPS = [(V(0.03, 0.42, 1.60), V(0.36, 0.10, 1.68), V(0.50, -0.10, 1.56)),
        (V(0.0, 0.44, 1.22), V(-0.34, 0.06, 1.27), V(-0.50, -0.14, 1.14)),
        (V(-0.06, 0.45, 0.84), V(0.38, 0.00, 0.88), V(0.54, -0.22, 0.75)),
        (V(0.04, 0.44, 0.46), V(-0.36, -0.06, 0.52), V(-0.44, -0.30, 0.40))]
BOWL = V(0.02, -0.46, 0.14)
BEETLE = V(0.54, -0.58, 0.03)
BELLS = ((-0.26, 0.02, 1.98), (0.02, -0.20, 2.10), (0.26, 0.06, 1.94))


def dew(by=None):
    return amber(DEW_CORE, DEW, by)


def stalk():
    l = [Limb(STEM[:5], [0.17, 0.135, 0.115, 0.095, 0.075], 0.014, 3, 0.07)]
    for i, (a, far) in enumerate(((-148, 0.90), (-28, 0.86), (20, 0.90), (72, 0.60), (118, 0.62), (165, 0.90))):
        a = math.radians(a)
        o = V(0.02, 0.36, 0)
        d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * (-1) ** i
        l.append(Limb([o + (0, 0, 0.30), o + d * 0.24 + (0, 0, 0.20), o + d * 0.55 * far / 0.9 + s * 0.07 + (0, 0, 0.10), o + d * far + (0, 0, 0.02)], [0.12, 0.11, 0.075, 0.016], 0.016, 3, 0.06))
    names = ["stalk0", "stalk1", "stalk2"]
    out = [grown(l, 1500, 0.035, 0.011, wood("#5a4a35", "#2b2420", "#93835f", moss=0.6, foot=0.2), cut=lambda x: 0.004 - x[:, 2]).on(chain(names, [STEM[0], STEM[2], STEM[3] * 0.5 + STEM[4] * 0.5, STEM[4]])).set(name="stalk", dens=0.9, reach=0.05)]
    out.append(limb([STEM[4] - (0, 0, 0.06), STEM[4] + (0, -0.03, 0.14), STEM[5], STEM[6]], [0.075, 0.065, 0.045, 0.026], (7, 8), (30, 60), spike("#7c9c58", "#4a6a3e", 0.1), up=(1, 0, 0)).on("stalk2").set(name="crook"))
    return out


def cups():
    out = []
    for i, (a, b, c_) in enumerate(CUPS):
        side = 1 if b[0] > 0 else -1
        p = [a, a * 0.55 + b * 0.45 + (0, 0, 0.10), b + (0, 0, 0.0), b * 0.45 + c_ * 0.55 + (0, 0, 0.01), c_]
        up = V(-0.18 * side, -0.10, 1)
        out.append(leaf(p, 0.285, [up, up, up, norm(up + V(0.2 * side, -0.2, 0)), norm(up + V(0.3 * side, -0.3, 0))], cup=-0.85, keel=-0.10, profile=[0.16, 0.34, 0.86, 1.0, 0.92, 0.62, 0.30, 0.05], thick=0.035, lo=(7, 8), puff=0, veins=5, hi=(72, 96), skin=blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.8, lit=side, veins=0.8)).on(f"cup{i}").set(name="cup", dens=1.05))
        # what always stands in its hollow
        out.append(ball(0.105, 8, 32, dew()).scale(1.1, 1.1, 0.35).move(*(b + (0, 0, 0.035))).on(f"puddle{i}").set(name="puddle", ghost=True, alone=True))
    return out


def bells():
    """Lilies of the valley, cream, with the light of the dew in them. Between them two long leaves of the owner's."""
    out = []
    for i, (x, y, z) in enumerate(BELLS):
        top = V(x, y, z + 0.27)
        root = [V(-0.02, 0.18, 2.24), V(-0.02, -0.14, 2.25), V(-0.02, 0.16, 2.25)][i]
        out.append(limb([root, (root + top) / 2 + (0, 0, 0.07), top + (0, 0, 0.0)], [0.026, 0.022, 0.022], (5, 4), (16, 24), spike("#93b377", "#4a6a3e", 0.1), up=(0, 1, 0.2)).on("stalk2").set(name="string", dens=0.5))

        def skin(c, top=top):
            a = np.arctan2(c.P[:, 1] - top[1], c.P[:, 0] - top[0])
            inn = ((c.N[:, 2] < -0.2) | (c.q[:, 2] < 0.10) & (c.q[:, 0] < -0.20)).astype(np.float32)
            k = step(-0.1, 0.4, c.N[:, 2] - 0.5 * c.N[:, 0])
            g = mix(tile(c, "#c9bd98"), tile(c, "#efe7cd"), k)
            g = mix(g, tile(c, "#9dae6a"), step(-0.10, -0.03, c.q[:, 0]) * 0.8)
            g = g * (1 - 0.22 * step(0.90, 0.97, np.abs(np.cos(a * 3))))[:, None]
            d = plain(c, g, 0.6, edge="#fff8e0", edgy=0.5)
            d["col"] = mix(d["col"], tile(c, DEW_CORE), inn)
            d["emit"] = inn * 0.9
            return d
        out.append(lathe([(0.0, 0.0), (0.0, 0.045), (-0.05, 0.115), (-0.15, 0.150), (-0.23, 0.155), (-0.28, 0.200), (-0.27, 0.170), (-0.22, 0.125), (-0.16, 0.11), (-0.15, 0.0)], 12, 60, skin, 0.008, "z").move(*top).on(f"bell{i}").set(name="bell", dens=1.15, ghost=True))
    g = lambda lit: blade(team=1.0, rim=0.7, lit=lit, veins=0.4)
    for q in (1, -1):
        b = STEM[4] + V(0, 0.02, 0.06)
        p = [b, b + (0.20 * q, 0.05, 0.22), b + (0.46 * q, 0.04, 0.24), b + (0.72 * q, 0.0, 0.02)]
        out.append(leaf(p, 0.125, [V(0, -0.5, 1), V(-0.2 * q, -0.5, 1), V(0.2 * q, -0.4, 1), V(0.7 * q, -0.3, 1)], cup=0.5, keel=0.1, profile="blade", thick=0.028, lo=(5, 7), puff=0, veins=4, skin=g(q)).on("flagL" if q < 0 else "flagR").set(name="ribbon", dens=1.0))
    return out


def bowl():
    out = []
    for k in range(8):
        a = TAU * k / 8 + 0.2
        d = V(math.cos(a), math.sin(a), 0)
        p = [BOWL + d * 0.06 - (0, 0, 0.09), BOWL + d * 0.27 - (0, 0, 0.03), BOWL + d * 0.38 + (0, 0, 0.11), BOWL + d * 0.47 + (0, 0, 0.21)]
        out.append(leaf(p, 0.20, [V(0, 0, 1), norm(V(0, 0, 1) - d * 0.3), norm(V(0, 0, 0.7) - d), norm(V(0, 0, 0.9) - d)], cup=-0.35, keel=-0.05, profile="broad", thick=0.028, lo=(5, 6), puff=0, veins=5, skin=blade("#6f9152", "#31553a", "#c3cf8e", rim=0.6, lit=1 if k % 2 else -1)).on("bowl").set(name="petal", dens=0.8))

    def pool(c, dull=False):
        q = np.hypot(c.P[:, 0] - BOWL[0], c.P[:, 1] - BOWL[1]) / 0.36
        k = np.sin(q * 15 + 0.8 * hand(c.P, 0.3, 4))
        if dull:
            return plain(c, mix(tile(c, "#2f5a4c"), tile(c, "#3d6d5a"), step(-0.1, 0.1, k)), 0.3, edgy=0.0)
        a = mix(tile(c, "#6fc797"), tile(c, "#b6efc8"), step(-0.1, 0.1, k))
        a = mix(a, tile(c, DEW_CORE), step(0.55, 0.40, q))
        d = plain(c, a, 0.3, edgy=0.0)
        d["emit"][:] = 0.8
        return d
    out.append(ball(0.365, 10, 48, pool).scale(1, 1, 0.16).move(*(BOWL + (0, 0, 0.07))).on("shine").set(name="shine", dens=0.9, alone=True))
    out.append(ball(0.365, 8, 40, lambda c: pool(c, True)).scale(1, 1, 0.10).move(*(BOWL + (0, 0, 0.065))).on("pool").set(name="pool", dens=0.7, alone=True))          # what one sees when it is empty
    for k in (0, 1):
        out.append(lathe([(-0.10, 0.0), (-0.085, 0.060), (-0.02, 0.092), (0.04, 0.070), (0.10, 0.030), (0.16, 0.0)], 9, 34, dew(), 0.012, "z").on(f"drop{k}").set(name="drop", ghost=True, alone=True))
    return out


def ladybird():
    """Fat and round, looking along -x, toward the bowl; its wing cases are the owner's."""
    at = BEETLE
    mid = at + V(0.06, 0, 0.13)
    R = V(0.235, 0.205, 0.215)
    out = [ball(1.0, 9, 36, lambda c: plain(c, mix(tile(c, "#1d1715"), tile(c, "#40352e"), step(0.1, 0.6, c.N[:, 2])), 0.5, edge="#6a5a4c", edgy=0.3)).scale(R[0] * 0.90, R[1] * 0.88, 0.10).move(*(mid - (0, 0, 0.02))).on("beetle").set(name="belly", dens=0.7, ghost=True)]

    def case(c):
        p = (c.P - mid) / R
        g = 0.44 + 0.12 * step(0.1, 0.6, c.N[:, 2])
        col = np.repeat(g[:, None], 3, 1).astype(np.float32)
        d = np.full(c.n, 9.0)
        for x, y, r in ((-0.52, 0.50, 0.20), (0.06, 0.34, 0.23), (0.10, 0.84, 0.20), (0.62, 0.44, 0.21)):
            q = norm(V(x, y, math.sqrt(max(0.02, 1 - x * x - y * y))))
            n = norm(p * (1, 1, 1))
            d = np.minimum(d, np.linalg.norm(np.column_stack([n[:, 0], np.abs(n[:, 1]), n[:, 2]]) - q, axis=1) / r)
        dot = step(1.0, 0.92, d)
        seam = step(0.050, 0.035, np.abs(p[:, 1])) * (p[:, 2] > 0)
        under = ((c.q[:, 2] < -0.5)).astype(np.float32)
        dark = np.maximum(np.maximum(dot, seam), under)
        return plain(c, mix(col, tile(c, "#1d1512"), dark), 0.3, edge="#d8d0c8", edgy=0.4, team=(1 - dark).astype(np.float32))
    for q, s in ((1, "L"), (-1, "R")):
        def fn(u, v, q=q):
            a = np.pi * (1 - u if q > 0 else u)                        # from the front round its flank to the back
            b = v * 0.5 * np.pi
            n = np.stack([-np.cos(a) * np.cos(b), q * np.sin(a) * np.cos(b), np.sin(b)], -1)
            return mid + n * R
        out.append(sheet(fn, (9, 5), (72, 44), 0.018, case).on(f"case.{s}").set(name="wing case", dens=1.5, ghost=True, soft=70))
        p = [mid + V(-0.06, 0.05 * q, 0.10), mid + V(0.10, 0.12 * q, 0.14), mid + V(0.30, 0.15 * q, 0.10)]
        out.append(leaf(p, 0.10, (0, 0, 1), cup=0.2, profile="petal", thick=0.012, lo=(3, 4), puff=0, veins=4, skin=blade("#d8ceaa", "#b79a68", "#f6f0da", rim=0.6, lit=q)).on(f"wing.{s}").set(name="wing", dens=0.6, ghost=True))
        for k, x in enumerate((-0.10, 0.04, 0.17)):
            o = mid + V(x, 0.15 * q, -0.05)
            out.append(limb([o, o + (0.01 * (k - 1), 0.08 * q, 0.03), o + (0.03 * (k - 1), 0.125 * q, -0.085)], [0.024, 0.020, 0.014], (4, 4), (14, 18), spike("#40352e", "#1d1715", 0.1), up=(1, 0, 0)).on("beetle").set(name="leg", dens=0.5, ghost=True))

    def face(c):
        p = c.P - (mid + V(-0.265, 0, 0.01))
        a = mix(tile(c, "#1d1715"), tile(c, "#3c322c"), step(0.1, 0.6, c.N[:, 2]))
        a = mix(a, tile(c, "#efe3c0"), step(0.056, 0.048, np.hypot(np.abs(p[:, 1]) - 0.100, 1.0 * (p[:, 2] - 0.050))) * (p[:, 0] > -0.06))
        e = np.hypot(np.abs(p[:, 1]) - 0.055, p[:, 2] - 0.040) + 9 * (p[:, 0] > -0.055)
        a = mix(a, tile(c, "#f8efd6"), step(0.036, 0.030, e))
        a = mix(a, tile(c, "#140e0c"), step(0.020, 0.015, e))
        return plain(c, a, 0.35, edge="#8a7a6a", edgy=0.3)
    out.append(ball(1.0, 10, 50, face).scale(0.118, 0.155, 0.125).move(*(mid + V(-0.265, 0, 0.01))).on("beetlehead").set(name="ladybird's head", dens=1.7, ghost=True))
    for q, s in ((1, "L"), (-1, "R")):
        r = mid + V(-0.335, 0.05 * q, 0.09)
        out.append(limb([r, r + V(-0.06, 0.05 * q, 0.09), r + V(-0.12, 0.07 * q, 0.11), r + V(-0.15, 0.08 * q, 0.10)], [0.013, 0.011, 0.012, 0.022], (4, 5), (12, 22), spike("#40352e", "#1d1715", 0.1), up=(0, 1, 0.3)).on(f"horn.{s}").set(name="feeler", dens=0.7, ghost=True))
    return out


def dew_still(textures=True):
    m = Model("dew_still", "plants")
    m.zoom = 0.95
    m.bone("stalk0", STEM[0])
    m.bone("stalk1", STEM[2], "stalk0")
    m.bone("stalk2", STEM[3] * 0.5 + STEM[4] * 0.5, "stalk1")
    for i, (a, b, c_) in enumerate(CUPS):
        m.bone(f"cup{i}", a, "stalk2" if i == 0 else "stalk1" if i < 3 else "stalk0")
    for i, (a, b, c_) in enumerate(CUPS):
        m.bone(f"puddle{i}", b, f"cup{i}")
    for i, b in enumerate(BELLS):
        m.bone(f"bell{i}", V(*b) + (0, 0, 0.27), "stalk2")
    for n, q in (("flagL", -1), ("flagR", 1)):
        m.bone(n, STEM[4] + V(0, 0.02, 0.06), "stalk2")
    m.bone("leaf", STEM[4] + V(0.5, 0, 0.2), "stalk2")
    m.bone("bowl", BOWL - (0, 0, 0.09))
    m.bone("pool", BOWL + (0, 0, 0.05), "bowl")
    m.bone("shine", BOWL + (0, 0, 0.06), "pool")
    m.bone("glow", BOWL + (0, 0, 0.20), "bowl")
    m.bone("tip", BELLS[1], "stalk2")
    for k in (0, 1):
        m.bone(f"drop{k}", (0, 0, 0))
    m.bone("beetle", BEETLE)
    m.bone("beetlehead", BEETLE + (-0.10, 0, 0.13), "beetle")
    for s, q in (("L", 1), ("R", -1)):
        m.bones[f"case.{s}"] = (tuple(BEETLE + V(-0.13, 0.02 * q, 0.26)), "beetle")
        m.bones[f"wing.{s}"] = (tuple(BEETLE + V(0.0, 0.05 * q, 0.23)), "beetle")
        m.bones[f"horn.{s}"] = (tuple(BEETLE + V(-0.24, 0.05 * q, 0.20)), "beetlehead")
    m.add(stalk(), cups(), bells(), bowl(), ladybird())
    import dew_still_motion
    dew_still_motion.clips(m)
    m.info["fills"] = {"turn": ["puddle3", "puddle2", "puddle1", "puddle0"], "with": "shine", "any": ["drop0", "drop1"]}
    m.build(textures)
    return m
