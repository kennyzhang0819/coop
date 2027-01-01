"""The Rover: a hunting chariot on two great wheels, and a falcon of brass on its deck. Under the falcon's hood sits one lens; when it
has chosen its prey the hood flies up and the eye does not let go. Rockets stand in two quivers beside it. What they are proud of: the
eye; what is mended: the right mudguard."""
import math

from humans_men import *
from model import Model
from shapes import slab
import rover_moves

R, REAR = 0.50, 0.25
WHEEL, TAIL = V(0.16, 0.665, R), V(-0.93, 0, REAR)
DECK = V(0.02, 0, 0.66)
EYE = V(0.06, 0, 1.09)
OAK = "#7a5334"


def ring(hoop):
    """lathe closes its ends with lids: a hoop wants none."""
    for g in (hoop.lo, hoop.hi):
        keep = [i for i, u in enumerate(g.uv) if u is not None]
        g.f, g.uv, g.slot = [g.f[i] for i in keep], [g.uv[i] for i in keep], [g.slot[i] for i in keep]
    return hoop


def wheel(r, wide, n):
    """A tyre of iron on a felloe of oak, spokes, a boss of gold."""
    w = wide / 2
    tyre = lathe([(-w, r * 0.80), (-w, r * 0.95), (-w * 0.7, r), (w * 0.7, r), (w, r * 0.95), (w, r * 0.80)], 20, 120, lambda c: lay(steel("#45434d")(c), gold()(c), ((c.q[:, 2] < r * 0.87) & (np.abs(c.q[:, 0]) > w * 0.8)).astype(np.float32)), 0.008, "y")
    for i in range(n * 2):
        tyre.add(block([(x, y, z) for x in (-0.030, 0.030) for y in (-w * 1.03, w * 1.03) for z in (r * 0.97, r + 0.016)], 0.006, steel("#63606b")).rot("y", 180 * i / n), lo=False)
    boss = lathe([(-w * 1.25, 0.0), (-w * 1.25, r * 0.17), (w * 1.1, r * 0.19), (w * 1.7, r * 0.12), (w * 1.9, 0.0)], 10, 48, gold(), 0.006, "y")
    spokes = []
    for i in range(n):
        s = block([(-0.026, -0.022, r * 0.12), (0.026, -0.022, r * 0.12), (-0.026, 0.022, r * 0.12), (0.026, 0.022, r * 0.12), (-0.042, -0.026, r * 0.86), (0.042, -0.026, r * 0.86), (-0.042, 0.026, r * 0.86), (0.042, 0.026, r * 0.86)], 0.008, leather(OAK))
        spokes.append(s.rot("y", 360 * i / n))
    return [ring(tyre).set(name="tyre"), boss.set(name="boss"), *[s.set(name="spoke", dens=0.8) for s in spokes]]


def guard(side):
    """A mudguard over the wheel in the owner's colour, broad enough to be read from above."""
    def fn(u, v):
        a = np.radians(28 + 128 * v)
        r = R + 0.085 + 0.025 * np.cos((u - 0.5) * np.pi)
        y = (u - 0.5) * 0.27
        return np.stack([r * np.cos(a), -y, r * np.sin(a)], -1)

    def skin(c):
        long = R * 1.1 * math.radians(128)
        mid = np.abs(c.q[:, 1] - long * 0.50) - 0.10 * np.abs(c.q[:, 0]) / 0.11        # a broad band over the crown, pointed forward and back
        d = lay(steel(IRON_MID)(c), steel(IRON_PALE, team=1.0)(c), (mid < 0.28).astype(np.float32))
        d = lay(d, gold()(c), (np.abs(mid - 0.28) < 0.016).astype(np.float32))
        return lay(d, gold()(c), ((np.abs(c.q[:, 0]) > 0.112) | (c.q[:, 1] < 0.035) | (c.q[:, 1] > long - 0.05)).astype(np.float32))
    p = sheet(fn, (4, 10), (40, 110), 0.022, skin)
    out = [p.move(WHEEL[0], side * WHEEL[1], WHEEL[2])]
    if side < 0:
        out.append(bolted([(-0.085, -0.15), (0.095, -0.13), (0.085, 0.14), (-0.10, 0.12)], (WHEEL[0] - 0.335, -WHEEL[1] - 0.01, R + 0.552), (-0.62, 0, 1), (1, 0, 0.62), col="#8a5a38", thick=0.016, turn=9))
    stay = limb([(WHEEL[0] - 0.10, side * 0.40, 0.56), (WHEEL[0] - 0.14, side * 0.52, 0.90), (WHEEL[0] - 0.12, side * 0.60, R + 0.515)], [0.022, 0.018, 0.022], (5, 4), (20, 30), steel(IRON_MID))
    out.append(stay.set(name="stay", dens=0.6))
    return [q.on("hull").set(name=q.name or "guard", ghost=True) for q in out]


def hull(m):
    """A beetle of steel: beak, waist, a tail that carries the third wheel."""
    form = [(0.78, 0.0, 0.42), (0.66, 0.15, 0.50), (0.60, 0.16, 0.34), (0.30, 0.34, 0.60), (0.30, 0.34, 0.34), (-0.20, 0.34, 0.62), (-0.20, 0.32, 0.34), (-0.62, 0.17, 0.60), (-0.62, 0.14, 0.42), (0.34, 0.20, 0.27), (-0.20, 0.20, 0.27), (0.30, 0.24, 0.665), (-0.22, 0.25, 0.675)]

    def skin(c):
        d = steel(IRON_MID)(c)
        z = c.P[:, 2] + 0.0
        return lay(d, gold()(c), (np.abs(z - 0.475 - 0.10 * np.maximum(-c.P[:, 0], 0)) < 0.020).astype(np.float32))
    body = block(form, 0.022, skin, both=True)
    beak = plate([(-0.21, 0.0), (-0.20, 0.16), (-0.10, 0.36), (0.0, 0.46), (0.10, 0.36), (0.20, 0.16), (0.21, 0.0), (0.10, -0.05), (-0.10, -0.05)], 0.034, keel=0.42, corner=0.02, rim=0.010, lo=0.09, hi=0.012, skin=steel(IRON_PALE, trim=0.026, team=lambda c: (c.rim > 0.040).astype(np.float32), more=lambda c, d: emblem(d, c, (0, 0.11), 0.15, 1)))
    beak.face((0.42, 0, 1), (1, 0, -0.42), (0.36, 0, 0.735))
    lamps = both(lathe([(-0.05, 0.0), (-0.05, 0.040), (0.02, 0.058), (0.035, 0.058), (0.035, 0.044), (0.026, 0.0)], 10, 44, lambda c: lay(gold()(c), light("#fff4c8", "#ffb03a")(c), ((c.q[:, 2] < 0.045) & (c.q[:, 0] > 0)).astype(np.float32)), 0.003).move(0.61, 0.215, 0.44))
    axle = limb([(WHEEL[0], -0.62, R), (WHEEL[0], 0.0, R - 0.02), (WHEEL[0], 0.62, R)], [0.045, 0.055, 0.045], (8, 6), (30, 80), steel(IRON, more=lambda c, d: lay(d, gold()(c), (np.abs(np.abs(c.q[:, 0] - 0.62) - 0.235) < 0.022).astype(np.float32))))
    # a roll of canvas and a chest behind the falcon
    roll = lathe([(-0.27, 0.0), (-0.27, 0.085), (0.27, 0.085), (0.27, 0.0)], 12, 56, lambda c: lay(cloth("#8d8268")(c), leather("#5a3626")(c), (np.abs(np.abs(c.q[:, 0]) - 0.15) < 0.022).astype(np.float32)), 0.02, "y").move(-0.47, 0, 0.69)
    m.bone("fork", (-0.72, 0, 0.58), "hull")
    fork = both(limb([(-0.70, 0.045, 0.58), (-0.86, 0.085, 0.50), (-0.93, 0.085, REAR)], [(0.030, 0.040), (0.026, 0.034), (0.030, 0.034)], (6, 5), (28, 40), steel(IRON_MID), power=3))
    knob = lathe([(-0.05, 0.0), (-0.05, 0.055), (0.05, 0.055), (0.085, 0.030), (0.09, 0.0)], 10, 40, gold(), 0.006, "z").move(-0.72, 0, 0.60)
    parts = [(body, "body"), (beak.set(dens=1.1), "beak"), *[(l, "lamp") for l in lamps], (axle, "axle"), (roll, "roll")]
    return [p.on("hull").set(name=n) for p, n in parts] + [p.on("fork").set(name="fork") for p in (*fork, knob)]


def pennant(m):
    """A lance at the tail with two long ends of cloth."""
    top = V(-0.55, 0.24, 1.33)
    m.bone("lance", (-0.50, 0.23, 0.58), "hull")
    pole = limb([(-0.50, 0.23, 0.56), (-0.525, 0.235, 0.95), top], [0.018, 0.016, 0.013], (5, 3), (20, 40), leather(OAK))
    point = lathe([(-0.02, 0.0), (0.0, 0.028), (0.05, 0.030), (0.16, 0.0)], 6, 28, gold(), 0.003, "z").move(*top)
    parts, chain = [], []
    m.bone("flag.a", top + (-0.01, 0, -0.10), "lance")
    m.bone("flag.b", top + (-0.33, 0, -0.14), "flag.a")

    def fn(u, v):
        h = 0.115 * (1 - 0.15 * v) 
        cut = 0.17 * np.maximum(v - 0.62, 0) / 0.38 * (1 - np.abs(u - 0.5) * 2)      # a swallow's tail
        return np.stack([top[0] - 0.01 - 0.66 * v + 1.1 * cut, top[1] + 0.022 * np.sin(v * 9) * v, top[2] - 0.10 - 0.06 * v + (u - 0.5) * 2 * h], -1)
    t = lambda q: np.clip((top[0] - q[:, 0]) / 0.66, 0, 1)
    flag = sheet(fn, (5, 8), (40, 80), 0.014, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), ((np.abs(c.q[:, 1] - 0.09) < 0.018)).astype(np.float32))))
    flag.on(lambda q: {"flag.a": 1 - smooth((t(q) - 0.35) / 0.3), "flag.b": smooth((t(q) - 0.35) / 0.3)})
    chain = [("flag.a", Vector(top + (-0.33, 0, -0.14))), ("flag.b", Vector(top + (-0.67, 0, -0.16)))]
    return [pole.on("lance").set(name="pole"), point.on("lance").set(name="point"), flag.set(name="flag", ghost=True)], chain


def falcon(m):
    m.bone("turret", DECK, "hull")
    m.bone("house", DECK, "turret")
    m.bone("neck", DECK + (0, 0, 0.16), "house")
    m.bone("eye", EYE, "neck")
    m.bone("hood", EYE + (-0.13, 0, 0.10), "eye")
    base = lathe([(-0.02, 0.0), (-0.02, 0.255), (0.035, 0.265), (0.060, 0.225), (0.11, 0.185), (0.16, 0.13), (0.17, 0.0)], 16, 80, lambda c: lay(steel(IRON_MID)(c), gold()(c), ((c.q[:, 2] > 0.235)).astype(np.float32)), 0.006, "z").move(*DECK)
    neck = limb([DECK + (0, 0, 0.12), DECK + (-0.05, 0, 0.24), DECK + (-0.01, 0, 0.35), EYE + (-0.02, 0, -0.04)], [0.085, 0.066, 0.066, 0.075], (8, 7), (40, 60), rubber("#2e2b34", 0.045, 0.008))
    # the eye: a fat telescope of brass, one lens
    tube = lathe([(-0.20, 0.0), (-0.19, 0.085), (-0.10, 0.135), (0.06, 0.140), (0.10, 0.165), (0.17, 0.165), (0.17, 0.135), (0.135, 0.125), (0.145, 0.0)], 16, 88,
                 lambda c: lay(lay(steel("#8c5a30")(c), gold()(c), ((c.q[:, 0] > 0.07) | (np.abs(c.q[:, 0] + 0.06) < 0.018)).astype(np.float32)), light(*BLUE, by=lambda c: smooth(1.15 - c.q[:, 2] / 0.115))(c), ((c.q[:, 0] > 0.13) & (c.q[:, 2] < 0.128)).astype(np.float32)), 0.005).move(*EYE)
    beak = block([(0.10, -0.035, -0.11), (0.10, 0.035, -0.11), (0.25, -0.016, -0.16), (0.25, 0.016, -0.16), (0.27, 0.0, -0.245), (0.12, -0.03, -0.19), (0.12, 0.03, -0.19)], 0.008, gold()).move(*EYE)
    # the hood: a falconer's, of leather in the owner's colour, with a plume

    def cap(u, v):
        a = np.radians(-118 + 236 * u)
        b = v
        x = 0.235 - 0.43 * b
        r = 0.188 * np.sqrt(np.clip(1 - np.maximum(b - 0.45, 0) ** 2 / 0.33, 0.02, 1)) + 0.012 * np.cos(a * 2)
        x = x - 0.055 * (1 - np.cos(a)) * (1 - b)
        return np.stack([x, -np.sin(a) * r, np.cos(a) * r], -1)
    hood = sheet(cap, (10, 6), (80, 60), 0.018, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), ((c.q[:, 1] < 0.040) | (np.abs(c.q[:, 0]) < 0.011)).astype(np.float32)))).move(*EYE)
    for q in (1, -1):        # where a hood bulges over the eyes it blinds
        b = lathe([(0.0, 0.082), (0.012, 0.082), (0.016, 0.060), (0.040, 0.050), (0.058, 0.0)], 12, 48, lambda c: lay(leather("#6b3a26")(c), gold()(c), (c.q[:, 2] > 0.058).astype(np.float32)), 0.004)
        hood.add(b.aim((0.10, q, 0.22)).move(*(EYE + (0.05, q * 0.178, 0.045))))
    plume = []
    for k, (a, l) in enumerate(((-16, 0.25), (0, 0.33), (16, 0.25))):
        f = plate([(-0.018, 0), (-0.045, l * 0.55), (-0.025, l * 0.9), (0.0, l), (0.025, l * 0.9), (0.045, l * 0.55), (0.018, 0)], 0.014, corner=0.01, rim=0.004, lo=0.10, hi=0.012, dz=lambda x, y: -0.9 * y * y, skin=cloth("#e8dfc8" if k != 1 else "#8f6a2c", more=lambda c, d: d))
        plume.append(f.rot("z", a).face((0.55, 0, 1), (-1, 0, 0.55), EYE + (-0.06, 0, 0.185)))
    parts = [base.on("house").set(name="base"), neck.on(lambda q: {"house": 1 - smooth((q[:, 2] - 0.84) / 0.12), "neck": smooth((q[:, 2] - 0.84) / 0.12)}).set(name="neck")]
    parts += [p.on("eye").set(name=n, dens=1.25, alone=True, ghost=True) for p, n in ((tube, "tube"), (beak, "nib"))]
    parts += [p.on("hood").set(name=n, ghost=True) for p, n in ((hood.set(dens=1.1), "hood"), *[(f, "feather") for f in plume])]
    return parts


def quivers(m):
    """Five rockets each, in a quiver of leather and steel bound with gold."""
    at = V(0.0, 0.325, 0.86)
    m.bone("quiver.L", at, "house")
    holes = [(0.062 * math.cos(a), 0.062 * math.sin(a)) for a in np.radians([90, 162, 234, 306, 18])]

    def skin(c):
        x, d = c.q[:, 0], leather("#6b3f28")(c)
        d = lay(d, steel(IRON_MID)(c), (x > 0.10).astype(np.float32))
        d = lay(d, gold()(c), ((np.abs(x - 0.10) < 0.022) | (np.abs(x + 0.22) < 0.020) | (x > 0.245)).astype(np.float32))
        mouth = (x > 0.268) & (c.q[:, 2] < 0.118)
        return lay(d, cloth("#1b1a20")(c), mouth.astype(np.float32))
    case = lathe([(-0.30, 0.0), (-0.29, 0.085), (-0.25, 0.118), (0.24, 0.140), (0.285, 0.140), (0.285, 0.118), (0.272, 0.0)], 14, 72, skin, 0.006)
    for y, z in holes:
        r = lathe([(0.25, 0.0), (0.25, 0.034), (0.30, 0.034), (0.385, 0.0)], 7, 28, lambda c: lay(steel("#c8c2b8")(c), light(*EMBER, by=lambda c: 0.25 + 0 * c.q[:, 0])(c), (c.q[:, 0] > 0.318).astype(np.float32)), 0.004).move(0, y, z)
        case.add(r)
    arm_ = limb([(0.0, -0.20, -0.06), (0.0, -0.10, -0.02), (0, 0, 0)], [(0.045, 0.035), (0.040, 0.032), (0.05, 0.04)], (6, 3), (24, 24), steel(IRON_MID), power=3)
    case.rot("y", -9).move(*at)
    arm_.move(*at)
    m.bone("tip", at + (0.40, 0, 0.065), "quiver.L")
    m.bone("quiver.R", at * (1, -1, 1), "house")
    m.bone("tip2", at * (1, -1, 1) + (0.40, 0, 0.065), "quiver.R")
    return both(case.on("quiver.L").set(name="quiver", ghost=True, dens=1.1)) + both(arm_.on("house").set(name="yoke"))


def rover(textures=True):
    m = Model("rover", "humans")
    m.zoom = 1.0
    m.bone("hull", (WHEEL[0], 0, R), "root")
    m.bone("wheel.L", WHEEL, "root")
    m.bone("wheel.R", WHEEL * (1, -1, 1), "root")
    for p in wheel(R, 0.115, 8):
        m.add(both(p.move(*WHEEL).on("wheel.L").set(alone=True, ghost=True)))
    m.add(guard(1), guard(-1), hull(m))
    m.bone("tail", TAIL, "fork")
    for p in wheel(REAR, 0.095, 5):
        m.add(p.move(*TAIL).on("tail").set(alone=True, ghost=True))
    flag, chain = pennant(m)
    m.add(flag, falcon(m), quivers(m))
    rover_moves.clips(m, chain)
    m.info["stride"] = round(2 * math.pi * R, 3)
    m.build(textures)
    return m
