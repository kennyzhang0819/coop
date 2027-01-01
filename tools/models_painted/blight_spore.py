"""The Blight's tower against what flies: a scarecrow. In life it frightened nobody, and the crows sat on its arms; now the growth has come up
inside its coat, thorns stand out of the sleeves where there were handfuls of straw, and it does its work at last. A light hangs from its
hat before the cut face. The crows, bones by now, have never moved. All above the ground turns (bone `head`). The owner's is the scarf."""
from blight_houses import *
from model import *

HIGH = 1.62                                            # its shoulders
FACE = V(0.05, 0, 2.02)
STALK = [(-0.02, 0.02, 2.50), (0.14, 0.04, 2.78), (0.42, 0.05, 2.76), (0.58, 0.05, 2.50)]
LAMP = V(0.60, 0.05, 2.22)
SH, EL, HA = V(0.0, 0.17, HIGH), V(0.0, 0.48, HIGH + 0.02), V(0.0, 0.70, HIGH + 0.02)


def coat_(c):
    """A farmer's: mustard wool gone brown, broad checks, patches of sacking sewn on."""
    n = c.noise(0.3, 2, 5)
    a = mix(tile(c, "#5f4c34"), tile(c, "#84704e"), step(0.3, 0.7, n))
    u, v = c.q[:, 0], c.q[:, 1]
    k = np.maximum(step(0.16, 0.10, np.abs((u / 0.17) % 1 - 0.5)), step(0.16, 0.10, np.abs((v / 0.17) % 1 - 0.5)))
    a = mix(a, tile(c, "#4b3626"), 0.55 * k)
    d = plain(c, a, 0.95, edge="#c4a66c", edgy=0.45)
    return d


def straw(long=0.3):
    def f(c):
        t = np.clip(c.q[:, 0] / long, 0, 1)
        return plain(c, mix(tile(c, "#6d5a34"), tile(c, "#c0a566"), step(0.0, 0.7, t)), 0.95, edge="#e8d496", edgy=0.5)
    return f


def tuft(at, way, n, long, bone_, spread=0.55, seed=3, r=0.022):
    rnd = np.random.default_rng(seed)
    way = norm(V(*way))
    out = []
    for i in range(n):
        d = norm(way + spread * norm(rnd.normal(size=3)))
        l = long * rnd.uniform(0.7, 1.15)
        sag = V(0, 0, -0.30 * l)
        out.append(spur([V(*at), V(*at) + d * l * 0.5, V(*at) + d * l + sag], [r, r * 0.9, 0.004], straw(long), (4, 3), (10, 14)).on(bone_).set(name="straw", dens=0.5))
    return out


def field_():
    """A patch of ploughland: furrows, stubble, one cabbage nobody came for."""
    c = Clay()

    def fn(P):
        r = np.hypot(P[:, 0], P[:, 1]) / 0.96 / (1 + 0.03 * np.sin(4 * np.arctan2(P[:, 1], P[:, 0]) + 1))
        top = np.interp(r, [0, 0.72, 0.95, 1.0, 1.05], [0.13, 0.10, 0.05, 0.0, -0.06]) + 0.045 * np.cos(P[:, 1] / 0.27 * TAU) * (r < 0.97)
        return np.maximum((P[:, 2] - top) * 0.6, -P[:, 2] - 0.02)
    c.field(fn, (-1.0, -1.0, -0.02), (1.0, 1.0, 0.25), "ground")
    c.dent = lambda P: -0.02 * (noise(P, 0.18, 2, 9) - 0.5)
    earth = lambda c_: plain(c_, mix(mix(tile(c_, "#35262a"), tile(c_, "#5d463a"), step(0.02, 0.15, c_.P[:, 2] + 0.05 * (c_.noise(0.2, 2, 3) - 0.5))), tile(c_, "#4f5638"), step(0.86, 0.92, np.hypot(c_.P[:, 0], c_.P[:, 1]) / 0.96 + 0.1 * (c_.noise(0.2, 2, 8) - 0.5))), 1.0, edge="#8d735c", edgy=0.4)
    out = [mould(c, 480, 0.020, earth, reach=0.06).on("ground").set(name="earth", dens=0.6)]
    rnd = np.random.default_rng(8)
    for i in range(13):
        a, r = TAU * i / 13 + rnd.uniform(-0.1, 0.1), rnd.uniform(0.55, 0.85)
        x, y = r * math.cos(a), round(r * math.sin(a) / 0.27) * 0.27
        if math.hypot(x, y) < 0.9:
            out += tuft((x, y, 0.10), (0, 0, 1), 3, 0.24, "ground", 0.35, 40 + i, 0.020)
    for a in (20, 140, 250):                                                           # roots that lift the soil
        e = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        s = V(-e[1], e[0], 0)
        out.append(spur([e * 0.06 + (0, 0, 0.30), e * 0.24 + (0, 0, 0.22), e * 0.48 + s * 0.05 + (0, 0, 0.19), e * 0.70 - s * 0.04 + (0, 0, 0.08)], [0.075, 0.070, 0.050, 0.008], cane(0.8), (7, 6), (22, 40)).on("ground").set(name="root", dens=0.8))
    return out


def body():
    wood = lambda c: plain(c, mix(tile(c, "#443830"), tile(c, "#74614f"), step(0.3, 0.68, noise(c.P * (1, 1, 0.3), 0.12, 2, 3))), 0.95, edge="#b39c80", edgy=0.7)
    out = [limb([(0, 0, 0.05), (0.02, 0, 0.9), (0, 0, 1.9)], [0.070, 0.062, 0.050], (7, 6), (24, 60), wood, up=(0, 1, 0)).on("head").set(name="pole", dens=0.8)]
    c = Clay()
    c.tube([(0, 0, 0.86), (0.01, 0, 1.12), (0, 0, 1.40), (0, 0, HIGH - 0.03)], [0.235, 0.215, 0.205, 0.165], "coat", 0.05)
    c.tube([(0, -0.20, HIGH), (0, 0, HIGH + 0.03), (0, 0.20, HIGH)], [0.105, 0.125, 0.105], "coat", 0.05)
    c.dent = lambda P: -0.02 * (noise(P, 0.16, 2, 50) - 0.5)
    flat = lambda P: np.stack([np.arctan2(P[:, 1], P[:, 0]) * 0.22, P[:, 2], P[:, 0]], 1)
    out.append(mould(c, 460, 0.013, coat_, reach=0.03, q=flat).on("coat").set(name="coat", dens=1.1))

    def skirt(u, v):
        a = -math.pi + 0.30 + (TAU - 0.60) * (1 - u) + math.pi                          # open in front, long behind
        r = 0.225 + 0.15 * v + 0.03 * np.cos(a * 6) * v
        tip = 1 - 0.24 * np.abs(((u * 6.5) % 1) * 2 - 1) - 0.12 * np.sin(u * 17)
        return np.stack([r * np.cos(a), r * np.sin(a), 0.94 - 0.50 * v * tip], -1)
    s = sheet(skirt, (18, 5), (110, 50), 0.016, lambda c_: coat_(_scaled(c_)))
    out.append(s.on(lambda P: (lambda t: {"coat": 1 - t, "tails": t})(smooth((0.90 - P[:, 2]) / 0.2))).set(name="tails", dens=0.9, through=0.3))
    rope_ = lambda c_: plain(c_, mix(tile(c_, "#9a8862"), tile(c_, "#574a32"), step(0.30, 0.45, np.abs((c_.q[:, 0] / 0.05) % 1 - 0.5))), 0.95, edge="#cdb98a", edgy=0.5)
    out.append(strap(*around(0.95, 0.235, 0.235, 16), 0.055, 0.035, rope_, closed=True, lo=14, hi=60).on("coat").set(name="cord", dens=0.6))
    out += tuft((0.20, 0.03, 1.28), (1, 0.2, -0.3), 6, 0.20, "coat", 0.5, 4)            # where it has burst
    out += tuft((-0.02, 0, 1.72), (0, 0, 0.5), 9, 0.20, "coat", 1.6, 5)
    # sleeves on the crossbar, thorns out of the cuffs
    for s_, n in ((1, "L"), (-1, "R")):
        k = V(1, s_, 1)
        q = lambda P: np.stack([np.abs(P[:, 1]), np.arctan2(P[:, 2] - HIGH, P[:, 0]) * 0.1, P[:, 0]], 1)
        c = Clay()
        c.tube([SH * k, EL * k, (EL * 0.35 + HA * 0.65) * k], [0.100, 0.095, 0.115], f"arm{n}", 0.03)
        c.dent = lambda P: -0.02 * (noise(P, 0.14, 2, 51) - 0.5)
        out.append(mould(c, 190, 0.012, coat_, reach=0.03, q=q).on(f"arm{n}").set(name="sleeve", dens=0.9))
        h = HA * k
        out += tuft(h - V(0, 0.08 * s_, 0), (0, s_, -0.2), 6, 0.17, f"arm{n}", 0.9, 6 + s_)
        for j, (x, z, l) in enumerate(((0, 0, 0.30), (0.075, 0.035, 0.25), (-0.07, 0.03, 0.25), (0.03, -0.075, 0.24), (-0.035, 0.085, 0.22))):
            out.append(spur([h + V(x * 0.4, -0.10 * s_, z * 0.4), h + V(x, 0.05 * s_, z), h + V(x * 1.35, l * s_, z * 1.35)], [0.034, 0.036, 0.003], growth(glow=0.55), (5, 4)).on(f"hand{n}").set(name="thorn", dens=0.9))
    return out


def _scaled(c):
    """The checks run on over the skirt: its u and v in cells."""
    c.q = np.stack([c.q[:, 0] * 1.6, c.q[:, 1] * 0.5, c.q[:, 2]], 1)
    return c


def face():
    """A gourd with a face cut by somebody who wanted it friendly."""
    o = FACE
    c = Clay()
    rib = 9

    def fn(P):
        d = (P - o) / (1, 1, 0.84)
        a = np.arctan2(d[:, 1], d[:, 0])
        return (np.linalg.norm(d, axis=1) - 0.262 * (0.93 + 0.08 * np.abs(np.cos(a * rib / 2)) ** 0.7 * np.clip(1.2 - np.abs(d[:, 2]) * 3.2, 0, 1))) * 0.84
    c.field(fn, o - 0.3, o + 0.3, "gourd")

    def cut(P):
        """Below 0 in the eyes, nose and mouth."""
        y, z = (P[:, 1] - o[1]) / 0.262, (P[:, 2] - o[2]) / 0.262
        ay = np.abs(y)
        eye_ = np.maximum(np.maximum(z - 0.42 + 0.30 * (ay - 0.16), -(z - 0.10)), np.abs(ay - 0.40) - 0.21 + 0.35 * (z - 0.10))
        nose = np.maximum(np.abs(y) - 0.085 * (1 - (z + 0.10) * 5), np.maximum(z - 0.07, -0.10 - z))
        mid = -0.36 + 0.30 * ay ** 1.6
        tooth = 0.075 * np.sign(np.sin(y * 15 + 0.8))
        mouth = np.maximum(np.abs(z - mid - 0.25 * tooth) - 0.115 + 0.10 * ay, ay - 0.66)
        return np.where(P[:, 0] > o[0], np.minimum.reduce([eye_, nose, mouth]), 9) * 0.262

    def skin(c_):
        a = np.arctan2(c_.P[:, 1] - o[1], c_.P[:, 0] - o[0])
        v = np.abs(np.cos(a * rib / 2))
        d = plain(c_, mix(tile(c_, "#6e3a20"), mix(tile(c_, "#a4622e"), tile(c_, "#c08240"), step(0.45, 0.65, c_.noise(0.2, 2, 3))), step(0.05, 0.35, v)), 0.8, edge="#dca868", edgy=0.5)
        k = cut(c_.P)
        rim, light_ = step(0.014, 0.006, k), step(0.001, -0.006, k)
        d["col"] = mix(d["col"], tile(c_, "#e0b878"), rim)
        d["col"] = mix(d["col"], mix(tile(c_, "#8a3ff0"), tile(c_, "#f6e0ff"), step(0.10, -0.06, c_.P[:, 2] - o[2] + 0.06)), light_)
        d["emit"] = np.maximum(d["emit"], light_ * 0.95)
        d["h"] -= 0.02 * light_
        return d
    out = [mould(c, 420, 0.0095, skin, reach=0.03).on("gourd").set(name="gourd", dens=1.5)]
    felt = lambda c_: plain(c_, mix(tile(c_, "#38302f"), tile(c_, "#5a4c46"), step(0.3, 0.7, c_.noise(0.2, 2, 3))), 0.95, edge="#9a8878", edgy=0.6)

    def brim(u, v):
        a = TAU * u
        r = 0.14 + 0.28 * v * (1 - 0.52 * np.clip(np.cos(a), 0, 1)) + 0.02 * np.sin(a * 3) * v       # short before, so that one sees the face
        return np.stack([o[0] - 0.02 + r * np.cos(a), r * np.sin(a), o[2] + 0.20 + 0.05 * np.cos(a * 2 + 0.6) * v ** 2 - 0.05 * v + 0.34 * r * np.cos(a)], -1)
    out.append(sheet(brim, (20, 3), (90, 24), 0.022, felt).on("gourd").set(name="brim", dens=0.9, through=0.3))
    out.append(limb([o + (-0.02, 0, 0.17), o + (-0.02, 0, 0.32), o + (-0.06, 0.02, 0.50), o + (-0.17, 0.03, 0.62), o + (-0.29, 0.02, 0.58)], [0.185, 0.155, 0.095, 0.050, 0.012], (10, 7), (40, 60), felt, up=(0, 1, 0)).on("gourd").set(name="hat", dens=0.9))
    band = lambda c_: plain(c_, mix(tile(c_, "#8f7a4c"), tile(c_, "#5d4c2e"), step(0.3, 0.45, np.abs((c_.q[:, 0] / 0.06) % 1 - 0.5))), 0.9, edge="#cdb578", edgy=0.5)
    out.append(strap(*around(o[2] + 0.245, 0.18, 0.18, 14, o[0] - 0.02, 0), 0.055, 0.022, band, closed=True, lo=14, hi=60).on("gourd").set(name="band", dens=0.6))
    # the stalk comes out through the crown of the hat
    pts = np.array(STALK)

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 31)) - p, axis=1)) / 30 for p in P])
        b = smooth((t - 0.15) / 0.4)
        return {"gourd": 1 - b, "stalk": b}
    out.append(limb(pts, [0.060, 0.050, 0.036, 0.022], (6, 10), (26, 90), cane(0.9), up=(0, 1, 0)).on(who).set(name="stalk", soft=75, dens=0.9, reach=0.03))
    out.append(tight(pts[-1], LAMP + (0, 0, 0.09), 0.015, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.3, ghost=True))
    return out + lamp(LAMP, 0.12, "bud")


def scarf():
    a = np.linspace(0, TAU, 14, endpoint=False)
    o = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    out = [strap(V(0.01, 0, 1.765) + o * (0.165, 0.165, 0) + np.stack([0 * a, 0 * a, -0.035 * np.cos(a)], 1), o, 0.125, 0.045, dyed(), closed=True, lo=14, hi=70).on("coat").set(name="scarf", dens=0.9)]
    for k, l, b in ((1, 0.60, "scarfA"), (-1, 0.42, "scarfB")):
        def fn(u, v, k=k, l=l):
            s = (0.5 - u) * 2
            tip = 1 - 0.10 * np.abs(((u * 2.5) % 1) * 2 - 1)
            return np.stack([0.19 + 0.05 * np.sin(v * 2.5) + 0.015 * np.cos(s * 3), -0.07 + 0.10 * k + 0.07 * s * (1 + 0.5 * v) + 0.05 * k * v, 1.75 - l * v * tip], -1)
        out.append(sheet(fn, (4, 7), (26, 60), 0.018, dyed()).on(lambda P, b=b: (lambda t: {"coat": 1 - t, b: t})(smooth((1.72 - P[:, 2]) / 0.14))).set(name="scarf", dens=0.9, through=0.3))
    return out


def crow(at, yaw, b):
    """What is left of a crow: a skull, ribs, a few feathers that hold."""
    o = V(0, 0, 0)
    bone_ = bone_face(None, col="#b1a99a", shade="#756d66")
    dark = lambda c_: plain(c_, mix(tile(c_, "#1b191b"), tile(c_, "#35322f"), step(0.3, 0.7, c_.noise(0.06, 2, 3))), 0.8, edge="#77706a", edgy=0.7)
    parts = []
    c = Clay()
    c.tube([o + (-0.11, 0, 0.07), o + (0, 0, 0.10), o + (0.08, 0, 0.15)], [0.035, 0.066, 0.045], b, 0.02)
    parts.append(mould(c, 120, 0.010, dark, reach=0.02).set(name="crow", dens=1.0))
    parts.append(ball(0.050, 7, 20, bone_).scale(1.1, 0.9, 0.95).move(0.115, 0, 0.215).set(name="skull", dens=1.1))
    parts.append(spur([(0.15, 0, 0.215), (0.20, 0, 0.21), (0.255, 0, 0.185)], [0.026, 0.020, 0.002], fang("#8d8474", "#4e463e"), (5, 3)).set(name="beak", dens=0.9))
    for q in (1, -1):
        parts.append(ball(0.016, 5, 12, lambda c_: plain(c_, "#17121b", 0.5, edgy=0.1)).move(0.130, 0.036 * q, 0.225).set(name="eye"))
        parts.append(spur([(0.05, 0.05 * q, 0.15), (-0.06, 0.07 * q, 0.10), (-0.20, 0.05 * q, 0.03)], [0.045, 0.050, 0.006], dark, (5, 4), flat=0.4).set(name="wing", dens=0.8))
        parts.append(spur([(0.01, 0.025 * q, 0.06), (0.015, 0.03 * q, 0.0)], [0.010, 0.010], bone_, (4, 2)).set(name="leg"))
    parts.append(spur([(-0.10, 0, 0.075), (-0.19, 0, 0.05), (-0.27, 0, 0.015)], [0.03, 0.04, 0.02], dark, (5, 3), flat=0.3).set(name="tail", dens=0.7))
    return [p.rot("z", yaw).move(*at).on(b) for p in parts]


CROWS = ((V(0, 0.42, HIGH + 0.105), 20, "crowA", "armL"), (V(0, -0.34, HIGH + 0.10), -35, "crowB", "armR"), (V(-0.02, -0.56, HIGH + 0.11), 160, "crowC", "armR"))


def blight_spore(textures=True):
    m = Model("blight_spore", "blight")
    b = m.bone
    b("ground", (0, 0, 0))
    b("head", (0, 0, 0.10))
    b("coat", (0, 0, 0.92), "head")
    b("tails", (0, 0, 0.92), "coat")
    b("gourd", (0, 0, 1.80), "coat")
    b("stalk", tuple(STALK[0]), "gourd")
    b("bud", tuple(STALK[3]), "stalk")
    for s, n in ((1, "L"), (-1, "R")):
        b(f"arm{n}", tuple(SH * (1, s, 1)), "coat")
        b(f"hand{n}", tuple(HA * (1, s, 1)), f"arm{n}")
    b("tip", tuple(HA + (0, 0.24, 0)), "handL")
    b("tip2", tuple(HA * (1, -1, 1) + (0, -0.24, 0)), "handR")
    b("scarfA", (0.20, 0.05, 1.70), "coat")
    b("scarfB", (0.20, -0.17, 1.70), "coat")
    for at, _, n, up in CROWS:
        b(n, tuple(at), up)
    m.add(field_(), body(), face(), scarf(), [crow(at, yaw, n) for at, yaw, n, _ in CROWS])
    import blight_spore_moves
    blight_spore_moves.clips(m)
    m.build(textures)
    return m
