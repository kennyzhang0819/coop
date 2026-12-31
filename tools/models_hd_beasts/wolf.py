"""The Dire Wolf: a pack hound all head and shoulders, whose own ribs have grown out through its back."""
import numpy as np

import wolf_moves
from beasts_kit import Clay, bone, egg, fur, hide, horn, iris, lock, v3
from model import Model
from paint import mix, plain, rgb, step
from shapes import ball, both, limb, norm, spline

DARK, MID, PALE = rgb("#211f2b"), rgb("#575367"), rgb("#aba4a8")
PIV, S = v3(0.34, 0, 0.68), v3(1.12, 1.34, 1.27)      # the head is drawn at a wolf's size and stands at a monster's


def H(x, y, z):
    return PIV + (v3(x, y, z) - PIV) * S


def grow(*parts):
    for p in parts:
        p.warp(lambda v: PIV + (v - PIV) * S)
    return parts


EYE0 = v3(0.535, 0.068, 0.752)
EYE = H(*EYE0)
LOOK = v3(0.72, 0.6, 0.36)


def coat(P):
    """Dark along the back, pale below, on the cheeks and the feet."""
    n = len(P)
    a = np.tile(MID, (n, 1))
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    wob = 0.03 * np.sin(x * 23) + 0.02 * np.sin(x * 51 + y * 30)
    top = step(0.50, 0.62, z + wob - 0.16 * step(0.0, 0.4, x)) * step(0.46, 0.38, x)
    a = mix(a, np.tile(DARK, (n, 1)), top * 0.9)
    a = mix(a, np.tile(PALE, (n, 1)), step(0.50, 0.38, z + wob) * step(0.30, 0.36, z) * 0.5)
    a = mix(a, np.tile(PALE, (n, 1)), step(0.22, 0.06, z) * 0.55)
    q = (np.column_stack([x, y, z]) - PIV) / S + PIV
    face = step(0.40, 0.46, q[:, 0])
    a = mix(a, np.tile(DARK, (n, 1)), face * step(0.77, 0.80, q[:, 2] + 0.20 * (q[:, 0] - 0.5)) * step(0.055, 0.03, q[:, 1]) * 0.85)
    a = mix(a, np.tile(PALE, (n, 1)), face * step(0.728, 0.70, q[:, 2]) * step(0.02, 0.05, q[:, 1]) * 0.9)
    a = mix(a, np.tile(DARK, (n, 1)), step(0.052, 0.03, np.linalg.norm(q - EYE0, axis=1)) * 0.85)
    a = mix(a, np.tile(DARK, (n, 1)), step(0.80, 0.86, q[:, 2]) * step(0.05, 0.07, q[:, 1]) * face * 0.6)
    a = mix(a, np.tile(DARK, (n, 1)), step(-0.60, -0.68, x) * 0.85)
    return a


RIBS = ((0.02, 0.24, 0.15), (-0.085, 0.27, 0.18), (-0.185, 0.225, 0.165), (-0.275, 0.15, 0.12))
TOES = ((-0.058, 0.055), (-0.021, 0.090), (0.021, 0.090), (0.058, 0.055))


def enlarge(c, first):
    for i in range(first, len(c.lumps)):
        l = c.lumps[i]
        c.lumps[i] = (PIV + (l[0] - PIV) * S, l[1] * (1.30, 1.27), *l[2:])


def body():
    c = Clay(0.006)
    f = (-1, 0, -0.35)
    # trunk: a hill of a chest, hips half as wide
    c.tube([(0.31, 0, 0.55), (0.18, 0, 0.545), (0.03, 0, 0.525)], [(0.125, 0.15), (0.185, 0.215), (0.150, 0.170)], bone="chest", flow=f, tag="trunk")
    c.tube([(0.07, 0, 0.525), (-0.09, 0, 0.525), (-0.25, 0, 0.495), (-0.36, 0, 0.47)], [(0.135, 0.155), (0.105, 0.115), (0.120, 0.128), (0.06, 0.08)], bone="body", flow=f, tag="trunk")
    c.tube([(0.10, 0, 0.66), (0.22, 0, 0.72), (0.38, 0, 0.75)], [(0.10, 0.09), (0.125, 0.12), (0.105, 0.11)], k=0.07, bone="neck", flow=(-1, 0, -0.5), tag="trunk")
    # shoulder blade, breast, loin and thigh stand out under the hide
    c.muscle((0.13, 0.08, 0.74), (0.26, 0.165, 0.46), 0.095, 0.6, k=0.03, bone="legF.L", flow=(-0.6, 0, -1), sides=True, tag="trunk")
    c.muscle((0.31, 0.03, 0.46), (0.23, 0.12, 0.35), 0.075, 0.8, k=0.03, bone="chest", flow=(-0.5, 0, -1), sides=True, tag="trunk")
    c.muscle((-0.20, 0.06, 0.585), (-0.30, 0.140, 0.36), 0.110, 0.62, k=0.03, bone="legB.L", flow=(-0.6, 0, -1), sides=True, tag="trunk")
    # front leg
    c.muscle((0.25, 0.150, 0.52), (0.11, 0.170, 0.335), 0.082, 0.85, k=0.03, bone="legF.L", flow=(-0.6, 0, -1), sides=True, tag="limbF")
    c.tube([(0.120, 0.170, 0.355), (0.155, 0.175, 0.26), (0.195, 0.175, 0.13)], [(0.055, 0.068), (0.054, 0.060), (0.040, 0.043)], k=0.025, bone="foreF.L", flow=(-0.35, 0, -1), sides=True, tag="limbF")
    c.tube([(0.195, 0.175, 0.13), (0.225, 0.175, 0.055)], [(0.044, 0.048), (0.054, 0.042)], k=0.02, bone="pawF.L", flow=(0.2, 0, -1), sides=True, tag="limbF")
    # hind leg
    c.muscle((-0.28, 0.115, 0.48), (-0.19, 0.150, 0.29), 0.090, 0.72, k=0.03, bone="legB.L", flow=(-0.4, 0, -1), sides=True, tag="limbB")
    c.tube([(-0.195, 0.150, 0.31), (-0.29, 0.155, 0.245), (-0.365, 0.155, 0.185)], [(0.053, 0.064), (0.044, 0.054), (0.032, 0.037)], k=0.025, bone="shinB.L", flow=(-0.7, 0, -1), sides=True, tag="limbB")
    c.tube([(-0.37, 0.155, 0.19), (-0.345, 0.155, 0.11), (-0.31, 0.155, 0.055)], [(0.034, 0.041), (0.034, 0.037), (0.046, 0.038)], k=0.02, bone="pawB.L", flow=(0.1, 0, -1), sides=True, tag="limbB")
    # four toes a foot, far too big, as a pup's
    for b, x, y in (("pawF.L", 0.225, 0.175), ("pawB.L", -0.31, 0.155)):
        for dy, dx in TOES:
            c.tube([(x, y + dy * 0.5, 0.055), (x + dx * 0.75, y + dy, 0.050), (x + dx, y + dy * 1.1, 0.030)], [(0.025, 0.030), (0.027, 0.033), (0.022, 0.024)], k=0.012, bone=b, flow=(1, 0, -0.6), sides=True, tag="limbF" if b == "pawF.L" else "limbB", n=4)
    # tail
    c.tube([(-0.33, 0, 0.53), (-0.44, 0, 0.50)], [(0.05, 0.05), (0.035, 0.04)], k=0.04, bone="tail", flow=(-1, 0, 0), tag="trunk")
    first = len(c.lumps)
    # head: broad skull, deep stop, heavy cheeks
    h = dict(bone="head", tag="head")
    c.ball((0.445, 0, 0.745), (0.115, 0.100, 0.090), k=0.05, flow=(-1, 0, 0.1), **h)
    c.tube([(0.50, 0, 0.722), (0.60, 0, 0.700), (0.705, 0, 0.678)], [(0.072, 0.056), (0.048, 0.043), (0.033, 0.034)], k=0.03, flow=(-1, 0, 0), up=(0, 0, 1), **h)
    c.ball((0.455, 0.072, 0.700), (0.080, 0.045, 0.055), k=0.03, d=(1, -0.3, 0.1), flow=(-1, 0.2, -0.4), sides=True, **h)
    c.tube([(0.470, 0.030, 0.822), (0.565, 0.040, 0.783), (0.555, 0.088, 0.785)], [0.013, 0.017, 0.010], k=0.018, flow=(-1, 0.3, 0.3), sides=True, **h)      # brows
    c.tube([(0.58, 0.030, 0.722), (0.66, 0.030, 0.700)], [0.020, 0.018], k=0.02, flow=(-1, 0, 0), sides=True, **h)
    c.tube([(0.60, 0.045, 0.672), (0.70, 0.032, 0.654)], [(0.014, 0.022), (0.012, 0.020)], k=0.014, flow=(-1, 0, -0.3), sides=True, **h)      # flews
    c.ball((0.712, 0, 0.700), (0.016, 0.021, 0.015), k=0.008, **h)
    c.ball((0.722, 0.012, 0.697), 0.0065, k=0.006, cut=True, sides=True, **h)
    c.ball(EYE0 + norm(LOOK[None])[0] * 0.012, 0.027, k=0.012, cut=True, sides=True, **h)
    c.tube([(0.5, 0, 0.615), (0.70, 0, 0.625)], [(0.036, 0.022), (0.022, 0.018)], k=0.01, cut=True, **h)      # palate
    # ears, laid back
    c.tube([(0.410, 0.066, 0.795), (0.375, 0.098, 0.850), (0.315, 0.128, 0.905)], [(0.040, 0.020), (0.036, 0.015), (0.004, 0.004)], k=0.02, bone="ear.L", flow=(-0.5, 0.2, 1), up=(0.9, 0.35, 0.35), sides=True, tag="limbear")
    c.tube([(0.435, 0.080, 0.810), (0.395, 0.109, 0.852), (0.345, 0.130, 0.890)], [(0.026, 0.012), (0.023, 0.010), (0.003, 0.004)], k=0.006, bone="ear.L", up=(0.9, 0.35, 0.35), cut=True, sides=True)
    enlarge(c, first)
    return c.fire()


def jaw():
    c = Clay(0.005)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, -0.2))
    c.tube([(0.43, 0, 0.660), (0.56, 0, 0.628), (0.685, 0, 0.622)], [(0.062, 0.028), (0.042, 0.024), (0.028, 0.017)], k=0.02, **h)
    c.ball((0.445, 0.055, 0.672), (0.045, 0.022, 0.032), k=0.02, sides=True, **h)
    c.tube([(0.50, 0, 0.662), (0.60, 0, 0.650), (0.70, 0, 0.645)], [(0.036, 0.018), (0.028, 0.014), (0.018, 0.012)], k=0.008, cut=True, bone="jaw")
    enlarge(c, 0)
    return c.fire()


def wolf(textures=True):
    m = Model("wolf", "beasts")
    b = m.bone
    b("body", (-0.10, 0, 0.51))
    b("chest", (0.06, 0, 0.53), "body")
    b("neck", (0.20, 0, 0.66), "chest")
    b("head", H(0.40, 0, 0.72), "neck")
    b("jaw", H(0.44, 0, 0.675), "head")
    b("ear.L", H(0.41, 0.075, 0.81), "head")
    b("mane", (0.26, 0, 0.80), "neck")
    b("mane2", (0.10, 0, 0.74), "chest")
    b("ribs", (-0.08, 0, 0.60), "body")
    for i, (x, *_) in enumerate(RIBS):
        b(f"rib{i}.L", (x, 0.040, 0.635 - 0.022 * i), "ribs")
    b("tail", (-0.35, 0, 0.51), "body")
    b("tail2", (-0.45, 0, 0.49), "tail")
    b("tail3", (-0.55, 0, 0.465), "tail2")
    b("legF.L", (0.21, 0.145, 0.53), "chest")
    b("foreF.L", (0.118, 0.170, 0.345), "legF.L")
    b("pawF.L", (0.195, 0.175, 0.13), "foreF.L")
    b("legB.L", (-0.27, 0.11, 0.48), "body")
    b("shinB.L", (-0.195, 0.150, 0.30), "legB.L")
    b("pawB.L", (-0.37, 0.155, 0.185), "shinB.L")
    b("tip", H(0.72, 0, 0.65), "head")

    c = body()
    q0 = lambda P: (P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1)) - PIV) / S + PIV      # where on the head as drawn
    head = lambda P: step(0.36, 0.42, q0(P)[:, 0])
    feet = lambda P: step(0.10, 0.06, P[:, 2])
    leg = lambda P: step(0.38, 0.28, P[:, 2])

    def thick(P, N):
        q = q0(P)
        bare = np.maximum(step(0.690, 0.706, q[:, 0]), step(0.040, 0.028, np.linalg.norm(q - EYE0, axis=1)))
        inner = step(0.2, 0.5, N[:, 0]) * step(0.83, 0.86, q[:, 2])     # inside of the ears
        return (1 - bare) * (1 - inner) * (1 - 0.8 * step(0.05, 0.03, P[:, 2]))

    size = lambda P: 0.125 - 0.050 * head(P) - 0.050 * leg(P) - 0.02 * feet(P) - 0.03 * step(0.79, 0.84, q0(P)[:, 2])
    under = c.fur(1500, lambda P: size(P) * 0.8, lambda P: size(P) * 0.38, 0.008, thick, 1)
    over = c.fur(1900, size, lambda P: size(P) * 0.42, lambda P: 0.024 - 0.015 * head(P) - 0.012 * leg(P), thick, 2)

    def skin(P):
        q = q0(P)
        a = mix(coat(P) * 0.72, np.tile(rgb("#17141a"), (len(P), 1)), step(0.706, 0.712, q[:, 0]) * step(0.683, 0.688, q[:, 2]))
        a = mix(a, np.tile(rgb("#141014"), (len(P), 1)), step(0.040, 0.030, np.linalg.norm(q - EYE0, axis=1)))
        return mix(a, np.tile(rgb("#5a3434"), (len(P), 1)), step(0.655, 0.640, q[:, 2]) * head(P))
    wet = lambda P: step(0.704, 0.710, q0(P)[:, 0])
    m.add(both(c.part(3050, [hide(skin, 0.75, wet=wet), fur(coat, root=0.60, calm=0.45), fur(coat, root=0.55, vary=0.34, tip=1.5, calm=0.3)], [under, over], off=lambda P: 0.011 - 0.007 * head(P) - 0.005 * leg(P),
                      keep=lambda P: 0.35 + 0.6 * head(P) + 0.3 * leg(P), regions=c.cuts, big=lambda P: 1 + 0.45 * head(P))))
    j = jaw()
    jf = j.fur(160, 0.06, 0.025, 0.006, lambda P, N: step(0.66, 0.62, q0(P)[:, 0]) * step(0.0, -0.3, N[:, 2]), 3)
    mouth = lambda P: mix(coat(P) * 0.8, np.tile(rgb("#6b2a2c"), (len(P), 1)), step(0.638, 0.645, q0(P)[:, 2]))
    m.add(both(j.part(340, [hide(mouth, 0.5), fur(coat, tip=1.2)], [jf], off=0.003, regions=j.cuts, big=lambda P: np.full(len(P), 1.3))))

    # teeth: sabres that show with the mouth shut
    tooth = lambda l: bone("#e2d3b0", "#8a5a3a", "#fff6dc", l, 0.3)
    m.add(both(*grow(horn([(0.672, 0.036, 0.665), (0.690, 0.049, 0.620), (0.676, 0.049, 0.550)], 0.0165, tooth(0.14), (6, 5)).on("head").set(dens=1.2),
                     horn([(0.655, 0.026, 0.634), (0.672, 0.040, 0.665), (0.668, 0.044, 0.705)], 0.012, tooth(0.09), (4, 4)).on("jaw").set(dens=1.2),
                     *[horn([(x, 0.034 + 0.10 * (0.70 - x), 0.660), (x, 0.038 + 0.10 * (0.70 - x), 0.630)], 0.010, tooth(0.03), (4, 3), (12, 12)).on("head") for x in (0.640, 0.612, 0.584)])))
    # eyes
    m.add(both(ball(0.027, 7, 28, iris(EYE, LOOK, 0.027)).move(*EYE).on("head").set(dens=5.0, ghost=True)))

    # claws
    claw = bone("#453a3e", "#1d181c", "#a79a8a", 0.06, 0.35, cracks=0.2)
    for bn, x, y in (("pawF.L", 0.225, 0.175), ("pawB.L", -0.31, 0.155)):
        for dy, dx in TOES:
            a = v3(x + dx, y + dy * 1.1, 0.036)
            m.add(both(horn([a, a + (0.036, dy * 0.1, 0.006), a + (0.064, dy * 0.15, -0.032)], 0.0155, claw, (4, 3), (14, 16)).on(bn)))

    # the ribs
    rib = bone("#dccba4", "#5a2f26", "#f6ecd0", 0.34, 0.45, cracks=1.0)
    for i, (x, h, out) in enumerate(RIBS):
        z = 0.635 - 0.022 * i
        r = 0.040 - 0.003 * i
        path = [(x, 0.040, z - 0.04), (x - 0.03, 0.045 + out * 0.80, z + h * 0.42), (x - 0.10, 0.045 + out, z + h * 0.80), (x - 0.19, 0.04 + out * 0.55, z + h)]
        one = horn(path, r, rib, (7, 7), (30, 60), rings=0.004, flat=0.75, blunt=2.4).on(f"rib{i}.L").set(dens=1.1)
        if i == 1:      # one broke in a fight and never healed
            p = spline(np.array(path) * (1, -1, 1), np.linspace(0, 0.5, 5))
            stump = limb(p, [(r, r * 0.75), (r, r * 0.75), (r * 0.95, r * 0.7), (r * 0.9, r * 0.66), (r * 0.6, r * 0.5)], (7, 5), (30, 40), bone("#dccba4", "#5a2f26", "#6e4a38", 0.17, 0.5), caps=(False, True),
                         bump=lambda u, v: 0.012 * np.sin(u * 19) * np.clip((v - 0.8) * 5, 0, 1)).on("rib1.R").set(soft=60, reach=0.02)
            m.add(one, stump)
        else:
            m.add(both(one))
        # sore flesh it grows out of
        m.add(both(egg((0.044, 0.042, 0.020), 8, 24, hide("#7a3a34", 0.45, dirt=0.2)).rot("x", -38).move(x - 0.004, 0.066, z + 0.018).on("ribs").set(dens=0.7)))

    # hackles in the owner's colour, from brow to shoulders; grey ones under them
    dyed, grey = fur(MID, tip=1.2, root=0.45, team=1.0, vary=0.3, calm=0.5), fur(coat, tip=1.3, vary=0.25, calm=0.5)
    rnd = np.random.default_rng(4)
    n = 0
    for x0, z0, l, w, bn, row, r in ((0.40, 0.90, 0.17, 0.050, "neck", 4, 0.10), (0.345, 0.905, 0.25, 0.064, "neck", 5, 0.125), (0.29, 0.885, 0.30, 0.085, "mane", 5, 0.14), (0.225, 0.860, 0.32, 0.090, "mane", 5, 0.15),
                                     (0.155, 0.825, 0.31, 0.090, "mane2", 5, 0.155), (0.085, 0.780, 0.26, 0.085, "mane2", 4, 0.15)):
        for k in range(row):
            a = (k + 0.5 * (n % 2 if k else 0)) * (0.30 if x0 > 0.33 else 0.37) + rnd.uniform(-0.07, 0.07) * (k > 0)
            o = v3(0.45, np.sin(a), np.cos(a))
            o /= np.linalg.norm(o)
            d = v3(-1, np.sin(a) * 0.62 + rnd.uniform(-0.12, 0.12) * (k > 0), 0.55 * np.cos(a * 1.35) + rnd.uniform(-0.14, 0.12))
            d /= np.linalg.norm(d)
            L = l * rnd.uniform(0.8, 1.2) * (1 - 0.09 * k)
            p0 = v3(x0 + rnd.uniform(-0.02, 0.02), r * np.sin(a), z0 - r * (1 - np.cos(a)) - 0.035)
            path = [p0 - d * 0.03, p0 + d * L * 0.35 + o * 0.030, p0 + d * L * 0.70 + o * 0.028, p0 + d * L + v3(0, 0, -0.03 - 0.02 * k)]
            q = lock(path, w * rnd.uniform(0.85, 1.15), o, 0.42, dyed if k < row - 1 else grey, (4, 5), seed=n, root=0.75).on(bn)
            n += 1
            m.add(q if k == 0 else both(q))
    # throat and elbows
    for x0, y0, z0, L, w, bn in ((0.36, 0.095, 0.655, 0.17, 0.075, "neck"), (0.33, 0.05, 0.545, 0.17, 0.08, "chest"), (0.28, 0.145, 0.62, 0.19, 0.085, "neck"), (0.42, 0.135, 0.70, 0.13, 0.07, "head"),
                                 (0.09, 0.180, 0.37, 0.11, 0.050, "foreF.L"), (-0.31, 0.145, 0.36, 0.13, 0.06, "legB.L"), (-0.36, 0.10, 0.46, 0.13, 0.07, "legB.L")):
        p0 = v3(x0, y0, z0)
        o = v3(0, 1, -0.1) if y0 > 0.06 else v3(1, 0.4, -0.3)
        d = v3(-0.72, 0.18, -0.62)
        m.add(both(lock([p0, p0 + d * L * 0.5 + o * 0.012, p0 + d * L], w, o, 0.38, grey, (4, 4), seed=n).on(bn)))
        n += 1
    # flanks and hams, hanging off the hide
    for x0, y0, z0, L, w, bn in ((0.20, 0.205, 0.50, 0.16, 0.075, "legF.L"), (0.13, 0.205, 0.42, 0.14, 0.065, "legF.L"), (0.02, 0.165, 0.47, 0.17, 0.080, "chest"), (0.05, 0.125, 0.38, 0.16, 0.075, "chest"), (-0.08, 0.115, 0.45, 0.15, 0.070, "body"),
                                 (-0.21, 0.150, 0.52, 0.17, 0.080, "legB.L"), (-0.28, 0.165, 0.43, 0.15, 0.070, "legB.L"), (-0.33, 0.125, 0.51, 0.16, 0.070, "legB.L"), (-0.12, 0.06, 0.41, 0.14, 0.07, "body")):
        p0, d, o = v3(x0, y0 - 0.012, z0), v3(-0.80, 0.10, -0.58), v3(0, 1, 0.15)
        m.add(both(lock([p0, p0 + d * L * 0.5 + o * 0.020, p0 + d * L + o * 0.012], w, o, 0.30, grey, (4, 4), seed=n).on(bn)))
        n += 1
    # brush
    for x0, z0, L, w, bn, a in ((-0.40, 0.505, 0.22, 0.10, "tail", 0), (-0.40, 0.49, 0.21, 0.09, "tail", 2.2), (-0.48, 0.485, 0.24, 0.12, "tail2", 0.5), (-0.47, 0.470, 0.23, 0.11, "tail2", 2.6),
                                (-0.53, 0.465, 0.17, 0.11, "tail3", 0), (-0.52, 0.455, 0.17, 0.10, "tail3", 1.9)):
        o = v3(0, np.sin(a), np.cos(a))
        p0 = v3(x0, 0.022 * np.sin(a), z0 + 0.022 * np.cos(a))
        q = lock([p0, p0 + v3(-L * 0.45, 0, -0.03) + o * 0.040, p0 + v3(-L, 0, -0.045)], w, o, 0.5, grey, (4, 4), seed=n).on(bn)
        n += 1
        m.add(q if a == 0 else both(q))
    wolf_moves.clips(m)
    m.build(textures)
