"""The Hacker: an armillary sphere that has put on a hood. In the middle of its rings sits one great lens, which sees what hides; it has
two thin arms, a tuning fork that puts machines out of beat and a flask that eats armour. What they are proud of: the rings; what is
mended: the hood."""
import math

from humans_men import *
from model import Model
from rover import ring
import hacker_moves

MID = V(0, 0, 0.80)
TILT = 42                              # how the inner ring leans: high ahead, low behind, so that the arms pass below it


def rings(m):
    m.bone("equator", MID, "soul")
    m.bone("orbit", MID, "soul")

    outer = ring(lathe([(-0.014, 0.455), (-0.014, 0.545), (0.014, 0.545), (0.014, 0.455), (-0.0139, 0.455)], 24, 120, None, 0.004, "z"))

    def flat(c):
        r, a = np.hypot(c.P[:, 0], c.P[:, 1]), np.arctan2(c.P[:, 1], c.P[:, 0])
        d = gold("#c58a2c")(c)
        d = lay(d, steel(IRON)(c), ((np.abs((a / TAU * 36) % 1 - 0.5) * r * TAU / 36 < 0.008) & (r > 0.50) & (r < 0.53)).astype(np.float32))
        d = lay(d, steel(IRON_MID)(c), ((r > 0.472) & (r < 0.497)).astype(np.float32))
        return lay(d, light(*BLUE, by=lambda c: 0.5 + 0 * c.q[:, 0])(c), ((np.abs((a / TAU * 6) % 1 - 0.5) * r * TAU / 6 < 0.030) & (r > 0.475) & (r < 0.494)).astype(np.float32))
    outer.skin(flat).move(*MID)
    inner = ring(lathe([(-0.030, 0.395), (-0.030, 0.420), (0.030, 0.420), (0.030, 0.395), (-0.0299, 0.395)], 22, 110, lambda c: lay(steel("#8c5a30")(c), gold()(c), (np.abs(c.q[:, 0]) > 0.019).astype(np.float32)), 0.004, "z"))
    out = [outer.on("equator").set(name="equator", ghost=True, alone=True)]
    beads = []
    for a, r, col in ((20, 0.052, light(*BLUE, by=lambda c: 0.25 + 0 * c.ao)), (150, 0.040, gold()), (260, 0.062, gold("#9a6420"))):
        p = V(0.408 * math.cos(math.radians(a)), 0.408 * math.sin(math.radians(a)), 0)
        beads.append(lathe([(-r, 0.0), (-r * 0.7, r * 0.72), (0, r), (r * 0.7, r * 0.72), (r, 0.0)], 9, 36, col, r * 0.3, "z").move(*p))
    for p, n in ((inner, "orbit"), *[(b, "planet") for b in beads]):
        out.append(p.rot("y", -TILT).move(*MID).on("orbit").set(name=n, ghost=True, alone=True))
    return out


def soul(m):
    """The eye in its socket, hung on two pins."""
    m.bone("soul", MID, "root")
    m.bone("eye", MID, "soul")
    m.bone("lid", MID, "eye")
    socket = lathe([(-0.17, 0.0), (-0.16, 0.09), (-0.08, 0.175), (0.06, 0.20), (0.13, 0.185), (0.165, 0.165), (0.165, 0.135), (0.13, 0.125), (0.12, 0.0)], 16, 88, lambda c: lay(steel(IRON_MID)(c), gold()(c), (c.q[:, 0] > 0.11).astype(np.float32)), 0.007).move(*MID)

    def iris(c):
        r, a = c.q[:, 2], np.arctan2(c.P[:, 2] - MID[2], c.P[:, 1])
        d = light(*BLUE, by=lambda c: smooth(1.2 - r / 0.10) + 0.25 * (np.sin(a * 16) > 0.3))(c)
        d = lay(d, plain(c, "#0e2733", 0.4), ((r > 0.113) | (r < 0.040)).astype(np.float32))
        return lay(d, light(*BLUE, by=lambda c: 1 + 0 * r)(c), (np.hypot(c.P[:, 1] + 0.030, c.P[:, 2] - MID[2] - 0.036) < 0.017).astype(np.float32))
    lens = lathe([(0.10, 0.0), (0.10, 0.132), (0.145, 0.122), (0.175, 0.085), (0.190, 0.040), (0.194, 0.0)], 14, 72, iris, 0.0).move(*MID)
    lid = sheet(lambda u, v: MID + np.stack([0.196 * np.cos(np.radians(8 + 74 * v)) * np.sin(np.radians(25 + 130 * u)), -0.196 * np.cos(np.radians(25 + 130 * u)), 0.196 * np.sin(np.radians(8 + 74 * v)) * np.sin(np.radians(25 + 130 * u)) ** 0.5], -1), (7, 4), (50, 30), 0.014, steel("#8c5a30", trim=0.012))
    pins = both(lathe([(0.17, 0.0), (0.17, 0.028), (0.44, 0.020), (0.44, 0.0)], 6, 24, gold(), 0.004, "y").move(*MID))
    return [socket.on("eye").set(name="socket", ghost=True), lens.on("eye").set(name="lens", dens=1.5), lid.on("lid").set(name="lid", ghost=True)] + [p.on("soul").set(name="pin") for p in pins]


def velvet(c):
    """Green as a night in the woods, sewn with golden stars, as he who reads them wears it."""
    d = cloth("#14261f")(c)
    u, v = c.q[:, 0] / 0.115, c.q[:, 1] / 0.100
    u = u + 0.5 * (np.floor(v) % 2)
    i, j = np.floor(u), np.floor(v)
    x, y = (u % 1 - 0.5) * 0.115 + 0.018 * np.sin(i * 7 + j * 3), (v % 1 - 0.5) * 0.100 + 0.015 * np.sin(i * 5 + j * 11)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    big = 0.016 + 0.007 * np.sin(i * 3 + j * 5)
    d = lay(d, gold("#e0b050")(c), ((r < big * (0.55 + 0.75 * np.abs(np.cos(a * 2 + i)) ** 3)) & (v > 0.8)).astype(np.float32))
    return lay(d, gold()(c), (c.q[:, 1] < 0.030).astype(np.float32))


def hood(m):
    m.bone("hood", MID + (-0.10, 0, 0.05), "soul")

    def cowl(u, v):
        a = np.radians(-128 + 256 * u)
        r = 0.250 - 0.03 * np.cos(a) * (1 - v) + 0.055 * smooth((v - 0.55) / 0.45)
        x = 0.125 * (1 - v) * (0.35 + 0.65 * np.cos(a)) - 0.30 * v + 0.03
        top = np.cos(a)
        z = MID[2] + top * r * np.where(top > 0, 1.08 - 0.25 * v, 1.0) + 0.05 * np.sin(np.pi * v) * np.maximum(top, 0) - 0.17 * v ** 2
        return np.stack([x - 0.03 * np.cos(u * 22) * v, -np.sin(a) * r, z + 0.015 * np.cos(u * 30) * v], -1)
    cl = sheet(cowl, (14, 7), (110, 70), 0.020, velvet)
    at, o = spot(cl, (-0.35, -0.55, 0.8))
    patch = bolted([(-0.06, -0.055), (0.06, -0.05), (0.065, 0.055), (-0.055, 0.05)], at, o, (1, 0, 0), onto=cl, turn=14, col="#a9874f", thick=0.010)
    # the robe below: a narrow bell of cloth that ends in rags
    m.bone("robe0", MID + (-0.04, 0, -0.17), "soul")
    m.bone("robe1", MID + (-0.07, 0, -0.42), "robe0")

    def robe(u, v):
        a = TAU * u
        r = 0.155 + 0.055 * np.sin(np.pi * np.minimum(v * 1.3, 1)) - 0.10 * v
        rag = 0.10 * np.abs(np.sin(a * 2.5)) * smooth((v - 0.7) / 0.3)
        return np.stack([-0.04 - 0.06 * v + np.cos(a) * (r + 0.014 * np.sin(a * 7) * v), np.sin(a) * (r + 0.014 * np.sin(a * 7) * v), MID[2] - 0.13 - 0.58 * v + rag], -1)
    rob = sheet(robe, (12, 7), (100, 70), 0.016, lambda c: lay(cloth("#1b2a22")(c), gold()(c), (np.abs(c.q[:, 1] - 0.10) < 0.016).astype(np.float32)))
    t = lambda q: np.clip((MID[2] - 0.17 - q[:, 2]) / 0.50, 0, 1)
    rob.on(lambda q: {"robe0": 1 - smooth((t(q) - 0.30) / 0.4), "robe1": smooth((t(q) - 0.30) / 0.4)})
    ends, chain = streamers(m, MID + (-0.26, 0, 0.05), [(0.66, 0.085, 0.35), (0.54, -0.085, -0.35)], wide=0.125, up="hood")
    return [cl.on("hood").set(name="hood", dens=1.1, ghost=True), patch.on("hood"), rob.set(name="robe", ghost=True), *ends], chain + [("robe0", Vector(MID + (-0.07, 0, -0.42))), ("robe1", Vector(MID + (-0.10, 0, -0.70)))]


def arms(m):
    sh, el, ha = MID + (0.02, 0.15, -0.13), MID + (0.10, 0.34, -0.27), MID + (0.34, 0.30, -0.24)
    m.bone("up.L", sh, "soul")
    m.bone("fore.L", el, "up.L")
    m.bone("hand.L", ha, "fore.L")
    up = limb([sh, (sh + el) / 2, el], [0.026, 0.022, 0.024], (6, 3), (24, 30), steel(IRON_MID))
    knob = lathe([(-0.03, 0.0), (-0.03, 0.036), (0.03, 0.036), (0.03, 0.0)], 8, 28, gold(), 0.006, "z").move(*el)
    fore = limb([el, (el * 0.4 + ha * 0.6), ha], [0.024, 0.030, 0.022], (6, 4), (24, 36), lambda c: lay(steel(IRON_MID)(c), gold()(c), (c.q[:, 0] > 0.045).astype(np.float32)))
    fist = block([(ha[0] + x, ha[1] + y, ha[2] + z) for x in (-0.02, 0.055) for y in (-0.035, 0.035) for z in (-0.045, 0.040)], 0.014, leather("#5a3626"))
    out = [q for p, b, n in ((up, "up.L", "upper"), (knob, "fore.L", "elbow"), (fore, "fore.L", "fore"), (fist, "hand.L", "fist")) for q in both(p.on(b).set(name=n, ghost=True))]
    # left the fork, right the flask
    g = ha + (0.02, 0, 0)
    m.bone("fork", g, "hand.L")
    stem = limb([g + (0, 0, -0.10), g + (0, 0, 0.0), g + (0, 0, 0.10)], [0.014, 0.014, 0.018], (6, 3), (20, 24), gold())
    tine = lambda s: limb([g + (0, 0, 0.095), g + (0, 0.050 * s, 0.13), g + (0, 0.055 * s, 0.24), g + (0, 0.052 * s, 0.36)], [0.020, 0.019, 0.017, 0.015], (6, 6), (20, 40), lambda c: lay(steel("#c9ccd6")(c), light(*BLUE, by=lambda c: 0.6 + 0 * c.q[:, 0])(c), (c.q[:, 0] > 0.10).astype(np.float32)))
    m.bone("tip", g + (0, 0, 0.36), "fork")
    out += [stem.on("fork").set(name="stem", ghost=True), tine(1).on("fork").set(name="tine", ghost=True), tine(-1).on("fork").set(name="tine2", ghost=True)]
    h = (ha + (0.02, 0, 0)) * (1, -1, 1)
    m.bone("flask", h, "hand.R")
    fl = lathe([(-0.11, 0.0), (-0.105, 0.045), (-0.055, 0.082), (0.0, 0.078), (0.045, 0.030), (0.10, 0.026), (0.105, 0.036), (0.125, 0.036), (0.125, 0.0)], 11, 52, lambda c: lay(light("#f2ffd0", "#7fc21e", by=lambda c: smooth(0.9 - (c.q[:, 0] + 0.1) / 0.18))(c), gold()(c), ((c.q[:, 0] > 0.03)).astype(np.float32)), 0.004, "z").move(*(h + V(0, 0, 0.02)))
    out.append(fl.on("flask").set(name="flask", ghost=True, dens=1.2))
    # the folded gun it lets fall
    m.bone("crate", MID + (0.16, 0, -0.50), "soul")
    c0 = MID + (0.16, 0, -0.50)
    crate = block([c0 + V(x, y, z) for x in (-0.13, 0.13) for y in (-0.13, 0.13) for z in (-0.12, 0.12)], 0.016, lambda c: lay(leather("#7a5334")(c), steel(IRON_MID)(c), (np.sort(np.abs(c.P - c0), axis=1)[:, 1] > 0.098).astype(np.float32)))
    out.append(crate.on("crate").set(name="crate", ghost=True, alone=True))
    return out


def hacker(textures=True):
    m = Model("hacker", "humans", ground=False)
    m.zoom = 1.0
    eye_ = soul(m)
    cl, chain = hood(m)
    m.add(eye_, rings(m), cl, arms(m))
    hacker_moves.clips(m, chain, TILT)
    m.info["air"] = True
    m.info["down"] = 0.9
    m.build(textures)
    return m
