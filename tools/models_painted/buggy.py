"""Buggy and Flamer are one machine and one man: he sits in it, or he wears it. Wheels become shoulders and hips, the tank his back,
the prow his breastplate, the ring of the gun his belt. Both bodies are this one with other clips (flamer.py), so that the change is
played and not swapped. What they are proud of: the brass salamander that spits the fire; what is mended: the tank."""
from humans_men import *
from model import Model
from shapes import slab
import buggy_moves

J = joints(hips=0.50, chest=0.58, head=0.90, hip=0.115, knee=0.27, shoulder=(0.0, 0.235, 0.825), wrist_l=(0.30, 0.16, 0.70), wrist_r=(0.20, -0.30, 0.62), arm=0.205)
REAR, FRONT = 0.340, 0.255
RW, FW = V(-0.60, 0.545, REAR), V(0.60, 0.470, FRONT)
RING = V(-0.10, 0, 0.66)
GUN = V(0.24, 0, 0.735)
TANK = V(-0.62, 0, 0.62)
PROW = V(0.16, 0, 0.30)
RUST = "#6a3823"


def clothes(body):
    def skin(c):
        p = c.P
        d = leather("#4d3a33")(c)
        d = lay(d, cloth("#39343a")(c), ((p[:, 2] < J["hips"][2] + 0.01) & (np.abs(p[:, 1]) < 0.27)).astype(np.float32))
        return lay(d, leather("#7a5534")(c), ((p[:, 0] > 0.05) & (np.abs(p[:, 1]) < 0.125) & (p[:, 2] > 0.30) & (p[:, 2] < 0.80)).astype(np.float32))
    return dressed(body, J, skin, 1300)


def helm():
    """A dome of brass like a stove: a window with bars, fire-light behind it, a pipe to breathe through, a fin in his owner's colour."""
    z = J["head"][2]
    dome = lathe([(-0.02, 0.135), (0.02, 0.160), (0.10, 0.168), (0.18, 0.155), (0.24, 0.115), (0.275, 0.055), (0.285, 0.0)], 14, 80, lambda c: lay(steel("#54443c")(c), gold()(c), ((c.q[:, 0] < 0.022) | (np.abs(c.q[:, 0] - 0.20) < 0.016)).astype(np.float32)), 0.0, "z").move(0.005, 0, z)
    frame_ = plate([(-0.100, -0.062), (-0.100, 0.055), (-0.060, 0.082), (0.060, 0.082), (0.100, 0.055), (0.100, -0.062), (0.060, -0.080), (-0.060, -0.080)], 0.055, rx=0.19, corner=0.012, rim=0.008, lo=0.045, hi=0.008, back=False,
                   skin=lambda c: lay(steel(IRON_MID)(c), light("#ffe9a0", "#ff7a14", by=lambda c: smooth(1.1 - np.hypot(c.q[:, 0] / 0.085, c.q[:, 1] / 0.066)))(c), ((c.rim > 0.026) & (np.abs(np.abs(c.q[:, 0]) - 0.030) > 0.0085)).astype(np.float32)))
    frame_.face((1, 0, 0.18), (0, 0, 1), (0.196, 0, z + 0.108))
    fin = block([(-0.155, 0.020, z + 0.06), (-0.215, 0.012, z + 0.14), (-0.13, 0.026, z + 0.315), (0.02, 0.028, z + 0.365), (0.12, 0.018, z + 0.300), (0.05, 0.026, z + 0.255), (-0.10, 0.026, z + 0.20)], 0.010, steel(IRON_PALE, team=1.0), both=True)
    pipe = limb([(0.12, 0.090, z + 0.025), (0.16, 0.10, z - 0.02), (0.10, 0.155, z - 0.06), (-0.04, 0.17, z - 0.04)], [0.030, 0.032, 0.028, 0.026], (7, 5), (36, 60), rubber("#2b2a31", 0.022, 0.005))
    return [p.on("head") for p in (dome.set(name="dome", dens=1.2), frame_.set(name="window", dens=1.5), fin.set(name="fin", dens=1.1), pipe.set(name="pipe"))]


def wheel(r, wide):
    """A tyre of iron with studs, a dish in the owner's colour outside, a golden boss."""
    w = wide / 2

    def skin(c):
        a, rad = c.q[:, 0], c.q[:, 2]
        d = rubber("#26252c", 0.05, 0.010, 1)(c) if False else steel("#3a3942")(c)
        d = lay(d, steel(IRON_PALE, team=1.0)(c), ((rad < r * 0.70) & (rad > r * 0.30) & (a > 0)).astype(np.float32))
        d = lay(d, gold()(c), ((((rad < r * 0.78) & (rad > r * 0.70)) | (rad < r * 0.30)) & (a > 0)).astype(np.float32))
        spoke = np.abs(np.sin(np.arctan2(c.P[:, 2] - 0, c.P[:, 0] - 0) * 3))
        return d
    p = lathe([(-w, 0.0), (-w, r * 0.72), (-w * 0.9, r * 0.90), (-w * 0.55, r), (w * 0.55, r), (w * 0.9, r * 0.90), (w * 0.95, r * 0.76), (w * 0.62, r * 0.70), (w * 0.80, r * 0.34), (w * 1.35, r * 0.28), (w * 1.5, r * 0.16), (w * 1.5, 0.0)], 20, 120, skin, 0.008, "y")
    studs = []
    for i in range(10):
        b = block([(x, y, z) for x in (-0.032, 0.032) for y in (-w * 1.02, w * 1.02) for z in (r * 0.965, r * 1.0 + 0.022)], 0.006, steel("#55535c")).rot("y", 36 * i)
        p.add(b)
    for i in range(6):        # cuts in the dish, so that one sees it turn
        cut = block([(x, y, z) for x in (-0.016, 0.016) for y in (w * 0.55, w * 0.86) for z in (r * 0.36, r * 0.66)], 0.004, steel(IRON_MID)).rot("y", 60 * i)
        p.add(cut)
    return p


def struts(m):
    out = []
    for n, W, r, wide, root in (("F", FW, FRONT, 0.135, V(0.36, 0.17, 0.34)), ("B", RW, REAR, 0.165, V(-0.42, 0.17, 0.42))):
        m.bone(f"s{n}.L", root, "root")
        m.bone(f"w{n}.L", W, f"s{n}.L")
        arm_ = limb([root, (root + W) / 2 + (0, 0, 0.05), W - (0, wide * 0.45, 0)], [(0.036, 0.046), (0.034, 0.042), (0.040, 0.046)], (7, 4), (36, 40), steel(IRON_MID, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0] - 0.045) < 0.018).astype(np.float32))), power=3)
        fender = None
        out += both(arm_.on(f"s{n}.L").set(name="strut", alone=True, ghost=True))
        out += both(wheel(r, wide).move(*W).on(f"w{n}.L").set(name="wheel", alone=True, ghost=True, dens=1.1))
    return out


def prow(m):
    """The nose: a shield folded down its keel, in the owner's colour within a wide rim of gold. Worn, it is his breastplate."""
    m.bone("prow", PROW, "root")
    o = [(-0.265, 0.02), (-0.250, 0.30), (-0.150, 0.66), (0.0, 0.84), (0.150, 0.66), (0.250, 0.30), (0.265, 0.02), (0.16, -0.05), (-0.16, -0.05)]
    p = plate(o, 0.040, keel=0.42, corner=0.03, rim=0.012, lo=0.10, hi=0.013, bulge=0.012, skin=steel(IRON_PALE, trim=0.030, team=lambda c: (c.rim > 0.046).astype(np.float32), more=lambda c, d: emblem(d, c, (0, 0.27), 0.16, 1)))
    p.face((0.34, 0, 1), (1, 0, -0.34), PROW + (0, 0, 0.205))
    bumper = limb([(0.84, -0.22, 0.20), (0.97, -0.10, 0.20), (1.00, 0.0, 0.20), (0.97, 0.10, 0.20), (0.84, 0.22, 0.20)], [0.030, 0.040, 0.046, 0.040, 0.030], (7, 8), (36, 60), steel(IRON_MID))
    belly = block([(0.16, -0.20, 0.20), (0.16, 0.20, 0.20), (0.16, -0.20, 0.40), (0.16, 0.20, 0.40), (0.90, -0.06, 0.18), (0.90, 0.06, 0.18), (0.88, -0.05, 0.22), (0.88, 0.05, 0.22)], 0.014, steel(IRON))
    lamps = both(lathe([(-0.05, 0.0), (-0.05, 0.036), (0.02, 0.050), (0.035, 0.050), (0.035, 0.038), (0.026, 0.0)], 10, 44, lambda c: lay(gold()(c), light("#fff4c8", "#ffb03a")(c), ((c.q[:, 2] < 0.039) & (c.q[:, 0] > 0)).astype(np.float32)), 0.003).move(0.70, 0.225, 0.33))
    return [x.on("prow").set(name=n, alone=True, ghost=True) for x, n in [(p.set(dens=1.1), "shield"), (bumper, "bumper"), (belly, "belly"), *[(l, "lamp") for l in lamps]]]


def chassis(m):
    m.bone("floor", (-0.10, 0, 0.22), "root")
    pan = block([(-0.52, -0.21, 0.20), (-0.52, 0.21, 0.20), (0.22, -0.22, 0.17), (0.22, 0.22, 0.17), (-0.52, -0.23, 0.30), (-0.52, 0.23, 0.30), (0.22, -0.24, 0.25), (0.22, 0.24, 0.25)], 0.016, steel(IRON))
    sides = both(plate([(-0.34, -0.07), (-0.34, 0.16), (-0.10, 0.20), (0.18, 0.09), (0.30, 0.05), (0.30, -0.07)], 0.030, corner=0.02, rim=0.008, lo=0.12, hi=0.012, skin=steel("#6a4a35", trim=0.018)).face((0, 1, 0.12), (0, 0, 1), (-0.10, 0.262, 0.33)))
    seat = block([(-0.30, -0.15, 0.30), (-0.30, 0.15, 0.30), (-0.02, -0.15, 0.28), (-0.02, 0.15, 0.28), (-0.30, -0.14, 0.36), (-0.30, 0.14, 0.36), (-0.02, -0.14, 0.34), (-0.02, 0.14, 0.34)], 0.016, leather("#7a3b28"))
    return [x.on("floor").set(name=n, alone=True, ghost=True) for x, n in [(pan, "pan"), *[(s, "side") for s in sides], (seat, "seat")]]


def tank(m):
    """Copper, banded, lying behind him with two pipes that spit; on his back it stands."""
    m.bone("tank", TANK, "root")
    x, y, z = TANK
    drum = lathe([(-0.27, 0.0), (-0.27, 0.08), (-0.235, 0.155), (-0.17, 0.185), (0.17, 0.185), (0.235, 0.155), (0.27, 0.08), (0.27, 0.0)], 16, 96, lambda c: lay(steel(RUST)(c), gold()(c), ((np.abs(np.abs(c.q[:, 0]) - 0.125) < 0.026)).astype(np.float32)), 0.010).move(x, y, z)
    cap = lathe([(0.0, 0.045), (0.045, 0.045), (0.06, 0.030), (0.06, 0.0)], 9, 32, gold(), 0.004, "z").move(x, 0, z + 0.175)
    pipes = both(limb([(x - 0.10, 0.10, z - 0.12), (x - 0.24, 0.13, z - 0.06), (x - 0.34, 0.14, z + 0.06), (x - 0.38, 0.145, z + 0.18)], [0.036, 0.038, 0.040, 0.052], (8, 6), (40, 60), lambda c: lay(steel(IRON_MID)(c), light(*EMBER)(c), ((c.q[:, 0] > c.q[:, 0].max() - 0.004)).astype(np.float32))))
    at, out = spot(drum, (-0.1, -0.55, 0.85))
    mend = bolted([(-0.085, -0.065), (0.075, -0.07), (0.085, 0.06), (-0.07, 0.07)], at, out, (1, 0.25, 0.3), onto=drum, turn=8)
    m.bone("vent", (x - 0.39, 0.145, z + 0.24), "tank")
    m.bone("vent2", (x - 0.39, -0.145, z + 0.24), "tank")
    return [p.on("tank").set(name=n, alone=True, ghost=True) for p, n in [(drum.set(dens=1.1), "drum"), (cap, "cap"), *[(q, "exhaust") for q in pipes], (mend, "patch")]]


def salamander(m, turret):
    """The gun: a tube that ends in the head of a brass salamander, fire in its throat, on a ring about the driver."""
    m.bone(turret, RING, "root")
    m.bone("gun", GUN, turret)
    t = TAU * np.arange(24) / 24
    O = np.column_stack([np.cos(t), np.sin(t), 0 * t])
    ring = strap(RING + O * 0.335, O, 0.050, 0.030, steel(IRON_MID, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 1]) > 0.016).astype(np.float32))), closed=True, lo=18, hi=140)
    m.bone("ring", RING, turret)
    x, y, z = GUN
    tube = lathe([(-0.12, 0.0), (-0.12, 0.050), (-0.10, 0.060), (0.05, 0.060), (0.06, 0.046), (0.30, 0.046), (0.31, 0.062), (0.35, 0.066), (0.36, 0.0)], 12, 64, lambda c: lay(steel(IRON_MID)(c), gold()(c), (((c.q[:, 0] > 0.30)) | (np.abs(c.q[:, 0] + 0.02) < 0.03)).astype(np.float32)), 0.006)
    mouth = lambda c: lay(steel("#9a6a2a")(c), light("#fff0b0", "#ff6a10")(c), ((np.abs(c.q[:, 1]) < 0.045) & (c.q[:, 0] > 0.38) & (np.abs(c.q[:, 2] - 0.0) < 0.026) & (c.q[:, 0] < 0.60)).astype(np.float32))
    top = block([(0.33, 0.070, 0.0), (0.33, 0.055, 0.085), (0.45, 0.085, 0.010), (0.44, 0.070, 0.100), (0.62, 0.060, 0.020), (0.60, 0.045, 0.072), (0.68, 0.030, 0.022), (0.67, 0.022, 0.050), (0.47, 0.0, 0.115)], 0.012, steel("#9a6a2a"), both=True)
    jaw = block([(0.35, 0.060, -0.010), (0.35, 0.050, -0.070), (0.48, 0.070, -0.020), (0.48, 0.050, -0.072), (0.64, 0.040, -0.036), (0.63, 0.030, -0.066)], 0.010, steel("#80561f"), both=True).rot("y", 13, (0.36, 0, -0.03))
    throat = block([(0.36, 0.045, 0.0), (0.36, 0.045, -0.03), (0.60, 0.040, 0.016), (0.58, 0.036, -0.055), (0.40, 0.045, 0.02)], 0.0, light("#ffd070", "#f0480c", by=lambda c: smooth((c.q[:, 0] - 0.44) / 0.18)), both=True, cut=0)
    eye = both(ball(0.024, 7, 24, light("#ffb040", "#e8420c", by=lambda c: np.full(c.n, 0.35))).move(0.475, 0.074, 0.072))
    horn = both(limb([(0.42, 0.060, 0.090), (0.34, 0.085, 0.135), (0.24, 0.085, 0.150)], [0.026, 0.018, 0.003], (6, 4), (30, 40), gold("#e0b050")))
    grip = lathe([(-0.13, 0.0), (-0.13, 0.024), (-0.02, 0.022), (-0.02, 0.0)], 7, 28, leather("#3a2418"), 0.004, "z")
    fork = block([(-0.03, -0.030, -0.085), (0.05, -0.030, -0.085), (-0.03, 0.030, -0.085), (0.05, 0.030, -0.085), (-0.02, -0.026, -0.030), (0.04, -0.026, -0.030), (-0.02, 0.026, -0.030), (0.04, 0.026, -0.030)], 0.006, steel(IRON_MID))
    m.bone("jaw", GUN + (0.36, 0, -0.03), "gun")
    m.bone("tip", GUN + (0.72, 0, 0.0), "gun")
    out = [ring.on("ring").set(name="ring", alone=True, ghost=True)]
    for p, n in [(tube, "tube"), (top.set(dens=1.3), "snout"), (throat, "throat"), *[(e, "eye") for e in eye], *[(h, "horn") for h in horn], (grip, "grip"), (fork, "fork")]:
        out.append(p.move(x, y, z).on("gun").set(name=n, alone=True, ghost=True))
    out.append(jaw.move(x, y, z).on("jaw").set(name="lower jaw", alone=True, ghost=True))
    return out


def machine(name, textures=True):
    m = Model(name, "humans")
    m.zoom = 1.13 if name == "flamer" else 1.13
    man = man_of(m, J, 0.98)
    body = figure(J, (0.150, 0.190, 0.14), (0.150, 0.165, 0.13), 1.12, 1.10)
    m.add(clothes(body), helm(), both(*boots(J, 1.16, IRON_PALE)))
    for side in "LR":
        m.add(glove(J, side, 1.38, "#6b3f24", IRON_PALE), vambrace(J, side, "#6a4a35", 1.15))
    m.add(scarf(body, J, 0.080, 0.030, 0.030, 460, cloth(team=1.0)))
    m.add(struts(m), prow(m), chassis(m), tank(m), salamander(m, "turret" if name == "buggy" else "mount"))
    buggy_moves.clips(m, man, name)
    m.build(textures)
    return m


def buggy(textures=True):
    return machine("buggy", textures)
