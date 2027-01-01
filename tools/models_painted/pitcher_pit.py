"""The Pitcher: a pitcher plant as tall as an Ironbark, with a lip of the owner's colour, that spits its seeds. In its mouth lives a tree
frog, and nobody who hides escapes those eyes. It looks along -y; the view turns it to whom it shoots."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain
from rover import ring as hollow

GREEN, GREEN_DARK, GREEN_PALE = "#4a7a4e", "#22432f", "#93b377"
AXIS = np.array([(0, 0.02, 0.10), (0, 0.24, 0.42), (0, 0.30, 0.85), (0, 0.13, 1.24), (0, -0.16, 1.52)])
LONG = 1.52
MOUTH = AXIS[-1]
OUT = norm(AXIS[-1] - AXIS[-2])                       # where the mouth looks
BACK = np.cross(OUT, V(1, 0, 0))                      # along the mouth, toward its hinge


def bend(v):
    """A thing turned along +z becomes one that follows the pitcher."""
    v = np.asarray(v, float)
    t = v[:, 2] / LONG
    e = 1e-3
    c = np.clip(t, 0, 1)
    p = spline(AXIS, c)
    d = norm(spline(AXIS, np.minimum(c + e, 1)) - spline(AXIS, np.maximum(c - e, 0)))
    side = np.tile(V(1, 0, 0), (len(v), 1))
    return p + d * ((t - c) * LONG)[:, None] + side * v[:, :1] + np.cross(d, side) * v[:, 1:2]


def on_mouth(x, y, z=0.0):
    """A place in the frame of the mouth: across, toward the hinge, out of it."""
    return MOUTH + V(1, 0, 0) * x + BACK * y + OUT * z


def pitcher():
    def skin(c):
        t, r = c.q[:, 0] / LONG, c.q[:, 2]
        a = np.arctan2(c.N[:, 0], -c.N[:, 1])
        ang = c.q[:, 1]
        n = hand(c.P, 0.35, 5)
        k = step(-0.25, 0.35, c.N[:, 0] * -0.5 + c.N[:, 2] * 0.5 + 0.4 * n)
        g = mix(tile(c, "#3c6a42"), tile(c, "#7c9c58"), k)
        g = mix(g, tile(c, "#b9bd7c"), step(0.55, 0.95, t + 0.12 * n))
        g = mix(g, tile(c, GREEN_DARK), step(0.20, 0.02, t) * 0.7)
        vein = np.abs(np.sin(np.arctan2(c.P[:, 0], -(c.P[:, 1] - spline(AXIS, np.clip(t, 0, 1))[:, 1])) * 5 + 0.5 * np.sin(t * 9)))
        g = mix(g, g * 0.62, step(0.16, 0.08, vein) * step(0.98, 0.9, t))
        spots = step(0.20, 0.28, hand(c.P, 0.13, 17) + 0.28 * (t - 0.72)) * step(0.45, 0.65, t)
        g = mix(g, tile(c, "#7d4634"), spots * 0.9)
        d = plain(c, g, 0.5, 0.0, 0.0, edge=GREEN_PALE, edgy=0.4)
        deep = np.zeros(c.n, np.float32)
        return d
    body = lathe([(0.0, 0.0), (0.0, 0.15), (0.12, 0.27), (0.34, 0.43), (0.62, 0.485), (0.90, 0.445), (1.18, 0.375), (1.38, 0.365), (1.50, 0.415), (1.50, 0.33), (1.30, 0.29), (1.12, 0.30), (1.10, 0.0)], 18, 110, None, 0.03, "z")

    def both_(c):
        d = skin(c)
        inn = ((c.q[:, 2] < 0.345) & (c.q[:, 0] > 1.05)).astype(np.float32)
        deep = np.clip((1.50 - c.q[:, 0]) / 0.36, 0, 1)
        a = mix(mix(tile(c, "#ffcf72"), tile(c, "#f08c1e"), step(0.1, 0.5, deep)), tile(c, "#ffe7a6"), step(0.90, 1.0, deep) * step(0.30, 0.10, c.q[:, 2]))
        d["col"] = mix(d["col"], a, inn)
        d["emit"] = np.maximum(d["emit"], inn * (0.35 + 0.6 * deep))
        return d
    body.skins = [both_]
    body.warp(bend)
    t_ = lambda v: np.clip((np.asarray(v)[:, 2] - 0.55) / 0.55, 0, 1)
    out = [body.on(lambda v: {"belly": 1 - smooth(t_(v)), "neck": smooth(t_(v))}).set(name="pitcher", dens=1.15)]

    # the lip: a fat ribbed roll in the owner's colour
    def lip(c):
        x, y = (c.P - MOUTH) @ V(1, 0, 0), (c.P - MOUTH) @ BACK
        rib = np.abs(((np.arctan2(y, x) / TAU * 26) % 1) - 0.5) * 2
        g = (0.44 + 0.16 * step(0.30, 0.45, rib)) * (0.85 + 0.25 * step(-0.1, 0.5, c.N[:, 2]))
        d = plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.4, edge="#c8c8c8", edgy=0.5, team=np.ones(c.n, np.float32))
        d["h"] = 0.014 * rib
        return d
    a = np.linspace(0, TAU, 9)[:-1]
    prof = [(1.50 + 0.085 * math.sin(k), 0.395 + 0.098 * math.cos(k)) for k in a]
    roll = hollow(lathe([*prof, (prof[0][0] + 0.001, prof[0][1])], 20, 130, lip, 0.0, "z"))
    out.append(roll.warp(bend).on("lip").set(name="lip", dens=1.1, soft=70))
    return out


def lid():
    """It stands up behind the mouth like a sail, so that one sees into it from above, and nods."""
    h = on_mouth(0, 0.40, 0.02)
    p = [h, h + BACK * 0.10 + OUT * 0.14, h + BACK * 0.26 + OUT * 0.34, h + BACK * 0.34 + OUT * 0.60, h + BACK * 0.24 + OUT * 0.86, h + BACK * 0.04 + OUT * 0.98]
    o = [-BACK, norm(OUT * 0.5 - BACK), norm(OUT * 0.3 - BACK), -BACK, norm(-BACK - OUT * 0.4), norm(-BACK - OUT * 0.8)]
    out = [leaf(p, 0.43, o, cup=-0.40, keel=-0.10, profile=[0.20, 0.24, 0.62, 0.96, 1.0, 0.84, 0.50, 0.04], thick=0.040, lo=(7, 9), puff=0, veins=6, hi=(80, 110), skin=blade("#6f9152", "#31553a", "#c3bd7c", rim=0.8, veins=0.8)).on("lid").set(name="lid", dens=1.1, ghost=True)]
    return out


def frog():
    """Only his head and his hands are seen: he sits in the sap to his chin."""
    at = on_mouth(0, -0.07, 0.03)
    out = []

    def coat(c):
        p = c.P - at
        y, z = p @ -BACK, p @ OUT                            # forward, up
        a = mix(tile(c, "#7fa03e"), tile(c, "#b5cf62"), step(0.0, 0.5, c.N @ OUT))
        belly = step(0.02, -0.01, z - 0.02)
        a = mix(a, tile(c, "#e8dcae"), belly)
        mouth = np.abs(z - 0.018 - 0.05 * np.abs(p[:, 0])) < 0.010
        a = mix(a, tile(c, "#4a3a22"), (mouth & (y > 0.0)).astype(np.float32))
        return plain(c, a, 0.45, 0.0, 0.0, edge="#dbe69a", edgy=0.4)
    head = ball(1.0, 12, 56, coat).warp(lambda v: at + np.asarray(v)[:, :1] * V(1, 0, 0) * 0.235 + np.asarray(v)[:, 1:2] * BACK * 0.205 + np.asarray(v)[:, 2:] * OUT * 0.150)
    out.append(head.set(name="frog", dens=1.4))
    low = at + BACK * 0.16 - OUT * 0.22                            # what is only seen as he leaps
    out.append(ball(1.0, 9, 30, coat).warp(lambda v: low + np.asarray(v)[:, :1] * V(1, 0, 0) * 0.16 + np.asarray(v)[:, 1:2] * BACK * 0.15 + np.asarray(v)[:, 2:] * OUT * 0.20).set(name="frog's back", dens=0.6, ghost=True))
    for q in (1, -1):
        out.append(limb([low + V(0.10 * q, 0, 0) - OUT * 0.08, low + V(0.25 * q, 0, 0) + OUT * 0.05 + BACK * 0.04, low + V(0.20 * q, 0, 0) - OUT * 0.22 + BACK * 0.06, low + V(0.27 * q, 0, 0) - OUT * 0.34], [0.065, 0.055, 0.030, 0.022], (6, 6), (20, 30), spike("#b5cf62", "#7fa03e", 0.2)).set(name="frog's leg", dens=0.5, ghost=True))
    for q in (1, -1):
        e = at + V(0.140 * q, 0, 0) - BACK * 0.065 + OUT * 0.130
        look = norm(-BACK * 0.75 + OUT * 0.75 + V(0.45 * q, 0, 0))

        def eye(c, e=e, look=look):
            n = norm(c.P - e)
            f = n @ look
            side = np.abs(n @ norm(np.cross(look, V(1, 0, 0))))
            d = plain(c, tile(c, "#8fae48"), 0.3, edgy=0.0)
            iris = step(0.50, 0.56, f)
            d["col"] = mix(d["col"], tile(c, "#ffb42e"), iris)
            d["emit"] = iris * 0.7
            pupil = ((side / 0.27) ** 2 + (np.sqrt(np.maximum(1 - f * f - side ** 2, 0)) / 0.50) ** 2 < 1).astype(np.float32) * (f > 0)
            d["col"] = mix(d["col"], tile(c, "#1a120c"), pupil)
            d["emit"] = d["emit"] * (1 - pupil)
            return d
        out.append(ball(0.096, 10, 44, eye).move(*e).set(name="eye", dens=1.9))
        h = on_mouth(0.20 * q, -0.37, 0.10)
        for k in (-1, 0, 1):
            f = h + V(0.045 * k, 0, 0)
            out.append(limb([f + BACK * 0.09 + OUT * 0.0, f - BACK * 0.02 + OUT * 0.03 + V(0.012 * k, 0, 0), f - BACK * 0.095 - OUT * 0.02 + V(0.03 * k, 0, 0)], [0.018, 0.020, 0.030], (5, 3), (16, 20), spike("#b5cf62", "#7fa03e", 0.2)).on("hands").set(name="finger", dens=0.9))
    return [p.on("frog") if p.bone == "root" else p for p in out]


def foot():
    l = []
    for i, (a, far) in enumerate(((-58, 1.02), (-8, 0.96), (38, 0.90), (88, 0.90), (140, 0.92), (188, 0.96), (238, 1.02))):
        a = math.radians(a)
        d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * (-1) ** i
        l.append(Limb([(0, 0.05, 0.34), d * 0.28 + (0, 0.04, 0.26), d * 0.58 + s * 0.08 + (0, 0, 0.13), d * far + s * 0.02 + (0, 0, 0.02)], [0.16, 0.135, 0.095, 0.018], 0.016, 3, 0.07))
    out = [grown(l, 1300, 0.04, 0.012, wood(moss=0.35, foot=0.2), cut=lambda x: 0.004 - x[:, 2]).on("root").set(name="roots", dens=0.75, reach=0.06)]
    g = lambda lit: blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.5, lit=lit)
    out += fronds([((0.16, 0.02, 0.22), (1, -0.35, 0.42), 0.80, 0.19, (0.1, 0, 1), g(1), "leafR", 0.26),
                   ((-0.16, 0.02, 0.22), (-1, -0.35, 0.42), 0.80, 0.19, (-0.1, 0, 1), g(-1), "leafL", 0.26),
                   ((0.16, 0.20, 0.22), (0.8, 0.75, 0.5), 0.74, 0.17, (0, 0, 1), g(1), "leafR", 0.22),
                   ((-0.16, 0.20, 0.22), (-0.8, 0.75, 0.5), 0.74, 0.17, (0, 0, 1), g(-1), "leafL", 0.22)], "frond")
    # two young ones, still shut, at its foot
    for q, (x, y, h, s) in (("budL", (-0.58, -0.34, 0.62, 1.0)), ("budR", (0.60, -0.26, 0.48, 0.8))):
        b = V(x, y, 0.06)
        way = V(0.05 * np.sign(x), -0.10, 0)
        out.append(lathe([(0.0, 0.0), (0.02, 0.05), (0.18, 0.125), (0.34, 0.120), (0.48, 0.075), (0.60, 0.0)], 10, 50, lambda c: (lambda k: plain(c, mix(mix(tile(c, "#3c6a42"), tile(c, "#8ba55f"), k), tile(c, "#c3bd7c"), step(0.34, 0.5, c.q[:, 0])), 0.5, edge=GREEN_PALE, edgy=0.4))(step(-0.2, 0.3, c.N[:, 2] - c.N[:, 0] * 0.4)), 0.02, "z").scale(s, s, s * h / 0.58).warp(lambda v, b=b, way=way: np.asarray(v) + b + way * ((np.asarray(v)[:, 2:] / 0.5) ** 2)).on(q).set(name="bud", dens=0.9))
    return out


def pitcher_pit(textures=True):
    m = Model("pitcher_pit", "plants")
    m.zoom = 0.95
    m.bone("belly", (0, 0.05, 0.12))
    m.bone("neck", spline(AXIS, np.array([0.58]))[0], "belly")
    m.bone("lip", MOUTH, "neck")
    m.bone("lid", on_mouth(0, 0.40, 0.02), "neck")
    m.bone("frog", on_mouth(0, -0.05, -0.15), "neck")
    m.bone("hands", on_mouth(0, -0.36, 0.05), "lip")
    m.bone("tip", on_mouth(0, -0.05, 0.28), "neck")
    m.bone("glow", on_mouth(0, 0.05, 0.10), "neck")
    for n, x in (("leafL", -0.16), ("leafR", 0.16)):
        m.bone(n, (x, 0.08, 0.22))
    m.bone("leaf", (0.8, -0.2, 0.5), "leafR")
    m.bone("budL", (-0.58, -0.34, 0.06))
    m.bone("budR", (0.60, -0.26, 0.06))
    m.add(pitcher(), lid(), frog(), foot())
    import pitcher_pit_motion
    pitcher_pit_motion.clips(m)
    m.build(textures)
    return m
