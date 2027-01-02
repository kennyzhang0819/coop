"""The Hunger on the field: the maw of hunger.py on six black legs, made to be read from above and behind. What is in front burns; the crown
stands round the collar like rays, so that it is one shape from every side; the back runs out into a tail of spines. hero_size makes it larger,
and with its levels the second and the third crown come out (bones `crownB`, `crownC`: view/hunt/it.gd).
"""
import math

from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import brush
import hunger_it_moves
import paint
from beasts_brush import tile
from brush import *
from hunger import LIGHT, RED, Horns, V, chain, ember, horn_skin
from model import Model
from paint import lay
from people_kit import spline
from shapes import limb, loft, norm

N = 13
TILT = math.radians(34)      # the mouth looks up, or one would not see it from above
C = V(0.66, 0, 1.02)
A, U = V(math.cos(TILT), 0, math.sin(TILT)), V(-math.sin(TILT), 0, math.cos(TILT))
R = 0.50

#        place x, z      half wide, high     how far it is tipped up (degrees)
RINGS = (((-0.13, 0.49), (0.02, 0.02), 34), ((-0.02, 0.57), (0.26, 0.26), 34), ((0.24, 0.74), (0.33, 0.33), 34), ((0.50, 0.91), (0.42, 0.42), 34), ((0.66, 1.02), (0.51, 0.51), 34),
         ((0.74, 1.07), (0.60, 0.59), 34), ((0.60, 1.00), (0.69, 0.66), 32), ((0.34, 0.90), (0.66, 0.60), 24), ((-0.02, 0.85), (0.56, 0.50), 10), ((-0.42, 0.78), (0.47, 0.40), 0),
         ((-0.84, 0.70), (0.30, 0.27), -6), ((-1.18, 0.70), (0.15, 0.14), 6), ((-1.50, 0.80), (0.055, 0.05), 20), ((-1.62, 0.86), (0.006, 0.006), 24))
AT = np.linspace(0, 1, len(RINGS))
LIP = AT[5]


def rings(p):
    f = lambda a: PchipInterpolator(AT, np.array(a, float))(p)
    return f([r[0][0] for r in RINGS]), f([r[0][1] for r in RINGS]), f([r[1][0] for r in RINGS]), f([r[1][1] for r in RINGS]), np.radians(f([r[2] for r in RINGS]))


def inside(P, more):
    """Whether places lie on the wall of the throat, and not on the belly below it."""
    q = P - C
    out, rho = q @ A, np.hypot(q[:, 1], q @ U)
    o = np.array([(V(x, 0, z) - C) @ A for (x, z), _, _ in RINGS[:5]])
    return (rho < np.interp(out, o, [r[1][0] for r in RINGS[:5]]) + more) & (out < 0.06), out


def round_(rho, b, out):
    """Round the mouth: how far from its middle, where (0 above, then to its left), how far before it."""
    rho, b, out = np.broadcast_arrays(np.asarray(rho, float), b, out)
    return C + rho[..., None] * (np.sin(b)[..., None] * V(0, 1, 0) + np.cos(b)[..., None] * U) + out[..., None] * A


def skin_all(t):
    n = t.noise(0.16, 2, 7)
    lit = t.N[:, 2] + 0.5 * (n - 0.5)
    a = mix(tile("#0d0a0d", t.n), tile("#151114", t.n), step(-0.30, -0.05, lit))
    a = mix(a, tile("#211b1f", t.n), step(0.42, 0.58, lit))
    a = mix(a, tile("#372d32", t.n), step(0.86, 0.95, lit + 0.10 * np.sin(t.P[:, 0] * 26)))
    d = paint.plain(t, a, 0.5, 0.0, 0.0, edge="#55444a", edgy=0.7)
    q = t.P - C
    inner, out = inside(t.P, 0.045)
    wob = 0.04 * np.sin(np.arctan2(q[:, 1], q @ U) * 7)
    o = out + wob
    w = mix(tile("#1c080b", t.n), tile("#7a0c14", t.n), step(-0.10, -0.16, o))
    w = mix(w, tile(RED, t.n), step(-0.20, -0.26, o))
    w = mix(w, tile("#ff5a3a", t.n), step(-0.30, -0.36, o))
    w = mix(w, tile(LIGHT, t.n), step(-0.38, -0.45, o))
    w = mix(w, tile("#ffd0ac", t.n), step(-0.58, -0.68, o))
    d = lay(d, paint.plain(t, w, 0.5, 0.0, 0.0, edgy=0.2), inner.astype(np.float32))
    d["emit"] = (inner * np.interp(-o, (0.12, 0.24, 0.4), (0.0, 0.7, 1.0))).astype(np.float32)
    return d


LEGS = {"A": ((0.34, 0.56, 0.90), (0.62, 0.98, 1.34), (0.98, 1.20, 0.05), 0.205), "B": ((-0.10, 0.50, 0.90), (-0.12, 1.14, 1.26), (-0.18, 1.52, 0.05), 0.172),
        "C": ((-0.50, 0.42, 0.82), (-0.86, 0.90, 1.16), (-1.22, 1.20, 0.05), 0.160)}


def hunger_it(textures=True):
    brush.TONES[:] = [0.060, 0.94]
    m = Model("hunger_it", "beasts")
    m.finish = lambda low, baked, top: brush.finish(low, baked, top, -1.6)
    b = m.bone
    b("body", (-0.15, 0, 0.84))
    b("neck", (0.22, 0, 0.86), "body")
    b("lip", tuple(C), "neck")
    b("gorge", tuple(C - A * 0.45), "neck")
    b("glow", tuple(C - A * 0.45), "neck")
    b("tip", tuple(C + A * 0.25), "neck")
    b("tail", (-0.55, 0, 0.75), "body")
    b("tail2", (-1.00, 0, 0.69), "tail")

    def fn(u, v):
        a = 2 * math.pi * u
        x, z, ry, rz, tip = rings(v)
        lip = np.exp(-((v - LIP) / 0.05) ** 2)
        k = 1 + 0.13 * lip * (np.abs(np.sin(a * N / 2)) - 0.5)
        k = k - 0.10 * np.abs(np.sin(v * math.pi * 13)) * (v < AT[4] - 0.03) * step(0.04, 0.1, v)
        back = step(AT[6], AT[7], v)
        k = k + 0.10 * back * (np.abs(np.sin(a * 4)) ** 0.6 - 0.6) * step(1.0, 0.85, v) + 0.06 * back * np.maximum(np.cos(a), 0) ** 6
        side, up = np.sin(a) * ry * k, np.cos(a) * rz * k
        return np.stack([x - np.sin(tip) * up, side, z + np.cos(tip) * up], -1)

    def weights(P):
        inner, out = inside(P, 0.045)
        deep = step(-0.08, -0.25, out) * inner
        lip = step(0.56, 0.62, P[:, 0] + 0.35 * (P[:, 2] - 1.0)) * (1 - deep)
        x = P[:, 0]
        left = 1 - deep - lip
        neck = left * step(-0.10, 0.25, x)
        left = left - neck
        t2 = left * step(-0.85, -1.10, x)
        t1 = (left - t2) * step(-0.40, -0.70, x)
        return {"gorge": deep, "lip": lip, "neck": neck, "tail2": t2, "tail": t1, "body": left - t1 - t2}
    m.add(loft(fn, (26, 30), (300, 260), skin_all).on(weights).set(name="skin", soft=75))

    great = Horns(m, 0.66, 0.085, 7, (7, 8), (48, 130), 1.3)
    small = Horns(m, 0.30, 0.050, 4, (6, 5), (32, 60), 1.2)

    m.fold = []
    rnd = np.random.default_rng(3)
    u = np.linspace(0, 1, 41)
    for i in range(N):
        a = 2 * math.pi * (i + 0.5) / N
        big = (1.0 if i % 2 else 0.90) * rnd.uniform(0.97, 1.04)
        shut = round_(R * 1.14 * (1 - 0.88 * big * u ** 1.2), a + 0.70 * u ** 1.3, 0.05 + 0.30 * np.sin(u * math.pi * 0.72))
        wide = round_(R * 1.14 + big * 0.58 * np.sin(u * math.pi * 0.58), a + 0.10 * u, 0.05 + big * (0.10 * u + 0.30 * u ** 2.2))
        long = np.linalg.norm(np.diff(shut, axis=0), axis=1).sum()
        wide = wide[0] + (wide - wide[0]) * long / np.linalg.norm(np.diff(wide, axis=0), axis=1).sum()

        def cut(c):
            l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
            return np.stack([np.interp(np.linspace(0, l[-1], 4), l, c[:, k]) for k in range(3)], -1)
        P0, P1 = cut(shut), cut(wide)
        names = [f"h{i}_{j}" for j in range(3)]
        for j, n in enumerate(names):
            b(n, P1[j], "lip" if j == 0 else names[j - 1])
        m.fold.append((names, norm(np.diff(P0, axis=0)), norm(np.diff(P1, axis=0))))
        great(wide[::5], 0.085 * (0.85 + 0.15 * big), chain(names, P1), "horn")

    # teeth, two rings
    for ring, (o, r0, n, l) in enumerate(((-0.10, 0.47, 11, 0.20), (-0.34, 0.37, 9, 0.17))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            w = np.linspace(0, 1, 5)
            small(round_(r0 - l * np.sin(w * 1.3), a, o + 0.5 * l * w), 0.048, "gorge" if ring else "lip", "tooth")

    # the crown: rays round the collar, seen from above from every side
    def ray(a, long, root, lean, r, bone):
        """a: 0 above, to its left; lean: how far the point goes back."""
        w = np.linspace(0, 1, 5)
        o = np.sin(a) * V(0, 1, 0) + np.cos(a) * U
        P = V(0.50, 0, 0.95) + o * root
        great(np.array([P + o * long * k - A * lean * k ** 1.6 + V(0, 0, 0.10 * long) * k ** 2 for k in w]), r, bone, "crown")
    b("crown", (0.44, 0, 0.92), "neck")
    b("crownB", (0.44, 0, 0.92), "neck")
    b("crownC", (0.10, 0, 0.90), "body")
    for a, l in ((0, 0.92), (0.62, 0.80), (1.24, 0.70)):
        for s in (1, -1) if a else (1,):
            ray(a * s, l, 0.58, 0.26, 0.105, "crown")
    for a, l in ((0.31, 0.74), (0.93, 0.66), (1.62, 0.56)):
        for s in (1, -1):
            ray(a * s, l, 0.58, 0.40, 0.090, "crownB")
    for a, l in ((0.25, 0.62), (0.80, 0.58)):
        for s in (1, -1):
            o = V(-0.35, math.sin(a * s), math.cos(a))
            P = V(-0.06, 0, 0.86) + o * (0.56, 0.50, 0.46)
            great(np.array([P + o * l * k - V(0.30 * l, 0, 0) * k ** 2 for k in np.linspace(0, 1, 5)]), 0.085, "crownC", "crown")
    # the back runs out in spines
    for x, z, l, bone in ((-0.20, 1.30, 0.44, "body"), (-0.50, 1.12, 0.40, "body"), (-0.80, 0.94, 0.34, "tail"), (-1.08, 0.82, 0.26, "tail2")):
        small(np.array([(x + 0.03, 0, z - 0.06), (x - 0.10 * l / 0.4, 0, z + l * 0.55), (x - 0.34 * l / 0.4, 0, z + l)]), 0.085 * l / 0.44 + 0.01, bone, "spine")
    for s in (1, -1):
        small(np.array([(-1.40, 0.02 * s, 0.76), (-1.60, 0.16 * s, 0.84), (-1.86, 0.20 * s, 0.98)]), 0.055, "tail2", "spine")

    m.legs = []
    for name, (hip, knee, foot, w) in LEGS.items():
        b(f"hip{name}.L", hip, "body")
        b(f"knee{name}.L", knee, f"hip{name}.L")
        b(f"foot{name}.L", foot, f"knee{name}.L")
        for s, q in (("L", 1), ("R", -1)):
            m.legs.append((f"{name}{s}", f"hip{name}.{s}", f"knee{name}.{s}", f"foot{name}.{s}", (foot[0], foot[1] * q, foot[2]), q))
        H, K_, F = V(*hip), V(*knee), V(*foot)
        P = np.array([H - (0, 0.04, 0.02), H * 0.5 + K_ * 0.5 + (0, 0, 0.05), K_, K_ * 0.5 + F * 0.5 + (0.0, 0.07, 0.04), F])
        fine = spline(P, np.linspace(0, 1, 100))
        tree = cKDTree(fine)
        u1 = tree.query(K_)[1] / 99

        def wt(v, tree=tree, u1=u1, name=name):
            k = tree.query(v)[1] / 99
            kn = step(u1 - 0.08, u1 + 0.08, k)
            ft = step(0.90, 0.98, k)
            return {f"hip{name}.L": 1 - kn, f"knee{name}.L": kn * (1 - ft), f"foot{name}.L": kn * ft}

        def hide(t):
            n = t.noise(0.14, 2, 9)
            lit = t.N[:, 2] + 0.5 * (n - 0.5)
            a = mix(tile("#0d0a0d", t.n), tile("#151114", t.n), step(-0.45, -0.15, lit))
            a = mix(a, tile("#241d21", t.n), step(0.30, 0.48, lit))
            a = mix(a, tile("#3b3036", t.n), step(0.78, 0.90, lit))
            return paint.plain(t, a, 0.5, 0.0, 0.0, edge="#55444a", edgy=0.7)
        bump = lambda u, v, w=w: w * (0.14 * np.abs(np.sin(u * 2 * math.pi * 1.5 + 3 * v)) - 0.14 * np.abs(np.sin(v * math.pi * 7)) ** 10)
        leg = limb(spline(P, np.linspace(0, 1, 9)), np.array((1.20, 1.25, 1.00, 0.80, 1.00, 0.86, 0.66, 0.42, 0.52)) * w, (8, 13), (80, 200), hide, up=(1, 0, 0), bump=bump).on(wt).set(name="leg", soft=70)
        m.add(leg, leg.mirror())
        for q, s in ((1, "L"), (-1, "R")):
            f = V(1, q, 1)
            o = norm(V(0.1, 0.8, 1.0)[None])[0]
            k = w / 0.17
            small(np.array([K_ + o * w * 0.3, K_ + o * (w + 0.17 * k), K_ + o * (w + 0.30 * k) + V(-0.06, 0, 0.12) * k]) * f, 0.085 * k, f"hip{name}.{s}", "spur")
            way = norm((F - K_)[None] * (1, 1, 0))[0]
            for a in (-0.62, 0.0, 0.62):
                base = {"A": 0.75, "B": 0.35, "C": -0.25}[name]
                d = V(math.cos(math.radians(50) * (1 - base) + a), math.sin(math.radians(50) * (1 - base) + a), 0)
                small(np.array([F + V(0, 0, 0.06), F + d * 0.16 * k + V(0, 0, 0.09), F + d * 0.33 * k + V(0, 0, -0.03)]) * f, 0.070 * k, f"foot{name}.{s}", "claw")
    hunger_it_moves.clips(m)
    m.build(textures)
    return m
