"""The Thunderer: a chapel on two legs. Two great bells are its guns and it fires by tolling them; the pipes of its organ throw rockets at
what flies. What they are proud of: the rose window, its face; what is mended: the right bell, cracked and clamped together."""
import math

from humans_men import *
from model import Model
import thunderer_moves

HIP, KNEE, ANKLE = V(-0.02, 0.34, 1.10), V(0.24, 0.43, 0.66), V(-0.05, 0.46, 0.20)
NAVE = V(-0.02, 0, 1.24)                   # where all above the hips turns
BELL = V(0.06, 0.82, 1.62)
ORGAN = V(-0.50, 0, 1.46)
STONE, BRONZE = "#77747f", "#7d5228"
COPPER, OLD = "#47786b", "#6e4630"            # green where the rain runs, brown where it does not


def leg(m):
    m.bone("thigh.L", HIP, "hips")
    m.bone("shin.L", KNEE, "thigh.L")
    m.bone("foot.L", ANKLE, "shin.L")
    thigh = limb([HIP, (HIP + KNEE) / 2 + (0.02, 0.0, 0.02), KNEE], [(0.185, 0.200), (0.175, 0.185), (0.135, 0.140)], (9, 5), (60, 60), steel(IRON_MID, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0] - 0.05) < 0.024).astype(np.float32))), power=3.0)
    shin = block([(0.10, 0.34, 0.66), (0.10, 0.53, 0.66), (0.33, 0.35, 0.72), (0.33, 0.52, 0.72), (0.36, 0.435, 0.56), (-0.16, 0.34, 0.24), (-0.16, 0.57, 0.24), (0.11, 0.33, 0.24), (0.11, 0.58, 0.24), (0.17, 0.455, 0.24), (-0.06, 0.34, 0.50), (-0.06, 0.55, 0.50)], 0.018, lambda c: lay(lay(steel(IRON_PALE)(c), gold()(c), ((c.P[:, 2] < 0.285) | (np.abs(c.P[:, 2] - 0.62) < 0.018)).astype(np.float32)), steel(IRON)(c), (np.abs(c.P[:, 0] + 0.04 - 0.30 * (c.P[:, 2] - 0.24)) < 0.014).astype(np.float32)))
    shin.warp(lambda v: np.stack([(v[:, 0] - (-0.05 + 0.63 * (v[:, 2] - 0.20))) * 1.28 + (-0.05 + 0.63 * (v[:, 2] - 0.20)), (v[:, 1] - 0.45) * 1.30 + 0.45, v[:, 2]], -1))
    cop = plate([(-0.13, -0.10), (-0.15, 0.06), (0.0, 0.19), (0.15, 0.06), (0.13, -0.10), (0.0, -0.17)], 0.035, rx=0.17, keel=0.20, corner=0.02, rim=0.010, lo=0.08, hi=0.012, skin=steel(IRON_PALE, trim=0.024))
    cop.face((1, 0.1, 0.35), (-0.35, 0, 1), KNEE + (0.205, 0.005, 0.045))
    foot = block([(-0.34, 0.26, 0.0), (-0.34, 0.66, 0.0), (0.34, 0.24, 0.0), (0.34, 0.68, 0.0), (0.44, 0.34, 0.0), (0.44, 0.58, 0.0), (-0.30, 0.30, 0.12), (-0.30, 0.62, 0.12), (0.30, 0.28, 0.10), (0.30, 0.64, 0.10), (-0.16, 0.34, 0.26), (-0.16, 0.58, 0.26), (0.10, 0.34, 0.26), (0.10, 0.58, 0.26)], 0.020, lambda c: lay(steel(IRON_MID)(c), gold()(c), ((c.P[:, 0] > 0.285) & (c.P[:, 2] < 0.13) | (c.P[:, 0] < -0.27) & (c.P[:, 2] < 0.14)).astype(np.float32)))
    toes = [block([(0.22, 0.25, 0.0), (0.22, 0.67, 0.0), (0.40, 0.27, 0.0), (0.40, 0.65, 0.0), (0.56, 0.40, 0.0), (0.56, 0.52, 0.0), (0.22, 0.28, 0.17), (0.22, 0.64, 0.17), (0.20, 0.46, 0.215), (0.50, 0.46, 0.09)], 0.016, steel(IRON_PALE, more=lambda c, d: lay(d, gold()(c), ((c.P[:, 2] < 0.045) | (np.abs(c.P[:, 1] - 0.46) < 0.022)).astype(np.float32))))]
    joint = lathe([(-0.20, 0.0), (-0.20, 0.10), (-0.16, 0.125), (0.10, 0.125), (0.10, 0.0)], 12, 56, lambda c: lay(steel(IRON)(c), gold()(c), (c.q[:, 0] < -0.15).astype(np.float32)), 0.008, "y").scale(1, -1, 1).move(*HIP)
    out = [thigh.on("thigh.L").set(name="thigh"), joint.on("thigh.L").set(name="joint"), shin.on("shin.L").set(name="shin"), cop.on("shin.L").set(name="cop", dens=1.1), foot.on("foot.L").set(name="foot", dens=0.9)] + [t.on("foot.L").set(name="toe", dens=0.8) for t in toes]
    return [q for p in out for q in both(p.set(ghost=True))]


def loins(m):
    m.bone("hips", (-0.02, 0, 1.10), "root")
    pan = block([(-0.24, -0.20, 1.02), (-0.24, 0.20, 1.02), (0.20, -0.20, 1.00), (0.20, 0.20, 1.00), (-0.28, -0.26, 1.18), (-0.28, 0.26, 1.18), (0.24, -0.26, 1.18), (0.24, 0.26, 1.18), (0, 0, 0.90)], 0.020, steel(IRON_MID))
    ring_ = lathe([(-0.05, 0.0), (-0.05, 0.30), (0.0, 0.33), (0.05, 0.33), (0.06, 0.28), (0.06, 0.0)], 18, 88, gold(), 0.008, "z").move(-0.02, 0, 1.19)
    return [pan.on("hips").set(name="loins"), ring_.on("hips").set(name="collar")]


def rose(d, c, x, y, r):
    """A window like a wheel: twelve panes of light between spokes of gold."""
    rad, a = np.hypot(c.q[:, 0] - x, c.q[:, 1] - y), np.arctan2(c.q[:, 1] - y, c.q[:, 0] - x)
    d = lay(d, gold()(c), (rad < r * 1.20).astype(np.float32))
    glass = light(*BLUE, by=lambda c: smooth(1.25 - rad / r))(c)
    spoke = np.abs((a / TAU * 10) % 1 - 0.5) * TAU / 10 * np.maximum(rad, 1e-3) < r * 0.060
    hole = (rad < r) & ~((rad > r * 0.30) & spoke) & (np.abs(rad - r * 0.34) > r * 0.055)
    return lay(d, glass, hole.astype(np.float32))


def chapel(m):
    m.bone("turret", NAVE, "hips")
    m.bone("house", NAVE, "turret")
    nave = block([(x, y, z) for x in (-0.42, 0.34) for y, z in ((-0.30, 1.26), (0.30, 1.26), (-0.40, 1.42), (0.40, 1.42), (-0.40, 1.86), (0.40, 1.86))], 0.020, lambda c: lay(lay(steel(IRON_MID)(c), light(*EMBER, by=lambda c: 0.35 + 0 * c.q[:, 0])(c), ((np.abs(c.P[:, 1]) > 0.37) & (np.abs(np.abs(c.P[:, 0] + 0.04) - 0.16) < 0.045) & (c.P[:, 2] > 1.52) & (c.P[:, 2] < 1.72 - 2.0 * np.abs(np.abs(c.P[:, 0] + 0.04) - 0.16))).astype(np.float32)), gold()(c), (np.abs(c.P[:, 2] - 1.44) < 0.020).astype(np.float32)))
    # the front: a stepped gable with its window
    step_ = [(-0.43, -0.52), (-0.43, -0.05), (-0.20, 0.22), (0.0, 0.52), (0.20, 0.22), (0.43, -0.05), (0.43, -0.52), (0.28, -0.68), (-0.28, -0.68)]

    def front(c, d):
        return rose(d, c, 0.0, -0.13, 0.225)
    face_ = plate(step_, 0.075, corner=0.010, rim=0.012, lo=0.12, hi=0.011, skin=steel(IRON_PALE, trim=0.022, more=front)).face((1, 0, 0), (0, 0, 1), (0.415, 0, 1.86))
    brow = []
    for s in (1, -1):        # two heavy eaves over the window, so that it frowns
        brow.append(block([(0.40, s * 0.02, 2.02), (0.40, s * 0.02, 2.09), (0.40, s * 0.36, 1.90), (0.40, s * 0.36, 1.965), (0.54, s * 0.02, 1.98), (0.54, s * 0.02, 2.03), (0.50, s * 0.35, 1.875), (0.50, s * 0.35, 1.925)], 0.010, gold()))
    # the roof: tiles of old copper, a golden ridge

    def tiles(c):
        v, u = c.q[:, 1], c.q[:, 0]
        far = 0.30 + 0.20 * np.sin(u * 17 + 1) + 0.16 * np.sin(u * 41) + 0.10 * np.sin(u * 83 + 2)      # brown runs down from the ridge, here farther, there less
        d = lay(steel(COPPER)(c), steel(OLD)(c), 0.85 * step(0.05, -0.12, v / v.max() - far))
        row = np.floor(v / 0.088)
        edge = (v / 0.088) % 1
        crack = np.abs(((u / 0.12 + 0.5 * (row % 2)) % 1) - 0.5)
        d["col"] = d["col"] * np.where((edge > 0.84) | (crack > 0.45), 0.55, 1.0)[:, None]
        return lay(d, gold()(c), ((np.abs(u) > 0.425) | (v > v.max() - 0.035)).astype(np.float32))
    roof = []
    for s in (1, -1):
        fn = lambda u, v, s=s: np.stack([-0.50 + 0.92 * (u if s > 0 else 1 - u), s * (0.02 + 0.54 * v), 1.80 + 0.68 * (1 - v) ** 1.25], -1)
        roof.append(sheet(lambda u, v, fn=fn: fn(1 - u, v), (4, 5), (70, 60), 0.040, tiles).set(name="roof" if s > 0 else "roof2", soft=50.0))
    ridge = limb([(-0.55, 0, 2.50), (-0.05, 0, 2.485), (0.47, 0, 2.50)], [(0.035, 0.030)] * 3, (6, 3), (30, 50), gold(), power=3)
    def lantern(c):
        x, k = c.q[:, 0], np.abs((np.arctan2(c.P[:, 1], c.P[:, 0] + 0.10) / TAU * 8) % 1 - 0.5)
        d = lay(steel(IRON_MID)(c), gold()(c), ((np.abs(x - 0.10) < 0.025) | (np.abs(x - 0.33) < 0.030)).astype(np.float32))
        d = lay(d, light(*BLUE, by=lambda c: smooth(1.3 - k * 3))(c), ((k < 0.27) & (x > 0.13) & (x < 0.30 - 0.25 * k)).astype(np.float32))
        return lay(d, steel(COPPER)(c), ((x > 0.37) & (x < 0.62)).astype(np.float32))
    spire = lathe([(-0.16, 0.0), (-0.16, 0.17), (0.08, 0.17), (0.12, 0.15), (0.30, 0.15), (0.32, 0.20), (0.36, 0.20), (0.44, 0.13), (0.62, 0.065), (0.80, 0.0)], 8, 64, lantern, 0.004, "z").move(-0.10, 0, 2.38)
    knob = lathe([(0.0, 0.030), (0.03, 0.045), (0.06, 0.030), (0.16, 0.0)], 6, 24, gold(), 0.003, "z").move(-0.10, 0, 3.10)
    # a crest of lilies along the ridge, buttresses at the corners
    pins = []
    for x in (-0.48, -0.36, 0.18, 0.30, 0.42):
        pins.append(lathe([(0.0, 0.020), (0.05, 0.016), (0.075, 0.036), (0.10, 0.030), (0.17, 0.0)], 5, 24, gold(), 0.003, "z").move(x, 0, 2.50).on("house").set(name="lily", dens=0.6))
    for x in (-0.37, 0.27):
        b = block([(x - 0.07, 0.38, 1.30), (x + 0.07, 0.38, 1.30), (x - 0.07, 0.50, 1.40), (x + 0.07, 0.50, 1.40), (x - 0.06, 0.38, 1.82), (x + 0.06, 0.38, 1.82), (x - 0.06, 0.465, 1.74), (x + 0.06, 0.465, 1.74)], 0.012, lambda c: lay(steel(IRON)(c), gold()(c), (c.P[:, 2] > 1.70).astype(np.float32)))
        pins += [q.on("house") for q in both(b.set(name="buttress"))]
    parts = [(nave.set(dens=0.9), "nave"), (face_.set(dens=1.25), "front"), *[(b, "brow") for b in brow], (ridge, "ridge"), (spire.set(dens=1.1), "spire"), (knob, "knob")]
    return [p.on("house").set(name=n) for p, n in parts] + [r.on("house") for r in roof] + pins


def bell(side):
    """Bronze, as wide at the lip as a man is tall at the hip; the clapper is the barrel."""
    lip = 0.40
    prof = [(-0.34, 0.0), (-0.34, 0.11), (-0.28, 0.19), (-0.18, 0.235), (0.06, 0.262), (0.28, 0.300), (0.42, 0.370), (0.48, lip), (0.52, lip), (0.52, lip - 0.045), (0.40, 0.285), (0.24, 0.20), (0.20, 0.0)]

    def skin(c):
        x, r = c.q[:, 0], c.q[:, 2]
        d = steel(BRONZE)(c)
        for at in (-0.15, 0.27, 0.36):
            d = lay(d, gold()(c), (np.abs(x - at) < 0.016).astype(np.float32))
        sign = np.abs(x - 0.08) < 0.085
        a = c.q[:, 1] / np.maximum(r, 0.05)
        d = lay(d, gold()(c), (sign & (np.abs((a / TAU * 9) % 1 - 0.5) < 0.30 - 2.6 * np.abs(x - 0.08))).astype(np.float32))       # a wreath of lozenges
        d = lay(d, gold("#d9a23c")(c), (x > 0.455).astype(np.float32))
        if side < 0:
            z, y = c.P[:, 2] - BELL[2], c.P[:, 1] + BELL[1]
            crack = np.abs(np.arctan2(y, z) - 0.25 + 0.10 * np.sin(x * 34)) * r < 0.011
            d = lay(d, plain(c, "#1a1512", 0.9), (crack & (x > 0.0)).astype(np.float32))
        return d
    b = lathe(prof, 18, 96, skin, 0.010)
    gun = lathe([(0.10, 0.0), (0.10, 0.10), (0.44, 0.10), (0.46, 0.135), (0.60, 0.135), (0.60, 0.100), (0.52, 0.080), (0.52, 0.0)], 12, 56, lambda c: lay(lay(steel(IRON)(c), gold()(c), (c.q[:, 0] > 0.45).astype(np.float32)), light(*EMBER, by=lambda c: 0.3 + 0 * c.q[:, 0])(c), ((c.q[:, 2] < 0.088) & (c.q[:, 0] > 0.48)).astype(np.float32)), 0.006)
    hub = lathe([(-0.33, 0.0), (-0.33, 0.085), (-0.27, 0.10), (0.27, 0.10), (0.33, 0.085), (0.33, 0.0)], 10, 44, gold(), 0.008, "y").move(-0.06, 0, 0)
    out = [(b, "bell" if side > 0 else "cracked"), (gun, "clapper"), (hub, "trunnion")]
    at = BELL * (1, side, 1)
    parts = [p.move(*at).set(name=n, ghost=True) for p, n in out]
    if side < 0:
        for x, a in ((0.04, 16), (0.20, 13), (0.345, 16)):          # iron clamps across the crack
            r = np.interp(x, [q[0] for q in prof[:8]], [q[1] for q in prof[:8]]) + 0.016
            o = V(0, math.sin(math.radians(a)), math.cos(math.radians(a)))
            c = plate([(-0.095, -0.028), (-0.095, 0.028), (0.095, 0.028), (0.095, -0.028)], 0.020, rx=r, corner=0.01, rim=0.005, lo=0.05, hi=0.009, skin=steel("#3c3a44"))
            for q in (-0.07, 0.07):
                c.add(rivet((r * math.sin(q / r), 0, r * math.cos(q / r) - r), (math.sin(q / r), 0, math.cos(q / r)), 0.017, 0.014, steel("#a89f92")), lo=False)
            parts.append(c.face(o, (1, 0, 0), at + V(x, 0, 0) + o * r).set(name="clamp"))
    return parts


def bells(m):
    m.bone("bell.L", BELL + (-0.06, 0, 0), "house")
    m.bone("tip", BELL + (0.62, 0, 0), "bell.L")
    m.bone("bell.R", BELL * (1, -1, 1) + (-0.06, 0, 0), "house")
    m.bone("tip2", BELL * (1, -1, 1) + (0.62, 0, 0), "bell.R")
    fork = []
    for y in (0.515,):          # the cheek it hangs in
        fork.append(plate([(-0.15, -0.24), (-0.10, 0.12), (0.0, 0.17), (0.10, 0.12), (0.15, -0.24)], 0.075, corner=0.02, rim=0.010, lo=0.10, hi=0.012, skin=steel(IRON, trim=0.018)).face((0, 1, 0), (0, 0, 1), (0.0, y + 0.03, 1.62)))
    return [q for p in fork for q in both(p.on("house").set(name="cheek"))] + [p.on("bell.L") for p in bell(1)] + [p.on("bell.R") for p in bell(-1)]


def organ(m):
    m.bone("organ", ORGAN, "house")
    out = []
    for i, (y, h) in enumerate(((0.0, 0.92), (0.145, 0.80), (0.28, 0.66), (0.405, 0.50))):
        r = 0.068 - 0.006 * i

        def skin(c, h=h, r=r):
            x = c.q[:, 0]
            d = steel("#b9b3ad")(c)
            mouth = (np.abs(x - 0.20) < 0.045) & (c.P[:, 0] < ORGAN[0] - 0.02) & (np.abs(c.q[:, 1]) < 9)
            d = lay(d, plain(c, "#1c1a22", 0.8), mouth.astype(np.float32))
            d = lay(d, gold()(c), ((x > h - 0.05) | (np.abs(x - 0.12) < 0.018)).astype(np.float32))
            return lay(d, light(*EMBER, by=lambda c: 0.2 + 0 * c.q[:, 0])(c), ((c.q[:, 2] < r * 0.72) & (x > h * 0.5)).astype(np.float32))
        p = lathe([(-0.10, 0.0), (-0.08, 0.035), (0.10, r), (h, r), (h, r * 0.76), (h - 0.07, r * 0.70), (h - 0.07, 0.0)], 9, 40, skin, 0.004, "z").rot("y", -13).move(*(ORGAN + (-0.02, y, 0)))
        out += both(p.set(name="pipe", dens=0.8)) if i else [p.set(name="pipe0", dens=0.8)]
    chest = block([(x, y, z) for x, zs in ((-0.64, (1.33, 1.56)), (-0.40, (1.30, 1.62))) for y in (-0.47, 0.47) for z in zs], 0.018, lambda c: lay(leather("#6a4630")(c), gold()(c), (c.P[:, 2] > 1.545).astype(np.float32)))
    band = limb([(-0.66, -0.45, 1.80), (-0.685, 0, 1.84), (-0.66, 0.45, 1.80)], [(0.030, 0.026)] * 3, (5, 4), (24, 60), gold(), power=3)
    top = lambda y, h: ORGAN + V(-0.02 - math.sin(math.radians(13)) * h, y, math.cos(math.radians(13)) * h)
    m.bone("pipe", top(0.145, 0.84), "organ")
    m.bone("pipe2", top(-0.145, 0.84), "organ")
    return [p.on("organ") for p in out] + [chest.on("house").set(name="chest"), band.on("organ").set(name="band")]


def tabard(m):
    """A banner that hangs before its loins."""
    top = V(0.36, 0, 1.235)
    m.bone("cloth0", top, "hips")
    m.bone("cloth1", top + (0.03, 0, -0.26), "cloth0")

    def fn(u, v):
        y = (u - 0.5) * (0.40 + 0.05 * v)
        drop = 0.52 * v * (1 - 0.13 * np.abs(u - 0.5) * 2 * v)
        return np.stack([top[0] + 0.05 * v + 0.022 * np.cos(u * 12) * v, y, top[2] - drop], -1)

    def skin(c):
        d = cloth(team=1.0)(c)
        d = lay(d, gold()(c), ((np.abs(c.q[:, 0]) > 0.172) | (c.q[:, 1] > 0.455)).astype(np.float32))
        return emblem(d, c, (0, 0.22), 0.20, -1)
    t = lambda q: np.clip((top[2] - q[:, 2]) / 0.52, 0, 1)
    flag = sheet(lambda u, v: fn(u, v), (6, 7), (60, 60), 0.018, skin).on(lambda q: {"cloth0": 1 - smooth((t(q) - 0.38) / 0.25), "cloth1": smooth((t(q) - 0.38) / 0.25)})
    bar = limb([(0.34, -0.25, 1.245), (0.37, 0, 1.25), (0.34, 0.25, 1.245)], [0.028] * 3, (6, 4), (24, 40), gold())
    return [flag.set(name="tabard", ghost=True), bar.on("hips").set(name="rod")], [("cloth0", Vector(top + (0.03, 0, -0.26))), ("cloth1", Vector(top + (0.05, 0, -0.52)))]


def pennant(m):
    """From the tower, long and forked: with the banner below the only thing that tells whose it is."""
    top = V(-0.10, 0, 3.52)
    m.bone("pennant0", top + (-0.01, 0, -0.19), "house")
    m.bone("pennant1", top + (-0.54, 0, -0.24), "pennant0")
    pole = limb([(-0.10, 0, 3.10), (-0.10, 0, 3.34), top], [0.020, 0.018, 0.016], (5, 3), (16, 30), gold(), up=(1, 0, 0))
    point = lathe([(-0.02, 0.0), (0.0, 0.034), (0.05, 0.030), (0.15, 0.0)], 6, 24, gold(), 0.003, "z").move(*top)

    def fn(u, v):
        h = 0.235 * (1 - 0.25 * v)
        cut = 0.32 * np.maximum(v - 0.62, 0) / 0.38 * (1 - np.abs(u - 0.5) * 2)
        return np.stack([top[0] - 0.01 - 1.12 * v + cut, 0.10 * np.sin(v * 7) * v + (u - 0.5) * 1.6 * h, top[2] - 0.20 - 0.08 * v + (u - 0.5) * 1.7 * h], -1)      # leans, so that it is seen from above
    t = lambda q: np.clip((top[0] - q[:, 0]) / 1.12, 0, 1)
    flag = sheet(fn, (5, 9), (40, 90), 0.016, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 1] - 0.10) < 0.020).astype(np.float32))))
    flag.on(lambda q: {"pennant0": 1 - smooth((t(q) - 0.36) / 0.3), "pennant1": smooth((t(q) - 0.36) / 0.3)})
    return [pole.on("house").set(name="pole"), point.on("house").set(name="point"), flag.set(name="pennant", ghost=True)], [("pennant0", Vector(top + (-0.54, 0, -0.24))), ("pennant1", Vector(top + (-1.12, 0, -0.27)))]


def thunderer(textures=True):
    m = Model("thunderer", "humans")
    m.zoom = 1.0
    m.add(loins(m), leg(m), chapel(m), bells(m), organ(m))
    flag, chain = tabard(m)
    wimple, wind = pennant(m)
    m.add(flag, wimple)
    thunderer_moves.clips(m, chain, wind)
    m.info["stride"] = thunderer_moves.STRIDE
    m.info["height"] = 3.0            # of the chapel, for the bar over it; the pennant does not count
    m.build(textures)
    return m
