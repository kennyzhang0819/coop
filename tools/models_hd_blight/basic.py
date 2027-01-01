"""The Shambler: a corpse that hangs from what grows out of it. The growth roots in its back, arches over the head and
lets a light dangle before the face. Three looks from one body: basic (the drowned), basic_2 (the hanged), basic_3 (the split)."""
import math

import numpy as np

from blight_sculpt import *
from blight_skins import *
from model import *
from paint import lay, mix, rgb, step
from shapes import *

V = lambda *a: np.array(a, float)
HIP, KNEE, ANKLE = V(0.0, 0.085, 0.45), V(0.045, 0.105, 0.26), V(-0.025, 0.115, 0.08)
SH, EL, WR = V(0.03, 0.185, 0.775), V(0.0, 0.29, 0.60), V(0.16, 0.30, 0.50)
HEAD = V(0.13, 0, 0.86)
STALK = [(-0.07, 0, 0.70), (-0.21, 0.0, 0.86), (-0.26, 0.01, 1.07), (-0.11, 0.03, 1.27), (0.15, 0.06, 1.31), (0.35, 0.08, 1.18)]
BUD = V(0.42, 0.08, 0.92)                          # low before his chin, so that from above one sees his face beside it
# how it stands over each: arched, reared high and leaning, broken so that the light hangs at his shoulder
ARCHES = [(STALK, BUD),
          ([(-0.07, 0, 0.70), (-0.17, 0.02, 0.88), (-0.20, 0.06, 1.12), (-0.12, 0.11, 1.34), (0.07, 0.15, 1.45), (0.24, 0.16, 1.38)], V(0.30, 0.17, 1.20)),
          ([(-0.07, 0, 0.70), (-0.23, -0.02, 0.84), (-0.31, -0.05, 1.02), (-0.25, -0.10, 1.17), (-0.12, -0.20, 1.10), (-0.01, -0.29, 0.97)], V(0.06, -0.32, 0.79))]
CORD = timber("#3b2a1f")

LOOKS = [
    dict(hide=("#6b7a48", "#34422f", "#a3a56c"), sick=0.2, lean=1.0, limp="R", stump=False, curl=0.0, seed=1),
    dict(hide=("#6f7550", "#3a4034", "#a7a279"), sick=0.17, lean=0.6, limp="L", stump=False, curl=0.05, seed=2),
    dict(hide=("#5d6f4c", "#2c3b30", "#929b69"), sick=0.24, lean=1.3, limp="R", stump=True, curl=-0.05, seed=3)]


def body(k):
    look = LOOKS[k]
    c = Clay()
    c.ball((-0.01, 0, 0.47), (0.085, 0.12, 0.075), "hips", 0.04)
    c.tube([(-0.01, 0, 0.47), (-0.02, 0, 0.58), (0.0, 0, 0.66)], [0.082, 0.066, 0.085], "chest", 0.04)
    c.ball((0.01, 0, 0.72), (0.115, 0.155, 0.115), "chest", 0.05)
    c.both("tube", [(-0.02, 0.05, 0.825), (0.02, 0.15, 0.805), SH + (0, 0.01, 0)], [0.05, 0.055, 0.058], "chest", 0.03)
    for j, z in enumerate((0.70, 0.645, 0.595)):                                 # ribs over nothing
        w = 0.142 - 0.022 * j
        c.both("tube", [(-0.06, w - 0.02, z + 0.04), (0.03, w + 0.006, z + 0.015), (0.10 - 0.012 * j, 0.05, z - 0.01)], [0.012, 0.016, 0.013], "chest", 0.012, fine=8)
    for z, x in ((0.52, -0.085), (0.57, -0.085), (0.62, -0.09)):
        c.ball((x, 0, z), (0.026, 0.02, 0.018), "chest", 0.015)
    c.tube([(-0.02, 0, 0.80), (0.05, 0, 0.845), (0.12, 0, 0.87)], [0.062, 0.05, 0.045], "chest", 0.03)
    c.both("ball", SH, 0.062, "arm.L", 0.03)
    c.both("tube", [SH, (SH + EL) / 2 + (0.008, 0, 0), EL], [0.052, 0.046, 0.034], "arm.L", 0.02)
    c.both("ball", EL, 0.038, "fore.L", 0.018)
    sides = (1,) if look["stump"] else (1, -1)
    for q in (1, -1):
        s, m = ("L", V(1, 1, 1)) if q > 0 else ("R", V(1, -1, 1))
        if q in sides:
            c.tube([EL * m, (EL * 0.6 + WR * 0.4 + (0, 0, 0.006)) * m, WR * m], [0.036, 0.046, 0.027], f"fore.{s}", 0.02)
            palm = WR + (0.05, 0, -0.022)
            c.tube([WR * m, palm * m], [0.03, 0.036], f"hand.{s}", 0.015, flat=((0.4, 0, 0.9), 0.7))
        else:                                                                       # that arm ends in its own bones
            c.tube([EL * m, (EL * 0.62 + WR * 0.38) * m], [0.038, 0.044], f"fore.{s}", 0.02)
    c.both("tube", [HIP + (0, 0, 0.02), (0.03, 0.1, 0.36), KNEE], [0.068, 0.058, 0.043], "thigh.L", 0.03)
    c.both("ball", KNEE + (0.008, 0, 0), 0.044, "shin.L", 0.018)
    c.both("tube", [KNEE, (-0.01, 0.112, 0.18), ANKLE], [0.04, 0.047, 0.032], "shin.L", 0.02)
    c.both("tube", [KNEE + (0.030, 0, -0.02), (0.028, 0.110, 0.18), ANKLE + (0.022, 0, 0.02)], [0.016, 0.0135, 0.012], "shin.L", 0.008)            # shinbone, kneecap, calf
    c.both("ball", KNEE + (0.036, 0, 0.004), (0.017, 0.024, 0.027), "shin.L", 0.01)
    c.both("tube", [KNEE + (-0.03, 0, -0.01), (-0.045, 0.114, 0.195), ANKLE + (-0.022, 0, 0.03)], [0.02, 0.027, 0.011], "shin.L", 0.012)
    c.both("ball", ANKLE + (0.0, 0.026, -0.008), 0.017, "foot.L", 0.008)
    c.both("ball", ANKLE + (0.0, -0.026, -0.004), 0.017, "foot.L", 0.008)
    c.both("ball", (-0.048, 0.115, 0.027), (0.030, 0.028, 0.027), "foot.L", 0.014)
    c.both("tube", [ANKLE + (0.0, 0, -0.015), (0.03, 0.119, 0.047), (0.062, 0.122, 0.030)], [0.030, 0.027, 0.026], "foot.L", 0.016)
    for y0, y1, x in ((0.103, 0.088, 0.118), (0.122, 0.124, 0.134), (0.139, 0.160, 0.112)):                  # toes long as fingers
        c.both("tube", [(0.045, y0, 0.036), (0.085, (y0 + y1) / 2, 0.031), (x, y1, 0.018)], [0.0175, 0.0185, 0.0145], "foot.L", 0.008, fine=6)
    c.field(lambda P: P[:, 2] - 0.002, (-0.2, -0.3, -0.1), (0.25, 0.3, 0.002), None, 0.004, True)
    c.ball((-0.10, 0.0, 0.735), (0.045, 0.05, 0.085), None, 0.03, cut=True)       # where it broke out
    c.dent = lambda P: -0.012 * (noise(P, 0.08, 2, 50 + k) - 0.5)
    return c


def flesh(c, k):
    look = LOOKS[k]
    base, dark, pale = look["hide"]
    sick = [((-0.09, 0, 0.78), look["sick"]), ((-0.05, 0.06, 0.84), look["sick"] * 0.7)]
    wounds = [((0.09, -0.06, 0.66), 0.04), ((0.05, 0.15, 0.36), 0.035)] if k != 1 else [((0.02, -0.29, 0.62), 0.035)]
    wounds = wounds + [((0.125, 0, 0.87), 0.03)]                                 # what shows once the head is off
    if look["stump"]:
        wounds.append((tuple((EL * 0.6 + WR * 0.4) * (1, -1, 1)), 0.05))
    rough = lambda P, N: 0.005 * (noise(P, 0.03, 3, 53 + k) - 0.5) - 0.005 * step(0.9, 1, 1 - np.abs(2 * noise(P, 0.07, 2, 56 + k) - 1)) * step(0.45, 0.7, noise(P, 0.2, 2, 60))
    p = mould(c, 1700, 0.0068, hide(base, dark, pale, wounds=wounds, sick=sick, under=(0.03, 0.55), size=0.8, veins=0.4, fold=0.2), rough=rough, reach=0.022, bind=0.018)
    out = [p.set(name="flesh")]
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        if q < 0 and look["stump"]:
            a, b = (EL * 0.6 + WR * 0.4) * m, (WR * 1.0 + V(0.12, -0.02, -0.03)) * m
            d = norm(b - a)
            out.append(spur([a - d * 0.05, (a + b) / 2 + (0, 0, 0.02), b], [0.026, 0.021, 0.003], bone(), (5, 3)).on("fore.R").set(name="spike"))
            out.append(spur([a + (0, 0.022, -0.02) - d * 0.03, (a + b) / 2 + (-0.01, 0.018, -0.018)], [0.016, 0.005], bone(), (4, 2)).on("fore.R").set(name="splinter"))
            continue
        palm = WR + (0.05, 0, -0.022)
        for y, l in ((0.026, 0.95), (0.0, 1.1), (-0.026, 1.0)):                      # three long fingers, bone at the ends
            f = spur([(palm + (0.012, y, 0.0)) * m, (palm + V(0.075, y * 1.7, 0.012) * l) * m, (palm + V(0.135, y * 2.0, -0.03) * l) * m, (palm + V(0.155, y * 1.9, -0.085) * l) * m],
                     [0.018, 0.0155, 0.0125, 0.002], _finger(base, dark), (4, 4), (18, 40))
            out.append(f.on(f"hand.{s}").set(name="finger"))
        f = spur([(palm + (-0.02, -0.025, 0)) * m, (palm + (0.03, -0.06, -0.015)) * m, (palm + (0.065, -0.055, -0.06)) * m], [0.017, 0.013, 0.002], _finger(base, dark), (4, 3), (18, 30))
        out.append(f.on(f"hand.{s}").set(name="thumb"))
    for y, x in ((0.088, 0.118), (0.124, 0.134), (0.160, 0.112)):
        out += both(spur([(x - 0.012, y, 0.020), (x + 0.022, y * 1.02, 0.021), (x + 0.045, y * 1.03, 0.003)], [0.0145, 0.0115, 0.002], _finger(base, dark), (4, 2), (12, 16)).on("foot.L").set(name="toe"))
    return out


def _finger(base, dark):
    """Hide that gives way to bone toward the tip."""
    a, b = hide(base, dark, size=0.4), bone()

    def skin(c):
        t = c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6)
        return lay(a(c), b(c), step(0.52, 0.62, t + 0.12 * (c.noise(0.02, 2, 5) - 0.5)))
    return skin


def stalk(c, k):
    look = LOOKS[k]
    pts, bud = np.array(ARCHES[k][0], float), ARCHES[k][1]
    out = []

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 41)) - p, axis=1)) / 40 for p in P])
        a, b = 1 - smooth((t - 0.06) / 0.22), smooth((t - 0.45) / 0.3)
        return {"chest": a, "stalk1": (1 - a) * (1 - b), "stalk2": (1 - a) * b}

    def bark(c):
        t = np.clip(c.q[:, 0] / 0.85, 0, 1)
        n = c.noise(0.05, 3, 141)
        ring = np.abs(np.sin(c.q[:, 0] * 58 + 3 * n))
        d = plain(c, mix(np.tile(rgb("#3a2060"), (c.n, 1)), np.tile(rgb("#8046d6"), (c.n, 1)), step(0.1, 0.9, t + 0.4 * (n - 0.5))), 0.42, 0.0, 0.0, edge="#c79cf4", edgy=0.8, dirt=0.3)
        d["h"] -= 0.004 * step(0.35, 0.0, ring)
        fibre = noise(np.column_stack([c.q[:, 0] * 0.12, c.q[:, 1], 0 * t]), 0.012, 3, 143)
        d["col"] = d["col"] * (0.5 + 0.32 * ring + 0.45 * fibre)[:, None]
        d["h"] += 0.005 * (fibre - 0.5)
        scab = step(0.58, 0.68, c.noise(0.07, 3, 144) + 0.25 * (0.5 - t))            # old hide still clings to it
        d["col"] = mix(d["col"], np.tile(rgb("#4b4a38"), (c.n, 1)), scab * 0.75)
        d["h"] += 0.003 * scab
        d["emit"] = (0.07 + 0.25 * step(0.3, 0.0, ring) * t) * (1 - scab)
        return d
    arch = limb(pts, [0.060, 0.053, 0.046, 0.039, 0.032, 0.022], (6, 14), (40, 160), bark, up=(0, 1, 0), bump=lambda u, v: 0.006 * np.cos(TAU * u * 3 + v * 12))
    out.append(arch.on(who).set(name="arch", dens=1.0, reach=0.025, soft=75))
    # thorns along its back
    for t, l in ((0.22, 0.17), (0.42, 0.2), (0.62, 0.15)):
        a, b = spline(pts, np.array([t]))[0], spline(pts, np.array([t + 0.02]))[0]
        d = norm(b - a)
        nrm = norm(np.cross(np.cross(d, V(-0.6, 0, 1)), d))
        nrm = nrm if nrm @ V(-1, 0, 0.6) > 0 else -nrm
        out.append(crystal(a, nrm + d * 0.45, l, 0.036, 4, int(t * 100) + k, 0.6, growth(), 0, 0.03).on("stalk1" if t < 0.6 else "stalk2").set(name="thorn", dens=0.7))
    for i, (at, d, l, r) in enumerate((((-0.09, 0.055, 0.79), (-0.7, 0.7, 0.9), 0.21, 0.045), ((-0.09, -0.06, 0.77), (-0.8, -0.8, 0.6), 0.25, 0.048), ((-0.1, 0.03, 0.66), (-1, 0.5, 0.0), 0.13, 0.035))):
        out.append(crystal(at, d, l, r, 5, i + 9 * k, 0.35, growth(), 0.05, 0.05).on("chest").set(name="splinter", dens=0.8))
    if k == 2:                                                                     # where it snapped
        for i, d in enumerate(((-0.6, -0.2, 1), (0.1, -0.5, 1), (-0.9, 0.5, 0.5))):
            out.append(crystal(pts[3], d, 0.15 - 0.03 * i, 0.03, 4, 60 + i, 0.6, growth(), 0, 0.03).on("stalk1").set(name="stump splinter", dens=0.7))
    # the light
    e = pts[-1]
    at = bud
    out.append(limb([e, (e + at) / 2 + (0.02, 0, 0.02), at + (0, 0, 0.05)], [0.022, 0.013, 0.014], (4, 3), (20, 24), bark).on("bud").set(name="thread", dens=0.7, ghost=True))
    lamp = lathe([(-0.105, 0.0), (-0.075, 0.052), (-0.018, 0.08), (0.04, 0.056), (0.075, 0.0)], 7, 30, ember("#fff4ff", "#9a3dff", 1.0, by=lambda c: 0.45 + 0.55 * step(bud[2] + 0.07, bud[2] - 0.05, c.P[:, 2]) + 0.25 * (c.noise(0.05, 2, 77) - 0.5)), 0.0, "z")
    out.append(lamp.move(*at).on("bud").set(name="lamp", dens=1.0, soft=80, ghost=True))
    for i in range(3):
        a = TAU * i / 3 + 0.4
        o = V(math.cos(a), math.sin(a), 0)
        out.append(spur([at + (0, 0, 0.08), at + o * 0.092 + (0, 0, 0.025), at + o * 0.09 + (0, 0, -0.07), at + o * 0.115 + (0, 0, -0.14)], [0.022, 0.027, 0.018, 0.003], growth(glow=0.4), (4, 3), (14, 24)).on("bud").set(name="sepal", dens=0.7, ghost=True))
    return out


def head(k):
    c = Clay()
    o = V(0.175, 0, 0.915)
    c.ball(o + (-0.01, 0, 0.025), (0.108, 0.088, 0.092), "head", 0.03)
    c.ball(o + (-0.055, 0, 0.0), (0.08, 0.075, 0.08), "head", 0.03)
    c.tube([o + (0.052, -0.075, 0.045), o + (0.095, 0, 0.03), o + (0.052, 0.075, 0.045)], [0.021, 0.025, 0.021], "head", 0.014)
    c.both("tube", [o + (0.088, 0.052, -0.022), o + (0.03, 0.08, -0.028), o + (-0.03, 0.075, -0.015)], [0.018, 0.019, 0.014], "head", 0.014)
    c.ball(o + (0.07, 0, -0.05), (0.045, 0.05, 0.035), "head", 0.02)
    c.both("ball", o + (0.098, 0.038, 0.003), (0.04, 0.029, 0.025), None, 0.012, cut=True)
    c.ball(o + (0.115, 0, -0.022), (0.02, 0.014, 0.02), None, 0.01, cut=True)
    if k == 2:                                                                     # his skull has split, and it grows there too
        c.tube([o + (0.07, 0.01, 0.13), o + (-0.02, 0.0, 0.135), o + (-0.12, 0.0, 0.08)], [0.012, 0.03, 0.02], None, 0.02, cut=True)
    base, dark, pale = LOOKS[k]["hide"]
    b = bone("#b3a57f", "#c8bb93", "#7a694c")

    def bare(c, d):
        t = step(-0.003, 0.003, (c.P[:, 1] * (-1 if k == 0 else 1) - 0.012 + 0.05 * (noise(c.P, 0.04, 3, 67 + k) - 0.5))) * step(o[2] - 0.05, o[2] - 0.02, c.P[:, 2])
        s = lay(d, b(c), t)
        dd = np.linalg.norm((np.column_stack([c.P[:, 0], np.abs(c.P[:, 1]), c.P[:, 2]]) - (o + (0.09, 0.038, 0.003))) / (0.05, 0.03, 0.026), axis=1)
        s["col"] = mix(s["col"], np.tile(rgb("#120c10"), (c.n, 1)), step(1.25, 0.8, dd) * 0.92)
        return s
    skin = hide(base, dark, pale, size=0.38, team=bare, rot=0.6)
    light = tuple(int(x * 255) for x in np.clip(rgb(base) * 1.25, 0, 1))
    skin = hide("#%02x%02x%02x" % light, base, pale, size=0.7, team=bare, rot=0.6, fold=0.2, wounds=[((0.10, 0, 0.86), 0.028)])
    p = mould(c, 560, 0.0048, skin, rough=lambda P, N: 0.004 * (noise(P, 0.022, 3, 63) - 0.5), reach=0.016).on("head").set(name="head", dens=1.35)
    out = [p]
    if k != 1:
        eye = ball(0.0125, 8, 20, ember("#ffb070", "#ff2408", 1.0, by=lambda c: step(0.55, 0.98, c.N[:, 0] * 0.8 + c.N[:, 2] * 0.45)))
        out += both(eye.scale(0.8, 1.45, 0.62).rot("x", 24).move(*(o + (0.082, 0.04, 0.004))).on("head").set(name="eye", dens=2.6))
    out.append(spur([(0.075, 0, 0.848), (0.125, 0, 0.873), (0.165, 0, 0.89)], [0.021, 0.02, 0.014], bone(), (5, 2)).on("chest").set(name="neck bone", dens=0.6))
    j = Clay()
    j.both("tube", [o + (-0.02, 0.07, -0.035), o + (0.01, 0.074, -0.085), o + (0.075, 0.05, -0.115), o + (0.11, 0.0, -0.115)], [0.018, 0.024, 0.024, 0.025], "jaw", 0.014, fine=9)
    q = mould(j, 170, 0.0055, hide(base, dark, pale, size=0.7, fold=0.2), reach=0.016).on("jaw").set(name="jaw", dens=1.1)
    for y in (-0.036, -0.012, 0.014, 0.038):
        q.add(spur([(o[0] + 0.112 - 6 * y * y, y, o[2] - 0.108), (o[0] + 0.118 - 6 * y * y, y, o[2] - 0.062 - 0.3 * abs(y))], [0.0095, 0.004], bone("#b5a47a", "#cbbd92"), (4, 2), (10, 8)))
    out.append(q)
    u = None
    for y in (-0.028, 0.0, 0.029):
        t = spur([(o[0] + 0.105 - 6 * y * y, y, o[2] - 0.055), (o[0] + 0.112 - 6 * y * y, y, o[2] - 0.098)], [0.0095, 0.003], bone("#b5a47a", "#cbbd92"), (4, 2), (10, 8))
        u = u.add(t) if u else t
    out.append(u.on("head").set(name="teeth"))
    out.append(ball(0.048, 5, 10, lambda c: plain(c, "#1a0d10", 0.6, edgy=0.1, dirt=0.2)).scale(1.2, 1.1, 0.8).move(*(o + (0.04, 0, -0.06))).on("head").set(name="maw", dens=0.3))
    return out, c, o


def worn(c, k):
    """What makes three of one: hair and shawl, sack and noose, split skull and mantle. The owner's colour is on every back."""
    out = []
    heads, hc, o = head(k)
    out += heads

    def edge(c, d):
        f = step(0.035, 0.0, -c.q[:, 0] + 0.014 * (c.noise(0.016, 2, 133) - 0.5))
        d["col"] = np.clip(d["col"] * 1.75, 0, 1) * (1 - 0.55 * f)[:, None]
        return d

    def cloth_on(clay, over, region, tris, folds, col="#5a5247", team=1.0, h=0.0062, bones=None, **kw):
        p = drape(clay, over, region, tris, h, shroud(col, team, edge), folds=folds, reach=0.026, soft=60, inner=0.02, q=lambda P: np.column_stack([region(P), P[:, 0], P[:, 1]]), **kw)
        if bones:
            p.bone = clay.bind(0.03, bones)
        return p
    tear = lambda P, n, s: 0.035 * np.abs(((np.arctan2(P[:, 1], P[:, 0] + 0.01) * n + s) % 2) - 1) + 0.05 * (noise(P, 0.06, 2, 73 + k) - 0.5)
    pleat = lambda P: -0.009 * (1 - 2 * np.abs(np.sin(np.arctan2(P[:, 1], P[:, 0] + 0.01) * 5 + 3 * noise(P, 0.2, 1, 75 + k))) ** 0.7) * np.clip((0.86 - P[:, 2]) * 8, 0.1, 1)

    def hole(P):          # the growth has torn its way through
        return 0.082 - np.linalg.norm((P - (-0.12, 0, 0.75)) * (0.6, 1, 0.8), axis=1)
    if k == 0:       # a shawl over both shoulders, hair hanging in ropes
        low = lambda P: 0.55 + 0.05 * np.sign(P[:, 1]) + 1.7 * tear(P, 2.2, 0.3)
        out.append(cloth_on(c, 0.036, lambda P: np.maximum.reduce([low(P) - P[:, 2], P[:, 2] - 0.862, hole(P), np.abs(P[:, 1]) - 0.285 + 0.6 * tear(P, 5, 0)]), 620, pleat, bones=("chest", "arm.L", "arm.R")).set(name="shawl"))
        hair = lambda P: np.maximum(0.90 + 0.25 * np.clip(P[:, 0] - o[0] + 0.02, 0, 1) - P[:, 2] + 0.9 * tear(P - (o[0], 0, 0), 3, 0), P[:, 0] - o[0] - 0.055)
        p = drape(hc, 0.012, hair, 260, 0.0055, _hair(), folds=lambda P: -0.010 * (1 - 2 * np.abs(np.sin(np.arctan2(P[:, 1], P[:, 0] - o[0] + 0.02) * 7))), reach=0.02, inner=0.02)
        out.append(p.on("head").set(name="hair", dens=1.1))
        for i, (a, l) in enumerate(((62, 0.17), (105, 0.2), (150, 0.17), (205, 0.2), (250, 0.19), (292, 0.14))):
            r = math.radians(a)
            x, y = o[0] - 0.025 + 0.085 * math.cos(r), 0.088 * math.sin(r)
            out.append(limb([(x * 0.9 + 0.015, y * 0.7, o[2] + 0.07), (x + 0.012 * math.cos(r), y * 1.12, o[2] - 0.0), (x + 0.02 * math.cos(r), y * 1.3, o[2] + 0.02 - l)], [(0.02, 0.012), (0.022, 0.012), (0.005, 0.004)], (4, 4), (18, 30), _hair()).on("head").set(name="lock", dens=0.7))
    elif k == 1:     # the hanged: a sack over the head, the rope still round the neck, a long tunic
        reg = lambda P: np.maximum.reduce([0.38 + 2.0 * tear(P, 2.6, 0.9) - P[:, 2], P[:, 2] - 0.85, hole(P), np.abs(P[:, 1]) - 0.225 + 0.5 * tear(P, 5, 0)])
        body_only = Clay()
        body_only.vols = [v for v in c.vols if v.bone in ("hips", "chest", "arm.L", "arm.R", "thigh.L", "thigh.R", None)]
        out.append(cloth_on(body_only, 0.032, reg, 760, pleat, bones=("hips", "chest", "arm.L", "arm.R", "thigh.L", "thigh.R")).set(name="tunic", dens=0.95))
        sack = Clay()
        sack.vols = [v for v in hc.vols if not v.cut]
        sack.ball(o + (0.035, 0, -0.05), (0.09, 0.075, 0.07), "head", 0.04)
        sack.tube([o + (-0.05, 0, 0.04), o + (-0.11, 0.03, 0.075), o + (-0.17, 0.05, 0.03)], [0.075, 0.045, 0.02], "head", 0.04)          # its corner stands up behind

        def eyes(c, d):
            e = np.linalg.norm((np.column_stack([c.P[:, 1] - np.sign(c.P[:, 1]) * 0.043, c.P[:, 2] - o[2] - 0.004 - 0.25 * np.abs(c.P[:, 1])])) / (0.036, 0.027), axis=1) + 9 * (c.P[:, 0] < o[0] + 0.03)
            h = step(1.15, 0.95, e)
            d["col"] = mix(d["col"], np.tile(rgb("#120b0c"), (c.n, 1)), h)
            g = step(0.62, 0.42, e)
            d["col"] = mix(d["col"], mix(np.tile(rgb("#ff2408"), (c.n, 1)), np.tile(rgb("#ffb070"), (c.n, 1)), step(0.4, 0.1, e)), g)
            d["emit"] = np.where(g > 0.4, 1.0, 0.0)
            d["team"] = d["team"] * (1 - h)
            soil = step(0.35, 0.75, noise(c.P, 0.07, 4, 171))                      # earth has come through
            d["col"] = d["col"] * (1 - (0.20 + 0.38 * soil) * (1 - g))[:, None]
            d["h"] += 0.004 * (noise(c.P, 0.02, 3, 172, (1, 1, 2)) - 0.5)
            m = np.abs(c.P[:, 2] - o[2] + 0.055 + 0.3 * np.abs(c.P[:, 1])) + 9 * (np.abs(c.P[:, 1]) > 0.045) + 9 * (c.P[:, 0] < o[0] + 0.05)        # sewn shut
            s = np.maximum(step(0.006, 0.003, m), step(0.0045, 0.002, np.abs((c.P[:, 1] / 0.017) % 1 - 0.5) * 0.017) * (np.abs(m) < 0.017))
            d["col"] = mix(d["col"], np.tile(rgb("#2a1a14"), (c.n, 1)), s)
            d["h"] -= 0.003 * s
            return d
        rope_z = o[2] - 0.095
        p = drape(sack, 0.012, lambda P: rope_z - 0.03 + 0.4 * tear(P - (o[0] - 0.03, 0, 0), 4, 0) - P[:, 2], 420, 0.0055, shroud("#8f8779", 0.0, eyes), folds=lambda P: -0.008 * (1 - 2 * np.abs(np.sin(np.arctan2(P[:, 1], P[:, 0] - o[0] + 0.03) * 4 + 4 * noise(P, 0.12, 1, 79)))) * np.clip((o[2] + 0.05 - P[:, 2]) * 9, 0.15, 1), reach=0.024, inner=0.02)
        out = [q for q in out if q.name in ("tunic",)] + [p.on("head").set(name="sack", dens=1.3)]
        P, O = around(rope_z + 0.005, 0.072, 0.072, 12, o[0] - 0.045, 0, tilt=lambda a: 0.02 * math.cos(a))
        rope = _rope()
        out.append(strap(P + O * 0.006, O, 0.032, 0.02, rope, closed=True, lo=9, hi=70).on("chest").set(name="noose"))
        out.append(limb([(o[0] + 0.02, 0.055, rope_z), (0.2, 0.075, 0.74), (0.19, 0.085, 0.62), (0.18, 0.088, 0.53)], [0.014, 0.012, 0.012, 0.015], (4, 5), (18, 90), rope).on("rope").set(name="rope end", dens=0.8))
    else:            # a mantle over one shoulder, and the split skull with splinters in it
        reg = lambda P: np.maximum.reduce([0.5 + 0.55 * np.clip(P[:, 1] + 0.02, -0.02, 0.4) + 1.8 * tear(P, 2.4, 0.2) - P[:, 2], P[:, 2] - 0.862, hole(P), P[:, 1] - 0.27 + tear(P, 4, 0), -P[:, 1] - 0.285 + 0.6 * tear(P, 5, 0)])
        out.append(cloth_on(c, 0.036, reg, 620, pleat, bones=("chest", "arm.R", "arm.L")).set(name="mantle"))
        for i, (x, l, y) in enumerate(((0.03, 0.09, 0.3), (-0.03, 0.14, -0.25), (-0.085, 0.11, 0.2))):
            out.append(crystal(o + (x, 0, 0.09), (-0.45, y, 1), l, 0.023, 5, 40 + i, 0.4, growth(), 0, 0.03).on("head").set(name="skull splinter", dens=0.8))
    for p in out:
        if p.bone in ("head", "jaw"):
            for g in (p.lo, p.hi):
                g.v = (g.v - HEAD) * 1.17 + HEAD
    if k != 1:                                                                     # rags round the hips
        def skirt(u, v):
            a = TAU * u + (0.3 if k else -0.4)
            r = 1 + 0.32 * v
            z = 0.515 - (0.14 + 0.07 * np.abs(((u * 5.5) % 1) * 2 - 1) + 0.04 * np.cos(a * 2 + k)) * v
            f = 0.010 * v * np.cos(a * 9)
            return np.stack([-0.01 + (0.105 * r + f) * np.cos(a), (0.138 * r + f) * np.sin(a), z], -1)
        s = loft(skirt, (11, 3), (120, 40), shroud("#4a4038", 1.0, lambda c, d: {**d, "col": np.clip(d["col"] * 1.3, 0, 1)}), caps=(False, False), bump=lambda u, v: 0.005 * np.sin(u * 60) * v)
        out.append(s.on(lambda P: _skirt(P)).set(name="rags", dens=0.75))
    return out


def _skirt(P):
    d = np.clip((0.49 - P[:, 2]) / 0.12, 0, 1)
    l, r = d * 0.5 * np.clip(0.5 + P[:, 1] / 0.12, 0, 1), d * 0.5 * np.clip(0.5 - P[:, 1] / 0.12, 0, 1)
    return {"hips": 1 - l - r, "thigh.L": l, "thigh.R": r}


def _hair():
    def skin(c):
        n = noise(np.column_stack([np.arctan2(c.P[:, 1], c.P[:, 0] - 0.15) * 0.12, c.P[:, 2] * 0.08, 0 * c.P[:, 0]]), 0.009, 2, 151)
        d = plain(c, mix(np.tile(rgb("#1f1a26"), (c.n, 1)), np.tile(rgb("#5b5068"), (c.n, 1)), n), 0.6, 0.0, 0.0, edge="#9d8fb0", edgy=0.5, dirt=0.6)
        d["h"] += 0.004 * (n - 0.5)
        return d
    return skin


def _rope():
    def skin(c):
        t = np.abs(np.sin((c.q[:, 0] * 1.0 + c.q[:, 1] * 0.8) * 150))
        d = plain(c, np.tile(rgb("#8f7648"), (c.n, 1)) * (0.5 + 0.6 * t)[:, None], 0.9, edge="#cdb78a", edgy=0.4)
        d["h"] += 0.003 * t
        return d
    return skin


def basic(textures=True, k=0):
    m = Model(("basic", "basic_2", "basic_3")[k], "blight")
    b = m.bone
    b("hips", (0, 0, 0.47))
    b("chest", (-0.01, 0, 0.56), "hips")
    b("head", HEAD, "chest")
    b("jaw", (0.17, 0, 0.88), "head")
    b("stalk1", STALK[0], "chest")
    b("stalk2", ARCHES[k][0][3], "stalk1")
    b("bud", ARCHES[k][0][5], "stalk2")
    b("tip", ARCHES[k][1], "bud")
    b("arm.L", SH, "chest")
    b("fore.L", EL, "arm.L")
    b("hand.L", WR, "fore.L")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    if k == 1:
        b("rope", (0.185, 0.06, 0.8), "chest")
    c = body(k)
    m.add(flesh(c, k), stalk(c, k), worn(c, k))
    import basic_moves
    basic_moves.clips(m, k, LOOKS[k])
    m.build(textures)
    return m
