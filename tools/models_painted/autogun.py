"""The Auto-gun: a crate that has fallen open. Its four sides are its feet; out of the middle stands a little organ-gun that turns its own
crank. What they are proud of: that it does; what is mended: one side of the crate."""
import math

from humans_men import *
from model import Model
import autogun_moves

H = 0.215                     # half a side of the crate
UP = V(0, 0, 0.62)            # the middle of the gun


def flaps(m):
    out = []
    for i in range(4):
        a = 45 + 90 * i
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        m.bone(f"flap{i}", d * H + V(0, 0, 0.055), "base")

        def skin(c):
            d = leather("#7a5334")(c)
            d["col"] = d["col"] * np.where(np.abs((c.q[:, 0] / 0.095) % 1 - 0.5) > 0.43, 0.55, 1.0)[:, None]          # boards
            d = lay(d, steel(IRON_MID)(c), ((c.rim < 0.040) | (np.abs(c.q[:, 1] - 0.30) < 0.020)).astype(np.float32))
            d = lay(d, gold()(c), (c.rim < 0.014).astype(np.float32))
            return emblem(d, c, (0, 0.10), 0.17, 1)
        p = plate([(-0.195, 0.0), (-0.215, 0.10), (-0.175, 0.36), (-0.10, 0.43), (0.10, 0.43), (0.175, 0.36), (0.215, 0.10), (0.195, 0.0)], 0.034, corner=0.014, rim=0.009, lo=0.10, hi=0.011, skin=skin, dz=lambda x, y: -0.16 * np.maximum(y - 0.02, 0) ** 1.6)
        p.face((0, 0, 1), tuple(d), d * H + V(0, 0, 0.085))
        out.append(p.on(f"flap{i}").set(name=f"flap{i}", ghost=True))
        claw = lathe([(-0.03, 0.0), (-0.03, 0.036), (0.02, 0.032), (0.11, 0.0)], 6, 24, gold(), 0.004).aim(d * 0.8 + V(0, 0, -0.6)).move(*(d * (H + 0.40) + V(0, 0, 0.055)))
        hinge = lathe([(-0.15, 0.0), (-0.15, 0.030), (0.15, 0.030), (0.15, 0.0)], 7, 28, gold(), 0.006).aim((-d[1], d[0], 0)).move(*(d * H + V(0, 0, 0.065)))
        out += [claw.on(f"flap{i}").set(name="claw", ghost=True), hinge.on("base").set(name="hinge")]
        if i == 1:
            out.append(bolted([(-0.085, -0.065), (0.08, -0.075), (0.09, 0.055), (-0.075, 0.07)], d * (H + 0.215) + V(0, 0, 0.094), (0, 0, 1), tuple(d), turn=13, col="#8a5a38", thick=0.014).on(f"flap{i}").set(ghost=True))
    return out


def base(m):
    m.bone("base", (0, 0, 0.05), "root")
    m.bone("post", (0, 0, 0.14), "base")
    foot = lathe([(-0.05, 0.0), (-0.05, 0.25), (0.03, 0.265), (0.06, 0.24), (0.09, 0.15), (0.13, 0.12), (0.13, 0.0)], 16, 72, lambda c: lay(steel(IRON_MID)(c), gold()(c), ((c.q[:, 2] > 0.235) | (np.abs(c.q[:, 2] - 0.135) < 0.014)).astype(np.float32)), 0.007, "z").move(0, 0, 0.05)
    post = lathe([(0.0, 0.0), (0.0, 0.068), (0.24, 0.060), (0.26, 0.095), (0.30, 0.100), (0.32, 0.0)], 10, 48, lambda c: lay(steel(IRON)(c), gold()(c), ((c.q[:, 0] > 0.245) | (np.abs((c.q[:, 0] / 0.07) % 1 - 0.5) < 0.12)).astype(np.float32)), 0.006, "z").move(0, 0, 0.14)
    return [foot.on("base").set(name="foot"), post.on("post").set(name="post", ghost=True)]


def canopy(c):
    """Waxed leather with one broad stripe, which is all it wears of its owner."""
    x = np.abs(c.q[:, 0])
    d = lay(leather("#5a3f28")(c), cloth(team=1.0)(c), (x < 0.140).astype(np.float32))
    return lay(d, gold()(c), (np.abs(x - 0.146) < 0.009).astype(np.float32))


def gun(m):
    m.bone("turret", (0, 0, 0.44), "post")
    m.bone("house", UP, "turret")
    m.bone("barrels", UP + (0.16, 0, 0), "house")
    m.bone("crank", UP + (-0.10, 0.155, 0), "house")
    m.bone("hood", UP + (-0.20, 0, 0.14), "house")
    m.bone("tip", UP + (0.60, 0, 0.0), "house")
    x, y, z = UP
    box_ = block([(-0.24, -0.11, z - 0.09), (-0.24, 0.11, z - 0.09), (0.16, -0.14, z - 0.12), (0.16, 0.14, z - 0.12), (-0.24, -0.11, z + 0.09), (-0.24, 0.11, z + 0.09), (0.16, -0.14, z + 0.12), (0.16, 0.14, z + 0.12), (-0.28, 0, z)], 0.018, lambda c: lay(steel(IRON_MID)(c), gold()(c), ((c.P[:, 0] > 0.125) | (np.abs(c.P[:, 0] + 0.16) < 0.016)).astype(np.float32)))
    bars = []
    disk = lambda at, r, w: lathe([(at - w, 0.0), (at - w, r), (at + w, r), (at + w, 0.0)], 14, 60, lambda c: lay(gold()(c), steel(IRON)(c), (c.q[:, 2] < r * 0.30).astype(np.float32)), 0.006).move(*UP)
    for i in range(5):
        a = TAU * i / 5
        bars.append(lathe([(0.15, 0.0), (0.15, 0.030), (0.52, 0.027), (0.53, 0.034), (0.57, 0.034), (0.57, 0.020), (0.53, 0.018), (0.53, 0.0)], 7, 28, lambda c: lay(steel("#a9a6ae")(c), plain(c, "#1b1a20", 0.8), ((c.q[:, 2] < 0.022) & (c.q[:, 0] > 0.5)).astype(np.float32)), 0.003).move(x, y + 0.064 * math.cos(a), z + 0.064 * math.sin(a)))
    bars += [disk(0.27, 0.108, 0.020), disk(0.46, 0.104, 0.018)]
    # a hopper of brass on top, with what it eats
    hop = lathe([(0.0, 0.0), (0.0, 0.050), (0.05, 0.055), (0.16, 0.115), (0.19, 0.125), (0.19, 0.105), (0.15, 0.085), (0.15, 0.0)], 10, 48, lambda c: lay(steel("#8c5a30")(c), gold()(c), (c.q[:, 0] > 0.155).astype(np.float32)), 0.005, "z").move(0.02, 0, z + 0.11)
    balls = [lathe([(-0.034, 0.0), (-0.022, 0.026), (0, 0.034), (0.022, 0.026), (0.034, 0.0)], 6, 20, steel("#55535f"), 0.01, "z").move(0.02 + 0.042 * math.cos(a), 0.042 * math.sin(a), z + 0.272 + 0.012 * k) for k, a in enumerate((0.3, 2.4, 4.5))]
    # one eye over the barrels, a lid of steel over it in the owner's colour
    eye = lathe([(-0.10, 0.0), (-0.10, 0.045), (0.02, 0.055), (0.035, 0.055), (0.035, 0.042), (0.030, 0.0)], 10, 44, lambda c: lay(gold()(c), light(*BLUE, by=lambda c: smooth(1.3 - c.q[:, 2] / 0.038))(c), ((c.q[:, 2] < 0.043) & (c.q[:, 0] > 0)).astype(np.float32)), 0.004).move(0.20, 0, z + 0.160)
    roof = sheet(lambda u, v: np.stack([-0.30 + 0.53 * v, (0.5 - u) * (0.34 + 0.06 * v), z + 0.165 + 0.0 * v - 0.50 * (u - 0.5) ** 2 + 0.045 * np.sin(v * np.pi)], -1), (5, 4), (40, 40), 0.024, canopy)
    crank = [lathe([(-0.02, 0.0), (-0.02, 0.040), (0.045, 0.036), (0.045, 0.0)], 8, 32, gold(), 0.005, "y").move(-0.10, 0.145, z), limb([(-0.10, 0.185, z), (-0.10, 0.19, z + 0.055), (-0.10, 0.19, z + 0.115)], [(0.016, 0.014)] * 3, (5, 3), (18, 24), steel(IRON_PALE)), lathe([(0.0, 0.0), (0.0, 0.024), (0.07, 0.027), (0.09, 0.0)], 7, 28, leather("#7a4a2c"), 0.006, "y").move(-0.10, 0.19, z + 0.115)]
    # the fork it nods in
    cheek = both(plate([(-0.085, -0.17), (-0.065, 0.05), (0.0, 0.08), (0.065, 0.05), (0.085, -0.17)], 0.030, corner=0.014, rim=0.007, lo=0.08, hi=0.011, skin=steel(IRON, trim=0.014)).face((0, 1, 0), (0, 0, 1), (0.02, 0.172, z)))
    shelf = block([(a, b, c_) for a in (-0.09, 0.12) for b in (-0.17, 0.17) for c_ in (0.435, 0.475)], 0.012, steel(IRON_MID))
    out = [box_.on("house").set(name="box"), hop.on("house").set(name="hopper"), eye.on("house").set(name="eye", dens=1.3), roof.on("hood").set(name="roof", ghost=True), shelf.on("turret").set(name="shelf")]
    out += [b.on("house").set(name="ball", dens=0.7) for b in balls] + [p.on("turret").set(name="cheek") for p in cheek]
    return out + [b.on("barrels").set(name="barrel", ghost=True) for b in bars] + [c.on("crank").set(name="crank", ghost=True) for c in crank]


def autogun(textures=True):
    m = Model("autogun", "humans")
    m.zoom = 1.0
    m.add(base(m), flaps(m), gun(m))
    autogun_moves.clips(m, [45 + 90 * i for i in range(4)])
    m.build(textures)
    return m
