"""More for single places of the demo maps (view/pixel3d/places.gd): pieces that stand, like landmarks.py, and marks that lie
on the ground, seen from right above; those are painted into it (bake.gd). standing() and lying() give name -> frames."""
import math
import numpy as np
import props
import landmarks as lm
from props import Pen, NAMES
from landmarks import drum, courses, glowing, moss, windows, flame


# --- foundry ---

def tank(s):
    """A gas holder in its cage; the second a water tower."""
    if s == 0:
        p = Pen(128, 106, 201)
        drum(p, 64, 0, 10, 58, 0, "brick")
        drum(p, 64, 10, 74, 52, 0, "iron")
        for y in (22, 38, 54, 70):
            drum(p, 64, y, y + 2, 53, 1, "iron", add=1.0)
        p.ball(64, 74, 0, 52, 13, 52, "iron", 0.3)
        for a in np.linspace(-1.45, 1.45, 7):
            x = 64 + 59 * math.sin(a)
            p.limb(x, 0, x, 96, 1.8, 1.8, "rust", z=60 * math.cos(a) + 3)
        for y in (48, 95):
            p.box(5, 123, y, y + 3, 64, "rust", (0, 0.5, 0.8))
        p.box(62, 66, 98, 102, 70, "lamp", (0, 0, 1), 1.5)
        on = (p.x > 40) & (p.x < 88) & (p.y > 26) & (p.y < 36) & (p.mat == NAMES.index("iron"))
        p.mat[on] = NAMES.index("hazard")
        p.add[on & ((p.x + p.y).astype(int) % 14 < 7)] = -2.2
        return p.done()
    p = Pen(66, 128, 202)
    for x in (12, 54):
        p.limb(x, 0, 24 if x < 33 else 42, 70, 2.4, 2, "iron", z=6)
    for y in (16, 38, 58):
        p.box(14 + y // 6, 52 - y // 6, y, y + 2, 5, "iron")
    p.limb(14, 2, 48, 40, 1, 1, "iron")
    p.limb(52, 2, 18, 40, 1, 1, "iron")
    drum(p, 33, 70, 104, 26, 0, "rust")
    for y in (76, 88, 100):
        drum(p, 33, y, y + 2, 27, 1, "iron", add=0.6)
    drum(p, 33, 104, 122, 28, 0, "soot", 3, 0.8)
    drum(p, 33, 62, 70, 12, 0, "rust", 24)
    p.limb(33, 0, 33, 62, 2.6, 2.6, "rust")
    return p.done()


def truss(s):
    """A girder over a drop, on one pier; the second has broken off. A pipe lies on it."""
    w = [250, 170][s]
    p = Pen(w, 122, 205 + s)
    for x in range(0, w, 22):
        lost = s == 1 and x > 120
        if lost:
            break
        p.limb(x, 74, x + 11, 98, 1.6, 1.6, "rust", z=4)
        p.limb(x + 11, 98, x + 22, 74, 1.6, 1.6, "rust", z=4)
    end = w if s == 0 else 146
    p.box(0, end, 96, 101, 6, "rust", (0, 0.6, 0.8), 0.3)
    p.box(0, end, 70, 75, 6, "rust")
    if s == 1:
        p.limb(142, 98, 166, 66, 2.4, 2, "rust", z=8)
        p.limb(142, 72, 158, 48, 2.2, 1.6, "rust", z=7)
    p.limb(0, 109, end - (0 if s == 0 else 12), 109, 7.5, 7.5, "iron", z=2)
    for x in range(20, end - 10, 46):
        p.box(x, x + 5, 101, 117, 14, "iron", (0, 0, 1), 0.8)
    x = [122, 60][s]
    for dx in (-14, 14):
        p.limb(x + dx, 0, x + dx * 0.6, 72, 4, 3.2, "iron", z=0)
    for y in range(4, 68, 16):
        p.limb(x - 13, y, x + 12, y + 14, 1.4, 1.4, "iron", z=2)
        p.limb(x + 13, y, x - 12, y + 14, 1.4, 1.4, "iron", z=2)
    return p.done()


def pylon(s):
    p = Pen(70, 172, 208)
    for x in (12, 58):
        p.limb(x, 0, 35 + (x - 35) * 0.16, 150, 2.4, 1.6, "iron", z=3)
    for i, y in enumerate(range(0, 140, 20)):
        k = 23 * (1 - y / 172)
        k1 = 23 * (1 - (y + 20) / 172)
        p.limb(35 - k, y, 35 + k1, y + 20, 1.0, 1.0, "iron", z=2)
        p.limb(35 + k, y, 35 - k1, y + 20, 1.0, 1.0, "iron", z=2)
    p.limb(35, 146, 35, 168, 1.8, 1, "iron")
    for y, l in ((116, 31), (138, 25)):
        p.box(35 - l, 35 + l, y, y + 2, 6, "iron", (0, 0.6, 0.8), 0.6)
        for x in (35 - l + 2, 35 + l - 2):
            p.box(int(x) - 1, int(x) + 1, y - 9, y - 1, 7, "teal")
    p.box(33, 37, 166, 169, 9, "lamp", (0, 0, 1), 1.5)
    return p.done()


def flood(s):
    p = Pen(38, 112, 209)
    p.limb(19, 0, 19, 92, 2.4, 1.8, "iron")
    p.rock(19, 9, 5, "slate")
    p.box(2, 35, 92, 94, 4, "iron")
    for x in (3, 14, 25):
        p.box(x, x + 9, 95, 105, 6, "soot")
        glowing(p, x + 1, x + 8, 96, 103, 7, 2.2)
    return p.done()


def cooler(s):
    """A cooling tower."""
    p = Pen(134, 148, 210)
    for y in range(8, 142):
        k = (y - 92) / 84
        r = 38 + 24 * k * k * (1 if y < 92 else 0.75)
        drum(p, 67, y, y, r, 0, "wall")
    on = (p.mat >= 0) & (p.y.astype(int) % 17 == 0)
    p.add[on] -= 0.9
    on = (p.mat >= 0) & (p.y > 112) & (p.y < 124)
    p.mat[on] = NAMES.index("red")
    p.box(30, 104, 138, 143, 40, "soot", (0, 0, 1), -1.5)
    for x in range(12, 126, 12):
        p.limb(x, 0, x + 5, 12, 2, 2, "wall", z=20)
    return p.done()


def deadcar(s):
    """A wagon on its side, its load spilt."""
    p = Pen(134, 56, 211)
    p.box(8, 92, 6, 42, 6, "rust")
    for x in range(8, 92, 14):
        p.box(x, x + 1, 6, 42, 8, "rust", (0, 0, 1), 0.8)
    p.box(6, 94, 40, 44, 9, "iron", (0, 0.9, 0.4), 0.4)
    for x in (18, 32, 70, 84):
        p.ball(x, 49, 10, 6, 6, 3, "soot")
        p.ball(x, 49, 13, 2.4, 2.4, 2, "iron")
    for x, r, h in ((98, 14, 18), (114, 13, 11), (86, 9, 8), (125, 7, 5)):
        p.rock(x, r, h, "soot", cz=22)
    n = np.sin(p.x * 0.6 + 2 * np.sin(p.y * 0.5))
    on = (p.mat == NAMES.index("soot")) & (np.abs(n) < 0.18) & (p.x > 84) & (p.y < 20)
    p.mat[on] = NAMES.index("lamp")
    return p.done()


# --- moor ---

def damp(p, high):
    """Dark and green from the ground up, with a ragged rim: stone that drinks."""
    rim = high + 6 * np.sin(p.x * 0.4) + 4 * np.sin(p.x * 1.1)
    on = (p.mat == NAMES.index("wall")) & (p.y < rim)
    p.add[on] -= 0.5 + 0.9 * (1 - p.y[on] / high)
    low = (p.mat == NAMES.index("wall")) & (p.y < rim * 0.5) & (np.sin(p.x * 0.7 + p.y * 0.3) > -0.2)
    p.mat[low] = NAMES.index("leaf")
    p.add[low] -= 0.5


def dolmen(s):
    p = Pen(94, 66, 221)
    p.rock(18, 11, 42, "wall", k=10)
    p.rock(76, 12, 40, "wall", k=10)
    p.rock(48, 9, 32, "wall", k=9, cz=-14)
    p.rock(47, 45, 15, "wall", k=12, cy=40, cz=6)
    p.box(33, 62, 0, 30, -30, "soot", (0, 0, 1), -2)
    p.box(45, 49, 6, 14, -20, "ore", (0, 0, 1), 1.5)
    moss(p, 0.42)
    return p.done()


def mourner(s):
    """A hooded figure of stone, bent over its sword; bigger than a man."""
    p = Pen(58, 112, 222)
    p.box(4, 53, 0, 12, 0, "wall")
    p.box(1, 56, 12, 16, 2, "wall", (0, 0.8, 0.6), 0.5)
    k = np.clip((p.y - 16) / 60, 0, 1)
    r = 21 - 9 * k + 1.5 * np.sin(p.x * 0.9) * (1 - k)
    a = (p.x - 29) / r
    p.put((np.abs(a) < 1) & (p.y >= 16) & (p.y < 78), 20 * np.sqrt(np.maximum(0, 1 - a * a)), np.stack([a, a * 0 + 0.1, np.sqrt(np.maximum(0, 1 - a * a))], -1), "wall", (np.sin(p.x * 0.75 + p.y * 0.04) > 0.6) * -0.9)
    p.ball(30, 80, 4, 15, 12, 13, "wall")
    p.ball(32, 90, 6, 10, 11, 10, "wall")
    p.ball(35, 88, 12, 6, 7, 6, "soot", -2)
    for x in (16, 44):
        p.limb(x, 76, 31, 56, 5, 4, "wall", z=16)
    p.limb(31, 58, 31, 18, 2, 1.6, "steel", z=24)
    p.box(25, 37, 55, 57, 25, "steel")
    moss(p, 0.42)
    damp(p, 44)
    return p.done()


def boat(s):
    p = Pen(76, 34, 223)
    top = 13 + 0.007 * (p.x - 36) ** 2
    low = 2 + 0.008 * (p.x - 36) ** 2
    p.put((p.y < top) & (p.y > low) & (p.x > 3) & (p.x < 70), np.full(p.z.shape, 8.0), np.array((0, 0.1, 1.0)), "bark", np.where(p.y.astype(int) % 4 == 0, -0.8, 0.0))
    p.put((p.y >= top) & (p.y < top + 2) & (p.x > 2) & (p.x < 71), np.full(p.z.shape, 9.0), np.array((0, 1.0, 0.4)), "bark", 0.6)
    p.put((p.y >= top) & (p.y < 20) & (p.x > 12) & (p.x < 60), np.full(p.z.shape, 0.0), np.array((0, 0, 1.0)), "bark", -1.6)
    p.limb(50, 14, 74, 25, 1, 1.4, "straw", z=14)
    p.limb(12, 18, 12, 29, 1, 1, "oldwood", z=10)
    p.box(9, 15, 24, 31, 11, "lamp", (0, 0, 1), 1.4)
    return p.done()


def pier(s):
    """Planks out into the water, a lantern at the end."""
    p = Pen(118, 62, 224)
    for x in (10, 40, 70, 100):
        p.limb(x, 0, x, 22, 2.4, 2.2, "oldwood", z=10)
        p.limb(x + 6, 4, x + 6, 24, 1.8, 1.8, "oldwood", z=-8)
    p.box(2, 112, 18, 21, 12, "bark")
    p.box(4, 114, 21, 30, 6, "bark", (0, 0.9, 0.4), 0.0)
    on = (p.y >= 21) & (p.y <= 30) & (p.mat == NAMES.index("bark")) & (p.x.astype(int) % 7 == 0)
    p.add[on] = -1.4
    p.box(64, 71, 20, 31, 13, "soot", (0, 0, 1), -2)  # a board is gone
    p.limb(106, 24, 106, 54, 1.8, 1.4, "oldwood", z=14)
    p.box(98, 106, 51, 53, 15, "oldwood")
    p.box(97, 103, 41, 50, 16, "lamp", (0, 0, 1), 1.2)
    p.box(96, 104, 50, 51, 17, "iron")
    return p.done()


def gate(s):
    """What is left of a gate: two piers and half an arch."""
    p = Pen(116, 118, 225)
    p.box(4, 30, 0, 98, 4, "wall")
    p.box(86, 112, 0, 68, 4, "wall")
    d = np.hypot(p.x - 58, (p.y - 62) * 1.05)
    p.put((d > 30) & (d < 45) & (p.y > 62) & (p.x < 78), np.full(p.z.shape, 3.0), np.stack([(58 - p.x) / 40, (p.y - 62) / 60, p.x * 0 + 0.8], -1), "wall", 0.2)
    courses(p, 0, 116, 0, 118, 8, 14, -1.3)
    p.box(1, 33, 60, 65, 8, "wall", (0, 0.7, 0.7), 0.6)
    p.box(83, 115, 60, 65, 8, "wall", (0, 0.7, 0.7), 0.6)
    p.put((p.y > 90 + 7 * np.sin(p.x * 0.4)) & (p.x < 31) & (p.mat >= 0) & False, p.z, np.array((0, 0, 1.0)), "wall")
    p.box(12, 22, 74, 88, 6, "soot", (0, 0, 1), -2)
    moss(p, 0.5)
    damp(p, 40)
    for x, r, h in ((78, 12, 11), (62, 8, 6), (38, 7, 5)):
        p.rock(x, r, h, "wall", cz=16)
    return p.done()


def lilies(s):
    p = Pen(40, 14, 226 + s)
    for x, y, r in ((9, 5, 7), (22, 8, 6), (31, 4, 6), (17, 3, 4))[: 3 + s % 2]:
        p.ball(x, y, 0, r, r * 0.45, 1, "moss", 0.4)
        p.box(x, x + r, y, y, 3, "moss", (0, 0, 1), -1.5)
    p.ball(23, 10, 5, 2.4, 2.2, 2, "cap", 2)
    return p.done(line=False)


# --- mesa ---

def obelisk(s):
    """The second lies broken."""
    if s == 0:
        p = Pen(48, 146, 231)
        p.box(4, 43, 0, 10, 0, "sandstone")
        p.box(8, 39, 10, 16, 2, "sandstone", (0, 0.4, 0.9), 0.4)
        k = p.y / 130
        p.put((np.abs(p.x - 24) < 11 - 4 * k) & (p.y >= 16) & (p.y < 126), np.full(p.z.shape, 4.0), np.array((-0.2, 0, 1.0)), "sandstone", (p.x > 27) * -0.9)
        p.put((p.y >= 126) & (np.abs(p.x - 24) < (142 - p.y) * 0.45), np.full(p.z.shape, 4.0), np.array((-0.3, 0.5, 0.8)), "hazard", 0.6)
        r = np.random.default_rng(3)
        for y in range(24, 118, 11):  # signs
            for q in range(6):
                p.box(int(17 + r.integers(0, 10)), int(18 + r.integers(0, 10)) + 1, y + int(r.integers(0, 6)), y + int(r.integers(0, 6)) + 1, 6, "sandstone", (0, 0, 1), -1.8)
        return p.done()
    p = Pen(134, 40, 232)
    p.box(4, 40, 0, 12, 0, "sandstone")
    p.box(8, 36, 12, 30, 2, "sandstone")
    p.limb(48, 9, 88, 13, 10, 9, "sandstone", z=8)
    p.limb(97, 11, 122, 6, 8, 4, "sandstone", z=8)
    p.rock(92, 7, 7, "sandstone", cz=20)
    p.rock(44, 8, 6, "sandstone", cz=22)
    return p.done()


def skull(s):
    """Of the same beast as the ribs, half in the sand."""
    p = Pen(120, 78, 233)
    p.ball(44, 38, 0, 36, 30, 26, "bone")
    p.ball(82, 24, 4, 32, 18, 18, "bone")
    p.ball(52, 34, 22, 10, 10, 6, "soot", -2)
    p.ball(104, 28, 14, 4, 4, 5, "soot", -2)
    p.limb(26, 58, 6, 76, 7, 2, "bone", z=8)
    p.limb(46, 64, 44, 77, 6, 2, "bone", z=6)
    for x in range(62, 112, 8):
        p.limb(x, 12, x + 1, 1, 2.6, 1, "bone", z=22)
    p.limb(34, 20, 60, 8, 4, 3, "bone", z=20)
    on = (p.mat == NAMES.index("bone")) & (np.abs(np.sin(p.x * 0.2 + 3 * np.sin(p.y * 0.12))) < 0.07)
    p.add[on] -= 1.2
    p.rock(14, 12, 9, "sand", cz=26)
    p.rock(112, 8, 6, "sand", cz=26)
    return p.done()


def greatgate(s):
    """A gate cut out of the cliff, between two seated kings."""
    p = Pen(236, 160, 234)
    p.put((p.y < 152 - 0.0016 * (p.x - 118) ** 2 + 4 * np.sin(p.x * 0.13)) & (np.abs(p.x - 118) < 114), np.zeros(p.z.shape), np.array((0, 0.1, 1.0)), "sandstone", -0.9)
    courses(p, 0, 236, 0, 160, 11, 21, -0.7)
    p.box(74, 162, 0, 126, 6, "sandstone", (0, 0, 1), 0.6)
    p.box(68, 168, 126, 137, 10, "sandstone", (0, 0.4, 0.9), 0.5)
    for x in range(74, 164, 11):
        p.box(x, x + 5, 129, 133, 11, "hazard" if (x // 11) % 2 else "sandstone", (0, 0, 1), -0.5)
    p.box(90, 146, 0, 106, 7, "soot", (0, 0, 1), -2)
    for k in range(7):
        p.box(95 + k * 3, 141 - k * 3, 0, 14 + k * 12, 8 + k, "lamp", (0, 0, 1), -1.8 + k * 0.4)
    p.ball(118, 131, 14, 8, 8, 3, "hazard", 0.8)
    for x, m in ((36, 1), (200, -1)):
        p.box(x - 24, x + 24, 0, 10, 14, "sandstone", (0, 0.2, 1), 0.3)
        p.box(x - 19, x + 19, 10, 42, 12, "sandstone")
        for dx in (-9, 9):
            p.limb(x + dx, 48, x + dx, 14, 7, 6, "sandstone", z=16)
            p.ball(x + dx, 13, 24, 8, 4, 6, "sandstone")
        p.ball(x, 68, 8, 19, 26, 13, "sandstone")
        for dx in (-15, 15):
            p.limb(x + dx, 78, x + dx * 0.7, 48, 5, 4, "sandstone", z=18)
        if m > 0:
            p.ball(x, 102, 10, 12, 13, 11, "sandstone")
            p.box(x - 14, x + 14, 104, 118, 9, "hazard", (0, 0.2, 1), -0.4)
            p.box(x - 6, x - 3, 100, 102, 30, "soot", (0, 0, 1), -2)
            p.box(x + 3, x + 6, 100, 102, 30, "soot", (0, 0, 1), -2)
    p.rock(200, 16, 12, "sandstone", cz=40)
    return p.done()


def dwelling(s):
    """Houses built into the rock, with ladders."""
    p = Pen([124, 92][s], 104, 236 + s)
    r = np.random.default_rng(s + 8)
    y = 0
    for row in range(3 - s):
        x = 2 + row * 13
        while x < p.w - 26 - row * 9:
            w = int(r.integers(22, 34))
            h = int(r.integers(26, 34))
            p.box(x, x + w, y, y + h, 20 - row * 6, "sand", (0, 0, 1), 0.3 - 0.4 * (x // 20 % 2))
            p.box(x - 1, x + w + 1, y + h, y + h + 3, 21 - row * 6, "sand", (0, 1, 0.3), 0.6)
            for q in range(x + 4, x + w - 2, 7):
                p.box(q, q + 2, y + h - 4, y + h - 3, 24, "bark")
            dx = int(r.integers(5, w - 11))
            lit = r.random() < 0.5
            p.box(x + dx, x + dx + 7, y + (0 if r.random() < 0.6 else 10), y + 18, 25, "lamp" if lit else "soot", (0, 0, 1), -0.6 if lit else -2)
            x += w + 2
        y += 28
    for x, y0 in ((30, 2), (66, 26))[: 2 - s]:
        for d in (0, 7):
            p.limb(x + d, y0, x + d + 3, y0 + 34, 1, 1, "bark", z=40)
        for q in range(y0 + 3, y0 + 34, 5):
            p.box(x + (q - y0) // 11, x + 8 + (q - y0) // 11, q, q, 41, "bark", (0, 0, 1), 0.6)
    return p.done()


def cart(s):
    """A caravan's cart that stayed."""
    p = Pen(88, 62, 238)
    p.box(18, 74, 17, 30, 6, "bark")
    for y in (21, 26):
        p.box(18, 74, y, y, 7, "bark", (0, 0, 1), -1)
    for x in (22, 46, 70):
        p.put((np.abs(np.hypot((p.x - x), (p.y - 30)) - 24) < 1.4) & (p.y > 30) & (np.abs(p.x - x) < 9), np.full(p.z.shape, 9.0), np.array((0, 0.3, 1.0)), "oldwood")
    on = (np.hypot((p.x - 34) / 1.0, p.y - 30) < 22) & (p.y > 30) & (p.x > 18) & (p.x < 48 + 4 * np.sin(p.y * 0.5))
    p.put(on, np.full(p.z.shape, 8.0), np.array((-0.2, 0.4, 0.9)), "bone", -0.5 + 0.7 * (np.sin(p.x * 0.6) > 0))
    for x, y in ((30, 12), (64, 9)):
        d = np.hypot(p.x - x, p.y - y)
        p.put((d < 12) & (d > 9) & (p.y >= 0), np.full(p.z.shape, 14.0), np.array((0, 0, 1.0)), "oldwood")
        for a in range(6):
            p.limb(x, y, x + 10 * math.cos(a * 1.05), y + 10 * math.sin(a * 1.05), 0.8, 0.8, "oldwood", z=14)
        p.ball(x, y, 14, 2.6, 2.6, 2, "iron")
    p.limb(18, 18, 2, 4, 1.6, 1.2, "oldwood", z=8)
    p.rock(80, 6, 6, "sand", cz=20)
    return p.done()


def urns(s):
    p = Pen(46, 28, 239 + s)
    for x, r, h in ((9, 6, 15), (22, 8, 20), (36, 6, 12))[: 3 - s]:
        p.ball(x, h * 0.45, r, r, h * 0.5, r, "rust")
        p.box(x - 2, x + 2, int(h * 0.8), h + 1, r + 4, "rust", (0, 0.4, 0.9))
        p.box(x - r + 1, x + r - 1, int(h * 0.5), int(h * 0.5) + 1, r * 2 + 1, "hazard", (0, 0, 1), -0.5)
    if s:
        p.limb(32, 4, 42, 5, 4, 3, "rust", z=6)
    return p.done()


# --- small ones for the open ground, by zones ---

def pebbles(s, mat):
    p = Pen(26, 9, 241 + s)
    r = np.random.default_rng(s + 5)
    for i in range(4 + s):
        p.rock(3 + r.uniform(0, 20), r.uniform(1.6, 3.6), r.uniform(1.5, 4.2), mat, k=7, cz=i)
    return p.done()


def scrap(s):
    p = Pen(30, 13, 245 + s)
    if s == 0:
        p.limb(3, 3, 24, 5, 2.4, 2.4, "rust")
        p.ball(25, 5, 2, 2, 3, 2, "soot", -1)
    elif s == 1:
        p.box(4, 20, 1, 4, 0, "iron", (0, 0.7, 0.7))
        p.box(7, 9, 2, 3, 2, "soot")
        p.limb(16, 2, 27, 10, 1, 1, "iron", z=3)
    else:
        for x in (4, 12, 19):
            p.box(x, x + 6, 0 + x % 3, 3 + x % 3, x, "brick", (0, 0.5, 0.8))
    return p.done()


def heather(s):
    p = Pen(20, 11, 248 + s)
    r = np.random.default_rng(s + 14)
    for i in range(12):
        x = r.uniform(3, 17)
        h = r.uniform(3, 9)
        p.limb(x, 0, x + (x - 10) * 0.12, h, 0.7, 0.6, "moss", z=i)
        p.box(int(x + (x - 10) * 0.12), int(x + (x - 10) * 0.12), int(h), int(h) + 1, i + 3, "cap", (0, 0.4, 0.9), 0.8)
    return p.done(line=False)


def shards(s):
    """Of pots and bones."""
    p = Pen(26, 9, 252 + s)
    if s == 0:
        p.limb(3, 2, 17, 4, 1.4, 1.2, "bone")
        p.ball(3, 3, 1, 2.2, 2, 1, "bone")
        p.ball(18, 4, 1, 2.2, 2, 1, "bone")
    else:
        for x, y in ((4, 1), (10, 3), (17, 1)):
            p.box(x, x + 4, y, y + 2, x, "rust", (0, 0.6, 0.8))
    return p.done()


def standing():
    return {"tank": [tank(0), tank(1)], "truss": [truss(0), truss(1)], "pylon": [pylon(0)], "flood": [flood(0)], "cooler": [cooler(0)], "deadcar": [deadcar(0)],
        "dolmen": [dolmen(0)], "mourner": [mourner(0)], "boat": [boat(0)], "pier": [pier(0)], "gate": [gate(0)], "lilies": [lilies(0), lilies(1)],
        "obelisk": [obelisk(0), obelisk(1)], "skull": [skull(0)], "greatgate": [greatgate(0)], "dwelling": [dwelling(0), dwelling(1)], "cart": [cart(0)], "urns": [urns(0), urns(1)],
        "pebbles": [pebbles(i, "slate") for i in range(3)], "wetpebbles": [pebbles(i, "wetrock") for i in range(3)], "redpebbles": [pebbles(i, "sand") for i in range(3)],
        "scrap": [scrap(i) for i in range(3)], "heather": [heather(i) for i in range(3)], "shards": [shards(i) for i in range(2)]}


def mirrored(frame, cut):
    """What water shows of a thing that stands in it, without its lowest `cut` texels: upside down, dark, in ripples."""
    c, _ = frame
    c = c[: c.shape[0] - cut][::-1][::1]
    c = c[: int(c.shape[0] * 0.8)]
    h, w = c.shape[:2]
    out = np.zeros((h, w + 8, 4), np.uint8)
    for y in range(h):
        k = y / h
        if (y % 5 == 4 and y > 6) or (k > 0.45 and y % 3 == 1) or (k > 0.75 and y % 2):
            continue
        dx = 4 + int(round(math.sin(y * 0.55) * (0.6 + 2.6 * k)))
        lum = c[y, :, :3].astype(float) @ (0.35, 0.5, 0.15)
        tone = np.clip((lum // 40).astype(int), 0, 4)
        col = np.array([(6, 20, 34), (9, 30, 48), (14, 44, 66), (24, 64, 88), (44, 96, 120)], np.uint8)[tone]
        lamp = (c[y, :, 0] > 200) & (c[y, :, 2] < 130) & (c[y, :, 3] > 0)
        col[lamp] = (190, 130, 50)
        out[y, dx:dx + w, :3] = col
        out[y, dx:dx + w, 3] = c[y, :, 3]
    out[out[..., 3] == 0] = 0
    return out, np.zeros(out.shape[:2] + (3,))


def foam(s):
    """The line where water meets stone: narrow, wide, a wall's."""
    w = [44, 72, 140][s]
    c = np.zeros((12, w, 4), np.uint8)
    y, x = np.mgrid[0:12, 0:w].astype(float)
    e = np.hypot((x - w / 2 + 0.5) / (w / 2 - 1), (y - 4) / 6.5)
    n = np.sin(x * 0.9 + y) + np.sin(x * 0.37)
    c[(e < 1) & (e > 0.80) & (n > -0.9)] = (96, 156, 168, 255)
    c[(e < 0.80) & (e > 0.62) & (n > 0.6)] = (44, 96, 120, 255)
    return c, np.zeros((12, w, 3))


WET = {"mourner": (mourner, 14), "gate": (gate, 9), "sunken": (lm.sunken, 2), "boat": (boat, 3), "pier": (pier, 1), "oldtree": (lm.oldtree, 6)}  # what stands in water, and how deep


def water():
    return {f"{k}_mirror": [mirrored(f(0), cut)] for k, (f, cut) in WET.items()} | {"arch_mirror": [mirrored(lm.arch(0), 22), mirrored(lm.arch(1), 22)], "foam": [foam(i) for i in range(3)]}


# --- marks on the ground: a pixel a texel, a round thing is wider than high; alpha says how much of the ground is left ---

SQ = 0.743  # of the angle the camera looks down at


class Mark:
    def __init__(self, w, h, seed=1):
        self.w, self.h = w, h
        self.y, self.x = np.mgrid[0:h, 0:w].astype(float)
        self.u, self.v = self.x - (w - 1) / 2, (self.y - (h - 1) / 2) / SQ  # texels as they lie, from the middle
        self.r = np.hypot(self.u, self.v)
        self.a = np.arctan2(self.v, self.u)
        self.c = np.zeros((h, w, 4))
        self.rng = np.random.default_rng(seed)
        big = self.rng.random((h // 9 + 3, w // 9 + 3))
        i, j = (self.y / 9).astype(int), (self.x / 9).astype(int)
        f, g = (self.y / 9) % 1, (self.x / 9) % 1
        self.n = (big[i, j] * (1 - g) + big[i, j + 1] * g) * (1 - f) + (big[i + 1, j] * (1 - g) + big[i + 1, j + 1] * g) * f
        self.n = self.n * 0.7 + self.rng.random((h, w)) * 0.3

    def put(self, on, col, a=1.0):
        c = np.array([int(col[i:i + 2], 16) for i in (0, 2, 4)], float)
        self.c[on, :3] = c * (0.9 + 0.2 * (self.n[on, None] > 0.5))
        self.c[on, 3] = a * 255

    def worn(self, much):
        """Eaten away where the noise is low, more towards the rim."""
        rim = np.maximum(np.abs(self.u) / (self.w / 2), np.abs(self.v) * SQ / (self.h / 2))
        self.c[self.n < much + 0.35 * np.clip(rim - 0.72, 0, 1) / 0.28] = 0
        return self.done()

    def done(self):
        return np.clip(self.c, 0, 255).astype(np.uint8)


def scorch(s):
    m = Mark(104, 78, 301 + s)
    e = m.r / 50 + (m.n - 0.5) * 0.7 + 0.10 * np.sin(m.a * 9 + s)
    m.put(e < 0.95, "120c10", 0.35)
    m.put(e < 0.72, "0e090d", 0.6)
    m.put(e < 0.42, "0a0709", 0.8)
    m.put((e < 0.6) & (np.abs(m.n - 0.5) < 0.012), "b2481a", 0.9)
    return m.done()


def ruts(s):
    """Wheels went here."""
    m = Mark(190, 60, 304)
    mid = 30 + 7 * np.sin(m.x * 0.022) + 3 * np.sin(m.x * 0.06)
    for d in (-11, 11):
        t = np.abs(m.y - mid - d)
        m.put(t < 3.4, "0c0a10", 0.34)
        m.put((t < 2.4) & ((m.x + 2 * np.sign(m.y - mid - d)).astype(int) % 5 < 2), "08070b", 0.55)
        m.put(np.abs(m.y - mid - d + 4) < 0.6, "c8b0a0", 0.14)
    return m.worn(0.24)


def stripes(s):
    """Yellow and black, worn: before a ramp or an edge."""
    m = Mark(150, 14, 307)
    m.put(((m.x + m.y).astype(int) % 16) < 8, "b98524", 0.62)
    m.put(((m.x + m.y).astype(int) % 16) >= 8, "0e0c12", 0.6)
    return m.worn(0.3)


def sign(s):
    """Painted on the ground: a ring to land in, an arrow, a number."""
    if s == 0:
        m = Mark(170, 126, 309)
        m.put(np.abs(m.r - 78) < 3, "c9c2b4", 0.5)
        m.put((np.abs(m.r - 68) < 4) & ((m.a * 12 / math.pi).astype(int) % 2 == 0), "b98524", 0.55)
        for u, v, w, h in ((-22, 0, 5, 32), (22, 0, 5, 32), (0, 0, 20, 5)):
            m.put((np.abs(m.u - u) < w) & (np.abs(m.v - v) < h), "c9c2b4", 0.5)
        return m.worn(0.28)
    m = Mark(96, 46, 310)
    m.put((np.abs(m.v) < 7) & (m.u < 14) & (m.u > -44), "c9c2b4", 0.45)
    m.put((m.u >= 14) & (np.abs(m.v) < (44 - m.u) * 0.9), "c9c2b4", 0.45)
    return m.worn(0.3)


def plates(s):
    """Steel laid on the ground, one of it a grate over fire."""
    m = Mark(122, 74, 312 + s)
    for i in range(3):
        for j in range(2):
            x0, y0 = 2 + i * 40, 2 + j * 36
            on = (m.x >= x0) & (m.x < x0 + 38) & (m.y >= y0) & (m.y < y0 + 34)
            if (i + 2 * j + s) % 5 == 4:
                continue
            m.put(on, "33333f", 0.9)
            m.put(on & ((m.x.astype(int) + m.y.astype(int) * 2) % 8 == 0), "4c4d5a", 0.9)
            m.put(on & ((m.y == y0) | (m.x == x0)), "6a6b78", 0.9)
            m.put(on & ((m.y == y0 + 33) | (m.x == x0 + 37)), "14131b", 0.95)
            if (i + j * 2) == 1:
                g = (m.x >= x0 + 5) & (m.x < x0 + 33) & (m.y >= y0 + 5) & (m.y < y0 + 29)
                m.put(g, "a8431a", 1.0)
                m.put(g & (m.n > 0.55), "e08428", 1.0)
                m.put(g & ((m.x.astype(int) % 4 < 2) | (m.y.astype(int) % 12 < 2)), "17151d", 1.0)
    return m.done()


def slabs(s):
    """Lids of shafts and a drain, let into the ground."""
    m = Mark([54, 92][s], [38, 14][s], 318 + s)
    m.put(m.x >= 0, "14131b", 0.95)
    on = (m.x > 1) & (m.x < m.w - 2) & (m.y > 1) & (m.y < m.h - 2)
    if s == 0:
        m.put(on, "3a3a46", 0.95)
        m.put(on & ((m.x.astype(int) // 4 + m.y.astype(int) // 3) % 2 == 0), "464755", 0.95)
        m.put(on & (np.abs(m.x - 27) < 1), "14131b", 0.95)
        for x in (8, 45):
            m.put((np.abs(m.x - x) < 2) & (np.abs(m.y - 19) < 5), "b98524", 0.8)
    else:
        m.put(on & (m.x.astype(int) % 5 < 3), "464755", 0.95)
    return m.worn(0.12)


def oil(s):
    m = Mark(64, 40, 316)
    e = m.r / 29 + (m.n - 0.5) * 0.8
    m.put(e < 0.8, "0a0a12", 0.75)
    m.put((e < 0.55) & (m.v < -2) & (m.n > 0.45), "2b2a44", 0.8)
    m.put((e < 0.35) & (m.v < -4) & (m.n > 0.6), "5c5670", 0.8)
    return m.done()


def runes(s):
    """A ring of old signs."""
    m = Mark(216, 160, 321)
    m.put(m.r < 104, "1d2c3a", 0.30)
    for r in (103, 76, 34):
        m.put(np.abs(m.r - r) < 1.6, "6d8792", 0.55)
        m.put(np.abs(m.r - r - 2.4) < 0.8, "0a1119", 0.6)
    for i in range(16):
        a = i * math.tau / 16
        u, v = m.u * math.cos(a) + m.v * math.sin(a) - 90, -m.u * math.sin(a) + m.v * math.cos(a)
        k = i % 4
        on = [(np.abs(u) < 8) & (np.abs(v) < 1.3) | (np.abs(np.abs(v) - u * 0.6) < 1.2) & (u > 0) & (u < 8), (np.abs(np.hypot(u, v) - 6) < 1.4), (np.abs(np.abs(u) + np.abs(v) - 7) < 1.4), (np.abs(v - 4) < 1.2) & (np.abs(u) < 7) | (np.abs(v + 4) < 1.2) & (np.abs(u) < 7)][k]
        m.put(on, "4fb4c8" if i % 5 == 0 else "7d959c", 0.75 if i % 5 == 0 else 0.5)
    for i in range(3):
        a = i * math.tau / 3 + 0.5
        d = m.u * math.cos(a) + m.v * math.sin(a)
        m.put((np.abs(d - 17) < 1.2) & (m.r < 34), "6d8792", 0.5)
    return m.worn(0.27)


def puddle(s):
    m = Mark([84, 56][s], [46, 30][s], 323 + s)
    e = np.hypot(m.u / (m.w * 0.46), m.v * SQ / (m.h * 0.46)) + (m.n - 0.5) * 0.7
    m.put(e < 0.96, "0b1720", 0.5)
    m.put(e < 0.8, "143247", 0.95)
    m.put((e < 0.62), "1b4560", 0.95)
    m.put((e < 0.72) & ((m.y.astype(int) + s) % 7 == 0) & (np.sin(m.x * 0.21 + m.y) > 0.35), "6fa6bd", 0.9)
    return m.done()


def roots(s):
    m = Mark(120, 80, 326)
    for i in range(7):
        a = i * 0.9 + 0.2
        t = m.u * math.cos(a) + m.v * math.sin(a)
        d = -m.u * math.sin(a) + m.v * math.cos(a) + 6 * np.sin(t * 0.11 + i)
        wide = np.maximum(0, 4.2 - t * 0.07)
        m.put((t > 0) & (np.abs(d) < wide), "1c1a20", 0.85)
        m.put((t > 0) & (np.abs(d + wide * 0.45) < wide * 0.3), "4a444a", 0.8)
    return m.done()


def sun(s):
    """The sun before the temple, laid in stones."""
    m = Mark(256, 190, 331)
    m.put(m.r < 124, "8c5a38", 0.75)
    k = (m.a * 12 / math.tau) % 1
    m.put((m.r < 112) & (m.r > 48) & (np.abs(k - 0.5) < 0.40 * (1 - (m.r - 48) / 64)), "c08a3c", 0.85)
    m.put((m.r < 112) & (m.r > 48) & (np.abs(k - 0.5) < 0.18 * (1 - (m.r - 48) / 64)), "7c3a24", 0.85)
    m.put(np.abs(m.r - 118) < 4, "d0a068", 0.8)
    m.put((np.abs(m.r - 118) < 2) & (((m.a * 60 / math.tau).astype(int)) % 2 == 0), "5a7a78", 0.85)
    m.put(m.r < 44, "d0a068", 0.8)
    m.put(m.r < 38, "b9742f", 0.85)
    m.put(m.r < 17, "7c3a24", 0.85)
    m.put(m.r < 10, "d9a848", 0.9)
    joint = (np.floor(m.r / 7) != np.floor((m.r + 1) / 7)) | (((m.a * np.maximum(8, np.floor(m.r / 7) * 6) / math.tau) % 1) < 0.07)
    m.c[joint & (m.c[..., 3] > 0), :3] *= 0.62
    return m.worn(0.26)


def beast(s):
    """A line drawing over the whole field, as only birds see it: a stag, a bird, a snake."""
    m = Mark(260, 170, 333 + s)
    if s == 0:
        lines = [[(-70, 20), (-60, -12), (-10, -18), (38, -14), (58, -44), (76, -52), (92, -44), (74, -36), (66, -10), (56, 22), (-10, 26), (-70, 20)], [(-60, 20), (-70, 80)], [(-46, 24), (-44, 82)], [(34, 26), (30, 82)], [(50, 24), (62, 78)],
            [(74, -52), (60, -80), (36, -88)], [(60, -80), (66, -100)], [(80, -52), (92, -82), (118, -88)], [(92, -82), (88, -102)], [(-70, 0), (-92, -14)]]
    elif s == 2:
        q = [(i * 7 - 112, 26 * math.sin(i * 0.62) * (1 - i / 60)) for i in range(26)]
        lines = [q, [(63, 14), (84, -4), (104, -14), (116, -4), (106, 10), (88, 10), (63, 14)], [(116, -4), (126, -10)], [(116, -4), (126, 4)], [(-112, 0), (-124, -16), (-116, -30), (-100, -28), (-98, -18)]]
    else:
        lines = [[(0, -60), (10, -40), (10, 20), (0, 44), (-10, 20), (-10, -40), (0, -60)], [(0, -60), (0, -98)], [(10, -30), (60, -52), (120, -40), (74, -26), (112, -8), (64, -6), (90, 14), (10, 10)], [(-10, -30), (-60, -52), (-120, -40), (-74, -26), (-112, -8), (-64, -6), (-90, 14), (-10, 10)],
            [(0, 44), (-24, 94)], [(0, 44), (0, 100)], [(0, 44), (24, 94)]]
    for l in lines:
        for (x0, y0), (x1, y1) in zip(l, l[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((m.u - x0) * dx + (m.v - y0) * dy) / (dx * dx + dy * dy), 0, 1)
            d = np.hypot(m.u - x0 - t * dx, m.v - y0 - t * dy)
            m.put(d < 4.6, "5a2a1c", 0.5)
            m.put(d < 2.8, "e8bd84", 0.8)
    m.c[m.n < 0.24] = 0
    return m.done()


def ripples(s):
    """Sand as the river left it."""
    m = Mark(230, 110, 336 + s)
    e = np.hypot(m.u / 112, m.v * SQ / 53) + (m.n - 0.5) * 0.35
    q = (m.y * 0.62 + 4.5 * np.sin(m.x * 0.045 + s) + 1.8 * np.sin(m.x * 0.13)) % 6
    m.put((e < 0.95) & (q < 1.6), "f0c08a", 0.34)
    m.put((e < 0.95) & (q > 3) & (q < 4.6), "4a1c14", 0.32)
    m.c[(e > 0.7) & (m.n < 0.5)] = 0
    return m.done()


def gravel(s):
    """Round stones in a dry bed."""
    m = Mark(150, 76, 339 + s)
    for i in range(80):
        a, d = m.rng.uniform(0, math.tau), m.rng.random() ** 0.6
        x, y = 75 + 70 * d * math.cos(a), 38 + 33 * d * math.sin(a)
        r = m.rng.uniform(1.6, 5.2)
        e = np.hypot((m.x - x) / r, (m.y - y) / (r * 0.72))
        m.put(np.hypot((m.x - x - 1.5) / r, (m.y - y - 1.2) / (r * 0.72)) < 1.1, "3a1512", 0.45)
        m.put(e < 1, ["a5623c", "8a4a34", "b98058", "75454a"][i % 4], 0.95)
        m.put((e < 0.8) & (m.x - x + (m.y - y) * 1.4 < -r * 0.3), ["d09a68", "b87650", "dcb088", "9a686a"][i % 4], 0.95)
    return m.done()


def bones(s):
    """Something long lies half in the ground."""
    m = Mark(178, 74, 343)
    sp = 37 + 6 * np.sin(m.x * 0.03)
    m.put((np.abs(m.y - sp) < 4) & (m.x > 26) & (m.x < 170), "4a2018", 0.6)
    m.put((np.abs(m.y - sp) < 2.6) & (m.x > 26) & (m.x < 170) & (m.x.astype(int) % 6 < 4), "ecd4ae", 0.95)
    for i in range(9):
        x0 = 44 + i * 11
        l = 29 - abs(i - 3) * 3.4
        for q in (-1, 1):
            t = q * (m.y - sp)
            c = x0 - 6 * (t / l) + 13 * (t / l) ** 2
            m.put((t > 0) & (t < l) & (np.abs(m.x - c - 1.4) < 1.8), "4a2018", 0.5)
            m.put((t > 0) & (t < l) & (np.abs(m.x - c) < 1.3), "ecd4ae" if t.max() else "ecd4ae", 0.95)
    e = np.hypot((m.x - 18) / 16, (m.y - 37) / 10)
    m.put(e < 1.1, "4a2018", 0.6)
    m.put(e < 0.95, "ecd4ae", 0.95)
    m.put(np.hypot((m.x - 14) / 4, (m.y - 34) / 3) < 1, "3a1512", 0.95)
    m.put(m.x < 5, "000000", 0.0)
    m.c[(m.n < 0.28)] = 0
    return m.done()


def tracks(s):
    """Of hooves or feet, one after the other."""
    m = Mark(160, 34, 345)
    for i in range(13):
        x, y = 8 + i * 12, 17 + (5 if i % 2 else -5) + 3 * math.sin(i * 0.5)
        m.put(np.hypot((m.x - x) / 3.4, (m.y - y) / 2) < 1, "140a0c", 0.42)
    return m.done()


def bridge(s):
    """The whole deck of a wide bridge: one cared for, with rails and a painted lane; one patched, with grates over the fire."""
    w = [336, 360][s]
    m = Mark(w, 392, 351 + s)
    x, y = m.x.astype(int), m.y.astype(int)
    mid = (w - 1) / 2
    if s == 0:
        m.put((y % 56 < 2), "17161f", 0.7)  # beams, with rivets along them
        for q in (5, 50):
            m.put((np.abs(y % 56 - q) < 1.2) & (x % 9 < 2), "7d7c8c", 0.8)
            m.put((y % 56 == q + 1) & (x % 9 < 3), "17161f", 0.6)
        for c in (mid - 74, mid + 74):  # rails let into the deck
            m.put(np.abs(m.x - c) < 25, "1d1b25", 0.42)
            m.put((np.abs(m.x - c) < 23) & (y % 13 < 5), "2e2422", 0.75)
            for q in (-14, 14):
                m.put(np.abs(m.x - c - q) < 3.2, "14131b", 0.85)
                m.put(np.abs(m.x - c - q) < 1.6, "8f92a4", 0.95)
        lane = np.abs(np.abs(m.x - mid) - 30) < 2.4
        m.put(lane & (m.n > 0.3), "c9a040", 0.75)
        for q in (70, 320):  # arrows, one each way
            v = (m.y - q) * (1 if q < 200 else -1)
            u = np.abs(m.x - mid)
            m.put(((u < 5) & (v > -26) & (v < 6) | (v >= 6) & (v < 26) & (u < (26 - v) * 0.9)) & (m.n > 0.28), "c9c2b4", 0.55)
        for c in (12, w - 13):
            m.put(np.abs(m.x - c) < 5, "b98524", 0.6)
            m.put((np.abs(m.x - c) < 5) & ((x + y) % 16 < 8), "121018", 0.75)
        return m.done()
    r = np.random.default_rng(12)
    for i in range(34):  # plates over plates
        pw, ph = int(r.integers(34, 92)), int(r.integers(24, 66))
        px, py = int(r.integers(0, w - pw)), int(r.integers(0, 392 - ph))
        on = (x >= px) & (x < px + pw) & (y >= py) & (y < py + ph)
        m.put(on, ["3c3340", "4a3530", "2f3340", "573a30"][i % 4], 0.8)
        m.put(on & (m.n > 0.66), ["4d4250", "6b4430", "3d4250", "7a4c34"][i % 4], 0.8)
        m.put(on & ((y == py) | (x == px)), "857a80", 0.75)
        m.put(on & ((y >= py + ph - 2) | (x >= px + pw - 1)), "0f0d14", 0.9)
        for cx in (px + 4, px + pw - 6):
            for cy in range(py + 4, py + ph - 3, 14):
                m.put((np.abs(m.x - cx) < 1.5) & (np.abs(m.y - cy) < 1.2), "a39a98", 0.9)
    for gx, gy, gw, gh in ((58, 58, 56, 40), (236, 120, 66, 34), (96, 214, 44, 46), (222, 286, 72, 38), (150, 340, 40, 28)):  # one sees through these
        on = (x >= gx) & (x < gx + gw) & (y >= gy) & (y < gy + gh)
        m.put((x >= gx - 4) & (x < gx + gw + 4) & (y >= gy - 3) & (y < gy + gh + 3), "17151d", 0.95)
        m.put(on, "b0481a", 1.0)
        m.put(on & (m.n > 0.42), "e88a2a", 1.0)
        m.put(on & (m.n > 0.62), "ffc860", 1.0)
        m.put(on & ((x % 7 < 3) | (y % 16 < 2)), "17151d", 1.0)
        halo = np.maximum(np.maximum(gx - m.x, m.x - gx - gw), np.maximum(gy - m.y, m.y - gy - gh) / SQ)
        for k in range(3):
            m.put((halo > 4 + k * 5) & (halo <= 9 + k * 5) & ((x + y * 2) % (2 + k) == 0), "c8642a", 0.5 - k * 0.1)
    # its edge is torn: bites out of both sides, down to the glow
    for side, at, deep, long in ((0, 150, 46, 34), (1, 62, 38, 26), (1, 236, 58, 44), (0, 318, 30, 24)):
        d = (m.x if side == 0 else w - 1 - m.x) + 7 * np.sin(m.y * 0.31) + 4 * np.sin(m.y * 0.83)
        e = d / deep + ((m.y - at) / long) ** 2
        m.put(e < 1.16, "6e5a58", 0.9)
        m.put(e < 1.06, "17131a", 1.0)
        m.put(e < 0.9, "0b090f", 1.0)
        m.put((e < 0.62) & (m.n > 0.5), "4a1c10", 1.0)
        m.put((e < 0.42) & (m.n > 0.5), "a8421a", 1.0)
    return m.done()


def cables(s):
    """From the pad to whatever needs power, with a box on the way."""
    w, h = [(210, 60), (74, 160)][s]
    m = Mark(w, h, 361 + s)
    a, b = (m.x, m.y) if s == 0 else (m.y, m.x)
    c = (h if s == 0 else w) / 2
    for i, col in enumerate(("5a2a22", "1a1922", "6d5524")):
        t = np.abs(b - c - (i - 1) * 7 - 6 * np.sin(a * 0.032 + i * 1.3) - 2 * np.sin(a * 0.11 + i))
        m.put(t < 2.6, "0d0b11", 0.55)
        m.put(t < 1.5, col, 0.95)
    l = w if s == 0 else h
    for q in (0.12, 0.62):
        on = (np.abs(a - l * q) < 9) & (np.abs(b - c) < 13)
        m.put(on, "22202b", 0.95)
        m.put(on & (np.abs(a - l * q) < 7) & (np.abs(b - c) < 11), "41424f", 0.95)
        m.put(on & (np.abs(a - l * q) < 3) & (np.abs(b - c) < 3), "c9a040", 0.95)
    return m.done()


def path(s):
    """Trodden by everybody: side to side, or down; the last two for sand."""
    w, h = [(220, 66), (84, 170)][s % 2]
    m = Mark(w, h, 364 + s)
    a, b = (m.x, m.y / SQ) if s % 2 == 0 else (m.y / SQ, m.x)
    c = (h / SQ if s % 2 == 0 else w) / 2
    l = w if s % 2 == 0 else h / SQ
    t = np.abs(b - c - 9 * np.sin(a * 0.024 + s) - 4 * np.sin(a * 0.07))
    far = np.abs(a / l - 0.5) * 2
    e = t / 27 + (m.n - 0.5) * 0.8 + np.maximum(0, far - 0.7) * 1.6
    dark, mid, lit = [("131a1c", "2b3334", "4a5250"), ("3e1b14", "8a4628", "cf8a52")][s // 2]
    m.put(e < 1.0, dark, 0.35)
    m.put(e < 0.72, mid, 0.6)
    m.put((e < 0.6) & (m.n > 0.62), lit, 0.5)
    for i in range(int(l // 17)):  # footprints
        x0, y0 = i * 17 + 9, c + 9 * math.sin((i * 17 + 9) * 0.024 + s) + 4 * math.sin((i * 17 + 9) * 0.07) + (7 if i % 2 else -7)
        m.put(np.hypot((a - x0) / 4, (b - y0) / 2.4) < 1, dark, 0.7)
    return m.done()


def court(s):
    """A border round the pad: painted corners, set stones, coloured tiles."""
    m = Mark(262, 196, 371 + s)
    u, v = np.abs(m.u), np.abs(m.v)
    if s == 0:
        e = np.maximum(u, v)
        on = (np.abs(e - 122) < 6) & (np.minimum(u, v) > 66)
        m.put(on, "b98524", 0.6)
        m.put(on & ((m.x + m.y).astype(int) % 16 < 8), "121018", 0.65)
        return m.worn(0.26)
    if s == 1:
        for i in range(44):
            t = i * math.tau / 44
            x, y = 120 * math.cos(t), 120 * math.sin(t)
            if m.rng.random() < 0.16:
                continue
            e = np.hypot(m.u - x, m.v - y) / m.rng.uniform(5.5, 8)
            m.put(e < 1.2, "0c1418", 0.6)
            m.put(e < 0.95, ["4a5f69", "3c505c", "566c72"][i % 3], 0.9)
            m.put((e < 0.7) & (m.v - y < -1), ["6b8690", "58707c", "7a9096"][i % 3], 0.9)
            if i % 11 == 0:
                m.put(e < 0.34, "5cc0d0", 0.95)
        return m.done()
    e = np.maximum(u, v)
    on = (e < 126) & (e > 112)
    m.put(on, "8c5a38", 0.8)
    k = ((m.u + m.v) // 9).astype(int)
    m.put(on & (np.abs(e - 119) < 5) & (k % 3 == 0), "5a7a78", 0.85)
    m.put(on & (np.abs(e - 119) < 5) & (k % 3 == 1), "c08a3c", 0.85)
    m.put(on & ((m.u + m.v).astype(int) % 9 == 0), "4a2418", 0.7)
    return m.worn(0.3)


def lying():
    return {"scorch": [scorch(0), scorch(1)], "ruts": [ruts(0)], "stripes": [stripes(0)], "sign": [sign(0), sign(1)], "plates": [plates(0), plates(1), slabs(0), slabs(1)], "oil": [oil(0)],
        "runes": [runes(0)], "puddle": [puddle(0), puddle(1)], "roots": [roots(0)], "sun": [sun(0)], "beast": [beast(0), beast(1), beast(2)], "ripples": [ripples(0), ripples(1)], "gravel": [gravel(0), gravel(1)],
        "bones": [bones(0)], "tracks": [tracks(0)],
        "bridge": [bridge(0), bridge(1)], "cables": [cables(0), cables(1)], "path": [path(i) for i in range(4)], "court": [court(i) for i in range(3)]}


if __name__ == "__main__":
    import sys
    from PIL import Image
    sheet = Image.new("RGBA", (1200, 1500), (96, 62, 58, 255))
    x = y = tall = 0
    all_ = {k: [f[0] for f in v] for k, v in standing().items()} | lying()
    for name, frames in all_.items():
        for c in frames:
            im = Image.fromarray(c)
            if x + im.width > 1200:
                x, y, tall = 0, y + tall + 3, 0
            sheet.alpha_composite(im, (x, y))
            x += im.width + 3
            tall = max(tall, im.height)
    sheet.crop((0, 0, 1200, y + tall)).resize((1800, int((y + tall) * 1.5)), 0).save(sys.argv[1])
