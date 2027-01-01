"""The Runner: it goes on all fours, on bone where its hands were. Its spine has burst into a sail of growth, and what it
was buried in streams out behind it. What steers it is a rod that grows from its neck and holds the light a hand's breadth before
its nose: it runs because it never gets there."""
import math

import numpy as np

from blight_sculpt import *
from blight_skins import *
from model import *
from paint import lay, mix, rgb, step
from shapes import *

V = lambda *a: np.array(a, float)
SH, EL, WR = V(0.15, 0.12, 0.52), V(0.04, 0.285, 0.44), V(0.24, 0.30, 0.15)
HIP, KNEE, ANKLE = V(-0.29, 0.08, 0.44), V(-0.13, 0.19, 0.31), V(-0.35, 0.185, 0.15)
HEAD, JAW = V(0.30, 0, 0.565), V(0.35, 0, 0.545)
SPINE = [(-0.36, 0, 0.475), (-0.22, 0, 0.53), (-0.06, 0, 0.575), (0.10, 0, 0.625), (0.22, 0, 0.615), (0.31, 0, 0.585)]
ROD = [(0.06, 0.0, 0.60), (0.04, 0.02, 0.80), (0.16, 0.05, 0.985), (0.40, 0.065, 1.04), (0.62, 0.06, 0.97), (0.745, 0.05, 0.855)]
LURE = V(0.79, 0.05, 0.70)
SICK = [((-0.06, 0, 0.58), 0.12), ((0.08, 0, 0.62), 0.15), ((0.2, 0, 0.61), 0.1)]


def body():
    c = Clay()
    c.ball((-0.29, 0, 0.44), (0.09, 0.095, 0.075), "hips", 0.04)
    c.tube([(-0.29, 0, 0.45), (-0.17, 0, 0.485), (-0.04, 0, 0.49)], [0.07, 0.048, 0.07], "hips", 0.04)
    c.ball((0.07, 0, 0.49), (0.165, 0.115, 0.115), "chest", 0.05)
    c.both("ball", (0.13, 0.085, 0.545), (0.10, 0.07, 0.07), "chest", 0.03)
    for j, x in enumerate((-0.05, 0.005, 0.06, 0.115)):                             # a basket of ribs
        w = 0.092 + 0.022 * min(j, 2)
        c.both("tube", [(x - 0.035, 0.03, 0.575 + 0.008 * j), (x - 0.01, w + 0.012, 0.51), (x + 0.03, w * 0.75, 0.41 - 0.006 * j), (x + 0.05, 0.015, 0.385 - 0.006 * j)], [0.013, 0.0165, 0.0155, 0.012], "chest", 0.012, fine=10)
    for i, t in enumerate(np.linspace(0.02, 0.98, 11)):                              # and every knob of the back
        c.ball(spline(np.array(SPINE), np.array([t]))[0] - (0, 0, 0.006), (0.022, 0.018, 0.022), "chest" if t > 0.42 else "hips", 0.016)
    c.tube([(0.18, 0, 0.56), (0.26, 0, 0.58), (0.33, 0, 0.575)], [0.07, 0.052, 0.048], "chest", 0.03)
    c.both("ball", SH, (0.066, 0.06, 0.066), "arm.L", 0.03)
    c.both("tube", [SH, (SH + EL) / 2 + (-0.012, 0, 0.018), EL], [0.055, 0.052, 0.035], "arm.L", 0.02)
    c.both("ball", EL, 0.038, "fore.L", 0.014)
    c.both("tube", [EL, EL * 0.62 + WR * 0.38 + (0.012, 0.004, 0.006), WR], [0.035, 0.044, 0.025], "fore.L", 0.018)
    c.both("tube", [WR + (0, 0, 0.01), WR + (0.03, 0, -0.05)], [0.027, 0.032], "hand.L", 0.012)
    c.both("ball", HIP, (0.066, 0.055, 0.066), "thigh.L", 0.03)
    c.both("tube", [HIP, (HIP + KNEE) / 2 + (-0.01, 0.015, 0.01), KNEE], [0.066, 0.063, 0.036], "thigh.L", 0.025)
    c.both("ball", KNEE, 0.037, "shin.L", 0.014)
    c.both("tube", [KNEE, KNEE * 0.55 + ANKLE * 0.45 + (-0.012, 0, 0.012), ANKLE], [0.034, 0.043, 0.022], "shin.L", 0.018)
    c.both("tube", [ANKLE, (-0.31, 0.19, 0.075), (-0.265, 0.195, 0.03)], [0.026, 0.026, 0.033], "foot.L", 0.014)
    # sinew over bone
    c.both("tube", [EL + (0.01, 0.018, 0.01), (EL + WR) / 2 + (0.012, 0.036, 0.012), WR + (0.0, 0.016, 0.01)], [0.014, 0.017, 0.009], "fore.L", 0.007)
    c.both("tube", [EL + (0.02, -0.014, 0.006), (EL + WR) / 2 + (0.026, -0.016, 0.02), WR + (0.014, -0.006, 0.012)], [0.013, 0.015, 0.008], "fore.L", 0.007)
    c.both("tube", [SH + (0.03, 0.03, 0.01), (SH + EL) / 2 + (0.026, 0.014, 0.03), EL + (0.018, 0, 0.018)], [0.024, 0.027, 0.012], "arm.L", 0.01)
    c.both("tube", [HIP + (0.03, 0.03, 0.03), (HIP + KNEE) / 2 + (0.014, 0.035, 0.036), KNEE + (0.0, 0.01, 0.022)], [0.026, 0.029, 0.013], "thigh.L", 0.01)
    c.both("tube", [KNEE + (-0.02, 0.0, 0.016), (KNEE + ANKLE) / 2 + (-0.026, 0.004, 0.034), ANKLE + (-0.012, 0, 0.018)], [0.014, 0.02, 0.008], "shin.L", 0.008)
    c.both("ball", ANKLE + (-0.016, 0, 0.004), (0.022, 0.017, 0.022), "foot.L", 0.008)                             # heel
    for y in (-0.024, 0.0, 0.026):
        c.both("tube", [(-0.31, 0.19 + y * 0.6, 0.066), (-0.285, 0.194 + y, 0.042), (-0.252, 0.196 + y * 1.35, 0.028)], [0.0135, 0.0155, 0.0135], "foot.L", 0.006, fine=6)
    c.dent = lambda P: -0.010 * (noise(P, 0.07, 2, 50) - 0.5)
    return c


def flesh(c):
    rough = lambda P, N: 0.0045 * (noise(P, 0.028, 3, 53) - 0.5) - 0.004 * step(0.9, 1, 1 - np.abs(2 * noise(P, 0.07, 2, 56) - 1)) * step(0.45, 0.7, noise(P, 0.2, 2, 60))
    skin = hide("#6f8048", "#34452f", "#a9ab6c", wounds=[((-0.17, 0.04, 0.48), 0.05), ((-0.17, -0.045, 0.47), 0.045), ((0.02, 0.2, 0.52), 0.035), ((0.33, 0, 0.575), 0.03)], sick=SICK, under=(0.1, 0.5), size=0.9, veins=0.25, fold=0.2)
    out = [mould(c, 2600, 0.0068, skin, rough=rough, reach=0.022, bind=0.018).set(name="flesh")]
    # where hands were: two long blades and a spur, split out of the forearm
    for y, l, x in ((0.012, 1.0, 0.0), (-0.03, 0.82, -0.01), (0.045, 0.7, -0.015)):
        a = WR + (x + 0.015, y * 0.7, -0.03)
        p = spur([a, a + V(0.075, y * 0.5, -0.03) * l, a + V(0.115, y * 0.9, -0.085) * l, a + V(0.10, y * 1.0, -0.13) * l], [0.02, 0.021, 0.015, 0.002], bone(), (5, 5), (20, 50), flat=0.6)
        out += both(p.on("hand.L").set(name="blade", dens=1.0))
    out += both(spur([EL + (0.0, 0.005, 0.0), EL + (-0.055, 0.03, 0.04), EL + (-0.115, 0.045, 0.045)], [0.026, 0.019, 0.002], bone(), (5, 3)).on("fore.L").set(name="elbow spur", dens=0.9))
    for y in (-0.02, 0.0, 0.022):
        out += both(spur([(-0.262, 0.196 + y * 1.3, 0.030), (-0.212, 0.196 + y * 1.7, 0.034), (-0.178, 0.196 + y * 2.0, 0.004)], [0.0155, 0.013, 0.002], bone(), (4, 3), (12, 18)).on("foot.L").set(name="toe"))
    return out


def sail():
    out = []
    pts = np.array(SPINE)
    for i, (t, l, r, y) in enumerate(((0.28, 0.17, 0.036, 0.25), (0.42, 0.25, 0.05, -0.32), (0.55, 0.34, 0.062, 0.28), (0.68, 0.39, 0.066, -0.22), (0.80, 0.29, 0.054, 0.3), (0.91, 0.19, 0.04, -0.25))):
        at = spline(pts, np.array([t]))[0]
        out.append(crystal(at, (-0.85, y, 1), l, r, 5, i + 2, 0.45, growth(), 0.10, 0.05).scale(1).on("chest" if t > 0.42 else "hips").set(name=f"sail {i}", dens=0.95))
    for i, (x, y, l) in enumerate(((0.10, 0.07, 0.15), (0.03, -0.075, 0.17), (0.17, -0.06, 0.12), (-0.03, 0.06, 0.11))):
        out.append(crystal((x, y, 0.565), (-0.8, 2.2 * np.sign(y), 1), l, 0.027, 4, i + 20, 0.5, growth(), 0.1, 0.04).on("chest").set(name="side splinter", dens=0.7))
    glow = Clay().tube([(-0.02, 0, 0.555), (0.08, 0, 0.588), (0.2, 0, 0.585)], [0.02, 0.038, 0.022], "chest", 0)
    out.append(mould(glow, 60, 0.008, ember(), reach=0.02).on("chest").set(name="light", dens=0.5))
    return out


def head():
    c = Clay()
    o = V(0.40, 0, 0.585)
    c.ball(o + (-0.03, 0, 0.012), (0.095, 0.075, 0.066), "head", 0.03)
    c.tube([o + (0.0, 0, 0.0), o + (0.075, 0, -0.012), o + (0.135, 0, -0.022)], [0.055, 0.045, 0.034], "head", 0.025)          # drawn out into a snout of a skull
    c.tube([o + (-0.02, -0.072, 0.052), o + (0.035, -0.04, 0.043), o + (0.075, 0, 0.026), o + (0.035, 0.04, 0.043), o + (-0.02, 0.072, 0.052)], [0.012, 0.02, 0.021, 0.02, 0.012], "head", 0.012)
    c.both("tube", [o + (0.07, 0.043, -0.022), o + (0.0, 0.069, -0.022), o + (-0.06, 0.06, -0.01)], [0.015, 0.016, 0.012], "head", 0.012)
    c.both("ball", o + (0.047, 0.042, 0.012), (0.036, 0.024, 0.017), None, 0.008, cut=True)
    c.both("ball", o + (0.145, 0.013, -0.005), (0.018, 0.009, 0.012), None, 0.008, cut=True)
    b = bone("#b3a57f", "#c8bb93", "#7a694c")

    def bare(c, d):
        t = step(-0.004, 0.004, c.P[:, 0] - o[0] - 0.035 + 0.05 * (noise(c.P, 0.04, 3, 67) - 0.5))
        s = lay(d, b(c), t)
        dd = np.linalg.norm((np.column_stack([c.P[:, 0], np.abs(c.P[:, 1]), c.P[:, 2]]) - (o + (0.044, 0.043, 0.012))) / (0.045, 0.027, 0.023), axis=1)
        s["col"] = mix(s["col"], np.tile(rgb("#120c10"), (c.n, 1)), step(1.25, 0.8, dd) * 0.92)
        return s
    p = mould(c, 620, 0.0046, hide("#66753f", "#3b4a30", "#939960", size=0.7, team=bare, rot=0.6, fold=0.2, wounds=[((0.315, 0, 0.57), 0.026)]), rough=lambda P, N: 0.003 * (noise(P, 0.02, 3, 63) - 0.5), reach=0.016).on("head").set(name="head", dens=1.35)
    out = [p]
    eye = ball(0.0105, 8, 20, ember("#ffb070", "#ff2408", 1.0, by=lambda c: step(0.55, 0.98, np.abs(c.N[:, 1]) * 0.8 + c.N[:, 2] * 0.4)))
    out += both(eye.scale(1.5, 1, 0.6).rot("y", 16).rot("x", -20).move(*(o + (0.047, 0.043, 0.011))).on("head").set(name="eye", dens=2.6))
    out.append(spur([(0.27, 0, 0.58), (0.32, 0, 0.578), (0.36, 0, 0.575)], [0.021, 0.02, 0.013], bone(), (5, 2)).on("chest").set(name="neck bone", dens=0.6))
    j = Clay()
    j.both("tube", [o + (-0.04, 0.06, -0.03), o + (0.01, 0.06, -0.075), o + (0.09, 0.035, -0.085), o + (0.14, 0.0, -0.08)], [0.016, 0.02, 0.018, 0.02], "jaw", 0.012, fine=9)
    q = mould(j, 220, 0.005, hide("#6f8048", "#34452f", size=0.4), reach=0.016).on("jaw").set(name="jaw", dens=1.0)
    for x, y in ((0.145, 0.012), (0.145, -0.012), (0.115, 0.026), (0.11, -0.027), (0.075, 0.037), (0.07, -0.038)):
        q.add(spur([o + (x, y, -0.075), o + (x + 0.012, y * 1.1, -0.028)], [0.009, 0.003], bone("#b5a47a", "#cbbd92"), (4, 2), (10, 8)))
    out.append(q)
    u = None
    for x, y in ((0.15, 0.0), (0.13, 0.022), (0.13, -0.022), (0.09, 0.035), (0.09, -0.035)):
        t = spur([o + (x, y, -0.035), o + (x + 0.006, y * 1.05, -0.082)], [0.0095, 0.002], bone("#b5a47a", "#cbbd92"), (4, 2), (10, 8))
        u = u.add(t) if u else t
    out.append(u.on("head").set(name="teeth"))
    out.append(ball(0.036, 5, 10, lambda c: plain(c, "#1a0d10", 0.6, edgy=0.1, dirt=0.2)).scale(2.0, 1.0, 0.7).move(*(o + (0.05, 0, -0.045))).on("head").set(name="maw", dens=0.3))
    for y0, l in ((0.045, 1.0), (0.062, 0.7)):
        out += both(spur([o + (-0.02, y0 * 0.6, 0.03), o + V(-0.10, y0 + 0.02, 0.07), o + V(-0.05 - 0.16 * l, y0 + 0.05, 0.07)], [0.03, 0.02, 0.002], bone(), (6, 4)).on("head").set(name="horn", dens=0.9))
    for g in [p for p in out if p.bone != "chest"]:                               # a size too large
        g.twin = None
        for x in (g.lo, g.hi):
            x.v = (x.v - HEAD) * 1.18 + HEAD
    return out


def lure():
    pts = np.array(ROD, float)

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 41)) - p, axis=1)) / 40 for p in P])
        a, b = 1 - smooth((t - 0.04) / 0.2), smooth((t - 0.45) / 0.3)
        return {"chest": a, "rod1": (1 - a) * (1 - b), "rod2": (1 - a) * b}

    def cane(c):
        t = np.clip(c.q[:, 0] / 1.1, 0, 1)
        return plain(c, mix(np.tile(rgb("#3a1d78"), (c.n, 1)), np.tile(rgb("#7c45d0"), (c.n, 1)), step(0.1, 0.9, t)), 0.5, edge="#b48cf0", edgy=0.5)
    out = [limb(pts, [0.046, 0.040, 0.034, 0.028, 0.021, 0.014], (5, 14), (30, 150), cane, up=(0, 1, 0)).on(who).set(name="rod", dens=1.0, reach=0.02, soft=75)]
    out.append(limb([pts[-1], (pts[-1] + LURE) / 2 + (0.012, 0, 0.01), LURE + (0, 0, 0.03)], [0.013, 0.008, 0.009], (4, 3), (16, 20), cane).on("bud").set(name="thread", dens=0.7, ghost=True))
    lamp = lathe([(-0.085, 0.0), (-0.060, 0.044), (-0.012, 0.066), (0.034, 0.046), (0.062, 0.0)], 7, 30, ember("#fff4ff", "#9a3dff", 1.0, by=lambda c: 0.45 + 0.55 * step(LURE[2] + 0.06, LURE[2] - 0.045, c.P[:, 2])), 0.0, "z")
    out.append(lamp.move(*LURE).on("bud").set(name="lamp", dens=1.0, soft=80, ghost=True))
    return out


def winding(c):
    """The owner's colour: a sheet wound round the loins that runs out into three long tails."""
    def edge(c, d):
        f = step(0.03, 0.0, -c.q[:, 0] + 0.012 * (c.noise(0.016, 2, 133) - 0.5)) * (c.q[:, 1] < 50)
        d["col"] = np.clip(d["col"] * 1.6, 0, 1) * (1 - 0.5 * f)[:, None]
        return d
    a = lambda P: np.arctan2(P[:, 1], P[:, 2] - 0.44)
    tear = lambda P: 0.05 * np.abs(((a(P) * 2.2 + 0.4) % 2) - 1) + 0.05 * (noise(P, 0.05, 2, 73) - 0.5)
    reg = lambda P: np.maximum.reduce([P[:, 0] + 0.02 + 1.5 * tear(P), 0.32 + 1.2 * tear(P) - P[:, 2], -0.42 - P[:, 0], np.abs(P[:, 1]) - 0.19])
    wrap = lambda P: -0.009 * (1 - 2 * np.abs(np.sin(P[:, 0] * 44 + 2.2 * np.sin(a(P)) + 3 * noise(P, 0.15, 1, 74))) ** 0.7)
    out = [drape(c, 0.02, reg, 620, 0.0065, shroud(team=1.0, stripe=edge), folds=wrap, reach=0.026, soft=60, inner=0.02, q=lambda P: np.column_stack([reg(P), P[:, 0], P[:, 1]]))]
    out[0].bone = c.bind(0.03, ("hips", "chest", "thigh.L", "thigh.R"))
    out[0].set(name="winding")

    def tail(y0, y1, long, wide, lift, ph):
        def fn(u, v):
            s = (u - 0.5) * 2
            w = wide * (1 - 0.35 * v) * (1 + 0.12 * np.cos(v * 9 + ph))
            tip = 1 - 0.10 * np.abs(s) - 0.05 * np.cos(s * 7)
            return np.stack([-0.36 - long * v * tip, y0 + (y1 - y0) * v + s * w * 0.95 + 0.02 * np.sin(v * 7 + ph), 0.485 + lift * np.sin(math.pi * v * 0.9) - 0.10 * v * v + 0.018 * np.cos(s * 3 + v * 6 + ph)], -1)

        def who(P):
            t = np.clip((-0.36 - P[:, 0]) / long, 0, 1) * 3
            a, b = 1 - smooth(t - 0.6), smooth(t - 1.5)
            h = 1 - smooth(t / 0.35)
            return {"hips": h, "tail1": (1 - h) * a, "tail2": (1 - h) * (1 - a) * (1 - b), "tail3": (1 - h) * (1 - a) * b}
        flat = lambda c, d: {**d, "col": np.clip(d["col"] * 1.6, 0, 1) * (1 - 0.45 * step(0.03, 0.0, wide * 0.95 - np.abs(c.q[:, 0])))[:, None]}
        return sheet(fn, (4, 9), (40, 110), 0.008, shroud(team=1.0, stripe=flat), bump=lambda u, v: 0.004 * np.sin(u * 14 + v * 5)).on(who)
    out += [tail(0.0, 0.03, 0.44, 0.075, 0.05, 0.0).set(name="tail", dens=0.9), tail(0.05, 0.14, 0.36, 0.050, 0.02, 2.0).set(name="tail 2", dens=0.8), tail(-0.055, -0.13, 0.32, 0.050, 0.03, 4.0).set(name="tail 3", dens=0.8)]
    return out


def runner(textures=True):
    m = Model("runner", "blight")
    b = m.bone
    b("hips", (-0.24, 0, 0.46))
    b("chest", (-0.05, 0, 0.5), "hips")
    b("head", HEAD, "chest")
    b("jaw", JAW, "head")
    b("arm.L", SH, "chest")
    b("fore.L", EL, "arm.L")
    b("hand.L", WR, "fore.L")
    b("tip", (0.55, 0, 0.55), "head")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    b("tail1", (-0.36, 0, 0.485), "hips")
    b("tail2", (-0.51, 0, 0.5), "tail1")
    b("tail3", (-0.66, 0, 0.47), "tail2")
    b("rod1", ROD[0], "chest")
    b("rod2", ROD[3], "rod1")
    b("bud", ROD[5], "rod2")
    c = body()
    m.add(flesh(c), sail(), head(), lure(), winding(c))
    import runner_moves
    runner_moves.clips(m)
    m.build(textures)
    return m
