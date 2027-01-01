"""The Dew Still: a stalk that winds up to three bells, and four cupped leaves that hand the dew on, one to the next, down into a bowl.
At the bowl drinks a snail; its shell is the owner's. It looks along -y, as all houses do."""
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
SNAIL = V(0.56, -0.60, 0.05)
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
        out.append(ball(0.105, 8, 32, dew()).scale(1.1, 1.1, 0.35).move(*(b + (0, 0, 0.035))).on(f"cup{i}").set(name="puddle", ghost=True, alone=True))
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

    def pool(c):
        q = np.hypot(c.P[:, 0] - BOWL[0], c.P[:, 1] - BOWL[1]) / 0.36
        k = np.sin(q * 15 + 0.8 * hand(c.P, 0.3, 4))
        a = mix(tile(c, "#6fc797"), tile(c, "#b6efc8"), step(-0.1, 0.1, k))
        a = mix(a, tile(c, DEW_CORE), step(0.55, 0.40, q))
        d = plain(c, a, 0.3, edgy=0.0)
        d["emit"][:] = 0.8
        return d
    out.append(ball(0.365, 10, 48, pool).scale(1, 1, 0.16).move(*(BOWL + (0, 0, 0.07))).on("pool").set(name="pool", dens=0.9, alone=True))
    for k in (0, 1):
        out.append(lathe([(-0.10, 0.0), (-0.085, 0.060), (-0.02, 0.092), (0.04, 0.070), (0.10, 0.030), (0.16, 0.0)], 9, 34, dew(), 0.012, "z").on(f"drop{k}").set(name="drop", ghost=True, alone=True))
    return out


def snail():
    """It looks along -x, toward the bowl."""
    at = SNAIL
    own = lambda c: c.P - at

    def skin(c):
        p = own(c)
        a = mix(tile(c, "#a98a62"), tile(c, "#dcc79c"), step(0.0, 0.5, c.N[:, 2] + 0.3 * hand(c.P, 0.08, 3)))
        return plain(c, mix(a, tile(c, "#8a6a4a"), step(0.05, 0.03, p[:, 2])), 0.4, edge="#f0e2bc", edgy=0.4)
    L = lambda pts, r: Limb([at + V(*p) for p in pts], r, 0.003, 0, 0.05)
    out = [grown([L([(0.24, 0.02, 0.03), (0.08, 0, 0.055), (-0.10, 0, 0.06), (-0.22, 0, 0.13), (-0.27, 0, 0.21)], [0.025, 0.085, 0.095, 0.080, 0.075])], 360, 0.02, 0.008, skin).on(lambda v: {"snail": 1 - smooth((at[0] - 0.10 - v[:, 0]) / 0.10), "snailhead": smooth((at[0] - 0.10 - v[:, 0]) / 0.10)}).set(name="snail", dens=1.3, ghost=True)]
    for q in (1, -1):
        r = at + V(-0.28, 0.04 * q, 0.25)
        t = r + V(-0.06, 0.06 * q, 0.15)
        out.append(limb([r, (r + t) / 2, t], [0.020, 0.016, 0.014], (5, 3), (14, 16), spike("#dcc79c", "#a98a62", 0.1), up=(1, 0, 0)).on(f"horn.{'L' if q > 0 else 'R'}").set(name="horn", ghost=True))
        out.append(ball(0.034, 7, 24, lambda c: plain(c, mix(tile(c, "#f4ead0"), tile(c, "#20160f"), step(0.1, 0.25, -c.N[:, 0])), 0.3, edgy=0.0)).move(*t).on(f"horn.{'L' if q > 0 else 'R'}").set(name="snail's eye", dens=1.5, ghost=True))

    def shell(c):
        """A whorl of the owner's colour on both sides, with a cream line winding in."""
        p = own(c) - V(0.05, 0, 0.255)
        r, a = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 2], p[:, 0])
        w = (r / 0.088 - a / TAU) % 1.0
        line = step(0.20, 0.12, np.minimum(w, 1 - w))
        g = 0.42 + 0.16 * step(0.3, 0.6, w)
        k = (1 - line)
        col = mix(np.repeat(g[:, None], 3, 1).astype(np.float32), tile(c, "#ead9ac"), line)
        return plain(c, col, 0.35, edge="#e0d8c8", edgy=0.4, team=k.astype(np.float32))
    out.append(ball(1.0, 15, 70, shell).scale(0.225, 0.150, 0.225).move(*(at + V(0.05, 0, 0.255))).on("shell").set(name="shell", dens=1.5, ghost=True))
    return out


def dew_still(textures=True):
    m = Model("dew_still", "plants")
    m.zoom = 0.95
    m.bone("stalk0", STEM[0])
    m.bone("stalk1", STEM[2], "stalk0")
    m.bone("stalk2", STEM[3] * 0.5 + STEM[4] * 0.5, "stalk1")
    for i, (a, b, c_) in enumerate(CUPS):
        m.bone(f"cup{i}", a, "stalk2" if i == 0 else "stalk1" if i < 3 else "stalk0")
    for i, b in enumerate(BELLS):
        m.bone(f"bell{i}", V(*b) + (0, 0, 0.27), "stalk2")
    for n, q in (("flagL", -1), ("flagR", 1)):
        m.bone(n, STEM[4] + V(0, 0.02, 0.06), "stalk2")
    m.bone("leaf", STEM[4] + V(0.5, 0, 0.2), "stalk2")
    m.bone("bowl", BOWL - (0, 0, 0.09))
    m.bone("pool", BOWL + (0, 0, 0.05), "bowl")
    m.bone("glow", BOWL + (0, 0, 0.20), "bowl")
    m.bone("tip", BELLS[1], "stalk2")
    for k in (0, 1):
        m.bone(f"drop{k}", (0, 0, 0))
    m.bone("snail", SNAIL)
    m.bone("snailhead", SNAIL + (-0.12, 0, 0.07), "snail")
    m.bone("shell", SNAIL + (0.05, 0, 0.10), "snail")
    for s, q in (("L", 1), ("R", -1)):
        m.bones[f"horn.{s}"] = (tuple(SNAIL + V(-0.28, 0.04 * q, 0.25)), "snailhead")
    m.add(stalk(), cups(), bells(), bowl(), snail())
    import dew_still_motion
    dew_still_motion.clips(m)
    m.build(textures)
    return m
