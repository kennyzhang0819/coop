"""The Sporecaller: an old priest of a mushroom. A pale cap like a mitre with a fallen tip, pushed back so that one sees his lit
eyes and his beard of threads; five flames on it are the owner's, and so is the stole; under it gills that glow when he calls. He leans on a
crook of root from which a censer of spores swings."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V

CREAM, CREAM_DARK, CREAM_PALE = "#a99c88", "#6b5f5c", "#cfc4ab"
MINT_, MINT_CORE = "#2fd08c", "#dcffe6"
CAP = V(-0.03, 0, 1.09)
UP = norm(V(-0.40, 0, 1.0))               # the cap sits far back
WIDE, TALL = 0.50, 0.525
ARM, ELBOW, HAND = V(0.04, 0.17, 0.82), V(0.05, 0.35, 0.68), V(0.26, 0.36, 0.66)
GRIP = V(0.28, -0.36, 0.74)
R = V(1, -1, 1)
PROFILE = [(0.0, 0.50), (0.035, 0.495), (0.085, 0.43), (0.150, 0.335), (0.235, 0.225), (0.335, 0.135), (0.435, 0.070), (0.50, 0.030), (0.525, 0.0)]      # how high, how wide
FLAMES = 5


def cap():
    """A mitre: peaked, its tip fallen over, its rim torn; five flames of the owner's run down from the peak."""
    X = norm(np.cross(V(0, 1, 0), UP))
    Y = np.cross(UP, X)

    def lean(v):        # the tip falls back and to one side
        h = np.clip((v - CAP) @ UP / TALL, 0, 1)
        return v + (X * -0.13 + Y * 0.07)[None] * (h ** 2.2)[:, None] - UP * 0.06 * (h ** 4)[:, None]

    def skin(c):
        w = c.P - CAP
        h = np.clip(w @ UP / TALL, 0, 1)
        w = w - (X * -0.13 + Y * 0.07)[None] * (h ** 2.2)[:, None]
        a = np.arctan2(w @ Y, w @ X)
        t = 1 - h
        n = hand(c.P, 0.25, 3)
        k = mix(tile(c, CREAM_PALE), tile(c, CREAM), step(0.25, 0.75, t + 0.3 * n))
        k = mix(k, tile(c, CREAM_DARK), step(0.86, 1.0, t + 0.12 * n) * 0.75)
        fold = np.abs(np.sin(8 * a + 2.0 * t))
        k = k * (1 - 0.18 * step(0.30, 0.08, fold) * step(0.35, 0.8, t))[:, None]
        d = plain(c, k, 0.85, edge=CREAM_PALE, edgy=0.4)
        near = np.abs((a * FLAMES / TAU + 0.18 * t) % 1.0 - 0.5) * 2        # 0 in the middle of a flame, 1 between two
        wide = 0.66 * np.sin(np.clip((t - 0.16) / 0.74, 0, 1) ** 0.8 * math.pi) ** 0.55
        m = step(wide + 0.02, wide - 0.05, near) * (wide > 0.05)
        ring = step(wide + 0.16, wide + 0.08, near) * (1 - m) * (wide > 0.05)
        d["col"] = mix(d["col"], tile(c, CREAM_DARK), ring * 0.8)
        d["col"] = mix(d["col"], np.repeat((0.50 + 0.17 * step(0.7, 0.2, near / np.maximum(wide, 0.05)))[:, None], 3, 1).astype(np.float32), m)
        d["team"] = m
        d["h"] = 0.012 * m
        return d
    wave_ = lambda a, x, r: r * (1 + 0.05 * np.sin(5 * a + 0.8) * step(0.22, 0.0, x) + 0.03 * np.sin(9 * a) * step(0.10, 0.0, x))
    top = lathe([(-0.055, 0.36), (-0.050, 0.48)] + PROFILE, 18, 72, skin, bevel=0.012, flute=wave_).aim(UP, (0, 1, 0), CAP).warp(lean).on("cap").set(name="cap", dens=1.25, soft=80)
    fringe = []
    for k in range(13):
        a = TAU * (k + 0.3 * math.sin(k * 2.3)) / 13
        d = X * math.cos(a) + Y * math.sin(a)
        o = CAP + d * WIDE * 0.93 - UP * 0.005
        long = 0.115 + 0.05 * math.sin(k * 1.7 + 1)
        fringe.append(leaf([o, o + d * 0.050 - UP * 0.040, o + d * 0.055 - UP * long], 0.085, [norm(UP + d * 0.5), norm(d + UP * 0.3), d], cup=0.35, keel=0.1, profile=[0.95, 1.0, 0.7, 0.0], thick=0.014, lo=(3, 4), puff=0, skin=blade(CREAM, CREAM_DARK, "#8b7d70", veins=0.0, rim=0.2, root=1.0)).on("cap").set(name="fringe", dens=0.8))

    def gills(c):
        w = c.P - CAP
        a, r = np.arctan2(w @ Y, w @ X), np.hypot(w @ X, w @ Y) / WIDE
        g = np.abs(np.sin(11 * a))
        lit = step(0.25, 0.50, g) * step(0.20, 0.40, r)
        d = plain(c, mix(tile(c, "#2b4a44"), mix(tile(c, MINT_), tile(c, MINT_CORE), step(0.72, 0.95, g)), lit), 0.8, edgy=0.0)
        d["emit"] = lit * 0.8
        d["h"] = 0.016 * g
        return d
    under = lathe([(-0.13, 0.0), (-0.135, 0.15), (-0.075, 0.44), (-0.050, WIDE * 0.93)], 18, 72, gills, bevel=0).aim(UP, (0, 1, 0), CAP).on("gills").set(name="gills", dens=0.8, alone=True)
    return [top, under] + fringe


def robe():
    """His stalk: a pale robe in broad folds, a ragged ring of veil at the breast, a collar of threads for a beard."""
    def cloth(c):
        a = np.arctan2(c.P[:, 1], c.P[:, 0])
        f = np.sin(8 * a + 1.5 * np.sin(4 * c.P[:, 2] + 2 * a))
        low = step(0.55, 0.02, c.P[:, 2])
        k = mix(tile(c, "#7a6250"), tile(c, "#b59c7c"), step(-0.25, 0.15, f + 0.3 * hand(c.P, 0.3, 2)))
        k = mix(k, tile(c, "#4a3530"), low * 0.75)
        d = plain(c, k, 0.9, edge=CREAM_PALE, edgy=0.35)
        d["h"] = 0.014 * f
        return d
    fold = lambda a, x, r: r * (1 + 0.075 * np.sin(8 * a + 1.5 * np.sin(4 * x + 2 * a)) * step(0.75, 0.15, x))
    body = lathe([(0.015, 0.0), (0.02, 0.275), (0.10, 0.272), (0.26, 0.222), (0.46, 0.185), (0.66, 0.190), (0.80, 0.185), (0.94, 0.130), (1.04, 0.10)], 14, 64, cloth, bevel=0.02, axis="z", flute=fold)
    body.on(follow({"hem": ((0, 0, 0.02), (0, 0, 0.16), 0.20), "hips": ((0, 0, 0.36), (0, 0, 0.52), 0.14), "bust": ((0, 0, 0.72), (0, 0, 0.86), 0.12), "head": ((0.02, 0, 1.0), (0.02, 0, 1.05), 0.08)}, 0.05)).set(name="robe", dens=0.8, soft=80)
    out = [body]
    for k in range(7):          # the torn veil under the breast
        a = TAU * (k + 0.5) / 7
        d = V(math.cos(a), math.sin(a), 0)
        o = V(0, 0, 0.66) + d * 0.165
        out.append(leaf([o, o + d * 0.085 - (0, 0, 0.015), o + d * 0.155 - (0, 0, 0.11), o + d * (0.165 + 0.02 * (k % 2)) - (0, 0, 0.215)], 0.100, [norm(d + (0, 0, 1)), norm(d + (0, 0, 0.8)), d, d], cup=0.7, keel=0.08, profile=[0.7, 0.95, 1.0, 0.9, 0.6, 0.0], thick=0.016, lo=(3, 5), puff=0,
                        skin=blade("#b09a7c", "#7d6552", "#d2bf9b", veins=0.0, rim=0.3)).on("veil").set(name="veil", dens=0.8))
    for q, lit in ((1, 1), (-1, -1)):       # the stole, the owner's
        o = V(0.155, q * 0.085, 0.86)
        out.append(leaf([V(-0.02, q * 0.155, 0.90), o, V(0.235, q * 0.085, 0.60), V(0.285, q * 0.100, 0.27)], 0.075, [norm(V(0.1, q * 0.6, 1)), norm(V(0.8, q * 0.2, 0.7)), norm(V(1, q * 0.1, 0.15)), norm(V(1, q * 0.1, 0.25))], cup=0.35, keel=0.06, profile=[0.75, 0.80, 0.80, 0.84, 0.92, 1.0, 0.85, 0.0], thick=0.016, lo=(3, 7), puff=0,
                        skin=blade(team=1.0, lit=lit, veins=0.0)).on(f"stole.{'L' if q > 0 else 'R'}").set(name="stole", dens=1.0))
    return out


def face():
    c = V(0.085, 0, 0.955)
    way = norm(V(0.80, 0, 0.60))

    def skin(k, info):
        d = husk("#c0b096", "#85786a", "#ddd2b6", 0.010)(k, info)
        t, x = np.clip(k.q[:, 1] / info["long"], 0, 1), np.abs(k.q[:, 0])
        front = k.q[:, 2] > -0.5
        e = np.hypot((x - 0.060) / 0.040, (t - 0.46 + 0.5 * (x - 0.06)) / 0.115)
        d["col"] = mix(d["col"], tile(k, "#2c2b31"), step(1.55, 1.30, e) * front)
        lit = step(1.0, 0.85, e) * front
        d["emit"] = lit
        d["col"] = mix(d["col"], mix(tile(k, MINT_), tile(k, MINT_CORE), step(0.7, 0.4, e)), lit)
        return d
    out = [leaf([c + V(0.00, 0, 0.14), c + V(0.085, 0, 0.10), c + V(0.125, 0, 0.0), c + V(0.105, 0, -0.10)], 0.125, [norm(V(0.5, 0, 0.9)), norm(V(0.7, 0, 0.7)), way, norm(V(1, 0, 0.2))], cup=0.95, keel=0.16, profile=[0.6, 0.9, 1.0, 0.95, 0.75, 0.3], thick=0.026, lo=(6, 6), puff=0, hi=(72, 80), skin=skin).on("head").set(name="face", dens=2.0)]
    for k, (y, long, w) in enumerate(((0.0, 0.40, 0.055), (0.060, 0.32, 0.045), (-0.060, 0.34, 0.045))):
        p0 = c + V(0.115 - abs(y) * 0.5, y, -0.075)
        out.append(leaf([p0, p0 + V(0.055, y * 0.4, -long * 0.3), p0 + V(0.075, y * 0.7, -long * 0.68), p0 + V(0.06, y * 0.5, -long)], w, norm(V(1, y * 3, 0.3)), cup=0.8, keel=0.18, profile="long", thick=0.016, lo=(3, 5), puff=0, skin=blade("#c4bba4", "#8b8272", "#e0d8c0", veins=0.0, rim=0.2)).on("beard").set(name="beard"))
    return out


def arms():
    l, seg = [], {}
    for q, s, h in ((1, "L", HAND), (-1, "R", GRIP)):
        a, e = ARM * V(1, q, 1), ELBOW * V(1, q, 1)
        l += [Limb([a + (0, -0.05 * q, 0), a * 0.5 + e * 0.5, e], [0.070, 0.050, 0.040], 0.007, 1, 0.05), Limb([e, e * 0.5 + h * 0.5 + (0, 0, 0.01), h], [0.040, 0.040, 0.034], 0.007, 1, 0.05)]
        seg[f"arm.{s}"], seg[f"fore.{s}"] = (a + (0, 0.05 * q, 0), e, 0.0), (e, h, 0.0)
    out = [grown(l, 620, 0.016, 0.007, wood("#6e6158", "#40363a", "#a5977f")).on(follow(seg, 0.02)).set(name="arms", dens=0.8)]
    for q, s, h in ((1, "L", HAND), (-1, "R", GRIP)):      # wide sleeves, open below
        a, e = ARM * V(1, q, 1), ELBOW * V(1, q, 1)
        out.append(leaf([a + (-0.02, -0.03 * q, 0.065), a * 0.4 + e * 0.6 + (-0.02, 0.01 * q, 0.065), e * 0.55 + h * 0.45 + (-0.03, 0.03 * q, 0.030), e * 0.45 + h * 0.55 + (-0.06, 0.06 * q, -0.12)], 0.118, [norm(V(0, q * 0.4, 1)), norm(V(-0.1, q * 0.6, 1)), norm(V(0.2, q, 0.8)), norm(V(0.5, q, 0.3))], cup=1.05, keel=0.08, profile=[0.6, 0.8, 0.95, 1.0, 0.8, 0.0], thick=0.018, lo=(4, 5), puff=0,
                        skin=blade("#b09a7c", "#7d6552", "#d2bf9b", veins=0.0, rim=0.35, lit=q)).on(f"arm.{s}").set(name="sleeve", dens=0.9))
    for k, y in enumerate((0.05, 0.0, -0.05)):
        d = norm(V(0.9, y * 5, -0.15 + 0.15 * (k == 1)))
        out.append(limb([HAND - d * 0.01, HAND + d * 0.085 + (0, 0, 0.012), HAND + d * 0.165], [0.023, 0.020, 0.0], (5, 3), (24, 28), spike(base=0.3)).on("fore.L").set(name="finger"))
    fist = ball(0.050, 7, 20).move(*GRIP)
    fist.skins = [lambda c: plain(c, tile(c, "#7d7062"), 0.85, edge=CREAM_PALE, edgy=0.4)]
    return out + [fist.on("fore.R").set(name="fist")]


HOOK = V(0.44, -0.37, 1.36)


def staff():
    p = [V(0.24, -0.35, 0.03), V(0.27, -0.37, 0.45), V(0.26, -0.35, 0.95), V(0.22, -0.37, 1.30), V(0.27, -0.38, 1.47), V(0.40, -0.37, 1.48), HOOK]
    out = [limb(p, [0.026, 0.030, 0.033, 0.036, 0.036, 0.030, 0.014], (6, 14), (28, 120), spike("#6b5546", "#35272b", 0.15)).on("staff").set(name="staff")]
    out += fronds([((0.235, -0.37, 1.30), (-0.75, -0.45, 0.25), 0.26, 0.070, (0, 0, 1), blade(team=1.0), "staff", 0.10)], "pennon", lo=(4, 4), thick=0.014)
    c = HOOK - (0, 0, 0.255)
    out.append(limb([HOOK + (0, 0, 0.01), HOOK - (0, 0, 0.13)], [0.010, 0.010], (4, 2), (12, 12), spike("#b9ad97", "#6d5f58", 0.1)).on("censer").set(name="thread"))

    def glow(k):
        n = norm(k.P - c)
        d = plain(k, mix(tile(k, MINT_), tile(k, MINT_CORE), step(-0.25, 0.35, n[:, 2] * 0.5 + n[:, 0] * 0.5 + 0.3 * hand(k.P, 0.2, 4))), 0.4, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    out.append(ball(0.112, 10, 36, glow).scale(1, 1, 1.15).move(*c).on("censer").set(name="light", dens=1.5))
    for k in range(4):
        d = V(math.cos(k * TAU / 4 + 0.4), math.sin(k * TAU / 4 + 0.4), 0)
        out.append(leaf([c + d * 0.015 + (0, 0, 0.160), c + d * 0.110 + (0, 0, 0.100), c + d * 0.170 + (0, 0, 0.010), c + d * 0.200 - (0, 0, 0.075)], 0.058, [norm(d + (0, 0, 1)), d, d, norm(d - (0, 0, 0.6))], cup=0.8, keel=0.1, profile=[0.5, 1.0, 1.0, 0.85, 0.5, 0.0], thick=0.014, lo=(3, 5), puff=0, skin=husk("#7d5740", "#4a3236", "#c9ab82", 0.010)).on("censer").set(name="husk", dens=1.1))
    return out


def feet():
    out = []
    for a, long in ((0.0, 0.15), (0.6, 0.12), (-0.6, 0.12)):
        o, d = V(0.13, 0.13, 0), V(math.cos(a), math.sin(a), 0)
        out.append(limb([o + (0, 0, 0.085), o + d * long * 0.6 + (0, 0, 0.060), o + d * long + (0, 0, 0.018)], [0.055, 0.040, 0.014], (6, 3), (24, 28), spike("#8f806c", "#4b3f3f", 0.25)).on("foot.L").set(name="toe"))
    return both(*out)


def sporecaller(textures=True):
    m = Model("sporecaller", "plants")
    m.bone("hips", (0, 0, 0.42))
    m.bone("hem", (0, 0, 0.26), "hips")
    m.bone("bust", (0, 0, 0.64), "hips")
    m.bone("veil", (0, 0, 0.66), "bust")
    m.bone("head", (0.03, 0, 0.93), "bust")
    m.bone("cap", CAP, "head")
    m.bone("gills", CAP, "cap")
    m.bone("beard", (0.20, 0, 0.88), "head")
    m.bone("stole.L", (0.155, 0.085, 0.84), "bust")
    m.bone("arm.L", ARM, "bust")
    m.bone("fore.L", ELBOW, "arm.L")
    m.bone("hand.L", HAND, "fore.L")
    m.bones["hand.R"] = (tuple(GRIP), "fore.R")
    m.bone("staff", GRIP, "bust")
    m.bone("censer", HOOK, "staff")
    m.bone("foot.L", (0.12, 0.13, 0.05))
    m.bone("tip", (0.52, -0.20, 1.10))
    m.add(cap(), robe(), face(), arms(), staff(), feet())
    import sporecaller_motion
    sporecaller_motion.clips(m)
    m.build(textures)
    return m
