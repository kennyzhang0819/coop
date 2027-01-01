"""The Bog Imp: a handful of mud that found an empty snail's shell and moved in. One pale green eye, frog's legs, and a reed longer than
itself, through which it blows thorns. Nobody's: no owner's colour, no violet. Three of them keep the Bog Hexer company."""
from wild_brush import *
from model import *

HIP, KNEE, ANKLE = V(-0.03, 0.105, 0.20), V(0.11, 0.20, 0.215), V(-0.03, 0.185, 0.055)
SH, EL = V(0.06, 0.140, 0.40), V(0.17, 0.235, 0.335)
WR = {"L": V(0.285, 0.045, 0.415), "R": V(0.435, -0.035, 0.425)}
EYE = V(0.150, 0, 0.560)
MOUTH = V(0.215, 0, 0.440)
SHELL = V(-0.17, 0, 0.42)


def mud(c):
    n = c.noise(0.17, 2, 5)
    a = mix(tile(c, "#33221c"), tile(c, "#5c3f2f"), step(0.28, 0.66, n + 0.28 * c.N[:, 2]))
    a = mix(a, tile(c, "#77745a"), step(0.34, 0.22, c.P[:, 2]) * step(0.0, 0.14, c.P[:, 0]) * 0.55)                # its belly
    a = moss(c, a, step(0.62, 0.70, c.noise(0.11, 2, 17)) * step(0.1, 0.5, c.N[:, 2]))
    return plain(c, a, 0.55, edge="#a88a6a", edgy=0.55)


def body():
    c = Clay()
    c.ball((0.00, 0, 0.31), (0.165, 0.160, 0.150), "chest", 0.05)
    c.ball((0.055, 0, 0.50), (0.150, 0.160, 0.130), "head", 0.05)
    c.tube([(0.12, -0.085, 0.445), (0.185, 0, 0.440), (0.12, 0.085, 0.445)], [0.030, 0.042, 0.030], "head", 0.025)            # lips, pursed
    c.ball(EYE + (0.012, 0, 0.0), (0.062, 0.078, 0.070), None, 0.016, cut=True)
    c.both("tube", [HIP, KNEE], [0.062, 0.040], "thigh.L", 0.02)
    c.both("tube", [KNEE, ANKLE], [0.038, 0.024], "shin.L", 0.014)
    c.both("tube", [ANKLE, (0.05, 0.195, 0.026)], [0.028, 0.032], "foot.L", 0.014, flat=((0, 0, 1), 0.6))
    c.field(lambda P: P[:, 2] - 0.002, (-0.4, -0.4, -0.1), (0.4, 0.4, 0.002), None, 0.006, True)
    for s, q in (("L", 1), ("R", -1)):
        m = V(1, q, 1)
        c.tube([SH * m, EL * m], [0.038, 0.025], f"arm.{s}", 0.02)
        c.tube([EL * m, WR[s]], [0.025, 0.022], f"fore.{s}", 0.012)
    c.dent = lambda P: -0.014 * (noise(P, 0.09, 2, 50) - 0.5)
    out = [mould(c, 1250, 0.0062, mud, reach=0.025, bind=0.022).set(name="flesh", dens=1.1)]
    iris = lambda c_: step(0.065, 0.02, np.hypot(c_.P[:, 1], c_.P[:, 2] - EYE[2]))
    e = ball(0.066, 9, 28, ember(*GREEN, 1.0, by=iris)).scale(0.72, 1.06, 0.96).move(*(EYE - (0.004, 0, 0)))
    out.append(e.on("eye").set(name="eye", dens=2.2))
    out.append(ball(0.020, 6, 14, lambda c_: plain(c_, "#14180f", 0.3, edgy=0.0)).scale(0.6, 0.55, 1.6).move(EYE[0] + 0.037, 0, EYE[2]).on("eye").set(name="pupil", dens=1.6))
    lid = lambda u, v: np.stack([EYE[0] - 0.012 + 0.066 * np.sin(math.pi * u) ** 0.6 * np.cos(v * 1.2 - 0.25), (u - 0.5) * 0.165, EYE[2] + 0.062 * np.sin(math.pi * u) ** 0.5 * (1 - 0.45 * v) + 0.012], -1)
    out.append(sheet(lid, (6, 4), (30, 24), 0.014, mud).on("lid").set(name="lid", dens=1.3))
    for s, q in (("L", 1), ("R", -1)):
        for k in (-1, 0, 1):
            a = V(0.065, (0.195 + 0.022 * k) * q, 0.024)
            out.append(spur([a - (0.03, 0, 0), a + V(0.035, 0.018 * k * q, 0.002), a + V(0.085, 0.036 * k * q, -0.012)], [0.020, 0.016, 0.003], mud, (4, 2), (12, 12)).on(f"foot.{s}").set(name="toe", dens=0.8))
        for k in (-1, 0, 1):                                                                        # fingers round the reed
            a = WR[s] + V(0.022 * k, 0.018 * q, 0.012)
            out.append(spur([a, a + V(0.004, -0.018 * q, 0.030), a + V(0.006, -0.050 * q, 0.016)], [0.014, 0.013, 0.006], mud, (4, 3), (12, 14)).on(f"hand.{s}").set(name="finger", dens=0.8))
    return out


def house():
    """The shell: one turn and a half, old bone with a brown band."""
    out = []
    turns = np.linspace(0, 1, 19)
    ang = lambda t: -0.55 + t * 1.85 * TAU
    size = lambda t: 0.118 * (1 - t) ** 0.80 + 0.016
    P, R = [], []
    for t in turns:
        r = 0.150 * (1 - t) ** 0.90
        P.append(SHELL + V(r * math.cos(ang(t)), 0.075 * t - 0.01, r * math.sin(ang(t)) + 0.02))
        R.append((size(t), size(t) * 1.25))

    def skin(c):
        t = c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6)
        rib = step(0.34, 0.10, np.abs((c.q[:, 0] / 0.060) % 1 - 0.5))
        a = mix(tile(c, "#a89c84"), tile(c, "#75624c"), step(0.24, 0.16, np.abs(np.abs(c.N[:, 1]) - 0.30)))
        a = mix(a, tile(c, "#8d8069"), rib * 0.55) * (0.92 + 0.16 * c.noise(0.2, 2, 3))[:, None]
        a = moss(c, a, step(0.60, 0.68, c.noise(0.16, 2, 19) + 0.16 * c.N[:, 2]) * step(0.0, 0.4, c.N[:, 2]))
        return plain(c, a, 0.5, edge="#ddd0b4", edgy=0.8)
    out.append(limb(P, R, (9, 30), (40, 190), skin, up=(0, 1, 0)).on("shell").set(name="shell", soft=70, reach=0.03, dens=1.2))
    for a, l, x, y in ((40, 0.24, -0.06, 0.03), (-10, 0.30, -0.02, -0.03), (75, 0.19, -0.11, 0.01)):                 # a tuft grows on it
        b = SHELL + V(x, y, 0.185)
        d = V(math.cos(math.radians(a + 90)) * 0.5, 0.35 * math.sin(a), 1)
        out.append(spur([b - (0, 0, 0.03), b + d * l * 0.55, b + V(d[0] * 1.5, d[1] * 1.4, d[2] * 0.95) * l], [0.018, 0.022, 0.003], reed(l, "#8d9060", "#3e4630"), (4, 3), (12, 24), flat=0.45).on("tuft").set(name="grass", dens=0.7))
    return out


def pipe():
    a, b = MOUTH + V(-0.030, 0, 0.0), V(0.700, 0, 0.452)
    straw = lambda c: plain(c, mix(tile(c, "#a8935e"), tile(c, "#5d4d35"), step(0.20, 0.08, np.abs(((c.P[:, 0] + 0.02) / 0.155) % 1 - 0.5))), 0.7, edge="#dccb94", edgy=0.8)
    out = [limb([a, (a + b) / 2 + (0, 0, 0.004), b], [0.0215, 0.022, 0.0235], (7, 7), (24, 80), straw).on("pipe").set(name="pipe", dens=1.1)]
    out.append(ball(0.016, 5, 12, lambda c: plain(c, "#1c1712", 0.9, edgy=0.0)).scale(0.25, 1, 1).move(*(b + (0.001, 0, 0))).on("pipe").set(name="bore", dens=0.7))
    for k, l in ((0.02, 0.13), (-0.02, 0.10)):
        q = V(0.60, k, 0.44)
        out.append(spur([q, q + (-0.03, k, -l * 0.55), q + (-0.02, k * 1.4, -l)], [0.016, 0.018, 0.003], wet_moss(l), (4, 3), (12, 20)).on("rag").set(name="rag", dens=0.6))
    return out


def bog_imp(textures=True):
    m = Model("bog_imp", "wild")
    b = m.bone
    b("hips", (-0.01, 0, 0.21))
    b("chest", (0.0, 0, 0.28), "hips")
    b("head", (0.03, 0, 0.41), "chest")
    b("eye", tuple(EYE), "head")
    b("lid", tuple(EYE + (-0.02, 0, 0.055)), "head")
    b("shell", (-0.09, 0, 0.34), "chest")
    b("tuft", tuple(SHELL + (-0.05, 0, 0.18)), "shell")
    for s, q in (("L", 1), ("R", -1)):
        m.bones[f"arm.{s}"] = (tuple(SH * (1, q, 1)), "chest")
        m.bones[f"fore.{s}"] = (tuple(EL * (1, q, 1)), f"arm.{s}")
        m.bones[f"hand.{s}"] = (tuple(WR[s]), f"fore.{s}")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    b("pipe", tuple(MOUTH))
    b("rag", (0.60, 0, 0.44), "pipe")
    b("tip", (0.70, 0, 0.452), "pipe")
    m.add(body(), house(), pipe())
    import bog_imp_moves
    bog_imp_moves.clips(m)
    m.build(textures)
    return m
