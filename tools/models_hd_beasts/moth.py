"""The Brood Moth: grey velvet and dust, two burning eyes on its wings to stare down whatever looks up, and a belly hung with
its young, shining through their skins."""
import math

import numpy as np

import moth_moves
from beasts_kit import Clay, bone, egg, fur, hide, horn, lock, v3
from model import Model
from paint import mix, noise, plain, rgb, step
from shapes import Part, ball, both, limb, norm, sheet, spline

SLATE, NIGHT, CREAM, TAN = rgb("#66626f"), rgb("#2a2733"), rgb("#c9bda9"), rgb("#97744b")

# the fore wing between two curves, root to tip
LEAD = np.array([(0.40, 0.12, 0.99), (0.66, 0.55, 1.07), (0.84, 1.05, 1.15), (0.80, 1.52, 1.21), (0.52, 1.88, 1.24)])
TRAIL = np.array([(-0.10, 0.13, 0.97), (-0.16, 0.55, 1.03), (-0.26, 1.00, 1.10), (-0.18, 1.48, 1.17), (0.38, 1.87, 1.235)])
LEAD2 = np.array([(-0.02, 0.12, 0.925), (-0.10, 0.55, 0.955), (-0.30, 1.02, 0.99), (-0.74, 1.24, 0.98)])
TRAIL2 = np.array([(-0.42, 0.10, 0.90), (-0.74, 0.28, 0.90), (-1.06, 0.48, 0.92), (-1.18, 0.86, 0.94)])


def fore_wing(u, v):
    """u from the leading edge back, v from the root out."""
    a, b = spline(LEAD, v), spline(TRAIL, v)
    p = a + (b - a) * u[..., None]
    veins = np.sin(u * math.pi * 6)
    p[..., 2] += 0.055 * np.sin(np.pi * u) + 0.010 * veins * np.minimum(v * 4, 1)
    rag = np.clip((u - 0.90) / 0.10, 0, 1)
    p[..., 0] -= rag * (0.030 * np.abs(np.sin(v * math.pi * 7)) + 0.012 * np.sin(v * 47)) * np.minimum(v * 6, 1)
    return p


def hind_wing(u, v):
    a, b = spline(LEAD2, v), spline(TRAIL2, v)
    p = a + (b - a) * u[..., None]
    p[..., 2] += 0.045 * np.sin(np.pi * u) + 0.008 * np.sin(u * math.pi * 5)
    out = np.clip((v - 0.86) / 0.14, 0, 1)
    p[..., 0] -= out * 0.045 * np.abs(np.sin(u * math.pi * 5))
    tail = np.exp(-((u - 0.86) / 0.10) ** 2) * np.clip((v - 0.60) / 0.40, 0, 1) ** 1.5      # one long tail a wing
    p[..., 0] -= tail * 0.34
    p[..., 1] -= tail * 0.05
    return p


def wing_uv(fn, P):
    """Where on a wing a point lies: the nearest of a grid."""
    from scipy.spatial import cKDTree
    g = np.linspace(0, 1, 90)
    u, v = np.meshgrid(g, g, indexing="ij")
    t = cKDTree(fn(u, v).reshape(-1, 3)[:, :2])
    i = t.query(P[:, :2])[1]
    return u.ravel()[i], v.ravel()[i]


def dust(fn, eye, r, team_at, dark=1.0, dusk=0.0):
    """Scales on a wing: zones across it, fine rays along it, and the eye."""
    def skin(c):
        P = c.P * np.where(c.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
        u, v = wing_uv(fn, P)
        n = c.noise(0.16, 3, 61)
        f = c.noise(0.03, 3, 62)
        ray = noise(np.column_stack([u * 0.9, v * 0.05, np.zeros(c.n)]), 0.020, 2, 63)
        w = v + 0.05 * (n - 0.5) + 0.03 * np.sin(u * 19)
        grey = np.clip(step(0.50, 0.08, w) * 0.85 + 0.75 * step(0.34, 0.10, u) + 0.65 * step(0.42, 0.62, n) + 0.5 * step(0.62, 0.86, u) + dusk, 0, 1)
        a = mix(np.tile(CREAM * 0.86, (c.n, 1)), np.tile(SLATE * (1.12 - 0.38 * dusk), (c.n, 1)), grey)
        a = mix(a, np.tile(SLATE * 0.5, (c.n, 1)), step(0.035, 0.015, np.abs(w - 0.26 - 0.03 * np.sin(u * 14))) * 0.7)
        a = mix(a, np.tile(TAN, (c.n, 1)), step(0.05, 0.02, np.abs(w - 0.33 - 0.03 * np.sin(u * 14))) * 0.6)
        rim = np.maximum(step(0.10, 0.03, u), np.maximum(step(0.86, 0.95, u + 0.04 * (f - 0.5)), step(0.90, 0.97, v + 0.04 * (f - 0.5))))
        a0, a1 = team_at
        team = step(a0 - 0.015, a0 + 0.015, w) * step(a1 + 0.015, a1 - 0.015, w) * (1 - rim)
        a = mix(a, np.tile(np.array((0.70, 0.68, 0.70), np.float32), (c.n, 1)), team)
        a = mix(a, np.tile(SLATE * 0.55, (c.n, 1)), step(0.028, 0.012, np.minimum(np.abs(w - a0), np.abs(w - a1))) * (1 - rim) * 0.9)
        a = mix(a, np.tile(NIGHT, (c.n, 1)), rim * dark)
        a = a * (0.80 + 0.38 * ray)[:, None] * (0.92 + 0.16 * f)[:, None]
        vein = step(0.030, 0.010, np.abs((u * 6) % 1 - 0.5) / 6 * 2) * step(0.98, 0.9, v)
        a = mix(a, a * 0.62, vein * 0.8)
        d = plain(c, np.clip(a, 0, 1), 0.92, 0.0, 0.0, edgy=0.25, dirt=0.15, seamy=0.4)
        d["team"] = team * (1 - 0.25 * vein)
        d["h"] += 0.0035 * vein + 0.0012 * f
        e = np.hypot(P[:, 0] - eye[0], P[:, 1] - eye[1]) + 0.012 * (f - 0.5)
        blink = np.hypot((P[:, 0] - eye[0] - 0.12 * r) * 1.0, P[:, 1] - eye[1])
        for k, col, team_ in ((1.28, "#14111a", 0), (1.06, "#e58a12", 0), (0.74, "#7a2d0c", 0), (0.60, "#120d12", 0)):
            on = step(k * r + 0.006, k * r - 0.006, e)
            d["col"] = mix(d["col"], np.tile(rgb(col), (c.n, 1)), on)
            d["team"] *= 1 - on
        gold = step(1.06 * r, 1.00 * r, e) * step(0.70 * r, 0.76 * r, e)
        d["col"] = np.clip(d["col"] * (1 + gold * (0.35 * noise(np.column_stack([np.arctan2(P[:, 1] - eye[1], P[:, 0] - eye[0]) * 0.1, e * 0.1, e * 0]), 0.015, 2, 66) - 0.1))[:, None], 0, 1)
        d["emit"] = np.maximum(d["emit"], gold * 0.62).astype(np.float32)
        spark = step(0.20 * r, 0.12 * r, np.hypot(P[:, 0] - eye[0] - 0.22 * r, P[:, 1] - eye[1] + 0.18 * r))
        d["col"] = mix(d["col"], np.tile(rgb("#fff4c0"), (c.n, 1)), spark)
        d["emit"] = np.maximum(d["emit"], spark).astype(np.float32)
        back = c.q[:, 2] < -0.5
        d["emit"][back] = 0
        return d
    return skin


def velvet(P):
    n = len(P)
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    ring = np.sin(x * 26 + 1.0)
    a = np.tile(SLATE, (n, 1))
    a = mix(a, np.tile(CREAM, (n, 1)), step(-0.02, 0.18, x) * step(0.60, 0.40, x) * step(0.86, 1.02, z) * 0.85)      # a pale cape
    back = step(-0.12, -0.20, x)
    a = mix(a, np.tile(TAN, (n, 1)), back * step(-0.1, 0.4, ring) * 0.85)
    a = mix(a, np.tile(NIGHT, (n, 1)), back * step(-0.3, -0.8, ring) * 0.8)
    a = mix(a, np.tile(NIGHT, (n, 1)), step(0.70, 0.50, z) * step(-0.1, 0.05, x) * 0.5)
    a = mix(a, np.tile(SLATE * 1.25, (n, 1)), step(0.52, 0.58, x) * 0.8)
    return a


def body():
    c = Clay(0.0085)
    f = (-1, 0, -0.15)
    c.tube([(0.50, 0, 0.90), (0.32, 0, 0.92), (0.10, 0, 0.90), (-0.08, 0, 0.87)], [(0.14, 0.15), (0.225, 0.225), (0.215, 0.215), (0.16, 0.16)], bone="body", flow=f, tag="trunk")
    c.ball((0.62, 0, 0.90), (0.155, 0.150, 0.135), k=0.03, bone="head", flow=(-1, 0, 0.2), tag="head")
    c.tube([(0.70, 0, 0.84), (0.80, 0, 0.78)], [(0.085, 0.07), (0.05, 0.045)], k=0.03, bone="head", flow=(-1, 0, 0), tag="head")
    # the belly: rings that swell and close
    path = [(-0.04, 0, 0.87), (-0.26, 0, 0.83), (-0.55, 0, 0.78), (-0.82, 0, 0.73), (-1.02, 0, 0.71)]
    for i in range(7):
        t = i / 6
        at = spline(path, np.array([t]))[0]
        r = float(np.interp(t, (0, 0.25, 0.6, 1), (0.165, 0.235, 0.195, 0.065)))
        c.ball(at, (0.105, r, r * 0.95), k=0.022, bone="belly" if t < 0.45 else "belly2", flow=f, tag="belly")
    # legs folded under it
    for i, x in enumerate((0.40, 0.24, 0.08)):
        c.tube([(x, 0.12, 0.76), (x + 0.10, 0.27, 0.66), (x + 0.05, 0.31, 0.52), (x - 0.04, 0.25, 0.42)], [0.045, 0.038, 0.028, 0.014], k=0.03, bone="legs", flow=(0, 0, -1), sides=True, tag=f"limb{i}")
    return c.fire()


def larva(at, l, r, skin, seed):
    """A sac with somebody in it."""
    rnd = np.random.default_rng(seed)
    a, b = rnd.uniform(-0.03, 0.03, 2)
    at = v3(*at)
    p = limb([at, at + (a * 0.5, b * 0.5, -l * 0.35), at + (a, b, -l * 0.75), at + (a, b, -l)], [r * 0.45, r * 0.95, r, r * 0.35], (9, 6), (40, 44), skin, up=(1, 0, 0), caps=(False, True),
             bump=lambda u, v: 0.05 * r * np.sin(v * 19 + 1.2 * np.sin(u * 6.28)) + 0.04 * r * np.sin(u * 6.28 * 5) * np.sin(v * 3.1))
    return p.set(soft=88, reach=0.03, ghost=True)


def moth(textures=True):
    m = Model("moth", "beasts", ground=False)
    b = m.bone
    b("body", (0.10, 0, 0.90))
    b("head", (0.50, 0, 0.90), "body")
    b("jaw.L", (0.78, 0.05, 0.80), "head")
    b("feel.L", (0.68, 0.07, 1.01), "head")
    b("feel2.L", (0.86, 0.19, 1.15), "feel.L")
    b("belly", (-0.08, 0, 0.87), "body")
    b("belly2", (-0.52, 0, 0.78), "belly")
    b("young", (-0.22, 0, 0.66), "belly")
    b("young2", (-0.50, 0, 0.62), "belly2")
    b("shot", (-0.12, 0, 0.67), "belly")
    b("tip", (-0.12, 0, 0.45), "belly")
    b("legs", (0.24, 0, 0.74), "body")
    b("wing.L", (0.16, 0.13, 0.98), "body")
    b("wing2.L", (0.28, 0.72, 1.07), "wing.L")
    b("wing3.L", (0.28, 1.30, 1.15), "wing2.L")
    b("hind.L", (-0.20, 0.12, 0.92), "body")
    b("hind2.L", (-0.48, 0.64, 0.95), "hind.L")

    c = body()
    chest = lambda P: step(-0.16, -0.06, P[:, 0]) * step(0.60, 0.52, P[:, 0])

    def thick(P, N):
        legs = step(0.70, 0.62, P[:, 2]) * step(-0.08, 0.0, P[:, 0])
        return (1 - 0.75 * legs) * (1 - step(0.70, 0.76, P[:, 0]))
    size = lambda P: 0.075 + 0.055 * chest(P) - 0.025 * step(0.70, 0.62, P[:, 2]) * step(-0.08, 0.0, P[:, 0])
    under = c.fur(1100, lambda P: size(P) * 0.8, lambda P: size(P) * 0.42, 0.008, thick, 1)
    over = c.fur(1300, size, lambda P: size(P) * 0.44, lambda P: (0.012 + 0.018 * chest(P)) * step(0.58, 0.72, P[:, 2]), thick, 2)
    m.add(both(c.part(2300, [hide(lambda P: velvet(P) * 0.75, 0.7), fur(velvet, root=0.6, calm=0.5), fur(velvet, root=0.55, vary=0.3, tip=1.35, calm=0.35)], [under, over], off=lambda P: 0.006 + 0.008 * chest(P), regions=c.cuts,
                      keep=lambda P: 0.4 + 0.3 * step(0.5, 0.6, P[:, 0]))))

    # wings
    def bones(names, cuts, axis):
        def f(P):
            t = P[:, 1] if axis == 1 else P[:, 1] * 0.8 - P[:, 0] * 0.4
            W = np.zeros((len(P), len(names)))
            W[:, 0] = 1
            for i, (a, b_) in enumerate(cuts):
                k = np.clip((t - a) / (b_ - a), 0, 1)
                W[:, i + 1] = W[:, i] * k
                W[:, i] *= 1 - k
            return {n: W[:, i] for i, n in enumerate(names)}
        return f
    eye1, eye2 = (0.34, 0.99), (-0.60, 0.66)
    w1 = sheet(fore_wing, (9, 17), (150, 200), 0.016, dust(fore_wing, eye1, 0.185, (0.69, 0.90)), bump=lambda u, v: 0.003 * np.sin(u * 60))
    w1.bone = bones(("wing.L", "wing2.L", "wing3.L"), ((0.56, 0.88), (1.14, 1.46)), 1)
    w2 = sheet(hind_wing, (12, 11), (130, 120), 0.015, dust(hind_wing, eye2, 0.115, (0.73, 0.90), dusk=0.85))
    w2.bone = bones(("hind.L", "hind2.L"), ((0.62, 0.92),), 0)
    m.add(both(w1.set(dens=1.05), w2.set(dens=1.0)))
    # ribs that carry them
    rib = hide("#3b3642", 0.7, dirt=0.2)
    for u, r in ((0.02, 0.032),):
        t = np.linspace(0, 0.97 if u < 0.1 else 0.84, 7)
        p = fore_wing(np.full(7, u), t) + (0, 0, 0.006)
        q = limb(p, [r * (1 - 0.72 * x) for x in t], (5, 9), (14, 60), rib, up=(0, 0, 1), caps=(False, False))
        q.bone = w1.bone
        m.add(both(q.set(dens=0.45, ghost=True)))
    # head: eyes like lamps under a visor, combs, a pair of sickles
    lamp_at = v3(0.690, 0.112, 0.915)

    def lamp(c_):
        q = c_.P - lamp_at * (1, 1, 1)
        up = norm(q)[:, 2]
        cell = noise(c_.P, 0.020, 1, 71)
        a = mix(np.tile(rgb("#c4480c"), (c_.n, 1)), np.tile(rgb("#ffc247"), (c_.n, 1)), step(-0.6, 0.7, up + 0.3 * (cell - 0.5)))
        a = mix(a, np.tile(rgb("#fff6cf"), (c_.n, 1)), step(0.88, 0.95, norm(q) @ norm(v3(0.45, 0.45, 0.75)[None])[0]))
        k = plain(c_, a, 0.1, dirt=0.0, edgy=0.0)
        k["emit"][:] = 0.95
        return k
    m.add(both(egg((0.105, 0.080, 0.105), 10, 30, lamp).move(*lamp_at).on("head").set(dens=1.3, ghost=True)))
    horny = bone("#e2d6b8", "#5a4438", "#fbf3dc", 0.34, 0.4)
    m.add(both(horn([(0.76, 0.05, 0.80), (0.92, 0.125, 0.74), (1.00, 0.09, 0.62), (0.98, 0.02, 0.54)], 0.046, horny, (7, 6), (24, 40), rings=0.003).on("jaw.L")))
    comb = fur("#d29a32", tip=1.4, root=0.7, vary=0.2, calm=0.4)
    path = np.array([(0.68, 0.07, 1.01), (0.84, 0.17, 1.15), (1.02, 0.31, 1.22), (1.16, 0.47, 1.21)])
    q = limb(path, [0.024, 0.020, 0.015, 0.004], (4, 6), (12, 40), hide("#6a4a1c", 0.7), caps=(False, False))
    two = lambda P: (lambda k: {"feel.L": 1 - k, "feel2.L": k})(step(0.80, 0.94, P[:, 0]))
    q.bone = two
    m.add(both(q.set(dens=0.7)))
    for side in (1, -1):      # a feather each side of the stalk
        def vane(u, v, side=side):
            s = 0.10 + 0.88 * v
            p = spline(path, s)
            d = norm(spline(path, np.minimum(s + 0.02, 1)) - spline(path, np.maximum(s - 0.02, 0)))
            n = norm(np.cross(d, np.array((0.0, 0, 1.0))))
            w = 0.135 * np.sin(np.pi * np.clip(s, 0, 1)) ** 0.7 * (0.74 + 0.26 * np.abs(np.sin(s * math.pi * 7)))
            return p + side * n * (w * u)[..., None] + d * (0.06 * u)[..., None] + np.array((0, 0, 0.03)) * (u * (1 - u))[..., None]

        def teeth(c_):
            d = comb(c_)
            k = np.abs(np.sin(c_.q[:, 1] * math.pi / 0.024))
            d["col"] = d["col"] * (0.45 + 0.75 * k)[:, None]
            d["h"] += 0.004 * k
            return d
        q = sheet(vane, (3, 12), (20, 90), 0.008, teeth, bump=lambda u, v: 0.003 * np.sin(v * 160))
        q.bone = two
        m.add(both(q.set(dens=0.7, ghost=True)))

    # the young
    def amber(c_):
        t = c_.q[:, 2]
        n = c_.noise(0.05, 2, 81)
        edge = np.clip(np.abs(norm(c_.N)[:, 2]) * 0.6 + 0.4 * n, 0, 1)
        up = np.clip((c_.P[:, 2] - 0.30) / 0.36, 0, 1)
        a = mix(np.tile(rgb("#ffd257"), (c_.n, 1)), np.tile(rgb("#c9500e"), (c_.n, 1)), np.clip(up + 0.5 * (n - 0.5), 0, 1))
        curl = step(0.62, 0.70, c_.noise(0.045, 2, 82, (1, 1, 1.6)))      # what sleeps in it
        a = mix(a, np.tile(rgb("#7a2408"), (c_.n, 1)), curl * 0.75)
        k = plain(c_, a, 0.18, dirt=0.0, edgy=0.3)
        k["emit"] = (0.80 * (1 - 0.55 * curl) * step(1.0, 0.75, up)).astype(np.float32)
        return k
    n = 0
    kinds = []
    for x, y, l, r, bn in ((-0.12, 0.0, 0.29, 0.088, "shot"), (-0.20, 0.175, 0.29, 0.090, "young"), (-0.02, 0.135, 0.22, 0.066, "young"), (-0.34, 0.0, 0.26, 0.085, "young"), (-0.40, 0.180, 0.27, 0.088, "young"), (-0.55, 0.0, 0.23, 0.076, "young2"), (-0.61, 0.145, 0.22, 0.074, "young2"), (-0.76, 0.0, 0.18, 0.060, "young2")):
        top = c.onto(v3(x, y, 0.45)[None], -0.015, 6)[0]
        top[1] = y if y else 0
        p = larva((x, y, top[2] + 0.02), l, r, amber, n).on(bn).set(dens=0.9)
        n += 1
        m.add(p if y == 0 else both(p))

    # ruff: long pale locks over the shoulders, darker behind
    pale, dark = fur(lambda P: np.tile(CREAM, (len(P), 1)), tip=1.15, root=0.45, vary=0.3, calm=0.4), fur(lambda P: np.tile(SLATE, (len(P), 1)), tip=1.35, root=0.45, vary=0.3, calm=0.4)
    rnd = np.random.default_rng(6)
    n = 0
    for x0, L, w, cnt, k_, off in ((0.52, 0.22, 0.095, 6, pale, 0.0), (0.42, 0.27, 0.115, 6, dark, 0.5), (0.31, 0.29, 0.12, 6, pale, 0.0), (0.12, 0.27, 0.115, 5, dark, 0.5)):
        for k in range(cnt):
            a = (k + off) * 0.44
            p0 = c.onto(v3(x0, 0.4 * math.sin(a), 0.90 + 0.4 * math.cos(a))[None], 0.004, 5)[0]
            o = v3(0.3, math.sin(a), math.cos(a))
            d = norm(v3(-0.85, 0.42 * math.sin(a), 0.42 * math.cos(a) + 0.05)[None])[0]
            l = L * rnd.uniform(0.85, 1.15)
            q = lock([p0 - d * 0.03, p0 + d * l * 0.45 + o * 0.030, p0 + d * l], w * rnd.uniform(0.9, 1.1), o, 0.36, k_, (4, 4), (26, 26), seed=n, root=0.75).on("body").set(dens=0.8)
            if a == 0:
                q.lo.v[:, 1] -= q.lo.v[:, 1].mean()
                q.hi.v[:, 1] -= q.hi.v[:, 1].mean()
            n += 1
            m.add(q if a == 0 else both(q))
    q = bone("#d9ccb0", "#3a3038", None, 0.08, 0.4)
    for i, x in enumerate((0.40, 0.24, 0.08)):      # hooks on the feet
        m.add(both(horn([(x - 0.03, 0.25, 0.44), (x - 0.02, 0.24, 0.36), (x + 0.05, 0.23, 0.33)], 0.018, q, (4, 3), (12, 14)).on("legs")))
    m.info["air"] = True
    m.info["down"] = 1.02  # seconds until it meets the ground in `death`
    moth_moves.clips(m)
    m.build(textures)
