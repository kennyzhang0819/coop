"""The rest of the Humans. Soldiers share one body (Man) and differ in what they wear and carry: silhouette first."""
import math

from humans import CYAN, WHITE, gem, ring
from kit import *

ramp("skin", "#6b3528 #a4604a #d99871 #f0bd94 #ffe0bf")
ramp("cloth_dark", "#17161d #26242e #3d3a47 #565262 #857f90")
ramp("brass", "#4a2a12 #85541f #bd8636 #dcab55 #ffe09a")
ramp("snow", "#8c7f86 #bdb2ae #e8dfcf #faf5e6 #ffffff")
ramp("wood", "#33201a #57352a #845438 #ab7850 #d8ab78")
FIRE, HOT = "#ff7a1a", "#fff6c0"
RED, PINK = "#f0352f", "#ffd8c4"
VIOLET, LILAC = "#8a4af0", "#f0e2ff"


def block(at, size, r="mech", bevel=0.015, top=(1, 1), shift=(0, 0)):
    """A box round its own middle."""
    return box(*size, r, bevel, top, shift).move(at[0], at[1], at[2] - size[2] / 2)


def rod(a, b, r0, r1=None, r="mech", n=7, bevel=0.0):
    p = tube([a, b], [r0, r0 if r1 is None else r1], n, r, smooth=40)
    return p.bevel(bevel, 50) if bevel else p


def plume(at, d, length, r, hot=HOT, cold=FIRE, n=7):
    """A flame out of a nozzle at `at` along d."""
    p = lathe([(0, r * 0.75), (length * 0.2, r), (length * 0.6, r * 0.55), (length, 0)], n)
    return p.aim(d).move(*at).glow(hot, cold, at, length * 0.75)


class Man:
    """A soldier: legs, trunk, head and a pair of arms that hold one thing. Arms and weapon hang on `arms`, turned
    down while he stands and up when he aims."""

    def __init__(self, name, size=1.0, wide=1.0):
        self.m = m = Model(name, "humans")
        m.size = size
        w = self.w = wide
        m.bone("hips", (0, 0, 0.42))
        m.bone("chest", (0, 0, 0.52), "hips")
        m.bone("head", (0.02, 0, 0.8), "chest")
        m.bone("arms", (0.0, 0, 0.72), "chest")
        m.bone("back", (-0.14, 0, 0.74), "chest")
        m.bone("leg.L", (0, 0.1 * w, 0.42), "hips")
        m.bone("shin.L", (0.03, 0.11 * w, 0.24), "leg.L")
        m.info["stride"] = 1.26
        self.ready = (0, 16, 0)

    def legs(self, cloth="cloth", boot="leather", fat=1.0, plate=None):
        y = 0.105 * self.w
        self.m.add(both(
            tube([(0, y, 0.46), (0.03, y, 0.24), (0.03, y, 0.2)], [0.095 * fat, 0.088 * fat, 0.08 * fat], 7, cloth).set(lift=-0.05).on("leg.L"),
            tube([(0.03, y, 0.27), (0.01, y, 0.16), (0.0, y, 0.05)], [0.1 * fat, 0.088 * fat, 0.088 * fat], 7, boot).on("shin.L"),
            hull([(-0.1, y - 0.08 * fat, 0), (-0.1, y + 0.08 * fat, 0), (0.2, y - 0.07 * fat, 0), (0.2, y + 0.07 * fat, 0), (0.24, y, 0.02), (-0.09, y - 0.06 * fat, 0.12),
                  (-0.09, y + 0.06 * fat, 0.12), (0.1, y - 0.06 * fat, 0.14), (0.1, y + 0.06 * fat, 0.14), (0.2, y, 0.09)], boot, 0.018).set(lift=-0.06).on("shin.L")))
        if plate:
            self.m.add(both(hull([(0.08, y - 0.07 * fat, 0.33), (0.08, y + 0.07 * fat, 0.33), (0.16, y, 0.35), (0.09, y - 0.06 * fat, 0.14), (0.09, y + 0.06 * fat, 0.14), (0.15, y, 0.18)], plate, 0.014).on("shin.L")))

    def coat(self, r="cloth", chest="leather", skirt=0.3, belt="leather", fat=1.0):
        w = self.w * fat
        m = self.m
        m.add(tube([(0, 0, skirt), (0, 0, 0.44), (0, 0, 0.5)], [(0.23 * w, 0.2 * fat), (0.18 * w, 0.15 * fat), (0.17 * w, 0.14 * fat)], 8, r, smooth=30), bone="hips")
        m.add(tube([(0, 0, 0.45), (0, 0, 0.52)], [(0.19 * w, 0.165 * fat)] * 2, 8, belt, smooth=30).bevel(0.012), bone="hips")
        m.add(hull([(0.15 * fat, 0.1 * w, 0.51), (0.19 * fat, 0.0, 0.62), (0.17 * fat, 0.13 * w, 0.76), (0.1, 0.18 * w, 0.81), (-0.14 * fat, 0.12 * w, 0.5), (-0.16 * fat, 0.16 * w, 0.79), (0, 0.2 * w, 0.66)], chest, 0.02, both=True), bone="chest")

    def arm(self, side, hand, elbow, r="cloth", glove="leather", fat=1.0):
        """From the shoulder over the elbow to the hand, all in the pose of aiming."""
        s = (0.0, 0.2 * self.w * side, 0.74)
        k = np.array(hand, float)
        e = np.array(elbow, float)
        out = [tube([s, (np.array(s) + e) / 2, e], [0.088 * fat, 0.082 * fat, 0.072 * fat], 7, r),
               tube([e, e + (k - e) * 0.6, k], [0.07 * fat, 0.08 * fat, 0.066 * fat], 7, glove, smooth=30).bevel(0.01, 45),
               block(k, (0.11 * fat, 0.1 * fat, 0.11 * fat), glove, 0.022).set(lift=0.1)]
        self.m.add(out, bone="arms")

    def head(self, skin="skin", at=1.0, face=True):
        """A bare face: a round skull, a nose, two dark eyes under one brow line."""
        m = self.m
        m.add(hull([(0.15, 0.06, 0.84), (0.17, 0.1, 0.95), (0.16, 0.09, 1.08), (0.05, 0.15, 0.92), (0.03, 0.15, 1.08), (-0.1, 0.12, 0.9), (-0.12, 0.12, 1.08), (0.0, 0.08, 0.82), (0.05, 0.09, 1.16), (-0.08, 0.08, 1.15)], skin, 0.022, both=True), bone="head")
        m.add(hull([(0.16, 0.03, 0.96), (0.16, 0.02, 1.03), (0.235, 0.022, 0.955), (0.17, 0.03, 0.94)], skin, 0.008, both=True).set(lift=0.12), bone="head")
        if face:
            m.add(both(block((0.176, 0.062, 1.015), (0.02, 0.036, 0.06), "ink", 0)), bone="head")

    # How he moves
    def idle(self, t):
        b = wave(t)
        r = self.ready
        return {"chest": (0, 1.5 * b, 0), "hips": dict(p=(0, 0, -0.006 * (1 + b))), "head": (0, 0, 8 * wave(t, 1, 0.2)), "arms": (r[0], r[1] + 1.5 * wave(t, 1, -0.1), r[2]), "back": (0, 2 * wave(t, 1, -0.2), 0)}

    def walk(self, t, stride=42, lift=70, lean=12, sway=1.0):
        r = self.ready
        d = {"hips": dict(p=(0, 0, 0.035 * abs(wave(t, 1, 0.12)) - 0.015), r=(0, lean, 0)), "chest": (0, 3, 8 * sway * wave(t, 1, 0.25)), "head": (0, -lean, -8 * sway * wave(t, 1, 0.25)),
             "arms": (r[0], r[1] - 6 + 4 * wave(t, 2, 0.1), r[2] - 6 * wave(t, 1, 0.2)), "back": (0, 5 + 4 * wave(t, 2, -0.1), 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, stride, lift)
            d[f"leg.{s}"], d[f"shin.{s}"] = (0, a - lean, 0), (0, k, 0)
        return d

    def aim(self, kick=0.0, at=(0, 0, 0)):
        """Feet apart, weapon up; kick throws him back."""
        return {"chest": (0, -5 * kick, 0), "arms": dict(r=(at[0], at[1] - 7 * kick, at[2]), p=(-0.06 * kick, 0, 0)), "hips": dict(p=(-0.03 * kick, 0, -0.015)), "leg.L": (0, -17, 0), "shin.L": (0, 8, 0), "leg.R": (0, 17, 0), "head": (0, 3 * kick, 0), "back": (0, 4 * kick, 0)}

    def fall(self, t, low=0.17, way=-1):
        k = curve(t, (0, 0), (0.3, 0.2), (0.7, 1), (0.82, 0.94), (1, 1))
        return {"root": dict(r=(0, 86 * way * k, 0), p=(0.05 * way * k, 0, low * k)), "head": (0, 18 * k, 22 * k), "arms": (24 * k, -44 * k, 18 * k), "leg.L": (0, -34 * k, 0), "shin.L": (0, 60 * k, 0), "leg.R": (12 * k, 6 * k, 0)}

    def clips(self, attack, walk=0.4, **info):
        m = self.m
        m.clip("idle", 2.6, self.idle, True)
        m.clip("walk", walk, self.walk, True)
        m.clip("attack", attack[0], attack[1], **{"hit": 0.0, **info})
        m.clip("death", 0.9, self.fall)
        m.build()


def mechanic():
    a = Man("mechanic", 1.0)
    m = a.m
    m.bone("crane", (-0.27, 0.0, 0.98), "back")
    m.bone("claw", (-0.1, 0, 1.52), "crane")
    m.bone("spark", (0.62, -0.08, 0.6), "arms")
    m.bone("tip", (0.62, -0.08, 0.6), "arms")
    a.legs("cloth", "leather")
    a.coat("cloth", "cloth", 0.3)
    # Apron, straps, a pack as big as he is.
    m.add(slab([(0.16, 0.78), (0.215, 0.62), (0.2, 0.46), (0.25, 0.28), (0.21, 0.28), (0.15, 0.46)], 0.24, "leather", 0.012), bone="chest")
    m.add(hull([(-0.12, 0.17, 0.48), (-0.12, 0.2, 0.86), (-0.42, 0.16, 0.46), (-0.44, 0.19, 0.82), (-0.38, 0.13, 0.96), (-0.16, 0.13, 0.95), (-0.47, 0.1, 0.64)], "leather", 0.03, both=True), bone="back")
    m.add(rod((-0.28, -0.27, 0.99), (-0.28, 0.27, 0.99), 0.09, None, "cloth", 8, 0.015).team(), bone="back")
    m.add(both(tube([(-0.28, 0.1, 1.08), (-0.18, 0.1, 1.05), (-0.13, 0.1, 0.9)], [0.022] * 3, 4, "gold")), bone="back")
    m.add(both(block((-0.3, 0.215, 0.66), (0.17, 0.07, 0.2), "leather", 0.018).set(lift=-0.12)), bone="back")
    # Head: bare face under a brass cap with goggles.
    a.head()
    m.add(hull([(0.16, 0.12, 1.06), (0.04, 0.18, 1.04), (-0.14, 0.15, 0.98), (0.13, 0.08, 1.2), (0.0, 0.12, 1.25), (-0.13, 0.09, 1.2), (0.2, 0.0, 1.08)], "brass", 0.02, both=True), bone="head")
    m.add(slab([(0.17, 1.2), (0.0, 1.285), (-0.15, 1.22), (-0.17, 1.02), (-0.1, 1.05), (0.0, 1.2), (0.14, 1.14)], 0.09, bevel=0.012).team(), bone="head")
    m.add(both(lathe([(0, 0.062), (0.05, 0.055), (0.05, 0.04), (0.035, 0.0)], 8, "gold").aim((1, 0.25, 0.15)).move(0.145, 0.07, 1.115), gem((0.19, 0.082, 1.122), (0.025, 0.036, 0.036), (1, 0.25, 0.15))), bone="head")
    # The crane over his head: his mark in a crowd.
    m.add(rod((-0.29, 0, 0.95), (-0.42, 0, 1.36), 0.06, 0.052, "mech", 6, 0.01), rod((-0.42, 0, 1.36), (-0.1, 0, 1.56), 0.06, 0.05, "mech", 6, 0.01).set(lift=0.1),
          lathe([(-0.08, 0.05), (-0.05, 0.085), (0.05, 0.085), (0.08, 0.05)], 8, "gold", axis="y").move(-0.42, 0, 1.36), bone="crane")
    m.add(rod((-0.1, 0, 1.56), (0.12, 0, 1.55), 0.06, 0.075, "mech_dark", 6, 0.01), both(tube([(0.08, 0.05, 1.55), (0.2, 0.13, 1.54), (0.34, 0.07, 1.5)], [0.036, 0.038, 0.012], 5, "mech_pale")),
          gem((0.17, 0, 1.55), (0.09, 0.05, 0.05)), bone="claw")
    # Torch.
    m.add(tube([(0.12, -0.12, 0.62), (0.34, -0.1, 0.61), (0.36, -0.1, 0.61), (0.56, -0.08, 0.6)], [0.07, 0.085, 0.06, 0.1], 7, "mech", smooth=30).bevel(0.01, 45), ring((0.34, -0.1, 0.61), 0.1, 0.05, 7, hole=0.05), bone="arms")
    a.arm(-1, (0.24, -0.15, 0.58), (0.04, -0.29, 0.56))
    a.arm(1, (0.4, 0.02, 0.55), (0.16, 0.24, 0.56))
    m.add(lathe([(-0.05, 0.05), (0.05, 0.075), (0.2, 0)], 6).move(0.57, -0.08, 0.6).glow(WHITE, CYAN, (0.57, -0.08, 0.6), 0.17), bone="spark")

    idle = a.idle
    a.idle = lambda t: {**idle(t), "crane": (0, 4 * wave(t, 1, 0.1), 7 * wave(t, 1, 0.3)), "claw": (0, 5 * wave(t, 1, 0.2), 0), "spark": dict(s=0.5 + 0.12 * wave(t, 4))}
    walk = a.walk
    a.walk = lambda t: {**walk(t), "crane": (0, 6 + 5 * wave(t, 2, -0.1), 0), "spark": dict(s=0.5)}

    def hit(t):
        k = curve(t, (0, 0), (0.18, 1), (0.42, 0.75), (0.7, 0))
        return mix(a.aim(0), {"hips": dict(p=(0.09 * k, 0, 0)), "chest": (0, 10 * k, 12 * k), "arms": dict(r=(0, 6 - 6 * k, 0), p=(0.1 * k, 0, 0)), "crane": (0, 30 * k, 0), "claw": (0, 22 * k, 0), "spark": dict(s=0.5 + 1.1 * k)})

    def work(t):
        a1 = 0.5 + 0.5 * wave(t, 2)
        return mix(a.aim(0), {"chest": (0, 15 + 2 * wave(t, 2), 5 * wave(t)), "arms": (0, 14, 4 * wave(t, 2, 0.25)), "head": (0, 6, 4 * wave(t)), "crane": (0, 26 + 16 * a1, 12 * wave(t)), "claw": (0, 40 - 14 * a1, 0), "spark": dict(s=1.1 + 0.5 * wave(t, 7) * wave(t, 3))})
    m.clip("work", 1.6, work, True)
    a.clips((0.8, hit), hit=0.14)


def sapper():
    a = Man("sapper", 1.28, 1.35)
    m = a.m
    m.bone("tip", (0.66, 0, 0.62), "arms")
    a.ready = (0, 14, 0)
    a.legs("mech_dark", "mech_dark", 1.35, "mech")
    m.add(both(block((0.1, 0.14, 0.31), (0.12, 0.17, 0.045), "gold", 0.012).on("shin.L")))
    # Plate from the hips up; the shoulders are wider than all of him is tall in the leg.
    m.add(tube([(0, 0, 0.33), (0, 0, 0.44), (0, 0, 0.54)], [(0.29, 0.23), (0.27, 0.21), (0.25, 0.2)], 8, "mech_dark", smooth=30).bevel(0.015, 40), bone="hips")
    m.add(tube([(0, 0, 0.45), (0, 0, 0.51)], [(0.285, 0.23)] * 2, 8, "gold", smooth=30).bevel(0.01, 40), bone="hips")
    m.add(hull([(0.22, 0.12, 0.52), (0.29, 0.0, 0.66), (0.24, 0.18, 0.78), (0.12, 0.22, 0.88), (-0.2, 0.18, 0.5), (-0.24, 0.24, 0.84), (0.0, 0.28, 0.68)], "mech", 0.028, both=True), bone="chest")
    for q in (1, -1):
        m.add(hull([(0.2, 0.27, 0.66), (-0.22, 0.27, 0.66), (0.17, 0.5, 0.62), (-0.18, 0.52, 0.62), (0.19, 0.2, 0.9), (-0.2, 0.2, 0.92), (0.12, 0.42, 0.88), (-0.14, 0.43, 0.89), (0, 0.54, 0.72), (0, 0.3, 0.97)], "mech_pale", 0.03).scale(1, q, 1), bone="chest")
        m.add(hull([(0.13, 0.22, 0.93), (-0.14, 0.22, 0.95), (0.09, 0.46, 0.86), (-0.1, 0.47, 0.87), (0, 0.33, 1.0), (0.0, 0.52, 0.79), (0.06, 0.54, 0.76), (-0.06, 0.55, 0.76)], bevel=0.015).scale(1, q, 1).team(), bone="chest")
        m.add(hull([(0.2, 0.26, 0.645), (-0.22, 0.26, 0.645), (0.185, 0.51, 0.6), (-0.19, 0.53, 0.6), (0.2, 0.26, 0.69), (-0.22, 0.26, 0.69), (0.185, 0.51, 0.645), (-0.19, 0.53, 0.645)], "gold", 0.01).scale(1, q, 1), bone="chest")
    # Helm: a closed bucket with one slit.
    m.add(hull([(0.2, 0.05, 0.86), (0.215, 0.05, 1.05), (0.1, 0.15, 0.84), (0.1, 0.155, 1.06), (-0.12, 0.13, 0.86), (-0.12, 0.14, 1.06), (0.1, 0.07, 1.22), (-0.06, 0.09, 1.23), (0.04, 0.0, 1.27)], "mech_pale", 0.022, both=True), bone="head")
    m.add(hull([(0.19, 0.1, 1.0), (0.225, 0.0, 1.0), (0.19, 0.1, 1.045), (0.225, 0.0, 1.045), (0.08, 0.162, 1.0), (0.08, 0.162, 1.04)], bevel=0, both=True).glow("#fff0c0", FIRE, (0.22, 0, 1.02), 0.2), bone="head")
    m.add(hull([(0.21, 0.018, 0.86), (0.235, 0.018, 1.06), (0.12, 0.018, 1.25), (-0.13, 0.018, 1.1), (0.0, 0.018, 1.3), (0.2, 0.018, 1.14)], "gold", 0.008, both=True), bone="head")
    # Two furnaces on the back.
    m.add(hull([(-0.18, 0.22, 0.52), (-0.18, 0.22, 0.9), (-0.42, 0.17, 0.54), (-0.42, 0.18, 0.88)], "mech_dark", 0.025, both=True), bone="back")
    m.add(both(lathe([(0, 0.09), (0.3, 0.09), (0.3, 0.11), (0.37, 0.11), (0.37, 0.07), (0.33, 0)], 8, "mech", axis="z").move(-0.35, 0.13, 0.72), lathe([(0.0, 0.07), (0.05, 0.07), (0.1, 0)], 7, axis="z").move(-0.35, 0.13, 1.04).glow(HOT, FIRE, (-0.35, 0.13, 1.14), 0.12)), bone="back")
    # The mortar: a drum of a gun held at the hip in both fists.
    m.add(lathe([(-0.18, 0.09), (-0.16, 0.13), (0.1, 0.13), (0.1, 0.1), (0.3, 0.1), (0.3, 0.15), (0.5, 0.17), (0.52, 0.15), (0.52, 0.11), (0.36, 0.0)], 8, "mech_dark", turn=0.5).bevel(0.012, 45).move(0.16, 0, 0.62), ring((0.62, 0, 0.62), 0.19, 0.06, 8, hole=0.12).rot("x", 22.5, (0.62, 0, 0.62)),
          ring((0.3, 0, 0.62), 0.15, 0.06, 8, hole=0.1), lathe([(0, 0.105), (0.06, 0.09), (0.09, 0)], 8).move(0.6, 0, 0.62).glow(HOT, FIRE, (0.68, 0, 0.62), 0.13), bone="arms")
    a.arm(-1, (0.12, -0.17, 0.62), (-0.06, -0.38, 0.6), "mech_dark", "mech", 1.25)
    a.arm(1, (0.38, 0.13, 0.58), (0.14, 0.36, 0.56), "mech_dark", "mech", 1.25)
    a.clips((1.07, lambda t: a.aim(curve(t, (0, 0), (0.07, 1), (0.45, 0)))), 0.5)


def raider():
    a = Man("raider", 0.98)
    m = a.m
    for s in "LR":
        m.bone(f"gun.{s}", (0.36, 0.17 if s == "L" else -0.17, 0.66), "arms")
    m.bone("tip", (0.62, -0.17, 0.68), "arms")
    m.bone("jet", (-0.3, 0, 0.44), "back")
    a.ready = (0, 22, 0)
    a.legs("cloth_dark", "leather")
    a.coat("leather", "leather", 0.32, "cloth_dark")
    m.add(slab([(0.15, 0.55), (0.21, 0.62), (0.19, 0.76), (0.12, 0.8)], 0.13, "mech", 0.012), bone="chest")
    # Scarf in the team's colour, blown back.
    m.add(tube([(0.02, 0, 0.76), (0.02, 0, 0.86)], [(0.19, 0.17), (0.15, 0.14)], 8, smooth=30).bevel(0.015, 40).team(), bone="chest")
    a.head()
    # White hair standing up in spikes.
    m.add(hull([(0.1, 0.12, 1.1), (0.13, 0.05, 1.14), (-0.13, 0.15, 0.95), (-0.14, 0.13, 1.13), (0.0, 0.15, 1.05), (0.02, 0.08, 1.21), (-0.1, 0.08, 1.21)], "snow", 0.02, both=True), bone="head")
    for x, y, z, d, l in ((0.1, 0.0, 1.17, (0.35, 0, 1), 0.2), (0.06, 0.09, 1.16, (0.1, 0.6, 1), 0.19), (0.06, -0.09, 1.16, (0.1, -0.6, 1), 0.19), (-0.05, 0.0, 1.19, (-0.4, 0, 1), 0.24), (-0.09, 0.1, 1.12, (-0.8, 0.6, 0.8), 0.21),
                          (-0.09, -0.1, 1.12, (-0.8, -0.6, 0.8), 0.21), (-0.13, 0.0, 1.08, (-1, 0, 0.45), 0.22)):
        d = np.array(d, float) / np.linalg.norm(d)
        p = np.array((x, y, z))
        m.add(tube([p - d * 0.04, p + d * l * 0.4, p + d * l], [0.075, 0.06, 0], 5, "snow", smooth=30), bone="head")
    # Rocket pack: two bottles and a pair of vanes that no other soldier has.
    m.add(block((-0.2, 0, 0.68), (0.12, 0.2, 0.3), "mech_dark", 0.02), bone="back")
    m.add(both(lathe([(-0.2, 0.05), (-0.17, 0.085), (-0.12, 0.07), (-0.1, 0.09), (0.16, 0.09), (0.26, 0.03)], 8, "mech", axis="z").move(-0.29, 0.115, 0.66), ring((-0.29, 0.115, 0.7), 0.1, 0.05, 8, axis="z", hole=0.06)), bone="back")
    vane = hull([(-0.24, 0.16, 0.76), (-0.36, 0.15, 0.68), (-0.24, 0.18, 0.8), (-0.62, 0.5, 1.12), (-0.52, 0.52, 1.18), (-0.72, 0.56, 1.1), (-0.38, 0.2, 0.7)], "mech_pale", 0.014)
    stripe = hull([(-0.36, 0.215, 0.86), (-0.42, 0.21, 0.76), (-0.56, 0.45, 1.1), (-0.64, 0.45, 1.02), (-0.35, 0.235, 0.88), (-0.56, 0.47, 1.12), (-0.44, 0.235, 0.77), (-0.66, 0.47, 1.03), (-0.42, 0.27, 0.935), (-0.5, 0.29, 0.83)], bevel=0.008).move(0, 0.0, 0.025).team()
    m.add(both(vane, stripe), bone="back")
    m.add(both(plume((-0.29, 0.115, 0.47), (-0.2, 0, -1), 0.3, 0.07)), bone="jet")
    # A pistol in each hand.
    for s, q in (("L", 1), ("R", -1)):
        a.arm(q, (0.34, 0.17 * q, 0.64), (0.12, 0.27 * q, 0.58))
        m.add(hull([(0.3, 0.035, 0.66), (0.3, 0.035, 0.76), (0.62, 0.028, 0.68), (0.62, 0.028, 0.75), (0.5, 0.035, 0.65)], "mech", 0.012, both=True).move(0, 0.17 * q, 0), block((0.44, 0.17 * q, 0.71), (0.05, 0.085, 0.13), "gold", 0.01), bone=f"gun.{s}")

    def jet(t, k):
        return {"jet": dict(s=(1, 1, k * (1 + 0.25 * wave(t, 5))))}
    idle, walk = a.idle, a.walk
    a.idle = lambda t: {**idle(t), **jet(t, 0.35)}
    a.walk = lambda t: {**walk(t, 46, 80, 24), **jet(t, 1.3), "arms": (0, 46, 0)}

    def shoot(t):
        l, r = curve(t, (0, 0), (0.05, 1), (0.25, 0)), curve(t, (0.2, 0), (0.26, 1), (0.45, 0))
        return {**mix(a.aim(0.3 * l + 0.3 * r), {"gun.R": dict(r=(0, -26 * l, 0), p=(-0.06 * l, 0, 0)), "gun.L": dict(r=(0, -26 * r, 0), p=(-0.06 * r, 0, 0)), "chest": (0, 0, 7 * l - 7 * r)}), **jet(t, 0.35)}
    fall = a.fall
    a.fall = lambda t: {**fall(t), "jet": dict(s=0.01)}
    a.clips((0.79, shoot), 0.3, hit2=0.16)


def _bow(L, hot, cold, wood="mech_pale", glow=True, thick=0.05):
    """A bow standing on its grip at the origin, back to +x, L tall; the light runs along its inside."""
    out = [hull([(-0.03, 0.03, -0.12), (-0.03, 0.03, 0.12), (0.07, 0.025, -0.16), (0.07, 0.025, 0.16), (0.1, 0.02, 0)], wood, 0.012, both=True)]
    k = L / 1.2
    for s in (1, -1):
        o = [(0.02, 0.11 * s), (0.13, 0.12 * s), (0.17 * k, 0.3 * s * k), (0.1 * k, 0.47 * s * k), (-0.13 * k, 0.62 * s * k), (0.0, 0.43 * s * k), (0.05, 0.28 * s * k)]
        i = [(0.075, 0.13 * s), (0.13, 0.15 * s), (0.145 * k, 0.3 * s * k), (0.085 * k, 0.44 * s * k), (-0.05 * k, 0.55 * s * k), (0.045, 0.42 * s * k), (0.095, 0.28 * s * k)]
        out += [slab(o, thick, bevel=0, rim=0.8).glow(cold), slab(i, thick * 1.3, bevel=0, rim=0.8).glow(hot), ring((0.05, 0, 0.13 * s), 0.058, 0.04, 6, axis="z", hole=0.02)]
    return out


def _hood(m, r, crest=True, tall=0.0):
    """A deep cowl drawn to a point behind, black inside."""
    t = tall
    m.add(hull([(0.17, 0.0, 1.21), (0.21, 0.08, 1.15), (0.18, 0.15, 1.02), (0.12, 0.14, 0.84), (-0.1, 0.17, 0.85), (-0.16, 0.18, 1.02), (-0.08, 0.13, 1.19), (-0.26 - t * 0.3, 0.05, 1.12 + t), (-0.34 - t, 0.0, 1.03 + t * 1.6),
                (-0.2, 0.08, 0.84), (0.0, 0.05, 1.26), (0.0, 0.19, 1.0)], r, 0.022, both=True), bone="head")
    m.add(hull([(0.18, 0.0, 1.18), (0.19, 0.09, 1.1), (0.18, 0.12, 0.98), (0.15, 0.1, 0.86), (0.215, 0.0, 1.0), (0.17, 0.0, 0.84), (0.05, 0.08, 1.0)], "ink", 0, both=True), bone="head")


def _cape(m, r, low=0.13, wide=1.0):
    m.bone("hem", (-0.26, 0, 0.45), "back")
    for bone, z0, z1, a, b, c, d in (("back", 0.76, 0.42, 0.17, 0.25, -0.15, -0.28), ("hem", 0.45, low, 0.245, 0.31, -0.265, -0.42)):
        a, b = a * wide, b * wide
        m.add(hull([(c, a, z0), (c - 0.07, a * 0.6, z0 + 0.02), (d, b, z1), (d - 0.09, b * 0.55, z1 - 0.02), (d - 0.05, 0, z1 - 0.1 * (bone == "hem")), (c + 0.05, a * 0.8, z0), (d + 0.05, b * 0.8, z1)], r, 0.016, both=True), bone=bone)


def _eyes(m, hot, cold, one=False):
    if one:
        m.add(hull([(0.215, 0.045, 1.0), (0.2, 0.1, 1.015), (0.215, 0.05, 1.05), (0.2, 0.105, 1.065), (0.24, 0.0, 1.015), (0.235, 0.0, 1.045)], bevel=0, both=True).glow(hot, cold, (0.23, 0, 1.03), 0.12), bone="head")
    else:
        m.add(both(hull([(0.21, 0.035, 1.04), (0.21, 0.09, 1.075), (0.23, 0.04, 0.99), (0.21, 0.095, 1.01), (0.17, 0.06, 1.03)], bevel=0).glow(hot, cold, (0.225, 0.04, 1.02), 0.1)), bone="head")


def _shaft(hot, cold, long=0.7):
    return lathe([(-long * 0.42, 0.013), (long * 0.34, 0.016), (long * 0.34, 0.05), (long * 0.6, 0.0)], 4).glow(hot, cold, (long * 0.5, 0, 0), long * 0.7)


def _archery(a, bow, shaft, slow=0.0, tilt=62):
    """Bow in the left hand, string hand at the right cheek. He stands side on when he draws."""
    m = a.m
    m.bone("bow", (0.44, 0.1, 0.72), "arms")
    m.bone("pull", (0.0, -0.2, 0.74), "arms")
    m.bone("arrow", (0.2, 0.0, 0.74), "arms")
    m.bone("tip", (0.6, 0.06, 0.74), "arms")
    a.arm(1, (0.42, 0.1, 0.72), (0.2, 0.24, 0.66), a.sleeve)
    a.arm(-1, (0.24, -0.05, 0.74), (0.08, -0.32, 0.72), a.sleeve)
    for p in m.parts[-3:]:
        p.bone = "pull"
    m.add([p.rot("x", tilt).move(0.44, 0.1, 0.72) for p in bow], bone="bow")
    m.add(shaft.move(0.32, 0.02, 0.74), bone="arrow")
    hide = {"arrow": dict(s=0.001)}
    idle, walk, fall = a.idle, a.walk, a.fall
    a.idle = lambda t: {**idle(t), **hide, "hem": (0, 4 * wave(t, 1, -0.3), 0), "bow": (4 * wave(t), 0, 0)}
    a.walk = lambda t: {**walk(t), **hide, "back": (0, 14 + 4 * wave(t, 2), 0), "hem": (0, 9 + 9 * wave(t, 2, -0.2), 0)}
    a.fall = lambda t: {**fall(t), **hide}

    def attack(t):   # looses at once, then lays on and draws the next
        pull = curve(t, (0, 1), (0.05, 0), (0.5, 0), (0.92, 1), (1, 1))
        reach = curve(t, (0.08, 0), (0.28, 1), (0.42, 1), (0.52, 0))
        kick = curve(t, (0, 0), (0.07, 1), (0.35, 0))
        return {**a.aim(0.6 * kick), "chest": (0, -3 * kick, -24), "head": (0, 0, 24), "arms": (0, -6, 24), "bow": (-tilt * 0.55, 0, 0),
                "pull": dict(p=(-0.18 * pull - 0.2 * reach, -0.06 * pull, 0.12 * reach), r=(0, -34 * reach, -14 * pull)),
                "arrow": dict(p=(-0.18 * pull, 0, 0), s=0.001 if 0.0 < t < 0.5 else 1.0), "hem": (0, 6 * kick, 0)}
    return attack


def marksman():
    a = Man("marksman", 1.08, 0.88)
    m = a.m
    a.sleeve = "cloth_dark"
    a.ready = (0, 24, 0)
    a.legs("cloth_dark", "cloth_dark")
    a.coat("cloth_dark", "mech_dark", 0.2, "cloth_dark")
    m.add(tube([(0, 0, 0.455), (0, 0, 0.505)], [(0.18, 0.18)] * 2, 8, smooth=30).bevel(0.01, 40).team(), bone="hips")
    # Night all over: a tall cowl, a long cape split by a stripe, one red eye.
    _hood(m, "cloth_dark", tall=0.16)
    _eyes(m, PINK, RED, True)
    _cape(m, "cloth_dark", 0.1, 1.12)
    m.add(slab([(-0.05, 0.78), (0.05, 0.78), (0.075, 0.44), (-0.075, 0.44)], 0.03, bevel=0, plane="xz").rot("z", 90).rot("y", 21).move(-0.03, 0, -0.03).team(), bone="back")
    m.add(tube([(-0.03, 0, 0.7), (0, 0, 0.84)], [(0.24, 0.23), (0.15, 0.14)], 9, "cloth_dark", smooth=25).bevel(0.012, 40).set(lift=0.12), bone="chest")
    m.add(both(hull([(0.05, 0.16, 0.84), (-0.1, 0.17, 0.84), (0.04, 0.29, 0.75), (-0.08, 0.3, 0.75), (-0.02, 0.24, 0.87)], bevel=0.012).team()), bone="chest")
    attack = _archery(a, _bow(1.55, PINK, RED, "mech_dark", thick=0.055), _shaft(PINK, RED, 0.95))
    a.clips((1.07, attack))


def flamer():
    a = Man("flamer", 1.16, 1.3)
    m = a.m
    m.bone("tip", (0.78, 0, 0.62), "arms")
    m.bone("fire", (0.74, 0, 0.62), "arms")
    a.ready = (0, 12, 0)
    a.legs("cloth", "leather", 1.25)
    a.coat("cloth", "leather", 0.3, "leather", 1.1)
    m.add(tube([(0.0, 0, 0.74), (0.02, 0, 0.88)], [(0.23, 0.2), (0.17, 0.16)], 8, smooth=30).bevel(0.015, 40).team(), bone="chest")
    a.head()
    # A kettle hat with a brim as wide as his shoulders.
    m.add(lathe([(1.03, 0.2), (1.02, 0.36), (1.05, 0.37), (1.12, 0.23), (1.27, 0.18), (1.36, 0.08), (1.37, 0)], 10, "brass", axis="z", smooth=30).bevel(0.014, 40).move(0.02, 0, 0), bone="head")
    m.add(lathe([(1.13, 0.225), (1.13, 0.245), (1.19, 0.225), (1.19, 0.2)], 10, "gold", axis="z").move(0.02, 0, 0), gem((0.255, 0, 1.17), (0.05, 0.05, 0.06), (1, 0, 0.3), HOT, FIRE), bone="head")
    m.add(hull([(0.17, 0.09, 0.96), (0.22, 0.03, 0.95), (0.15, 0.1, 0.85), (0.24, 0.03, 0.87), (0.05, 0.13, 0.9)], "mech_dark", 0.012, both=True), bone="head")
    # The drum on his back, in the team's colour, banded in brass.
    drum = lathe([(-0.25, 0.14), (-0.21, 0.24), (-0.1, 0.275), (0.1, 0.275), (0.21, 0.24), (0.25, 0.14)], 10, axis="y", smooth=40).team()
    m.add(drum.move(-0.4, 0, 0.7), bone="back")
    for y in (-0.14, 0.14):
        m.add(ring((-0.4, y, 0.7), 0.29, 0.06, 10, axis="y", hole=0.22), bone="back")
    m.add(both(lathe([(0.24, 0.12), (0.29, 0.09), (0.3, 0)], 8, "mech_dark", axis="y").move(-0.4, 0, 0.7)), rod((-0.4, 0, 0.94), (-0.4, 0, 1.06), 0.05, 0.07, "brass", 6), bone="back")
    m.add(tube([(-0.35, -0.29, 0.66), (-0.05, -0.38, 0.5), (0.18, -0.2, 0.55)], [0.035] * 3, 5, "mech_dark"), bone="back")
    # Thrower: a bell of brass at the end of a pipe.
    m.add(tube([(0.0, -0.03, 0.62), (0.3, 0, 0.62), (0.52, 0, 0.62)], [0.075, 0.075, 0.06], 7, "mech_dark", smooth=30), lathe([(0.5, 0.07), (0.62, 0.09), (0.74, 0.17), (0.76, 0.15), (0.64, 0.05), (0.62, 0)], 9, "brass").move(0, 0, 0.62), ring((0.3, 0, 0.62), 0.1, 0.06, 8, hole=0.06), bone="arms")
    m.add(plume((0.66, 0, 0.62), (1, 0, 0.12), 0.32, 0.09), bone="fire")
    a.arm(-1, (0.12, -0.13, 0.6), (-0.04, -0.36, 0.56), "cloth", "leather", 1.15)
    a.arm(1, (0.4, 0.09, 0.57), (0.16, 0.33, 0.54), "cloth", "leather", 1.15)
    idle, walk = a.idle, a.walk
    a.idle = lambda t: {**idle(t), "fire": dict(s=0.8 + 0.12 * wave(t, 5))}
    a.walk = lambda t: {**walk(t), "fire": dict(s=0.7 + 0.12 * wave(t, 3))}

    def burn(t):
        k = curve(t, (0, 0.6), (0.06, 1), (0.5, 1), (0.65, 0))
        w = curve(t, (0, -1), (0.5, 1), (0.8, 0))
        return {**mix(a.aim(0.45 * k), {"chest": (0, 0, 14 * w)}), "fire": dict(s=(1 + 1.5 * k + 0.25 * wave(t, 9), 1 + 0.9 * k, 1 + 0.9 * k))}
    fall = a.fall
    a.fall = lambda t: {**fall(t, 0.36), "fire": dict(s=0.01)}
    a.clips((1.2, burn), 0.42)


def archer():
    a = Man("archer", 1.14)
    m = a.m
    a.sleeve = "cloth"
    a.ready = (0, 10, 0)
    a.legs()
    a.coat("cloth", "mech", 0.3)
    m.add(box(0.05, 0.12, 0.09, "gold", 0.014).move(0.175, 0, 0.44), bone="hips")
    # Mantle in the team's colour over the shoulders, a dark hood drawn to a point behind, two lights in it.
    mantle = tube([(-0.03, 0, 0.62), (-0.03, 0, 0.73), (0, 0, 0.84)], [(0.37, 0.3), (0.3, 0.24), (0.15, 0.15)], 9, "cloth", smooth=25).bevel(0.012, 40).team()
    m.add(mantle.warp(lambda x, y, z: (x, y, z - 0.12 * max(0, -x) + 0.05 * abs(math.sin(4.5 * math.atan2(y, x))) * (z < 0.66))), bone="chest")
    _hood(m, "hood", tall=0.05)
    m.add(both(tube([(0.225, 0.05, 1.17), (0.21, 0.14, 1.03), (0.155, 0.13, 0.87)], [0.016, 0.02, 0.016], 4, "gold")), bone="head")
    _eyes(m, WHITE, CYAN)
    m.add(hull([(0.225, 0.0, 0.97), (0.19, 0.09, 0.96), (0.17, 0.08, 0.86), (0.2, 0.0, 0.84)], "mech", 0.012, both=True), bone="head")
    _cape(m, "cloth")
    q = [lathe([(0, 0.06), (0.36, 0.085), (0.38, 0.095), (0.42, 0.095), (0.42, 0.06), (0.4, 0)], 8, "leather", axis="z"), ring((0, 0, 0.4), 0.1, 0.05, 8, axis="z", hole=0.07)]
    q += [lathe([(0.35, 0.02), (0.5, 0.02), (0.5, 0.045), (0.6, 0.0)], 4, axis="z").move(x, y, 0).glow(WHITE, CYAN, (x, y, 0.6), 0.16) for x, y in ((0.03, 0.03), (-0.03, 0.02), (0, -0.04))]
    m.add([p.rot("x", 28).rot("y", -16).move(-0.17, 0.12, 0.5) for p in q], bone="chest")
    attack = _archery(a, _bow(1.3, "#e2ffff", CYAN, thick=0.06), _shaft(WHITE, CYAN))
    a.clips((0.6, attack))


ramp("hood", "#1f1d26 #35323d #544f5b #75707b #a39da8")
