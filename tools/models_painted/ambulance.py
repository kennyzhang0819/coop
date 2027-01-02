"""The Ambulance: a hospital balloon. Gores in the owner's colour and sailcloth, a golden heart on the crown; a boat hangs below with
a lantern of healing light at its bow and a basket on ropes. What they are proud of: the lantern; what is mended: the balloon."""
import math

from humans_men import *
from model import Model
from shapes import slab
import ambulance_moves

BAG = V(-0.10, 0, 1.235)                       # the middle of the balloon
LONG, WIDE, HIGH = 0.95, 0.60, 0.50
BOAT = V(0.0, 0, 0.42)
SHORT, LIFT, BIG, WAIST = 0.88, 0.10, 1.28, V(0, 0, 0.60)        # seen from above the balloon comes first: it is shorter than drawn, the boat larger
SAIL, WOOD = "#a79f8c", "#6a4630"
LIFE = ("#f2fff0", "#2fd489")                   # the light that heals


def heart(x, y, size):
    """Under 0 inside a heart round 0, 0, its point toward -x."""
    u, v = y / size, x / size + 0.10
    return (u * u + v * v - 0.42) ** 3 - 1.05 * u * u * v ** 3


def balloon():
    prof = [(-1.02, 0.0), (-1.0, 0.09), (-0.90, 0.22), (-0.68, 0.385), (-0.38, 0.525), (0.0, 0.605), (0.30, 0.605), (0.58, 0.525), (0.80, 0.375), (0.93, 0.20), (0.97, 0.0)]

    def puff(v):
        """Each gore swells out between its seams."""
        v = np.asarray(v, np.float64)
        a = np.arctan2(v[:, 1], v[:, 2])
        k = 1 + 0.125 * (np.abs(np.cos(a * 5)) ** 0.7 - 0.55)
        return np.stack([v[:, 0], v[:, 1] * k, v[:, 2] * k], -1)

    def skin(c):
        x, z, y = (c.P[:, 0] - BAG[0]) / SHORT, c.P[:, 2] - BAG[2] - LIFT, c.P[:, 1]
        a = np.arctan2(y / WIDE, z / HIGH)                  # 0 on the crown
        n = np.abs(np.round(a / (TAU / 10))).astype(int)
        seam = np.abs((a / (TAU / 10) + 0.5) % 1 - 0.5)
        d = cloth(SAIL)(c)
        d = lay(d, cloth(team=1.0)(c), ((n == 0) | (n == 3)).astype(np.float32))
        d["col"] = d["col"] * (1 - 0.34 * smooth((seam - 0.36) / 0.12))[:, None]
        girdle = np.abs(z + 0.10 + 0.035 * np.cos(x * 11)) < 0.020        # the rope it all hangs from
        d = lay(d, gold()(c), (girdle & (np.abs(x) < 0.84)).astype(np.float32))
        h = heart(x - 0.05, y, 0.235)
        d = lay(d, cloth("#2c2a33")(c), ((heart(x - 0.05, y, 0.285) < 0) & (z > 0)).astype(np.float32))
        return lay(d, gold("#d9a23c")(c), ((h < 0.0) & (z > 0)).astype(np.float32))
    b = lathe(prof, 20, 120, skin, 0.05)
    b.scale(1, WIDE / 0.605, HIGH / 0.605)
    for g in (b.lo, b.hi):
        g.v = puff(g.v)
    b.move(*BAG)
    out = [b.on("bag").set(name="bag", dens=1.0)]
    # a cap of steel on the nose and one at the tail, and the hoops that hold the net
    rim = lambda at, w: (lambda c: lay(steel(IRON_MID)(c), gold()(c), (np.abs((c.P[:, 0] - BAG[0]) / SHORT - at) < w).astype(np.float32)))
    nose = lathe([(0.80, 0.0), (0.80, 0.395), (0.845, 0.395), (0.94, 0.235), (1.02, 0.10), (1.08, 0.050), (1.17, 0.0)], 14, 80, rim(0.825, 0.034), 0.012)
    tail = lathe([(-1.10, 0.0), (-1.03, 0.10), (-0.92, 0.225), (-0.865, 0.285), (-0.82, 0.285), (-0.82, 0.0)], 14, 80, rim(-0.85, 0.036), 0.012)
    for p, n in ((nose, "nose"), (tail, "tail")):
        out.append(p.scale(1, WIDE / 0.605, HIGH / 0.605).move(*BAG).on("bag").set(name=n))
    # darns, one of them over the seam
    for toward, turn_, col, w in (((-0.5, -0.75, 0.55), 14, "#a98a58", 1.25), ((0.55, 0.62, 0.65), -10, "#7d8a8f", 1.0)):
        at, o = spot(b, toward)
        out.append(bolted([(-0.085 * w, -0.065 * w), (0.075 * w, -0.07 * w), (0.085 * w, 0.06 * w), (-0.07 * w, 0.07 * w)], at, o, (1, 0, 0.2), onto=b, turn=turn_, col=col, thick=0.010).on("bag"))
    # fins of sailcloth on ribs: bats' wings, the hem hollow from rib to rib. Outlines in x backward and y outward
    top = [(0.44, 0.34), (0.66, 0.62), (0.90, 0.92), (0.95, 0.72), (1.06, 0.68), (1.05, 0.50), (1.14, 0.42), (1.06, 0.28), (0.92, 0.10)]
    low = [(0.42, 0.42), (0.62, 0.64), (0.88, 0.84), (0.93, 0.66), (1.05, 0.62), (1.03, 0.45), (1.10, 0.34), (0.92, 0.12)]

    def web(root, tips):
        """Dark seams from the root to each tip."""
        def more(c, d):
            p = c.q[:, :2] * (np.sign(c.q[:, :1].mean()), 1)
            k = np.zeros(c.n, np.float32)
            for t in tips:
                e, r = np.array(t) - root, p - root
                u = np.clip((r @ e) / (e @ e), 0, 1)
                k = np.maximum(k, step(0.020, 0.010, np.linalg.norm(r - u[:, None] * e, axis=1)))
            d = lay(d, steel(IRON_PALE)(c), k)
            return lay(d, gold()(c), step(0.046, 0.036, np.linalg.norm(p - np.array(tips[0]), axis=1)))
        return cloth(team=1.0, more=more)
    look = dict(corner=0.016, rim=0.008, lo=0.10, hi=0.012)
    rudder = plate(top, 0.030, skin=web((0.50, 0.30), [(0.90, 0.92), (1.06, 0.68), (1.14, 0.42)]), **look).face((0, 1, 0), (0, 0, 1), BAG)
    out.append(rudder.on("fin").set(name="rudder"))
    side = plate([(-x, y) for x, y in low][::-1], 0.030, skin=web((0.50, 0.32), [(0.88, 0.84), (1.05, 0.62), (1.10, 0.34)]), **look).face((0, 0.12, 1), (0, 1, 0), BAG - (0, 0, 0.02))
    out += both(side.on("fins.L").set(name="fin"))
    return out


def ropes():
    out = []
    for x0, x1, y1 in ((-0.52, -0.62, 0.20), (-0.02, -0.06, 0.285), (0.50, 0.52, 0.20)):
        r = math.sqrt(1 - ((x0 + 0.0) / LONG) ** 2)
        a = V(x0 + BAG[0], 0.90 * WIDE * r, BAG[2] - 0.30 * HIGH)
        b = V(x1, y1, 0.57)
        mid = (a + b) / 2 + (0, 0.035, 0)
        p = limb([a, mid, b], [0.016, 0.014, 0.016], (5, 4), (12, 40), leather("#b79a68"))
        t = lambda v, a=a, b=b: np.clip((v[:, 2] - b[2]) / (a[2] - b[2]), 0, 1)
        out += both(p.on(lambda v, t=t: {"bag": t(v), "boat": 1 - t(v)}).set(name="rope", dens=0.6))
    return out


def drawn(c):
    """Where a place of the boat was before it was made larger: skins see it as it ends up."""
    return (c.P - WAIST) / BIG + WAIST


def boat(m):
    x, y, z = BOAT
    form = [(-0.86, 0.0, 0.50), (-0.80, 0.15, 0.55), (-0.55, 0.255, 0.55), (0.0, 0.300, 0.53), (0.50, 0.240, 0.56), (0.82, 0.110, 0.63), (0.98, 0.0, 0.70), (-0.74, 0.09, 0.27), (-0.5, 0.16, 0.20), (0.0, 0.19, 0.17), (0.45, 0.14, 0.20), (0.74, 0.05, 0.32), (0.90, 0.0, 0.48)]

    def planks(c):
        d = leather(WOOD)(c)
        line = np.abs((drawn(c)[:, 2] / 0.085) % 1 - 0.5) > 0.44
        d["col"] = d["col"] * np.where(line, 0.60, 1.0)[:, None]
        d["h"] -= 0.004 * line
        deck = c.N[:, 2] > 0.75
        d = lay(d, leather("#8a6a48")(c), deck.astype(np.float32))
        return lay(d, steel(IRON_MID)(c), (drawn(c)[:, 2] < 0.225).astype(np.float32))
    hull = block(form, 0.02, planks, both=True)
    rail = [(-0.86, 0.0, 0.535), (-0.80, 0.16, 0.575), (-0.55, 0.265, 0.575), (0.0, 0.312, 0.555), (0.50, 0.25, 0.585), (0.82, 0.118, 0.655), (0.99, 0.0, 0.725)]
    gun = limb(rail, [0.024, 0.030, 0.030, 0.030, 0.030, 0.030, 0.034], (6, 12), (28, 120), gold(), power=3)
    out = [hull.set(name="hull", dens=1.1), *both(gun.set(name="rail"))]
    for x0, y0, zt, zb in ((-0.50, 0.27, 0.56, 0.20), (0.02, 0.315, 0.54, 0.165), (0.50, 0.25, 0.57, 0.20)):
        out += both(limb([(x0, y0, zt), (x0, y0 * 0.84, (zt + zb) / 2 - 0.02), (x0, y0 * 0.55, zb - 0.012)], [(0.030, 0.020)] * 3, (4, 4), (16, 40), steel(IRON_MID), power=3).set(name="frame"))
    # beds on deck: two rolls of linen under a blanket in the owner's colour, a chest with the heart on it
    for q in (1, -1):
        out.append(block([(a, b * q, c_) for a in (-0.46, 0.02) for b in (0.035, 0.205) for c_ in (0.54, 0.615)], 0.020, lambda c: lay(cloth("#a8a294")(c), cloth(team=1.0)(c), (drawn(c)[:, 0] < -0.10).astype(np.float32))).set(name="bed"))
    chest = block([(a, b, c_) for a in (0.16, 0.42) for b in (-0.12, 0.12) for c_ in (0.55, 0.70)], 0.014, lambda c: lay(leather("#7a5434")(c), gold()(c), ((heart(drawn(c)[:, 0] - 0.28, drawn(c)[:, 1], 0.085) < 0) & (c.N[:, 2] > 0.6) | (np.abs(drawn(c)[:, 2] - 0.655) < 0.012)).astype(np.float32)))
    out.append(chest.set(name="chest"))
    stove = lathe([(0.0, 0.085), (0.02, 0.105), (0.14, 0.105), (0.17, 0.075), (0.26, 0.055), (0.27, 0.070), (0.30, 0.070), (0.30, 0.0)], 11, 56, lambda c: lay(lay(steel(IRON_MID)(c), gold()(c), ((np.abs(c.q[:, 0] - 0.155) < 0.018) | (c.q[:, 0] > 0.265)).astype(np.float32)), light(*EMBER)(c), ((c.q[:, 0] > 0.04) & (c.q[:, 0] < 0.11) & (np.abs(np.sin(c.q[:, 1] / 0.105 * 3)) > 0.72)).astype(np.float32)), 0.006, "z").move(-0.64, 0, 0.55)
    out.append(stove.set(name="stove"))
    flame_ = lathe([(0.0, 0.050), (0.06, 0.062), (0.18, 0.038), (0.34, 0.0)], 8, 28, light("#fff2b8", "#ff7414", by=lambda c: smooth(1.1 - c.q[:, 0] / 0.26)), 0.0, "z", cut=0).move(-0.64, 0, 0.84)
    m.bone("flame", (-0.64, 0, 0.84), "boat")
    out.append(flame_.on("flame").set(name="flame", dens=0.5, alone=True, ghost=True))
    # screws at both flanks
    m.bone("jet", (-0.64, 0.475, 0.44), "boat")
    m.bone("jet2", (-0.64, -0.475, 0.44), "boat")
    m.bone("screw.L", (-0.52, 0.475, 0.44), "boat")
    out += both(limb([(-0.50, 0.22, 0.44), (-0.51, 0.34, 0.46), (-0.52, 0.45, 0.44)], [(0.030, 0.040), (0.026, 0.034), (0.030, 0.034)], (6, 3), (24, 24), steel(IRON_MID)).set(name="arm"))
    hoop = lathe([(-0.040, 0.198), (-0.040, 0.222), (0.040, 0.222), (0.040, 0.198)], 18, 72, gold(), 0.006).move(-0.52, 0.475, 0.44)
    boss = lathe([(-0.06, 0.0), (-0.05, 0.035), (0.05, 0.040), (0.10, 0.0)], 8, 32, gold(), 0.004)
    for k in range(4):
        boss.add(plate([(-0.024, 0.02), (-0.050, 0.15), (-0.030, 0.190), (0.038, 0.185), (0.045, 0.10), (0.022, 0.02)], 0.012, corner=0.01, rim=0.003, lo=0.10, hi=0.012, skin=steel("#8b8f9a")).face((1, 0.45, 0), (0, 0, 1), (0, 0, 0)).rot("x", 90 * k))
    out += both(boss.move(-0.52, 0.475, 0.44).on("screw.L").set(name="screw", alone=True, ghost=True))
    out += both(_ring(hoop))
    return [p.on("boat") if p.bone == "root" else p for p in out]


def _ring(hoop):
    """lathe closes its ends with lids: a hoop wants none."""
    for g in (hoop.lo, hoop.hi):
        keep = [i for i, u in enumerate(g.uv) if u is not None]
        g.f, g.uv, g.slot = [g.f[i] for i in keep], [g.uv[i] for i in keep], [g.slot[i] for i in keep]
    return hoop.on("boat").set(name="hoop", ghost=True)


def lantern(m):
    """Hung from a boom over the bow: a cage of gold round a light as large as a man's chest."""
    m.bone("boom", (0.78, 0, 0.66), "boat")
    m.bone("lamp", (1.17, 0, 0.84), "boom")
    boom = limb([(0.70, 0, 0.60), (0.92, 0, 0.84), (1.08, 0, 0.94), (1.20, 0, 0.90), (1.18, 0, 0.84)], [0.040, 0.034, 0.028, 0.022, 0.014], (7, 9), (36, 90), steel(IRON_MID, more=lambda c, d: lay(d, gold()(c), (np.abs((c.q[:, 0] / 0.17) % 1 - 0.5) < 0.11).astype(np.float32))))
    z = 0.84
    glass = lathe([(-0.34, 0.0), (-0.335, 0.070), (-0.29, 0.112), (-0.20, 0.124), (-0.12, 0.100), (-0.08, 0.058), (-0.08, 0.0)], 12, 56, light(*LIFE, by=lambda c: smooth((np.abs(np.sin(c.q[:, 1] / 0.10 * 1.0 + 0.6)) - 0.15) * 1.3)), 0.0, "z").move(1.17, 0, z)
    cap = lathe([(-0.10, 0.100), (-0.07, 0.108), (-0.03, 0.062), (0.0, 0.030), (0.02, 0.026), (0.025, 0.0)], 10, 44, gold(), 0.005, "z").move(1.17, 0, z)
    foot = lathe([(-0.41, 0.0), (-0.39, 0.030), (-0.36, 0.060), (-0.335, 0.092), (-0.315, 0.092), (-0.315, 0.0)], 10, 44, gold(), 0.004, "z").move(1.17, 0, z)
    bars = []
    for k in range(4):
        a = TAU * (k + 0.5) / 4
        o = lambda r, h: (1.17 + r * math.cos(a), r * math.sin(a), z + h)
        bars.append(limb([o(0.088, -0.325), o(0.136, -0.25), o(0.140, -0.18), o(0.100, -0.085)], [0.014] * 4, (4, 4), (14, 30), gold()))
    m.bone("tip", (1.17, 0, z - 0.21), "lamp")
    return [boom.on("boom").set(name="boom")] + [p.on("lamp").set(name=n, alone=True, ghost=True) for p, n in [(glass.set(dens=1.2), "glass"), (cap, "cap"), (foot, "foot"), *[(b, "bar") for b in bars]]]


def basket(m):
    """It hangs under the boat and comes down on four ropes, which are drawn out with it."""
    m.bone("basket", (0.04, 0, 0.10), "boat")
    m.bone("cord", (0.04, 0, 0.20), "boat")
    pan = block([(a * s, b * s, c_) for (c_, s) in ((0.02, 0.86), (0.11, 1.0)) for a in (-0.26, 0.26) for b in (-0.18, 0.18)], 0.014, leather("#a5814e")).move(0.04, 0, 0)
    rim = limb([(0.30, 0.0, 0.118), (0.30, 0.18, 0.118), (0.04, 0.195, 0.118), (-0.22, 0.18, 0.118), (-0.22, 0.0, 0.118)], [0.022] * 5, (5, 8), (20, 60), leather("#7a5434"), power=3)
    cords = []
    for x in (-0.18, 0.26):
        c = limb([(x, 0.15, 0.20), (x, 0.15, 0.155), (x, 0.15, 0.11)], [0.012] * 3, (4, 2), (10, 10), leather("#b79a68"))
        cords += both(c)
    return [pan.on("basket").set(name="basket", ghost=True), *both(rim.on("basket").set(name="brim", ghost=True)), *[c.on("cord").set(name="cord", ghost=True, dens=0.4) for c in cords]]


def ambulance(textures=True):
    m = Model("ambulance", "humans", ground=False)
    m.zoom = 1.0
    m.bone("ship", (0, 0, 0.9), "root")
    m.bone("bag", BAG, "ship")
    m.bone("fin", (-0.72, 0, BAG[2] + 0.2), "bag")
    m.bone("fins.L", (-0.72, 0.22, BAG[2]), "bag")
    m.bone("boat", (0, 0, 1.00), "ship")
    bag, cords, below = balloon(), ropes(), [*boat(m), *lantern(m), *basket(m)]
    high = lambda v: (np.asarray(v, float) - BAG) * (SHORT, 1, 1) + BAG + (0, 0, LIFT)
    big = lambda v: (np.asarray(v, float) - WAIST) * BIG + WAIST
    for p in bag:
        p.warp(high)
    for p in below:
        p.warp(big)
    for p in cords:
        p.warp(lambda v: (lambda t: high(v) * t + big(v) * (1 - t))(np.clip((np.asarray(v, float)[:, 2:] - 0.57) / 0.45, 0, 1)))
    for b in m.bones:
        if b not in ("root", "ship", "boat"):
            m.bones[b] = (tuple((high if b in ("bag", "fin", "fins.L", "fins.R") else big)(m.bones[b][0])), *m.bones[b][1:])
    m.add(bag, cords, below)
    ambulance_moves.clips(m)
    m.info["air"] = True
    m.info["down"] = 1.0
    import wall_clips
    wall_clips.ambulance(m)
    m.build(textures)
    return m
