"""The Glaive Fern: a dancer of the undergrowth. A pale mask with two slits of light under a fern's curl, a cloak of five toothed
fronds, green with copper teeth, two of them young and copper all over, the owner's scarf about her neck, thin legs of dark wood that end in thorns, and a crescent of lit amber as wide as she is,
held flat so that one knows her by it from above."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

HIP, KNEE, FOOT = V(-0.03, 0.12, 0.60), V(0.17, 0.21, 0.40), V(-0.05, 0.22, 0.10)
ARM, ELBOW, HAND = V(0.06, 0.18, 1.00), V(0.02, 0.42, 0.84), V(0.27, 0.46, 0.72)
RIGHT = V(0.34, -0.30, 0.74)                # the hand with the glaive
HEAD = V(0.14, 0, 1.13)
MOON, R0 = V(0.30, -0.27, 0.755), 0.40      # the glaive's middle, and how wide it is
CLOAK = [(180, 0.96, 0.25, 1), (143, 0.86, 0.19, 0), (217, 0.86, 0.19, 0), (103, 0.66, 0.24, 1), (257, 0.66, 0.24, 1)]
MINT, MINT_DARK, MINT_PALE = "#6f8f5c", "#35554a", "#a3b67c"
R = V(1, -1, 1)
FERN, FERN_DARK, FERN_PALE = "#2f6b47", "#17362f", "#5f9556"
COPPER, COPPER_DARK, COPPER_PALE = "#8e4d33", "#4c2622", "#c98a5c"


def frond_skin(young, lit):
    """Deep green with copper teeth and a copper back; the young ones are copper all over, as ferns are."""
    top = blade(*((COPPER, COPPER_DARK, COPPER_PALE) if young else (FERN, FERN_DARK, FERN_PALE)), lit=lit, veins=0.6)

    def skin(c, info):
        d = top(c, info)
        t, s, w = where_on(c, info)
        behind = c.q[:, 2] < -0.5
        if not young:
            edge = step(0.72, 0.80, s + 0.10 * hand(c.P, 0.15, 4)) * step(0.05, 0.15, t)
            d["col"] = mix(d["col"], tile(c, COPPER), edge)
            d["col"] = mix(d["col"], tile(c, COPPER_PALE), step(0.014, 0.008, np.abs(c.q[:, 0])) * 0.8)
        d["col"] = np.where(behind[:, None], tile(c, COPPER_DARK) * (1.0 + 0.5 * step(0.5, 0.8, t))[:, None], d["col"])
        return d
    return skin


def body():
    l = [Limb([(-0.05, 0, 0.56), (-0.03, 0, 0.72), (0.04, 0, 0.90), (0.08, 0, 1.04)], [0.135, 0.095, 0.155, 0.090], 0.012, 1.6, 0.08),
         Limb([(0.08, 0, 1.0), (0.13, 0, 1.14)], [0.080, 0.085], 0.008, 1, 0.07)]
    seg = {"hips": ((-0.05, 0, 0.52), (-0.04, 0, 0.66), 0.10), "chest": ((-0.01, 0, 0.80), (0.08, 0, 1.0), 0.11), "head": ((0.12, 0, 1.13), (0.13, 0, 1.18), 0.07)}
    for q, s in ((V(1, 1, 1), "L"), (R, "R")):
        l.append(Limb([(HIP + (0, -0.03, 0)) * q, (HIP * 0.5 + KNEE * 0.5 + (0.02, 0.01, 0.02)) * q, KNEE * q], [0.100, 0.088, 0.058], 0.009, 1.5, 0.06))
        l.append(Limb([KNEE * q, (KNEE * 0.5 + FOOT * 0.5 + (0.03, 0, 0.01)) * q, FOOT * q], [0.060, 0.056, 0.042], 0.008, -1.5, 0.05))
        seg[f"leg.{s}"] = (HIP * q, KNEE * q, 0.02)
        seg[f"shin.{s}"] = (KNEE * q, FOOT * q, 0.0)
        seg[f"foot.{s}"] = ((FOOT + (0.05, 0, -0.06)) * q, (FOOT + (0.14, 0, -0.07)) * q, 0.0)
        for a, long in ((0.0, 0.17), (0.62, 0.13), (-0.62, 0.13)):
            e = V(math.cos(a), math.sin(a), 0)
            l.append(Limb([FOOT * q, (V(FOOT[0], FOOT[1], 0.062) + e * long * 0.5) * q, (V(FOOT[0], FOOT[1], 0.030) + e * long) * q], [0.044, 0.034, 0.018], 0.004, 1, 0.04))
        h = HAND if s == "L" else RIGHT * R
        e = ELBOW if s == "L" else V(0.04, 0.40, 0.82)
        l.append(Limb([(ARM + (0, -0.04, 0)) * q, (ARM * 0.5 + e * 0.5 + (0, 0.02, 0.01)) * q, e * q], [0.078, 0.062, 0.048], 0.008, 1.5, 0.05))
        l.append(Limb([e * q, (e * 0.5 + h * 0.5) * q, h * q], [0.048, 0.056, 0.042], 0.008, -1.5, 0.05))
        seg[f"arm.{s}"] = ((ARM + (0, 0.05, 0)) * q, e * q, 0.0)
        seg[f"fore.{s}"] = (e * q, h * q, 0.0)
    return grown(l, 2300, 0.016, 0.006, wood("#55403a", "#33242a", "#8f7560", foot=0.35), cut=lambda x: 0.004 - x[:, 2]).on(follow(seg, 0.022)).set(name="body", dens=0.85)


def hands():
    """The left: three long thorns spread. The right: a fist on the glaive."""
    out = []
    for k, (y, z) in enumerate(((0.06, 0.05), (-0.01, 0.02), (-0.075, 0.045))):
        d = norm(V(0.9, y * 5, z * 4 - 0.25))
        out.append(limb([HAND - d * 0.02, HAND + d * 0.10 + (0, 0, 0.02), HAND + d * (0.20 - 0.02 * abs(k - 1))], [0.030, 0.026, 0.0], (5, 3), (24, 32), spike(base=0.35)).on("fore.L").set(name="claw"))
    out.append(ball(0.066, 8, 24, wood("#6a5044")).move(*RIGHT).on("fore.R").set(name="fist"))
    out[-1].skins = [lambda c: plain(c, tile(c, "#6a5044"), 0.85, edge="#b39672", edgy=0.4)]
    d = norm(FOOT - KNEE)
    for q, s in ((1, "L"), (-1, "R")):
        # a husk on the shin, its point over the knee
        f = norm(V(0.85, 0.35 * q, 0.25))
        K, F = KNEE * V(1, q, 1), FOOT * V(1, q, 1)
        out.append(leaf([F * 0.7 + K * 0.3 + f * 0.048, F * 0.35 + K * 0.65 + f * 0.072, K + f * 0.075, K + f * 0.10 + (0, 0, 0.13)], 0.078, [f, f, f, norm(f + (0, 0, 0.3))], cup=1.0, keel=0.15, profile=[0.3, 0.8, 1.0, 0.95, 0.6, 0.0], thick=0.016, lo=(4, 5), puff=0, skin=husk(line=0.014)).on(f"shin.{s}").set(name="greave"))
    return out


def mask():
    """A kite of pale wood, a keel down its middle, two slits that burn."""
    c = HEAD
    way = norm(V(0.72, 0, 0.62))

    def skin(k, info):
        d = husk("#b9a183", "#8d7460", "#ddd0b2", 0.012)(k, info)
        t, x = np.clip(k.q[:, 1] / info["long"], 0, 1), np.abs(k.q[:, 0])
        line = 0.47 - 0.95 * (x - 0.02)
        lid = np.abs(t - line) / (0.064 - 0.20 * np.abs(x - 0.070))
        front = k.q[:, 2] > -0.5
        d["col"] = mix(d["col"], tile(k, "#3b2326"), step(1.9, 1.5, lid) * step(0.012, 0.020, x) * step(0.132, 0.120, x) * front)
        lit = step(1.10, 0.85, lid) * step(0.018, 0.024, x) * step(0.126, 0.116, x) * front
        d["emit"] = lit
        d["col"] = mix(d["col"], tile(k, "#ffd873"), lit)
        # two strokes of copper under the eyes
        mark = step(0.020, 0.012, np.abs(x - 0.075)) * step(0.58, 0.62, t) * step(0.84, 0.76, t) * front
        d["col"] = mix(d["col"], tile(k, COPPER), mark)
        return d
    p = [c + V(-0.045, 0, 0.275), c + V(0.095, 0, 0.225), c + V(0.185, 0, 0.075), c + V(0.165, 0, -0.130)]
    out = [leaf(p, 0.168, [norm(V(0.3, 0, 1)), norm(V(0.6, 0, 0.8)), way, norm(V(1, 0, 0.25))], cup=0.75, keel=0.20, profile=[0.30, 0.72, 1.0, 0.96, 0.62, 0.0], thick=0.030, lo=(6, 7), puff=0, hi=(80, 100), skin=skin).on("head").set(name="mask", dens=2.0)]
    for q in (1, -1):       # two small leaves swept back beside it, as ears
        out += fronds([((0.10, q * 0.115, 1.235), (-0.72, q * 0.52, 0.50), 0.34, 0.070, (0, q * 0.3, 1), blade(MINT, MINT_DARK, MINT_PALE, veins=0.0, lit=q), "head", 0.02)], "ear", lo=(4, 4), thick=0.014, dens=1.1)
    return out


def curl():
    """The crozier that grows out of her head, rolled up and half over."""
    t = np.linspace(0, 1, 24)
    a = math.radians(-120) + t * TAU * 1.30
    r = 0.165 * (1 - t) ** 0.75 + 0.028
    lean = V(0.0, 0.50, 0.866)
    c = V(0.015, 0.055, 1.470)
    path = [V(0.03, 0, 1.15), V(-0.075, 0.0, 1.27)] + [c + V(-math.cos(x), 0, 0) * q * -1 + lean * math.sin(x) * q for x, q in zip(a, r)]
    rad = [0.098, 0.088] + list(0.076 * (1 - t) ** 0.6 + 0.026)

    def rings(k):
        s = k.q[:, 0]
        u = (s / 0.115) % 1.0
        d = mix(tile(k, MINT), tile(k, MINT_PALE), step(0.35, 0.55, u))
        d = mix(d, tile(k, MINT_DARK), step(0.12, 0.03, np.minimum(u, 1 - u)))
        return plain(k, d, 0.85, edge="#e0e6c4", edgy=0.4)
    p = limb(path, rad, (7, 26), (36, 220), rings, up=(0, -0.81, 0.58))
    return [p.on(chain(["head", "curl", "curl2"], [HEAD, path[1], c, c + (0.2, 0, 0)])).set(name="curl", soft=80, dens=1.0)]


def cloak():
    out = []
    for k, (ang, long, w, team) in enumerate(CLOAK):
        d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
        o = V(0.02, 0, 1.07) + d * 0.075
        p = [o, o + d * long * 0.30 + (0, 0, 0.055), o + d * long * 0.66 - (0, 0, 0.13), o + d * long * 0.86 - (0, 0, 0.50)]
        up = [norm(V(0, 0, 1) - d * 0.1), norm(V(0, 0, 1) + d * 0.3), norm(V(0, 0, 0.8) + d * 0.8), norm(d + (0, 0, 0.2))]
        side = 1 if d[1] >= 0 else -1
        skin = frond_skin(not team, side)
        q = leaf(p, w, up, cup=0.55, keel=0.15, profile=[0.34, 0.80, 1.0, 0.98, 0.86, 0.66, 0.38, 0.0], thick=0.020, lo=(5, 12), puff=0, veins=6, tooth=0.30, hi=(64, 96), skin=skin)
        out.append(q.on(chain([f"frond{k}", f"frondb{k}"], [p[0], p[2] * 0.6 + p[1] * 0.4, p[3]])).set(name="frond", dens=0.95, reach=0.07))
    # the owner's: one scarf, wound about her neck, its end down her back
    def cloth(c):
        g = 0.52 + 0.14 * step(-0.3, 0.3, np.sin(c.q[:, 1] * 52 + 5 * hand(c.P, 0.12, 6))) + 0.08 * hand(c.P, 0.3, 2)
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.9, edgy=0.3, team=np.ones(c.n, np.float32))
    out.append(strap(*around(1.085, 0.158, 0.150, 14, x=0.055), 0.115, 0.060, cloth, closed=True, lo=12).on("chest").set(name="scarf", dens=1.1))
    p = [V(-0.07, 0.02, 1.13), V(-0.30, 0.03, 1.20), V(-0.66, 0.05, 1.03), V(-0.93, 0.08, 0.60)]

    def tail(c, info):
        t, s, w = where_on(c, info)
        g = 0.50 + 0.12 * step(-0.1, 0.1, c.q[:, 0] + 0.05 * np.sin(t * 9)) - 0.16 * step(0.80, 0.82, t) * step(0.90, 0.88, t)
        g = np.where(c.q[:, 2] < -0.5, g * 0.6, g)
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.9, edgy=0.3, team=np.ones(c.n, np.float32))
    out.append(leaf(p, 0.088, [V(0, 0, 1), V(-0.2, 0, 1), V(-0.8, 0, 0.8), V(-1, 0, 0.2)], cup=0.2, keel=0.0, profile=[0.55, 0.70, 0.78, 0.85, 0.92, 1.0, 1.0], thick=0.020, lo=(4, 9), puff=0, skin=tail).on(chain(["frond0", "frondb0"], [p[0], p[2] * 0.6 + p[1] * 0.4, p[3]])).set(name="scarf end", dens=1.0))
    out += fronds([((0.085, 0, 0.66), (0.30, 0, -1.0), 0.46, 0.095, (1, 0, 0.2), frond_skin(True, 1), "tab", 0.0)], "tab", lo=(4, 5), thick=0.014)
    return out


def glaive():
    a = np.radians(np.linspace(-108, 108, 13))
    arc = lambda r, z=0.0: np.array([MOON + V(math.cos(x) * r, math.sin(x) * r, z) for x in a])

    def skin(c, info):
        t, s, w = where_on(c, info)
        x = c.q[:, 0] / np.maximum(w, 1e-3)          # -1 within .. 1 at the edge
        n = 0.12 * hand(c.P, 0.2, 5)
        d = plain(c, mix(tile(c, "#4e3330"), tile(c, "#8a6247"), step(-0.80, -0.60, x)), 0.7, edge="#d3b488", edgy=0.5)
        lit = step(-0.22, -0.10, x + 2 * n)
        col = mix(tile(c, "#e07a16"), tile(c, "#ffb640"), step(0.0, 0.7, x + 2 * n) * (0.55 + 0.45 * np.sin(c.q[:, 1] * 16 + 9 * hand(c.P, 0.25, 7)) ** 2))      # resin, cloudy
        col = mix(col, tile(c, "#fff2ba"), step(0.70, 0.84, x))
        d["col"] = mix(d["col"], col, lit)
        d["emit"] = lit
        return d
    blade_ = leaf(arc(R0), 0.128, (0, 0, 1), cup=0.25, keel=0.10, profile=[0.0, 0.50, 0.82, 0.98, 1.0, 0.98, 0.82, 0.50, 0.0], thick=0.042, lo=(4, 15), puff=0, hi=(48, 180), skin=skin).on("glaive").set(name="glaive", dens=1.3, ghost=True, alone=True)
    # the grip: a bow of wood across its hollow
    g = [arc(R0 - 0.07)[2], MOON + (0.06, -0.10, -0.01), MOON + (0.05, 0.08, -0.01), arc(R0 - 0.07)[10]]
    grip = limb(g, [0.022, 0.030, 0.030, 0.022], (5, 6), (24, 60), spike("#8a6247", "#4a3236", 0.1)).on("glaive").set(name="grip", ghost=True, alone=True)
    return [blade_, grip]


def glaive_fern(textures=True):
    m = Model("glaive_fern", "plants")
    m.bone("hips", (-0.04, 0, 0.62))
    m.bone("chest", (-0.01, 0, 0.76), "hips")
    m.bone("head", HEAD, "chest")
    m.bone("curl", (-0.09, 0, 1.30), "head")
    m.bone("curl2", (-0.06, 0.05, 1.50), "curl")
    for k, (ang, long, w, _) in enumerate(CLOAK):
        d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
        o = V(0.02, 0, 1.07) + d * 0.075
        m.bone(f"frond{k}", o, "chest")
        m.bone(f"frondb{k}", o + d * long * 0.52 - (0, 0, 0.05), f"frond{k}")
    m.bone("tab", (0.085, 0, 0.66), "hips")
    m.bone("arm.L", ARM, "chest")
    m.bone("fore.L", ELBOW, "arm.L")
    m.bones["fore.R"] = ((0.04, -0.40, 0.82), "arm.R")
    m.bone("hand.L", HAND, "fore.L")
    m.bones["hand.R"] = (tuple(RIGHT), "fore.R")
    m.bone("glaive", RIGHT, "chest")
    m.bone("leg.L", HIP, "hips")
    m.bone("shin.L", KNEE, "leg.L")
    m.bone("foot.L", FOOT, "shin.L")
    m.bone("tip", (0.62, 0, 0.80))
    m.add(body(), hands(), mask(), curl(), cloak(), glaive())
    import glaive_fern_motion
    glaive_fern_motion.clips(m)
    m.build(textures)
    return m
