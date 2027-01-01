"""The Gunship: a pike of dark steel that swims through the air between two screws of sailcloth, a hooded rider low on its back.
Its rockets lie in two bronze tubes under the gills. What they are proud of: the screws, cut from one cloth each; what is mended: the
right screw and a plate on its flank."""
import math

from humans_men import *
from model import Model
import chopper_moves

SCREW = V(0.10, 0.70, 0.86)
TUBE = V(0.22, 0.335, 0.47)
SEAT = V(-0.20, 0, 0.86)
NIGHT, BELLY = "#3b372e", "#98927f"
FAR = 0.44                                # how far a screw reaches


def fish(m):
    """Snout, back and tail in one skin; it bends in two places behind the rider."""
    m.bone("tail1", (-0.52, 0, 0.66), "hull")
    m.bone("tail2", (-0.92, 0, 0.68), "tail1")
    path = [(1.12, 0, 0.615), (0.98, 0, 0.635), (0.74, 0, 0.665), (0.48, 0, 0.70), (0.16, 0, 0.685), (-0.20, 0, 0.67), (-0.55, 0, 0.67), (-0.88, 0, 0.68), (-1.10, 0, 0.69)]
    size = [(0.050, 0.020), (0.105, 0.040), (0.140, 0.070), (0.170, 0.135), (0.225, 0.190), (0.215, 0.190), (0.150, 0.145), (0.085, 0.085), (0.045, 0.055)]

    def skin(c):
        x, y, z = c.P[:, 0], c.P[:, 1], c.P[:, 2]
        d = steel(NIGHT)(c)
        d = lay(d, steel(BELLY)(c), smooth((0.655 - z - 0.02 * np.sin(x * 17)) / 0.03).astype(np.float32))
        scale = np.abs(((x + 0.055 * np.cos(np.arctan2(y, z - 0.67) * 7)) / 0.115) % 1 - 0.5)          # rows of scales, each row a hollow line
        on = (x < 0.16) & (z > 0.655)
        d["col"] = d["col"] * np.where(on & (scale > 0.43), 0.58, 1.0)[:, None]
        d = lay(d, steel(IRON_PALE, team=1.0)(c), ((np.abs(y) < np.where(x > 0, 0.085 * np.clip((0.90 - x) / 0.35, 0, 1), 0.075 + 0.03 * x)) & (z > 0.66) & ((x < -0.42) | (x > 0.20) & (x < 0.86))).astype(np.float32))      # a blaze along the back
        gill = np.abs(x - 0.33 - 1.6 * (z - 0.70) ** 2 / 0.14)
        return lay(d, gold()(c), (gill < 0.020).astype(np.float32))
    body = limb(path, size, (14, 15), (90, 220), skin, power=2.5)
    t = lambda q: q[:, 0]
    body.on(lambda q: {"hull": smooth((t(q) + 0.64) / 0.24), "tail1": (1 - smooth((t(q) + 0.64) / 0.24)) * smooth((t(q) + 1.02) / 0.20), "tail2": 1 - smooth((t(q) + 1.02) / 0.20)})
    m.bone("jaw", (0.50, 0, 0.60), "hull")
    jaw = limb([(1.20, 0, 0.575), (1.05, 0, 0.560), (0.80, 0, 0.560), (0.48, 0, 0.585)], [(0.050, 0.022), (0.098, 0.034), (0.120, 0.046), (0.130, 0.070)], (10, 6), (60, 70), steel(BELLY, more=lambda c, d: lay(d, steel(IRON_MID)(c), (c.P[:, 2] < 0.535).astype(np.float32))), power=2.6)
    teeth = []
    for x, y in ((1.10, 0.062), (0.98, 0.088), (0.86, 0.104)):
        teeth += both(lathe([(0.0, 0.019), (0.030, 0.013), (0.070, 0.0)], 5, 16, steel("#e6dfd0"), 0.002, "z").move(x, y, 0.575))
    eye = lathe([(-0.02, 0.0), (-0.01, 0.062), (0.018, 0.058), (0.022, 0.042), (0.040, 0.030), (0.046, 0.0)], 12, 48, lambda c: lay(gold()(c), light(*BLUE, by=lambda c: smooth(1.2 - c.q[:, 2] / 0.040))(c), (c.q[:, 2] < 0.043).astype(np.float32)), 0.004)
    eye.aim((0.30, 1, 0.55)).move(0.56, 0.140, 0.775)
    brow = limb([(0.72, 0.120, 0.765), (0.58, 0.155, 0.835), (0.42, 0.155, 0.850)], [(0.018, 0.012), (0.030, 0.018), (0.018, 0.014)], (5, 4), (24, 40), steel(NIGHT))
    flank = bolted([(-0.11, -0.065), (0.10, -0.075), (0.115, 0.06), (-0.09, 0.07)], (-0.36, -0.185, 0.745), (0, -1, 0.75), (0, 0.75, 1), onto=None, col="#8a5a38", turn=8)
    out = [body.set(name="body", dens=1.15, soft=70.0), jaw.on("jaw").set(name="jaw", ghost=True), *[p.on("jaw").set(name="tooth", dens=0.7, ghost=True) for p in teeth], *both(eye.on("hull").set(name="eye", dens=1.5)), *both(brow.on("hull").set(name="brow")), flank.on("hull")]
    # fins: a fork behind, one far back on the back as pikes have it, two small ones below
    cloth_ = lambda ribs: cloth(team=1.0, more=lambda c, d: lay(lay(d, steel(IRON_PALE)(c), ribs(c)), gold()(c), (c.rim < 0.016).astype(np.float32)))
    rays = lambda c: step(0.10, 0.04, np.abs((np.arctan2(c.q[:, 1], c.q[:, 0] + 0.16) * 4.2) % 1 - 0.5))
    look = dict(corner=0.014, rim=0.007, lo=0.09, hi=0.011)
    fork = plate([(-0.02, -0.055), (0.12, -0.13), (0.34, -0.30), (0.30, -0.12), (0.22, 0.0), (0.33, 0.15), (0.40, 0.38), (0.14, 0.17), (-0.02, 0.06)], 0.026, skin=cloth_(rays), **look).face((0, 1, 0), (0, 0, 1), (0, 0, 0)).move(-1.07, 0, 0.69)
    dorsal = plate([(0.0, 0.0), (0.06, 0.17), (0.20, 0.30), (0.34, 0.33), (0.28, 0.16), (0.31, -0.02)], 0.024, skin=cloth_(rays), **look).face((0, 1, 0), (0, 0, 1), (0, 0, 0)).move(-0.62, 0, 0.80)
    low = plate([(0.0, 0.0), (0.03, 0.14), (0.15, 0.27), (0.27, 0.27), (0.20, 0.10), (0.20, 0.0)], 0.022, skin=cloth_(rays), **look).face((0, 1, 0), (0, 0, 1), (0, 0, 0)).rot("x", -128).move(-0.58, 0.085, 0.60)
    out += [fork.on("tail2").set(name="fork"), dorsal.on("tail1").set(name="dorsal"), *both(low.on("tail1").set(name="low"))]
    return out


def screws(m):
    """One turn and a little of sailcloth climbing round a mast: an air-screw as the old drawings have it."""
    turns = math.radians(430)
    m.bone("arm.L", (0.10, 0.18, 0.72), "hull")
    m.bone("screw.L", SCREW, "arm.L")

    def fn(u, v):
        a = turns * u
        r = 0.035 + (FAR - 0.035) * v * (1 - 0.18 * (1 - u))
        return np.stack([np.cos(a) * r, np.sin(a) * r, 0.30 * u + 0.05 * v ** 2 - 0.02 + 0.05 * np.sin(u * 24) * v ** 2 * 0.25], -1)

    def skin(mend):
        def more(c, d):
            x, y = c.P[:, 0] - SCREW[0], (-1 if mend else 1) * c.P[:, 1] - SCREW[1]
            r, a = np.hypot(x, y), np.arctan2(y, x)
            d = lay(d, cloth(team=1.0)(c), ((r > FAR * 0.70) & (r < FAR * 0.90)).astype(np.float32))
            rib = np.abs((a / TAU * 8) % 1 - 0.5) * r
            d["col"] = d["col"] * np.where(rib > 0.5 * r - 0.012, 0.66, 1.0)[:, None]
            if mend:
                k = (np.abs(r - 0.30) < 0.085) & (np.abs(a - 0.6) < 0.34)
                d = lay(d, cloth("#a9874f")(c), k.astype(np.float32))
            return lay(d, gold()(c), (c.q[:, 1] > c.q[:, 1].max() * 0.90).astype(np.float32))
        return cloth("#a79f8c", more=more)
    out = []
    for side, s in (("L", 1), ("R", -1)):
        sail = sheet(fn, (30, 4), (230, 40), 0.014, skin(s < 0))
        if s < 0:
            sail.scale(1, -1, 1)
        at = SCREW * (1, s, 1)
        out.append(sail.move(*at).on(f"screw.{side}").set(name="sail" if s > 0 else "darned", ghost=True, soft=50.0, alone=True))
    mast = lathe([(-0.17, 0.0), (-0.16, 0.045), (-0.10, 0.062), (-0.05, 0.062), (-0.03, 0.030), (0.33, 0.022), (0.345, 0.045), (0.37, 0.050), (0.40, 0.030), (0.47, 0.0)], 9, 44, lambda c: lay(leather("#6a4630")(c), gold()(c), ((c.q[:, 0] < -0.03) | (c.q[:, 0] > 0.33)).astype(np.float32)), 0.004, "z").move(*SCREW)
    out += both(mast.on("screw.L").set(name="mast", alone=True, ghost=True))
    arm_ = limb([(0.10, 0.16, 0.70), (0.10, 0.42, 0.63), (0.10, 0.70, 0.70)], [(0.055, 0.040), (0.040, 0.030), (0.050, 0.040)], (7, 6), (40, 70), steel(IRON_MID, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0] - 0.30) < 0.022).astype(np.float32))), power=3)
    out += both(arm_.on("arm.L").set(name="arm"))
    return out


def tubes(m):
    m.bone("tube.L", TUBE, "hull")
    m.bone("tip", TUBE + (0.45, 0, 0.0), "tube.L")

    def skin(c):
        x = c.q[:, 0]
        d = steel("#8c5a30")(c)
        d = lay(d, gold()(c), ((np.abs(x + 0.10) < 0.022) | (np.abs(x - 0.16) < 0.022) | (x > 0.345)).astype(np.float32))
        return lay(d, light(*EMBER, by=lambda c: 0.15 + 0 * c.q[:, 0])(c), ((x > 0.30) & (c.q[:, 2] < 0.058) & (x < 0.36)).astype(np.float32))
    case = lathe([(-0.44, 0.0), (-0.43, 0.040), (-0.36, 0.075), (-0.10, 0.088), (0.30, 0.088), (0.35, 0.105), (0.39, 0.105), (0.39, 0.082), (0.33, 0.060), (0.335, 0.0)], 13, 64, skin, 0.005).move(*TUBE)
    hold = [limb([(x, 0.17, 0.60), (x, 0.27, 0.575), (x, 0.335, 0.53)], [(0.032, 0.022)] * 3, (5, 3), (20, 24), steel(IRON_MID), power=3) for x in (0.10, 0.36)]
    return both(case.on("tube.L").set(name="tube", ghost=True)) + [q for h in hold for q in both(h.on("hull").set(name="hold", dens=0.7))]


def rider(m):
    """He lies forward over the saddle, both hands on the horns; under the hood only two lights."""
    x, _, z = SEAT
    m.bone("hips", SEAT, "hull")
    m.bone("chest", SEAT + (0.07, 0, 0.16), "hips")
    m.bone("head", SEAT + (0.20, 0, 0.36), "chest")
    saddle = block([(a, b, c_) for a, c_ in ((-0.40, 0.90), (-0.05, 0.875), (0.02, 0.90)) for b in (-0.115, 0.115)] + [(a, b, 0.80) for a in (-0.40, 0.02) for b in (-0.14, 0.14)], 0.018, leather("#6b3f28"))
    trunk = limb([SEAT + (-0.06, 0, 0.02), SEAT + (-0.02, 0, 0.12), SEAT + (0.06, 0, 0.23), SEAT + (0.15, 0, 0.33)], [(0.105, 0.090), (0.115, 0.095), (0.150, 0.105), (0.085, 0.075)], (9, 6), (50, 60), leather("#43382a"), up=(1, 0, 0))
    legs = both(limb([SEAT + (-0.04, 0.09, 0.02), SEAT + (0.14, 0.215, -0.02), SEAT + (0.06, 0.235, -0.17), SEAT + (-0.02, 0.235, -0.27)], [0.070, 0.064, 0.052, 0.046], (7, 7), (36, 60), lambda c: lay(cloth("#3a3226")(c), leather("#6a4128")(c), (c.P[:, 2] < 0.755).astype(np.float32))))
    m.bone("arm.up.L", SEAT + (0.11, 0.135, 0.29), "chest")
    m.bone("fore.L", SEAT + (0.28, 0.235, 0.19), "arm.up.L")
    m.bone("hand.L", (0.26, 0.155, 0.985), "fore.L")
    upper = limb([SEAT + (0.10, 0.12, 0.295), SEAT + (0.19, 0.19, 0.25), SEAT + (0.28, 0.235, 0.19)], [0.062, 0.054, 0.046], (7, 4), (30, 36), leather("#43382a"))
    fore = limb([SEAT + (0.28, 0.235, 0.19), SEAT + (0.37, 0.20, 0.155), SEAT + (0.46, 0.155, 0.125)], [0.047, 0.050, 0.036], (7, 4), (30, 36), lambda c: lay(leather("#6a4128")(c), gold()(c), (np.abs(c.q[:, 0] - 0.0) < 0.016).astype(np.float32)))
    horn = limb([(0.20, 0.02, 0.86), (0.25, 0.10, 0.93), (0.27, 0.155, 0.985), (0.25, 0.235, 1.03)], [0.022, 0.020, 0.018, 0.020], (6, 5), (24, 40), gold())
    pad = plate([(-0.075, -0.06), (-0.085, 0.05), (0.0, 0.10), (0.085, 0.05), (0.075, -0.06)], 0.022, rx=0.12, corner=0.015, rim=0.007, lo=0.06, hi=0.010, skin=steel(IRON_PALE, trim=0.016)).face((0.15, 0.9, 0.75), (-0.5, 0, 1), SEAT + (0.11, 0.165, 0.33))
    h = SEAT + (0.235, 0, 0.445)

    def cowl(u, v):
        """A hood drawn far forward to a point, falling on the shoulders."""
        a = np.radians(-142 + 284 * u)
        r = 0.118 + 0.014 * np.cos(a) + 0.05 * np.maximum(v - 0.6, 0) ** 1.0
        fx = 0.150 * (1 - v) * (0.45 + 0.55 * np.cos(a)) - 0.24 * v
        zc = -0.08 * np.maximum(v - 0.35, 0) * (1 + 1.2 * v)
        return np.stack([h[0] + fx, h[1] - np.sin(a) * r, h[2] + np.cos(a) * r * (1.0 - 0.12 * v) + zc], -1)
    hood = sheet(cowl, (12, 6), (90, 60), 0.018, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), (c.q[:, 1] < 0.022).astype(np.float32))))
    face_ = lathe([(-0.06, 0.0), (-0.05, 0.085), (0.04, 0.092), (0.085, 0.060), (0.095, 0.0)], 10, 40, lambda c: lay(plain(c, "#15141b", 0.8), light(*BLUE, by=lambda c: 0.8 + 0 * c.q[:, 0])(c), ((np.abs(np.abs(c.P[:, 1]) - 0.036) < 0.022) & (np.abs(c.P[:, 2] - h[2] - 0.004) < 0.013) & (c.P[:, 0] > h[0])).astype(np.float32)), 0.004).move(*h)
    shawl = sheet(lambda u, v: np.stack([h[0] - 0.13 - 0.10 * v + 0.10 * np.cos(np.radians(-130 + 260 * u)) * (0.6 + 0.7 * v), -np.sin(np.radians(-130 + 260 * u)) * (0.12 + 0.13 * v), h[2] - 0.08 - 0.15 * v - 0.03 * v * np.cos(u * 30) - 0.03], -1), (12, 4), (80, 40), 0.016, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), (c.q[:, 1] > 0.145).astype(np.float32))))
    ends, chain = streamers(m, SEAT + (0.02, 0, 0.36), [(0.52, 0.055, 0.25), (0.42, -0.05, -0.3)], wide=0.075)
    parts = [saddle.on("hull").set(name="saddle"), trunk.on(lambda q: {"hips": 1 - smooth((q[:, 2] - z - 0.08) / 0.1), "chest": smooth((q[:, 2] - z - 0.08) / 0.1)}).set(name="trunk"), *[p.on("hips").set(name="leg") for p in legs]]
    parts += both(upper.on("arm.up.L").set(name="upper")) + both(fore.on("fore.L").set(name="fore")) + both(horn.on("hull").set(name="horn")) + both(pad.on("arm.up.L").set(name="pad"))
    parts += [hood.on("head").set(name="hood", dens=1.2, ghost=True), face_.on("head").set(name="face", dens=1.4, ghost=True), shawl.on("chest").set(name="shawl", ghost=True), *ends]
    return parts, chain


def chopper(textures=True):
    m = Model("chopper", "humans", ground=False)
    m.zoom = 1.0
    m.bone("hull", (0, 0, 0.67), "root")
    m.add(fish(m), screws(m), tubes(m))
    man, chain = rider(m)
    m.add(man)
    chopper_moves.clips(m, chain)
    m.info["air"] = True
    m.info["down"] = 0.9
    m.build(textures)
    return m
