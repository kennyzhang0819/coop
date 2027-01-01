"""The Bone Altar: where claws get their edge. The skull of the largest of them all is the forge, its jaws hold the fire; before it a mole
sits at the grindstone. He sees next to nothing, wears two lenses on a wire for it, and his work is the best there is."""
import math

import bone_altar_moves
from beasts_brush import flames, furrows, tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, glow, ivory, low, ring_of, rock, wood
from brush import *

WHEEL = np.array((1.02, -0.30, 0.50))
MOLE = np.array((0.98, 0.42, 0.14))      # he looks at the wheel, to -y


def bone_altar(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import ball, limb, loft
    m = Facing("bone_altar", "beasts")
    b = m.bone
    b("base", (0, 0, 0))
    b("skull", (-0.60, 0, 0.60), "base")
    b("horn.L", (-0.50, 0.50, 1.62), "skull")
    b("jaw", (-0.60, 0, 0.20), "base")
    for i, (x, y) in enumerate(((0.02, 0.0), (-0.16, 0.20), (-0.14, -0.20), (0.24, 0.06))):
        b(f"fire{i}", (x, y, 0.22), "base")
    b("strip.L", (-0.55, 1.18, 1.95), "horn.L")
    b("wheel", tuple(WHEEL), "base")
    b("spark", tuple(WHEEL + (0.05, 0.08, 0.285)), "base")      # the game draws sparks and embers at these two
    b("glow", (-0.02, 0, 0.42), "base")
    b("mole", tuple(MOLE), "base")
    b("mhead", tuple(MOLE + (0, -0.05, 0.50)), "mole")
    b("lens", tuple(MOLE + (0, -0.20, 0.60)), "mhead")
    b("armA", tuple(MOLE + (0.17, -0.06, 0.38)), "mole")
    b("armB", tuple(MOLE + (-0.17, -0.06, 0.38)), "mole")
    b("apron", tuple(MOLE + (0, -0.20, 0.30)), "mole")
    b("tip", (0.4, 0, 1.0), "base")

    # a step of slabs, stones behind
    c = Clay(0.020)
    for k, (x, y, sx, sy, h) in enumerate(((0.98, 0.34, 0.42, 0.40, 0.13), (0.42, 0.74, 0.44, 0.38, 0.16), (-0.30, 1.00, 0.46, 0.36, 0.20), (-0.95, 0.78, 0.42, 0.42, 0.30), (-1.22, 0.24, 0.30, 0.32, 0.42), (0.52, 0.18, 0.34, 0.34, 0.11), (-0.30, 0.34, 0.52, 0.42, 0.12))):
        c.stone((x, y, h * 0.25), (sx, sy, h), 70 + k, k=0.014, bone="base", tag="s", sides=True)
    c.fire()
    m.add(both(c.part(1300, [rock(3)], off=0.004, regions=c.cuts).warp(low)))

    # the skull
    h = Clay(0.014)
    f = (-1, 0, 0)
    h.ball((-0.52, 0, 1.28), (0.56, 0.52, 0.46), k=0.05, bone="skull", flow=f, tag="k")
    h.tube([(-0.30, 0, 1.20), (0.15, 0, 1.10), (0.50, 0, 0.98), (0.78, 0, 0.90)], [(0.44, 0.34), (0.34, 0.25), (0.28, 0.19), (0.20, 0.14)], k=0.06, bone="skull", flow=f, tag="k")
    h.tube([(0.20, 0.30, 1.38), (-0.06, 0.44, 1.50), (-0.34, 0.50, 1.55)], [(0.07, 0.07), (0.10, 0.09), (0.09, 0.08)], k=0.05, bone="skull", flow=f, tag="k", sides=True)      # brow
    h.tube([(0.30, 0.30, 0.98), (-0.05, 0.52, 1.02), (-0.50, 0.58, 1.05)], [(0.07, 0.07), (0.075, 0.085), (0.07, 0.07)], k=0.04, bone="skull", flow=f, tag="k", sides=True)      # cheek
    h.tube([(-0.60, 0.42, 1.10), (-0.66, 0.46, 0.70), (-0.60, 0.46, 0.34)], [(0.16, 0.10), (0.13, 0.09), (0.15, 0.09)], k=0.05, bone="skull", flow=(0, 0, -1), tag="k", sides=True)
    h.ball((0.10, 0.42, 1.25), (0.19, 0.17, 0.155), k=0.03, bone="skull", cut=True, sides=True)
    h.ball((0.72, 0.085, 1.00), (0.12, 0.055, 0.060), k=0.02, bone="skull", cut=True, sides=True)
    h.tube([(-0.50, 0, 0.78), (0.10, 0, 0.72), (0.90, 0, 0.66)], [(0.36, 0.24), (0.26, 0.17), (0.16, 0.10)], k=0.03, bone="skull", cut=True)
    h.fire()

    def old(t):
        q = t.P * np.where(t.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        x, y, z = q.T
        T = lambda k: tile(k, t.n)
        n = paint.noise(t.P, 0.35, 2, 5)
        a = mix(T("#857866"), T("#aea28c"), step(-0.05, 0.15, t.N[:, 2] + 0.4 * (n - 0.5)))
        a = mix(a, T("#c8bfaa"), step(0.55, 0.66, t.N[:, 2] + 0.2 * (n - 0.5)))
        eye = np.linalg.norm((q - (0.10, 0.40, 1.25)) / (0.19, 0.20, 0.155), axis=1)
        nose = np.linalg.norm((q - (0.72, 0.085, 1.00)) / (0.12, 0.06, 0.06), axis=1)
        a = mix(a, T("#2c201c"), np.maximum(step(1.10, 0.95, eye), step(1.25, 1.0, nose)))
        mouth = step(0.86, 0.72, z) * step(0.42, 0.34, y) * step(0.02, -0.1, t.N[:, 2]) * (x < 0.9)
        a = mix(a, T("#5c3424"), mouth)
        ember = mouth * step(0.35, -0.1, np.abs(x - 0.05) - 0.2)
        a = mix(a, T("#b4581e"), ember * 0.8)
        crack = np.abs(y - 0.16 - 0.10 * np.sin(x * 9) - 0.3 * (x + 0.5)) + 9 * (z < 1.3) + 9 * (x > -0.1)
        a = mix(a, T("#4a3a2e"), step(0.016, 0.008, crack))
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.8)
        d["emit"] = (0.35 * ember).astype(np.float32)
        return d
    m.add(both(h.part(1500, [old], off=0.004, regions=h.cuts)))
    R = [(-0.52, 0.40, 1.58), (-0.72, 0.78, 1.86), (-0.66, 1.16, 1.96), (-0.28, 1.34, 1.76), (0.02, 1.26, 1.44), (0.10, 1.02, 1.36)]
    m.add(both(horn(R, 0.185, ivory(2.1, "#3a2e28"), (10, 15), (36, 130), rings=0.010, blunt=1.9).on("horn.L").set(dens=0.8)))
    # teeth above, the lower jaw with its own
    for x, y, l in ((0.74, 0.13, 0.30), (0.56, 0.20, 0.17), (0.38, 0.25, 0.19), (0.20, 0.29, 0.16), (0.02, 0.33, 0.14)):
        m.add(both(horn([(x, y, 0.84), (x + 0.02, y * 1.06, 0.84 - l * 0.55), (x - 0.02, y, 0.84 - l)], 0.056 if l > 0.25 else 0.046, ivory(l, tip="#d8ccb0"), (6, 4), (22, 24)).on("skull")))
    J = [(-0.58, 0.46, 0.30), (-0.16, 0.42, 0.17), (0.36, 0.28, 0.16), (0.70, 0.10, 0.20)]
    m.add(both(limb(J, [(0.09, 0.13), (0.085, 0.11), (0.08, 0.10), (0.07, 0.09)], (8, 8), (30, 60), lambda t: paint.plain(t, mix(tile("#7c6c56", t.n), tile("#b5a68a", t.n), step(0.0, 0.25, t.N[:, 2])), 0.9, 0.0, 0.0, edgy=0.8)).on("jaw")))
    for x, y, l in ((0.66, 0.13, 0.26), (0.46, 0.23, 0.13), (0.26, 0.31, 0.13)):
        m.add(both(horn([(x, y, 0.22), (x + 0.03, y * 1.05, 0.22 + l * 0.55), (x, y * 0.95, 0.22 + l)], 0.048, ivory(l), (6, 4), (22, 24)).on("jaw")))

    # the fire between them
    def coals(t):
        n = paint.noise(t.P, 0.13, 1, 8)
        a = mix(tile("#2c1a16", t.n), tile("#c4561a", t.n), step(0.48, 0.56, n))
        a = mix(a, tile("#ffcf7a", t.n), step(0.64, 0.70, n))
        d = paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.2)
        d["emit"] = (0.9 * step(0.48, 0.60, n)).astype(np.float32)
        return d
    m.add(globe((0.46, 0.30, 0.15), (14, 7), (70, 40), coals).move(0.0, 0, 0.17).on("base").set(ghost=True, dens=1.3))
    for i, (x, y, l, w) in enumerate(((0.02, 0.0, 0.50, 0.30), (-0.16, 0.20, 0.40, 0.24), (-0.14, -0.20, 0.42, 0.24), (0.24, 0.06, 0.32, 0.20))):
        m.add(flames([((x, y + 1e-4, 0.20), (0.05, 0, 1), l, w, (1, 0.2 * (-1) ** i, 0.1), f"fire{i}")], glow(), "fire", hook=-0.10, side=0)[0])

    # the owner's: a strip from each horn, a cord of fangs between them
    def strip(u, v):
        w = 0.085 + 0.02 * v
        cut = 0.08 * np.abs((u - 0.5) * 2) * step(0.85, 1.0, v)
        return np.stack([-0.62 + (u - 0.5) * 2 * w + 0.03 * np.sin(v * 6), 1.22 + 0.13 + 0.03 * np.sin(v * 4), 2.02 - 0.86 * v - cut], -1)
    m.add(both(sheet(strip, (2, 8), (24, 80), 0.014, dyed(0.17)).on("strip.L").set(ghost=True)))
    RUN = np.array([(0.16, 0, 1.46), (-0.10, 0, 1.66), (-0.42, 0, 1.76), (-0.76, 0, 1.68), (-1.02, 0, 1.44), (-1.14, 0, 1.10), (-1.19, 0, 0.70)])

    def runner(u, v):
        """Laid over the crown and down behind, two bands of cream along its edges."""
        p = spline(RUN, v)
        w = 0.185 + 0.045 * v
        y = (u - 0.5) * 2 * w
        q = np.stack([p[..., 0], y, p[..., 2] - 0.35 * y ** 2], -1)
        on = h.onto(q.reshape(-1, 3), 0.052, 6).reshape(q.shape)
        k = step(0.82, 0.60, v)[..., None]
        on[..., 1] = y
        cut = 0.10 * np.abs((u - 0.5) * 2) * step(0.9, 1.0, v)
        q = q * (1 - k) + on * k
        q[..., 2] -= cut
        return q

    def hemmed(t):
        d = dyed()(t)
        y = np.abs(t.P[:, 1])
        k = step(0.135, 0.142, y) * step(0.168, 0.161, y) * (t.q[:, 2] > -0.5)
        d["col"] = mix(d["col"], tile("#c9b88f", t.n), k).astype(np.float32)
        d["team"] = (1 - k).astype(np.float32)
        return d
    m.add(sheet(lambda u, v: runner(1 - u, v), (6, 11), (60, 130), 0.016, hemmed).on("skull").set(ghost=True))
    cord = spline(np.array([(-0.52, -0.95, 1.99), (-0.30, -0.52, 1.72), (-0.16, 0, 1.64), (-0.30, 0.52, 1.72), (-0.52, 0.95, 1.99)]), np.linspace(0, 1, 11))
    m.add(limb(cord, [0.016] * 11, (4, 14), (12, 90), wood()).on("skull"))
    for k, t in enumerate((0.14, 0.26, 0.38, 0.5, 0.62, 0.74, 0.86)):
        p = spline(cord, np.array([t]))[0]
        l = (0.13, 0.17, 0.14, 0.20, 0.14, 0.17, 0.13)[k]
        m.add(horn([p + (0, 0, 0.01), p + (0.03, 0, -l * 0.5), p + (0.01, 0, -l)], 0.032, ivory(l, "#7a6a54"), (5, 4), (18, 20)).on("skull"))

    # the grindstone on its trestle
    def grit(t):
        q = t.P - WHEEL
        r = np.hypot(q[:, 0], q[:, 2])
        a = mix(tile("#5d554c", t.n), tile("#8a8072", t.n), step(0.20, 0.24, r))
        a = mix(a, tile("#4a3222", t.n), step(0.075, 0.060, r))
        a = mix(a, a * 0.7, step(0.02, 0.01, np.abs(np.sin(np.arctan2(q[:, 2], q[:, 0]) * 1.5)) * r) * step(0.07, 0.09, r))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.8)

    def disc(u, v):
        pr = np.array([(0.004, -0.075), (0.24, -0.075), (0.285, -0.055), (0.285, 0.055), (0.24, 0.075), (0.004, 0.075)])
        k = np.linspace(0, 1, len(pr))
        r, y = np.interp(v, k, pr[:, 0]), np.interp(v, k, pr[:, 1])
        a = 2 * np.pi * u
        return WHEEL + np.stack([r * np.sin(a), y, r * np.cos(a)], -1)
    m.add(loft(disc, (16, 6), (90, 60), grit).on("wheel").set(soft=35, dens=1.2, ghost=True))
    m.add(limb([WHEEL + (0, -0.17, 0), WHEEL + (0, 0.16, 0)], [0.030, 0.030], (6, 2), (20, 20), wood()).on("wheel"), limb([WHEEL + (0, -0.16, 0), WHEEL + (0.11, -0.17, 0), WHEEL + (0.11, -0.25, 0)], [0.020, 0.020, 0.024], (5, 3), (16, 20), wood()).on("wheel"))
    for y in (-0.125, 0.125):
        for x in (-0.20, 0.20):
            m.add(horn([WHEEL + (x, y * 1.35, -0.50), WHEEL + (x * 0.55, y, -0.20), WHEEL + (-x * 0.15, y, 0.05)], 0.036, ivory(0.55), (6, 4), (20, 26), blunt=5.0).on("base"))

    # the mole
    M = lambda *p: MOLE + np.array(p)

    def fur(t):
        up = t.N[:, 2] + 0.18 * np.sin(t.P[:, 0] * 31 + 5 * np.sin(t.P[:, 2] * 23))
        a = mix(tile("#2e2420", t.n), tile("#4e3d32", t.n), step(-0.05, 0.10, up))
        a = mix(a, tile("#6e5a48", t.n), step(0.62, 0.72, up))
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.3)
    skin = lambda t: paint.plain(t, mix(tile("#8a5a4c", t.n), tile("#b98874", t.n), step(-0.1, 0.25, t.N[:, 2])), 0.85, 0.0, 0.0, edgy=0.4)
    m.add(globe((0.235, 0.225, 0.285), (13, 9), (44, 34), fur).move(*M(0, 0.02, 0.27)).on("mole").set(ghost=True))
    m.add(globe((0.165, 0.185, 0.150), (12, 8), (44, 30), fur).move(*M(0, -0.08, 0.60)).on("mhead").set(ghost=True, dens=1.3))
    m.add(horn([M(0, -0.18, 0.60), M(0, -0.32, 0.570), M(0, -0.40, 0.575)], 0.085, skin, (8, 5), (28, 30), blunt=3.0).on("mhead").set(ghost=True, dens=1.3))
    for k in range(7):      # the star he smells with
        a = 2 * math.pi * k / 7
        o = np.array((math.cos(a), -0.35, math.sin(a)))
        m.add(horn([M(0, -0.385, 0.575) + o * 0.018, M(0, -0.385, 0.575) + o * 0.065], 0.020, skin, (4, 3), (12, 10), blunt=4.0).on("mhead"))
    brass = lambda t: paint.plain(t, mix(tile("#5a4020", t.n), tile("#94703a", t.n), step(0.0, 0.3, t.N[:, 2])), 0.6, 0.0, 0.0, edgy=0.7)

    def glass(t):
        q = t.P[:, 2] - MOLE[2] - 0.645
        a = mix(tile("#8a9a86", t.n), tile("#dfe4c8", t.n), step(-0.01, 0.02, q + 0.35 * (t.P[:, 0] - MOLE[0]) * 0.5))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.35
        return d
    for s in (1, -1):
        at = M(0.078 * s, -0.245, 0.645)
        m.add(globe((0.062, 0.022, 0.062), (10, 5), (30, 16), glass).move(*at).on("lens").set(ghost=True, dens=1.5), limb(ring_of(at, 0.064, 13, out=(0, 1, 0)), [0.014] * 13, (4, 12), (12, 60), brass, up=(0, 1, 0)).on("lens"))
        foot = M(0.12 * s, -0.16, 0.035)
        m.add(globe((0.075, 0.13, 0.050), (8, 5), (24, 16), skin).move(*foot).on("mole"))
    for bone, s, hand in (("armA", 1, (0.10, -0.40, 0.42)), ("armB", -1, (-0.08, -0.40, 0.46))):
        m.add(limb([M(0.17 * s, -0.04, 0.40), M(0.235 * s, -0.20, 0.36), M(*hand)], [0.070, 0.062, 0.050], (7, 5), (22, 26), fur).on(bone).set(ghost=True))
        hx = np.array(hand)
        m.add(globe((0.070, 0.062, 0.050), (8, 5), (24, 16), skin).move(*M(*hx)).on(bone))
        for k in (-1, 0, 1):
            m.add(horn([M(*hx) + (0.035 * k, -0.04, 0.0), M(*hx) + (0.045 * k, -0.09, 0.005), M(*hx) + (0.04 * k, -0.125, -0.015)], 0.018, ivory(0.1), (4, 3), (12, 12)).on(bone))
    m.add(horn([M(0.16, -0.42, 0.47), M(0.02, -0.46, 0.475), M(-0.16, -0.47, 0.45), M(-0.26, -0.46, 0.37)], 0.052, ivory(0.5, "#6a5a46"), (7, 7), (24, 40)).on("armA").set(dens=1.2))      # what he is at

    def apron(u, v):
        a = (u - 0.5) * 2 * 1.05
        r = np.interp(v, (0, 0.4, 1), (0.205, 0.262, 0.285))
        return M(0, 0.02, 0) + np.stack([np.sin(a) * r, -np.cos(a) * r, 0.44 - 0.37 * v + 0.0 * u], -1)
    m.add(sheet(lambda u, v: apron(1 - u, v), (7, 4), (50, 40), 0.012, dyed()).on("apron").set(ghost=True, dens=1.2))

    # work that waits, work that is done
    for k, (x, y, a, l) in enumerate(((0.62, -0.92, 20, 0.42), (0.50, -1.02, 48, 0.36), (0.74, -0.80, -8, 0.32), (0.30, 1.05, 110, 0.34))):
        t = math.radians(a)
        d = np.array((math.cos(t), math.sin(t), 0))
        p = np.array((x, y, 0.235))
        m.add(horn([p - d * l / 2, p + (0, 0, 0.03), p + d * l / 2 + (0, 0, 0.0)], 0.050, ivory(l), (6, 5), (22, 30)).on("base"))
    bone_altar_moves.clips(m)
    m.build(textures)
    return m
