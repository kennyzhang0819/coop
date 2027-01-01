"""The Puffer: a wolf's pup that never stopped filling. His ribs, which ought to hold him, have been pushed apart like the hoops of a
cask, and between them shines what he is full of. He rolls, for his legs reach the ground no longer but when he stands still."""
import math

import puffer_moves
from beasts_brush import Locks, flames, glare, locked, strands, tile
from brush import *
from model import Model

MID, R = np.array((-0.04, 0.0, 0.400)), np.array((0.345, 0.330, 0.325))
RIBS = (0.155, 0.045, -0.070, -0.185)      # where along him each pair leaves the spine
EYE, LOOK = np.array((0.438, 0.082, 0.395)), np.array((0.72, 0.52, 0.46))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.006)
    f = (-1, 0, -0.3)
    c.ball(MID, R, k=0.02, bone="sac", flow=f, tag="sac")
    c.tube([(0.20, 0, 0.350), (0.30, 0, 0.345)], [(0.15, 0.14), (0.125, 0.115)], k=0.05, bone="head", flow=f, tag="head")
    h = dict(bone="head", tag="head")
    c.ball((0.335, 0, 0.365), (0.115, 0.122, 0.105), k=0.03, flow=(-1, 0, 0.1), **h)
    c.ball((0.355, 0.078, 0.315), (0.080, 0.050, 0.055), k=0.02, flow=(-1, 0.4, -0.3), sides=True, **h)
    c.tube([(0.40, 0, 0.345), (0.49, 0, 0.320), (0.545, 0, 0.310)], [(0.070, 0.056), (0.050, 0.044), (0.036, 0.034)], k=0.025, flow=(-1, 0, 0), up=(0, 1, 0), **h)
    c.ball((0.562, 0, 0.325), (0.018, 0.026, 0.018), k=0.005, **h)
    c.tube([(0.330, 0.085, 0.462), (0.400, 0.080, 0.455), (0.458, 0.036, 0.405)], [0.018, 0.022, 0.011], k=0.012, flow=(-1, 0.4, 0.4), sides=True, **h)
    c.ball(EYE + norm(LOOK[None])[0] * 0.010, 0.026, k=0.008, bone="head", cut=True, sides=True)
    c.tube([(0.36, 0, 0.255), (0.56, 0, 0.270)], [(0.070, 0.024), (0.036, 0.016)], k=0.008, bone="head", cut=True)
    e = dict(bone="ear.L", up=(0.9, 0.4, 0.2), sides=True)
    c.tube([(0.290, 0.080, 0.440), (0.265, 0.150, 0.510), (0.225, 0.225, 0.545)], [(0.042, 0.019), (0.044, 0.014), (0.005, 0.004)], k=0.014, flow=(-0.3, 0.8, 0.6), tag="limbear", **e)
    c.tube([(0.314, 0.100, 0.455), (0.290, 0.158, 0.508), (0.250, 0.212, 0.535)], [(0.027, 0.011), (0.028, 0.009), (0.004, 0.003)], k=0.005, cut=True, **e)
    for b, x, y, dx in (("legF.L", 0.140, 0.205, 0.03), ("legB.L", -0.215, 0.205, 0.02)):
        t = dict(bone=b, sides=True, tag="limb" + b[3])
        c.tube([(x - 0.02, y - 0.02, 0.20), (x, y + 0.035, 0.12), (x + dx, y + 0.045, 0.050)], [(0.075, 0.080), (0.060, 0.062), (0.058, 0.048)], k=0.03, flow=(0, 0.2, -1), **t)
        for dy in (-0.036, 0, 0.036):
            c.tube([(x + dx, y + 0.045 + dy * 0.7, 0.045), (x + dx + 0.062 - abs(dy) * 0.5, y + 0.045 + dy * 1.15, 0.032)], [(0.022, 0.028), (0.020, 0.022)], k=0.008, flow=(1, 0, 0), n=3, **t)
    return c.fire()


def jaw():
    from beasts_kit import Clay
    c = Clay(0.005)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, -0.2))
    c.tube([(0.33, 0, 0.262), (0.44, 0, 0.240), (0.535, 0, 0.250)], [(0.078, 0.034), (0.054, 0.026), (0.026, 0.017)], k=0.02, **h)
    c.tube([(0.38, 0, 0.272), (0.47, 0, 0.258), (0.535, 0, 0.264)], [(0.050, 0.016), (0.036, 0.013), (0.016, 0.009)], k=0.006, cut=True, bone="jaw")
    return c.fire()


def rib_at(x0, a):
    """Where a rib runs on the skin, a in degrees down from the spine."""
    t = np.radians(a)
    x = x0 - 0.055 * np.sin(t) - 0.02
    r = np.sqrt(np.clip(1 - ((x - MID[0]) / R[0]) ** 2, 0.02, 1))
    return np.stack([x, R[1] * r * np.sin(t), MID[2] + R[2] * r * np.cos(t)], -1)


LINES = [np.array([rib_at(x, a) for a in np.linspace(0, 125, 26)]) for x in RIBS]
BLOBS = ((-0.02, 0.17, 0.66, 0.050), (-0.13, 0.20, 0.62, 0.040), (0.11, 0.17, 0.62, 0.042), (-0.245, 0.14, 0.58, 0.046), (-0.01, 0.29, 0.50, 0.036), (-0.13, 0.28, 0.48, 0.045), (0.10, 0.27, 0.47, 0.034))


def bag(P):
    """What shows between the ribs: colours and how much they shine."""
    q = fold(P)
    d = np.min([cKDTree(l).query(q)[0] for l in LINES], 0)
    spine = np.hypot(q[:, 1], 0) + 9 * (q[:, 2] < 0.5)
    e = np.minimum(d - 0.020, spine - 0.030)
    n = len(P)
    low = step(0.30, 0.36, q[:, 2] + 0.015 * np.sin(q[:, 0] * 40))
    back = step(-0.345, -0.30, q[:, 0]) * step(0.215, 0.185, q[:, 0])
    k = low * back
    a = mix(tile("#7f9020", n), tile("#bccb36", n), step(0.000, 0.006, e))
    a = mix(a, tile("#e6ea62", n), step(0.010, 0.017, e))
    for x, y, z, r in BLOBS:      # bubbles that stand in it
        b = np.linalg.norm(q - np.array((x, y, z)), axis=1)
        a = mix(a, tile("#7c8a1c", n), step(r, r * 0.9, b) * step(r * 0.74, r * 0.84, b) * step(0.004, 0.014, e))
        a = mix(a, tile("#fbf8c4", n), step(r * 0.34, r * 0.24, np.linalg.norm(q - np.array((x + r * 0.2, y * 0.97, z + r * 0.3)), axis=1)) * step(0.004, 0.014, e))
    return a, k, k * step(0.000, 0.022, e) * 0.9


def coat(P):
    q = fold(P)
    x, y, z = q.T
    n = len(P)
    t = lambda c: tile(c, n)
    a = mix(t("#3d363a"), t("#6a5f5c"), step(0.34, 0.22, z + 0.012 * np.sin(x * 40)))
    a = mix(a, t("#a3917f"), step(0.20, 0.12, z) * step(0.10, 0.0, y))
    a = mix(a, t("#2b272b"), step(0.10, 0.06, z))
    head = step(0.22, 0.26, x) * step(0.16, 0.20, z)
    f = mix(t("#857b72"), t("#b5a794"), step(0.345, 0.315, z))
    stripe = np.maximum(step(0.014, 0.006, y) * step(0.50, 0.44, x), step(0.030, 0.040, y) * step(0.432, 0.445, z) * step(0.43, 0.40, x))
    f = mix(f, t("#221d22"), np.maximum(stripe * step(0.36, 0.38, z), step(0.455, 0.475, z) * step(0.07, 0.09, y) * 0.9))
    a = mix(a, f, head)
    a = mix(a, t("#0a080a"), step(0.548, 0.554, x) * step(0.306, 0.312, z))
    return mix(a, t("#17131a"), step(0.046, 0.032, np.linalg.norm(q - EYE, axis=1)))


def puffer(textures=True):
    from beasts_kit import horn
    from shapes import ball, both
    m = Model("puffer", "beasts")
    b = m.bone
    b("body", tuple(MID))
    b("sac", tuple(MID), "body")
    b("head", (0.22, 0, 0.345), "body")
    b("jaw", (0.345, 0, 0.275), "head")
    b("ear.L", (0.285, 0.090, 0.450), "head")
    b("tip", (0.52, 0, 0.30), "head")
    b("ruff", (0.215, 0, 0.395), "body")
    b("tail", (-0.345, 0, 0.45), "body")
    b("legF.L", (0.12, 0.175, 0.21), "body")
    b("legB.L", (-0.235, 0.175, 0.21), "body")
    for i, x in enumerate(RIBS):
        b(f"rib{i}.L", tuple(rib_at(x, 4)), "body")
    c = body()
    headed = lambda P: step(0.20, 0.25, P[:, 0]) * step(0.17, 0.20, P[:, 2])
    locks = Locks(c, 380, lambda P: 0.115 - 0.035 * headed(P), lambda P: 0.050 - 0.016 * headed(P), None, 3)

    def skin(t):
        a, k, shine = bag(t.P)
        d = paint.plain(t, mix(coat(t.P), a, k), 0.8, 0.0, 0.0, edgy=0.5)
        q = fold(t.P)
        d["col"] = mix(d["col"], tile("#7a3a38", t.n), step(0.272, 0.262, q[:, 2]) * step(0.38, 0.40, q[:, 0]))
        d["emit"] = shine.astype(np.float32)
        return d
    furry = lambda P, N: (1 - bag(P)[1]) * (1 - step(0.43, 0.48, P[:, 0])) * (1 - step(0.05, 0.035, np.linalg.norm(fold(P) - EYE, axis=1))) * step(0.06, 0.10, P[:, 2])
    m.add(both(c.part(1500, [locked(skin, locks, furry, root=0.72, tip=1.24)], off=0.003, regions=c.cuts, keep=lambda P: 0.35 + 0.5 * headed(P), big=lambda P: 1 + 0.5 * headed(P))))
    j = jaw()
    m.add(both(j.part(220, [lambda t: paint.plain(t, mix(tile("#a3917f", t.n), tile("#7a3a38", t.n), step(0.256, 0.264, t.P[:, 2] + 0.05 * (0.45 - t.P[:, 0])) * step(0.06, 0.045, np.abs(t.P[:, 1]))), 0.9, 0.0, 0.0, edgy=0.5)], off=0.002, regions=j.cuts)))
    m.add(both(ball(0.0265, 7, 28, glare(EYE, LOOK, 0.0265, core="#fdfcc0", rim="#c8d81e", up=(0.35, -0.2, 1), high=0.92, wide=1.0, slit=0.14)).move(*EYE).on("head").set(name="eye", dens=4.0, ghost=True)))
    bony = lambda long: (lambda t: paint.plain(t, mix(mix(tile("#3a2f2e", t.n), tile("#4b3f3b", t.n), step(0.04, 0.12, t.q[:, 0] / long)), tile("#d2c5ab", t.n), step(0.66, 0.76, t.q[:, 0] / long)), 0.8, 0.0, 0.0, edgy=0.8))
    for i, x in enumerate(RIBS):
        p = [rib_at(x, a) for a in (4, 34, 64, 92)]
        out = [(q - MID) / np.linalg.norm(q - MID) for q in p]
        path = [p[0] - out[0] * 0.012, p[1] + out[1] * 0.018, p[2] + out[2] * 0.022, p[3] + out[3] * (0.085 - 0.006 * i) + np.array((-0.02, 0, 0.035))]
        m.add(both(horn(path, 0.031 - 0.002 * i, bony(0.62), (6, 8), (26, 60), rings=0.002, flat=0.72, blunt=3.0).on(f"rib{i}.L").set(dens=1.1)))
    # the spine: knuckles, each with a short thorn
    for i in range(6):
        x = 0.185 - 0.092 * i
        at = rib_at(x + 0.02, 0)
        o = (at - MID) / np.linalg.norm(at - MID)
        m.add(horn([at - o * 0.02, at + o * 0.030 + (-0.006, 0, 0), at + o * 0.062 + (-0.030, 0, 0)], 0.036, bony(0.085), (7, 4), (22, 24), blunt=2.2).on("sac").set(name="knuckle"))
    tooth = lambda t: paint.plain(t, tile("#e6dcc4", t.n), 0.7, 0.0, 0.0, edgy=0.5)
    m.add(both(horn([(0.505, 0.030, 0.262), (0.520, 0.042, 0.300), (0.512, 0.044, 0.345)], 0.013, tooth, (5, 4), (14, 16)).on("jaw"), horn([(0.455, 0.046, 0.258), (0.462, 0.056, 0.285), (0.458, 0.058, 0.310)], 0.009, tooth, (4, 3), (12, 12)).on("jaw")))
    claw = lambda t: paint.plain(t, tile("#a5957c", t.n), 0.8, 0.0, 0.0, edgy=0.5)
    for bn, x, y in (("legF.L", 0.170, 0.250), ("legB.L", -0.195, 0.250)):
        for dy in (-0.041, 0, 0.041):
            a = np.array((x + 0.062 - abs(dy) * 0.5, y + dy, 0.034))
            m.add(both(horn([a, a + (0.026, 0, 0.003), a + (0.046, 0, -0.024)], 0.0135, claw, (4, 3), (12, 12)).on(bn)))
    ruff = []
    for k in range(6):      # a collar too wide for him, and a tuft behind
        a = k * 0.50
        ruff.append(((0.215, 0.150 * math.sin(a), 0.395 + 0.155 * math.cos(a)), (-0.62, 0.95 * math.sin(a), 0.95 * math.cos(a)), 0.27, 0.135, (0.9, 0.5 * math.sin(a), 0.5 * math.cos(a)), "ruff"))
    tail = [((-0.345, 0, 0.47), (-1, 0, 0.75), 0.27, 0.13, (0.4, 0, 1), "tail"), ((-0.345, 0.03, 0.44), (-1, 0.45, 0.25), 0.25, 0.12, (0.2, 1, 0.5), "tail"), ((-0.345, 0, 0.42), (-1, 0, -0.15), 0.22, 0.11, (-0.3, 0, -1), "tail")]
    m.add(flames(ruff, strands("#a0a0a0", team=1.0, tip=1.75, root=0.40), "ruff", hook=0.10, lo=(4, 5), side=0.55), flames(tail, strands("#a0a0a0", team=1.0, tip=1.75, root=0.40), "tail", hook=0.14, lo=(4, 5), side=0.0))
    puffer_moves.clips(m)
    swell(m, {"head": 1.14, "jaw": (1.14, "head"), "ear.L": (1.2, "head"), "ear.R": (1.2, "head"), "tip": (1.14, "head"), "ruff": 1.14})
    m.build(textures)
    return m
