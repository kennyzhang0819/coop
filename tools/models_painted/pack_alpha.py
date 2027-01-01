"""The Pack Alpha: the oldest of the wolves, white with it. He wears the crown of a stag he once ate, one side broken in the fight for
it; one eye is gone. Round his neck hangs a torn collar with the teeth of those who wanted his place: that is his owner's."""
import math

import pack_alpha_moves
from beasts_brush import Locks, flames, furrows, glare, locked, strands, tile
from beasts_flies import both, globe, sheet
from brush import *
from model import Model

EYE, LOOK = np.array((0.612, 0.070, 0.716)), np.array((0.74, 0.60, 0.30))
TOES = ((-0.050, 0.050), (-0.018, 0.085), (0.020, 0.085), (0.052, 0.045))

MANE = []
for x, z, l, w, bone in ((0.16, 0.930, 0.32, 0.20, "mane"), (0.07, 0.915, 0.36, 0.21, "mane2"), (-0.07, 0.845, 0.32, 0.19, "mane2"), (-0.20, 0.770, 0.25, 0.15, "mane2")):
    MANE += [((x - 0.02, 0.155, z - 0.125), (-1, 0.42, -0.35), l, w, (0.1, 1, 0.45), bone), ((x, 0.080, z - 0.045), (-1, 0.34, 0.20), l * 1.05, w, (0.3, 0.75, 1), bone), ((x + 0.01, 0, z - 0.02), (-1, 0, 0.48), l * 1.1, w, (0.4, 0, 1), bone)]
RUFF = [((0.47, 0.120, 0.655), (-0.75, 0.55, -0.45), 0.24, 0.13, (0.1, 1, 0.1), "neck"), ((0.45, 0.100, 0.580), (-0.6, 0.35, -0.9), 0.26, 0.14, (0.1, 1, -0.1), "neck"), ((0.44, 0.030, 0.555), (-0.40, 0.14, -1), 0.28, 0.14, (1, 0.5, -0.3), "neck"),
        ((0.30, 0.210, 0.500), (-0.7, 0.14, -0.85), 0.26, 0.15, (0, 1, 0), "chest"), ((0.33, 0.075, 0.420), (-0.5, 0.10, -1), 0.24, 0.14, (1, 0.6, -0.4), "chest")]
CHEEK = [((0.535, 0.110, 0.735), (-1, 0.55, 0.05), 0.17, 0.085, (0.2, 1, 0.2), "head"), ((0.550, 0.112, 0.675), (-1, 0.50, -0.45), 0.19, 0.09, (0.1, 1, 0), "head"), ((0.575, 0.080, 0.610), (-0.9, 0.25, -0.9), 0.16, 0.075, (0, 1, -0.2), "head")]
HAM = [((-0.33, 0.165, 0.510), (-0.9, 0.16, -0.50), 0.22, 0.14, (0, 1, 0.1), "legB.L"), ((-0.29, 0.165, 0.370), (-0.9, 0.08, -0.40), 0.17, 0.11, (0, 1, 0), "legB.L"), ((0.13, 0.245, 0.400), (-0.95, 0.10, -0.35), 0.19, 0.12, (0, 1, 0), "legF.L"),
       ((0.10, 0.06, 0.345), (-0.9, 0.05, -0.50), 0.22, 0.15, (0, 0.4, -1), "chest"), ((-0.10, 0.09, 0.400), (-0.9, 0.05, -0.40), 0.18, 0.12, (0, 1, -0.5), "body")]
TAIL = [((-0.44, 0, 0.545), (-1, 0, 0.05), 0.27, 0.14, (0.1, 0, 1), "tail"), ((-0.54, 0, 0.520), (-1, 0, 0.14), 0.30, 0.17, (0.2, 0, 1), "tail2"), ((-0.52, 0.024, 0.49), (-1, 0.20, -0.1), 0.28, 0.15, (0, 1, 0.2), "tail2"), ((-0.55, 0, 0.465), (-1, 0, -0.24), 0.27, 0.15, (0, 0, -1), "tail3")]


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.0065)
    f = (-1, 0, -0.35)
    c.tube([(0.38, 0, 0.560), (0.20, 0, 0.590), (0.02, 0, 0.575)], [(0.145, 0.170), (0.215, 0.260), (0.165, 0.190)], bone="chest", flow=f, tag="trunk")
    c.ball((0.14, 0, 0.775), (0.190, 0.120, 0.120), k=0.07, bone="chest", flow=f, tag="trunk")      # the hump
    c.tube([(0.06, 0, 0.570), (-0.13, 0, 0.555), (-0.31, 0, 0.530), (-0.43, 0, 0.500)], [(0.145, 0.165), (0.110, 0.120), (0.125, 0.130), (0.060, 0.080)], bone="body", flow=f, tag="trunk")
    c.tube([(0.14, 0, 0.740), (0.30, 0, 0.750), (0.47, 0, 0.705)], [(0.140, 0.120), (0.150, 0.150), (0.115, 0.115)], k=0.07, bone="neck", flow=(-1, 0, -0.5), tag="trunk")
    side = dict(sides=True, tag="trunk")
    c.muscle((0.13, 0.095, 0.820), (0.32, 0.215, 0.500), 0.130, 0.66, k=0.018, bone="legF.L", flow=(-0.6, 0, -1), **side)
    c.muscle((0.39, 0.045, 0.500), (0.28, 0.150, 0.340), 0.090, 0.85, k=0.018, bone="chest", flow=(-0.5, 0, -1), **side)
    c.muscle((-0.23, 0.065, 0.640), (-0.37, 0.160, 0.400), 0.125, 0.68, k=0.018, bone="legB.L", flow=(-0.6, 0, -1), **side)
    fl = dict(sides=True, tag="limbF")
    c.muscle((0.30, 0.205, 0.540), (0.135, 0.230, 0.345), 0.108, 0.84, k=0.018, bone="legF.L", flow=(-0.6, 0, -1), **fl)
    c.tube([(0.150, 0.228, 0.360), (0.190, 0.236, 0.27), (0.215, 0.235, 0.19), (0.230, 0.235, 0.13)], [(0.068, 0.078), (0.076, 0.084), (0.052, 0.056), (0.050, 0.052)], k=0.02, bone="foreF.L", flow=(-0.35, 0, -1), **fl)
    c.tube([(0.230, 0.235, 0.140), (0.265, 0.235, 0.060)], [(0.056, 0.058), (0.076, 0.054)], k=0.018, bone="pawF.L", flow=(0.2, 0, -1), **fl)
    bl = dict(sides=True, tag="limbB")
    c.muscle((-0.34, 0.140, 0.500), (-0.235, 0.185, 0.290), 0.112, 0.76, k=0.018, bone="legB.L", flow=(-0.4, 0, -1), **bl)
    c.tube([(-0.245, 0.180, 0.310), (-0.325, 0.185, 0.255), (-0.425, 0.185, 0.190)], [(0.058, 0.070), (0.052, 0.064), (0.032, 0.038)], k=0.02, bone="shinB.L", flow=(-0.7, 0, -1), **bl)
    c.ball((-0.452, 0.185, 0.200), (0.034, 0.026, 0.027), k=0.018, bone="pawB.L", d=(-1, 0, 0.5), flow=(0.1, 0, -1), **bl)
    c.tube([(-0.430, 0.185, 0.19), (-0.405, 0.185, 0.11), (-0.365, 0.185, 0.055)], [(0.036, 0.042), (0.040, 0.042), (0.060, 0.046)], k=0.018, bone="pawB.L", flow=(0.1, 0, -1), **bl)
    for b, x, y, g in (("pawF.L", 0.270, 0.235, 1.20), ("pawB.L", -0.365, 0.185, 1.0)):
        for dy, dx in TOES:
            dy, dx = dy * g, dx * g
            c.tube([(x, y + dy * 0.5, 0.058), (x + dx * 0.75, y + dy, 0.056), (x + dx, y + dy * 1.1, 0.032)], [(0.026, 0.032), (0.030, 0.038), (0.025, 0.027)], k=0.008, bone=b, flow=(1, 0, -0.6), sides=True, tag="limbF" if b == "pawF.L" else "limbB", n=4)
    c.tube([(-0.40, 0, 0.545), (-0.52, 0, 0.505)], [(0.06, 0.06), (0.040, 0.045)], k=0.04, bone="tail", flow=(-1, 0, 0), tag="trunk")
    h = dict(bone="head", tag="head")
    c.ball((0.520, 0, 0.705), (0.125, 0.108, 0.098), k=0.05, flow=(-1, 0, 0.1), **h)
    c.tube([(0.575, 0, 0.680), (0.675, 0, 0.660), (0.765, 0, 0.645), (0.840, 0, 0.632)], [(0.074, 0.068), (0.054, 0.054), (0.044, 0.044), (0.035, 0.034)], k=0.022, flow=(-1, 0, 0), up=(0, 0, 1), **h)
    c.ball((0.530, 0.086, 0.655), (0.095, 0.046, 0.060), k=0.016, d=(1, -0.35, 0.1), flow=(-1, 0.35, -0.35), sides=True, **h)
    c.tube([(0.505, 0.092, 0.800), (0.585, 0.076, 0.784), (0.665, 0.034, 0.728)], [(0.018, 0.020), (0.021, 0.022), (0.011, 0.012)], k=0.012, flow=(-1, 0.4, 0.5), sides=True, **h)      # brow
    c.tube([(0.615, 0.090, 0.680), (0.545, 0.114, 0.680)], [0.016, 0.019], k=0.012, flow=(-1, 0.4, 0), sides=True, **h)
    c.tube([(0.685, 0.050, 0.622), (0.765, 0.044, 0.630), (0.832, 0.028, 0.612)], [(0.018, 0.024), (0.019, 0.026), (0.014, 0.020)], k=0.010, flow=(-1, 0, 0.2), sides=True, **h)      # lips
    c.ball((0.852, 0, 0.652), (0.021, 0.024, 0.019), k=0.005, **h)
    c.ball((0.868, 0.013, 0.650), 0.007, k=0.005, cut=True, sides=True, **h)
    c.ball(EYE + norm(LOOK[None])[0] * 0.014, 0.027, k=0.008, cut=True, sides=True, **h)
    c.tube([(0.56, 0, 0.585), (0.84, 0, 0.582)], [(0.060, 0.022), (0.034, 0.018)], k=0.01, cut=True, **h)
    c.tube([(0.470, 0.088, 0.775), (0.420, 0.150, 0.815), (0.345, 0.205, 0.835)], [(0.050, 0.022), (0.042, 0.017), (0.005, 0.005)], k=0.016, bone="ear.L", flow=(-0.8, 0.5, 0.2), up=(0.4, 0.3, 1), sides=True, tag="limbear")
    return c.fire()


def jaw():
    from beasts_kit import Clay
    c = Clay(0.005)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, -0.2))
    c.tube([(0.540, 0, 0.590), (0.680, 0, 0.560), (0.810, 0, 0.562)], [(0.076, 0.036), (0.050, 0.028), (0.030, 0.021)], k=0.02, **h)
    c.tube([(0.60, 0, 0.604), (0.70, 0, 0.586), (0.805, 0, 0.583)], [(0.046, 0.018), (0.034, 0.014), (0.018, 0.010)], k=0.006, cut=True, bone="jaw")
    return c.fire()


def pack_alpha(textures=True):
    from beasts_kit import horn
    from shapes import ball, limb
    m = Model("pack_alpha", "beasts")
    b = m.bone
    b("body", (-0.15, 0, 0.560))
    b("chest", (0.06, 0, 0.590), "body")
    b("neck", (0.26, 0, 0.740), "chest")
    b("head", (0.47, 0, 0.710), "neck")
    b("jaw", (0.555, 0, 0.605), "head")
    b("tip", (0.840, 0, 0.600), "head")
    b("ear.L", (0.480, 0.085, 0.775), "head")
    b("crown.L", (0.490, 0.060, 0.790), "head")
    b("crown.R", (0.490, -0.060, 0.790), "head")
    b("mane", (0.26, 0, 0.860), "chest")
    b("mane2", (0.06, 0, 0.850), "chest")
    b("rag", (0.34, 0, 0.560), "neck")
    b("tail", (-0.42, 0, 0.540), "body")
    b("tail2", (-0.54, 0, 0.505), "tail")
    b("tail3", (-0.68, 0, 0.500), "tail2")
    b("legF.L", (0.24, 0.165, 0.600), "chest")
    b("foreF.L", (0.135, 0.230, 0.350), "legF.L")
    b("pawF.L", (0.230, 0.235, 0.130), "foreF.L")
    b("legB.L", (-0.33, 0.120, 0.560), "body")
    b("shinB.L", (-0.235, 0.185, 0.295), "legB.L")
    b("pawB.L", (-0.440, 0.185, 0.195), "shinB.L")
    c = body()
    headed = lambda P: step(0.44, 0.50, P[:, 0]) * step(0.54, 0.58, P[:, 2])
    leg = lambda P: step(0.38, 0.26, P[:, 2])
    size = lambda P: 0.19 - 0.095 * headed(P) - 0.075 * leg(P)
    locks = Locks(c, 640, size, lambda P: size(P) * 0.40, lambda P, N: 0.35 + 0.65 * np.maximum(headed(P), leg(P)), 5)
    line = furrows(c, 0.011, ("trunk", "limbF", "limbB"))
    bare = lambda P, N: (1 - step(0.63, 0.72, P[:, 0]) * headed(P)) * (1 - step(0.060, 0.042, np.linalg.norm(fold(P) - EYE, axis=1))) * (1 - 0.9 * step(0.09, 0.05, P[:, 2]))

    def skin(t):
        q = fold(t.P)
        x, y, z = q.T
        T = lambda col: tile(col, t.n)
        wob = 0.016 * np.sin(x * 19) + 0.010 * np.sin(x * 43 + y * 30)
        a = mix(T("#7c7468"), T("#aaa090"), step(0.42, 0.52, z + wob))
        a = mix(a, T("#c2b8a6"), step(0.66, 0.72, z + wob))
        a = mix(a, T("#4a4240"), step(0.30, 0.22, z + wob))
        a = mix(a, T("#2f292a"), step(0.17, 0.11, z + wob))
        H = headed(t.P)
        f = mix(T("#a89d8c"), T("#c6bcaa"), step(0.66, 0.70, z + 0.1 * (x - 0.6)))
        f = mix(f, T("#4a4240"), step(0.70, 0.76, x) * step(0.030, 0.020, np.abs(y)) * step(0.63, 0.645, z))      # a dark bridge
        f = mix(f, T("#3a3232"), step(0.048, 0.064, y) * step(0.750, 0.768, z) * step(0.67, 0.63, x) * step(0.53, 0.56, x))
        a = mix(a, f, H)
        a = mix(a, T("#6a3434"), step(0.608, 0.596, z) * step(0.57, 0.60, x) * step(0.535, 0.55, z) * H)
        a = mix(a, T("#0a080a"), step(0.836, 0.845, x) * step(0.630, 0.636, z))
        a = mix(a, T("#211a1c"), step(0.052, 0.036, np.linalg.norm(q - EYE, axis=1)))
        ear = step(0.10, 0.115, y) * step(0.775, 0.79, z) * step(0.50, 0.48, x)
        a = mix(a, T("#5a5049"), ear * 0.8)
        a = a * (1 - 0.34 * line(t.P) * (1 - H))[:, None]
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.5)
        return d
    m.add(both(c.part(2150, [locked(skin, locks, lambda P, N: bare(P, N) * (1 - 0.25 * headed(P)), root=0.70, tip=1.16)], off=0.003, regions=c.cuts, keep=lambda P: 0.30 + 0.6 * headed(P), big=lambda P: 1 + 0.5 * headed(P))))
    j = jaw()
    m.add(both(j.part(210, [lambda t: paint.plain(t, mix(tile("#948a7c", t.n), tile("#7a3a38", t.n), step(0.574, 0.582, t.P[:, 2] - 0.10 * (0.70 - t.P[:, 0])) * step(0.050, 0.040, np.abs(t.P[:, 1]))), 0.9, 0.0, 0.0, edgy=0.5)], off=0.002, regions=j.cuts)))
    m.add(ball(0.0285, 8, 28, glare(EYE, LOOK, 0.0285, core="#f6ffd0", rim="#a8c83a", up=(0.45, -0.35, 1), high=0.80, wide=1.0)).move(*EYE).on("head").set(dens=4.0, ghost=True))
    dead = EYE * (1, -1, 1)

    def milk(t):
        q = (t.P - dead) / 0.0285
        a = mix(tile("#2a2224", t.n), tile("#b9b6ac", t.n), step(0.45, 0.30, np.abs(q[:, 2] + 0.15)))
        return paint.plain(t, a, 0.6, 0.0, 0.0, edgy=0.0)
    m.add(ball(0.0270, 8, 28, milk).move(*dead).on("head").set(dens=3.0, ghost=True))

    scar = lambda t: paint.plain(t, tile("#7a4a48", t.n), 0.9, 0.0, 0.0, edgy=0.0)
    m.add(limb([(0.585, -0.088, 0.820), (0.612, -0.100, 0.765), (0.624, -0.098, 0.700), (0.650, -0.082, 0.655)], [(0.006, 0.008), (0.010, 0.010), (0.009, 0.009), (0.004, 0.006)], (5, 6), (14, 30), scar).on("head").set(ghost=True))

    def ivory(long, root="#4a3c34", tip="#d8ccb2", at=0.45):
        def s(t):
            k = t.q[:, 0] / long
            return paint.plain(t, mix(mix(tile(root, t.n), tile("#9c8a6c", t.n), step(0.05, 0.14, k)), tile(tip, t.n), step(at, at + 0.10, k)), 0.8, 0.0, 0.0, edgy=0.6)
        return s
    # teeth
    for s, l in ((1, 0.115), (-1, 0.050)):      # one of the great ones he left in somebody
        m.add(horn([(0.795, 0.030 * s, 0.620), (0.806, 0.037 * s, 0.620 - l * 0.55), (0.790, 0.035 * s, 0.620 - l)], 0.0165, ivory(l * 1.1), (6, 4), (18, 22), blunt=1.5 if s > 0 else 4.0).on("head"))
    m.add(both(horn([(0.772, 0.026, 0.572), (0.786, 0.034, 0.610), (0.776, 0.036, 0.645)], 0.0125, ivory(0.08), (5, 4), (14, 18)).on("jaw")))
    for x in (0.745, 0.705, 0.665):
        m.add(both(horn([(x, 0.040, 0.622), (x + 0.003, 0.045, 0.600), (x - 0.004, 0.044, 0.584)], 0.0095, ivory(0.04), (4, 3), (10, 10)).on("head")))

    # the crown
    def antler(long):
        def s(t):
            k = t.q[:, 0] / long
            a = mix(tile("#2c2320", t.n), tile("#54463a", t.n), step(-0.2, 0.5, t.N[:, 2] + 0.25 * np.sin(t.q[:, 1] * 9 + k * 11)))
            a = mix(a, tile("#d2c3a2", t.n), step(0.74, 0.84, k + 0.03 * np.sin(t.q[:, 1] * 6)))
            return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.9)
        return s

    def snapped(long):
        def s(t):
            d = antler(long)(t)
            k = t.q[:, 0] / long
            k = step(0.94, 0.97, k + 0.02 * np.sin(t.q[:, 1] * 17))
            d["col"] = mix(mix(tile("#3c312a", t.n), d["col"], step(0.5, 0.3, t.q[:, 0] / long)), tile("#cdbb94", t.n), k).astype(np.float32)
            return d
        return s
    lo, hi = (6, 8), (22, 60)
    BEAM = [(0.480, 0.052, 0.780), (0.425, 0.155, 0.895), (0.375, 0.300, 0.985), (0.395, 0.420, 1.100), (0.450, 0.455, 1.240)]
    m.add(horn(BEAM, 0.040, antler(0.66), lo, hi, rings=0.002, blunt=2.6).on("crown.L").set(dens=1.1))
    TINES = [[(0.462, 0.090, 0.835), (0.560, 0.135, 0.875), (0.625, 0.140, 0.965)], [(0.412, 0.190, 0.918), (0.500, 0.255, 0.985), (0.545, 0.265, 1.095)], [(0.376, 0.315, 1.000), (0.285, 0.400, 1.060), (0.255, 0.420, 1.175)]]
    for p in TINES:
        m.add(horn(p, 0.028, antler(0.25), (6, 5), (20, 36), blunt=2.2).on("crown.L").set(dens=1.1))
    R = lambda p: [(x, -y, z) for x, y, z in p]
    m.add(horn(R(BEAM[:2] + [(0.392, 0.245, 0.955)]), 0.040, snapped(0.30), (6, 6), (22, 40), rings=0.002, blunt=7.0).on("crown.R").set(dens=1.1), horn(R(TINES[0]), 0.028, antler(0.25), (6, 5), (20, 36), blunt=2.2).on("crown.R").set(dens=1.1))

    for bone, x, y, g in (("pawF.L", 0.270, 0.235, 1.20), ("pawB.L", -0.365, 0.185, 1.0)):
        for dy, dx in TOES:
            p = np.array((x + dx * g + 0.008, y + dy * g * 1.1, 0.038))
            m.add(both(horn([p, p + (0.032, 0, 0.004), p + (0.058, 0, -0.030)], 0.014 * g, ivory(0.07, "#2a2426", "#8f8474"), (5, 3), (12, 14)).on(bone)))

    # the collar: a rag three times round, the ends gone to threads, teeth sewn on
    def dyed(t):
        a = tile((0.46, 0.45, 0.47), t.n) * (1.0 + 0.13 * np.sin(t.q[:, 1] * 42 + 3 * np.sin(t.q[:, 0] * 9)))[:, None]
        d = paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.5)
        d["team"][:] = 1.0
        return d

    def rag(u, v):
        """A ragged mantle on neck and shoulders, points all round."""
        a = 2 * np.pi * u
        n = 11
        tooth = np.abs(((u * n) % 1) - 0.5) * 2
        deep = 0.165 + 0.060 * np.sin(a * 2 + 1) * 0.5 + 0.070 * (1 - tooth) * (0.7 + 0.3 * np.sin(a * 5)) + 0.05 * np.maximum(np.cos(a), 0)
        k = v * deep / 0.24
        c0 = np.array((0.415, 0.0, 0.715))
        r = np.array((0.170, 0.172))
        y = np.sin(a) * (r[0] + 0.095 * k)
        z = np.cos(a) * (r[1] + 0.085 * k) + 0.014
        x = c0[0] - 0.235 * k - 0.055 * np.cos(a) + 0.02 * np.sin(v * 9 + a * 3) * 0.4
        return np.stack([x, y, c0[2] + z], -1)
    m.add(sheet(rag, (33, 4), (260, 50), 0.014, dyed).on("neck").set(ghost=True, dens=1.0))
    ring = [(0.420 - 0.055 * math.cos(a), 0.176 * math.sin(a), 0.727 + 0.178 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    m.add(limb(ring, [0.026 + 0.004 * (i % 2) for i in range(21)], (6, 20), (20, 130), dyed, up=(1, 0, 0)).on("neck").set(ghost=True))
    for i, a in enumerate((0.55, 1.05, 1.60, 2.15, 2.70, -0.45, -1.00, -1.50, -2.10, -2.65)):
        l = (0.085, 0.060, 0.100, 0.070, 0.090)[i % 5]
        p = np.array((0.432 - 0.055 * math.cos(a), 0.202 * math.sin(a), 0.727 + 0.204 * math.cos(a)))
        o = np.array((0.15, math.sin(a), math.cos(a)))
        down = norm((np.array((-0.45, 0.25 * math.sin(a), -0.55 - 0.3 * abs(math.sin(a)))) + 0.25 * o)[None])[0]
        m.add(horn([p, p + down * l * 0.55 + o * 0.014, p + down * l], 0.018, ivory(l, "#7a6a54", at=0.2), (5, 3), (14, 18)).on("neck"))

    m.add(flames(MANE, strands("#a79d8c", tip=1.32, root=0.42), "mane", hook=0.14), flames(RUFF, strands("#8a8174", tip=1.45, root=0.45), "ruff"), flames(CHEEK, strands("#aaa08f", tip=1.25), "cheek"),
          flames(HAM, strands("#7c7468", tip=1.4), "ham"), flames(TAIL, strands("#8d8477", tip=1.5), "brush"))
    m.zoom = 2.05
    pack_alpha_moves.clips(m)
    m.build(textures)
    return m
