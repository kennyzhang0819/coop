"""The Brute: a hunchback sewn together from bigger men, who carries his own headstone on a beam."""
import math

from blight_sculpt import *
from blight_skins import *
from model import *
from paint import lay, mix, rgb, step
from shapes import *

V = lambda *a: np.array(a, float)

HIP, KNEE, ANKLE = V(-0.1, 0.27, 0.74), V(0.09, 0.37, 0.43), V(-0.05, 0.4, 0.15)
SHL, ELL, WRL = V(0.05, 0.68, 1.45), V(-0.04, 0.95, 1.03), V(0.32, 0.96, 0.72)
SHR, ELR, WRR = V(0.02, -0.72, 1.5), V(-0.1, -0.98, 0.98), V(0.27, -0.95, 0.62)
GRIP = V(0.44, -0.93, 0.5)                          # the middle of the right fist
BEAM = norm(V(1, 0.05, -0.16))                      # where the maul points at rest
HEAD = V(0.36, 0.02, 1.52)
JAW = V(0.44, 0.02, 1.44)
NECK = V(0.4, 0.02, 1.5)

CORD = timber("#3b2a1f")
BURST = [(-0.12, 0.08, 1.93), (-0.36, 0.1, 1.76), (-0.52, 0.05, 1.45), (-0.5, 0.0, 1.2)]   # the wound down his back
WOUNDS = [((0.42, 0.02, 1.5), 0.09), (tuple(ELR + norm(WRR - ELR) * 0.15), 0.08), ((0.36, 0.3, 1.2), 0.1), ((0.2, 0.42, 0.52), 0.08), ((-0.42, -0.36, 1.32), 0.12)]
SICK = [((-0.12, 0.08, 1.93), 0.3), ((-0.4, 0.1, 1.72), 0.34), ((-0.52, 0.05, 1.45), 0.32), ((0.2, 0.52, 1.12), 0.2)]
SEAM_BELLY = [(0.2, -0.26, 0.88), (0.27, -0.1, 0.96), (0.3, 0.06, 1.04), (0.36, 0.1, 1.2), (0.42, 0.06, 1.36)]
_d = norm(WRR - ELR)
_s = norm(np.cross(_d, V(0, 0, 1)))
SEAM_ELBOW = [tuple(ELR + _d * 0.035 + (_s * math.cos(a) + np.cross(_s, _d) * math.sin(a)) * 0.18) for a in np.linspace(0, TAU, 13)]
SEAM_BACK = [(-0.35, -0.5, 1.62), (-0.46, -0.3, 1.5), (-0.52, -0.2, 1.3)]


def body():
    c = Clay()
    # trunk: a pelvis, a gut that hangs, a barrel, a hump far higher than the head
    c.ball((-0.1, 0, 0.78), (0.28, 0.38, 0.2), "hips", 0.1)
    c.ball((-0.04, 0, 0.98), (0.27, 0.32, 0.24), "hips", 0.1)
    c.ball((0.02, 0, 1.33), (0.41, 0.54, 0.31), "chest", 0.1)
    c.ball((-0.18, 0.02, 1.58), (0.42, 0.52, 0.36), "chest", 0.14)
    c.both("ball", (0.24, 0.24, 1.36), (0.2, 0.27, 0.17), "chest", 0.07)                       # breast
    c.both("tube", [(0.2, 0.1, 1.62), (-0.02, 0.4, 1.72), (0.02, 0.66, 1.58)], [0.17, 0.2, 0.18], "chest", 0.08)     # yoke
    c.both("tube", [(-0.4, 0.2, 1.6), (-0.42, 0.42, 1.36), (-0.24, 0.46, 1.08)], [0.12, 0.17, 0.1], "chest", 0.07)   # lats
    for k, z in enumerate((1.33, 1.225, 1.125)):          # the ribs stand out over an empty belly
        w = 0.50 - 0.05 * k
        c.both("tube", [(-0.28, w - 0.06, z + 0.13), (0.0, w + 0.045, z + 0.06), (0.26, w - 0.13, z - 0.02), (0.42 - 0.04 * k, 0.1, z - 0.05)], [0.03, 0.043, 0.043, 0.034], "chest", 0.03, fine=12)
    for z, x in ((0.74, -0.37), (0.86, -0.33), (0.98, -0.33), (1.1, -0.4)):            # knobs of the spine
        c.ball((x, 0, z), (0.07, 0.055, 0.045), "hips", 0.04)
    c.tube([(-0.05, 0.03, 1.72), (0.18, 0.02, 1.64), (0.4, 0.02, 1.52)], [0.3, 0.24, 0.17], "chest", 0.09)            # neck
    # left arm: long and stringy
    c.ball(SHL + (0, 0.02, 0.03), (0.22, 0.2, 0.23), "arm.L", 0.07)
    c.tube([SHL, SHL * 0.5 + ELL * 0.5 + (0.05, 0.03, 0), ELL], [0.16, 0.135, 0.095], "arm.L", 0.05)
    c.tube([SHL * 0.8 + ELL * 0.2 + (-0.09, 0.02, 0), SHL * 0.4 + ELL * 0.6 + (-0.09, 0.03, 0), ELL + (-0.03, 0, 0.03)], [0.07, 0.1, 0.06], "arm.L", 0.03)
    c.ball(ELL, 0.105, "fore.L", 0.04)
    c.tube([ELL, ELL * 0.62 + WRL * 0.38 + (0, 0.02, 0.01), WRL], [0.1, 0.12, 0.075], "fore.L", 0.05)
    c.tube([ELL + (0, -0.05, 0.03), ELL * 0.5 + WRL * 0.5 + (0, -0.07, 0.06), WRL + (0, -0.03, 0.03)], [0.06, 0.075, 0.035], "fore.L", 0.025)
    # its hand, open
    pl = WRL + (0.11, -0.01, -0.075)
    c.tube([WRL, pl], [0.085, 0.1], "hand.L", 0.04, flat=((0.45, 0.1, 0.9), 0.65))
    for i, (y, l) in enumerate(((0.085, 0.9), (0.028, 1.05), (-0.035, 1.05), (-0.095, 0.9))):
        a = pl + (0.05, y, 0.0)
        c.tube([a, a + V(0.1, y * 0.35, 0.02) * l, a + V(0.165, y * 0.45, -0.045) * l, a + V(0.175, y * 0.4, -0.12) * l], [0.042, 0.038, 0.033, 0.024], "hand.L", 0.018, fine=9)
    c.tube([pl + (-0.05, -0.08, 0), pl + (0.02, -0.16, -0.03), pl + (0.09, -0.17, -0.09)], [0.045, 0.04, 0.026], "hand.L", 0.02, fine=6)
    # right arm: another man's, twice as thick, sewn on at the elbow
    c.ball(SHR + (0, -0.02, 0.05), (0.28, 0.26, 0.29), "arm.R", 0.07)
    c.tube([SHR, SHR * 0.5 + ELR * 0.5 + (0.07, -0.03, 0), ELR], [0.22, 0.225, 0.15], "arm.R", 0.05)
    c.tube([SHR * 0.85 + ELR * 0.15 + (-0.12, -0.02, 0), SHR * 0.4 + ELR * 0.6 + (-0.12, -0.03, 0), ELR + (-0.03, 0, 0.04)], [0.09, 0.13, 0.07], "arm.R", 0.03)
    c.ball(ELR, 0.165, "arm.R", 0.04)
    c.tube([SHR + (0.1, -0.12, 0.05), SHR * 0.45 + ELR * 0.55 + (0.09, -0.13, 0.02), ELR + (0.05, -0.08, 0.09)], [0.1, 0.12, 0.05], "arm.R", 0.022)     # biceps
    c.tube([SHL + (0.08, 0.1, 0.0), SHL * 0.45 + ELL * 0.55 + (0.08, 0.07, 0.0), ELL + (0.05, 0.04, 0.06)], [0.07, 0.08, 0.035], "arm.L", 0.02)
    c.both("tube", [HIP + (0.16, 0.03, 0.02), (0.17, 0.36, 0.6), KNEE + (0.07, 0, 0.07)], [0.1, 0.11, 0.05], "thigh.L", 0.03)
    c.both("tube", [KNEE + (-0.09, 0.02, 0.02), (-0.13, 0.42, 0.31), ANKLE + (-0.05, 0, 0.04)], [0.06, 0.09, 0.035], "shin.L", 0.03)
    # legs: short pillars
    c.both("tube", [HIP + (0, -0.02, 0.05), (0.02, 0.33, 0.6), KNEE], [0.25, 0.23, 0.155], "thigh.L", 0.07)
    c.both("ball", KNEE + (0.03, 0, 0.0), 0.145, "shin.L", 0.05)
    c.both("tube", [KNEE, (-0.03, 0.39, 0.3), ANKLE], [0.14, 0.165, 0.115], "shin.L", 0.05)
    c.both("tube", [ANKLE, (0.1, 0.41, 0.09), (0.2, 0.42, 0.07)], [0.13, 0.12, 0.09], "foot.L", 0.05, flat=((0, 0, 1), 0.8))
    for y, x in ((0.31, 0.27), (0.42, 0.31), (0.53, 0.26)):
        c.both("tube", [(0.12, 0.41 + (y - 0.41) * 0.7, 0.075), (x, y, 0.06)], [0.07, 0.055], "foot.L", 0.02)
    c.field(lambda P: P[:, 2] - 0.004, (-0.3, -0.7, -0.2), (0.5, 0.7, 0.004), None, 0.01, True)     # stands flat
    # open flank, open back
    c.ball((0.2, 0.52, 1.12), (0.17, 0.15, 0.16), None, 0.05, cut=True)
    back = [V(*p) for p in BURST]
    c.tube(back, [0.03, 0.085, 0.08, 0.025], None, 0.09, cut=True)

    def dent(P):
        # folds of the gut, sinews over the arms: broad forms, not grain
        z = P[:, 2]
        gut = 0.6 * np.exp(-((P[:, 0] - 0.24) / 0.2) ** 2 - (P[:, 1] / 0.4) ** 2)
        d = 0.02 * gut * np.sin((z - 0.8) * 26 + 2.5 * np.abs(P[:, 1])) * np.exp(-((z - 0.95) / 0.2) ** 2)
        return d - 0.022 * (noise(P, 0.2, 2, 51) - 0.5)
    c.dent = dent
    return c


def forearm():
    """His right arm from the elbow on is another man's, twice as thick: a piece of its own, so that the seam can give."""
    c = Clay()
    c.ball(ELR, 0.178, "fore.R", 0.05)
    c.tube([ELR, ELR * 0.6 + WRR * 0.4 + (0, -0.02, 0.03), WRR], [0.172, 0.235, 0.125], "fore.R", 0.05)
    c.tube([ELR + (0, 0.07, 0.04), ELR * 0.5 + WRR * 0.5 + (0.02, 0.1, 0.1), WRR + (0.02, 0.03, 0.07)], [0.08, 0.1, 0.05], "fore.R", 0.03)
    # its fist, closed round the beam
    s = norm(np.cross(BEAM, V(0, 0, 1)))            # to his right
    u = np.cross(s, BEAM)
    c.tube([WRR, GRIP + u * 0.09 + s * 0.02 - BEAM * 0.03], [0.12, 0.12], "hand.R", 0.05)
    for i, x in enumerate((-0.1, -0.034, 0.034, 0.1)):
        at = GRIP + BEAM * x
        ring = [at + (s * math.cos(a) + u * math.sin(a)) * 0.108 for a in np.radians((70, 20, -30, -80, -130))]
        c.tube(ring, [0.05, 0.053, 0.05, 0.046, 0.036], "hand.R", 0.016, fine=10)
    ring = [GRIP + BEAM * (0.02 + 0.05 * i) + (s * math.cos(a) + u * math.sin(a)) * 0.112 for i, a in enumerate(np.radians((110, 150, 200, 240)))]
    c.tube(ring, [0.055, 0.052, 0.046, 0.035], "hand.R", 0.02, fine=8)
    c.dent = lambda P: -0.02 * (noise(P, 0.17, 2, 51) - 0.5)
    skin = hide(base="#717a48", wounds=[(tuple(ELR - norm(WRR - ELR) * 0.16), 0.08)], seams=[SEAM_ELBOW], size=0.9)

    def rough(P, N):
        return 0.009 * (noise(P, 0.05, 3, 58) - 0.5) - 0.008 * step(0.9, 1.0, 1 - np.abs(2 * noise(P, 0.13, 2, 59, (1, 1, 1.8)) - 1)) * step(0.5, 0.75, noise(P, 0.35, 2, 60))
    p = mould(c, 1500, 0.0125, skin, rough=rough, reach=0.045).set(name="forearm", dens=1.0)
    p.add(*lace(c, SEAM_ELBOW, 0.07, 0.065, 0.0115, CORD), lo=False)
    return p


def flesh(c):
    seams = [SEAM_BELLY, SEAM_BACK]

    def rough(P, N):
        r = 0.010 * (noise(P, 0.06, 3, 53) - 0.5)
        arm = np.clip(np.abs(P[:, 1]) - 0.6, 0, 0.1) * 10
        r += 0.006 * arm * (noise(P, 0.035, 2, 54, (1, 1, 5)) - 0.5)          # sinews
        crease = 1 - np.abs(2 * noise(P, 0.16, 2, 56) - 1)
        return r - 0.010 * step(0.9, 1.0, crease) * step(0.5, 0.75, noise(P, 0.4, 2, 60))
    skin = hide("#626f42", "#2f3b2c", "#989a66", wounds=WOUNDS, sick=SICK, seams=seams, under=(0.1, 1.0))
    keep = lambda P: np.where((P[:, 0] > 0.28) & (P[:, 2] < 0.85) & (np.abs(P[:, 1]) > 0.7), 0.5, 0.0)
    p = mould(c, 4300, 0.0135, skin, rough=rough, keep=keep, reach=0.05).set(name="flesh")
    st = CORD
    for line in seams:
        p.add(*lace(c, line, 0.075, 0.06, 0.0105, st), lo=False)
    return p


def back_growth(c):
    """What broke out of him: a fan of splinters, the tallest behind the hump, and the light under them."""
    out = []
    glow = Clay()
    back = [V(*p) for p in BURST]
    glow.tube([p + (0.09, 0, -0.07) for p in back[:2]] + [p + (0.09, 0, 0) for p in back[2:]], [0.05, 0.12, 0.11, 0.04], "chest", 0.0)
    g = mould(glow, 180, 0.012, ember(), rough=lambda P, N: 0.03 * (noise(P, 0.07, 2, 57) - 0.5), reach=0.04).on("chest").set(name="light", dens=0.5)
    out.append(g)
    rows = [  # place, way, length, thickness
        ((-0.14, 0.2, 1.8), (-0.4, 0.4, 1), 0.72, 0.135), ((-0.2, -0.12, 1.84), (-0.7, -0.35, 1), 0.5, 0.1),
        ((-0.36, 0.26, 1.62), (-1, 0.6, 0.85), 0.8, 0.15), ((-0.42, -0.12, 1.58), (-1, -0.4, 0.75), 0.68, 0.135),
        ((-0.5, 0.2, 1.36), (-1, 0.5, 0.3), 0.46, 0.105), ((-0.5, -0.12, 1.32), (-1, -0.35, 0.2), 0.36, 0.09),
        ((-0.25, 0.38, 1.7), (-0.4, 1, 0.8), 0.3, 0.07)]
    for i, (at, d, l, r) in enumerate(rows):
        out.append(crystal(at, d, l, r, 6 if r > 0.08 else 5, i + 3, 0.32, growth(), 0.08 * (-1) ** i).on(("growth1", "chest", "growth2", "growth3", "chest", "chest", "chest")[i]).set(name=f"growth {i}", dens=0.85))
    # broken ribs stand round the hole
    for i, (at, d, l) in enumerate((((-0.28, -0.26, 1.78), (-0.4, 0.3, 1), 0.24), ((-0.46, -0.25, 1.52), (-1, 0.25, 0.6), 0.24), ((-0.47, 0.36, 1.5), (-1, 0.1, 0.5), 0.2))):
        p, n = c.hit(V(*at) + norm(V(*d)) * 0.4, -norm(V(*d)))
        d = norm(V(*d))
        path = [p - d * 0.06, p + d * l * 0.5 + n * 0.02, p + d * l + V(0.05, -0.1 * np.sign(at[1]), 0.02)]
        out.append(spur(path, [0.042, 0.034, 0.008], bone(), (6, 4)).on("chest").set(name="rib", dens=0.8))
    return out


def flank(c):
    """The hole in his side, with ribs across and light behind them."""
    out = [mould(Clay().ball((0.14, 0.38, 1.12), (0.12, 0.1, 0.12), "chest", 0), 70, 0.012, ember(by=lambda c: c.noise(0.05, 3, 71) * 0.7)).on("chest").set(name="flank light", dens=0.5)]
    for k, z in enumerate((1.2, 1.115, 1.03)):
        path = c.snap([(-0.02, 0.6, z + 0.04), (0.36, 0.42, z - 0.05)])
        a, b = path
        mid = (a + b) / 2 + V(0.07, 0.115, 0)
        out.append(spur([a - (0, 0.03, 0), mid, b - (0.03, 0.02, 0)], [0.028, 0.03, 0.024], bone("#c4b48e"), (5, 5)).on("chest").set(name="flank rib", dens=0.8))
    return out


def head():
    c = Clay()
    o = V(0.56, 0.02, 1.56)
    c.ball(o + (-0.02, 0, 0.055), (0.21, 0.165, 0.165), "head", 0.05)
    c.ball(o + (-0.13, 0, 0.0), (0.16, 0.14, 0.15), "head", 0.05)
    c.tube([o + (0.09, -0.145, 0.115), o + (0.16, -0.07, 0.092), o + (0.195, 0, 0.062), o + (0.16, 0.07, 0.092), o + (0.09, 0.145, 0.115)], [0.034, 0.045, 0.046, 0.045, 0.034], "head", 0.022)           # brow
    c.both("tube", [V(0.72, 0.13, 1.545), V(0.6, 0.175, 1.52), V(0.46, 0.17, 1.55)], [0.036, 0.04, 0.026], "head", 0.02)             # cheekbones
    c.ball(o + (0.15, 0, -0.05), (0.1, 0.11, 0.08), "head", 0.04)                                                                    # upper jaw
    c.vols[-1].k = 0.04
    c.both("ball", V(0.755, 0.075, 1.585), (0.085, 0.062, 0.05), None, 0.02, cut=True)                                                # sockets
    c.both("ball", V(0.6, 0.2, 1.62), (0.09, 0.05, 0.06), None, 0.05, cut=True)                                                    # temples
    c.both("tube", [V(0.86, 0.018, 1.58), V(0.76, 0.03, 1.53)], [0.02, 0.034], None, 0.012, cut=True)                                # no nose left
    c.vols = [v if v.bone != "head.R" else v for v in c.vols]
    cut = [(0.73, -0.085, 1.7), (0.62, -0.04, 1.79), (0.5, -0.03, 1.8), (0.36, -0.07, 1.74)]
    rough = lambda P, N: 0.008 * (noise(P, 0.045, 3, 63) - 0.5) - 0.006 * step(0.85, 1, 1 - np.abs(2 * noise(P, 0.09, 2, 66) - 1))
    old = bone("#b3a57f", "#c8bb93", "#7a694c")

    def bare(c, d):
        """On his left the hide has come off the skull."""
        k = c.P[:, 1] - 0.045 + 0.09 * (noise(c.P, 0.07, 3, 67) - 0.5)
        k = np.where(c.P[:, 2] > 1.5, k, -1)
        t = step(-0.004, 0.004, k)
        b = old(c)
        b["h"] = b["h"] - 0.012
        d = lay(d, b, t)
        rim = np.exp(-((k + 0.012) / 0.009) ** 2)
        d["col"] = mix(d["col"], np.tile(rgb("#5a2826"), (c.n, 1)), rim * 0.8)
        dark = step(0.075, 0.035, np.linalg.norm((c.P - (0.77, 0, 1.59)) * (1, 0, 1), axis=1) + 0.7 * np.abs(np.abs(c.P[:, 1]) - 0.078))
        d["col"] = mix(d["col"], np.tile(rgb("#120c10"), (c.n, 1)), dark * 0.92)
        return d
    skin = hide(base="#8a9458", pale="#b5b27e", seams=[cut], size=0.7, team=bare, wounds=[((0.33, 0.02, 1.5), 0.075)])
    p = mould(c, 1500, 0.0085, skin, rough=rough, reach=0.03).on("head").set(name="head", dens=1.5)
    p.add(*lace(c, cut, 0.1, 0.05, 0.009, CORD), lo=False)
    out = [p]
    # an iron staple holds the skull together
    eye = ball(0.027, 8, 20, ember("#ffb070", "#ff2408", 1.0, by=lambda c: step(0.7, 1.05, c.N[:, 0] * 0.65 + c.N[:, 2] * 0.55)))
    out += both(eye.scale(0.9, 1.35, 0.62).rot("x", 24).move(0.752, 0.08, 1.592).on("head").set(name="eye", dens=2.5))
    # the lower jaw: bigger than the skull it hangs from
    j = Clay()
    j.both("tube", [(0.45, 0.155, 1.47), (0.52, 0.172, 1.35), (0.67, 0.15, 1.315), (0.79, 0.075, 1.35), (0.82, 0.0, 1.365)], [0.04, 0.058, 0.052, 0.05, 0.052], "jaw", 0.03, fine=12)
    j.ball((0.66, 0, 1.31), (0.14, 0.12, 0.05), "jaw", 0.05)
    p = mould(j, 620, 0.009, hide(base="#6d7746", size=0.7, wounds=[((0.76, -0.12, 1.4), 0.04)]), rough=rough, reach=0.03).on("jaw").set(name="jaw", dens=1.3)
    for y, l in ((-0.12, 0.05), (-0.062, 0.075), (-0.012, 0.045), (0.04, 0.085), (0.088, 0.04)):
        x = 0.832 - 2.6 * y * y
        p.add(spur([(x - 0.02, y, 1.37), (x - 0.008, y * 1.04, 1.37 + l)], [0.022, 0.009], bone("#b5a47a", "#cbbd92"), (5, 2), (14, 10)))
    out.append(p)
    up = None
    for y, l in ((-0.1, 0.07), (-0.05, 0.05), (0.004, 0.085), (0.062, 0.055), (0.105, 0.075)):
        x = 0.80 - 2.4 * y * y
        q = spur([(x - 0.02, y, 1.49), (x + 0.004, y * 1.02, 1.485 - l)], [0.021, 0.006], bone("#b5a47a", "#cbbd92"), (5, 2), (14, 10))
        up = up.add(q) if up else q
    out.append(up.on("head").set(name="teeth", dens=1.1))
    for q, l in ((1, 0.17), (-1, 0.07)):
        out.append(spur([(0.745, 0.115 * q, 1.35), (0.80, 0.15 * q, 1.42), (0.785, 0.165 * q, 1.40 + l)], [0.036, 0.029, 0.006 if q > 0 else 0.02], bone("#cdbd90", "#ece0ba"), (6, 4)).on("jaw").set(name="tusk", dens=1.1))
    for p in out:                    # a head this far down has to be a size too big
        for g in (p.lo, p.hi):
            g.v = (g.v - NECK) * 1.16 + NECK
    out.append(ball(0.1, 6, 12, ink("#1a0d10")).scale(1.25, 1.2, 0.55).move(0.63, 0, 1.42).on("head").set(name="maw", dens=0.3))
    return out


def ink(col):
    return lambda c: plain(c, col, 0.6, 0.0, 0.0, edgy=0.1, dirt=0.2)


def claws(c):
    d = norm(WRR - ELR)
    out = [spur([(0.28, 0.02, 1.54), (0.42, 0.02, 1.51), (0.52, 0.02, 1.52)], [0.055, 0.055, 0.035], bone(), (6, 2)).on("chest").set(name="neck bone", dens=0.6),        # both hidden till he is torn apart
           spur([ELR - d * 0.05, ELR + d * 0.12, ELR + d * 0.24], [0.06, 0.055, 0.03], bone(), (6, 2)).on("arm.R").set(name="arm bone", dens=0.6)]
    pl = WRL + (0.11, -0.01, -0.075)
    for y, l in ((0.085, 0.9), (0.028, 1.05), (-0.035, 1.05), (-0.095, 0.9)):
        a = pl + (0.05, y, 0.0) + V(0.175, y * 0.4, -0.11) * l
        out.append(spur([a + (0, 0, 0.02), a + (0.012, 0, -0.05), a + (-0.02, 0, -0.115)], [0.026, 0.02, 0.003], bone(), (5, 3)).on("hand.L").set(name="claw"))
    a = pl + (0.09, -0.17, -0.08)
    out.append(spur([a, a + (0.03, 0.0, -0.05), a + (0.03, 0.02, -0.1)], [0.026, 0.02, 0.003], bone(), (5, 3)).on("hand.L").set(name="claw"))
    for y, x in ((0.31, 0.27), (0.42, 0.31), (0.53, 0.26)):
        out += both(spur([(x + 0.01, y, 0.075), (x + 0.075, y, 0.07), (x + 0.12, y, 0.02)], [0.04, 0.032, 0.005], bone(), (5, 3)).on("foot.L").set(name="toe"))
    return out


def rags(c):
    """The owner's colour: a torn shroud over the hump's front and the big shoulder, and what hangs from the belt."""
    out = []

    def region(P):
        x, y, z = P.T
        tear = 0.05 * np.abs(((np.arctan2(y + 0.35, x + 0.05) * 5.1) % 2) - 1) + 0.10 * (noise(P, 0.13, 2, 73) - 0.5)
        low = np.where(y < -0.45, 1.3 + 0.22 * np.clip(x, -0.3, 0.3), 1.56 - 0.12 * np.clip(x, -1, 1))       # deep over the arm, a collar elsewhere
        low = low + 0.2 * step(0.1, 0.42, y)
        d = low + tear * 2.4 - z
        d = np.maximum(d, y - 0.3 - tear * 1.5)
        d = np.maximum(d, -(x + 0.12 + 0.25 * np.clip(-y - 0.3, 0, 0.6) + tear))                                 # the growth has torn it open behind
        return np.maximum(d, x + z * 0.9 - 1.92)                                                                   # and it ends at the neck
    def fold(P):
        a = np.arctan2(P[:, 1] + 0.62, P[:, 0] - 0.02) * 0.9 + 0.5 * P[:, 2]
        low = np.clip((1.92 - P[:, 2]) * 3.2, 0.2, 1)
        x = a * 7 + 3.2 * noise(P, 0.45, 1, 75) + 1.5 * P[:, 1]
        sharp = 1 - 2 * np.abs(np.sin(x)) ** 0.7            # round backs, narrow valleys
        return -0.021 * sharp * low - 0.012 * step(0.9, 1.0, 1 - np.abs(2 * noise(P, 0.3, 2, 76, (1.6, 0.7, 1)) - 1))
    old = lambda P: 0.016 * np.sin(8 * np.arctan2(P[:, 1] + 0.7, P[:, 0] + 0.02) + 7 * noise(P, 0.4, 1, 75)) * np.clip((1.75 - P[:, 2]) * 4, 0.15, 1)

    def hem(c, d):
        """A dirty, fraying edge."""
        e = -c.q[:, 0]
        f = step(0.09, 0.0, e + 0.03 * (c.noise(0.03, 2, 133) - 0.5))
        d["col"] = d["col"] * (1 - 0.62 * f)[:, None]
        return d
    p = drape(c, 0.05, region, 1500, 0.0125, shroud(team=1.0, stripe=hem), folds=fold, reach=0.055, soft=60, q=lambda P: np.column_stack([region(P), P[:, 0], P[:, 1]]))
    p.bone = c.bind(0.06, ("chest", "arm.R"))
    out.append(p.set(name="shroud", dens=1.05))

    def flap(sign, x0, wide, long, teeth):
        def fn(u, v):
            s = (u - 0.5) * 2
            rag = np.interp(u, np.linspace(0, 1, len(teeth)), teeth)
            w = wide * (1 + 0.18 * v)
            return np.stack([x0 + sign * (0.02 + 0.09 * v - 0.07 * s * s + 0.018 * np.cos(s * 6 + 1) * v), -sign * s * w, 0.78 - long * v * rag], -1)
        return fn
    teeth = (0.62, 0.9, 0.7, 1.0, 0.78, 0.95, 0.55)
    band = lambda c, d: _cross(c, d)
    f = sheet(flap(1, 0.33, 0.2, 0.52, teeth), (7, 4), (90, 50), 0.016, shroud(team=1.0, stripe=band), bump=lambda u, v: 0.008 * np.sin(u * 17) * v)
    out.append(f.on(lambda v: {"flap": smooth((0.76 - v[:, 2]) / 0.1), "hips": 1 - smooth((0.76 - v[:, 2]) / 0.1)}).set(name="flap", dens=1.0))
    f = sheet(flap(-1, -0.43, 0.24, 0.5, teeth[::-1]), (7, 4), (90, 50), 0.016, shroud("#4e463c"), bump=lambda u, v: 0.008 * np.sin(u * 15 + 1) * v)
    out.append(f.on(lambda v: {"tail": smooth((0.76 - v[:, 2]) / 0.1), "hips": 1 - smooth((0.76 - v[:, 2]) / 0.1)}).set(name="back flap", dens=0.7))
    return out


def _cross(c, d):
    """Our mark of the Blight: a gate with a drop under it, in old gilt."""
    x, y = c.q[:, 0], c.q[:, 1] - 0.2
    e = np.minimum(np.abs(np.hypot(x, y) - 0.062) + 9 * (y > 0.01), np.maximum(np.abs(np.abs(x) - 0.062), np.abs(y - 0.035) - 0.035))
    e = np.minimum(e, np.maximum(np.abs(x) - 0.004, np.abs(y - 0.02) - 0.05))
    k = ((1 - step(0.007, 0.011, e)) * (c.q[:, 2] > -0.5) * step(0.3, 0.5, c.noise(0.04, 2, 77))).astype(np.float32)
    d["col"] = mix(d["col"], np.tile(rgb("#b99a55"), (c.n, 1)), k * 0.9)
    d["team"] = d["team"] * (1 - k)
    return d


def link(r=0.05, t=0.017):
    """One chain link, long along x."""
    a = np.linspace(0, TAU, 9)
    return limb([(1.45 * r * math.cos(x), r * math.sin(x), 0) for x in a], [t] * 9, (5, 9), (12, 48), rust(), caps=(False, False)).set(soft=80, reach=0.02)


def iron(c):
    out = []
    # a belt of chain over hide
    P, O = around(0.755, 0.40, 0.455, 20, -0.02, 0, tilt=lambda a: -0.035 * math.cos(a))
    P = c.snap(P)
    belt = strap(P + O * 0.004, O, 0.085, 0.024, timber("#3a2a20"), closed=True, lo=16, hi=130)
    n = 26
    Q, U = spline(np.vstack([P, P[:1]]), np.arange(n) / n), norm(spline(np.vstack([O, O[:1]]), np.arange(n) / n))
    for i in range(n):
        d = norm(Q[(i + 1) % n] - Q[i - 1])
        belt.add(link(0.034, 0.012).rot("x", 25 if i % 2 else 80).aim(d, U[i], Q[i] + U[i] * 0.032), lo=False)
    out.append(belt.on("hips").set(name="belt", dens=0.9, reach=0.06))
    b = plate([(-0.09, -0.06), (-0.1, 0.04), (0, 0.085), (0.1, 0.04), (0.09, -0.06), (0, -0.095)], 0.024, rx=0.3, corner=0.012, lo=0.08, bulge=0.01, back=False, skin=rust(holes=[(-0.06, 0), (0.06, 0)]))
    at, nn = c.hit((1.0, 0, 0.74), (-1, 0, 0))
    out.append(b.face((1, 0, 0.1), (0, 0, 1), at + (0.035, 0, 0)).on("hips").set(name="buckle"))
    # a boiler plate nailed onto the left shoulder
    pad = plate([(-0.24, -0.13), (-0.25, 0.1), (-0.13, 0.2), (0.06, 0.18), (0.13, 0.22), (0.24, 0.12), (0.23, -0.1), (0.1, -0.19), (-0.06, -0.15)], 0.03, rx=0.27, ry=0.33, corner=0.02, lo=0.085, bulge=0.012,
                skin=rust(holes=[(-0.19, 0.06), (0.17, 0.12), (0.17, -0.09), (-0.17, -0.09), (-0.02, 0.13)]))
    q, _ = c.hit(SHL + V(0.02, 0.62, 0.8), -V(0.02, 0.62, 0.8))
    out.append(pad.face((0.02, 0.6, 0.8), (0, -0.8, 0.6), q + V(0, 0.03, 0.045)).on("arm.L").set(name="pad", dens=1.05))
    pad2 = plate([(-0.19, -0.09), (-0.2, 0.07), (0.0, 0.11), (0.2, 0.06), (0.18, -0.1), (0.03, -0.13)], 0.026, rx=0.22, ry=0.6, corner=0.016, lo=0.09, bulge=0.008, skin=rust(red="#6d3a22", amount=0.8, holes=[(-0.15, 0.0), (0.15, 0.0)]))
    q, _ = c.hit(SHL + V(0.0, 1, -0.06), (0, -1, 0))
    out.append(pad2.face((0.04, 1, 0.16), (0, 0, 1), q + V(0, 0.032, 0)).on("arm.L").set(name="pad 2"))
    for x, y, l in ((-0.1, 0.0, 0.2), (0.08, 0.02, 0.26)):
        at = c.hit(SHL + V(x, 0.5 + y, 0.8), (0, -0.45, -0.8))[0]
        out.append(spur([at, at + V(-0.02, 0.1, 0.55 * l), at + V(-0.08, 0.13, l)], [0.042, 0.034, 0.005], bone(), (6, 4)).on("arm.L").set(name="nail"))
    # a manacle with what is left of its chain
    d = norm(WRL - ELL)
    n = norm(np.cross(d, V(0, 1, 0)))
    s = np.cross(n, d)
    a = TAU * np.arange(12) / 12
    O = np.cos(a)[:, None] * s + np.sin(a)[:, None] * n
    cuff = strap(ELL * 0.22 + WRL * 0.78 + O * 0.112, O, 0.085, 0.026, rust(amount=0.35), closed=True, lo=10, hi=70)
    out.append(cuff.on("fore.L").set(name="cuff"))
    first = link(0.042, 0.016)
    for i in range(3):
        q = first if i == 0 else first_free.copy().set(twin=first)
        if i == 0:
            first_free = first.copy()
        at = ELL * 0.22 + WRL * 0.78 + V(-0.03, 0.03, -0.155 - 0.095 * i)
        out.append(q.rot("x", 90 * (i % 2)).rot("y", 90).move(*at).on("chain").set(name="link", dens=0.8))
    return out


def maul():
    """In its own frame: x along the beam, the fist round 0."""
    out = []
    beam = limb([(-0.42, 0, 0.0), (-0.2, 0.004, 0.004), (0.2, 0, -0.004), (0.7, 0.004, 0.0), (1.12, 0, 0)], [0.05, 0.056, 0.06, 0.064, 0.06], (6, 5), (56, 90), timber(), power=3.2, bump=lambda u, v: 0.007 * np.sin(v * 40 + 9 * np.sin(TAU * u)) * np.sin(TAU * u * 2))
    out.append(beam.set(name="beam", dens=0.8))
    rnd = np.random.default_rng(5)
    # the headstone, broken off at one corner, stands across the beam
    o = [(-0.2, -0.40), (0.2, -0.40), (0.205, 0.20)] + [(0.2 * math.cos(a), 0.20 + 0.16 * math.sin(a)) for a in np.radians((25, 55, 90, 118))] + [(-0.11, 0.24), (-0.205, 0.17)]

    def rune(q):
        x, y = q[:, 0], q[:, 2]
        e = np.abs(np.hypot(x, y - 0.12) - 0.085) + 9 * (y < 0.10)
        e = np.minimum(e, np.maximum(np.abs(np.abs(x) - 0.085), np.abs(y - 0.03) - 0.075))
        for k in range(3):
            e = np.minimum(e, np.maximum(np.abs(y + 0.16 + 0.06 * k), np.abs(x) - 0.12 + 0.02 * k))
        rim = np.abs(np.maximum(np.abs(x) - 0.165, np.where(y > 0.19, np.hypot(x, y - 0.19) - 0.165, -9)))
        return np.minimum(e, rim + 9 * (y < -0.3)) + 9 * (np.abs(q[:, 1]) < 0.05)
    g = slab(o, 0.17, 0.022, stone("#74746e", carve=rune), corner=0.0)
    for x in (g.lo, g.hi):
        x.q = x.v.copy()
    rough_hi(g, 0.012)
    out.append(g.scale(1.12, 0.95, 1.12).rot("z", 90).rot("y", 90).move(0.98, 0, 0.0).set(name="headstone", dens=1.0, reach=0.05))
    for x in (0.70, 1.02):       # two bands hold it
        out.append(box(0.06, 0.475, 0.2, 0.01, rust(amount=0.4)).move(x, 0, 0).set(name="band", dens=0.8))
    out.append(lathe([(-0.045, 0.086), (-0.045, 0.098), (0.045, 0.1), (0.045, 0.086)], 8, 40, rust(amount=0.4), 0.006).move(0.44).set(name="ring", dens=0.8))
    for z in (0.1, -0.1):
        out.append(lathe([(0, 0.032), (0.012, 0.032), (0.03, 0.018), (0.034, 0)], 6, 20, rust(amount=0.2), 0.0, "z").scale(1, 1, 1 if z > 0 else -1).move(1.02, 0, z).set(name="bolt"))
    s = np.cross(BEAM, V(0, 0, 1.0))
    out = [p.rot("x", -14).aim(BEAM, (0, 0, 1), GRIP).on("maul") for p in out]
    return out


def rough_hi(p, much, scale=0.09, seed=91):
    """Knocks the fine version about, denser than it was cut."""
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(x) for x in p.hi.v]
    for f in p.hi.f:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(6):
        e = [e for e in bm.edges if e.calc_length() > 0.022]
        if not e:
            break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update()
    bm.verts.index_update()
    v = np.array([x.co[:] for x in bm.verts])
    n = np.array([x.normal[:] for x in bm.verts])
    chip = step(0.62, 0.7, noise(v, scale, 2, seed))
    v2 = v + n * (much * (noise(v, scale * 0.6, 3, seed + 1) - 0.6) - much * 1.4 * chip)[:, None]
    p.hi = Geo(v2, [tuple(x.index for x in f.verts) for f in bm.faces], v.copy())
    bm.free()
    return p


def brute(textures=True):
    m = Model("brute", "blight")
    b = m.bone
    b("hips", (-0.08, 0, 0.8))
    b("chest", (-0.06, 0, 1.08), "hips")
    b("head", HEAD, "chest")
    b("jaw", JAW, "head")
    for s, (sh, el, wr) in (("L", (SHL, ELL, WRL)), ("R", (SHR, ELR, WRR))):
        m.bones[f"arm.{s}"] = (tuple(sh), "chest")
        m.bones[f"fore.{s}"] = (tuple(el), f"arm.{s}")
        m.bones[f"hand.{s}"] = (tuple(wr), f"fore.{s}")
    b("chain", ELL * 0.22 + WRL * 0.78 + V(-0.03, 0.03, -0.1), "fore.L")
    b("maul", GRIP, "hand.R")
    b("growth1", (-0.14, 0.2, 1.8), "chest")
    b("growth2", (-0.36, 0.26, 1.62), "chest")
    b("growth3", (-0.42, -0.12, 1.58), "chest")
    b("tip", GRIP + BEAM * 1.0, "maul")
    b("flap", (0.35, 0, 0.77), "hips")
    b("tail", (-0.42, 0, 0.77), "hips")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    c = body()
    m.add(flesh(c), forearm(), back_growth(c), flank(c), head(), claws(c), rags(c), iron(c), maul())
    import brute_moves
    brute_moves.clips(m)
    m.build(textures)
    return m
