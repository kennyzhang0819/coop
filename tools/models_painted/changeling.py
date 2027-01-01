"""The Impostor: a fox on his hind legs in a cloak sewn from many, a smiling face of wood held before his own. Everybody would believe him, if
it were not for the tail."""
import math

import changeling_moves
from beasts_brush import Locks, flames, glare, locked, strands, tile
from beasts_flies import both, sheet, spline
from brush import *
from scipy.spatial import cKDTree
from model import Model

EYE, LOOK = np.array((0.205, 0.066, 0.835)), np.array((0.70, 0.55, 0.45))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.0058)
    f = (-0.1, 0, -1)
    c.tube([(-0.02, 0, 0.30), (-0.01, 0, 0.42), (0.01, 0, 0.56), (0.02, 0, 0.66)], [(0.105, 0.095), (0.115, 0.105), (0.100, 0.090), (0.060, 0.060)], k=0.04, bone="chest", flow=f, up=(1, 0, 0), tag="trunk")
    h = dict(bone="head", tag="head", flow=(-1, 0, 0))
    c.ball((0.085, 0, 0.800), (0.125, 0.118, 0.105), k=0.03, **h)
    c.ball((0.120, 0.075, 0.765), (0.085, 0.048, 0.055), k=0.02, sides=True, **h)
    c.tube([(0.16, 0, 0.785), (0.27, 0, 0.752), (0.365, 0, 0.735)], [(0.066, 0.052), (0.040, 0.036), (0.022, 0.022)], k=0.025, up=(0, 1, 0), **h)
    c.ball((0.380, 0, 0.744), (0.018, 0.021, 0.017), k=0.006, **h)
    c.ball(EYE + norm(LOOK[None])[0] * 0.008, 0.021, k=0.007, bone="head", cut=True, sides=True)
    e = dict(bone="ear.L", up=(0.9, 0.4, 0.1), sides=True)
    c.tube([(0.055, 0.070, 0.875), (0.030, 0.110, 0.975), (-0.005, 0.135, 1.070)], [(0.048, 0.020), (0.046, 0.015), (0.005, 0.004)], k=0.016, flow=(0, 0.2, 1), tag="ear", **e)
    c.tube([(0.075, 0.082, 0.895), (0.048, 0.116, 0.975), (0.012, 0.136, 1.045)], [(0.030, 0.012), (0.029, 0.010), (0.003, 0.003)], k=0.004, cut=True, **e)
    c.tube([(0.02, 0.085, 0.600), (0.055, 0.145, 0.510)], [(0.044, 0.044), (0.036, 0.036)], k=0.025, bone="arm.L", flow=(0, 0, -1), sides=True, tag="arm")
    c.tube([(0.055, 0.145, 0.515), (0.165, 0.110, 0.520), (0.205, 0.098, 0.528)], [0.034, 0.028, 0.032], k=0.014, bone="fore.L", flow=(1, 0, 0), sides=True, tag="arm")
    c.tube([(-0.02, 0.075, 0.335), (0.055, 0.092, 0.215)], [(0.070, 0.075), (0.045, 0.048)], k=0.03, bone="leg.L", flow=(0, 0, -1), sides=True, tag="leg")
    c.tube([(0.055, 0.092, 0.220), (-0.045, 0.098, 0.115)], [(0.043, 0.044), (0.026, 0.028)], k=0.014, bone="shin.L", flow=(0, 0, -1), sides=True, tag="leg")
    c.tube([(-0.045, 0.098, 0.118), (-0.005, 0.100, 0.045), (0.070, 0.104, 0.028)], [(0.026, 0.027), (0.030, 0.026), (0.036, 0.022)], k=0.012, bone="paw.L", flow=(1, 0, -0.3), sides=True, tag="leg")
    c.tube([(-0.08, 0, 0.330), (-0.20, 0, 0.255), (-0.34, 0, 0.245)], [(0.050, 0.050), (0.085, 0.080), (0.112, 0.105)], k=0.04, bone="tail", flow=(-1, 0, 0), tag="tail")
    c.tube([(-0.33, 0, 0.245), (-0.47, 0, 0.305), (-0.56, 0, 0.440), (-0.575, 0, 0.565)], [(0.112, 0.105), (0.122, 0.112), (0.090, 0.085), (0.010, 0.010)], k=0.03, bone="tail2", flow=(-0.5, 0, 1), tag="tail")
    return c.fire()


def cloak(u, v):
    """From one side of his breast round the back to the other, v from the collar to the hem."""
    a = (u - 0.5) * 2 * 2.45
    r = 0.108 + 0.200 * v ** 1.05
    wave_ = 0.030 * v ** 1.6 * np.sin(a * 4.2 + 0.6)
    r = r + wave_
    back = -np.cos(a)
    x = 0.005 - r * 1.02 * np.cos(a) - 0.055 * v
    z = 0.735 - 0.605 * v + 0.030 * v * np.abs(np.sin(a * 2.1)) + 0.10 * v ** 3 * np.exp(-(a / 0.42) ** 2)      # the tail lifts it
    return np.stack([x, r * np.sin(a), z], -1)


def hood(u, v):
    a = (u - 0.5) * 2 * 1.75
    # v from the brow over the crown to the nape
    b = -0.55 + 2.95 * v
    r = 0.150 + 0.012 * np.sin(v * 9)
    x = 0.060 - r * np.sin(b) * np.cos(a * 0.72) * 1.0
    z = 0.800 + r * np.cos(b) * np.cos(a * 0.72)
    y = r * 1.02 * np.sin(a * 0.72) * (1 - 0.12 * v)
    return np.stack([x, y, z - 0.02 * v], -1)


def changeling(textures=True):
    from beasts_kit import horn, lock
    from shapes import ball, limb
    m = Model("changeling", "beasts")
    b = m.bone
    b("hips", (-0.02, 0, 0.34))
    b("chest", (0.0, 0, 0.46), "hips")
    b("head", (0.04, 0, 0.700), "chest")
    b("ear.L", (0.045, 0.085, 0.89), "head")
    b("cloak", (-0.06, 0, 0.660), "chest")
    b("hem", (-0.17, 0, 0.420), "cloak")
    b("side.L", (0.0, 0.170, 0.430), "cloak")
    b("arm.L", (0.02, 0.085, 0.605), "chest")
    b("fore.L", (0.055, 0.145, 0.512), "arm.L")
    b("hand.L", (0.205, 0.098, 0.528), "fore.L")
    b("mask", (0.365, 0, 0.560), "chest")
    b("tip", (0.37, 0, 0.74), "head")
    b("leg.L", (-0.01, 0.078, 0.330), "hips")
    b("shin.L", (0.055, 0.092, 0.218), "leg.L")
    b("paw.L", (-0.045, 0.098, 0.118), "shin.L")
    b("tail", (-0.09, 0, 0.325), "hips")
    b("tail2", (-0.335, 0, 0.245), "tail")
    c = body()
    tail = lambda P: step(-0.12, -0.17, P[:, 0])
    size = lambda P: 0.055 + 0.075 * tail(P)
    locks = Locks(c, 520, size, lambda P: size(P) * 0.42, lambda P, N: 1 - step(0.24, 0.28, P[:, 0]), 6)

    def fur(t):
        x, y, z = fold(t.P).T
        T = lambda col: tile(col, t.n)
        wob = 0.008 * np.sin(x * 50 + y * 30)
        a = mix(T("#8a3f16"), T("#b05a20"), step(0.30, 0.44, z + wob))
        a = mix(a, T("#c9b795"), step(0.045, 0.060, x - 0.02) * step(0.075, 0.055, y) * step(0.68, 0.64, z) * step(0.28, 0.34, z))      # breast
        H = step(0.695, 0.71, z) * step(-0.1, -0.05, x)
        a = mix(a, T("#cfbd9c"), H * step(0.774, 0.764, z + wob + 0.10 * np.clip(y - 0.05, 0, 1) * 4 - 0.06 * np.clip(0.3 - x, 0, 1)) * step(0.06, 0.10, x))
        a = mix(a, T("#2b1a16"), step(0.362, 0.368, x) * step(0.70, 0.71, z))
        ear = step(0.90, 0.925, z) * step(0.045, 0.06, y)
        a = mix(a, T("#2f1d18"), ear * step(0.97, 1.0, z))
        a = mix(a, T("#c98a72"), ear * step(0.35, 0.6, t.N[:, 0]) * step(1.03, 1.0, z))
        a = mix(a, T("#2f1d18"), step(0.20, 0.15, z + wob) * step(0.05, 0.07, y))      # dark stockings and gloves
        a = mix(a, T("#2f1d18"), step(0.10, 0.13, x) * step(0.05, 0.07, y) * step(0.58, 0.56, z) * step(0.45, 0.47, z))
        a = mix(a, T("#e0d3b6"), step(0.425, 0.445, z + 0.02 * np.sin(x * 60 + y * 50)) * step(-0.38, -0.42, x))      # and the white tip
        a = mix(a, T("#1a100d"), step(0.033, 0.024, np.linalg.norm(fold(t.P) - EYE, axis=1)))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.4)
    m.add(both(c.part(1500, [locked(fur, locks, lambda P, N: 1 - step(0.24, 0.28, P[:, 0]), root=0.70, tip=1.25)], off=0.002, regions=c.cuts, big=lambda P: 1 + 0.5 * step(0.69, 0.72, P[:, 2]))))
    m.add(both(ball(0.022, 7, 24, glare(EYE, LOOK, 0.022, core="#fff3a0", rim="#e0a012", up=(0.1, -0.35, 1), high=0.95, wide=1.0)).move(*EYE).on("head").set(dens=4.0, ghost=True)))

    PATCHES = ("#343a26", "#7a5c30", "#402a38", "#444a30", "#664a28", "#52384a", "#2c3222")
    rnd = np.random.default_rng(11)
    SPOTS = np.array([((i + 0.5 + rnd.uniform(-0.30, 0.30)) / 8, (j + 0.5 + rnd.uniform(-0.26, 0.26)) / 4) for i in range(8) for j in range(4)])

    def rags(u, v, seed=0):
        """(which rag, how near its seam 0 .. 1) of a cloak sewn from many"""
        q = np.column_stack([u, v]) * (2.0, 1.0)
        d, i = cKDTree(SPOTS * (2.0, 1.0)).query(q, k=2)
        return (i[:, 0] * 5 + i[:, 0] // 4 + seed) % len(PATCHES), np.clip((d[:, 1] - d[:, 0]) / 0.06, 0, 1)

    def sewn(t, u, v, seed=0):
        who, off = rags(u, v, seed)
        a = np.stack([rgb(c) for c in PATCHES])[who]
        weave = np.sin(u * 150 * (1 + who % 2)) * np.sin(v * 90)
        dots = step(0.55, 0.7, np.sin(u * 62) * np.sin(v * 40)) * (who % 3 == 1)
        a = a * (1 + 0.05 * np.sign(weave) + 0.35 * dots)[:, None]
        thread = step(0.55, 0.45, np.abs(off - 0.55) * 4) * step(0.0, 0.3, np.sin((u * 2 + v) * 170))
        a = mix(a, a * 0.6, step(0.25, 0.12, off))
        return mix(a, tile("#c9b58a", t.n), thread * 0.9)

    def cloth(t):
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        under = (t.q[:, 2] < -0.5).astype(np.float32)
        folds = np.sin((u - 0.5) * 2 * 2.45 * 4.2 + 0.6)
        tone = 1.0 + 0.20 * step(0.35, 0.75, folds) * step(0.2, 0.5, v) - 0.22 * step(-0.3, -0.75, folds) * step(0.15, 0.45, v)
        x = sewn(t, u, v) * tone[:, None]
        x = mix(x, tile("#a8946a", t.n), step(0.945, 0.955, v))
        x = mix(x, tile("#33262a", t.n), under)
        return paint.plain(t, x, 0.95, 0.0, 0.0, edgy=0.3)
    k = sheet(cloak, (22, 7), (160, 90), 0.014, cloth)

    def hang(P):
        v = np.clip((0.690 - P[:, 2]) / 0.50, 0, 1)
        low = step(0.20, 0.75, v)
        side = np.clip(np.abs(P[:, 1]) / 0.20, 0, 1) ** 1.5
        return {"cloak": 1 - low, "hem": low * (1 - side), "side.L": low * side * (P[:, 1] >= 0), "side.R": low * side * (P[:, 1] < 0)}
    k.bone = hang
    m.add(k.set(ghost=True, dens=1.1))

    def capped(t):
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        under = (t.q[:, 2] < -0.5).astype(np.float32)
        x = sewn(t, 0.15 + u * 0.5, v * 0.62, 3)
        x = mix(x, tile("#a8946a", t.n), step(0.085, 0.070, v))
        x = mix(x, tile("#33262a", t.n), under)
        return paint.plain(t, x, 0.95, 0.0, 0.0, edgy=0.3)
    m.add(sheet(hood, (12, 8), (90, 80), 0.014, capped).on("head").set(ghost=True, dens=1.1))
    def dyed(t):
        """The one thing on him that his owner gave him."""
        s = t.q[:, 1]
        a = tile((0.46, 0.45, 0.47), t.n) * (1.0 + 0.16 * np.sin(t.q[:, 0] * 120))[:, None]
        d = paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.4)
        d["team"][:] = 1.0
        return d
    turn_ = [(0.018 + 0.128 * math.cos(a), 0.128 * math.sin(a), 0.705 + 0.020 * math.sin(a * 2) - 0.012 * math.cos(a)) for a in np.linspace(math.pi, 3 * math.pi, 15)]
    m.add(limb(turn_, [(0.032, 0.035)] * 15, (7, 15), (26, 110), dyed, up=(0, 0, 1)).on("chest").set(ghost=True))

    def tails(side, long, drop):
        def fn(u, v):
            w = 0.034 + 0.016 * v - 0.016 * np.exp(-(v / 0.14) ** 2)
            notch = 0.045 * np.abs((u - 0.5) * 2) * step(0.8, 1.0, v)
            x = -0.115 - (0.05 + 0.16 * v + notch * 0.3) - 0.02 * np.sin(v * 7)
            y = side * (0.015 + 0.075 * v) + (u - 0.5) * 2 * w
            z = 0.715 - drop * v ** 1.15 - notch * 0.5 + 0.014 * np.sin(v * 9 + side)
            return np.stack([x - 0.25 * long * v, y, z], -1)
        p = sheet(fn, (3, 7), (30, 70), 0.012, dyed)
        p.bone = lambda P: (lambda k: {"cloak": 1 - k, "hem": k})(step(0.62, 0.42, P[:, 2]))
        return p.set(ghost=True)
    m.add(tails(1, 0.25, 0.30), tails(-1, 0.10, 0.20))
    m.add(horn([(0.12, 0.0, 0.655), (0.135, 0.0, 0.625), (0.13, 0.0, 0.595)], 0.030, lambda t: paint.plain(t, tile("#c9a24a", t.n), 0.8, edgy=0.8), (6, 3), (20, 16), blunt=3).on("chest"))      # the pin

    # the other face
    F = np.array((0.395, 0, 0.690))

    def face(u, v):
        y = (0.5 - u) * 2
        zed = (0.5 - v) * 2
        w = 0.128 * np.sqrt(np.clip(1 - np.abs(zed) ** 2.6, 0, 1)) * (1 - 0.16 * np.clip(-zed, 0, 1))
        x = 0.050 * (1 - 0.9 * y ** 2) * (1 - 0.35 * zed ** 2)
        return np.stack([F[0] + x, y * w, F[2] + 0.150 * zed], -1)

    def smile(t):
        y, z = t.P[:, 1] / 0.128, (t.P[:, 2] - F[2]) / 0.150
        s = np.abs(y)
        a = mix(tile("#c2ab80", t.n), tile("#d9c7a0", t.n), step(-0.5, 0.2, z))
        grain = step(0.10, 0.04, np.abs((((y + 0.12 * np.sin(z * 4)) * 4.5) % 1) - 0.5))
        a = a * (1 - 0.14 * grain)[:, None]
        cheek = step(0.20, 0.17, np.hypot(s - 0.55, z + 0.12))
        a = mix(a, tile("#b8543a", t.n), cheek)
        holes = step(0.045, 0.03, np.abs(z - 0.22 - 0.42 * (0.06 - (s - 0.42) ** 2 * 2.2)) - 0.055 * step(0.30, 0.1, np.abs(s - 0.42))) * step(0.27, 0.24, np.abs(s - 0.42))
        mouth = step(0.05, 0.03, np.abs(z + 0.62 - 0.55 * s ** 2)) * step(0.56, 0.52, s)
        brow = step(0.035, 0.02, np.abs(z - 0.60 + 0.5 * (s - 0.42) ** 2)) * step(0.24, 0.21, np.abs(s - 0.42))
        a = mix(a, tile("#241814", t.n), np.maximum(holes, np.maximum(mouth, brow)))
        under = (t.q[:, 2] < -0.5).astype(np.float32)
        a = mix(a, tile("#5a432c", t.n), under)
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.8)
    m.add(sheet(face, (9, 8), (90, 90), 0.018, smile).on("mask").set(dens=2.0, ghost=True))
    m.add(limb([(0.400, 0, 0.560), (0.380, 0, 0.480), (0.375, 0, 0.395)], [0.012, 0.012, 0.014], (5, 3), (16, 20), lambda t: paint.plain(t, tile("#6b4e30", t.n), 0.9, edgy=0.5)).on("mask"))

    m.add(flames([((0.100, 0.118, 0.765), (-0.8, 0.55, -0.15), 0.12, 0.060, (0.2, 1, 0.1), "head"), ((0.115, 0.108, 0.725), (-0.7, 0.45, -0.6), 0.11, 0.055, (0.2, 1, -0.2), "head")], strands("#cfbd9c", tip=1.3, root=0.5), "cheek", hook=0.1, lo=(4, 4), side=0))
    m.add(flames([((-0.555, 0, 0.50), (-0.15, 0, 1), 0.20, 0.115, (-1, 0, 0), "tail2"), ((-0.53, 0.05, 0.47), (-0.2, 0.25, 1), 0.17, 0.085, (-0.5, 1, 0), "tail2"), ((-0.47, 0.085, 0.36), (-0.5, 0.45, 0.8), 0.16, 0.10, (0, 1, 0), "tail2"), ((-0.36, 0.085, 0.27), (-0.9, 0.35, 0.3), 0.17, 0.10, (0, 1, 0), "tail2")],
                 strands(lambda P: mix(tile("#a8541d", len(P)), tile("#e0d3b6", len(P)), step(0.44, 0.47, P[:, 2])), tip=1.3, root=0.55), "brush", hook=0.12, lo=(4, 5), side=0.5))
    changeling_moves.clips(m)
    m.build(textures)
    return m
