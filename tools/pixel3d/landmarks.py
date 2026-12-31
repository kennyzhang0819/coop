"""The big things of the three demo maps, and what moves on them, as pixel sprites like props.py (which see).
landmarks() gives name -> frames; several frames are an animation."""
import math
import numpy as np
import props
from props import Pen, RAMPS, NAMES

MORE = {
    "brick": "1d1118 38202a 5a3336 7c4a41 a06a52 c89a72", "iron": "101118 20222d 363a48 50566a 757d90 a9b2bb", "soot": "0e0d13 1b1a22 2a2932 3d3b45 57545c 7b777a",
    "hazard": "2a1a10 5a3a12 9a6a18 d79a22 f6c640 fff0a0", "red": "260d14 501720 822528 b03a30 d9604a f2a078", "blue": "0f1730 1b2c55 2a4a80 3f6fa8 6fa0cc b0d2e6",
    "wall": "141c22 26343a 3c4d50 566a68 788c82 a6b5a0", "oldwood": "12121a 24232a 3a3638 544c48 756a5e 9c907c", "leaf": "0d1a20 16302e 234a3c 386a48 5c8e58 94b878",
    "sandstone": "3a1f24 6b3f34 9c6647 c48d5f e2b984 f8e2b4", "bone": "382a2e 6a5450 9a8272 c4ae92 e2d2b2 f8f0dc", "water": "0a1c2c 123a50 1f6078 3a90a0 74c4c4 c8f0e4",
}
for k, v in MORE.items():
    RAMPS[k] = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in v.split()], float)
    NAMES.append(k)


def frame_done(p, line=True):
    return p.done(line)


def courses(p, x0, x1, y0, y1, h=5, w=9, by=-1.2):
    """Joints of bricks on what is already there."""
    row = ((p.y - y0) // h).astype(int)
    on = (p.x >= x0) & (p.x <= x1) & (p.y >= y0) & (p.y <= y1) & (p.mat >= 0)
    joint = ((p.y - y0) % h == 0) | (((p.x - x0) + (row % 2) * (w // 2)) % w == 0)
    p.add = np.where(on & joint, by, p.add)
    r = p.rng.random((p.h // h + 2, p.w // w + 2))
    p.add = np.where(on & ~joint, p.add + (r[np.clip(row, 0, None), np.clip(((p.x - x0) + (row % 2) * (w // 2)) // w, 0, None).astype(int)] - 0.5) * 1.1, p.add)


def drum(p, cx, y0, y1, r, z, mat, r1=None, add=0.0):
    """A standing cylinder or cone, seen from the side."""
    r1 = r if r1 is None else r1
    k = np.clip((p.y - y0) / max(1, y1 - y0), 0, 1)
    rr = r + (r1 - r) * k
    a = (p.x - cx) / np.maximum(rr, 0.5)
    c = np.sqrt(np.maximum(0, 1 - a * a))
    p.put((np.abs(a) < 1) & (p.y >= y0) & (p.y <= y1), z + rr * c, np.stack([a, a * 0 + 0.1, c], -1), mat, add)


def glowing(p, x0, x1, y0, y1, z, hot=1.6):
    p.box(x0, x1, y0, y1, z, "lamp", (0, 0, 1), hot)


def windows(p, xs, y, w, h, z, lit):
    for i, x in enumerate(xs):
        p.box(x - 1, x + w, y - 1, y + h, z, "soot", (0, 0, 1), -1.5)
        if lit(i):
            glowing(p, x, x + w - 1, y, y + h - 1, z + 1, 0.8 + p.rng.random())
            p.box(x + w // 2, x + w // 2, y, y + h - 1, z + 2, "soot")


# --- foundry ---

def furnace(s):
    p = Pen(150, 196, s)
    p.box(4, 145, 0, 30, 0, "brick")
    courses(p, 4, 145, 0, 30)
    for x in (18, 104):
        for q in range(0, 26):
            p.box(x + 2, x + 24, 3 + q, 3 + q, 3, "soot", (0, 0, 1), -2 if q > 0 else 0)
        glowing(p, x + 5, x + 21, 3, 18 + (s % 2), 4, 1.2)
        p.box(x + 5, x + 21, 3, 6, 5, "lamp", (0, 0, 1), 2.6)
        for q in range(x + 6, x + 22, 4):
            p.box(q, q, 3, 20, 6, "soot")
    drum(p, 75, 30, 60, 44, 0, "iron", 40)
    drum(p, 75, 60, 128, 40, 0, "iron", 24)
    drum(p, 75, 128, 150, 24, 0, "iron", 27)
    drum(p, 75, 150, 158, 30, 2, "soot")
    for y, r in ((38, 45), (60, 42), (82, 37), (104, 32), (126, 27)):
        drum(p, 75, y, y + 3, r, 3, "iron", add=1.2)
    for a in range(-32, 33, 8):  # rivets
        for y in (44, 66, 88, 110):
            if abs(a) < 34 - y * 0.12:
                p.box(75 + a, 75 + a, y, y, 60, "iron", (0, 0, 1), 2)
    p.box(68, 82, 36, 52, 60, "soot", (0, 0, 1), -1)
    glowing(p, 70, 80, 38, 50, 61, 1.4 + 0.5 * (s % 2))
    for x0, y0, x1, y1 in ((75, 156, 112, 176), (112, 176, 132, 150), (132, 150, 132, 30)):  # the downcomer
        p.limb(x0, y0, x1, y1, 7, 7, "rust", z=6)
    p.limb(30, 30, 30, 120, 9, 9, "iron", z=2)
    p.ball(30, 120, 4, 9, 7, 9, "iron")
    p.limb(30, 100, 52, 108, 4, 4, "rust", z=5)
    for y in range(34, 150, 6):  # a stair up its side
        p.box(100 - y // 8, 116 - y // 8, y, y, 58, "hazard" if y % 12 == 4 else "iron", (0, 1, 0.4), 0.5)
    p.box(97, 98, 34, 150, 57, "iron")
    return p.done()


def chimney(s):
    p = Pen(44, 236, s)
    drum(p, 22, 0, 14, 20, 0, "brick", 18)
    drum(p, 22, 14, 222, 16, 0, "brick", 10)
    courses(p, 0, 44, 0, 222, 5, 8, -1.0)
    drum(p, 22, 222, 232, 13, 1, "brick", 14, 0.6)
    for y in (60, 120, 180):
        drum(p, 22, y, y + 3, 17 - y * 0.026, 3, "iron")
    for y in range(150, 222):
        if (y // 9) % 2 == 0:
            on = (p.y == y) & (p.mat == NAMES.index("brick"))
            p.mat[on] = NAMES.index("red")
    p.box(21, 23, 226, 229, 40, "lamp", (0, 0, 1), 1.5)
    return p.done()


def hall(s):
    w = [168, 132][s]
    p = Pen(w + 8, 104, s)
    p.box(4, w, 0, 56, 0, "brick")
    courses(p, 4, w, 0, 56)
    teeth = w // 32
    for i in range(teeth):  # a saw roof
        x = 4 + i * (w - 4) / teeth
        k = np.clip((p.x - x) / ((w - 4) / teeth), 0, 1)
        p.put((p.x >= x) & (p.x < x + (w - 4) / teeth) & (p.y > 56) & (p.y <= 60 + 26 * k), np.full(p.z.shape, 1.0), np.array((-0.6, 0.75, 0.3)), "iron", np.where((p.x.astype(int) % 4) == 0, -0.8, 0.2))
        p.box(int(x + (w - 4) / teeth) - 2, int(x + (w - 4) / teeth) - 1, 58, 86, 2, "soot")
    windows(p, range(14, w - 14, 20), 18, 11, 22, 2, lambda i: (i * 7 + s) % 4 != 0)
    p.box(2, w + 2, 55, 58, 4, "iron", (0, 1, 0.4))
    p.box(2, w + 2, 0, 5, 4, "soot")
    d = w // 2
    p.box(d - 14, d + 14, 0, 34, 5, "iron")
    for y in range(3, 33, 4):
        p.box(d - 13, d + 13, y, y, 6, "iron", (0, 0, 1), -1.4)
    p.box(d - 16, d + 16, 34, 37, 7, "hazard")
    return p.done()


def crane(s):
    """A gantry; the trolley and its load swing from side to side."""
    p = Pen(210, 150, 3)
    for x in (18, 186):
        for dx in (-9, 9):
            p.limb(x + dx, 0, x + dx * 0.4, 112, 3, 2.4, "hazard", z=dx + 10)
        for y in range(10, 108, 16):
            p.limb(x - 8 + y * 0.05, y, x + 8 - y * 0.05, y + 14, 1.1, 1.1, "hazard", z=9)
        p.box(x - 14, x + 14, 0, 6, 24, "soot")
    p.box(4, 204, 112, 128, 12, "hazard")
    for x in range(6, 204, 14):
        p.limb(x, 113, x + 7, 127, 1.2, 1.2, "soot", z=14)
        p.limb(x + 7, 127, x + 14, 113, 1.2, 1.2, "soot", z=14)
    p.box(4, 204, 126, 129, 18, "hazard", (0, 1, 0.3), 0.6)
    at = 105 + 46 * math.sin(s * math.tau / 12)
    p.box(int(at) - 13, int(at) + 13, 106, 122, 30, "red")
    windows(p, [int(at) - 6], 110, 11, 7, 32, lambda i: True)
    sway = 5 * math.cos(s * math.tau / 12)
    for dx in (-5, 5):
        p.limb(at + dx, 106, at + dx + sway, 62, 0.7, 0.7, "soot", z=31)
    c = int(at + sway)
    p.box(c - 20, c + 20, 40, 60, 32, "teal", (0, 0, 1))
    on = (p.mat == NAMES.index("teal"))
    p.add[on] = np.where((p.x[on].astype(int) - c) % 5 < 2, -0.9, 0.1)
    p.box(c - 20, c + 20, 58, 62, 33, "teal", (0, 1, 0.2), 0.3)
    p.box(100, 104, 130, 133, 20, "lamp", (0, 0, 1), 2 if s % 6 < 3 else -2)
    return p.done()


def stack(s):
    p = Pen(128, 80, s + 4)
    y = 0
    for row, n in enumerate((3, 2, 1) if s == 0 else (2, 2)):
        for i in range(n):
            mat = ["rust", "teal", "blue", "red", "steel"][(row * 3 + i * 2 + s) % 5]
            x = 2 + i * 41 + row * (9 if s == 0 else 4)
            p.box(x, x + 39, y, y + 17, 10 - row, mat, (0, 0, 1))
            on = (p.x >= x) & (p.x <= x + 39) & (p.y >= y) & (p.y <= y + 17)
            p.add[on] = np.where(p.x[on].astype(int) % 4 < 2, -0.9, 0.0)
            p.box(x, x + 39, y + 18, y + 22, 9 - row, mat, (0, 1, 0.15), 0.2)
            p.box(x, x + 1, y, y + 18, 11, mat, (0, 0, 1), 0.7)
            p.box(x + 38, x + 39, y, y + 18, 11, mat, (0, 0, 1), -0.4)
            p.box(x + 24, x + 34, y + 7, y + 11, 11, "bone", (0, 0, 1), -0.5)
        y += 21
    return p.done()


def wagon(s):
    p = Pen(112, 52, s)
    for x in (14, 30, 80, 96):
        p.ball(x, 6, 12, 6, 6, 3, "soot")
        p.ball(x, 6, 14, 2.4, 2.4, 2, "iron")
    p.box(4, 106, 8, 13, 8, "iron")
    if s == 0:  # ore
        for x in range(6, 105):
            top = 34 + int(6 * math.sin(x * 0.09) + 3 * math.sin(x * 0.5))
            p.box(x, x, 14, top, 2, "soot", (math.sin(x) * 0.5, 0.6, 0.5), 0.4)
        p.box(6, 104, 14, 30, 6, "rust")
        for x in range(6, 105, 14):
            p.box(x, x + 1, 14, 31, 8, "rust", (0, 0, 1), 0.8)
        p.box(5, 105, 29, 32, 9, "rust", (0, 1, 0.3), 0.6)
    elif s == 1:  # molten iron
        p.ball(55, 30, 6, 42, 18, 14, "iron")
        p.box(16, 94, 30, 48, 0, "soot", (0, 0, 1), -2)
        for x in range(20, 91):
            p.box(x, x, 34, 36 + int(1.5 * math.sin(x * 0.4)), 22, "lamp", (0, 0, 1), 1.8)
        p.box(13, 97, 32, 34, 21, "iron", (0, 1, 0.3), 0.7)
    else:  # a tank
        for q in np.linspace(12, 98, 40):
            p.ball(q, 27, 6, 5, 13, 13, "red" if 40 < q < 70 else "steel")
        p.box(48, 60, 38, 44, 20, "iron")
    return p.done()


def wreck(s):
    p = Pen(178, 84, 9)
    for q in np.linspace(40, 132, 60):  # the boiler, on its side
        p.ball(q, 27 + (q - 40) * 0.06, 6, 4, 21, 21, "iron")
    for x in (52, 76, 100, 124):
        p.ball(x, 28 + (x - 40) * 0.06, 8, 2, 22.5, 22, "hazard" if x == 76 else "iron", 0.6)
    p.box(130, 172, 6, 58, 12, "red")
    windows(p, (138, 154), 32, 11, 13, 13, lambda i: False)
    p.box(126, 175, 57, 61, 14, "red", (0, 1, 0.3))
    p.limb(50, 46, 46, 70, 6, 8, "soot", z=16)
    p.ball(32, 26, 18, 9, 17, 10, "soot")
    p.ball(30, 26, 28, 5, 5, 3, "hazard")
    for x in (56, 84, 112):
        p.ball(x, 10, 26, 12, 11, 4, "red")
        p.ball(x, 10, 31, 8.5, 7.5, 2, "soot")
        for a in range(0, 6):
            p.limb(x, 10, x + 10 * math.cos(a), 10 + 9 * math.sin(a), 0.8, 0.8, "red", z=33)
        p.ball(x, 10, 34, 2.5, 2.5, 2, "iron")
    p.limb(56, 10, 112, 12, 1.6, 1.6, "steel", z=38)
    p.rock(16, 15, 12, "soot", cz=30)
    p.rock(160, 16, 9, "soot", cz=30)
    p.limb(4, 2, 40, 20, 2.0, 2.0, "steel", z=22)
    return p.done()


def slag(s):
    p = Pen(66, 40, s + 31)
    p.rock(33, 30, [26, 34, 18][s], "soot", k=22)
    n = props.np.sin(p.x * 0.5 + 2 * np.sin(p.y * 0.4 + s)) + np.sin(p.y * 0.7 + p.x * 0.23)
    on = (p.mat >= 0) & (np.abs(n) < 0.16) & (p.y > 1)
    p.mat[on] = NAMES.index("lamp")
    p.add[on] = 0.3
    return p.done()


def barrels(s):
    p = Pen(44, 34, s + 2)
    for x, y, z, m in ((10, 0, 4, "rust"), (24, 0, 8, "steel"), (36, 0, 2, "rust"), (17, 14, 5, "red"))[: 3 + s % 2]:
        drum(p, x, y, y + 15, 7, z, m)
        for q in (y + 4, y + 10):
            drum(p, x, q, q, 7.4, z + 1, m, add=0.9)
        drum(p, x, y + 15, y + 17, 7, z, m, add=1.2)
    return p.done()


def rail(s):
    """A post at the edge of a bridge: steel, wet stone, sandstone."""
    if s == 0:
        p = Pen(6, 22, 1)
        p.box(1, 4, 0, 16, 3, "iron")
        p.box(0, 5, 15, 18, 4, "hazard", (0, 0.5, 0.8))
    else:
        p = Pen(16, 18, s)
        p.box(2, 13, 0, 11, 2, "wall" if s == 1 else "sandstone")
        p.box(1, 14, 11, 14, 3, "wall" if s == 1 else "sandstone", (0, 0.8, 0.5), 0.5)
    return p.done()


# --- moor ---

def arch(s):
    """A wall of the abbey with its window."""
    p = Pen(132, 150, s + 11)
    top = 128 + 9 * np.sin(p.x * 0.11 + s * 2) + 6 * np.sin(p.x * 0.31) - np.maximum(0, p.x - 80) * (1.1 if s == 0 else 0.4) - np.maximum(0, 30 - p.x) * (0.4 if s == 0 else 2.0)
    d = np.abs(p.x - 62)
    hole = (p.y > 18) & (p.y < 96 - 0.028 * d * d * 1.6 - d * 0.3) & (d < 26)
    p.put((p.x > 4) & (p.x < 126) & (p.y < top) & ~hole, np.zeros(p.z.shape), np.array((0, 0, 1.0)), "wall")
    courses(p, 4, 126, 0, 150, 7, 13, -1.3)
    rim = (p.y > 14) & (p.y < 101 - 0.045 * d * d - d * 0.3) & (d < 31) & ~hole
    p.put(rim, np.full(p.z.shape, 4.0), np.stack([(p.x - 62) / -40.0, p.x * 0 + 0.4, p.x * 0 + 0.8], -1), "wall", 0.7)
    for x in (62,):  # what is left of its tracery
        p.limb(x, 18, x, 70 if s == 0 else 44, 2.2, 1.8, "wall", z=3)
        if s == 0:
            p.limb(x, 60, x - 17, 74, 1.7, 1.4, "wall", z=3)
            p.limb(x, 60, x + 14, 72, 1.7, 1.4, "wall", z=3)
    for x in (10, 118):
        p.box(x - 7, x + 7, 0, 60 if x == 118 else 84, 7, "wall")
        p.box(x - 6, x + 6, 60 if x == 118 else 84, 64 if x == 118 else 90, 7, "wall", (0, 0.9, 0.4), 0.7)
    moss(p, 0.36)
    for x, r, h in ((26, 9, 7), (92, 13, 9), (110, 7, 5)):
        p.rock(x, r, h, "wall", cz=14)
    return p.done()


def moss(p, much, mat="leaf"):
    """Green on what looks up and hangs down from there."""
    n = np.sin(p.x * 0.35) + np.sin(p.x * 0.83 + p.y * 0.12) + np.sin(p.y * 0.21 + p.x * 0.07)
    on = (p.mat >= 0) & (n > 3 - much * 5.2) & (np.roll(p.mat, 1, 0) >= -1)
    p.mat[on] = NAMES.index(mat)
    p.add[on] += 0.3


def tower(s):
    p = Pen(84, 190, 21)
    drum(p, 42, 0, 20, 38, 0, "wall", 34)
    drum(p, 42, 20, 150, 32, 0, "wall", 29)
    ragged = 150 + 22 * np.sin(p.x * 0.09 + 0.5) + 6 * np.sin(p.x * 0.4)
    k = (p.x - 42) / 30
    c = np.sqrt(np.maximum(0, 1 - k * k))
    p.put((np.abs(k) < 1) & (p.y > 148) & (p.y < ragged), 30 * c, np.stack([k, k * 0, c], -1), "wall")
    courses(p, 0, 84, 0, 190, 7, 12, -1.3)
    for y, x in ((52, 36), (96, 50), (128, 34)):
        p.box(x - 1, x + 7, y - 1, y + 16, 60, "wall", (0, 0, 1), 1)
        p.box(x, x + 6, y, y + 14, 61, "soot", (0, 0, 1), -2)
    glowing(p, 51, 55, 97, 108, 62, 0.6)
    p.box(32, 52, 0, 30, 58, "wall", (0, 0, 1), 0.8)
    p.box(35, 49, 0, 26, 59, "soot", (0, 0, 1), -2)
    drum(p, 42, 110, 114, 33, 4, "wall", add=0.8)
    moss(p, 0.34)
    return p.done()


def menhir(s):
    p = Pen(40, [70, 56, 84][s], s + 41)
    p.rock(20, 13, [62, 48, 76][s], "wall", k=9)
    for i, y in enumerate((18, 28, 38)[: 2 + s % 2]):  # runes
        x = 16 + (i * 5 + s * 3) % 6
        for q in ((0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 2), (1, 1)) if (i + s) % 2 else ((0, 0), (1, 1), (2, 2), (1, 3), (0, 3), (2, 0)):
            p.put((p.x == x + q[0]) & (p.y == y + q[1]), np.full(p.z.shape, 90.0), np.array((0, 0, 1.0)), "ore", 2.2)
    moss(p, 0.26)
    p.rock(8, 8, 6, "wall", cz=20)
    return p.done()


def oldtree(s):
    """Bare and bent; the third has lanterns and leaves."""
    great = s == 2
    w, h = (190, 176) if great else (110, 118)
    p = Pen(w, h, s + 51)
    r = np.random.default_rng(s + 60)
    ends = []

    def grow(x, y, a, l, t, deep):
        bend = r.uniform(-0.25, 0.25)
        x1, y1 = x + math.cos(a) * l * 0.5, y + math.sin(a) * l * 0.5
        x2, y2 = x1 + math.cos(a + bend) * l * 0.5, y1 + math.sin(a + bend) * l * 0.5
        p.limb(x, y, x1, y1, t, t * 0.85, "oldwood", z=deep * 2)
        p.limb(x1, y1, x2, y2, t * 0.85, t * 0.68, "oldwood", z=deep * 2)
        if deep < 5:
            for side in (-1, 1) if deep > 0 or not great else (-1, 0.1, 1):
                grow(x2, y2, a + bend + side * r.uniform(0.35, 0.8), l * r.uniform(0.62, 0.8), t * 0.62, deep + 1)
        else:
            ends.append((x2, y2))
    grow(w / 2, 6, math.pi / 2 + (0.12 if s else -0.15), 46 if great else 30, 14 if great else 7.5, 0)
    for a in (-1, -0.5, 0.45, 1):
        p.limb(w / 2, 14 if great else 8, w / 2 + a * (38 if great else 20), 0, 7 if great else 4, 2, "oldwood", z=8)
    if great:
        for i, (x, y) in enumerate(ends):
            if i % 2 == 0:
                p.ball(x, y, 14, 8, 5.5, 5, "leaf", rough=0.3)
        for i, (x, y) in enumerate(ends[::9]):
            p.limb(x, y, x, y - 14, 0.5, 0.5, "oldwood", z=20)
            p.box(int(x) - 2, int(x) + 2, int(y) - 21, int(y) - 14, 24, "lamp", (0, 0, 1), 0.8)
        p.box(int(w / 2) - 7, int(w / 2) + 5, 16, 34, 30, "soot", (0, 0, 1), -2)
        p.box(int(w / 2) - 4, int(w / 2) + 2, 18, 28, 31, "ore", (0, 0, 1), 0.6)
    return p.done()


def graves(s):
    p = Pen(56, 34, s + 71)
    for i, x in enumerate((10, 27, 45)):
        h = [20, 26, 16][(i + s) % 3]
        lean = [-0.1, 0.05, 0.16][(i * 2 + s) % 3]
        u = p.x - x - lean * p.y
        p.put((np.abs(u) < 6) & (p.y < h - 0.16 * u * u), np.full(p.z.shape, float(i)), np.stack([u / 14, p.y * 0, p.y * 0 + 1], -1), "wall", 0.3)
        p.put((np.abs(u) < 1) & (p.y > h * 0.35) & (p.y < h * 0.8) | (np.abs(u) < 3) & (np.abs(p.y - h * 0.65) < 1), np.full(p.z.shape, 9.0), np.array((0, 0, 1.0)), "wall", -1.6)
        p.ball(x, 0, 8, 9, 4, 5, "leaf")
    return p.done()


def sunken(s):
    """Columns of a temple in the water, with a lintel."""
    p = Pen(150, 92, 81)
    for i, (x, h) in enumerate(((14, 70), (44, 74), (76, 42), (106, 66), (136, 26))):
        drum(p, x, 0, h, 8, 0, "wall", 7)
        on = (np.abs(p.x - x) < 8) & (p.y < h) & (p.mat >= 0)
        p.add[on] += np.where((p.x[on].astype(int) - x) % 4 == 0, -0.9, 0.2)
        if h > 60:
            p.box(x - 11, x + 11, h, h + 5, 8, "wall", (0, 0.4, 0.9), 0.6)
        drum(p, x, 0, 3, 10, 10, "water", add=0.8)
    p.box(2, 58, 77, 86, 6, "wall", (0, 0.1, 1))
    p.box(2, 58, 86, 89, 6, "wall", (0, 1, 0.3), 0.6)
    p.limb(92, 8, 122, 20, 7, 7, "wall", z=14)
    moss(p, 0.36)
    return p.done()


def wisp(s):
    p = Pen(17, 21, 1)
    y = 10 + 2 * math.sin(s * math.tau / 8)
    r = 3.2 + 0.7 * math.sin(s * math.tau / 4)
    p.ball(8, y, 0, r + 1.6, r + 1.6, 1, "ore", 0.2)
    p.ball(8, y, 5, r, r, 1, "ore", 2.6)
    p.ball(8 + math.sin(s * 0.8), y - 5, 0, 1.2, 2.2, 1, "ore", 0.8)
    return p.done(line=False)


def flame(p, x, y, s, size):
    for i in range(9):
        k = i / 8
        w = size * (1 - k) * (0.75 + 0.25 * math.sin(s * 1.9 + i)) + 0.5
        sway = 1.6 * k * math.sin(s * math.tau / 6 + i * 0.7) * size / 5
        p.ball(x + sway, y + k * size * 2.6 + size * 0.4, 40 + i, w, size * 0.55, 2, "lamp" if i > 1 else "hazard", 0.4 + (1 - k) * 1.8)


def brazier(s):
    p = Pen(26, 46, 1)
    for dx in (-7, 7):
        p.limb(13 + dx, 0, 13 + dx * 0.3, 16, 1.2, 1.2, "iron", z=dx)
    p.ball(13, 19, 6, 9, 5, 6, "iron")
    p.box(4, 22, 20, 22, 14, "iron", (0, 0.9, 0.4), 0.6)
    flame(p, 13, 20, s, 6)
    return p.done()


def torch(s):
    p = Pen(16, 44, 1)
    p.limb(8, 0, 8, 25, 1.6, 1.4, "oldwood")
    p.box(5, 11, 24, 27, 6, "iron")
    flame(p, 8, 26, s, 4)
    return p.done()


# --- mesa ---

def temple(s):
    p = Pen(226, 178, 91)
    for i in range(6):  # steps
        p.box(6 + i * 7, 219 - i * 7, i * 5, i * 5 + 3, 40 - i, "sandstone", (0, 0.15, 1), 0.1 * i)
        p.box(6 + i * 7, 219 - i * 7, i * 5 + 4, i * 5 + 4, 40 - i, "sandstone", (0, 1, 0.3), 1.0)
    p.box(52, 173, 30, 118, 0, "sandstone", (0, 0, 1), -1.3)
    courses(p, 52, 173, 30, 118, 9, 16, -0.9)
    p.box(98, 127, 30, 88, 4, "sandstone", (0, 0, 1), 0.6)
    p.box(102, 123, 30, 83, 5, "soot", (0, 0, 1), -2)
    for k in range(5):
        p.box(104 + k, 121 - k, 30, 34 + k * 4, 6 + k, "lamp", (0, 0, 1), -1.4 + k * 0.45)
    for i, x in enumerate((60, 82, 143, 165)):
        h = [118, 118, 118, 84][i]
        drum(p, x, 34, h, 9, 14, "sandstone", 8)
        on = (np.abs(p.x - x) < 9) & (p.y > 34) & (p.y < h) & (p.z > 13)
        p.add[on] += np.where((p.x[on].astype(int) - x) % 5 == 0, -1.0, 0.2)
        p.box(x - 11, x + 11, 30, 35, 24, "sandstone", (0, 0.3, 1), 0.5)
        if h == 118:
            p.box(x - 12, x + 12, 112, 118, 24, "sandstone", (0, 0.2, 1), 0.7)
    roof = 118 + 16 + 34 * (1 - np.abs(p.x - 112) / 78)
    broken = p.x < 158 + 5 * np.sin(p.y * 0.4)
    p.put((p.y > 118) & (p.y < 134) & (p.x > 42) & broken, np.full(p.z.shape, 20.0), np.array((0, 0, 1.0)), "sandstone", np.where((p.x.astype(int) // 7) % 2 == 0, 0.5, -0.8) * (np.abs(p.y - 126) < 4))
    p.put((p.y >= 134) & (p.y < roof) & (p.x > 38) & broken, np.full(p.z.shape, 22.0), np.array((-0.2, 0.3, 0.9)), "sandstone", np.where(p.y > roof - 5, 1.0, -0.5))
    p.ball(112, 142, 24, 9, 9, 3, "hazard")
    p.ball(112, 142, 27, 4, 4, 2, "lamp", 1.4)
    for x, r, h in ((176, 17, 14), (198, 12, 9), (30, 13, 8)):
        p.rock(x, r, h, "sandstone", cz=60)
    return p.done()


def statue(s):
    """A sitting beast of stone; the second has lost its head."""
    p = Pen(92, 128, s + 95)
    p.box(8, 84, 0, 20, 0, "sandstone")
    p.box(4, 88, 20, 25, 2, "sandstone", (0, 0.7, 0.7), 0.6)
    for x in range(14, 80, 11):
        p.box(x, x + 5, 6, 14, 3, "sandstone", (0, 0, 1), -1.4)
    p.ball(38, 50, 0, 23, 26, 16, "sandstone")
    p.ball(28, 38, 10, 16, 14, 12, "sandstone")
    p.ball(56, 66, 2, 15, 25, 14, "sandstone")
    for x in (56, 68):
        p.limb(x, 62, x + 5, 28, 6.5, 5, "sandstone", z=14)
        p.ball(x + 9, 28, 16, 8, 4.5, 6, "sandstone")
    if s == 0:
        p.ball(62, 98, 6, 15, 14, 13, "sandstone")
        p.ball(76, 93, 10, 10, 7.5, 8, "sandstone")
        p.limb(52, 108, 46, 122, 4.5, 1.6, "sandstone", z=8)
        p.limb(66, 109, 64, 124, 4.5, 1.6, "sandstone", z=12)
        p.box(68, 71, 98, 100, 40, "lamp", (0, 0, 1), 1.6)
        for q in range(5):
            p.limb(48 - q, 104 - q * 9, 56 - q, 96 - q * 9, 1.0, 1.0, "hazard", z=24)
    else:
        p.rock(74, 13, 14, "sandstone", cz=30)
    p.limb(18, 32, 8, 56, 4, 2.4, "sandstone", z=4)
    return p.done()


def tomb(s):
    p = Pen(84, 96, s + 101)
    p.put((p.y < 90 - 0.012 * (p.x - 42) ** 2) & (np.abs(p.x - 42) < 40), np.zeros(p.z.shape), np.array((0, 0.1, 1.0)), "sandstone", -0.7)
    courses(p, 0, 84, 0, 96, 10, 18, -0.8)
    p.box(16, 68, 0, 70, 4, "sandstone", (0, 0, 1), 0.7)
    p.box(24, 60, 0, 58, 5, "sandstone", (0, 0, 1), -0.8)
    p.box(29, 55, 0, 50, 6, "soot", (0, 0, 1), -2)
    if s == 0:
        for k in range(4):
            p.box(33 + k * 2, 51 - k * 2, 0, 12 + k * 7, 7 + k, "lamp", (0, 0, 1), -1.6 + k * 0.5)
    for x in (20, 64):
        drum(p, x, 0, 62, 5, 8, "sandstone")
    p.box(12, 72, 62, 70, 14, "sandstone", (0, 0.2, 1), 0.4)
    for x in range(18, 68, 8):
        p.box(x, x + 3, 64, 67, 15, "hazard" if x % 16 == 2 else "sandstone", (0, 0, 1), -0.6)
    return p.done()


def rockarch(s):
    p = Pen(196, 142, 111)
    n = 5 * np.sin(p.x * 0.08) + 3 * np.sin(p.x * 0.23 + 1) + 2 * np.sin(p.y * 0.3)
    top = 126 + n - 0.004 * (p.x - 100) ** 2
    d = np.hypot((p.x - 104) / 56, (p.y - 18 + n * 0.5) / 78)
    body = (p.y < top) & (d > 1) & (p.x > 12 + n) & (p.x < 186 + n * 0.6)
    nx = np.clip((104 - p.x) / 90, -0.6, 0.6) * -1
    ny = np.where(p.y > top - 7, 0.9, np.where(d < 1.12, -0.5, 0.1))
    p.put(body, np.zeros(p.z.shape), np.stack([nx, ny, np.full(p.x.shape, 0.7)], -1), "sand", (np.sin(p.y * 0.42 + n * 0.3) > 0.55) * 0.9 - (np.sin(p.y * 0.23 + 1 + n * 0.2) > 0.8) * 1.3)
    p.rock(20, 18, 16, "sand", cz=20)
    p.rock(178, 17, 12, "sand", cz=20)
    return p.done()


def ribs(s):
    """What is left of something huge."""
    p = Pen(130, 64, 121)
    for i in range(7):
        x = 18 + i * 15
        h = 52 - abs(i - 2.5) * 7
        pts = [(x, 6), (x - 7, h * 0.55), (x - 1, h * 0.9), (x + 10, h)]
        for a, b in zip(pts, pts[1:]):
            p.limb(*a, *b, 2.8 - 0.1 * i, 2.2, "bone", z=i)
    p.limb(6, 6, 118, 4, 4, 2.6, "bone", z=10)
    for x in range(10, 116, 8):
        p.ball(x, 7, 14, 3, 4, 3, "bone")
    p.ball(12, 12, 20, 11, 9, 8, "bone")
    p.ball(8, 13, 28, 3, 3, 2, "soot", -1)
    return p.done()


def banner(s):
    p = Pen(30, 82, 5)
    p.limb(6, 0, 6, 78, 1.6, 1.3, "oldwood")
    p.limb(4, 74, 26, 74, 1.1, 1.0, "oldwood", z=2)
    for y in range(26, 74):
        k = (74 - y) / 48
        sway = 2.4 * k * math.sin(s * math.tau / 8 - k * 4)
        p.box(int(8 + sway), int(24 + sway), y, y, 3, "red", (0.5 * math.cos(s * math.tau / 8 - k * 4), 0, 0.9), 0.2)
    p.ball(16 + 1.2 * math.sin(s * math.tau / 8 - 2), 50, 6, 5, 5, 2, "hazard")
    p.rock(6, 6, 5, "sandstone", cz=6)
    return p.done()


def bubbles(s):
    """On black water."""
    p = Pen(24, 12, 1)
    for i, x in enumerate((5, 13, 19)):
        k = (s / 8 + i * 0.37) % 1
        if k < 0.7:
            p.ball(x, 4 + (i % 2) * 3, 0, 1 + 2.6 * k, 0.7 + 1.3 * k, 1, "water", 1.0)
    p.put((p.y == 0) & (p.x == 0), np.zeros(p.z.shape), np.array((0, 0, 1.0)), "water", -2)
    return p.done(line=False)


def landmarks():
    return {"furnace": [furnace(i) for i in range(2)], "chimney": [chimney(0)], "hall": [hall(0), hall(1)], "crane": [crane(i) for i in range(12)], "stack": [stack(0), stack(1)],
        "wagon": [wagon(i) for i in range(3)], "wreck": [wreck(0)], "slag": [slag(i) for i in range(3)], "barrels": [barrels(i) for i in range(2)], "rail": [rail(i) for i in range(3)],
        "arch": [arch(0), arch(1)], "tower": [tower(0)], "menhir": [menhir(i) for i in range(3)], "oldtree": [oldtree(0), oldtree(1)], "greattree": [oldtree(2)], "graves": [graves(i) for i in range(3)],
        "sunken": [sunken(0)], "wisp": [wisp(i) for i in range(8)], "brazier": [brazier(i) for i in range(6)], "torch": [torch(i) for i in range(6)], "bubbles": [bubbles(i) for i in range(8)],
        "temple": [temple(0)], "statue": [statue(0), statue(1)], "tomb": [tomb(0), tomb(1)], "rockarch": [rockarch(0)], "ribs": [ribs(0)], "banner": [banner(i) for i in range(8)]}


if __name__ == "__main__":
    import sys
    from PIL import Image
    sheet = Image.new("RGBA", (1000, 1100), (70, 62, 74, 255))
    x = y = tall = 0
    for name, frames in landmarks().items():
        for c, n in frames[:3] if len(frames) < 6 else frames[:2]:
            im = Image.fromarray(c)
            if x + im.width > 1000:
                x, y, tall = 0, y + tall + 2, 0
            sheet.alpha_composite(im, (x, y))
            x += im.width + 2
            tall = max(tall, im.height)
    sheet.crop((0, 0, 1000, y + tall)).resize((2000, (y + tall) * 2), 0).save(sys.argv[1])
