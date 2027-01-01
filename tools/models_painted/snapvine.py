"""The Snapvine: a flytrap that has let go of the ground. Two freckled lobes with long lashes are all its head, wine-red within, with
green light in the throat; lime leaves with a rim of wine carry it like the wings of a ray, and vines with little traps of their own
trail behind. On its back lies a saddle cloth, the owner's. It snaps at whatever flies by."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

H = 0.92
OUT, OUT_DARK, OUT_PALE = "#8c9a7e", "#4d6357", "#c3c6a2"
WINE, WINE_DARK, WINE_PALE = "#a12c56", "#561732", "#d8788a"
LIME, LIME_CORE = "#8dff5a", "#f6ffe6"
STEM, STEM_DARK, STEM_PALE = "#573a38", "#2a181d", "#a07a66"
VINES = [(0.10, 0.84, 0.10, 0.05), (-0.10, 0.84, 0.10, 0.05), (0.15, 0.72, 0.38, -0.08), (-0.15, 0.72, 0.38, -0.08)]


def own_leaf(lit):
    """Its wings: the lime of its lobes, wine at the root and along the rim."""
    def skin(c, info):
        d = blade(OUT, OUT_DARK, OUT_PALE, veins=0.5, rim=0.0, root=0.9, lit=lit)(c, info)
        t, s, w = where_on(c, info)
        k = np.maximum(step(0.20, 0.10, t + 0.10 * s), step(0.070, 0.055, w - s * w) * step(0.06, 0.14, w))
        d["col"] = mix(d["col"], tile(c, WINE), k)
        return d
    return skin


def lobe_skin(up):
    def skin(c, info):
        t, s, w = where_on(c, info)
        inner = c.q[:, 2] < -0.5
        x = w - s * w
        # without: pale, darker to the hinge, freckles of wine toward the rim
        k = step(0.05, 0.50, t + 0.2 * hand(c.P, 0.25, 3))
        a = mix(mix(tile(c, OUT_DARK), tile(c, OUT), k), tile(c, OUT_PALE), step(0.55, 0.70, t + 0.25 * hand(c.P, 0.3, 7)) * 0.8)
        rib = np.abs(((t * 5 - s * 1.2) % 1.0) - 0.5) * 2
        a = mix(a, a * 0.80, step(0.88, 0.96, rib))
        g = np.stack([c.P[:, 0] / 0.13, c.P[:, 1] / 0.12 + 0.5 * (np.floor(c.P[:, 0] / 0.13) % 2)], 1)
        f = np.hypot((g[:, 0] % 1) - 0.5 + 0.3 * hand(c.P, 0.3, 8), (g[:, 1] % 1) - 0.5)
        a = mix(a, tile(c, WINE), step(0.27, 0.20, f) * step(0.18, 0.35, t))
        # within: wine, with pale veins running to the rim
        v = np.abs(np.sin(np.arctan2(c.P[:, 1], c.P[:, 0] + 0.1) * 11))
        b = mix(tile(c, WINE_DARK), tile(c, WINE), step(0.10, 0.45, t))
        b = mix(b, tile(c, WINE_PALE), step(0.22, 0.10, v) * step(0.25, 0.5, t) * 0.7)
        a = np.where(inner[:, None], b, a)
        rim = step(0.060, 0.045, x) * step(0.06, 0.12, t)
        a = mix(a, tile(c, WINE), rim)
        d = plain(c, a, 0.6, edge=OUT_PALE, edgy=0.25)
        return d
    return skin


def lobes():
    out = []
    for n, q in (("upper", 1), ("lower", -1)):
        p = [V(-0.06, 0, H + 0.10 * q), V(0.20, 0, H + 0.33 * q), V(0.62, 0, H + 0.34 * q), V(0.98, 0, H + 0.11 * q)]
        part = leaf(p, 0.52, [V(-0.9, 0, 0.6 * q), V(-0.35, 0, q), V(0.35, 0, q), V(0.9, 0, 0.7 * q)], cup=0.95, keel=0.10, profile=[0.42, 0.72, 0.92, 1.0, 1.0, 0.92, 0.74, 0.40], thick=0.060, lo=(8, 9), puff=0, hi=(110, 130), skin=lobe_skin(q))
        hv = np.asarray(part.hi.v)
        out.append(part.on(n).set(name="lobe", dens=1.15))
        mid = V(0.42, 0, 0)
        for k, deg in enumerate(np.linspace(-112, 112, 11) + (0 if q > 0 else 10.2)):
            if q < 0 and k == 10:
                continue
            a = math.radians(deg)
            d = V(math.cos(a), math.sin(a), 0)
            far = (hv - mid) @ d
            side = np.abs((hv - mid) @ V(-d[1], d[0], 0))
            far = np.where(side < 0.035, far, -9)
            o = hv[np.argsort(far)[-6:]].mean(0)
            l = 0.27 if abs(deg) < 70 else 0.21
            e = norm(d + V(0, 0, -0.55 * q))
            out.append(limb([o - d * 0.03, o + e * l * 0.55 + d * 0.03, o + e * l * 0.85 - V(0, 0, 0.09 * q)], [0.032, 0.023, 0.0], (5, 4), (18, 34), spike("#e4d9bd", WINE, 0.22)).on(n).set(name="lash", dens=0.75))
    out.append(ball(0.135, 13, 40, amber(LIME_CORE, LIME, by=lambda c: 0.62 + 0.45 * np.sin(5 * c.N[:, 2] + 4 * hand(c.P, 0.12, 3)))).move(0.10, 0, H).on("throat").set(name="throat", dens=0.9, alone=True))
    # two bright beads at the hinge that look about
    for y in (1, -1):
        b = V(-0.02, 0.20 * y, H + 0.24)
        e = V(0.03, 0.27 * y, H + 0.40)
        bone = "eye.L" if y > 0 else "eye.R"
        out.append(limb([b, b * 0.5 + e * 0.5 + (-0.02, 0.02 * y, 0), e], [0.045, 0.034, 0.030], (6, 4), (20, 24), spike(STEM_PALE, STEM_DARK, 0.2)).on(bone).set(name="stalk", dens=0.8))
        out.append(ball(0.066, 8, 28, lambda c: dict(plain(c, mix(tile(c, "#1a1416"), tile(c, LIME_CORE), step(0.45, 0.62, c.N[:, 0] * 0.8 + c.N[:, 2] * 0.5)), 0.3, edgy=0.0), emit=step(0.45, 0.62, c.N[:, 0] * 0.8 + c.N[:, 2] * 0.5))).move(*e).on(bone).set(name="eye", dens=1.5))
    return out


def body():
    l = [Limb([V(0.02, 0, H), V(-0.22, 0, H), V(-0.50, 0, H + 0.01), V(-0.74, 0, H + 0.03)], [0.17, 0.215, 0.165, 0.09], 0.014, 0.8, 0.09)]
    for y, long, wide, z in VINES:
        o = V(-0.62, y * 0.8, H + 0.02)
        l.append(Limb([V(-0.45, y * 0.5, H), o, o + (-0.14, y * 0.3, 0)], [0.09, 0.062, 0.045], 0.008, 1, 0.07))
    out = [grown(l, 760, 0.028, 0.0105, wood(STEM, STEM_DARK, STEM_PALE)).on("body").set(name="stem", dens=0.9, reach=0.05)]

    def cloth(c, info):
        """The owner's, and the only thing of it: a saddle cloth with a darker hem."""
        t, s, w = where_on(c, info)
        g = 0.60 - 0.20 * step(0.055, 0.045, w - s * w) + 0.08 * step(-0.1, 0.1, c.q[:, 0]) - 0.18 * step(0.020, 0.012, np.abs(c.q[:, 0]))
        g = np.where(c.q[:, 2] < -0.5, g * 0.6, g)
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.9, edgy=0.3, team=np.ones(c.n, np.float32))
    p = [V(-0.08, 0, H + 0.215), V(-0.28, 0, H + 0.250), V(-0.50, 0, H + 0.225), V(-0.76, 0, H + 0.150)]
    out.append(leaf(p, 0.315, [V(0, 0, 1)] * 4, cup=0.85, keel=0.0, profile=[0.80, 0.95, 1.0, 1.0, 1.0, 0.95, 0.85], thick=0.030, lo=(7, 6), puff=0, skin=cloth).on("body").set(name="saddle cloth", dens=1.1))
    for i, (y, long, wide, z) in enumerate(VINES):
        q = 1 if y > 0 else -1
        o = V(-0.70, y, H + 0.02)
        p = [o, o + (-long * 0.33, q * wide * 0.5, z * 0.6 + 0.03), o + (-long * 0.68, q * wide * 0.95, z), o + (-long, q * wide * 0.8, z - 0.05)]
        out.append(limb(p, [0.048, 0.036, 0.027, 0.018], (6, 10), (20, 110), spike(STEM_PALE, STEM_DARK, 0.35)).on(chain([f"vine{i}", f"vineb{i}"], [p[0], p[1] * 0.4 + p[2] * 0.6, p[3]])).set(name="vine", dens=0.7))
        d = norm(p[3] - p[2])
        if i > 1:       # a trap as small as a hand
            for u in (1, -1):
                a = p[3]
                r = [a, a + d * 0.08 + (0, 0, 0.055 * u), a + d * 0.18 + (0, 0, 0.060 * u), a + d * 0.27 + (0, 0, 0.022 * u)]
                out.append(leaf(r, 0.090, [V(0, 0, u)] * 4, cup=0.8, keel=0.1, profile=[0.4, 0.8, 1, 1, 0.8, 0.4], thick=0.018, lo=(4, 4), puff=0, hi=(36, 40), skin=lobe_skin(u)).on(f"snap{i}{'u' if u > 0 else 'd'}").set(name="little trap", dens=1.0))
        else:
            a = p[3] - d * 0.05
            out.append(leaf([a, a + d * 0.13, a + d * 0.30, a + d * 0.46], 0.125, [V(0, 0, 1)] * 4, cup=0.5, keel=0.14, profile="broad", thick=0.020, lo=(4, 5), puff=0, veins=4, skin=own_leaf(1)).on(f"vineb{i}").set(name="tail leaf", dens=0.9))
    return out


def wing():
    out = []
    for k, (o, d, l, w, lit) in enumerate(((V(-0.12, 0.15, H + 0.07), V(0.06, 1, 0), 0.96, 0.29, 1), (V(-0.34, 0.12, H + 0.06), V(-0.60, 0.95, 0), 0.84, 0.25, -1))):
        d = norm(d)
        b = V(-0.22, -0.04, 0)
        p = [o, o + d * l * 0.33 + (0, 0, 0.06), o + d * l * 0.70 + b * 0.35 + (0, 0, 0.05), o + d * l + b + (0, 0, -0.04)]
        out.append(leaf(p, w, [V(0, 0, 1)] * 4, cup=0.40, keel=0.12, profile="broad", thick=0.028, lo=(6, 8), puff=0, veins=7, hi=(70, 96), skin=own_leaf(lit)).on(chain([f"wing{k}.L", f"wingk{k}.L"], [p[0], p[1] * 0.4 + p[2] * 0.6, p[3]])).set(name="wing", dens=1.0))
    return both(*out)


def snapvine(textures=True):
    m = Model("snapvine", "plants", ground=False)
    m.bone("body", (-0.25, 0, H))
    m.bone("neck", (-0.10, 0, H), "body")
    m.bone("upper", (-0.05, 0, H + 0.03), "neck")
    m.bone("lower", (-0.05, 0, H - 0.03), "neck")
    m.bone("throat", (0.10, 0, H), "neck")
    for y, s in ((1, "L"), (-1, "R")):
        m.bone(f"eye.{s}", (-0.02, 0.20 * y, H + 0.24), "upper")
    for k, (o, d, l) in enumerate(((V(-0.12, 0.15, H + 0.07), V(0.06, 1, 0), 0.96), (V(-0.34, 0.12, H + 0.06), V(-0.60, 0.95, 0), 0.84))):
        d = norm(d)
        m.bone(f"wing{k}.L", o, "body")
        m.bone(f"wingk{k}.L", o + d * l * 0.55 + V(-0.05, 0, 0.055), f"wing{k}.L")
    for i, (y, long, wide, z) in enumerate(VINES):
        q = 1 if y > 0 else -1
        o = V(-0.70, y, H + 0.02)
        p1, p2 = o + (-long * 0.33, q * wide * 0.5, z * 0.6 + 0.03), o + (-long * 0.68, q * wide * 0.95, z)
        m.bone(f"vine{i}", o, "body")
        m.bone(f"vineb{i}", p1 * 0.4 + p2 * 0.6, f"vine{i}")
        if i > 1:
            e = o + (-long, q * wide * 0.8, z - 0.05)
            m.bone(f"snap{i}u", e, f"vineb{i}")
            m.bone(f"snap{i}d", e, f"vineb{i}")
    m.bone("tip", (0.42, 0, H), "neck")
    m.add(lobes(), body(), wing())
    import snapvine_motion
    snapvine_motion.clips(m)
    m.build(textures)
    return m
