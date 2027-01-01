"""The Bomber: a battering ram with the wings of a great crossbow. Flying, the bow's arms lie back and sailcloth is stretched behind them;
on guard they spread, a string of light is drawn between them, and it shoots down on what walks below. What they are proud of: the golden
ram; what is mended: the left sail, and the arm beside it is in splints."""
import math

from humans_men import *
from model import Model
import bomber_moves

ROOT = V(0.24, 0.13, 0.62)              # where a wing turns
RIBS = [(105, 0.98), (132, 0.82), (158, 0.66)]      # degrees from ahead, and how long: halfway between both forms
WOOD = "#6a4630"


def way(a):
    return V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)


def wing(m, side):
    """Built as the left one. The sail is hung between three ribs, which turn about one pin."""
    for i, (a, l) in enumerate(RIBS):
        m.bone(f"rib{i}.L", ROOT, "hull") if side > 0 else None
    angs = np.array([a for a, _ in RIBS], float)
    lens = np.array([l for _, l in RIBS], float)

    def at(a, r, z=0.0):
        a = np.radians(a)
        return np.stack([ROOT[0] + np.cos(a) * r, ROOT[1] + np.sin(a) * r, ROOT[2] + z + 0 * a], -1)

    def fn(u, v):
        k = v * 2
        a = np.interp(k, [0, 1, 2], angs)
        far = np.interp(k, [0, 1, 2], lens * (0.90, 0.98, 1.0))
        far = far * (1 - 0.17 * np.sin(np.pi * (k % 1.0)) ** 0.9 * (k < 2))          # the hem hangs hollow between the ribs
        r = 0.10 + (far - 0.10) * u
        return at(a, r, -0.045 * np.sin(np.pi * (k % 1.0)) * u + 0.03 * u)

    def skin(c):
        x, y = c.P[:, 0] - ROOT[0], side * c.P[:, 1] - ROOT[1]
        r, a = np.hypot(x, y), np.degrees(np.arctan2(y, x))
        far = np.interp(a, angs, lens * (0.90, 0.98, 1.0))
        d = cloth("#a79f8c")(c)
        k = r / far
        d = lay(d, cloth(team=1.0)(c), ((k > 0.44)).astype(np.float32))
        d = lay(d, gold()(c), (np.abs(k - 0.44) < 0.022).astype(np.float32))
        hem = np.interp((a - angs[0]) / (angs[2] - angs[0]) * 2 % 1, [0, 0.5, 1], [1, 0.83, 1])
        d = lay(d, gold()(c), (k > hem - 0.055).astype(np.float32))
        if side > 0:
            darn = (np.abs(x + 0.30) < 0.085) & (np.abs(y - 0.33 - 0.2 * (x + 0.3)) < 0.075)
            edge = darn & ((np.abs(x + 0.30) > 0.068) | (np.abs(y - 0.33 - 0.2 * (x + 0.3)) > 0.058))
            d = lay(d, cloth("#8a6a3a")(c), darn.astype(np.float32))
            d["col"] = d["col"] * np.where(edge, 0.6, 1.0)[:, None]
        return d

    def bones(q):
        a = np.degrees(np.arctan2(q[:, 1] - ROOT[1], q[:, 0] - ROOT[0]))
        k = np.clip(np.interp(a, angs, [0, 1, 2]), 0, 2)
        return {"rib0.L": np.clip(1 - k, 0, 1), "rib1.L": 1 - np.abs(k - 1), "rib2.L": np.clip(k - 1, 0, 1)}
    sail = sheet(fn, (5, 13), (50, 110), 0.014, skin).on(bones).set(name="sail", dens=1.1, soft=50.0)
    # the arm of the bow: wood and horn, bent forward at its end
    f, s = way(RIBS[0][0]), way(RIBS[0][0] - 90)
    P = [ROOT + f * r + s * b + V(0, 0, z) for r, b, z in ((-0.06, 0.0, 0.0), (0.18, 0.035, 0.005), (0.48, 0.060, 0.015), (0.78, 0.030, 0.03), (0.95, 0.045, 0.035), (1.04, 0.115, 0.035))]
    arm = limb(P, [(0.060, 0.055), (0.062, 0.048), (0.052, 0.040), (0.040, 0.032), (0.030, 0.026), (0.020, 0.020)], (8, 10), (40, 120), lambda c: lay(lay(leather(WOOD)(c), steel("#d9cdb4")(c), (np.hypot(c.P[:, 0] - ROOT[0], side * c.P[:, 1] - ROOT[1]) > 0.80).astype(np.float32)), gold()(c), (np.min([np.abs(np.hypot(c.P[:, 0] - ROOT[0], side * c.P[:, 1] - ROOT[1]) - g) for g in (0.20, 0.50, 0.79)], axis=0) < 0.020).astype(np.float32)), power=2.6)
    parts = [sail, arm.on("rib0.L").set(name="arm")]
    for i in (1, 2):
        a, l = RIBS[i]
        parts.append(limb([at(a, 0.06, 0.012), at(a, l * 0.5, 0.030), at(a, l * 0.99, 0.045)], [0.026, 0.020, 0.012], (5, 4), (20, 40), leather(WOOD)).on(f"rib{i}.L").set(name=f"rib{i}"))
    if side > 0:         # the splint
        for t in (-0.035, 0.035):
            parts.append(limb([ROOT + f * 0.27 + s * (0.045 + t) + V(0, 0, 0.055), ROOT + f * 0.45 + s * (0.058 + t) + V(0, 0, 0.058)], [0.014, 0.014], (4, 2), (16, 20), steel(IRON_PALE)).on("rib0.L").set(name="splint", dens=0.7))
        for r in (0.30, 0.42):
            parts.append(lathe([(-0.018, 0.060), (-0.018, 0.074), (0.018, 0.074), (0.018, 0.060)], 9, 36, leather("#3a2a22"), 0.004).aim(f).move(*(ROOT + f * r + s * 0.05 + V(0, 0, 0.012))).on("rib0.L").set(name="binding", dens=0.7))
    return parts


def hull(m):
    m.bone("hull", (0, 0, 0.58), "root")
    beam = lathe([(-0.72, 0.0), (-0.72, 0.115), (-0.60, 0.130), (0.40, 0.130), (0.58, 0.115), (0.62, 0.0)], 12, 72, lambda c: lay(lay(leather(WOOD)(c), steel(IRON_MID)(c), (np.min([np.abs(c.q[:, 0] - g) for g in (-0.56, -0.20, 0.16, 0.48)], axis=0) < 0.042).astype(np.float32)), gold()(c), (np.min([np.abs(np.abs(c.q[:, 0] - g) - 0.042) for g in (-0.56, -0.20, 0.16, 0.48)], axis=0) < 0.009).astype(np.float32)), 0.010).move(0, 0, 0.56)
    sled = block([(-0.50, -0.10, 0.66), (-0.50, 0.10, 0.66), (0.36, -0.15, 0.66), (0.36, 0.15, 0.66), (-0.46, -0.075, 0.755), (-0.46, 0.075, 0.755), (0.30, -0.12, 0.755), (0.30, 0.12, 0.755), (-0.50, -0.10, 0.58), (-0.50, 0.10, 0.58), (0.36, -0.15, 0.56), (0.36, 0.15, 0.56)], 0.016, lambda c: lay(steel(IRON_MID)(c), gold()(c), ((np.abs(c.P[:, 1]) < 0.030) & (c.P[:, 2] > 0.74)).astype(np.float32)))
    pins = lathe([(-0.07, 0.0), (-0.07, 0.090), (0.06, 0.090), (0.09, 0.060), (0.10, 0.0)], 10, 44, gold(), 0.008, "z").move(*ROOT)
    fire = lathe([(-0.90, 0.0), (-0.90, 0.135), (-1.02, 0.155), (-1.02, 0.190), (-0.95, 0.205), (-0.80, 0.175), (-0.70, 0.160), (-0.66, 0.10), (-0.66, 0.0)], 14, 72, lambda c: lay(lay(steel(IRON)(c), gold()(c), ((c.q[:, 0] < -0.945) | (np.abs(c.q[:, 0] + 0.72) < 0.016)).astype(np.float32)), light(*EMBER, by=lambda c: smooth(1.3 - c.q[:, 2] / 0.13))(c), ((c.q[:, 2] < 0.150) & (c.q[:, 0] < -0.85)).astype(np.float32)), 0.008).move(0, 0, 0.57)
    m.bone("jet", (-1.0, 0, 0.57), "hull")
    m.bone("rudder", (-0.66, 0, 0.72), "hull")
    rays = lambda c: step(0.10, 0.04, np.abs((np.arctan2(c.q[:, 1] + 0.1, c.q[:, 0] + 0.16) * 4) % 1 - 0.5))
    fin = plate([(-0.02, 0.0), (0.02, 0.18), (0.16, 0.36), (0.33, 0.42), (0.30, 0.24), (0.36, 0.10), (0.28, 0.0)], 0.026, corner=0.014, rim=0.007, lo=0.09, hi=0.011, skin=cloth(team=1.0, more=lambda c, d: lay(lay(d, leather(WOOD)(c), rays(c)), gold()(c), (c.rim < 0.020).astype(np.float32)))).face((0, 1, 0), (0, 0, 1), (0, 0, 0)).move(-0.62, 0, 0.72)
    # two boxes of squibs below the pins
    boxes = []
    for y in (0.225,):
        b = block([(x, y + dy, z) for x in (-0.06, 0.40) for dy in (-0.055, 0.055) for z in (0.39, 0.50)], 0.014, lambda c: lay(steel(IRON_PALE)(c), gold()(c), (c.P[:, 0] > 0.36).astype(np.float32)))
        for dy in (-0.026, 0.026):
            for z in (0.419, 0.471):
                b.add(lathe([(0.37, 0.0), (0.37, 0.020), (0.425, 0.020), (0.45, 0.0)], 6, 20, light(*EMBER, by=lambda c: 0.3 + 0 * c.q[:, 0]), 0.002).move(0, y + dy, z), lo=False)
        boxes.append(b)
    m.bone("tip", (0.46, 0.225, 0.445), "hull")
    m.bone("tip2", (0.46, -0.225, 0.445), "hull")
    return [beam.on("hull").set(name="beam"), sled.on("hull").set(name="sled")] + both(pins.on("hull").set(name="pin")) + [fire.on("hull").set(name="forge"), fin.on("rudder").set(name="fin")] + [q for b in boxes for q in both(b.on("hull").set(name="box"))]


def ram(m):
    """The head: a brow one could break a gate with, horns rolled twice."""
    m.bone("head", (0.58, 0, 0.60), "hull")
    form = [(0.54, 0.0, 0.79), (0.54, 0.125, 0.74), (0.54, 0.135, 0.50), (0.60, 0.07, 0.42), (0.74, 0.0, 0.815), (0.78, 0.098, 0.76), (0.78, 0.095, 0.58), (1.04, 0.058, 0.60), (1.06, 0.050, 0.47), (1.05, 0.0, 0.635), (0.92, 0.050, 0.43), (1.08, 0.0, 0.52)]

    def skin(c):
        d = gold("#c58a2c")(c)
        x, y, z = c.P[:, 0], np.abs(c.P[:, 1]), c.P[:, 2]
        nose = (x > 1.02) & (np.hypot(y - 0.030, z - 0.545) < 0.014)
        mouth = (np.abs(z - 0.492 - 0.10 * (1.06 - x)) < 0.007) & (x > 0.94)
        d = lay(d, plain(c, "#2a1c14", 0.9), (nose | mouth).astype(np.float32))
        return lay(d, steel(IRON_MID)(c), ((x < 0.585)).astype(np.float32))
    head = block(form, 0.020, skin, both=True)
    eye = lathe([(-0.01, 0.0), (-0.01, 0.040), (0.014, 0.034), (0.020, 0.0)], 9, 36, lambda c: lay(steel(IRON)(c), light(*BLUE, by=lambda c: smooth(1.3 - c.q[:, 2] / 0.03))(c), (c.q[:, 2] < 0.031).astype(np.float32)), 0.003).aim((0.35, 1, 0.35)).move(0.845, 0.094, 0.69)
    brow = limb([(0.96, 0.068, 0.70), (0.86, 0.105, 0.745), (0.74, 0.108, 0.775)], [(0.016, 0.014), (0.026, 0.018), (0.018, 0.014)], (5, 4), (20, 36), gold("#c58a2c"))
    path, rad = [], []
    for i in range(15):
        t = i / 14
        a = math.radians(75 + 500 * t)
        r = 0.185 * (1 - 0.66 * t)
        path.append((0.665 + r * math.cos(a) * 1.0, 0.055 + 0.26 * t ** 0.65, 0.655 + r * math.sin(a)))
        rad.append(0.064 * (1 - 0.78 * t) + 0.004)
    horn = limb(path, rad, (7, 22), (32, 200), lambda c: (lambda d: dict(d, col=d["col"] * np.where(np.abs((c.q[:, 0] / 0.052) % 1 - 0.5) > 0.36, 0.60, 1.0)[:, None]))(steel("#d8c8a4")(c)))
    return [head.on("head").set(name="head", dens=1.3)] + both(eye.on("head").set(name="eye", dens=1.4), brow.on("head").set(name="brow"), horn.on("head").set(name="horn", ghost=True, dens=0.9))


def string(m):
    """Light between the ends of the bow and a bolt of it on the rail; both are there only on guard. The string is two rays, each a bone
    at the bow's end that is turned to the nock and drawn out to it."""
    f, s = way(RIBS[0][0]), way(RIBS[0][0] - 90)
    end_ = ROOT + f * 1.02 + s * 0.085 + V(0, 0, 0.035)
    m.bone("ray.L", end_, "rib0.L")
    m.bone("bolt", (0.10, 0, 0.80), "hull")
    ray = lathe([(0.0, 0.0), (0.0, 0.021), (0.30, 0.021), (0.30, 0.0)], 5, 16, light(*BLUE, by=lambda c: 0.45 + 0 * c.q[:, 0]), 0.0).move(*end_)
    shaft = lathe([(-0.42, 0.0), (-0.42, 0.030), (0.34, 0.036), (0.34, 0.0)], 6, 24, light(*BLUE, by=lambda c: 0.6 + 0.4 * smooth(c.q[:, 0])), 0.0).move(0.10, 0, 0.80)
    head = block([(0.28, 0.0, 0.855), (0.28, 0.0, 0.745), (0.28, 0.075, 0.80), (0.28, -0.075, 0.80), (0.56, 0, 0.80), (0.24, 0, 0.80)], 0.006, steel(IRON_PALE, trim=0.01)).move(0.10, 0, 0)
    vane = [plate([(-0.02, 0.0), (0.0, 0.075), (0.15, 0.03), (0.18, 0.0)], 0.010, corner=0.006, rim=0.003, lo=0.08, hi=0.01, skin=light(*BLUE, by=lambda c: 0.3 + 0 * c.q[:, 0])).face((0, 1, 0) if k == 0 else (0, 0, 1), (0, 0, 1) if k == 0 else (0, 1 if k == 1 else -1, 0), (0, 0, 0)).move(-0.30, 0, 0.80) for k in range(3)]
    return both(ray.on("ray.L").set(name="ray", ghost=True, alone=True)) + [p.on("bolt").set(name=n, ghost=True, alone=True) for p, n in ((shaft, "shaft"), (head, "point"), *[(v, "vane") for v in vane])], end_


def bomber(textures=True):
    m = Model("bomber", "humans", ground=False)
    m.zoom = 1.0
    m.add(hull(m), ram(m))
    right = wing(m, -1)
    m.add(wing(m, 1))
    for p in right:
        b = p.bone
        q = p.mirror()
        q.twin = None
        m.add(q.set(name=p.name + "2"))
    light_, end_ = string(m)
    m.add(light_)
    bomber_moves.clips(m, Vector(end_), [a for a, _ in RIBS])
    m.info["air"] = True
    m.info["down"] = 0.9
    m.build(textures)
    return m
