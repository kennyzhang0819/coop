"""The Guard Tower: a telescope as long as the tower is high, for it sees who hides; and on either side of it a rack of rockets left over from
the last parade. What they are proud of: the lens, ground by hand. What is mended: the tube, with a splint of oak and rope. All above the
gallery turns (bone `head`), the tube rises and sinks (bone `scope`), and an alarm bell hangs under its tail."""
from humans_houses import *
from model import Model
from rover import ring
import guard_tower_moves

IRONWORK, OAK = "#5c5964", "#5f3f2b"
GALLERY = 1.30                     # its floor
PIVOT = V(0, 0, 1.92)
NOSE, TAIL = 0.80, -0.78           # the tube, along x from the pivot
RACK = 0.375


def octagon(r, z, turn=22.5):
    r = r / math.cos(math.radians(22.5))
    return [(r * math.cos(math.radians(turn + 45 * i)), r * math.sin(math.radians(turn + 45 * i)), z) for i in range(8)]


def shaft(m):
    m.bone("house", (0, 0, 0.1), "root")

    def wall(c):
        d = stone("#77717a", h=0.145, w=0.24)(c)
        d = lay(d, steel(IRONWORK)(c), (np.abs(c.P[:, 2] - 1.10) < 0.040).astype(np.float32))
        d = lay(d, gold()(c), (np.abs(np.abs(c.P[:, 2] - 1.10) - 0.040) < 0.009).astype(np.float32))
        return windows(d, c, [(0, 0.50, (1, 0)), (0, 0.50, (-1, 0)), (0, 0.50, (0, 1))], 0.17, 0.38)
    out = [block(octagon(0.66, 0.10) + octagon(0.62, 0.34), 0.016, stone("#6c6670", h=0.24, w=0.30)).on("house").set(name="foot", dens=0.7)]
    out.append(block(octagon(0.56, 0.30) + octagon(0.50, GALLERY - 0.06), 0.014, wall).on("house").set(name="walls", dens=1.0))
    # brackets, and the gallery they carry
    for i in range(8):
        a = math.radians(45 * i)
        b = block([(x, s * 0.045, z) for s in (1, -1) for x, z in ((0.48, 1.00), (0.52, 1.00), (0.48, 1.24), (0.74, 1.24), (0.74, 1.18))], 0.010, boards(OAK, 0.3))
        out.append(b.rot("z", math.degrees(a)).on("house").set(name="bracket", dens=0.6))
    deck = block(octagon(0.80, GALLERY - 0.07) + octagon(0.80, GALLERY), 0.012, lambda c: lay(boards("#6a5344", 0.11)(c), boards("#4f3a2c", 0.3, True)(c), (np.abs(c.N[:, 2]) < 0.5).astype(np.float32)))
    out.append(deck.on("house").set(name="deck", dens=0.7))
    for i in range(8):                                                                 # a railing of oak
        a = math.radians(22.5 + 45 * i)
        r = 0.775 / math.cos(math.radians(22.5))
        p = V(r * math.cos(a), r * math.sin(a), 0)
        q = V(r * math.cos(a + math.pi / 4), r * math.sin(a + math.pi / 4), 0)
        out.append(block([p + V(x, y, z) for x in (-0.035, 0.035) for y in (-0.035, 0.035) for z in (GALLERY - 0.02, GALLERY + 0.24)] + [p + V(0, 0, GALLERY + 0.30)], 0.008, boards(OAK, 0.3)).on("house").set(name="post", dens=0.5))
        for z in (GALLERY + 0.11, GALLERY + 0.205):
            out.append(limb([p + V(0, 0, z), q + V(0, 0, z)], [0.018, 0.018], (4, 2), (14, 16), leather("#7a5334")).on("house").set(name="rail", dens=0.4))
    # the door, two steps before it
    portal = plate([(-0.24, 0.0), (-0.24, 0.50), (-0.14, 0.68), (0.0, 0.79), (0.14, 0.68), (0.24, 0.50), (0.24, 0.0)], 0.09, corner=0.012, rim=0.010, lo=0.10, hi=0.012,
                   skin=lambda c: lay(stone("#8a848c", h=0.13, w=0.2)(c), lay(lay(boards("#7a5334", 0.095)(c), gold()(c), ((np.abs(c.q[:, 1] - 0.14) < 0.022) | (np.abs(c.q[:, 1] - 0.42) < 0.022) | (np.hypot(c.q[:, 0] - 0.10, c.q[:, 1] - 0.28) < 0.024)).astype(np.float32)), plain(c, "#1b1416", 0.9), (arch(c.q[:, 0], c.q[:, 1], 0.34, 0.65) > -0.018).astype(np.float32)), (arch(c.q[:, 0], c.q[:, 1], 0.34, 0.65) < 0).astype(np.float32)))
    out.append(portal.face((0, -1, 0), (0, 0, 1), (0, -0.60, 0.10)).on("house").set(name="portal"))
    out.append(block([(a, b, z) for a in (-0.28, 0.28) for b in (-0.90, -0.62) for z in (0.08, 0.17)], 0.012, stone("#7f7982", h=0.3, w=0.3)).on("root").set(name="step", dens=0.6))
    return out


def mount(m):
    """A cogwheel to turn on, and a fork of iron."""
    m.bone("head", (0, 0, GALLERY), "house")
    out = [lathe([(0.0, 0.0), (0.0, 0.47), (0.07, 0.47), (0.07, 0.36), (0.13, 0.30), (0.13, 0.0)], 20, 90, lambda c: lay(steel(IRONWORK)(c), gold()(c), (np.abs(c.q[:, 2] - 0.33) < 0.03).astype(np.float32)), 0.010, "z").move(0, 0, GALLERY)]
    out[0].on("head").set(name="turntable")
    for i in range(16):
        out.append(block([(x, s * w, z) for x, w in ((0.455, 0.050), (0.530, 0.030)) for s in (1, -1) for z in (0.006, 0.066)], 0.007, gold()).rot("z", 22.5 * i).move(0, 0, GALLERY).on("head").set(name="cog", dens=0.6))
    for s in (1, -1):
        out.append(limb([(0, 0.12 * s, GALLERY + 0.10), (0, 0.28 * s, GALLERY + 0.26), (0, 0.305 * s, PIVOT[2] - 0.12), (0, 0.300 * s, PIVOT[2] + 0.06)], [(0.085, 0.045), (0.080, 0.042), (0.062, 0.036), (0.055, 0.034)], (8, 6), (32, 50), steel(IRONWORK), power=3, up=(1, 0, 0)).on("head").set(name="fork"))
        out.append(lathe([(0.0, 0.0), (0.0, 0.085), (0.035, 0.085), (0.055, 0.05), (0.055, 0.0)], 8, 40, gold(), 0.006, "y").scale(1, s, 1).move(0, 0.325 * s, PIVOT[2]).on("head").set(name="pin", dens=0.6))
    # the alarm bell, under the tail where the observer's hand finds it
    at = V(-0.40, 0, GALLERY + 0.56)
    m.bone("bell", at, "head")
    out.append(limb([(-0.20, 0, GALLERY + 0.10), (-0.40, 0, GALLERY + 0.20), (-0.56, 0, GALLERY + 0.44), (-0.50, 0, GALLERY + 0.60), (-0.38, 0, GALLERY + 0.585)], [0.030, 0.028, 0.024, 0.022, 0.020], (6, 8), (24, 50), steel(IRONWORK), up=(0, 1, 0)).on("head").set(name="bracket", dens=0.7))
    out.append(lathe([(-0.235, 0.0), (-0.235, 0.135), (-0.215, 0.150), (-0.185, 0.118), (-0.09, 0.088), (-0.03, 0.065), (0.0, 0.0)], 12, 56, gold(), 0.006, "z").move(*at).on("bell").set(name="bell", ghost=True))
    return out


def scope(m):
    m.bone("scope", PIVOT, "head")
    m.bone("draw", PIVOT + V(-0.46, 0, 0), "scope")
    m.bone("glow", PIVOT + V(NOSE, 0, 0), "scope")

    def brass_(c):
        x = c.q[:, 0]
        d = steel("#a8743a")(c)
        d["col"] = d["col"] * (0.94 + 0.10 * np.cos(x * 31))[:, None]
        d = lay(d, leather("#33313b")(c), ((x > -0.42) & (x < 0.66)).astype(np.float32))       # black lacquer between rings of brass
        for at, w in ((0.70, 0.050), (0.30, 0.030), (-0.02, 0.070), (-0.40, 0.030)):
            d = lay(d, steel(IRONWORK)(c), (np.abs(x - at) < w).astype(np.float32))
            d = lay(d, gold()(c), (np.abs(np.abs(x - at) - w) < 0.011).astype(np.float32))
        return lay(d, plain(c, "#1b1720", 0.9), ((c.q[:, 2] < 0.215) & (x > 0.55)).astype(np.float32))
    tube = lathe([(-0.47, 0.0), (-0.47, 0.165), (-0.44, 0.185), (-0.05, 0.200), (0.28, 0.215), (0.34, 0.250), (0.74, 0.268), (NOSE, 0.285), (NOSE, 0.235), (0.70, 0.225), (0.66, 0.0)], 20, 110, brass_, 0.010).move(*PIVOT)
    out = [tube.on("scope").set(name="tube", dens=1.1, ghost=True)]
    lens = lathe([(0.66, 0.0), (0.66, 0.225), (0.685, 0.220), (0.73, 0.12), (0.745, 0.0)], 14, 70, light(*BLUE, by=lambda c: np.clip(0.95 - 2.6 * np.hypot(c.P[:, 1] + 0.05, c.P[:, 2] - PIVOT[2] - 0.06), 0, 1)), 0.0).move(*PIVOT)
    out.append(lens.on("scope").set(name="lens", dens=1.2))
    d2 = lathe([(-0.64, 0.0), (-0.64, 0.115), (-0.42, 0.125), (-0.42, 0.0)], 12, 60, lambda c: lay(steel("#b98a4a")(c), gold()(c), (c.q[:, 0] < -0.60).astype(np.float32)), 0.006).move(*PIVOT)
    eye = lathe([(TAIL, 0.0), (TAIL, 0.095), (TAIL + 0.035, 0.100), (TAIL + 0.05, 0.065), (-0.62, 0.065), (-0.62, 0.0)], 10, 50, steel("#2f2b33"), 0.005).move(*PIVOT)
    out += [d2.on("draw").set(name="draw", ghost=True), eye.on("draw").set(name="eyepiece", ghost=True)]
    # the splint: three staves of oak, bound with rope
    for a in (62, 90, 118):
        b = block([(x, s * 0.032, z) for x in (0.06, 0.60) for s in (1, -1) for z in (0.0, 0.030)], 0.006, boards("#8a6238", 0.3))
        out.append(b.move(0, 0, 0.222 if a == 90 else 0.222).rot("y", -4.5).rot("x", a - 90).move(*(PIVOT + V(0, 0, 0))).on("scope").set(name="splint", dens=0.7, ghost=True))
    for x, r in ((0.15, 0.245), (0.50, 0.295)):
        for k in (-0.028, 0.0, 0.028):
            t = np.linspace(0, math.tau, 14, endpoint=False)
            o = np.stack([0 * t, np.cos(t), np.sin(t)], 1)
            out.append(strap(PIVOT + V(x + k, 0, 0) + o * r, o, 0.026, 0.022, leather("#c9ad72"), closed=True, lo=12, hi=50).on("scope").set(name="rope", dens=0.5, ghost=True))
    # a finder on top, as small as a hand telescope
    out.append(lathe([(-0.40, 0.0), (-0.40, 0.038), (-0.16, 0.038), (-0.15, 0.050), (0.0, 0.054), (0.0, 0.0)], 8, 36, lambda c: lay(gold()(c), light(*BLUE, by=lambda c: 0.5 + 0 * c.q[:, 0])(c), (c.q[:, 0] > -0.003).astype(np.float32)), 0.004).move(0.02, 0, PIVOT[2] + 0.285).on("scope").set(name="finder", dens=0.7, ghost=True))
    for x in (-0.28, -0.08):
        out.append(block([(x + a, b, PIVOT[2] + z) for a in (-0.018, 0.018) for b in (-0.022, 0.022) for z in (0.18, 0.26)], 0.004, steel(IRONWORK)).on("scope").set(name="foot", dens=0.5, ghost=True))
    # two racks of three rockets, fireworks with their sticks still on
    for s, n in ((1, "L"), (-1, "R")):
        o = PIVOT + V(0.02, RACK * s, 0.05)
        m.bone(f"rocket{n}", o, "scope")
        m.bone("tip" if s > 0 else "tip2", o + V(0.50, 0, 0), "scope")
        for x in (-0.22, 0.16):
            out.append(block([o + V(x + a, b, z) for a in (-0.030, 0.030) for b in (-0.105, 0.105) for z in (-0.155, -0.120)], 0.006, steel(IRONWORK)).on("scope").set(name="rack", dens=0.5, ghost=True))
            for b in (-0.105, 0.105):
                out.append(block([o + V(x + a, b + e, z) for a in (-0.030, 0.030) for e in (-0.014, 0.014) for z in (-0.15, 0.10)], 0.005, steel(IRONWORK)).on("scope").set(name="rack", dens=0.4, ghost=True))
        for y, z in ((-0.050, -0.055), (0.050, -0.055), (0.0, 0.040)):
            def paper(c):
                k = ((c.q[:, 0] + 0.05 * np.arctan2(c.q[:, 1], c.q[:, 2]) / math.pi * 2) / 0.16) % 1 < 0.5
                d = lay(cloth("#d8ccae")(c), steel("#4a4650")(c), k.astype(np.float32))
                return lay(d, gold()(c), (c.q[:, 0] > 0.23).astype(np.float32))
            out.append(lathe([(-0.26, 0.0), (-0.26, 0.052), (0.23, 0.052), (0.24, 0.066), (0.40, 0.0)], 8, 36, paper, 0.005).move(*(o + V(0.05, y, z))).on(f"rocket{n}").set(name="rocket", dens=0.8, ghost=True))
            out.append(limb([o + V(-0.10, y, z - 0.055), o + V(-0.48, y * 1.1, z - 0.055)], [0.012, 0.009], (4, 2), (12, 16), leather("#b08a58")).on(f"rocket{n}").set(name="stick", dens=0.5, ghost=True))
    return out


def guard_tower(textures=True):
    m = Model("guard_tower", "humans")
    m.zoom = 1.0
    m.add(footing(0.98, 0.13, cut=0.24), shaft(m), mount(m), scope(m))
    at = (-0.70, 0.70, 2.62)
    pole = limb([(-0.70, 0.70, 0.1), (-0.70, 0.70, 1.5), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "house", 0.74, 0.25)
    m.add(pole.on("house").set(name="pole"), tip_.on("house").set(name="tip"), flag)
    m.add(banner((-0.44, -0.515, 1.20), 0.22, 0.70, out=(-math.sin(math.pi / 4), -math.cos(math.pi / 4), 0)).on("house"), banner((0.44, -0.515, 1.20), 0.22, 0.70, out=(math.sin(math.pi / 4), -math.cos(math.pi / 4), 0)).on("house"))
    guard_tower_moves.clips(m, chain)
    m.build(textures)
    return m
