"""The Ore Beetle: a miner. Rust-red wing cases full of glowing ore dust, behind a head that is one great iron shovel."""
import math

import numpy as np

import ore_beetle_moves
from beasts_kit import Clay, bone, fur, hide, horn, iris, lock, v3
from model import Model
from paint import mix, noise, plain, raw, rgb, steel, step
from shapes import ball, block, both, limb, norm, plate, spline

RUST, EMBER, DARK, IRON = rgb("#a8481a"), rgb("#e2782a"), rgb("#2a1a16"), rgb("#7c8792")
EYE, LOOK = v3(0.245, 0.150, 0.330), v3(0.45, 0.80, 0.45)


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


LEGS = ((0.115, 0.235, 0.165), (-0.06, -0.075, 0.180), (-0.235, -0.360, 0.160))      # hip x, foot x, hip y


def body():
    """What is under the shell."""
    c = Clay(0.006)
    f = (-1, 0, -0.2)
    c.tube([(0.14, 0, 0.26), (-0.05, 0, 0.25), (-0.26, 0, 0.23), (-0.43, 0, 0.20)], [(0.15, 0.10), (0.205, 0.12), (0.19, 0.105), (0.07, 0.05)], bone="body", flow=f, tag="trunk")
    c.tube([(0.12, 0, 0.28), (0.24, 0, 0.28)], [(0.13, 0.11), (0.125, 0.10)], k=0.03, bone="head", flow=f, tag="head")
    for i, (x, fx, y) in enumerate(LEGS):
        c.tube([(x, y * 0.7, 0.22), (x + (fx - x) * 0.3, y + 0.055, 0.25)], [0.050, 0.046], k=0.025, bone=f"hip{i}.L", flow=(0, 1, 0), sides=True, tag=f"limb{i}")
        c.tube([(x + (fx - x) * 0.3, y + 0.05, 0.25), (x + (fx - x) * 0.55, y + 0.125, 0.285)], [0.044, 0.036], k=0.015, bone=f"hip{i}.L", flow=(0, 1, 0), sides=True, tag=f"limb{i}")
        c.tube([(x + (fx - x) * 0.55, y + 0.125, 0.285), (x + (fx - x) * 0.8, y + 0.185, 0.15), (fx, y + 0.205, 0.055)], [0.042, 0.036, 0.024], k=0.012, bone=f"knee{i}.L", flow=(0, 0, -1), sides=True, tag=f"limb{i}")
    return c.fire()


def shell():
    """One wing case; the other is its mirror. Ridges run back from the shoulder and end in knobs."""
    def fn(u, v):
        # u from the seam outward and down, v from the shoulder to the tail
        a = u * (1.62 - 0.62 * (1 - np.clip(v / 0.30, 0, 1)) ** 2)      # cut away over the forelegs
        w = 0.292 * np.sin(np.pi * np.clip(0.30 + 0.70 * v, 0, 1)) ** 0.55 * (1 - 0.12 * v)
        h = 0.300 * np.sin(np.pi * np.clip(0.26 + 0.66 * v, 0, 1)) ** 0.62
        x = 0.075 - 0.585 * v - 0.03 * np.sin(a) * (1 - v)
        y = 0.006 + w * np.sin(a) ** 0.92
        z = 0.235 + h * np.cos(np.minimum(a, 1.5)) ** 0.85 - 0.045 * np.clip(a - 1.2, 0, 1)
        return np.stack([x, y, z], -1)
    return fn


def ore_beetle(textures=True):
    m = Model("ore_beetle", "beasts", size=1024)
    b = m.bone
    b("body", (-0.05, 0, 0.25))
    b("case.L", (0.06, 0.03, 0.44), "body")
    b("load", (-0.18, 0, 0.36), "body")
    b("head", (0.16, 0, 0.27), "body")
    b("jaw.L", (0.33, 0.125, 0.17), "head")
    b("feel.L", (0.31, 0.07, 0.41), "head")
    b("tip", (0.60, 0, 0.12), "head")
    for i, (x, fx, y) in enumerate(LEGS):
        b(f"hip{i}.L", (x, y * 0.7, 0.225), "body")
        b(f"knee{i}.L", (x + (fx - x) * 0.55, y + 0.125, 0.285), f"hip{i}.L")
        b(f"foot{i}.L", (fx, y + 0.205, 0.0), f"knee{i}.L")

    c = body()

    def chitin(c_):
        P = fold(c_.P)
        n = c_.noise(0.10, 3, 21)
        a = mix(np.tile(rgb("#33201c"), (c_.n, 1)), np.tile(rgb("#6a3a26"), (c_.n, 1)), np.clip(0.2 + 0.9 * (n - 0.3) + 0.35 * step(0.2, 0.30, P[:, 2]), 0, 1))
        rings = np.abs(np.sin(P[:, 0] * 52)) * step(0.20, 0.17, P[:, 2]) * step(0.16, 0.10, P[:, 1])
        d = plain(c_, a, 0.34 + 0.2 * (n - 0.5), 0.0, 0.0, edge="#c98a5a", edgy=0.6, dirt=0.6)
        d["h"] += 0.004 * rings + 0.0012 * c_.noise(0.015, 2, 22)
        return d
    m.add(both(c.part(1500, [chitin], None, lambda P, N: 0.004 * np.maximum(0, np.sin(P[:, 2] * 70)) * step(0.22, 0.30, np.abs(P[:, 1])), off=0.0, regions=c.cuts)))
    claw = bone("#d9c79e", "#3a2418", "#f6ebcf", 0.10, 0.4, cracks=0.3)
    for i, (x, fx, y) in enumerate(LEGS):
        a = v3(fx, y + 0.205, 0.065)
        m.add(both(horn([a, a + v3(0.012, 0.022, -0.030), a + v3(0.030, 0.030, -0.064)], 0.026, claw, (6, 4), (16, 18), blunt=1.8).on(f"knee{i}.L")))
        k = v3(x + (fx - x) * 0.55, y + 0.125, 0.300)
        m.add(both(horn([k - (0, 0.01, 0.015), k + (-0.012, 0.022, 0.025), k + (-0.035, 0.030, 0.055)], 0.022, claw, (5, 3), (14, 14)).on(f"knee{i}.L")))

    # wing cases
    fn = shell()
    pits = [(0.62, 0.24, 0.040), (0.66, 0.43, 0.050), (0.62, 0.62, 0.044), (0.50, 0.80, 0.032), (0.30, 0.36, 0.024), (0.28, 0.56, 0.028)]
    at = [fn(np.array([u]), np.array([v]))[0] for u, v, _ in pits]

    def ridges(u, v):
        s = np.abs(np.sin(u * math.pi * 4.0)) ** 0.7
        h = 0.012 * s * np.sin(np.pi * np.clip(v * 1.05, 0, 1)) ** 0.5
        P = fn(u, v)
        for p, (_, _, r) in zip(at, pits):
            d = np.linalg.norm(P - p, axis=-1)
            h = h + 0.014 * np.exp(-((d - r * 1.12) / 0.011) ** 2) - 0.012 * (1 / (1 + np.exp((d - r * 0.9) / 0.003)))
        return h

    def lacquer(c_):
        P = fold(c_.P)
        n = c_.noise(0.12, 3, 31)
        f = c_.noise(0.02, 2, 32)
        v = np.clip((0.075 - P[:, 0]) / 0.585, 0, 1)
        a = mix(np.tile(EMBER, (c_.n, 1)), np.tile(RUST, (c_.n, 1)), np.clip(0.15 + 0.9 * v + 0.5 * (n - 0.5), 0, 1))
        a = mix(a, np.tile(DARK, (c_.n, 1)), np.clip(step(0.30, 0.22, P[:, 2] + 0.04 * (n - 0.5)) * 0.8 + step(0.80, 0.98, v) * 0.6, 0, 1))
        spots = step(0.66, 0.72, c_.noise(0.055, 2, 33))
        a = mix(a, np.tile(rgb("#5d210e"), (c_.n, 1)), spots * 0.55)
        a = mix(a, np.tile(DARK, (c_.n, 1)), step(0.022, 0.010, P[:, 1]) * 0.8)
        d = plain(c_, a, 0.30 + 0.25 * (n - 0.5) + 0.1 * (f - 0.5), 0.0, 0.45, edge="#ffc27a", edgy=0.6, dirt=0.5, seamy=0.8)
        for p, (_, _, r) in zip(at, pits):
            e = np.sqrt(np.maximum(((P - p) ** 2).sum(1) - 0.012 ** 2 * step(r * 1.6, r, np.linalg.norm(P - p, axis=1)), 0))
            deep = step(r * 0.98, r * 0.80, e)
            gem = c_.noise(0.022, 2, 35)
            heat = np.clip(1.25 - e / r + 0.7 * (gem - 0.5), 0, 1)
            glow = mix(np.tile(rgb("#d8480a"), (c_.n, 1)), np.tile(rgb("#ffe08a"), (c_.n, 1)), step(0.35, 1.0, heat))
            d["col"] = mix(d["col"], np.tile(rgb("#3a140a"), (c_.n, 1)), step(r * 1.35, r * 1.05, e) * 0.6)
            d["col"] = mix(d["col"], glow, deep)
            d["emit"] = np.maximum(d["emit"], deep * 0.9).astype(np.float32)
        behind = c_.q[:, 2] < -0.5
        d["emit"][behind] = 0
        d["col"][behind] = DARK
        return d
    from shapes import sheet
    case = sheet(fn, (10, 13), (110, 130), 0.020, lacquer, bump=ridges).set(reach=0.045, dens=1.1)
    m.add(both(case.on("case.L")))
    # what it has eaten, lying in the pits
    def ember(c_):
        gem = c_.noise(0.020, 2, 35)
        up = np.clip(0.55 + 0.5 * c_.N[:, 2] + 0.9 * (gem - 0.5), 0, 1)
        d = plain(c_, mix(np.tile(rgb("#cf3f06"), (c_.n, 1)), np.tile(rgb("#ffdc78"), (c_.n, 1)), step(0.35, 1.0, up)), 0.2, dirt=0.0, edgy=0.2)
        d["emit"][:] = 0.9
        return d
    for p, (_, _, r) in zip(at, pits):
        m.add(both(ball(1.0, 8, 24, ember).scale(r * 0.86, r * 0.86, r * 0.80).move(*(p + (0, -0.004, -0.006))).on("case.L").set(dens=1.2, ghost=True)))

    # thorns on the shoulders and along the side
    th = bone("#c56a30", "#4a1c0e", "#ffd9a0", 0.12, 0.35, cracks=0.3)
    for u, v, h in ((0.60, 0.08, 0.10), (0.86, 0.34, 0.085), (0.86, 0.56, 0.075), (0.80, 0.76, 0.060)):
        p = fn(np.array([u]), np.array([v]))[0]
        q = fn(np.array([u + 0.03]), np.array([v]))[0] - fn(np.array([u - 0.03]), np.array([v]))[0]
        w = fn(np.array([u]), np.array([v + 0.03]))[0] - fn(np.array([u]), np.array([v - 0.03]))[0]
        o = norm(np.cross(q, w)[None])[0]
        o = o if o[1] > 0 else -o
        m.add(both(horn([p - o * 0.02, p + o * h * 0.6 + (-0.01, 0, 0.012), p + o * h + (-0.045, 0, 0.035)], 0.026, th, (5, 4), (16, 20)).on("case.L")))

    # collar in the owner's colour: a lacquered yoke
    def yoke(c_):
        d = steel("#9c9c9c", team=1.0, trim=0.018, trim_col="#7a4a20", rough=0.38, wear=0.6)(c_)
        return d
    o = [(-0.215, -0.02), (-0.20, 0.085), (-0.10, 0.135), (0, 0.115), (0.10, 0.135), (0.20, 0.085), (0.215, -0.02), (0.13, -0.065), (0, -0.040), (-0.13, -0.065)]
    m.add(plate(o, 0.026, rx=0.165, bulge=0.018, corner=0.03, rim=0.010, lo=0.075, hi=0.010, skin=yoke).face((0.52, 0, 0.85), (-0.85, 0, 0.52), (0.150, 0, 0.440)).on("body").set(dens=1.2))

    # the head: skull, then the shovel
    m.add(block([(0.17, 0.13, 0.20), (0.17, 0.125, 0.36), (0.20, 0.05, 0.425), (0.290, 0.140, 0.335), (0.300, 0.150, 0.19), (0.315, 0.05, 0.405), (0.28, 0.10, 0.14)], 0.022, chitin, both=True).on("head"))

    def iron(c_):
        P = fold(c_.P)
        n = c_.noise(0.08, 3, 41)
        d = steel("#59626d", wear=0.8, rough=0.36)(c_)
        rust = step(0.55, 0.72, c_.noise(0.09, 3, 42)) * step(0.30, 0.16, P[:, 2] + 0.05 * (n - 0.5)) * 0
        blade = step(0.135, 0.085, P[:, 2] + 0.10 * (0.52 - P[:, 0]))
        d["col"] = mix(d["col"], np.tile(rgb("#dfe5e8"), (c_.n, 1)), blade * 0.75)      # worn bright at the edge
        d["metal"] = np.maximum(d["metal"], 0.8 * blade).astype(np.float32)
        gouge = step(0.76, 0.82, noise(np.column_stack([P[:, 0] * 0.3 + P[:, 2] * 0.3, P[:, 1], P[:, 1] * 0]), 0.012, 2, 43)) * step(0.28, 0.12, P[:, 2])
        d["h"] -= 0.004 * gouge
        d["col"] = mix(d["col"], np.tile(rgb("#4a4038"), (c_.n, 1)), gouge * 0.5)
        mud = step(0.45, 0.65, n) * step(0.20, 0.10, P[:, 2]) * 0.35
        d["col"] = mix(d["col"], np.tile(rgb("#6a4a30"), (c_.n, 1)), mud)
        return d

    def scoop(u, v):
        # u across, v from the brow down to the cutting edge
        a = (u - 0.5) * 2
        half = 0.135 + 0.095 * v ** 1.2
        y = -a * half
        x = 0.385 - 0.055 * np.sin(v * math.pi) + 0.120 * v ** 2.2 - 0.075 * np.abs(a) ** 2.2 * (1 - 0.6 * v)
        z = 0.440 - 0.375 * v ** 0.92 - 0.030 * np.abs(a) ** 2 * (1 - v)
        return np.stack([x, y, z], -1)
    s = sheet(scoop, (9, 9), (140, 90), 0.034, iron, bump=lambda u, v: 0.016 * np.exp(-(np.abs(u - 0.5) / 0.05) ** 4) * (v < 0.8) + 0.014 * np.exp(-((v - 0.06) / 0.05) ** 4) + 0.012 * np.exp(-((np.abs(u - 0.5) - 0.46) / 0.035) ** 4) + 0.012 * (v > 0.80)).set(reach=0.035, dens=1.2)
    m.add(s.on("head"))
    fang = steel("#a9b2ba", wear=0.7, rough=0.30)
    for y in (0.0, 0.092, 0.180):      # teeth, bolted on
        at = scoop(np.array([0.5 - y / 0.46]), np.array([0.93]))[0]
        t = block([(0, -0.030, -0.012), (0, 0.030, -0.012), (0, -0.030, 0.026), (0, 0.030, 0.026), (0.050, -0.024, -0.010), (0.050, 0.024, -0.010), (0.050, -0.022, 0.014), (0.050, 0.022, 0.014), (0.092, -0.012, -0.016), (0.092, 0.012, -0.016)], 0.006, fang)
        t.rot("y", 16).rot("z", y * 60).move(*(at + (-0.012, 0, 0.006))).on("head").set(dens=1.1)
        m.add(t if y == 0 else both(t))
    for y in (0.055, 0.135):
        from shapes import rivet
        s.add(both(rivet((0.385 - 0.3 * y ** 1.5, y, 0.410), (0.9, 0.1, 0.35), 0.013, 0.010, raw("#b9c2c8")))[0], lo=False)
    m.add(horn([(0.365, 0, 0.38), (0.460, 0, 0.44), (0.505, 0, 0.55)], 0.040, bone("#aab3ba", "#59626b", "#eef2f4", 0.22, 0.35, cracks=0.6), (7, 5), (24, 30), rings=0.003).on("head"))
    # pincers either side
    tusk = bone("#e3d3ab", "#5a3a28", "#fff8e0", 0.34, 0.4)
    m.add(both(horn([(0.30, 0.150, 0.150), (0.42, 0.275, 0.130), (0.56, 0.265, 0.085), (0.635, 0.165, 0.055)], 0.042, tusk, (7, 7), (26, 44), rings=0.004).on("jaw.L").set(dens=1.1)))
    m.add(both(ball(0.044, 8, 28, iris(EYE, LOOK, 0.044, "#fff6c0", "#ff9a1c", slit=0.0001, ring=0.80)).move(*EYE).on("head").set(dens=2.2, ghost=True)))
    path = [(0.30, 0.06, 0.415), (0.36, 0.115, 0.530), (0.46, 0.185, 0.565), (0.53, 0.225, 0.520)]
    m.add(both(limb(path, [0.014, 0.012, 0.010, 0.016], (4, 6), (12, 40), hide("#3a2018", 0.6), bump=lambda u, v: 0.0025 * np.sin(v * 60)).on("feel.L").set(dens=0.7)))
    ore_beetle_moves.clips(m)
    m.build(textures)
