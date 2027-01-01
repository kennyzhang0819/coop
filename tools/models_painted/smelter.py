"""The Smelter: an anvil for giants on a brick furnace, and a hammer that a cogwheel lifts and lets fall. On the anvil lies what will be a
shield for a machine, still red. What they are proud of: the anvil, which has never been moved. What is mended: the hammer's shaft, with rope.
The owner's is the smith's apron that hangs before the fire door, and the flag."""
from humans_houses import *
from model import Model
from shapes import slab
import smelter_moves

BRICK, IRONWORK, OAK, BLACK = "#6a4034", "#5c5964", "#5f3f2b", "#45424e"
Y = 0.02                             # the middle of the anvil
FACE = 1.92                          # its top
AXLE = V(0.42, 1.12, 2.42)           # the hammer turns here
HEAD = V(0.42, Y + 0.02, 2.42)
IRON_AT = V(0.42, Y, FACE + 0.05)
COG = V(1.02, 1.12, 1.98)
TEETH = 14


def furnace(m):
    m.bone("house", (0, 0, 0.1), "root")
    x0, x1, y0, y1, top = -0.80, 1.06, -0.66, 0.86, 0.86

    def wall(c):
        d = courses(c, BRICK, h=0.085, w=0.20, tone=0.20, gap=0.10)
        z = c.P[:, 2]
        d = lay(d, stone("#77717a", h=0.15, w=0.28)(c), (z < 0.30).astype(np.float32))
        d = lay(d, steel(IRONWORK)(c), (z > top - 0.085).astype(np.float32))
        d = lay(d, gold()(c), (np.abs(z - top + 0.085) < 0.011).astype(np.float32))
        return windows(d, c, [(-0.20, 0.36, (-1, 0)), (0.30, 0.36, (-1, 0)), (-0.20, 0.36, (1, 0)), (0.30, 0.36, (1, 0))], 0.20, 0.36)
    out = [block([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.10, top)], 0.014, wall).on("house").set(name="walls", dens=0.95)]
    gx = (x0 + x1) / 2
    mouth = plate([(-0.56, 0.0), (-0.56, 0.36), (-0.40, 0.56), (-0.20, 0.66), (0.0, 0.69), (0.20, 0.66), (0.40, 0.56), (0.56, 0.36), (0.56, 0.0)], 0.13, corner=0.012, rim=0.012, lo=0.10, hi=0.012, skin=mouth_)
    out.append(mouth.face((0, -1, 0), (0, 0, 1), (gx, y0 - 0.04, 0.11)).on("house").set(name="mouth", dens=1.2))
    out.append(block([(gx + a, b, z) for a, b in ((-0.48, y0), (0.48, y0), (-0.60, -1.44), (0.60, -1.44)) for z in (0.06, 0.155)], 0.010, lambda c: lay(steel(IRONWORK)(c), steel("#3d3a45")(c), (np.abs((c.P[:, 1] / 0.13) % 1 - 0.5) < 0.12).astype(np.float32))).on("root").set(name="ramp", dens=0.7))
    # the stack behind on the left
    m.bone("stack", (-0.66, 1.02, 0.1), "house")
    m.bone("smoke", (-0.66, 1.02, 2.62), "stack")
    h = 2.45
    out.append(lathe([(0.0, 0.0), (0.0, 0.25), (0.30, 0.25), (0.36, 0.205), (h - 0.20, 0.160), (h - 0.17, 0.215), (h, 0.225), (h, 0.150), (h - 0.12, 0.130), (h - 0.12, 0.0)], 12, 70,
                     lambda c: lay(lay(courses(c, BRICK, h=0.085, w=0.16, tone=0.2, gap=0.1), steel(IRONWORK)(c), ((c.q[:, 0] > h - 0.185) | (np.abs(c.q[:, 0] - 1.30) < 0.05) | (c.q[:, 0] < 0.33)).astype(np.float32)), light(*EMBER, by=lambda c: 0.3 + 0 * c.q[:, 0])(c), ((c.q[:, 2] < 0.14) & (c.q[:, 0] > 1)).astype(np.float32)), 0.008, "z").move(-0.66, 1.02, 0.1).on("stack").set(name="stack", dens=0.9))
    return out


def mouth_(c):
    """Iron round a fire with a grate before it."""
    x, y = c.q[:, 0], c.q[:, 1]
    k = np.maximum(np.hypot(x / 0.40, np.maximum(y - 0.16, 0) / 0.36) - 1, 0) * 0.38 + np.maximum(-(y - 0.05), 0)
    inside = (np.hypot(x / 0.40, np.maximum(y - 0.16, 0) / 0.36) < 1) & (y > 0.05)
    d = steel(IRONWORK)(c)
    d = lay(d, gold()(c), ((k < 0.05) & ~inside).astype(np.float32))
    d = lay(d, light("#fff0b0", "#d8480c", by=lambda c: np.clip(1.25 - np.hypot(x / 0.34, (y - 0.08) / 0.34) + 0.25 * (c.noise(0.14, 2, 3) - 0.5), 0, 1))(c), inside.astype(np.float32))
    bar = inside & ((np.abs((x / 0.133) % 1 - 0.5) < 0.10) | (np.abs(y - 0.30) < 0.018))
    return lay(d, steel("#2f2c36")(c), bar.astype(np.float32))


def anvil(m):
    m.bone("anvil", (0.2, Y, 0.86), "house")

    def skin(c):
        z = c.P[:, 2]
        d = steel(BLACK)(c)
        d["col"] = d["col"] * (0.80 + 0.30 * step(0.9, 1.8, z))[:, None]
        worn = (c.N[:, 2] > 0.7) & (z > FACE - 0.05)
        d = lay(d, steel("#8b8792")(c), worn.astype(np.float32))
        hot = step(0.50, 0.12, np.hypot((c.P[:, 0] - IRON_AT[0]) / 1.4, c.P[:, 1] - IRON_AT[1])) * worn
        d["col"] = mix(d["col"], np.tile(rgb("#c8622a"), (c.n, 1)), hot * 0.55)
        return d

    def sign(c):
        d = skin(c)
        front = c.N[:, 1] < -0.5
        u, v = (c.P[:, 0] - 0.20), c.P[:, 2] - 1.77
        k = np.abs(v) < 0.055
        return lay(d, gold()(c), (front & ((np.abs(np.abs(v) - 0.075) < 0.012) | (k & (np.abs((u / 0.16) % 1 - 0.5) < 0.16)))).astype(np.float32))
    cx = 0.24
    out = [block([(cx + sx * a, Y + s * b, z) for sx in (1, -1) for s in (1, -1) for a, b, z in ((0.92, 0.60, 0.86), (0.92, 0.60, 1.00), (0.66, 0.44, 1.14))], 0.022, skin).on("anvil").set(name="foot", dens=0.9)]
    out.append(block([(cx + sx * a, Y + s * b, z) for sx in (1, -1) for s in (1, -1) for a, b, z in ((0.66, 0.44, 1.12), (0.44, 0.30, 1.30), (0.44, 0.30, 1.38), (0.62, 0.42, 1.60))], 0.022, skin).on("anvil").set(name="waist", dens=0.9))
    out.append(block([(x, Y + s * b, z) for s in (1, -1) for x, b, z in ((-0.44, 0.50, FACE), (1.34, 0.50, FACE), (-0.44, 0.50, 1.66), (1.34, 0.50, 1.72), (-0.34, 0.40, 1.56), (0.92, 0.40, 1.56))], 0.022, sign).on("anvil").set(name="face", dens=1.1))
    out.append(block([(x, Y + s * b, z) for s in (1, -1) for x, b, z in ((-0.42, 0.44, FACE - 0.085), (-0.66, 0.42, FACE - 0.085), (-0.42, 0.42, 1.60), (-0.64, 0.38, 1.62))], 0.018, skin).on("anvil").set(name="table", dens=0.9))
    out.append(limb([(-0.56, Y, 1.715), (-0.85, Y, 1.73), (-1.16, Y, 1.78), (-1.40, Y, 1.86)], [(0.40, 0.125), (0.33, 0.120), (0.20, 0.095), (0.045, 0.030)], (11, 7), (46, 60), skin, up=(0, 0, 1)).on("anvil").set(name="horn", dens=1.0))
    out.append(block([(1.14 + a, Y + b, z) for a in (-0.065, 0.065) for b in (-0.065, 0.065) for z in (FACE - 0.005, FACE + 0.006)], 0.003, plain_black).on("anvil").set(name="hole", dens=0.4))
    # the work in hand: a shield plate, and the tongs that hold it
    m.bone("iron", tuple(IRON_AT), "anvil")
    m.bone("spark", tuple(IRON_AT + (0, 0, 0.04)), "anvil")
    out.append(block([IRON_AT + V(x, y, z) for x, y in ((-0.30, -0.19), (0.16, -0.21), (0.31, 0.0), (0.16, 0.21), (-0.30, 0.19)) for z in (-0.045, 0.030)], 0.014, light("#fff3c0", "#ff7a1e", by=lambda c: np.clip(1.15 - np.hypot((c.P[:, 0] - IRON_AT[0]) / 0.34, (c.P[:, 1] - Y) / 0.26), 0, 1))).on("iron").set(name="iron", ghost=True, dens=1.0))
    for s in (1, -1):
        out.append(limb([IRON_AT + V(-0.24, 0.05 * s, 0.045), IRON_AT + V(-0.46, 0.02 * s, 0.075), IRON_AT + V(-0.62, -0.06 * s, 0.07), IRON_AT + V(-0.95, -0.10 * s, -0.01)], [0.026, 0.026, 0.024, 0.022], (5, 6), (18, 40), steel(IRONWORK)).on("iron").set(name="tongs", ghost=True, dens=0.6))
    return out


def plain_black(c):
    return plain(c, "#1b1820", 0.9)


def hammer(m):
    """Two posts of oak behind, the shaft between them; a cam on the cogwheel presses its tail down and lets go."""
    m.bone("frame", (AXLE[0], AXLE[1], 0.1), "house")
    m.bone("hammer", tuple(AXLE), "frame")
    m.bone("cog", tuple(COG), "frame")
    out = []
    for s in (1, -1):
        x = AXLE[0] + 0.22 * s
        out.append(block([(x + a, AXLE[1] + b, z) for a in (-0.075, 0.075) for b in (-0.10, 0.10) for z in (0.10, AXLE[2] + 0.14)] + [(x, AXLE[1], AXLE[2] + 0.24)], 0.014, lambda c: lay(boards(OAK, 0.4)(c), steel(IRONWORK)(c), ((np.abs(c.P[:, 2] - AXLE[2]) < 0.10) | (np.abs(c.P[:, 2] - 1.1) < 0.05)).astype(np.float32))).on("frame").set(name="post", dens=0.8))
    out.append(lathe([(-0.34, 0.0), (-0.34, 0.075), (0.34, 0.075), (0.34, 0.0)], 9, 36, gold(), 0.008).move(*AXLE).on("frame").set(name="axle", dens=0.6))

    def shaft(c):
        y = c.P[:, 1]
        d = boards("#8a6238", 0.5)(c)
        rope = np.abs(y - 0.66) < 0.13
        r = leather("#d2b98a")(c)
        r["col"] = r["col"] * (0.66 + 0.45 * (np.abs(((y + 0.03 * np.sign(c.N[:, 0])) / 0.043) % 1 - 0.5) < 0.34))[:, None]
        return lay(d, r, rope.astype(np.float32))
    out.append(limb([AXLE + V(0, 0.22, 0.0), AXLE, AXLE + V(0, -0.5, 0.0), HEAD + V(0, -0.12, 0)], [(0.085, 0.100), (0.095, 0.115), (0.085, 0.10), (0.085, 0.10)], (8, 8), (30, 70), shaft, 3.0, up=(1, 0, 0)).on("hammer").set(name="shaft", ghost=True, dens=0.9))
    out.append(block([HEAD + V(x, y, z) for x, y, z in [(a * 0.24, b * 0.24, h) for a in (1, -1) for b in (1, -1) for h in (-0.22, 0.20)] + [(a * 0.185, b * 0.185, h) for a in (1, -1) for b in (1, -1) for h in (-0.30, 0.27)]], 0.022, lambda c: lay(lay(steel("#77737e")(c), gold()(c), ((np.abs(c.P[:, 2] - HEAD[2] + 0.17) < 0.022) | (np.abs(c.P[:, 2] - HEAD[2] - 0.15) < 0.022)).astype(np.float32)), steel("#b5b0b8")(c), (c.P[:, 2] < HEAD[2] - 0.225).astype(np.float32))).on("hammer").set(name="head", ghost=True, dens=1.1))
    # the wheel stands on the same axle line, to the right
    R = 0.40
    o = []
    for i in range(TEETH):
        for d_, r in ((0.0, 0.84), (0.22, 1.0), (0.50, 1.0), (0.72, 0.84)):
            a = math.tau * (i + d_) / TEETH
            o.append((R * r * math.cos(a), R * r * math.sin(a)))

    def wheel(c):
        x, z = c.q[:, 0], c.q[:, 2]
        r, a = np.hypot(x, z), np.arctan2(z, x)
        d = gold()(c)
        gap = (r < 0.26) & (r > 0.11) & (np.abs(((a / math.tau * 5) % 1) - 0.5) < 0.33)
        return lay(d, steel("#4a3a30")(c), gap.astype(np.float32))
    g = slab(o, 0.10, 0.010, wheel)
    for p in (g.lo, g.hi):
        p.q = p.v.copy()
    out.append(g.rot("z", 90).move(*COG).on("cog").set(name="cog", ghost=True, dens=1.0))
    out.append(block([(COG[0] + a, COG[1] + b, z) for a in (-0.16, -0.08) for b in (-0.09, 0.09) for z in (0.10, COG[2] + 0.12)], 0.012, boards(OAK, 0.4)).on("frame").set(name="post", dens=0.6))
    return out


def bellows(m):
    """Before the right corner, as high as a man: it breathes for the fire."""
    at = V(1.14, -1.00, 0.13)
    m.bone("bellows", tuple(at + (0, 0, 0.02)), "root")
    m.bone("lidb", tuple(at + (0, 0, 0.60)), "root")
    prof = [(0.03, 0.0), (0.03, 0.26)] + [(0.05 + 0.055 * i, 0.27 if i % 2 else 0.215) for i in range(10)] + [(0.57, 0.24), (0.57, 0.0)]
    out = [lathe(prof, 14, 60, lambda c: lay(leather("#7a4a2c")(c), leather("#4f2f1e")(c), (c.q[:, 2] < 0.236).astype(np.float32)), 0.006, "z").move(*at).on("bellows").set(name="bellows", ghost=True, dens=0.8)]
    out.append(lathe([(0.0, 0.0), (0.0, 0.285), (0.045, 0.285), (0.045, 0.0)], 14, 50, boards("#7a5334", 0.12), 0.008, "z").move(*at).on("root").set(name="board", dens=0.6))
    out.append(lathe([(0.0, 0.0), (0.0, 0.285), (0.05, 0.285), (0.06, 0.10), (0.11, 0.09), (0.11, 0.0)], 14, 50, lambda c: lay(boards("#7a5334", 0.12)(c), gold()(c), ((c.q[:, 0] > 0.055) | (c.q[:, 2] > 0.262)).astype(np.float32)), 0.008, "z").move(*(at + (0, 0, 0.57))).on("lidb").set(name="board", dens=0.7, ghost=True))
    out.append(limb([at + V(-0.20, 0.05, 0.07), at + V(-0.34, 0.20, 0.08), at + V(-0.36, 0.42, 0.13)], [0.06, 0.055, 0.050], (7, 5), (24, 40), steel("#9a6a3a")).on("root").set(name="pipe", dens=0.6))
    return out


def apron(m):
    """It hangs from two hooks at the lintel, over the left half of the fire."""
    o = V(-0.56, -0.66 - 0.06, 0.84)
    m.bone("apron", tuple(o), "house")

    def fn(u, v):
        x = (u - 0.5) * 2
        w = np.interp(v, [0, 0.30, 0.42, 1.0], [0.10, 0.115, 0.20, 0.215])
        return np.stack([o[0] + x * w, o[1] - 0.045 - 0.05 * np.sin(v * 2.6) + 0.018 * np.cos(x * 5) * v, o[2] - 0.62 * v + 0.02 * x * x], -1)
    more = lambda c, d: emblem(d, c, (0, -0.06), 0.17, -1)
    return [sheet(fn, (5, 7), (40, 70), 0.016, cloth(team=1.0, more=more)).on("apron").set(name="apron", ghost=True, dens=1.0)]


def smelter(textures=True):
    m = Model("smelter", "humans")
    m.zoom = 1.0
    m.add(footing(), furnace(m), anvil(m), hammer(m), bellows(m), apron(m))
    at = (-1.30, 1.28, 2.95)
    pole = limb([(-1.30, 1.28, 0.1), (-1.30, 1.28, 1.6), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, wind = pennant(m, at, "root", 0.95, 0.27)
    m.add(pole.on("root").set(name="pole"), tip_.on("root").set(name="tip"), flag)
    smelter_moves.clips(m, wind)
    m.build(textures)
    return m
