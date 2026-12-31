"""The Rhino: a hill that walks. A horn as long as its own shoulder height, a back of old shell lapped like slates, a mane in
its owner's colour, and a war flag on a bone that somebody once drove into it."""
import math

import numpy as np

import rhino_moves
from beasts_kit import Clay, bone, fur, hide, horn, iris, lock, v3
from model import Model
from paint import mix, noise, plain, rgb, step
from shapes import ball, both, limb, norm, sheet, spline, strap

SKIN, DEEP, PALE, PINK = rgb("#6b5647"), rgb("#33261f"), rgb("#95806a"), rgb("#7a4c42")
EYE, LOOK = v3(1.085, 0.196, 0.885), v3(0.50, 0.80, 0.32)

SLATES = ((0.36, 0.72, 0.66, 1.500, -6), (0.02, 0.76, 0.66, 1.455, 4), (-0.32, 0.72, 0.60, 1.365, 10), (-0.63, 0.58, 0.50, 1.270, 24), (-0.88, 0.36, 0.36, 1.090, 46))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def coat(P):
    n = len(P)
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    wob = 0.05 * np.sin(x * 9 + z * 5) + 0.03 * np.sin(x * 23 + y * 11)
    a = np.tile(SKIN, (n, 1))
    a = mix(a, np.tile(DEEP, (n, 1)), step(0.58, 0.34, z + wob) * step(0.52, 0.30, y) * 0.75)
    a = mix(a, np.tile(PALE, (n, 1)), step(0.75, 1.05, z + wob) * 0.45)
    a = mix(a, np.tile(PINK, (n, 1)), step(1.22, 1.38, x) * step(0.78, 0.66, z) * 0.6)
    a = mix(a, np.tile(DEEP, (n, 1)), step(0.10, 0.055, np.linalg.norm(np.column_stack([x, y, z]) - EYE, axis=1)) * 0.85)
    a = mix(a, np.tile(PALE, (n, 1)), step(0.16, 0.04, z) * 0.35)
    return a


def body():
    c = Clay(0.0125)
    f = (-1, 0, -0.3)
    c.tube([(0.72, 0, 0.90), (0.48, 0, 0.99), (0.22, 0, 0.98), (0.02, 0, 0.91)], [(0.30, 0.30), (0.46, 0.46), (0.48, 0.45), (0.44, 0.38)], bone="chest", flow=f, tag="trunk")
    c.tube([(0.10, 0, 0.92), (-0.22, 0, 0.85), (-0.56, 0, 0.90), (-0.92, 0, 0.84)], [(0.44, 0.39), (0.45, 0.38), (0.41, 0.38), (0.15, 0.16)], bone="body", flow=f, tag="trunk")
    # head: a wedge hung low before the hump
    h = dict(bone="head", flow=(-1, 0, 0))
    c.tube([(0.66, 0, 0.94), (0.88, 0, 0.90), (1.08, 0, 0.82), (1.30, 0, 0.70), (1.42, 0, 0.62)], [(0.27, 0.28), (0.235, 0.230), (0.185, 0.185), (0.150, 0.140), (0.125, 0.095)], k=0.06, tag="head", **h)
    c.ball((0.93, 0.190, 0.76), (0.17, 0.085, 0.15), k=0.035, sides=True, tag="head", **h)      # cheek
    c.tube([(0.90, 0.12, 1.06), (1.02, 0.18, 1.025), (1.14, 0.215, 0.950)], [0.050, 0.062, 0.030], k=0.055, sides=True, tag="head", **h)      # brow
    c.tube([(1.16, 0.12, 0.82), (1.32, 0.12, 0.74), (1.43, 0.09, 0.63)], [0.05, 0.05, 0.035], k=0.05, sides=True, tag="head", **h)
    c.tube([(1.40, 0, 0.66), (1.49, 0, 0.575), (1.47, 0, 0.50)], [(0.090, 0.060), (0.060, 0.050), (0.018, 0.025)], k=0.05, tag="head", **h)      # the lip that plucks
    c.ball((1.435, 0.080, 0.675), (0.040, 0.020, 0.026), k=0.016, d=(1, 0.5, -0.5), bone="head", cut=True, sides=True)
    c.ball(EYE + norm(LOOK[None])[0] * 0.022, 0.050, k=0.022, bone="head", cut=True, sides=True)
    c.tube([(0.86, 0, 0.60), (1.20, 0, 0.575), (1.44, 0, 0.53)], [(0.15, 0.035), (0.11, 0.030), (0.05, 0.02)], k=0.025, bone="head", cut=True)
    # ears
    c.tube([(0.80, 0.190, 1.09), (0.77, 0.330, 1.22), (0.69, 0.430, 1.36)], [(0.070, 0.040), (0.100, 0.030), (0.012, 0.010)], k=0.035, bone="ear.L", flow=(-0.4, 0.4, 1), up=(0.9, -0.1, 0.4), sides=True, tag="limbear")
    c.tube([(0.845, 0.240, 1.155), (0.815, 0.340, 1.235), (0.740, 0.425, 1.330)], [(0.040, 0.022), (0.068, 0.022), (0.008, 0.006)], k=0.012, bone="ear.L", up=(0.9, -0.1, 0.4), cut=True, sides=True)
    # great soft masses: shoulder, elbow fold, ham, belly
    c.muscle((0.32, 0.26, 1.24), (0.52, 0.45, 0.68), 0.25, 0.66, k=0.035, bone="legF.L", flow=(-0.4, 0, -1), sides=True, tag="trunk")
    c.muscle((-0.36, 0.22, 1.12), (-0.52, 0.45, 0.56), 0.30, 0.66, k=0.035, bone="legB.L", flow=(-0.4, 0, -1), sides=True, tag="trunk")
    c.ball((-0.08, 0, 0.62), (0.44, 0.33, 0.16), k=0.10, bone="belly", flow=f, tag="trunk")
    # legs like gateposts
    c.tube([(0.48, 0.36, 0.84), (0.40, 0.44, 0.52)], [(0.20, 0.23), (0.165, 0.180)], k=0.07, bone="legF.L", flow=(-0.3, 0, -1), sides=True, tag="limbF")
    c.tube([(0.40, 0.44, 0.54), (0.44, 0.455, 0.34), (0.47, 0.455, 0.20)], [(0.170, 0.182), (0.142, 0.150), (0.138, 0.145)], k=0.045, bone="foreF.L", flow=(-0.1, 0, -1), sides=True, tag="limbF")
    c.tube([(0.47, 0.455, 0.20), (0.50, 0.455, 0.06)], [(0.150, 0.155), (0.178, 0.178)], k=0.035, bone="pawF.L", flow=(0.1, 0, -1), sides=True, tag="limbF")
    c.tube([(-0.54, 0.34, 0.78), (-0.42, 0.43, 0.50)], [(0.23, 0.27), (0.180, 0.200)], k=0.07, bone="legB.L", flow=(-0.3, 0, -1), sides=True, tag="limbB")
    c.tube([(-0.43, 0.43, 0.52), (-0.56, 0.445, 0.36), (-0.62, 0.445, 0.24)], [(0.172, 0.188), (0.138, 0.150), (0.122, 0.132)], k=0.045, bone="shinB.L", flow=(-0.4, 0, -1), sides=True, tag="limbB")
    c.tube([(-0.62, 0.445, 0.25), (-0.565, 0.445, 0.06)], [(0.132, 0.140), (0.166, 0.166)], k=0.035, bone="pawB.L", flow=(0.1, 0, -1), sides=True, tag="limbB")
    # tail
    c.tube([(-0.84, 0, 0.90), (-1.02, 0, 0.82), (-1.16, 0, 0.70)], [0.12, 0.080, 0.062], k=0.06, bone="tail", flow=(-1, 0, -0.4), tag="limbtail")
    c.tube([(-1.14, 0, 0.72), (-1.28, 0, 0.60)], [0.062, 0.056], k=0.03, bone="tail2", flow=(-1, 0, -0.5), tag="limbtail")
    return c.fire()


def jaw():
    c = Clay(0.010)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, -0.2))
    c.tube([(0.84, 0, 0.60), (1.14, 0, 0.535), (1.37, 0, 0.505)], [(0.185, 0.085), (0.130, 0.058), (0.070, 0.036)], k=0.03, **h)
    c.ball((0.90, 0.13, 0.66), (0.13, 0.06, 0.11), k=0.05, sides=True, **h)
    c.tube([(0.98, 0, 0.595), (1.18, 0, 0.570), (1.36, 0, 0.545)], [(0.10, 0.03), (0.08, 0.026), (0.035, 0.018)], k=0.016, cut=True, bone="jaw")
    return c.fire()


def wrinkles(P, N):
    """Skin that is too large for what is in it: folds at the joints, a net of cracks between them."""
    q = fold(P)
    x, y, z = q.T
    w = noise(q, 0.16, 2, 5) - 0.5
    out = np.zeros(len(P))

    def folds(t, every, deep, where):
        s = np.abs(((t + 0.10 * w) / every) % 1 - 0.5) * 2      # 1 on the crest's far side: a sharp valley between round rolls
        return deep * (np.sqrt(np.clip(1 - (1 - s) ** 6, 0, 1)) - 1) * where
    leg = step(0.62, 0.50, z) * step(0.10, 0.16, z) * step(0.80, 0.70, x) * step(-0.95, -0.80, x)
    out += folds(z, 0.085, 0.026, leg)
    neck = step(0.62, 0.70, x) * step(0.92, 0.82, x) * step(1.15, 1.0, z)
    out += folds(x + 0.25 * z, 0.085, 0.034, neck)
    snout = step(1.15, 1.22, x) * step(0.66, 0.74, z)
    out += folds(x - 0.3 * z, 0.060, 0.016, snout)
    flank = step(0.30, 0.10, np.abs(x + 0.10)) * step(0.95, 0.80, z) * step(0.45, 0.60, z)
    out += folds(x + 0.45 * z, 0.15, 0.034, flank)
    out += folds(np.linalg.norm(q - EYE, axis=1), 0.030, 0.007, step(0.13, 0.09, np.linalg.norm(q - EYE, axis=1)))
    out += folds(-x + 0.2 * z, 0.055, 0.010, step(-0.88, -0.96, x))
    net = np.abs(noise(q, 0.055, 2, 9) - 0.5) * 2
    out -= 0.0035 * step(0.16, 0.0, net)
    return out + 0.010 * w


def slates(m, c):
    """The back: a few great plates down the middle, smaller ones beside them, each worn and broken in its own way."""
    rnd = np.random.default_rng(12)

    def slab_skin(seed, moss=0.4):
        def skin(c_):
            q = c_.q
            n = c_.noise(0.13, 3, 41 + seed)
            f = c_.noise(0.03, 3, 47)
            rows = np.abs(((q[:, 1] + 0.12 * (n - 0.5) + 0.02 * np.sin(q[:, 0] * 9 + seed)) / 0.088) % 1 - 0.5) * 2      # it grew at its rear edge, year after year
            a = mix(np.tile(rgb("#6d4f31"), (c_.n, 1)), np.tile(rgb("#b39565"), (c_.n, 1)), np.clip(0.25 + 0.9 * (n - 0.2) + 0.15 * f, 0, 1))
            a = a * (0.90 + 0.12 * rows)[:, None]
            a = a * (0.62 + 0.42 * step(-0.25, 0.20, q[:, 1]))[:, None]      # dark where the next one lies over it
            rim = step(0.055, 0.0, c_.rim)
            a = mix(a, np.tile(rgb("#e4d3a8"), (c_.n, 1)), rim * 0.65)
            crack = step(0.80, 0.86, noise(np.column_stack([q[:, 0], q[:, 1] * 0.25, np.full(c_.n, seed * 0.7)]), 0.035, 2, 49)) * step(0.45, 0.65, c_.noise(0.3, 2, 50 + seed))
            a = mix(a, np.tile(rgb("#3a2a1c"), (c_.n, 1)), crack * 0.55)
            g = moss * step(0.60, 0.80, c_.noise(0.10, 3, 51)) * step(0.3, 0.8, c_.N[:, 2])
            a = mix(a, np.tile(rgb("#5e5a34"), (c_.n, 1)), g * 0.7)
            back = q[:, 2] < -0.3
            a = np.where(back[:, None], rgb("#3a2a20"), a)
            d = plain(c_, a, 0.58 + 0.2 * (n - 0.5), 0.0, 0.0, edge="#f2e4bd", edgy=0.55, dirt=0.8, seamy=0.8)
            d["h"] += 0.004 * np.sqrt(np.clip(rows, 0, 1)) - 0.007 * crack + 0.0015 * f
            return d
        return skin
    from shapes import plate
    out = []
    for i, (x, w, l, z, tilt) in enumerate(SLATES):
        # down the middle; the y of a plate points to its rear
        h = w / 2
        j = lambda s=0.03: rnd.uniform(-s, s)
        o = [(-h * 0.80, -l * 0.42), (h * 0.80, -l * 0.42), (h + j(), l * 0.05), (h * 0.85 + j(), l * 0.36 + j()), (h * 0.42, l * 0.46 + j()), (0.02 + j(), l * 0.62 + j()), (-h * 0.42, l * 0.46 + j()), (-h * 0.85 + j(), l * 0.36 + j()), (-h + j(), l * 0.05)]
        p = plate(o, 0.050, rx=0.62 - 0.05 * i, keel=0.16, bulge=0.030, corner=0.05, rim=0.020, lo=0.17, hi=0.022, skin=slab_skin(i))
        t = math.radians(tilt)
        out.append(p.face((-math.sin(t), 0, math.cos(t)), (-math.cos(t), 0, -math.sin(t)), (x, 0, z)).on(f"slate{i}"))
        # beside it, lower and turned out
        for k, (dy, dz, sc, a) in enumerate(((0.36, -0.10, 1.00, 42), (0.525, -0.36, 0.84, 74))):
            if i == 4 or (i == 3 and k == 1):
                continue
            hh, ll = l * 0.40 * sc, l * 0.98 * sc
            o = [(-hh * 0.75, -ll * 0.40), (hh * 0.8, -ll * 0.42), (hh + j(), ll * 0.04), (hh * 0.7 + j(), ll * 0.36 + j()), (0.0 + j(), ll * 0.60 + j()), (-hh * 0.8 + j(), ll * 0.30 + j()), (-hh, -ll * 0.02)]
            p = plate(o, 0.044, rx=0.50, bulge=0.026, corner=0.045, rim=0.018, lo=0.17, hi=0.022, skin=slab_skin(10 + i * 2 + k, 0.2))
            b = math.radians(a + rnd.uniform(-6, 6))
            narrow = 1 - 0.10 * max(0, i - 1)
            u = v3(-math.sin(t) * 0.8, math.sin(b), math.cos(b))
            r = v3(-1, rnd.uniform(-0.12, 0.12), -0.12 - math.tan(t) * 0.5)
            out += both(p.face(u, r, (x - 0.05 - 0.03 * k, dy * narrow, z + dz * narrow)).on(f"side{i}.L"))
    # spikes along the ridge, bent by age; one is missing
    spike = bone("#dcc99c", "#5b4028", "#f4e8c8", 0.40, 0.5, cracks=1.0)
    for x, z, r, h, bn in ((0.30, 1.50, 0.075, 0.30, "slate0"), (-0.02, 1.49, 0.085, 0.36, "slate1"), (-0.58, 1.29, 0.070, 0.27, "slate3"), (-0.84, 1.10, 0.050, 0.20, "slate4")):
        out.append(horn([(x + 0.04, 0, z - 0.05), (x - 0.02, 0, z + h * 0.45), (x - 0.13, 0, z + h * 0.85), (x - 0.25, 0, z + h)], r, spike, (7, 5), (28, 40), rings=0.006, blunt=1.7).on(bn))
    p = [(-0.27, 0.01, 1.36), (-0.29, 0.015, 1.47), (-0.31, 0.02, 1.53)]
    out.append(limb(p, [0.085, 0.078, 0.060], (7, 4), (28, 30), bone("#dcc99c", "#5b4028", "#8a6a48", 0.2, 0.6), caps=(False, True), bump=lambda u, v: 0.02 * np.sin(u * 23) * np.clip((v - 0.75) * 4, 0, 1)).on("slate2").set(soft=60))
    for i, (x, y, z, h, bn) in enumerate(((0.36, 0.44, 1.32, 0.24, "side0.L"), (0.03, 0.46, 1.30, 0.26, "side1.L"), (-0.30, 0.42, 1.22, 0.22, "side2.L"))):
        out += both(horn([(x, y - 0.05, z - 0.05), (x - 0.05, y + h * 0.5, z + h * 0.30), (x - 0.16, y + h * 0.78, z + h * 0.75)], 0.056, spike, (6, 4), (24, 30), rings=0.004, blunt=1.7).on(bn).set(dens=0.8))
    m.add(out)


def rhino(textures=True):
    m = Model("rhino", "beasts")
    b = m.bone
    b("body", (-0.20, 0, 0.90))
    b("belly", (-0.08, 0, 0.72), "body")
    b("chest", (0.16, 0, 0.96), "body")
    b("mane", (0.62, 0, 1.18), "chest")
    b("head", (0.72, 0, 0.95), "chest")
    b("jaw", (0.90, 0, 0.66), "head")
    b("ear.L", (0.80, 0.215, 1.13), "head")
    b("tail", (-0.90, 0, 0.87), "body")
    b("tail2", (-1.15, 0, 0.71), "tail")
    b("horn", (1.24, 0, 0.78), "head")
    for i, (x, _, _, z, _) in enumerate(SLATES):
        b(f"slate{i}", (x, 0, z), "chest" if i == 0 else "body")
        if i < 4:
            b(f"side{i}.L", (x - 0.06, 0.40, z - 0.18), "chest" if i == 0 else "body")
    b("flag", (-0.16, 0, 1.98), "slate2")
    b("flag2", (-0.44, 0, 1.96), "flag")
    b("flag3", (-0.70, 0, 1.93), "flag2")
    b("tip", (1.72, 0, 1.55), "head")
    b("legF.L", (0.46, 0.36, 0.86), "chest")
    b("foreF.L", (0.40, 0.44, 0.53), "legF.L")
    b("pawF.L", (0.47, 0.455, 0.20), "foreF.L")
    b("legB.L", (-0.52, 0.33, 0.82), "body")
    b("shinB.L", (-0.42, 0.43, 0.51), "legB.L")
    b("pawB.L", (-0.62, 0.445, 0.25), "shinB.L")

    c = body()
    head = lambda P: step(0.72, 0.85, P[:, 0])
    old = hide(lambda P: coat(P), 0.72, folds=0.003, spots=0.35, grain=0.0022, edge=1.45, dirt=0.8, wet=lambda P: 0.8 * step(1.40, 1.47, P[:, 0]))

    def skin(c_):
        d = old(c_)
        q = fold(c_.P)
        for a, b_, wd in (((0.30, 0.55, 0.80), (0.62, 0.50, 0.56), 0.013), ((0.36, 0.56, 0.72), (0.66, 0.47, 0.50), 0.010), ((-0.72, 0.42, 0.86), (-0.40, 0.55, 0.66), 0.013)):      # old scars
            a, b_ = np.array(a), np.array(b_)
            t = np.clip((q - a) @ (b_ - a) / ((b_ - a) @ (b_ - a)), 0, 1)
            e = np.linalg.norm(q - a - (b_ - a) * t[:, None], axis=1) + 0.02 * (c_.noise(0.05, 2, 33) - 0.5)
            k = step(wd + 0.05, wd * 0.5, e) * np.sin(math.pi * np.clip(t, 0.04, 0.96)) ** 0.5
            d["col"] = mix(d["col"], np.tile(rgb("#a9786a"), (c_.n, 1)), step(wd * 2.2, wd, e) * 0.75 * (k > 0.05))
            d["h"] += 0.012 * step(wd * 3, wd, e) - 0.014 * step(wd, wd * 0.2, e)
        return d
    m.add(both(c.part(4300, [skin], None, wrinkles, off=0.0, keep=lambda P: 0.45 + 0.4 * head(P), regions=c.cuts, big=lambda P: 1 + 0.25 * head(P), reach=0.07).warp(lambda v: np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0.0)]))))
    j = jaw()
    mouth = lambda P: mix(coat(P), np.tile(rgb("#6b2a2c"), (len(P), 1)), step(0.565, 0.58, P[:, 2]) * step(0.95, 1.0, P[:, 0]))
    m.add(both(j.part(520, [hide(mouth, 0.55)], None, lambda P, N: 0.006 * (noise(P, 0.06, 2, 3) - 0.5), off=0.0, regions=j.cuts)))
    m.add(both(ball(0.044, 8, 30, iris(EYE, LOOK, 0.044, "#ffe98a", "#ff9310", slit=0.26, ring=0.68)).move(*EYE).on("head").set(dens=2.6, ghost=True)))

    # the horn: it sweeps up out of the snout, splintered and mended, with a gold ring? no: with the grooves of what it broke
    path = [(1.17, 0, 0.74), (1.42, 0, 0.88), (1.64, 0, 1.13), (1.74, 0, 1.48), (1.66, 0, 1.86), (1.50, 0, 2.10)]

    def great(c_):
        d = bone("#d8c69c", "#5a4230", "#fbf2d8", 1.75, 0.42, cracks=1.0, dark=0.36)(c_)
        s, y = c_.q[:, 0], c_.q[:, 1]
        for at, turn, deep in ((0.62, 0.5, 0.012), (0.68, 0.42, 0.009), (0.95, -0.5, 0.012), (1.18, 0.35, 0.007)):      # cuts
            e = np.abs(s - at - turn * y + 0.006 * np.sin(y * 60))
            k = step(0.012, 0.004, e) * step(0.26, 0.20, np.abs(y - 0.12 * np.sign(turn)))
            d["h"] -= deep * k
            d["col"] = mix(d["col"], np.tile(rgb("#6a4c34"), (c_.n, 1)), k * 0.7)
        return d
    m.add(horn(path, 0.165, great, (10, 11), (48, 120), rings=0.014, flat=1.18, blunt=1.9).on("horn").set(dens=1.05))
    m.add(horn([(1.03, 0, 0.98), (1.12, 0, 1.12), (1.15, 0, 1.27), (1.10, 0, 1.40)], 0.092, great, (8, 5), (32, 48), rings=0.007, flat=1.1, blunt=1.7).on("head"))
    tusk = bone("#ddcaa0", "#6a4630", "#fdf4da", 0.36, 0.42)
    m.add(both(horn([(1.12, 0.10, 0.57), (1.22, 0.20, 0.55), (1.35, 0.25, 0.63), (1.41, 0.23, 0.76)], 0.046, tusk, (7, 5), (24, 40), rings=0.003).on("jaw")))
    nail = bone("#c5b48c", "#43301f", "#e8dbb6", 0.16, 0.5, cracks=0.8)
    for bn, x, y, r in (("pawF.L", 0.50, 0.455, 0.165), ("pawB.L", -0.565, 0.445, 0.152)):
        for a in (-48, 0, 48):
            t = math.radians(a)
            u = v3(math.cos(t), math.sin(t), 0)
            o = v3(x, y, 0)
            m.add(both(horn([o + u * r * 0.72 + (0, 0, 0.115), o + u * (r + 0.050) + (0, 0, 0.080), o + u * (r + 0.085) + (0, 0, 0.004)], 0.066, nail, (6, 3), (22, 20), flat=0.75, blunt=3.0, tip=0.014, up=(0, 0, 1)).on(bn)))
    slates(m, c)

    # club: a knot of bone with five points
    c2 = Clay(0.010)
    c2.ball((-1.36, 0, 0.545), (0.135, 0.125, 0.110), k=0.02, bone="tail2", tag="limbclub")
    m.add(both(c2.fire().part(110, [bone("#cbb78a", "#6b5236", None, 0.02, 0.6, dark=0.2)], None, lambda P, N: 0.03 * (noise(P, 0.07, 2, 8) - 0.5), off=0.0)))
    for d in ((-1, 0, 0.25), (-0.25, 0, 1), (-0.2, 0.95, 0.1), (-0.65, 0.65, -0.35)):
        d = norm(v3(*d)[None])[0]
        a = v3(-1.36, 0, 0.545)
        p = horn([a + d * 0.07, a + d * 0.19, a + d * 0.30 + (0, 0, 0.02)], 0.052, tusk, (6, 3), (20, 24)).on("tail2").set(dens=0.7)
        m.add(p if abs(d[1]) < 1e-6 else both(p))

    # mane: two collars of dyed locks, long and heavy, the rear one under the first slate
    dyed = fur("#9a8f8c", tip=1.18, root=0.40, team=1.0, vary=0.35, calm=0.45)
    rnd = np.random.default_rng(3)
    n = 0
    first = {}
    for x0, ry, rz, z0, L, w, cnt, bn in ((0.80, 0.335, 0.325, 0.955, 0.42, 0.150, 7, "mane"), (0.70, 0.405, 0.390, 0.965, 0.50, 0.170, 7, "mane"), (0.585, 0.465, 0.445, 0.985, 0.50, 0.175, 7, "mane")):
        for k in range(cnt):
            a = (k + (0.5 if x0 == 0.70 else 0.0)) * 0.385 + rnd.uniform(-0.05, 0.05) * (k > 0)
            o = v3(0.30, math.sin(a), math.cos(a))
            o /= np.linalg.norm(o)
            d = norm(v3(-0.80, math.sin(a) * 0.55, 0.50 * math.cos(a) - 0.50 * (a > 1.0) - 0.25)[None])[0]
            l = L * rnd.uniform(0.82, 1.18) * (1 if a > 1.1 else {0.80: 0.95, 0.70: 0.72}.get(x0, 0.0))
            if l == 0:      # there the first slate lies
                continue
            p0 = c.onto(v3(x0, (ry + 0.1) * math.sin(a), z0 + (rz + 0.1) * math.cos(a))[None], 0.0, 5)[0] - d * 0.05
            q = lock([p0, p0 + d * l * 0.4 + o * 0.055, p0 + d * l * 0.75 + o * 0.045, p0 + d * l + v3(0, 0, -0.05)], w * rnd.uniform(0.85, 1.15), o, 0.34, dyed, (4, 5), (30, 34), seed=n, root=0.75).on(bn).set(dens=0.85, ghost=True)
            n += 1
            m.add(q if a == 0 else both(q))
    for x0, y0, z0, L, w in ((0.82, 0.05, 0.56, 0.24, 0.12), (0.74, 0.14, 0.55, 0.28, 0.13), (0.68, 0.06, 0.52, 0.30, 0.14)):      # beard
        p0 = c.onto(v3(x0, y0, z0 - 0.05)[None], 0.0, 5)[0] + (0, 0, 0.03)
        m.add(both(lock([p0, p0 + v3(-0.05, 0.02, -L * 0.5), p0 + v3(-0.12, 0.03, -L)], w, (0.5, 0.8, 0), 0.4, dyed, (4, 4), (28, 28), seed=n).on("mane").set(dens=0.8, ghost=True)))
        n += 1

    # the flag: a rib for a pole, lashed to the broken spike
    pole = bone("#cdb98c", "#5b4028", "#efe2bd", 0.9, 0.55)
    m.add(limb([(-0.20, 0.03, 1.32), (-0.155, 0.0, 1.62), (-0.17, 0, 1.95), (-0.26, 0, 2.24)], [0.034, 0.030, 0.027, 0.010], (6, 6), (24, 60), pole, bump=lambda u, v: 0.004 * np.sin(v * 40)).on("slate2").set(dens=0.7))
    names = ("flag", "flag2", "flag3")

    def ragged(c_):
        q = c_.q
        n_ = c_.noise(0.14, 3, 61)
        a = np.tile(np.array((0.74, 0.72, 0.72), np.float32), (c_.n, 1)) * (0.72 + 0.45 * n_)[:, None]
        d = plain(c_, a, 0.9, edgy=0.4, dirt=0.8)
        d["team"][:] = 1.0
        # the pack's sign, burnt in: three claw marks
        for i in (-1, 0, 1):
            u, v = c_.P[:, 0] + 0.47, c_.P[:, 2] - 1.945
            e = np.abs(u + 0.35 * v - 0.085 * i + 0.25 * v * v)
            k = step(0.026, 0.016, e + 0.10 * np.clip(np.abs(v) - 0.05, 0, 1)) * step(0.135, 0.12, np.abs(v))
            d["col"] = mix(d["col"], np.tile(rgb("#e9dcc0"), (c_.n, 1)), k * 0.95)
            d["team"] *= 1 - k
        return d

    def cloth(u, v):
        # u from top to bottom, v away from the pole
        x = -0.165 - 0.78 * v - 0.02 * u
        tear = 0.05 * np.sin(v * 17) * v + 0.035 * np.sin(v * 41 + 1) * v
        top = 2.13 - 0.10 * v + 0.02 * np.sin(v * 9)
        low = 1.72 + 0.13 * v + tear
        z = top + (low - top) * u
        x = x + 0.10 * np.sin(u * 9.5) * v ** 3
        return np.stack([x, 0.045 * np.sin(v * 7.5 + 0.8 * u) * np.minimum(v * 3, 1), z], -1)

    def cloth_bones(P):
        t = np.clip((-0.165 - P[:, 0]) / 0.78, 0, 1) * 3 - 0.5
        W = np.stack([np.clip(1 - np.abs(t - i), 0, 1) for i in range(3)], 1)
        W[t < 0, 0], W[t > 2, 2] = 1, 1
        W /= W.sum(1, keepdims=True)
        return {b_: W[:, i] for i, b_ in enumerate(names)}
    flag = sheet(cloth, (4, 9), (50, 80), 0.014, ragged, bump=lambda u, v: 0.006 * np.sin(v * 30 + 4 * u) * v)
    flag.bone = cloth_bones
    m.add(flag.set(ghost=True, dens=0.9))
    for z in (1.50, 2.10, 1.76):
        x = float(np.interp(z, (1.32, 1.62, 1.95, 2.24), (-0.20, -0.155, -0.17, -0.26)))
        from shapes import around
        P, O = around(z, 0.040, 0.040, 8, x)
        m.add(strap(P, O, 0.055, 0.012, hide("#5b3a22", 0.8), True, 8, 40).on("slate2").set(dens=0.6))
    rhino_moves.clips(m)
    m.build(textures)
