"""The Archer: a hooded man in layered plate over a ribbed suit, with a bow of light."""
import math

from model import *
from paint import *
from shapes import *

V = lambda *a: np.array(a, float)

# Joints at rest
HIP, KNEE, ANKLE = V(0, 0.095, 0.455), V(0.03, 0.12, 0.27), V(-0.012, 0.13, 0.085)
SHOULDER, ELBOW, WRIST = V(0, 0.205, 0.795), V(-0.035, 0.295, 0.64), V(0.085, 0.325, 0.505)
FORE = norm(WRIST - ELBOW)
GRIP = norm(np.cross(V(0, 1, 0), FORE)) * (-1, -1, -1)      # what the fist closes round
GRIP = GRIP * np.sign(GRIP[2])


def hand_frame(p):
    """From a hand's own frame (x along the arm, z up the bow's grip) to the resting model."""
    return p.aim(FORE, GRIP, WRIST)


def in_hand(x, y, z):
    x_, z_ = FORE, norm(GRIP - FORE * (GRIP @ FORE))
    return WRIST + x_ * x + np.cross(z_, x_) * y + z_ * z


def buckle(w, h, t=0.012):
    b = box(t, w, h, 0.003, gold(), cut=0)
    b.add(box(t * 1.3, w * 0.5, h * 0.45, 0.002, ink(), cut=0), lo=False)
    return b


def fist(glove="#4a3226", back=STEEL):
    """In the hand's own frame: palm, four closed fingers, a thumb and a plate on the back."""
    glove = leather(glove, rough=0.6)
    p = block([(-0.005, -0.012, -0.03), (-0.005, 0.02, -0.03), (-0.005, -0.012, 0.03), (-0.005, 0.02, 0.03),
               (0.06, 0.0, -0.038), (0.055, 0.03, -0.036), (0.06, 0.0, 0.038), (0.055, 0.03, 0.036)], 0.009, glove)
    for i, z in enumerate((-0.03, -0.0105, 0.009, 0.0285)):
        s = 1 - 0.1 * abs(i - 1.6)
        f = limb([(0.05, 0.022, z), (0.083 * s, 0.008, z), (0.083 * s, -0.026, z), (0.05, -0.044, z), (0.03, -0.034, z)],
                 [0.0115, 0.0125, 0.0118, 0.011, 0.008], (5, 5), (24, 40), glove, bump=lambda u, v: 0.0014 * np.cos(v * TAU * 3))
        p.add(f)
    p.add(limb([(0.01, -0.005, 0.034), (0.03, -0.034, 0.042), (0.055, -0.05, 0.03), (0.062, -0.05, 0.012)], [0.013, 0.0145, 0.0125, 0.009], (5, 4), (24, 32), glove))
    p.add(plate([(-0.034, -0.03), (0.034, -0.03), (0.04, 0.012), (0.02, 0.036), (-0.02, 0.036), (-0.04, 0.012)], 0.012, rx=0.09, ry=0.09, corner=0.008, rim=0.004, lo=0.08, hi=0.006,
                skin=steel(back, trim=0.007, rivets=[(-0.02, 0), (0.02, 0)]), back=False).face((0.12, 1, 0), (1, 0, 0), (0.026, 0.034, 0)))
    return p.set(dens=1.15, name="fist")


def leg():
    out = []
    suit = rubber("#2a2d37", 0.026, 0.007)
    out.append(limb([HIP + (0, 0, 0.03), HIP * 0.5 + KNEE * 0.5 + (0.012, 0.012, 0), KNEE + (0, 0, -0.02)], [0.1, 0.094, 0.07], (8, 4), (64, 64), suit).on("thigh.L").set(dens=0.7))
    # the boot's shaft, with two straps
    shaft = limb([KNEE + (-0.004, 0, -0.005), (0.0, 0.126, 0.19), (-0.012, 0.13, 0.12), ANKLE + (0.0, 0, -0.02)], [(0.058, 0.062), (0.064, 0.07), (0.054, 0.058), (0.054, 0.06)], (9, 4), (72, 64),
                 leather("#6a4128"), bump=lambda u, v: 0.0035 * np.sin(v * 21 + 2.2 * np.sin(TAU * u)) * smooth(v * 2.2 - 0.6)).on("shin.L")
    for z, r in ((0.205, 0.071), (0.122, 0.061)):
        P, O = around(z, r + 0.001, r - 0.003, 14, -0.004 if z > 0.15 else -0.012, 0.127)
        shaft.add(strap(P, O, 0.02, 0.007, leather("#3a2418", stitch=0.01), closed=True, lo=9))
        shaft.add(buckle(0.022, 0.026).move(0.004).rot("z", 78).move(-0.004, 0.127 + r, z), lo=False)
    out.append(shaft)
    out.append(plate([(-0.05, 0.075), (0, 0.105), (0.05, 0.075), (0.05, -0.02), (0.036, -0.09), (-0.036, -0.09), (-0.05, -0.02)], 0.018, rx=0.062, keel=0.28, corner=0.012, lo=0.075, bulge=0.004,
                     skin=steel(STEEL, trim=0.011, line=0.018)).face((1, 0.06, 0.12), (0, 0, 1), (0.09, 0.13, 0.175)).on("shin.L").set(name="greave"))
    knee = plate([(-0.052, 0.0), (-0.03, 0.05), (0, 0.066), (0.03, 0.05), (0.052, 0.0), (0.03, -0.042), (0, -0.058), (-0.03, -0.042)], 0.018, rx=0.062, ry=0.075, keel=0.12, corner=0.01, lo=0.07,
                 bulge=0.008, skin=steel(STEEL_PALE, trim=0.01, line=0.017))
    knee.add(lathe([(0, 0.02), (0.008, 0.02), (0.012, 0.014), (0.012, 0)], 8, 32, gold(), 0.002).rot("y", -90).move(z=0.004), lo=False)
    out.append(knee.face((1, 0.08, 0.22), (0, 0, 1), (0.122, 0.126, 0.288)).on("shin.L").set(name="knee"))
    out.append(plate([(-0.06, 0.07), (0.055, 0.082), (0.06, -0.03), (0.02, -0.078), (-0.045, -0.062)], 0.018, rx=0.085, ry=0.3, corner=0.016, lo=0.075, bulge=0.004,
                     skin=steel(STEEL, trim=0.01, rivets=[(-0.036, 0.046), (0.034, 0.056), (0.012, -0.05)])).face((1, 0.6, 0.08), (0, 0, 1), (0.106, 0.162, 0.395)).on("thigh.L").set(name="cuisse"))
    # foot
    flat = lambda v: np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0.018)])
    foot = limb([(-0.105, 0.13, 0.05), (-0.07, 0.13, 0.062), (0.0, 0.13, 0.072), (0.07, 0.136, 0.056), (0.135, 0.14, 0.04), (0.175, 0.142, 0.032)],
                [(0.025, 0.03), (0.052, 0.055), (0.057, 0.066), (0.064, 0.052), (0.06, 0.038), (0.03, 0.02)], (9, 6), (72, 72), leather("#5b3722"), power=2.5,
                bump=lambda u, v: 0.0025 * np.sin(v * 60) * np.exp(-((v - 0.55) / 0.12) ** 2)).warp(flat)
    sole = [(-0.112, -0.04), (-0.118, 0), (-0.112, 0.04), (0.0, 0.05), (0.08, 0.072), (0.155, 0.062), (0.195, 0.02), (0.195, -0.015), (0.15, -0.055), (0.08, -0.064), (0.0, -0.052)]
    foot.add(slab(sole, 0.026, 0.005, rubber("#1d1b1e", 0.024, 0.006, 0), corner=0.02).rot("x", 90).move(0, 0.13, 0.013))
    cap = lambda k, x, z, w, h, pitch, tone: plate([(-w, -h), (-w * 0.92, h * 0.6), (-w * 0.45, h), (w * 0.45, h), (w * 0.92, h * 0.6), (w, -h), (0, -h * 0.72)], 0.016, rx=0.068, ry=0.1 if k == 0 else 0.22, corner=0.012, rim=0.005, lo=0.06, hi=0.009, back=False,
                                                  skin=steel(tone, trim=0.009, rivets=[(-w * 0.72, -h * 0.35), (w * 0.72, -h * 0.35)])).face((pitch, 0, 1), (1, 0, 0), (x, 0.139, z))
    foot.add(cap(0, 0.130, 0.098, 0.088, 0.062, 0.42, STEEL))
    foot.add(cap(1, 0.058, 0.128, 0.08, 0.036, 0.36, STEEL_DARK))
    out.append(foot.on("foot.L").set(name="boot"))
    return out


def arm():
    out = []
    out.append(limb([SHOULDER + (0, -0.02, 0.01), SHOULDER * 0.5 + ELBOW * 0.5 + (0.008, 0.01, 0.0), ELBOW], [0.08, 0.075, 0.062], (8, 4), (64, 56), rubber("#2a2d37", 0.024, 0.007)).on("arm.L").set(dens=0.7))
    d = norm(ELBOW - SHOULDER)
    out.append(plate([(-0.06, 0.03), (0.06, 0.03), (0.062, -0.03), (0, -0.05), (-0.062, -0.03)], 0.014, rx=0.074, corner=0.012, rim=0.005, lo=0.08,
                     skin=steel(STEEL_DARK, trim=0.009)).face(np.cross(d, V(1, 0, 0)) * -1 + (0.25, 0, 0), -d, SHOULDER * 0.38 + ELBOW * 0.62 + (0.014, 0.054, 0.04)).on("arm.L").set(name="arm band"))
    # forearm: a flared sleeve of plate, open at the elbow
    A, B = ELBOW, WRIST
    fore = limb([A - FORE * 0.012, A + FORE * 0.05, A * 0.4 + B * 0.6, B + FORE * 0.004], [0.06, 0.072, 0.066, 0.05], (9, 4), (72, 48), leather("#6a4128", rough=0.6),
                bump=lambda u, v: 0.0025 * np.sin(v * 26 + 1.5 * np.sin(TAU * u))).on("fore.L")
    for t, r in ((0.36, 0.074), (0.9, 0.056)):
        n = 12
        s = np.cross(GRIP, FORE)
        a = TAU * np.arange(n) / n
        O = np.cos(a)[:, None] * s + np.sin(a)[:, None] * GRIP
        fore.add(strap(A + (B - A) * t + O * r, O, 0.018, 0.007, leather("#3a2418", stitch=0.009), closed=True, lo=8))
    out.append(fore)
    side = np.cross(GRIP, FORE)
    side = side * np.sign(side[1])
    out.append(plate([(-0.062, -0.07), (-0.07, 0.05), (-0.03, 0.085), (0, 0.11), (0.03, 0.085), (0.07, 0.05), (0.062, -0.07), (0, -0.056)], 0.016, rx=0.07, keel=0.1, corner=0.012, lo=0.075, bulge=0.004,
                     skin=steel(STEEL_PALE, trim=0.011, line=0.019, rivets=[(-0.044, -0.045), (0.044, -0.045)], grooves=lambda q: np.minimum(np.abs(q[:, 1] - 0.012 + 0.35 * np.abs(q[:, 0])), np.abs(q[:, 1] + 0.012 + 0.35 * np.abs(q[:, 0]))) + 9 * (np.abs(q[:, 0]) > 0.036)))
               .face(side * 1.0 + GRIP * 0.25, -FORE, A * 0.45 + B * 0.55 + side * 0.076 + GRIP * 0.012).on("fore.L").set(name="vambrace", dens=1.1))
    out.append(plate([(-0.042, 0), (-0.02, 0.045), (0.02, 0.045), (0.042, 0), (0, -0.05)], 0.014, rx=0.05, ry=0.055, corner=0.01, rim=0.005, lo=0.07, bulge=0.006, skin=steel(STEEL, trim=0.009))
               .face((-0.75, 0.6, 0.1), (0.2, 0, 1), ELBOW + (-0.05, 0.034, 0.012)).on("fore.L").set(name="elbow"))
    out.append(hand_frame(fist()).on("hand.L"))
    return out


def pauldron():
    """Three lames, the top one in the owner's colour, on a bone of their own."""
    at = SHOULDER + (0.0, 0.035, 0.0)
    crest = lambda c: np.where((c.rim > 0.021) & (np.abs(c.q[:, 0]) < 0.05), 1.0, 0.0)
    out = []
    for k, (w, h, out_, pos, tone) in enumerate(((0.118, 0.105, (0.05, 0.62, 0.8), (0.0, 0.028, 0.052), None), (0.112, 0.062, (0.05, 0.95, 0.32), (0.0, 0.098, -0.022), STEEL), (0.098, 0.05, (0.05, 1, 0.06), (0.0, 0.108, -0.07), STEEL_DARK))):
        o = [(-w, -h * 0.55), (-w * 0.98, h * 0.35), (-w * 0.55, h * 0.95), (w * 0.55, h * 0.95), (w * 0.98, h * 0.35), (w, -h * 0.55), (w * 0.5, -h * 0.95), (0, -h * 1.1), (-w * 0.5, -h * 0.95)]
        if k == 0:
            skin = steel(STEEL_PALE, trim=0.016, line=0.026, team=crest, wear=0.6, rivets=[(-w * 0.85, -h * 0.35), (w * 0.85, -h * 0.35), (-w * 0.55, h * 0.72), (w * 0.55, h * 0.72)])
        else:
            skin = steel(tone, trim=0.011, rivets=[(-w * 0.8, -h * 0.2), (w * 0.8, -h * 0.2)])
        p = plate(o, 0.022, rx=0.118 - 0.006 * k, ry=0.13 if k == 0 else 0.4, corner=0.02, lo=0.07 if k == 0 else 0.085, bulge=0.006, skin=skin)
        if k == 0:   # an arrowhead of gold on it
            head = plate([(0, 0.062), (0.026, -0.006), (0.009, -0.002), (0.009, -0.05), (-0.009, -0.05), (-0.009, -0.002), (-0.026, -0.006)], 0.01, corner=0.002, rim=0.004, hi=0.005, lo=0.1, skin=gold(), back=False,
                         dz=lambda x, y: -(x * x) / 0.236 - (y * y) / 0.26)
            p.add(head.rot("z", 180).move(0, -0.005, 0.0125), lo=False)
        out.append(p.face(out_, (0, -0.3, 1), at + pos).on("pad.L").set(name=f"pauldron {k}", dens=1.25 if k == 0 else 1.0))
    return out[::-1]


HOOD = np.array([  # from the face back; each: bottom, side, brow, top (left half)
    [(0.135, 0.055, 0.825), (0.125, 0.128, 0.97), (0.165, 0.098, 1.115), (0.225, 0, 1.185)],
    [(0.085, 0.10, 0.825), (0.06, 0.16, 0.975), (0.09, 0.128, 1.15), (0.125, 0, 1.235)],
    [(-0.03, 0.135, 0.825), (-0.045, 0.165, 0.97), (-0.03, 0.13, 1.155), (-0.03, 0, 1.24)],
    [(-0.11, 0.105, 0.83), (-0.14, 0.125, 0.965), (-0.16, 0.098, 1.105), (-0.17, 0, 1.175)],
    [(-0.15, 0.055, 0.835), (-0.2, 0.07, 0.94), (-0.275, 0.05, 1.03), (-0.3, 0, 1.075)],
    [(-0.165, 0.012, 0.845), (-0.225, 0.016, 0.915), (-0.345, 0.012, 0.955), (-0.40, 0, 0.965)]])


def hood_at(u, v, off=0.0):
    rows = np.concatenate([HOOD * (1, -1, 1), HOOD[:, -2::-1]], 1)       # right to left
    n = rows.shape[1]
    cols = np.stack([spline(rows[:, k], v) for k in range(n)], -2)      # (..., n, 3)
    t = np.clip(u, 0, 1) * (n - 1)
    i = np.minimum(t.astype(int), n - 2)
    f = (t - i)[..., None]
    g = lambda k: np.take_along_axis(cols, np.clip(k, 0, n - 1)[..., None, None].repeat(3, -1), -2)[..., 0, :]
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    a = np.where((i == 0)[..., None], 2 * b - c, a)
    d = np.where((i + 2 > n - 1)[..., None], 2 * c - b, d)
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def head():
    out = []
    stripe = lambda c: ((np.abs(c.q[:, 0]) < 0.05) & (c.q[:, 2] > -0.5)).astype(np.float32)

    def bands(c, d):
        e = np.abs(np.abs(c.q[:, 0]) - 0.055)
        d = lay(d, gold()(c), ((e < 0.0065) & (c.q[:, 2] > -0.5)).astype(np.float32))
        st = (np.abs(e - 0.0115) < 0.0016) & (np.sin(c.q[:, 1] * math.pi / 0.011) > -0.2) & (c.q[:, 2] > -0.5)
        d["h"] += 0.0015 * st
        d["col"] = mix(d["col"], np.tile(rgb("#cfc3ab"), (c.n, 1)), st * 0.7)
        return d

    def folds(u, v):
        a = np.abs(u - 0.5) * 2                                  # 0 on the ridge, 1 at the neck
        side = smooth((a - 0.12) * 4) * smooth(v * 6) * smooth((1 - v) * 5)
        crease = lambda x: (1 - np.abs(np.sin(x))) ** 2.2        # sharp valleys between round folds
        return -side * (0.016 * crease(3.1 * a + 5.5 * v + 0.4) * smooth(v * 2.4) + 0.011 * crease(7.5 * a - 6 * v + 1.1) * smooth(a * 1.6 - 0.35) + 0.008 * crease(9 * v + 2 * a * a))
    hood = sheet(hood_at, (13, 10), (130, 120), 0.02, cloth("#54525f", team=stripe, more=bands), bump=folds)
    out.append(hood.on("head").set(name="hood", dens=1.35, reach=0.03))
    # a band of plate round the opening
    t = np.linspace(0.98, 0.02, 15)
    P = hood_at(t, np.full(15, 0.03))
    O = norm(P - V(0.0, 0, 1.0) * 1.0) + (0.55, 0, 0)
    out.append(strap(P + norm(O) * 0.003, O, 0.03, 0.013, gold(), lo=14, hi=120).on("head").set(name="brow band", dens=1.3))
    out.append(plate([(-0.055, -0.02), (-0.03, 0.03), (0, 0.055), (0.03, 0.03), (0.055, -0.02), (0.018, -0.03), (0, -0.062), (-0.018, -0.03)], 0.016, rx=0.09, ry=0.12, keel=0.25, corner=0.006, rim=0.005, lo=0.06, hi=0.007,
                     skin=steel(STEEL_PALE, trim=0.008)).face((0.72, 0, 0.62), (-0.6, 0, 1), (0.205, 0, 1.165)).on("head").set(name="brow plate", dens=1.4))
    # the dark, and what is in it
    out.append(limb([(0.03, 0, 0.84), (0.05, 0, 0.92), (0.055, 0, 1.02), (0.045, 0, 1.1), (0.03, 0, 1.15)], [(0.06, 0.06), (0.095, 0.085), (0.112, 0.085), (0.1, 0.08), (0.05, 0.05)], (10, 5), (48, 40), ink("#0b0c12"), up=(1, 0, 0)).on("head").set(name="face", dens=0.6))
    visor = plate([(-0.085, -0.012), (-0.088, 0.05), (-0.045, 0.098), (0.045, 0.098), (0.088, 0.05), (0.085, -0.012), (0.05, 0.008), (0.012, -0.022), (0, -0.05), (-0.012, -0.022), (-0.05, 0.008)], 0.02, rx=0.092, ry=0.13, keel=0.3, corner=0.006, rim=0.006, lo=0.06, hi=0.007,
                  skin=steel(STEEL_DARK, trim=0.007, trim_col="#8a93a0", grooves=lambda q: np.abs(np.abs(q[:, 0]) - 0.022 - 0.3 * np.maximum(q[:, 1], 0))))
    out.append(visor.face((1, 0, 0.18), (0, 0, 1), (0.176, 0, 1.055)).on("head").set(name="visor", dens=1.4))
    eye = block([(0.0, 0.012, 0.0), (0.0, 0.072, 0.03), (0.0, 0.066, 0.048), (0.0, 0.016, 0.018), (-0.03, 0.04, 0.02)], 0.0, light(heat=1.0, by=lambda c: smooth((0.06 - c.q[:, 1]) / 0.04)), cut=0).move(0.176, 0, 0.998)
    out += both(eye.warp(lambda v: v - np.column_stack([np.abs(v[:, 1]) * 0.35, 0 * v[:, 0], 0 * v[:, 0]])).on("head").set(name="eye", dens=2.0))
    jaw = plate([(-0.082, 0.03), (-0.05, 0.05), (-0.018, 0.034), (0, 0.07), (0.018, 0.034), (0.05, 0.05), (0.082, 0.03), (0.07, -0.05), (0.03, -0.082), (-0.03, -0.082), (-0.07, -0.05)], 0.018, rx=0.09, ry=0.16, keel=0.42, corner=0.006, rim=0.005, lo=0.06, hi=0.007,
                skin=steel(STEEL, trim=0.006, trim_col="#9aa3ae", grooves=lambda q: np.where((np.abs(q[:, 0]) > 0.022) & (np.abs(q[:, 0]) < 0.056) & (q[:, 1] < 0.02) & (q[:, 1] > -0.05), np.abs((q[:, 1] / 0.018) % 1 - 0.5) * 0.018, 9)))
    out.append(jaw.face((1, 0, -0.08), (0, 0, 1), (0.158, 0, 0.93)).on("head").set(name="jaw", dens=1.5))
    out += both(limb([(0.125, 0.06, 0.888), (0.15, 0.085, 0.855), (0.135, 0.105, 0.82), (0.09, 0.12, 0.80)], [0.016, 0.017, 0.017, 0.018], (6, 5), (32, 72), rubber("#30333d", 0.011, 0.004)).on("chest").set(name="hose", dens=0.9))
    return out


def body():
    out = []
    suit = rubber("#2a2d37", 0.03, 0.008)
    out.append(limb([(0, 0, 0.40), (0, 0, 0.47), (0, 0, 0.55), (0.01, 0, 0.66), (0.0, 0, 0.77), (0, 0, 0.85)], [(0.12, 0.085), (0.155, 0.12), (0.135, 0.108), (0.165, 0.128), (0.17, 0.12), (0.09, 0.08)], (12, 6), (80, 80), suit, up=(1, 0, 0),
                    power=2.3).on(lambda v: {"hips": 1 - smooth((v[:, 2] - 0.48) / 0.1), "chest": smooth((v[:, 2] - 0.48) / 0.1)}).set(name="torso", dens=0.6))
    chest = plate([(-0.175, 0.075), (-0.13, 0.125), (-0.06, 0.135), (0, 0.115), (0.06, 0.135), (0.13, 0.125), (0.175, 0.075), (0.17, -0.02), (0.115, -0.09), (0, -0.125), (-0.115, -0.09), (-0.17, -0.02)], 0.026, rx=0.165, ry=0.34, keel=0.16, corner=0.02, lo=0.08, bulge=0.01,
                  skin=steel(STEEL_PALE, trim=0.014, line=0.024, wear=0.6, bolts=0.05, rivets=[(-0.145, 0.06), (0.145, 0.06), (-0.14, -0.015), (0.14, -0.015)],
                             grooves=lambda q: np.abs(q[:, 1] - 0.028 + 0.42 * np.abs(q[:, 0])) + 9 * (np.abs(q[:, 0]) > 0.135) + 9 * (np.abs(q[:, 0]) < 0.04)))
    out.append(chest.face((1, 0, 0.12), (0, 0, 1), (0.17, 0, 0.695)).on("chest").set(name="breastplate", dens=1.15, shade=1.35))
    for k, (z, x) in enumerate(((0.585, 0.136), (0.545, 0.128))):
        out.append(plate([(-0.115, 0.034), (0, 0.022), (0.115, 0.034), (0.108, -0.016), (0, -0.036), (-0.108, -0.016)], 0.016, rx=0.128, keel=0.1, corner=0.01, rim=0.005, lo=0.08,
                         skin=steel(STEEL, trim=0.008, rivets=[(-0.09, 0.008), (0.09, 0.008)])).face((1, 0, -0.1), (0, 0, 1), (x + 0.012, 0, z)).on("chest" if k == 0 else "hips").set(name=f"belly {k}"))
    out.append(plate([(-0.15, 0.1), (0, 0.13), (0.15, 0.1), (0.13, -0.06), (0, -0.12), (-0.13, -0.06)], 0.02, rx=0.165, ry=0.4, corner=0.02, lo=0.1, skin=steel(STEEL, trim=0.012)).face((-1, 0, 0.1), (0, 0, 1), (-0.142, 0, 0.7)).on("chest").set(name="back plate", dens=0.7))
    out.append(mantle())
    # belt and what hangs from it
    P, O = around(0.495, 0.142, 0.172, 18, 0.0, 0.0, tilt=lambda a: -0.012 * math.cos(a), power=2.3)
    belt = strap(P, O, 0.046, 0.014, leather("#5a3520", stitch=0.023), closed=True, lo=16, hi=140)
    for a in (28, -28, 62, -62, 115, -115):
        r = math.radians(a)
        belt.add(rivet((0.156 * math.cos(r), 0.186 * math.sin(r), 0.495 - 0.012 * math.cos(r)), (math.cos(r), math.sin(r), 0), 0.009, 0.007, gold()), lo=False)
    out.append(belt.on("hips").set(name="belt"))
    b = plate([(-0.042, 0.0), (-0.026, 0.036), (0.026, 0.036), (0.042, 0.0), (0.026, -0.036), (-0.026, -0.036)], 0.016, rx=0.14, corner=0.006, rim=0.005, hi=0.006, lo=0.07, back=False, skin=steel(STEEL_DARK, trim=0.01))
    b.add(lathe([(0, 0.015), (0.008, 0.013), (0.011, 0)], 6, 24, gold(), 0.0).rot("y", -90), lo=False)
    out.append(b.face((1, 0, 0), (0, 0, 1), (0.17, 0, 0.483)).on("hips").set(name="buckle", dens=1.3))
    pouch = box(0.05, 0.075, 0.075, 0.012, leather("#6d4529"), top=(1.0, 1.05))
    pouch.add(plate([(-0.042, 0.02), (0.042, 0.02), (0.042, -0.02), (0.0, -0.034), (-0.042, -0.02)], 0.01, corner=0.008, rim=0.004, hi=0.007, lo=0.09, back=False, skin=leather("#54331f", stitch=None)).face((1, 0, 0), (0, 0, 1), (0.031, 0, 0.018)))
    pouch.add(plate([(-0.043, 0.024), (0.043, 0.024), (0.043, -0.024), (-0.043, -0.024)], 0.008, corner=0.006, rim=0.004, hi=0.008, lo=0.09, back=False, skin=leather("#54331f")).face((0, 0, 1), (1, 0, 0), (0.006, 0, 0.041)))
    pouch.add(rivet((0.034, 0, 0.0), (1, 0, 0), 0.008, 0.006, gold()), lo=False)
    pouch.set(name="pouch", dens=1.0)
    for i, (a, bone) in enumerate(((47, "pouch.L"), (-47, "pouch.R"), (-112, "pouch.R"))):
        r = math.radians(a)
        if i == 0:
            first = pouch.copy()      # placed copies start from the unplaced one
        q = first.copy().set(twin=pouch) if i else pouch
        q.rot("z", a).move(0.172 * math.cos(r), 0.2 * math.sin(r), 0.455).on(bone)
        out.append(q)
    tab = lambda u, v: np.stack([0.172 - 0.012 * v + 0.05 * v * v + 0.01 * np.cos((u - 0.5) * 14) * v, (0.5 - u) * (0.17 + 0.04 * v), 0.475 - 0.24 * v - 0.035 * np.maximum(0, 1 - np.abs(u - 0.5) * 3.2) * smooth(v * 3 - 2)], -1)

    def border(c, d):
        w = 0.075 + 0.015 * c.q[:, 1] / 0.25
        e = np.minimum(w - np.abs(c.q[:, 0]), 0.262 - c.q[:, 1])
        d = lay(d, gold()(c), ((np.abs(e - 0.0135) < 0.0032) & (c.q[:, 2] > -0.5)).astype(np.float32))
        d["team"] *= c.q[:, 2] > -0.5
        return d
    out.append(sheet(tab, (6, 5), (60, 60), 0.012, cloth("#6b6872", team=1.0, more=border)).on(lambda v: {"tab": smooth((0.475 - v[:, 2]) / 0.06), "hips": 1 - smooth((0.475 - v[:, 2]) / 0.06)}).set(name="tabard", dens=1.0))
    side = []
    for k, (y, z, h, tone) in enumerate(((0.2, 0.435, 0.068, STEEL), (0.225, 0.362, 0.062, STEEL_DARK))):
        side.append(plate([(-0.082, h), (0.082, h), (0.088, -h * 0.4), (0.04, -h), (-0.05, -h), (-0.088, -h * 0.4)], 0.016, rx=0.13, corner=0.014, lo=0.08, bulge=0.004, skin=steel(tone, trim=0.01, rivets=[(-0.062, h * 0.55), (0.062, h * 0.55)]))
                    .face((0.12, 1, 0.24), (0, 0, 1), (-0.005, y, z)).on("tass.L").set(name=f"tasset {k}"))
    out += both(*side[::-1])
    return out


def mantle():
    """All in the owner's colour: cloth that lies on the shoulders, falls in pleats and ends in a point before and behind."""
    from soft import Soft
    form = Soft(0.05).bell([(0.92, 0.098), (0.875, 0.115), (0.845, 0.16), (0.81, 0.21), (0.77, 0.246), (0.70, 0.272), (0.60, 0.29)], "chest", (-0.003, 0), 1.06)
    form.both(lambda s, q: s.egg((0.0, 0.165 * q, 0.775), (0.11, 0.095, 0.05), "chest"))

    def hem(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        return 0.735 - 0.052 * np.abs(np.cos(a)) ** 5 - 0.014 * np.sin(a * 9 + 0.8)

    def pleats(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        low = smooth((0.865 - p[:, 2]) / 0.13)
        way = a * 5.5 + 0.5 * np.sin(a * 2 + 1) + 1.6 * (noise(p, 0.16, 2, 301) - 0.5)
        low = low * (1 - 0.8 * smooth((np.abs(p[:, 1]) - 0.13) / 0.1))      # flat under the shoulder plates
        return low * (0.017 * (1 - 2 * np.abs(np.sin(way)) ** 0.7) + 0.006 * np.sin(way * 2.7 + 1)) + 0.007 * smooth(1 - np.abs(p[:, 2] - 0.862) / 0.02)
    region = lambda p: np.maximum(hem(p) - p[:, 2], p[:, 2] - 0.885)

    def skin(c):
        d = cloth(team=1.0, worn=0.8)(c)
        e = c.q[:, 2] - hem(c.q)
        return lay(d, gold()(c), (np.abs(e - 0.03) < 0.0062).astype(np.float32))

    def bones(v):
        side = smooth((np.abs(v[:, 1]) - 0.16) / 0.12) * 0.55
        return {"chest": 1 - side, "pad.L": np.where(v[:, 1] > 0, side, 0), "pad.R": np.where(v[:, 1] < 0, side, 0)}
    return form.drape(skin, 0.016, region, 900, 0.0055, pleats, bone=bones).set(name="mantle", dens=1.2)


def back():
    out = []

    def cape(u, v):
        s = (u - 0.5) * 2
        w = 0.17 + 0.12 * v ** 0.8
        fold = np.cos(s * 9.5 + 0.6) * (0.008 + 0.03 * v)
        rag = 0.03 * np.sin(s * 11) * np.sin(s * 5 + 1) * smooth(v * 6 - 5)
        return np.stack([-0.165 - 0.05 * v - 0.12 * v * v + 0.07 * s * s * (1 - 0.3 * v) + fold, s * w, 0.835 + 0.02 * (1 - s * s) * (1 - v) - 0.63 * v + rag], -1)

    def border(c, d):
        w = 0.185 + 0.12 * np.clip(c.q[:, 1] / 0.64, 0, 1) ** 0.8
        face = c.q[:, 2] > -0.5
        e = np.minimum(w - np.abs(c.q[:, 0]), 0.70 - c.q[:, 1])
        k = (e < 0.05) & face
        d["team"] = np.where(k, 1.0, 0.0).astype(np.float32)
        d["col"] = np.where(k[:, None], np.array((0.62, 0.6, 0.62), np.float32) * (0.8 + 0.4 * c.noise(0.1, 3, 8))[:, None], d["col"])
        return lay(d, gold()(c), ((np.abs(e - 0.053) < 0.004) & face).astype(np.float32))
    z0 = 0.79

    def bones(v):
        t = np.clip((z0 - v[:, 2]) / 0.6, 0, 1) * 3
        a, b, c = np.clip(1 - np.abs(t - 0.5), 0, 1), np.clip(1 - np.abs(t - 1.5), 0, 1), np.clip(t - 1.5, 0, 1)
        a = np.where(t < 0.5, 1.0, a)
        n = a + b + c
        return {"cape1": a / n, "cape2": b / n, "cape3": c / n}
    out.append(sheet(cape, (13, 9), (130, 110), 0.012, cloth("#45434f", more=border)).scale(1, -1, 1).on(bones).set(name="cape", dens=0.7))
    # quiver: slung over the right shoulder
    q = lathe([(-0.2, 0.0), (-0.2, 0.04), (-0.18, 0.052), (0.15, 0.07), (0.15, 0.078), (0.185, 0.08), (0.185, 0.062), (0.12, 0.055), (0.12, 0.0)], 9, 64, leather("#5a3520"), 0.006, "z")
    for z, r in ((-0.15, 0.057), (0.0, 0.065), (0.155, 0.081)):
        q.add(lathe([(-0.014, r - 0.004), (-0.014, r + 0.004), (0.014, r + 0.005), (0.014, r - 0.004)], 9, 64, steel(STEEL_PALE) if z < 0.1 else gold(), 0.003, "z").move(0, 0, z), lo=False)
    arrows = None
    for i, (a, b, h) in enumerate(((0.03, 0.022, 0.0), (-0.03, 0.02, 0.025), (0.0, -0.034, -0.01), (0.002, 0.004, 0.045))):
        s = lathe([(0.1, 0.007), (0.27, 0.007), (0.275, 0.0)], 5, 16, light("#8fe9ff", "#1fb0e4", 0.8), 0.0, "z", cut=0)
        for k in range(3):
            f = poly([(0.004, -0.002, 0.17), (0.034, -0.002, 0.185), (0.034, -0.002, 0.24), (0.004, -0.002, 0.265), (0.004, 0.002, 0.17), (0.034, 0.002, 0.185), (0.034, 0.002, 0.24), (0.004, 0.002, 0.265)],
                     [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 0.0, light(by=lambda c: smooth((c.q[:, 0] - 0.002) / 0.03) * 0.55, core="#8fe9ff", rim="#0a8fd0", heat=0.8), cut=0)
            s.add(f.rot("z", 120 * k + 40 * i))
        s.set(name="arrow in quiver", dens=0.8)
        if i == 0:
            arrows = s
            keep = s.copy()
        else:
            s = keep.copy().set(twin=arrows)
        out.append(s.move(a, b, h))
    q = [q.set(name="quiver", dens=0.9)] + out[-4:]
    del out[-4:]
    out += [p.rot("x", 24).rot("y", -14).move(-0.245, -0.06, 0.74).on("quiver") for p in q]
    path = [(-0.17, -0.09, 0.835), (-0.05, -0.135, 0.862), (0.08, -0.115, 0.85), (0.185, -0.06, 0.77), (0.202, 0.035, 0.66), (0.165, 0.115, 0.575), (0.07, 0.165, 0.525)]
    outw = [(-0.6, -0.2, 1), (-0.1, -0.3, 1), (0.5, -0.3, 0.9), (1, -0.25, 0.3), (1, 0.2, 0), (0.9, 0.5, -0.1), (0.4, 1, -0.1)]
    s = strap(path, outw, 0.034, 0.011, leather("#4a2c1b", stitch=0.017), lo=9, hi=100)
    out.append(s.on("chest").set(name="sling"))
    return out


def bow():
    """In the hand's frame: the grip at (0.048, -0.02, 0), its limbs up and down, bent back toward the archer."""
    gx, gy = 0.05, -0.016
    out = []
    riser = limb([(gx + 0.01, gy, -0.15), (gx - 0.004, gy, -0.07), (gx - 0.002, gy, 0.0), (gx - 0.004, gy, 0.07), (gx + 0.01, gy, 0.15)], [(0.012, 0.02), (0.016, 0.03), (0.013, 0.017), (0.016, 0.03), (0.012, 0.02)], (6, 6), (48, 80),
                 steel(STEEL_DARK, more=lambda c, d: lay(d, leather("#5a3520")(c), (np.abs(c.q[:, 0] - 0.152) < 0.05).astype(np.float32))), up=(0, 1, 0), power=3)
    out.append(riser.set(name="riser", dens=1.1))
    for s in (1, -1):
        guard = block([(gx - 0.02, gy - 0.02, 0.075 * s), (gx - 0.02, gy + 0.02, 0.075 * s), (gx + 0.03, gy - 0.02, 0.08 * s), (gx + 0.03, gy + 0.02, 0.08 * s), (gx + 0.075, gy, 0.12 * s), (gx + 0.05, gy - 0.016, 0.2 * s), (gx + 0.05, gy + 0.016, 0.2 * s),
                       (gx - 0.01, gy - 0.018, 0.15 * s), (gx - 0.01, gy + 0.018, 0.15 * s)], 0.006, steel(STEEL_PALE))
        guard.add(lathe([(-0.008, 0.03), (0.008, 0.03)], 8, 32, gold(), 0.003, "z").scale(1.05, 0.95, 1).move(gx + 0.006, gy, 0.088 * s), lo=True)
        spine = limb([(gx + 0.036, gy, 0.15 * s), (gx + 0.06, gy, 0.27 * s), (gx + 0.03, gy, 0.42 * s), (gx - 0.06, gy, 0.54 * s), (gx - 0.13, gy, 0.6 * s)], [(0.017, 0.015), (0.015, 0.013), (0.013, 0.011), (0.01, 0.009), (0.003, 0.003)], (6, 7), (40, 80), steel(STEEL_DARK, wear=0.8), up=(0, 1, 0), power=2.6)
        for t, r in ((0.27, 0.02), (0.42, 0.017)):
            spine.add(lathe([(-0.01, r), (0.01, r)], 7, 32, gold(), 0.003, "z").rot("y", (18 if t < 0.3 else -28) * s * (1 if t < 0.3 else 1)).move(gx + (0.06 if t < 0.3 else 0.03), gy, t * s), lo=True)
        blade = limb([(gx + 0.064, gy, 0.14 * s), (gx + 0.108, gy, 0.26 * s), (gx + 0.09, gy, 0.41 * s), (gx + 0.0, gy, 0.55 * s), (gx - 0.14, gy, 0.67 * s)], [(0.012, 0.005), (0.052, 0.012), (0.056, 0.012), (0.042, 0.010), (0.0015, 0.002)], (4, 12), (48, 90),
                     light("#b4f4ff", "#0795dc", 1.0, by=lambda c: smooth((np.abs(np.sin(TAU * c.q[:, 2])) - 0.72) * 3.6)), up=(0, 1, 0))
        out += [guard.set(name="guard"), spine.set(name="spine"), blade.set(name="blade", dens=1.0)]
    # the string, a thread of light
    st = limb([(gx - 0.13, gy, 0.6), (gx - 0.13, gy, 0.0), (gx - 0.13, gy, -0.6)], [0.0035, 0.0035, 0.0035], (3, 3), (8, 8), light("#d8fbff", "#7fe6ff", 0.8))
    out.append(st.set(name="string", dens=0.4))
    out = [hand_frame(p) for p in out]
    for p, b in zip(out, ["bow", "bow", "limbT", "limbT", "bow", "limbB", "limbB", "string"]):
        p.bone = b
    top, mid, bot = in_hand(gx - 0.13, gy, 0.6), in_hand(gx - 0.13, gy, 0), in_hand(gx - 0.13, gy, -0.6)
    half = np.linalg.norm(top - mid)

    def strung(v):
        t = np.clip(((v - mid) @ norm(top - mid)) / half, -1, 1)
        return {"string": 1 - np.abs(t), "limbT": np.maximum(t, 0), "limbB": np.maximum(-t, 0)}
    out[-1].bone = strung
    return out


def shot_arrow():
    """The one he shoots, along x at the string hand; it is shrunk away unless wanted."""
    s = lathe([(0.0, 0.007), (0.5, 0.007), (0.5, 0.026), (0.62, 0.0)], 5, 20, light("#ffffff", "#2fc3ee", by=lambda c: smooth(1.2 - c.q[:, 2] / 0.02)), 0.0, cut=0)
    return s.set(name="arrow", dens=0.7)


# What StarCraft-like proportions ask for: the plates, hands and boots of a bigger man, a smaller hood.
GROW = {"greave": 1.42, "knee": 1.5, "cuisse": 1.3, "vambrace": 1.45, "elbow": 1.3, "breastplate": 1.2, "belly 0": 1.08, "belly 1": 1.08, "arm band": 1.2, "buckle": 1.2, "pouch": 1.12,
        "tasset 0": 1.12, "tasset 1": 1.12, "cowl": 1.22}


def grow(p):
    k = GROW.get(p.name)
    if k:
        c = p.lo.v.mean(0)
        p.move(*-c).scale(k).move(*c)
    if p.name == "boot":
        c = p.lo.v.mean(0) * (1, 1, 0)
        p.move(*-c).scale(0.94, 1.1, 1.12).move(*c)
    if p.name == "fist":
        c = in_hand(0.05, -0.016, 0) * (1, np.sign(p.lo.v[:, 1].mean()), 1)
        p.move(*-c).scale(1.2).move(*c)
    if p.bone == "head":   # (before the legs are drawn out)
        p.move(0, 0, -0.85).scale(0.92, 0.9, 0.92).move(0.0, 0, 0.85)
    return p.warp(tall)


def tall(v):
    """Longer legs: what is under the hips is drawn out, what is above moves up."""
    v = np.array(v, float)
    v[..., 2] += 0.13 * np.minimum(v[..., 2], 0.46)
    return v


def archer(textures=True, build=True):
    m = Model("archer", "humans")
    m.zoom = 1.13
    m.bone("hips", (0, 0, 0.47))
    m.bone("chest", (0, 0, 0.55), "hips")
    m.bone("head", (0, 0, 0.86), "chest")
    m.bone("cape1", (-0.14, 0, 0.82), "chest")
    m.bone("cape2", (-0.19, 0, 0.59), "cape1")
    m.bone("cape3", (-0.25, 0, 0.4), "cape2")
    m.bone("quiver", (-0.19, -0.05, 0.86), "chest")
    m.bone("tab", (0.165, 0, 0.47), "hips")
    m.bone("tass.L", (0, 0.18, 0.5), "hips")
    m.bone("pouch.L", (0.11, 0.15, 0.5), "hips")
    m.bone("thigh.L", HIP, "hips")
    m.bone("shin.L", KNEE, "thigh.L")
    m.bone("foot.L", ANKLE, "shin.L")
    m.bone("arm.L", SHOULDER, "chest")
    m.bone("fore.L", ELBOW, "arm.L")
    m.bone("hand.L", WRIST, "fore.L")
    m.bone("pad.L", SHOULDER, "chest")
    grip = in_hand(0.05, -0.016, 0)
    m.bone("bow", grip, "hand.L")
    m.bone("limbT", in_hand(0.05, -0.016, 0.12), "bow")
    m.bone("limbB", in_hand(0.05, -0.016, -0.12), "bow")
    m.bone("string", in_hand(-0.08, -0.016, 0), "bow")
    m.bone("arrow", in_hand(-0.08, -0.016, 0), "string")
    m.bone("tip", (0.75, 0.0, 0.8), "chest")

    pads = pauldron()
    right = [p.mirror() for p in pads]
    for p, q in zip(pads, right):      # the bow arm's is the bigger one
        p.move(*-SHOULDER).scale(1.5).move(*(SHOULDER + (0, 0.0, 0.0)))
        q.move(*(-SHOULDER * (1, -1, 1))).scale(1.25).move(*(SHOULDER * (1, -1, 1)))
    m.add(both(*leg()), body(), both(*arm()), pads, right, head(), back(), bow())
    m.add(shot_arrow().aim(FORE, GRIP, in_hand(-0.08, -0.016, 0)).on("arrow"))
    for p in m.parts:
        grow(p)
    m.bones = {k: (tuple(tall(V(*at))), up) for k, (at, up) in m.bones.items()}
    import archer_moves
    archer_moves.clips(m)
    if build:
        m.build(textures)
    return m
