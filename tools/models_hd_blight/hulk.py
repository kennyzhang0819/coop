"""The Dread Hulk, a boss as tall as a house: a hill that walks. A graveyard has grown together on his back round one great
spire, his chest stands open like a church door with the light inside, and he drags the bell that tolled for all of it."""
import math

import numpy as np

from blight_sculpt import *
from blight_skins import *
from model import *
from paint import lay, mix, rgb, step
from shapes import *

V = lambda *a: np.array(a, float)
HIP, KNEE, ANKLE = V(-0.35, 0.46, 1.16), V(-0.04, 0.60, 0.68), V(-0.30, 0.62, 0.24)
SHL, ELL, WRL = V(0.02, 1.08, 2.28), V(-0.12, 1.50, 1.56), V(0.50, 1.46, 1.05)
SHR, ELR, WRR = V(0.0, -1.10, 2.32), V(-0.22, -1.46, 1.50), V(0.38, -1.36, 0.98)
HEAD, JAW = V(0.62, 0.0, 2.18), V(0.80, 0.0, 2.02)
GRIP = V(0.60, -1.33, 0.80)                       # where the chain runs through his fist
BELL = V(1.34, -1.16, 0.0)                         # the middle of the bell's mouth, on the ground
CORD = timber("#3b2a1f")

# What steers a giant: one arch over his head with the light before his eyes, and two that hold him by the shoulders.
ARCH = [(-0.30, 0.02, 2.80), (-0.42, 0.02, 3.18), (-0.10, 0.02, 3.62), (0.46, 0.01, 3.74), (0.98, 0.0, 3.52), (1.28, 0.0, 3.16)]
LAMP = V(1.40, 0.0, 2.74)
REINS = {"L": [(-0.45, 0.30, 2.80), (-0.50, 0.72, 3.18), (-0.30, 1.12, 3.20), (-0.10, 1.28, 2.84), (-0.02, 1.26, 2.48)],
         "R": [(-0.45, -0.30, 2.80), (-0.52, -0.76, 3.24), (-0.32, -1.16, 3.26), (-0.12, -1.34, 2.90), (-0.04, -1.32, 2.50)]}

DOOR = V(0.52, 0.0, 1.55)                          # the hole in his chest
BURST = [(-0.18, 0.12, 3.02), (-0.62, 0.14, 2.86), (-0.95, 0.06, 2.42), (-1.0, 0.0, 1.95)]
SICK = [((-0.2, 0.1, 3.0), 0.55), ((-0.65, 0.1, 2.8), 0.65), ((-0.95, 0.05, 2.4), 0.6), ((-1.0, 0.0, 1.95), 0.45), ((0.45, 0.0, 1.55), 0.42), ((0.1, -0.95, 2.6), 0.3)]
WOUNDS = [((0.62, 0.0, 2.2), 0.13)] + [(tuple(e + norm(w - e) * 0.21), 0.11) for e, w in ((ELL, WRL), (ELR, WRR))] + [((0.12, 0.62, 0.95), 0.11), ((0.4, 0.5, 1.95), 0.08)]
SEAMS = [[(0.38, 0.55, 2.35), (0.58, 0.42, 2.1), (0.62, 0.36, 1.85)], [(-0.2, 0.62, 1.05), (0.1, 0.55, 1.22), (0.32, 0.38, 1.18)], [(-0.75, 0.62, 2.55), (-0.9, 0.55, 2.2), (-0.8, 0.52, 1.85)],
         [(0.25, 1.28, 2.35), (0.1, 1.45, 2.15), (-0.12, 1.50, 2.02), (-0.32, 1.38, 2.05)]]


def body():
    c = Clay()
    c.ball((-0.36, 0, 1.18), (0.46, 0.62, 0.34), "hips", 0.16)
    c.ball((-0.22, 0, 1.45), (0.44, 0.54, 0.36), "hips", 0.16)
    c.ball((-0.08, 0, 1.98), (0.64, 0.86, 0.56), "chest", 0.2)
    c.ball((-0.40, 0.04, 2.38), (0.66, 0.84, 0.62), "chest", 0.22)                       # the hill
    c.both("ball", (0.30, 0.42, 2.10), (0.32, 0.42, 0.28), "chest", 0.1)
    c.both("tube", [(0.28, 0.14, 2.42), (-0.02, 0.62, 2.62), (0.0, 1.05, 2.45)], [0.24, 0.31, 0.28], "chest", 0.12)
    c.both("tube", [(-0.72, 0.36, 2.35), (-0.72, 0.68, 1.98), (-0.45, 0.62, 1.55)], [0.17, 0.25, 0.14], "chest", 0.09)
    for k, z in enumerate((1.86, 1.68, 1.50, 1.33)):                                     # ribs like the staves of a barrel, ending at the door
        w = 0.76 - 0.07 * k
        c.both("tube", [(-0.45, w - 0.08, z + 0.22), (0.02, w + 0.055, z + 0.10), (0.38, w - 0.24, z + 0.0), (0.56 - 0.05 * k, 0.24, z - 0.05)], [0.05, 0.068, 0.068, 0.055], "chest", 0.045, fine=12)
    for z, x in ((1.0, -0.74), (1.16, -0.78), (1.32, -0.70), (1.48, -0.72), (1.66, -0.84)):
        c.ball((x, 0, z), (0.11, 0.09, 0.07), "hips" if z < 1.5 else "chest", 0.06)
    c.tube([(0.02, 0.0, 2.42), (0.34, 0.0, 2.32), (0.62, 0.0, 2.2)], [0.42, 0.33, 0.24], "chest", 0.12)
    for s, q, sh, el, wr, f in (("L", 1, SHL, ELL, WRL, 1.0), ("R", -1, SHR, ELR, WRR, 1.14)):
        c.ball(sh + (0, q * 0.03, 0.06), (0.36 * f, 0.33 * f, 0.38 * f), f"arm.{s}", 0.1)
        c.tube([sh, (sh + el) / 2 + (0.08, q * 0.04, 0), el], [0.29 * f, 0.27 * f, 0.19 * f], f"arm.{s}", 0.07)
        c.tube([sh + (0.14, q * 0.18, 0.0), sh * 0.45 + el * 0.55 + (0.15, q * 0.12, 0), el + (0.09, q * 0.06, 0.13)], [0.13 * f, 0.155 * f, 0.07], f"arm.{s}", 0.03)
        c.tube([sh * 0.8 + el * 0.2 + (-0.17, 0, 0), sh * 0.4 + el * 0.6 + (-0.17, q * 0.04, 0), el + (-0.05, 0, 0.07)], [0.12, 0.17 * f, 0.10], f"arm.{s}", 0.04)
        c.ball(el, 0.21 * f, f"arm.{s}", 0.05)
    c.both("tube", [HIP + (0, -0.03, 0.06), (-0.14, 0.55, 0.92), KNEE], [0.37, 0.33, 0.215], "thigh.L", 0.1)
    c.both("tube", [HIP + (0.22, 0.06, 0.0), (0.09, 0.62, 0.92), KNEE + (0.09, 0, 0.11)], [0.13, 0.155, 0.08], "thigh.L", 0.04)
    c.both("ball", KNEE + (0.05, 0, 0), 0.20, "shin.L", 0.06)
    c.both("tube", [KNEE, (-0.22, 0.62, 0.46), ANKLE], [0.195, 0.235, 0.165], "shin.L", 0.07)
    c.both("tube", [ANKLE, (-0.05, 0.64, 0.15), (0.10, 0.65, 0.11)], [0.19, 0.185, 0.14], "foot.L", 0.07, flat=((0, 0, 1), 0.8))
    for y, x in ((0.47, 0.20), (0.64, 0.27), (0.81, 0.19)):
        c.both("tube", [(-0.02, 0.64 + (y - 0.64) * 0.7, 0.12), (x, y, 0.09)], [0.11, 0.085], "foot.L", 0.03)
    c.field(lambda P: P[:, 2] - 0.005, (-0.8, -1.1, -0.2), (0.6, 1.1, 0.005), None, 0.015, True)
    # the door: broken open from within; and the hole on the hill
    c.tube([DOOR + (0.05, 0, 0.36), DOOR + (0.05, 0.01, 0.05), DOOR + (0.0, 0, -0.26)], [0.10, 0.235, 0.10], None, 0.07, cut=True)
    c.tube([V(*p) for p in BURST], [0.05, 0.15, 0.14, 0.05], None, 0.13, cut=True)

    def dent(P):
        belly = np.exp(-((P[:, 0] - 0.1) / 0.35) ** 2) * np.exp(-((P[:, 2] - 1.25) / 0.2) ** 2)
        return 0.02 * belly * np.sin(P[:, 2] * 24 + 3 * np.abs(P[:, 1])) - 0.045 * (noise(P, 0.38, 2, 51) - 0.5)
    c.dent = dent
    return c


def _rough(P, N, f=1.0):
    r = 0.016 * (noise(P, 0.09, 3, 53) - 0.5)
    crease = 1 - np.abs(2 * noise(P, 0.26, 2, 56) - 1)
    r = r - 0.018 * step(0.9, 1.0, crease) * step(0.45, 0.7, noise(P, 0.6, 2, 60))
    limb_ = np.clip((np.abs(P[:, 1]) - 0.95) / 0.2, 0, 1)
    return f * (r + 0.011 * limb_ * (noise(P, 0.055, 2, 54, (1, 1, 5)) - 0.5))


def flesh(c):
    skin = hide("#5f6c44", "#2a352b", "#949868", wounds=WOUNDS, sick=SICK, seams=SEAMS, under=(0.2, 1.5), size=1.35, veins=0.7, rough=0.74)
    p = mould(c, 6900, 0.021, skin, rough=_rough, reach=0.08, bind=0.055).set(name="flesh")
    for line in SEAMS:
        p.add(*lace(c, line, 0.12, 0.10, 0.017, CORD), lo=False)
    return p


def forearm(s):
    """Both arms are sewn on below the elbow, each from another giant."""
    c = Clay()
    if s == "L":
        el, wr = ELL, WRL
        c.ball(el, 0.225, "fore.L", 0.06)
        c.tube([el, el * 0.6 + wr * 0.4 + (0, 0.03, 0.03), wr], [0.21, 0.275, 0.15], "fore.L", 0.07)
        c.tube([el + (0.02, -0.09, 0.07), (el + wr) / 2 + (0.0, -0.11, 0.13), wr + (0, -0.04, 0.07)], [0.10, 0.13, 0.06], "fore.L", 0.035)
        pl = wr + (0.17, -0.02, -0.12)
        c.tube([wr, pl], [0.155, 0.185], "hand.L", 0.06, flat=((0.5, 0.1, 0.86), 0.65))
        for y, l in PALM:
            a = pl + (0.08, y, 0)
            c.tube([a, a + V(0.17, y * 0.35, 0.03) * l, a + V(0.29, y * 0.45, -0.07) * l, a + V(0.31, y * 0.4, -0.20) * l], [0.078, 0.070, 0.060, 0.044], "hand.L", 0.03, fine=9)
        c.tube([pl + (-0.08, -0.13, 0), pl + (0.04, -0.27, -0.04), pl + (0.16, -0.28, -0.15)], [0.085, 0.074, 0.046], "hand.L", 0.035, fine=6)
        base = "#66724a"
    else:
        el, wr = ELR, WRR
        c.ball(el, 0.26, "fore.R", 0.06)
        c.tube([el, el * 0.6 + wr * 0.4 + (0, -0.03, 0.04), wr], [0.25, 0.335, 0.18], "fore.R", 0.07)
        c.tube([el + (0.02, 0.10, 0.08), (el + wr) / 2 + (0.02, 0.14, 0.15), wr + (0, 0.05, 0.08)], [0.12, 0.15, 0.07], "fore.R", 0.04)
        d = norm(V(1.0, 0.1, -0.30))
        side = norm(np.cross(d, V(0, 0, 1)))
        up = np.cross(side, d)
        c.tube([wr, GRIP + up * 0.12], [0.175, 0.19], "hand.R", 0.07)
        for x in (-0.165, -0.055, 0.055, 0.165):
            ring = [GRIP + d * x + (side * math.cos(a) + up * math.sin(a)) * 0.155 for a in np.radians((75, 20, -35, -90, -140))]
            c.tube(ring, [0.082, 0.086, 0.080, 0.072, 0.055], "hand.R", 0.026, fine=10)
        ring = [GRIP + d * (0.05 + 0.08 * i) + (side * math.cos(a) + up * math.sin(a)) * 0.16 for i, a in enumerate(np.radians((112, 155, 205, 240)))]
        c.tube(ring, [0.09, 0.084, 0.072, 0.054], "hand.R", 0.03, fine=8)
        base = "#59683f"
    c.dent = lambda P: -0.035 * (noise(P, 0.3, 2, 52) - 0.5)
    d = norm(wr - el)
    a_ = norm(np.cross(d, V(0, 0, 1)))
    r = 0.235 if s == "L" else 0.28
    seam = [tuple(el + d * 0.05 + (a_ * math.cos(t) + np.cross(a_, d) * math.sin(t)) * r) for t in np.linspace(0, TAU, 15)]
    p = mould(c, 2000 if s == "L" else 2100, 0.0185, hide(base, "#2f3a2c", "#9a9d6b", seams=[seam], size=1.25, rough=0.74, wounds=[(tuple(el - norm(wr - el) * 0.23), 0.11)]), rough=_rough, reach=0.07, bind=0.05)
    p.add(*lace(c, seam, 0.11, 0.10, 0.018, CORD), lo=False)
    out = [p.set(name="forearm " + s)]
    if s == "L":
        for y, l in PALM:
            a = pl + (0.08, y, 0) + V(0.31, y * 0.4, -0.18) * l
            out.append(spur([a + (0, 0, 0.03), a + (0.025, 0, -0.10), a + (-0.03, 0, -0.23)], [0.048, 0.037, 0.004], bone(), (6, 4)).on("hand.L").set(name="claw"))
        a = pl + (0.16, -0.28, -0.13)
        out.append(spur([a, a + (0.05, 0.0, -0.09), a + (0.04, 0.03, -0.18)], [0.048, 0.036, 0.004], bone(), (6, 4)).on("hand.L").set(name="claw"))
    return out


PALM = ((0.155, 0.9), (0.052, 1.05), (-0.062, 1.05), (-0.172, 0.9))


def back(c):
    """The spire, its brood, and the graves that came up with it."""
    out = []
    glow = Clay().tube([V(*p) + (0.16, 0, -0.13) for p in BURST[:2]] + [V(*p) + (0.17, 0, 0) for p in BURST[2:]], [0.08, 0.20, 0.19, 0.07], "chest", 0.0)
    out.append(mould(glow, 240, 0.02, ember(), rough=lambda P, N: 0.05 * (noise(P, 0.12, 2, 57) - 0.5), reach=0.06).on("chest").set(name="light", dens=0.5))
    rows = [((-0.62, 0.06, 2.66), (-0.85, 0.05, 1), 1.35, 0.29, 7), ((-0.22, 0.44, 2.74), (-0.25, 0.6, 1), 0.92, 0.19, 6), ((-0.28, -0.32, 2.80), (-0.35, -0.5, 1), 1.05, 0.21, 6),
            ((-0.78, 0.36, 2.56), (-1, 0.55, 0.75), 1.0, 0.21, 6), ((-0.82, -0.26, 2.5), (-1, -0.4, 0.8), 1.12, 0.22, 6), ((-0.95, 0.24, 2.12), (-1, 0.45, 0.25), 0.68, 0.16, 6),
            ((-0.96, -0.22, 2.02), (-1, -0.4, 0.12), 0.56, 0.15, 5), ((-0.45, 0.66, 2.5), (-0.5, 1, 0.55), 0.5, 0.12, 5), ((-0.5, -0.66, 2.52), (-0.5, -1, 0.6), 0.46, 0.12, 5)]
    for i, (at, d, l, r, n) in enumerate(rows):
        out.append(crystal(at, d, l, r, n, i + 5, 0.34, growth(), 0.05 * (-1) ** i, 0.18).on(("growth1", "growth2", "growth3", "chest", "growth4", "chest", "chest", "chest", "chest")[i]).set(name=f"growth {i}", dens=0.9))
    for i, (at, d, l) in enumerate((((-0.05, -0.50, 2.9), (-0.1, 0.25, 1), 0.42), ((-0.62, -0.5, 2.75), (-0.8, 0.1, 1), 0.46), ((-0.95, -0.42, 2.3), (-1, 0.1, 0.5), 0.4), ((-0.92, 0.5, 2.3), (-1, -0.1, 0.6), 0.42), ((0.02, 0.36, 2.86), (0.1, -0.1, 1), 0.3))):
        d = norm(V(*d))
        p, _ = c.hit(V(*at) + d * 0.8, -d)
        out.append(spur([p - d * 0.12, p + d * l * 0.5 + V(0, 0.05 * np.sign(at[1]), 0), p + d * l + V(0.08, -0.14 * np.sign(at[1]), 0.02)], [0.075, 0.060, 0.010], bone(), (7, 5), groove=0.006).on("chest").set(name="rib", dens=0.8))

    def cut(q):
        x, y = q[:, 0], q[:, 2]
        e = np.minimum(np.maximum(np.abs(x), np.abs(y - 0.12) - 0.10), np.maximum(np.abs(y - 0.15), np.abs(x) - 0.07))
        for k in range(2):
            e = np.minimum(e, np.maximum(np.abs(y + 0.07 + 0.06 * k), np.abs(x) - 0.10 + 0.03 * k))
        return e * 1.0 + 9 * (np.abs(q[:, 1]) < 0.03)
    from brute import rough_hi
    for i, (at, z, lean, w, h) in enumerate((((-0.02, 0.60, 2.74), 25, -16, 0.27, 0.42), ((-0.62, -0.62, 2.62), -30, -30, 0.25, 0.36))):       # headstones stand crooked on his shoulders
        o = [(-w, -0.22), (w, -0.22), (w, h * 0.55)] + [(w * math.cos(a), h * 0.55 + w * 0.8 * math.sin(a)) for a in np.radians((35, 65, 90, 120, 150))] + [(-w, h * 0.55)]
        g = slab(o, 0.13, 0.02, stone("#7b7b74", carve=cut))
        for x in (g.lo, g.hi):
            x.q = x.v.copy()
        rough_hi(g, 0.012, 0.09, 91 + i)
        p, _ = c.hit(V(*at) + (0, 0, 1.0), (0, 0, -1))
        out.append(g.rot("z", 90).rot("x", 14 * (-1) ** i).rot("y", lean).rot("z", z).move(*(p + (0, 0, 0.14))).on("chest").set(name="headstone", dens=0.9, reach=0.05))
    # and a length of the yard's railing
    p, _ = c.hit(V(0.02, -0.70, 4.0), (0, 0, -1))
    fence = None
    for i, (y, h) in enumerate(((-0.27, 0.62), (-0.09, 0.74), (0.09, 0.70), (0.27, 0.52))):
        bar = box(0.045, 0.045, h, 0.006, rust(amount=0.55)).move(0, y, h / 2 - 0.2)
        bar.add(lathe([(0, 0.0), (0.03, 0.055), (0.16, 0.0)], 4, 12, rust(amount=0.35), 0.0, "z", cut=0).move(0, y, h - 0.21))
        fence = fence.add(bar) if fence else bar
    for z in (0.10, 0.32):
        fence.add(box(0.03, 0.66, 0.045, 0.006, rust(amount=0.55)).move(0, 0, z))
    fence.warp(lambda v: v + np.column_stack([0.35 * v[:, 1] ** 2 + 0.10 * np.maximum(v[:, 2], 0) ** 2, 0 * v[:, 0], 0 * v[:, 0]]))
    out.append(fence.rot("x", 22).rot("y", 10).rot("z", -12).move(*p).on("chest").set(name="railing", dens=0.8))
    return out


def strings():
    """The growth that leads him, as it leads the Shamblers."""
    def bark(c):
        t = np.clip(c.q[:, 0] / 2.4, 0, 1)
        n = c.noise(0.12, 3, 141)
        ring = np.abs(np.sin(c.q[:, 0] * 23 + 3 * n))
        fibre = noise(np.column_stack([c.q[:, 0] * 0.12, c.q[:, 1], 0 * t]), 0.03, 3, 143)
        d = plain(c, mix(np.tile(rgb("#3a2060"), (c.n, 1)), np.tile(rgb("#8046d6"), (c.n, 1)), step(0.0, 0.7, t + 0.4 * (n - 0.5))) * (0.5 + 0.32 * ring + 0.45 * fibre)[:, None], 0.45, 0.0, 0.0, edge="#c79cf4", edgy=0.8, dirt=0.3)
        scab = step(0.58, 0.68, c.noise(0.17, 3, 144) + 0.25 * (0.5 - t))
        d["col"] = mix(d["col"], np.tile(rgb("#4b4a38"), (c.n, 1)), scab * 0.75)
        d["h"] += 0.012 * (fibre - 0.5) - 0.010 * step(0.35, 0.0, ring) + 0.007 * scab
        d["emit"] = (0.07 + 0.25 * step(0.3, 0.0, ring) * t) * (1 - scab)
        return d

    def along(pts, P):
        s = spline(pts, np.linspace(0, 1, 61))
        return np.argmin(np.linalg.norm(P[:, None] - s[None], axis=2), 1) / 60
    pts = np.array(ARCH)

    def who(P):
        t = along(pts, P)
        a, b = 1 - smooth((t - 0.06) / 0.22), smooth((t - 0.45) / 0.3)
        return {"chest": a, "stalk1": (1 - a) * (1 - b), "stalk2": (1 - a) * b}
    swell_ = lambda u, v: 0.014 * np.cos(TAU * u * 3 + v * 12)
    out = [limb(pts, [0.20, 0.18, 0.15, 0.125, 0.095, 0.055], (7, 15), (48, 170), bark, up=(0, 1, 0), bump=swell_).on(who).set(name="arch", reach=0.06, soft=75, dens=0.9)]
    for t, l in ((0.24, 0.34), (0.42, 0.40), (0.60, 0.34), (0.76, 0.24)):
        a, b = spline(pts, np.array([t]))[0], spline(pts, np.array([t + 0.02]))[0]
        d = norm(b - a)
        nrm = norm(np.cross(np.cross(d, V(-0.6, 0, 1)), d))
        nrm = nrm if nrm @ V(-0.3, 0, 1) > 0 else -nrm
        out.append(crystal(a, nrm + d * 0.45, l, 0.075, 4, int(t * 100), 0.6, growth(), 0, 0.07).on("stalk1" if t < 0.6 else "stalk2").set(name="thorn", dens=0.7))
    for s, path in REINS.items():
        path = np.array(path)
        hold = lambda P, path=path, s=s: (lambda k: {"chest": 1 - k, f"arm.{s}": k})(smooth((along(path, P) - 0.35) / 0.5))
        out.append(limb(path, [0.13, 0.12, 0.10, 0.085, 0.075], (6, 10), (40, 110), bark, up=(1, 0, 0), bump=swell_).on(hold).set(name="rein", reach=0.05, soft=75, dens=0.8))
    e = pts[-1]
    out.append(limb([e, (e + LAMP) / 2 + (0.05, 0, 0.05), LAMP + (0, 0, 0.12)], [0.052, 0.03, 0.032], (5, 3), (20, 24), bark).on("bud").set(name="thread", dens=0.7, ghost=True))
    lamp = lathe([(-0.25, 0.0), (-0.18, 0.125), (-0.04, 0.19), (0.10, 0.135), (0.18, 0.0)], 9, 36, ember("#fff4ff", "#9a3dff", 1.0, by=lambda c: 0.45 + 0.55 * step(LAMP[2] + 0.16, LAMP[2] - 0.12, c.P[:, 2]) + 0.25 * (c.noise(0.11, 2, 77) - 0.5)), 0.0, "z")
    out.append(lamp.move(*LAMP).on("bud").set(name="lamp", soft=80, ghost=True))
    for i in range(4):
        a = TAU * i / 4 + 0.4
        o = V(math.cos(a), math.sin(a), 0)
        out.append(spur([LAMP + (0, 0, 0.19), LAMP + o * 0.22 + (0, 0, 0.06), LAMP + o * 0.215 + (0, 0, -0.17), LAMP + o * 0.27 + (0, 0, -0.34)], [0.05, 0.06, 0.04, 0.006], growth(glow=0.4), (4, 3), (14, 24)).on("bud").set(name="sepal", dens=0.7, ghost=True))
    return out


def door(c):
    """What stands open in his chest: ribs to both sides like the leaves of a door, and the light."""
    out = [mould(Clay().tube([DOOR + (-0.10, 0, 0.28), DOOR + (-0.09, 0, 0.0), DOOR + (-0.12, 0, -0.18)], [0.08, 0.17, 0.08], "chest", 0), 160, 0.018, ember(by=lambda c: 0.35 + 0.65 * step(0.23, 0.02, np.hypot(c.P[:, 1], (c.P[:, 2] - DOOR[2]) * 0.6)) * (0.6 + 0.5 * c.noise(0.09, 3, 71))),
                 rough=lambda P, N: 0.04 * (noise(P, 0.1, 2, 58) - 0.5), reach=0.05).on("chest").set(name="door light", dens=0.6)]
    for i, z in enumerate((0.26, 0.12, -0.02, -0.16)):
        w = 0.235 - 0.03 * abs(i - 1.3)
        for q in (1, -1):
            a = DOOR + V(-0.02, q * (w + 0.05), z)
            out.append(spur([a + (-0.06, q * 0.05, 0.01), a + (0.12, 0, 0.02), a + (0.17, -q * 0.10, -0.01), a + (0.13, -q * (0.17 + 0.03 * ((i + (q > 0)) % 2)), -0.05)], [0.042, 0.042, 0.032, 0.006], bone(), (6, 5)).on("chest").set(name="door rib", dens=0.8))
    return out


def head():
    c = Clay()
    o = V(0.86, 0.0, 2.20)
    c.ball(o + (-0.02, 0, 0.09), (0.31, 0.25, 0.25), "head", 0.07)
    c.ball(o + (-0.2, 0, 0.0), (0.25, 0.23, 0.23), "head", 0.07)
    c.tube([o + (0.12, -0.22, 0.17), o + (0.23, -0.11, 0.135), o + (0.285, 0, 0.09), o + (0.23, 0.11, 0.135), o + (0.12, 0.22, 0.17)], [0.05, 0.068, 0.07, 0.068, 0.05], "head", 0.033)
    c.both("tube", [o + (0.24, 0.155, -0.03), o + (0.07, 0.235, -0.055), o + (-0.12, 0.22, -0.02)], [0.053, 0.058, 0.042], "head", 0.03)
    c.ball(o + (0.21, 0, -0.08), (0.14, 0.15, 0.11), "head", 0.05)
    c.both("ball", o + (0.275, 0.108, 0.018), (0.12, 0.085, 0.062), None, 0.026, cut=True)
    c.both("ball", o + (0.06, 0.28, 0.08), (0.13, 0.07, 0.08), None, 0.06, cut=True)
    c.both("tube", [o + (0.40, 0.025, 0.02), o + (0.27, 0.04, -0.05)], [0.028, 0.046], None, 0.016, cut=True)
    cutline = [tuple(o + p) for p in ((0.22, 0.12, 0.27), (0.08, 0.06, 0.34), (-0.08, 0.05, 0.34), (-0.26, 0.10, 0.22))]
    old = bone("#b3a57f", "#c8bb93", "#7a694c")

    def bare(c, d):
        k = np.where(c.P[:, 2] > o[2] - 0.06, -c.P[:, 1] - 0.05 + 0.13 * (noise(c.P, 0.1, 3, 67) - 0.5), -1)
        t = step(-0.006, 0.006, k)
        b = old(c)
        b["h"] = b["h"] - 0.016
        d = lay(d, b, t)
        d["col"] = mix(d["col"], np.tile(rgb("#5a2826"), (c.n, 1)), np.exp(-((k + 0.016) / 0.012) ** 2) * 0.8)
        dd = np.linalg.norm((np.column_stack([c.P[:, 0], np.abs(c.P[:, 1]), c.P[:, 2]]) - (o + (0.25, 0.11, 0.018))) / (0.14, 0.09, 0.066), axis=1)
        d["col"] = mix(d["col"], np.tile(rgb("#120c10"), (c.n, 1)), step(1.25, 0.8, dd) * 0.92)
        return d
    rough = lambda P, N: 0.011 * (noise(P, 0.065, 3, 63) - 0.5) - 0.008 * step(0.88, 1, 1 - np.abs(2 * noise(P, 0.13, 2, 66) - 1))
    p = mould(c, 2000, 0.0125, hide("#808b52", "#4b583a", "#b0ae78", seams=[cutline], size=0.95, team=bare, wounds=[((0.56, 0.0, 2.17), 0.11)]), rough=rough, reach=0.045).on("head").set(name="head", dens=1.45)
    p.add(*lace(c, cutline, 0.13, 0.075, 0.014, CORD), lo=False)
    out = [p]
    eye = ball(0.036, 8, 20, ember("#ffb070", "#ff2408", 1.0, by=lambda c: step(0.7, 1.05, c.N[:, 0] * 0.65 + c.N[:, 2] * 0.55)))
    out += both(eye.scale(0.9, 1.4, 0.62).rot("x", 22).move(*(o + (0.245, 0.11, 0.016))).on("head").set(name="eye", dens=2.0))
    j = Clay()
    j.both("tube", [o + (-0.12, 0.21, -0.09), o + (-0.02, 0.235, -0.25), o + (0.18, 0.205, -0.30), o + (0.35, 0.10, -0.25), o + (0.39, 0.0, -0.235)], [0.056, 0.082, 0.076, 0.072, 0.074], "jaw", 0.04, fine=12)
    j.ball(o + (0.17, 0, -0.30), (0.2, 0.17, 0.07), "jaw", 0.06)
    q = mould(j, 800, 0.013, hide("#5f6c44", "#2f3a2c", size=0.95, wounds=[(tuple(o + (0.3, 0.16, -0.24)), 0.055)]), rough=rough, reach=0.045).on("jaw").set(name="jaw", dens=1.2)
    for y, l in ((-0.165, 0.07), (-0.085, 0.10), (-0.018, 0.065), (0.055, 0.115), (0.12, 0.06)):
        x = 0.405 - 1.9 * y * y
        q.add(spur([o + (x - 0.03, y, -0.225), o + (x - 0.01, y * 1.04, -0.225 + l)], [0.031, 0.012], bone("#b5a47a", "#cbbd92"), (5, 2), (14, 10)))
    out.append(q)
    u = None
    for y, l in ((-0.14, 0.10), (-0.07, 0.07), (0.006, 0.12), (0.086, 0.075), (0.148, 0.105)):
        x = 0.355 - 1.7 * y * y
        t = spur([o + (x - 0.03, y, -0.055), o + (x + 0.006, y * 1.02, -0.06 - l)], [0.03, 0.008], bone("#b5a47a", "#cbbd92"), (5, 2), (14, 10))
        u = u.add(t) if u else t
    out.append(u.on("head").set(name="teeth", dens=1.1))
    for q_, l in ((-1, 0.26), (1, 0.20)):
        out.append(spur([o + (0.28, 0.16 * q_, -0.25), o + (0.36, 0.215 * q_, -0.14), o + (0.335, 0.235 * q_, -0.17 + l)], [0.052, 0.042, 0.008], bone("#cdbd90", "#ece0ba"), (7, 4)).on("jaw").set(name="tusk", dens=1.1))
    out.append(ball(0.14, 7, 14, lambda c: plain(c, "#1a0d10", 0.6, edgy=0.1, dirt=0.2)).scale(1.3, 1.15, 0.55).move(*(o + (0.14, 0, -0.15))).on("head").set(name="maw", dens=0.3))
    return out


def cloth(c):
    """An altar cloth over the big shoulder and the front of the hill, and what is left of a banner at his belt."""
    out = []

    def tear(P, n, s):
        return 0.09 * np.abs(((np.arctan2(P[:, 1] + 0.55, P[:, 0] + 0.05) * n + s) % 2) - 1) + 0.17 * (noise(P, 0.2, 2, 73) - 0.5)

    def region(P):
        x, y, z = P.T
        t = tear(P, 5.1, 0)
        low = np.where(y < -0.7, 1.98 + 0.2 * np.clip(x, -0.4, 0.4), 2.36 - 0.12 * np.clip(x, -1, 1)) + 0.3 * step(0.2, 0.75, y)
        d = low + 1.9 * t - z
        d = np.maximum(d, y - 0.72 - 1.2 * t)
        d = np.maximum(d, -(x + 0.06 + 0.42 * np.clip(-y - 0.5, 0, 0.8) + t))
        return np.maximum(d, x + z * 0.8 - 2.55)

    def fold(P):
        a = np.arctan2(P[:, 1] + 0.95, P[:, 0] - 0.02) * 0.9 + 0.35 * P[:, 2]
        low = np.clip((2.85 - P[:, 2]) * 1.8, 0.2, 1)
        x = a * 8.5 + 3.4 * noise(P, 0.7, 1, 75) + 0.9 * P[:, 1]
        return -0.036 * (1 - 2 * np.abs(np.sin(x)) ** 0.7) * low

    def hem(c, d):
        e = -c.q[:, 0]
        f = step(0.13, 0.0, e + 0.05 * (c.noise(0.04, 2, 133) - 0.5))
        d["col"] = np.clip(d["col"] * 1.12, 0, 1) * (1 - 0.6 * f)[:, None]
        return d
    p = drape(c, 0.075, region, 2300, 0.019, shroud(team=1.0, stripe=hem, spot=0.5), folds=fold, reach=0.085, soft=60, inner=0.05, q=lambda P: np.column_stack([region(P), P[:, 0], P[:, 1]]))
    p.bone = c.bind(0.09, ("chest", "arm.R"))
    out.append(p.set(name="altar cloth", dens=1.0))
    # the same cloth once more under the lead on his left, or from there nobody knows whose he is
    def sleeve(P):
        x, y, z = P.T
        t = 0.10 * np.abs(((np.arctan2(y - 1.25, x + 0.05) * 3.2 + 0.4) % 2) - 1) + 0.16 * (noise(P, 0.2, 2, 78) - 0.5)
        return np.maximum.reduce([1.70 + 1.6 * t - z, 0.90 + 0.5 * t - y, z - 2.80])
    f2 = lambda P: -0.032 * (1 - 2 * np.abs(np.sin(np.arctan2(P[:, 1] - 1.25, P[:, 0] + 0.05) * 5.5 + 3 * noise(P, 0.6, 1, 79))) ** 0.7) * np.clip((2.7 - P[:, 2]) * 2, 0.1, 1)
    p = drape(c, 0.065, sleeve, 900, 0.019, shroud(team=1.0, stripe=hem, spot=0.5), folds=f2, reach=0.08, soft=60, inner=0.05, q=lambda P: np.column_stack([sleeve(P), P[:, 0], P[:, 1]]))
    p.bone = c.bind(0.09, ("chest", "arm.L"))
    out.append(p.set(name="sleeve", dens=0.9))
    teeth = (0.6, 0.92, 0.72, 1.0, 0.66, 0.86, 0.97, 0.55)

    def flap(sign, x0, wide, long, z0):
        def fn(u, v):
            s = (u - 0.5) * 2
            r = np.interp(u, np.linspace(0, 1, len(teeth)), teeth if sign > 0 else teeth[::-1])
            return np.stack([x0 + sign * (0.03 + 0.12 * v - 0.12 * s * s + 0.028 * np.cos(s * 7 + 1) * v), -sign * s * wide * (1 + 0.16 * v), z0 - long * v * r], -1)
        return fn

    def mark(c, d):
        x, y = c.q[:, 0], c.q[:, 1] - 0.34
        e = np.minimum(np.abs(np.hypot(x, y) - 0.115) + 9 * (y > 0.02), np.maximum(np.abs(np.abs(x) - 0.115), np.abs(y - 0.065) - 0.065))
        e = np.minimum(e, np.maximum(np.abs(x) - 0.007, np.abs(y - 0.035) - 0.09))
        k = ((1 - step(0.012, 0.018, e)) * (c.q[:, 2] > -0.5) * step(0.3, 0.45, c.noise(0.07, 2, 77))).astype(np.float32)
        d["col"] = mix(np.clip(d["col"] * 1.1, 0, 1), np.tile(rgb("#b99a55"), (c.n, 1)), k * 0.9)
        d["team"] = d["team"] * (1 - k)
        return d
    for sign, name, bone_, x0, w, l, sk in ((1, "banner", "flap", 0.20, 0.30, 0.86, shroud(team=1.0, stripe=mark, spot=0.5)), (-1, "back rag", "tail", -0.84, 0.36, 0.74, shroud("#4e463c"))):
        f = sheet(flap(sign, x0, w, l, 1.16), (8, 5), (100, 70), 0.024, sk, bump=lambda u, v: 0.012 * np.sin(u * 19) * v)
        out.append(f.on(lambda P, b=bone_: {b: smooth((1.14 - P[:, 2]) / 0.16), "hips": 1 - smooth((1.14 - P[:, 2]) / 0.16)}).set(name=name, dens=0.9))
    return out


def link(r=0.075, t=0.026, amount=0.45):
    a = np.linspace(0, TAU, 9)
    return limb([(1.5 * r * math.cos(x), r * math.sin(x), 0) for x in a], [t] * 9, (5, 9), (12, 48), rust("#3f3d3f", "#5e3a24", amount=amount * 0.6), caps=(False, False)).set(soft=80, reach=0.03)


def iron(c):
    out = []
    P, O = around(1.14, 0.56, 0.68, 22, -0.32, 0, tilt=lambda a: -0.05 * math.cos(a))
    P = c.snap(P)
    belt = strap(P + O * 0.008, O, 0.14, 0.04, timber("#3a2a20"), closed=True, lo=20, hi=150)
    n = 26
    Q, U = spline(np.vstack([P, P[:1]]), np.arange(n) / n), norm(spline(np.vstack([O, O[:1]]), np.arange(n) / n))
    for i in range(n):
        d = norm(Q[(i + 1) % n] - Q[i - 1])
        belt.add(link(0.052, 0.019).rot("x", 25 if i % 2 else 80).aim(d, U[i], Q[i] + U[i] * 0.052), lo=False)
    out.append(belt.on("hips").set(name="belt", dens=0.8, reach=0.09))
    # his left shoulder is roofed with the lead of a church
    for k, (dz, w, h, out_) in enumerate(((0.8, 0.42, 0.33, (0.03, 0.55, 0.85)), (0.1, 0.38, 0.22, (0.03, 1, 0.42)), (-0.35, 0.33, 0.19, (0.03, 1, 0.05)))):
        o = [(-w, -h * 0.5), (-w * 1.02, h * 0.45), (-w * 0.5, h * 0.9), (w * 0.2, h * 0.75), (w * 0.55, h), (w, h * 0.5), (w * 0.96, -h * 0.5), (w * 0.4, -h * 0.85), (-w * 0.2, -h * 0.62)]
        pad = plate(o, 0.045, rx=0.50, ry=0.6 if k == 0 else 1.0, corner=0.03, lo=0.13, hi=0.018, rim=0.012, bulge=0.018, skin=rust("#7d8894", "#5a5048", amount=0.12 + 0.1 * k, holes=[(-w * 0.8, h * 0.15), (w * 0.78, h * 0.2), (w * 0.72, -h * 0.3), (-w * 0.75, -h * 0.28)]))
        d = norm(V(0.0, 1.0, dz))
        q, _ = c.hit(SHL + V(0.02, 0.0, 0.05) + d * 1.2, -d)
        out.append(pad.face(out_, (0, -out_[2], out_[1]), q + d * 0.15).on("arm.L").set(name=f"roof {k}", dens=1.0, reach=0.05))
    for x, y, l in ((-0.16, 0.0, 0.42), (0.10, 0.06, 0.50), (0.27, -0.02, 0.32)):
        at = c.hit(SHL + V(x, 0.7 + y, 1.2), (0, -0.5, -0.85))[0]
        out.append(spur([at, at + V(-0.03, 0.14, 0.5 * l), at + V(-0.12, 0.20, l)], [0.075, 0.06, 0.008], bone(), (7, 4), groove=0.005).on("arm.L").set(name="nail", dens=0.8))
    d = norm(WRL - ELL)
    n_ = norm(np.cross(d, V(0, 1, 0)))
    s = np.cross(n_, d)
    a = TAU * np.arange(12) / 12
    O = np.cos(a)[:, None] * s + np.sin(a)[:, None] * n_
    out.append(strap(ELL * 0.2 + WRL * 0.8 + O * 0.205, O, 0.15, 0.045, rust(amount=0.35), closed=True, lo=12, hi=80).on("fore.L").set(name="cuff"))
    return out


def chain_at(i, n=5):
    """The bell's chain at rest: from the fist down to the bell's crown."""
    a, b = GRIP + (0.20, 0.02, -0.07), BELL + (0, 0, 0.93)
    t = (i + 0.5) / n
    return a + (b - a) * t - V(0, 0, 0.0), b - a


def bell():
    """Cracked bronze, green where the rain ran, big enough to hide a man."""
    prof = [(0.0, 0.0), (0.03, 0.40), (0.0, 0.455), (0.05, 0.47), (0.12, 0.42), (0.30, 0.335), (0.50, 0.285), (0.66, 0.255), (0.74, 0.19), (0.775, 0.08), (0.78, 0.0)]

    def crack(c):
        a = np.arctan2(c.P[:, 1] - BELL[1], c.P[:, 0] - BELL[0])
        z = c.P[:, 2]
        return np.abs(a - 0.55 - 0.16 * np.sin(z * 17) - 0.07 * np.sin(z * 41)) * 0.33 + 0.03 * step(0.38, 0.55, z)

    def skin(c):
        n, m = c.noise(0.16, 4, 161), c.noise(0.05, 3, 162)
        z = c.P[:, 2]
        a = mix(np.tile(rgb("#6d4a1f"), (c.n, 1)), np.tile(rgb("#c08a35"), (c.n, 1)), step(0.25, 0.8, n))
        g = step(0.52, 0.72, noise(c.P, 0.1, 4, 163, (1, 1, 3.2)) + 0.15 * (0.5 - m))
        a = mix(a, np.tile(rgb("#4f8070"), (c.n, 1)) * (0.7 + 0.5 * m)[:, None], g * 0.85)
        d = plain(c, a, 0.38 + 0.4 * g, 0.6 * (1 - g), 0.5, edge="#f0cf82", edgy=0.8, dirt=0.9)
        for h, w in ((0.17, 0.010), (0.21, 0.006), (0.60, 0.010), (0.635, 0.006)):
            d["h"] += 0.010 * (1 - step(w, w + 0.006, np.abs(z - h)))
        ang = np.arctan2(c.P[:, 1] - BELL[1], c.P[:, 0] - BELL[0])
        x = ((ang / TAU * 14) % 1 - 0.5) * 0.15                                       # a row of skulls no bigger than a hand
        e = np.minimum(np.hypot(x, z - 0.41) - 0.036, np.maximum(np.abs(x) - 0.02, np.abs(z - 0.37) - 0.022))
        holes = np.minimum(np.hypot(np.abs(x) - 0.015, z - 0.407) - 0.010, 9)
        d["h"] += 0.012 * step(0.006, -0.012, e) - 0.012 * step(0.003, -0.003, holes)
        k = step(0.017, 0.006, crack(c) + 0.004 * (m - 0.5))
        d["h"] -= 0.03 * k
        d["col"] = mix(d["col"], np.tile(rgb("#120b08"), (c.n, 1)), k * 0.95)
        return d
    b = lathe(prof, 18, 110, skin, 0.012, "z").move(*BELL).set(name="bell", dens=1.0, reach=0.04)
    out = [b]
    crown = link(0.085, 0.03, 0.2).rot("x", 90).rot("y", 90).move(*(BELL + (0, 0, 0.86)))
    out.append(crown.set(name="crown", dens=0.7))
    out = [p.on("bell").set(alone=True) if p.name == "bell" else p.on("bell").set(ghost=True) for p in out]
    first = None
    for i in range(5):
        at, d = chain_at(i)
        q = link(0.08, 0.028) if first is None else free.copy().set(twin=first)
        if first is None:
            free, first = q.copy(), q
        out.append(q.rot("x", 90 * (i % 2)).aim(d, (0, 0, 1), at).on(f"link{i + 1}").set(name="link", dens=0.7, ghost=True))
    # and one loop of it round his fist and wrist
    d = norm(WRR - ELR)
    n_ = norm(np.cross(d, V(0, 1, 0)))
    s = np.cross(n_, d)
    for k, (t, r) in enumerate(((0.80, 0.235), (0.94, 0.215))):
        m = 11
        for i in range(m):
            a = TAU * i / m + 0.2 * k
            o = math.cos(a) * s + math.sin(a) * n_
            w = -math.sin(a) * s + math.cos(a) * n_
            out.append(free.copy().set(twin=first).rot("x", 35 if i % 2 else 70).aim(w + d * 0.12, o, ELR * (1 - t) + WRR * t + o * r).on("fore.R").set(name="wound chain", dens=0.7))
    return out


def toes():
    out = [spur([(0.42, 0, 2.27), (0.62, 0, 2.2), (0.78, 0, 2.2)], [0.085, 0.085, 0.055], bone(), (6, 2)).on("chest").set(name="neck bone", dens=0.6)]        # hidden till he is torn apart
    for s, e, w in (("L", ELL, WRL), ("R", ELR, WRR)):
        d = norm(w - e)
        out.append(spur([e - d * 0.05, e + d * 0.18, e + d * 0.34], [0.085, 0.08, 0.045], bone(), (6, 2)).on(f"arm.{s}").set(name="arm bone", dens=0.6))
    for y, x in ((0.47, 0.20), (0.64, 0.27), (0.81, 0.19)):
        out += both(spur([(x + 0.02, y, 0.11), (x + 0.12, y, 0.10), (x + 0.20, y, 0.03)], [0.065, 0.052, 0.008], bone(), (6, 3)).on("foot.L").set(name="toe"))
    return out


def hulk(textures=True):
    m = Model("hulk", "blight", size=2048)
    b = m.bone
    b("hips", (-0.34, 0, 1.2))
    b("chest", (-0.22, 0, 1.6), "hips")
    b("head", HEAD, "chest")
    b("jaw", JAW, "head")
    b("tip", (1.25, 0, 2.05), "head")
    for s, (sh, el, wr) in (("L", (SHL, ELL, WRL)), ("R", (SHR, ELR, WRR))):
        m.bones[f"arm.{s}"] = (tuple(sh), "chest")
        m.bones[f"fore.{s}"] = (tuple(el), f"arm.{s}")
        m.bones[f"hand.{s}"] = (tuple(wr), f"fore.{s}")
    for i in range(5):
        b(f"link{i + 1}", chain_at(i)[0])
    b("bell", tuple(BELL + (0, 0, 0.93)))
    b("growth1", (-0.62, 0.06, 2.66), "chest")
    b("growth2", (-0.22, 0.44, 2.74), "chest")
    b("growth3", (-0.28, -0.32, 2.80), "chest")
    b("growth4", (-0.82, -0.26, 2.5), "chest")
    b("stalk1", ARCH[0], "chest")
    b("stalk2", ARCH[3], "stalk1")
    b("bud", ARCH[5], "stalk2")
    b("flap", (0.22, 0, 1.15), "hips")
    b("tail", (-0.86, 0, 1.15), "hips")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    c = body()
    m.add(flesh(c), forearm("L"), forearm("R"), back(c), strings(), door(c), head(), cloth(c), iron(c), bell(), toes())
    import hulk_moves
    hulk_moves.clips(m)
    m.build(textures)
    return m
