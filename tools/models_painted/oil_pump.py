"""The Oil Pump: an iron horse on a beam, that nods and drinks from the well. A wheel driven by a small boiler moves it; what it drinks
runs through a pipe of glass into the barrel in front. What they are proud of: the horse; what is mended: one leg of the trestle."""
from humans_houses import *
from model import Model
from rover import ring
import oil_pump_moves

IRONWORK, BRICK = "#5c5964", "#6a4034"
GAS = ("#dcfff4", "#12a58c")
PIVOT = V(-0.05, 0.05, 1.62)
CRANK = V(-0.96, 0.05, 0.84)             # the middle of the wheel
THROW = 0.18                             # how far the pin is from it
PIN = CRANK + V(THROW, 0, 0)
TAIL = V(CRANK[0] + THROW, 0.05, 1.62)   # where the rod takes the beam
BIT = V(1.05, 0.05, 1.50)                # the horse's mouth
WELL = V(1.05, 0.05, 0.10)
DRUM = V(0.02, -0.92, 0.50)              # the barrel of glass


def trestle(m):
    out = []
    for s in (1, -1):
        for k in (1, -1):
            a = V(PIVOT[0] + 0.50 * k, PIVOT[1] + 0.40 * s, 0.10)
            b = V(PIVOT[0] + 0.03 * k, PIVOT[1] + 0.20 * s, PIVOT[2] + 0.04)
            leg = limb([a, (a + b) / 2, b], [(0.070, 0.062)] * 3, (6, 3), (28, 50), boards("#6a4630", 0.2), power=3, up=(0, 1, 0))
            out.append(leg.set(name="leg"))
            shoe = block([a + V(x, y, z) for x in (-0.12, 0.12) for y in (-0.11, 0.11) for z in (-0.02, 0.14)], 0.016, steel(IRONWORK, trim=0.016))
            out.append(shoe.set(name="shoe", dens=0.7))
            if s < 0 and k > 0:                                     # the splint, with three turns of rope
                splint = limb([a * 0.80 + b * 0.20 + V(0.03, -0.075, 0), a * 0.34 + b * 0.66 + V(0.03, -0.075, 0)], [(0.036, 0.050)] * 2, (5, 2), (20, 30), boards("#a8804e", 0.3), power=3, up=(0, 1, 0))
                out.append(splint.set(name="splint"))
                for t in (0.30, 0.43, 0.56):
                    at = a * (1 - t) + b * t
                    way = (b - a) / np.linalg.norm(b - a)
                    out.append(limb([at - way * 0.035 + V(0.01, -0.03, 0), at + way * 0.035 + V(0.01, -0.03, 0)], [(0.102, 0.120)] * 2, (7, 2), (30, 24), leather("#cdb58a"), power=3, up=(0, 1, 0)).set(name="rope", dens=0.8))
        bar = limb([(PIVOT[0] - 0.34, PIVOT[1] + 0.325 * s, 0.66), (PIVOT[0] + 0.34, PIVOT[1] + 0.325 * s, 0.66)], [(0.044, 0.050)] * 2, (5, 2), (20, 50), steel(IRON_MID), power=3)
        out.append(bar.set(name="bar"))
    axle = lathe([(-0.33, 0.0), (-0.33, 0.09), (-0.27, 0.12), (-0.24, 0.12), (-0.24, 0.07), (0.24, 0.07), (0.24, 0.12), (0.27, 0.12), (0.33, 0.09), (0.33, 0.0)], 12, 56, gold(), 0.008, "y").move(*PIVOT)
    return [p.on("house") for p in out + [axle.set(name="axle")]]


def horse(m):
    """Neck and head of riveted iron; its mane is a comb of gold, and it wears the owner's cloth."""
    m.bone("beam", PIVOT, "house")
    y = PIVOT[1]
    beam = block([(x, y + s * w, z) for x, w, z0, z1 in ((-0.92, 0.075, 1.56, 1.69), (-0.05, 0.105, 1.52, 1.76), (0.62, 0.095, 1.54, 1.74)) for s in (1, -1) for z in (z0, z1)], 0.014,
                 lambda c: lay(boards("#7a5334", 0.5, True)(c), steel("#c8962f")(c), (np.abs(((c.P[:, 0] + 0.1) / 0.36) % 1 - 0.5) < 0.09).astype(np.float32)))

    def plates(c):
        d = steel("#67636f")(c)
        seam = np.abs((c.q[:, 0] / 0.17) % 1 - 0.5) * 0.17
        d["col"] = d["col"] * np.where(seam < 0.010, 0.45, 1.0)[:, None]
        return d
    neck = limb([(0.50, y, 1.60), (0.66, y, 1.80), (0.80, y, 2.08), (0.90, y, 2.30), (1.02, y, 2.36)], [(0.14, 0.20), (0.15, 0.245), (0.135, 0.20), (0.125, 0.165), (0.110, 0.13)], (10, 7), (64, 80), plates, power=2.4, up=(0, 1, 0))

    def face(c):
        d = steel("#8b8792")(c)
        x = c.q[:, 0]
        strap = (np.abs(x - 0.52) < 0.028) | (np.abs(x - 0.20) < 0.024)
        blaze = (np.abs(c.P[:, 1] - y) < 0.034) & (x > 0.12) & (x < 0.52) & (c.N[:, 0] > 0.2)
        d = lay(d, gold()(c), (strap | blaze).astype(np.float32))
        nose = np.sqrt((c.P[:, 0] - 1.325) ** 2 + (np.abs(c.P[:, 1] - y) - 0.062) ** 2 + (c.P[:, 2] - 1.775) ** 2)
        return lay(d, plain(c, "#1b1a22", 0.9), (nose < 0.048).astype(np.float32))
    head = limb([(0.94, y, 2.42), (1.05, y, 2.30), (1.14, y, 2.10), (1.20, y, 1.90), (1.235, y, 1.74), (1.215, y, 1.68)], [(0.105, 0.110), (0.140, 0.180), (0.125, 0.160), (0.092, 0.118), (0.100, 0.115), (0.060, 0.070)], (10, 9), (64, 90), face, power=2.6, up=(0, 1, 0))
    jaw = limb([(1.02, y, 2.14), (1.06, y, 1.92), (1.09, y, 1.72)], [(0.085, 0.100), (0.066, 0.060), (0.060, 0.050)], (7, 4), (40, 40), steel(IRONWORK), power=2.6, up=(0, 1, 0))
    out = [beam.set(name="beam"), neck.set(name="neck", dens=1.1), head.set(name="head", dens=1.2), jaw.set(name="jaw")]
    for s in (1, -1):
        ear = limb([(0.96, y + 0.085 * s, 2.44), (0.965, y + 0.110 * s, 2.58), (0.99, y + 0.105 * s, 2.69)], [0.052, 0.044, 0.006], (6, 4), (26, 30), steel("#8f8b96"), up=(0, 1, 0))
        eye = lathe([(-0.02, 0.0), (-0.02, 0.060), (0.018, 0.056), (0.022, 0.040), (0.030, 0.0)], 9, 40, lambda c: lay(gold()(c), light(*EMBER, by=lambda c: 0.7 + 0 * c.q[:, 0])(c), (c.q[:, 2] < 0.040).astype(np.float32)), 0.004, "y")
        if s < 0:
            eye.rot("z", 180)
        ring_ = lathe([(-0.02, 0.0), (-0.02, 0.055), (0.02, 0.055), (0.02, 0.0)], 9, 36, gold(), 0.004, "y")
        out += [ear.set(name="ear"), eye.move(1.075, y + 0.140 * s, 2.24).set(name="eye"), ring_.move(1.165, y + 0.105 * s, 1.80).set(name="bitring")]
    for i, (x, z, a, k) in enumerate(((0.42, 1.90, 148, 0.85), (0.52, 2.10, 142, 1.0), (0.62, 2.30, 130, 1.08), (0.74, 2.47, 112, 1.05), (0.88, 2.56, 86, 0.85))):      # the mane
        q = math.radians(a)
        o = V(math.cos(q), 0, math.sin(q))
        tooth = plate([(-0.115, -0.16), (0.115, -0.16), (0.10, 0.06), (0.03, 0.17), (-0.06, 0.20), (-0.10, 0.05)], 0.038, corner=0.016, rim=0.010, lo=0.10, hi=0.012, skin=gold())
        out.append(tooth.scale(k).face((0, -1, 0), o, (x + 0.06, y, z - 0.06)).set(name="mane"))

    def coat(u, v):
        a = (u - 0.5) * 2
        x = 0.10 + 0.44 * v + 0.04 * np.abs(a)
        side = np.clip(np.abs(a) * 1.9 - 0.45, 0, 1.45)
        yy = np.sign(a) * (np.minimum(np.abs(a) * 0.55, 0.135) + 0.05 * side)
        z = 1.80 + 0.02 * np.cos(v * 9) - 0.40 * side - 0.03 * np.sin(v * 12) * side
        return np.stack([x, y + yy, z], -1)
    rug = sheet(lambda u, v: coat(1 - u, v), (11, 4), (90, 50), 0.016, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0]) > np.abs(c.q[:, 0]).max() - 0.045).astype(np.float32))))
    out.append(rug.set(name="rug"))
    # the rod it drinks through: always upright
    m.bone("rod", BIT + V(0.16, 0, 0.28), "root")
    top = BIT + V(0.16, 0, 0.28)
    rod = lathe([(-1.62, 0.0), (-1.62, 0.036), (-0.10, 0.036), (-0.08, 0.062), (0.0, 0.062), (0.02, 0.0)], 9, 36, lambda c: lay(steel("#b5b0ba")(c), gold()(c), (c.q[:, 0] > -0.10).astype(np.float32)), 0.005, "z").move(*top)
    return [p.on("beam").set(ghost=True) for p in out] + [rod.on("rod").set(name="rod", ghost=True)]


def drive(m):
    """The wheel, its rod, and the boiler house behind."""
    out = []
    bed = block([(CRANK[0] + x, CRANK[1] + y, z) for x, z in ((-0.30, 0.10), (0.30, 0.10), (-0.17, 0.88), (0.17, 0.88)) for y in (-0.15, 0.30)], 0.016, stone("#77717a", h=0.15, w=0.24))
    out.append(bed.on("house").set(name="bed", dens=0.8))
    m.bone("wheel", CRANK, "house")
    y = -0.30
    rim_ = ring(lathe([(-0.055, 0.40), (-0.055, 0.53), (0.055, 0.53), (0.055, 0.40), (-0.054, 0.40)], 22, 100, lambda c: lay(steel("#7d7984")(c), gold()(c), ((np.abs(c.q[:, 2] - 0.47) < 0.020)).astype(np.float32)), 0.008, "y")).move(*(CRANK + V(0, y, 0)))
    wheel = [rim_.set(name="rim")]
    for i in range(4):
        wheel.append(limb([(0.05, 0, 0), (0.42, 0, 0)], [(0.050, 0.036), (0.036, 0.030)], (5, 2), (20, 30), steel(IRONWORK), power=3).rot("y", 90 * i + 45).move(*(CRANK + V(0, y, 0))).set(name="spoke"))
    wheel.append(lathe([(-0.42, 0.0), (-0.42, 0.11), (-0.34, 0.13), (-0.24, 0.13), (-0.20, 0.07), (0.02, 0.07), (0.02, 0.0)], 11, 48, gold(), 0.008, "y").move(*CRANK).set(name="hub"))
    wheel.append(limb([CRANK + V(-0.07, -0.19, 0), PIN + V(0.07, -0.19, 0)], [(0.060, 0.030)] * 2, (6, 2), (24, 20), steel(IRON_MID), power=3).set(name="crank"))
    out += [p.on("wheel").set(ghost=True) for p in wheel]
    m.bone("pitman", PIN, "house")
    arm = limb([PIN + V(0, -0.14, -0.05), PIN + V(0, -0.14, 0.38), TAIL + V(0, -0.14, 0.05)], [(0.052, 0.034), (0.040, 0.030), (0.052, 0.034)], (6, 3), (24, 50), steel("#9a95a0"), power=3, up=(1, 0, 0))
    out.append(arm.on("pitman").set(name="pitman", ghost=True))
    # boiler house
    x0, x1, y0, y1, top = -1.34, -0.52, 0.52, 1.26, 0.86

    def wall(c):
        d = lay(courses(c, BRICK, h=0.085, w=0.20, tone=0.20, gap=0.10), stone("#77717a", h=0.15, w=0.28)(c), (c.P[:, 2] < 0.28).astype(np.float32))
        return windows(d, c, [(-0.94, 0.38, (0, -1)), (0.95, 0.38, (-1, 0)), (0.95, 0.38, (1, 0))], 0.20, 0.36)
    out.append(block([(x, y_, z) for x in (x0, x1) for y_ in (y0, y1) for z in (0.10, top)], 0.014, wall).on("house").set(name="boilerhouse", dens=0.85))
    for r in gable_roof(x0, x1, y0, y1, top - 0.02, 1.30, shingles("#6b4a3a"), 0.08):
        out.append(r.on("house").set(dens=0.8))
    mid = (y0 + y1) / 2
    for x in (x0, x1):
        out.append(block([(x + k, a, b) for k in (-0.03, 0.03) for a, b in ((y0, top - 0.02), (y1, top - 0.02), (mid, 1.26))], 0.008, courses_skin(BRICK)).on("house").set(name="gable", dens=0.7))
    out.append(limb([(x0 - 0.11, mid, 1.325), (x1 + 0.11, mid, 1.325)], [(0.036, 0.030)] * 2, (5, 2), (22, 50), gold(), power=3).on("house").set(name="ridge"))
    m.bone("stack", (-0.70, 1.06, 0.9), "house")
    m.bone("smoke", (-0.70, 1.06, 2.14), "stack")
    h, r = 1.20, 0.130
    chimney = lathe([(-0.2, 0.0), (-0.2, r + 0.02), (0.20, r + 0.02), (0.24, r), (h - 0.14, r * 0.86), (h - 0.12, r + 0.030), (h, r + 0.040), (h, r - 0.02), (h - 0.1, r - 0.04), (h - 0.1, 0.0)], 12, 60,
                    lambda c: lay(courses(c, BRICK, h=0.085, w=0.16, tone=0.2, gap=0.1), steel(IRONWORK)(c), (c.q[:, 0] > h - 0.13).astype(np.float32)), 0.008, "z").move(-0.70, 1.06, 0.9)
    out.append(chimney.on("stack").set(name="stack", dens=0.9))
    return out


def courses_skin(col):
    return lambda c: courses(c, col, h=0.085, w=0.20, tone=0.20, gap=0.10)


def works(m):
    """The well, the pipe of glass, the barrel it fills."""
    out = []
    m.bone("glow", WELL + V(0, 0, 0.3), "house")
    m.bone("steam", DRUM + V(-0.40, 0, 0.46), "house")
    rim_ = lathe([(0.0, 0.0), (0.0, 0.36), (0.20, 0.33), (0.24, 0.36), (0.33, 0.36), (0.33, 0.25), (0.22, 0.24), (0.22, 0.0)], 18, 90,
                 lambda c: lay(lay(stone("#8a848c", h=0.12, w=0.2)(c), gold()(c), ((c.q[:, 0] > 0.225) & (c.q[:, 2] > 0.25)).astype(np.float32)), light(*GAS, by=lambda c: np.clip(1.1 - c.q[:, 2] / 0.26, 0, 1))(c), ((c.q[:, 2] < 0.235) & (c.q[:, 0] > 0.1)).astype(np.float32)), 0.010, "z").move(WELL[0] + 0.16, WELL[1], WELL[2])
    rim_.move(-0.02, 0, 0)
    out.append(rim_.on("house").set(name="well"))
    px, pz = 1.19, 0.30
    glass = lambda c: light("#a9f5df", "#0d6f63", by=lambda c: 0.30 + 0.3 * smooth(np.sin(c.q[:, 0] * 22)))(c)
    pipe = limb([(px, WELL[1] - 0.30, pz), (px, -0.66, pz), (px, -0.86, pz), (px - 0.06, -0.92, pz + 0.04), (px - 0.22, -0.92, pz + 0.16), (0.62, -0.92, 0.50)], [0.062] * 6, (7, 10), (30, 110), glass, up=(0, 0, 1))
    out.append(pipe.on("house").set(name="pipe", ghost=True))
    for at, n in (((px, -0.34, pz), "y"), ((px, -0.64, pz), "y"), ((0.72, -0.92, 0.50), "x")):
        out.append(lathe([(-0.035, 0.0), (-0.035, 0.095), (0.035, 0.095), (0.035, 0.0)], 10, 44, gold(), 0.008, n).move(*at).on("house").set(name="collar", dens=0.8))
    m.bone("gulp", (px, WELL[1] - 0.30, pz), "house")
    gulp = lathe([(-0.10, 0.0), (-0.07, 0.075), (0.0, 0.098), (0.07, 0.075), (0.10, 0.0)], 10, 36, light(*GAS, by=lambda c: 0.9 + 0 * c.q[:, 0]), 0.02, "y").move(px, WELL[1] - 0.30, pz)
    out.append(gulp.on("gulp").set(name="gulp", ghost=True, alone=True))
    # the barrel, lying, a third of it still empty
    m.bone("drum", DRUM + V(0, 0, -0.35), "house")
    R, L = 0.34, 0.62

    def jar(c):
        z = c.P[:, 2] - DRUM[2]
        level = 0.10 + 0.018 * np.sin(c.P[:, 0] * 14)
        full = smooth((level - z) / 0.03)
        d = lay(steel("#33505a")(c), light(*GAS, by=lambda c: np.clip(0.45 + 0.9 * (z - level + 0.10) + 0.25 * (c.noise(0.10, 2, 5) - 0.5), 0.12, 1))(c), full)
        bub = np.hypot((c.P[:, 0] / 0.15 % 1 - 0.5) * 0.15, (z + 0.2 + 0.05 * np.sin(np.floor(c.P[:, 0] / 0.15) * 3.1)) * 1.0) < 0.022
        d = lay(d, light("#ffffff", "#bffbe9", by=lambda c: 1 + 0 * c.q[:, 0])(c), (bub & (z < level)).astype(np.float32))
        return d
    out.append(lathe([(-L, 0.0), (-L, R - 0.02), (L, R - 0.02), (L, 0.0)], 18, 90, jar, 0.012).move(*DRUM).on("drum").set(name="glass", ghost=True))
    for s in (1, -1):
        cap = lathe([(-0.10, 0.0), (-0.10, R + 0.035), (0.05, R + 0.035), (0.10, R - 0.05), (0.14, 0.12), (0.18, 0.11), (0.18, 0.0)], 18, 84, lambda c: lay(steel(IRONWORK)(c), gold()(c), (((c.q[:, 0] < 0.05) & (np.abs(c.q[:, 0] + 0.03) > 0.045)) | (c.q[:, 0] > 0.14)).astype(np.float32)), 0.010)
        if s < 0:
            cap.rot("z", 180)
        out.append(cap.move(*(DRUM + V(L * s, 0, 0))).on("drum").set(name="cap"))
    for x in (-0.20, 0.20):
        out.append(lathe([(-0.035, 0.0), (-0.035, R + 0.022), (0.035, R + 0.022), (0.035, 0.0)], 18, 80, steel("#7d7984", trim=0.01), 0.006).move(*(DRUM + V(x, 0, 0))).on("drum").set(name="hoop"))
    for x in (-0.42, 0.42):
        out.append(block([DRUM + V(x + a, y, z) for a in (-0.07, 0.07) for y, z in ((-0.34, -0.40), (0.34, -0.40), (-0.30, -0.12), (0.30, -0.12), (-0.12, -0.26), (0.12, -0.26))], 0.012, boards("#6a4630", 0.2)).on("house").set(name="cradle", dens=0.8))
    valve = lathe([(0.0, 0.0), (0.0, 0.06), (0.10, 0.05), (0.12, 0.085), (0.16, 0.085), (0.16, 0.0)], 10, 40, gold(), 0.006, "z").move(*(DRUM + V(-0.40, 0, 0.30)))
    out.append(valve.on("drum").set(name="valve"))
    return out


def oil_pump(textures=True):
    m = Model("oil_pump", "humans")
    m.zoom = 1.0
    m.bone("house", (0, 0, 0.1), "root")
    m.add(footing(), trestle(m), drive(m), works(m), horse(m))
    at = (-1.24, 1.26, 2.55)
    pole = limb([(-1.24, 1.26, 0.1), (-1.24, 1.26, 1.5), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), steel(IRONWORK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "house", 0.85, 0.25)
    m.add(pole.on("house").set(name="pole"), tip_.on("house").set(name="tip"), flag)
    oil_pump_moves.clips(m, chain, PIVOT, CRANK, THROW, TAIL, BIT + V(0.16, 0, 0.28))
    m.build(textures)
    return m
