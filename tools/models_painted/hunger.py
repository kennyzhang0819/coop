"""The Long Hunger (commander): a mouth that has grown legs to get on. It ate its name first. No face and no cloth: a shutter of great horns
over the mouth, embers behind them, six black legs. Black, red and one light, as in docs/sketches.md. Shapes are told as in the sketch
(x to the viewer's right, y away, z up, a good six high) and brought to size by `at`.
"""
import math

from scipy.spatial import cKDTree

import brush
import hunger_moves
import paint
from paint import lay
from beasts_brush import tile
from brush import *
from model import Model
from people_kit import size, spline
from shapes import limb, loft, norm, poly

K = 0.355
BLACK, RED, LIGHT = "#17131a", "#e01b24", "#ff8a5c"
MID = np.array((0.0, -0.3, 2.42))
R = 1.30
N = 17
V = lambda *a: np.array(a, float)


def at(P):
    """From the sketch's place to the model's."""
    P = np.asarray(P, float)
    return np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1) * K


def polar(rho, b, out):
    """Round the mouth: how far from its middle, where (0 above), how far before it."""
    rho, b, out = np.broadcast_arrays(np.asarray(rho, float), b, out)
    return MID + np.stack([rho * np.sin(b), -out, rho * np.cos(b) * 0.96], -1)


P_ = np.linspace(0, 1, 11)
RHO = np.array([0.02, 0.42, 0.52, 0.68, 0.84, 1.00, 1.20, 1.36, 1.40, 1.10, 0.05]) * R
OUT = np.array([-3.45, -2.6, -1.75, -1.0, -0.40, 0.05, 0.16, -0.35, -1.35, -2.90, -3.70])


def prof(p):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(P_, RHO)(p), PchipInterpolator(P_, OUT)(p)


# --- skins ---

def horn_skin(ribs, tip="#ee5540"):
    def s(t):
        k = t.q[:, 0] / max(np.ptp(t.q[:, 0]), 1e-6)
        k = k + 0.05 * (t.noise(0.05, 2, 4) - 0.5)
        a = mix(tile("#140c0e", t.n), tile("#430a10", t.n), step(0.07, 0.11, k))
        a = mix(a, tile("#82131b", t.n), step(0.22, 0.27, k))
        a = mix(a, tile("#c2262d", t.n), step(0.42, 0.49, k))
        a = mix(a, tile(tip, t.n), step(0.84, 0.90, k))
        w = np.abs((t.q[:, 0] / max(np.ptp(t.q[:, 0]), 1e-6) * ribs) % 1 - 0.5)
        a = a * (1 - 0.38 * step(0.10, 0.03, w) * step(0.95, 0.6, k))[:, None]
        long = t.streak(0.012, 0.25, seed=3)
        a = a * (0.90 + 0.22 * long)[:, None]
        return paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.5)
    return s


def hide(t):
    """Black, and told by its planes: three near tones, and creases."""
    n = t.noise(0.10, 3, 7)
    a = mix(tile("#0b0809", t.n), tile("#161112", t.n), step(-0.35, -0.10, t.N[:, 2] + 0.5 * (n - 0.5)))
    a = mix(a, tile("#1b1618", t.n), step(0.30, 0.46, t.N[:, 2] + 0.35 * t.N[:, 0] + 0.6 * (n - 0.5)))
    a = mix(a, tile("#292326", t.n), step(0.74, 0.86, t.N[:, 2] + 0.35 * t.N[:, 0] + 0.5 * (n - 0.5)))
    return paint.plain(t, a, 0.5, 0.0, 0.0, edge="#4a3c40", edgy=0.6)


def skin_all(t):
    """The one skin: hide outside, and down the throat to the ember."""
    d = hide(t)
    P = t.P / K
    q = np.column_stack([P[:, 1], -P[:, 0], P[:, 2]]) - MID      # in the sketch's frame
    out, rho = -q[:, 1], np.hypot(q[:, 0], q[:, 2] / 0.96)
    pp = np.linspace(0, 0.5, 80)
    rr, oo = prof(pp)
    edge = np.interp(out, oo, rr) + 0.02
    inner = step(1.16, 1.08, rho / edge) * step(0.14, 0.06, out)
    b = np.arctan2(q[:, 0], q[:, 2])
    wob = 0.10 * np.sin(b * 5 + 1) + 0.07 * np.sin(b * 9)
    o = out + wob
    a = mix(tile("#1a0a0e", t.n), tile("#33070c", t.n), step(-0.95, -1.15, o))
    a = mix(a, tile("#7c0d15", t.n), step(-1.55, -1.75, o))
    a = mix(a, tile(RED, t.n), step(-1.90, -2.05, o))
    a = mix(a, tile("#ff5a3a", t.n), step(-2.18, -2.30, o))
    a = mix(a, tile(LIGHT, t.n), step(-2.35, -2.55, o))
    a = mix(a, tile("#ffb48e", t.n), step(-2.85, -3.10, o))
    w = paint.plain(t, a, 0.5, 0.0, 0.0, edgy=0.25)
    d = lay(d, w, inner.astype(np.float32))
    d["emit"] = (inner * np.interp(-o, (1.5, 1.9, 2.2, 2.6), (0.0, 0.35, 0.80, 1.0))).astype(np.float32)
    return d


def ember(t, col=LIGHT):
    d = paint.plain(t, tile(col, t.n), 0.5, 0.0, 0.0, edgy=0.0)
    d["emit"][:] = 1.0
    return d


# --- shapes ---

class Horns:
    """One horn is baked and all others wear its picture: bent along another path, thicker or thinner."""

    def __init__(self, m, long, thick, ribs, lo, hi, dens):
        self.m, self.long, self.thick, self.first, self.dens = m, long, thick, None, dens
        prof_ = (1.0, 0.80, 0.60, 0.40, 0.20, 0.010)
        bump = lambda u, v: -thick * 0.13 * np.abs(np.sin(v * math.pi * ribs)) ** 10 * (1 - 0.6 * v) + thick * 0.05 * np.cos(u * 2 * math.pi * 5) * (1 - v)
        self.plain = limb([(long * k, 0, 0) for k in np.linspace(0, 1, 6)], [thick * k for k in prof_], lo, hi, horn_skin(ribs), bump=bump)

    def __call__(self, path, r, bone, name):
        """path in the model's measure, r its thickness at the root."""
        path = np.asarray(path, float)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(spline(path, np.linspace(0, 1, 60)), axis=0), axis=1))])
        mid = spline(path, np.linspace(0, 1, 60))
        d = norm(np.gradient(mid, axis=0))
        n = V(0.31, 0.22, 0.92)
        S = []
        n = norm((n - d[0] * (n @ d[0]))[None])[0]
        for i in range(60):      # carried along, so that it does not wring
            n = norm((n - d[i] * (n @ d[i]))[None])[0]
            S.append(n)
        S = np.array(S)
        W = np.cross(S, d)

        def bend(v):
            u = np.clip(v[:, 0] / self.long, 0, 1) * l[-1]
            f = lambda A: np.stack([np.interp(u, l, A[:, k]) for k in range(3)], -1)
            return f(mid) + (f(W) * v[:, 1:2] + f(S) * v[:, 2:3]) * (r / self.thick)
        p = self.plain.copy()
        p.twin = self.first
        if self.first is None:
            self.first = p
        self.m.add(p.warp(bend).on(bone).set(name=name, dens=self.dens, ghost=True, alone=True, soft=70))
        return p


def chain(names, joints):
    """Weights along a chain of bones, soft over the joints; joints: where each begins, in the model."""
    J = np.asarray(joints, float)
    fine = spline(J, np.linspace(0, 1, 80))
    tree = cKDTree(fine)
    u_j = [tree.query(j)[1] / 79 for j in J[:-1]]

    def f(P):
        u = tree.query(P)[1] / 79
        out, left = {}, np.ones(len(P))
        for n, a in list(zip(names, u_j))[:0:-1]:
            k = step(a - 0.10, a + 0.10, u) * left
            out[n] = k
            left = left - k
        out[names[0]] = left
        return out
    return f


def hunger(textures=True):
    brush.TONES[:] = [0.065, 0.94]
    m = Model("hunger", "beasts", size=size())
    m.finish = lambda low, baked, top: brush.finish(low, baked, top, -3.0)
    b = m.bone
    b("body", at(MID + (0, 1.4, 0)))
    b("lip", at(MID), "body")
    for k, p in enumerate((0.44, 0.35, 0.26, 0.17)):
        b(f"ring{k}", at(MID + (0, -prof(p)[1], 0)), "body")
    b("ember", at(MID + (0, 2.6, 0)), "body")

    # the skin: out of the throat, over the lip, round the body
    def fn(u, v):
        a = 2 * math.pi * u
        p = v
        rho, out = prof(p)
        q = np.stack([np.cos(a) * 2, np.sin(a) * 2, p * 6], -1).reshape(-1, 3)
        no = lambda s, o, e: (paint.noise(q, s, o, e) - 0.5).reshape(a.shape) * 2
        lip = np.exp(-((p - 0.56) / 0.10) ** 2)
        fold = np.abs(np.sin(a * N / 2))
        rho = rho * (1 + 0.12 * lip * (fold - 0.5)) + 0.10 * no(0.9, 2, 1) * step(0.5, 0.7, p) * step(1.0, 0.9, p)
        rho = rho - 0.07 * np.abs(np.sin(p * math.pi * 11)) * (p < 0.46) * rho * step(0.10, 0.2, p)
        rho = rho + step(0.60, 0.85, p) * step(1.0, 0.93, p) * np.maximum(np.cos(a), 0) ** 2 * 0.62
        ridge = step(0.60, 0.72, p) * step(0.99, 0.88, p)
        rho = rho + 0.15 * ridge * (np.abs(np.sin(a * 8.5 + 0.5 * np.sin(p * 11) + 1.2 * no(1.2, 1, 6))) ** 0.55 - 0.5)
        return at(polar(rho, a, out))

    def weights(P):
        q = P / K
        q = np.column_stack([q[:, 1], -q[:, 0], q[:, 2]]) - MID
        pp = np.linspace(0, 1, 200)
        rr, oo = prof(pp)
        p = pp[cKDTree(np.column_stack([rr, oo])).query(np.column_stack([np.hypot(q[:, 0], q[:, 2] / 0.96), -q[:, 1]]))[1]]
        out = {"lip": step(0.47, 0.52, p) * step(0.74, 0.62, p)}
        left = 1 - out["lip"]
        out["body"] = left * (p > 0.5)
        left = left * (p <= 0.5)
        knots = [0.44, 0.35, 0.26, 0.17]
        for k in range(4):
            hi_ = 1.0 if k == 0 else step(knots[k - 1], knots[k], p)
            lo_ = 1.0 if k == 3 else step(knots[k + 1], knots[k], p)
            out[f"ring{k}"] = left * np.minimum(hi_, lo_)
        s = sum(out.values())
        return {n: w / np.maximum(s, 1e-6) for n, w in out.items()}
    m.add(loft(fn, (51, 44), (408, 300), skin_all, caps=(True, True)).on(weights).set(name="skin", soft=75, dens=0.85))

    great = Horns(m, 0.66, 0.066, 13, (11, 15), (64, 220), 1.5)
    small = Horns(m, 0.30, 0.036, 7, (8, 7), (40, 90), 1.25)

    # the shutter: each horn is a chain of four, told folded and open; it is built open
    m.fold = []
    rnd = np.random.default_rng(11)
    u = np.linspace(0, 1, 41)
    for i in range(N):
        a = 2 * math.pi * (i + 0.5) / N
        big = (1.0 if i % 2 else 0.86) * rnd.uniform(0.97, 1.04)
        shut = at(polar(R * 1.08 * (1 - 0.90 * big * u ** 1.25), a + 0.75 * u ** 1.3, 0.06 + 0.80 * np.sin(u * math.pi * 0.72) * (1.0 if i % 2 else 1.16)))
        wide = at(polar(R * 1.08 + big * 1.45 * np.sin(u * math.pi * 0.60), a + 0.10 * u, 0.06 + big * (0.25 * u + 0.80 * u ** 2.2)))
        long = np.linalg.norm(np.diff(shut, axis=0), axis=1).sum()
        wide = wide[0] + (wide - wide[0]) * long / np.linalg.norm(np.diff(wide, axis=0), axis=1).sum()

        def cut(c):      # five points, evenly along it
            l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
            return np.stack([np.interp(np.linspace(0, l[-1], 5), l, c[:, k]) for k in range(3)], -1)
        A, B = cut(shut), cut(wide)
        names = [f"h{i}_{j}" for j in range(4)]
        for j, n in enumerate(names):
            b(n, B[j], "lip" if j == 0 else names[j - 1])
        m.fold.append((names, norm(np.diff(A, axis=0)), norm(np.diff(B, axis=0))))
        great(wide[::5], 0.064 * (0.70 + 0.35 * big), chain(names, B), "horn")

    # teeth, ring behind ring
    for ring, (p, n, l) in enumerate(((0.44, 22, 0.50), (0.35, 20, 0.44), (0.26, 16, 0.36), (0.17, 12, 0.28))):
        r0, o0 = (float(x) for x in prof(p))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (ring % 2)) / n
            l_ = l * rnd.uniform(0.88, 1.12)
            w = np.linspace(0, 1, 5)
            small(at(polar(r0 * 1.03 - l_ * np.sin(w * 1.35), a, o0 + l_ * 0.55 * w - l_ * 0.5 * w ** 2)), 0.100 * K * (l / 0.5) ** 0.7, f"ring{ring}", "tooth")

    # the crest
    for i in range(9):
        a = (i - 4) * 0.235
        l = (2.35 - 0.25 * abs(i - 4)) * (1 if i % 2 == 0 else 0.72) * 0.85
        r0 = 1.42 * R + 0.55 * math.cos(a) ** 2
        w = np.linspace(0, 1, 5)
        great(at(polar(r0 - 0.15 + l * w, a + 0.10 * np.sign(a) * w ** 2, -1.3 - 0.75 * w ** 2)), 0.24 * K, "body", "crest")

    legs(m, small, great)

    # what runs out of it
    m.drips = []
    for i, (a, l) in enumerate(((-0.72, 0.55), (-0.40, 0.95), (-0.12, 0.40), (0.16, 1.05), (0.42, 0.62), (0.70, 0.45))):
        P = at(polar(R * 1.03, math.pi + a, 0.22))
        b(f"drip{i}", P, "lip")
        m.add(limb([P + V(0, 0, 0.012), P - V(0, 0, 0.25 * l * K), P - V(0, 0, 0.7 * l * K), P - V(0, 0, l * K)], [0.0125, 0.0052, 0.0038, 0.0058], (5, 5), (16, 30), ember, up=(1, 0, 0)).on(f"drip{i}").set(name="drip", ghost=True, alone=True))
        b(f"drop{i}", P - V(0, 0, l * K), "root")
        m.add(limb([P - V(0, 0, l * K - 0.016), P - V(0, 0, l * K), P - V(0, 0, l * K + 0.016)], [0.001, 0.0105, 0.002], (6, 5), (16, 14), ember, up=(1, 0, 0)).on(f"drop{i}").set(name="drop", ghost=True, alone=True))
        m.drips.append((a, l * K))

    # what it eats; at rest all of it lies in the throat and is as good as nothing
    C = at(MID + (0, 2.2, 0))
    cube = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    stone = lambda t: paint.plain(t, tile("#2a2226", t.n), 0.9, 0.0, 0.0, edge="#6a5456", edgy=0.9)
    for i in range(24):
        s = rnd.uniform(0.012, 0.030) * (0.7 if i % 2 else 1.0)
        b(f"bit{i}", C, "root")
        v = np.array(cube, float) * rnd.uniform(0.5, 1.25, (8, 1)) * s * rnd.uniform(0.6, 1.1, 3) + C
        m.add(poly(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 0.002, ember if i % 2 else stone, seg=1).on(f"bit{i}").set(name="bit", ghost=True, alone=True))

    hunger_moves.clips(m)
    m.info = {"page": {"whole": [1.00, 3.15], "window": [1.03, 2.42], "head": [0.95, 1.18], "eye": [0, -5, 34], "sun": [-0.62, 0.66, 0.42], "rim": "#f0321f", "light": LIGHT, "gloss": 0.8, "floor": 0.004,
                       "lit": [0.84, 0.76, 0.78], "shade": [0.15, 0.075, 0.085], "pool": "c00d18", "tile": [0.50, 0.545, 0.40], "lamps": [[*(round(float(x), 3) for x in at(MID + (0, y, 0))), far, e] for y, far, e in ((1.7, 1.0, 3.0), (0.15, 0.75, 0.9))]}}
    m.build(textures)
    return m


LOW = 0.55
Z = MID[2]
LEGS = (([(1.50, 1.10, Z + 0.30), (2.15, 0.50, Z + 1.18), (2.72, 0.0, Z + 0.35), (2.52, -0.45, 1.05), (2.44, -0.75, 0.12)], 0.40),
        ([(1.25, 1.6, Z + 0.5), (2.10, 1.5, Z + 1.55), (2.78, 1.2, Z + 0.72), (2.92, 0.95, 1.20), (2.84, 0.8, 0.12)], 0.33),
        ([(1.00, 2.3, Z + 0.8), (1.60, 2.7, Z + 2.20), (2.40, 2.9, Z + 1.60), (3.12, 2.9, 1.60), (3.20, 2.9, 0.12)], 0.30))


def legs(m, small, great):
    b = m.bone
    m.legs = []
    for j, (pts, w) in enumerate(LEGS):
        rows = [at(np.array(pts) * (1, 1, 1))]
        for s, q in (("L", 1), ("R", -1)):      # the model's left is the viewer's right
            P = rows[0] * (1, q, 1)
            hip, knee, foot = (f"{n}{j}.{s}" for n in ("hip", "knee", "foot"))
            m.bones[hip] = (tuple(P[0]), "body")
            m.bones[knee] = (tuple(P[1]), hip)
            m.bones[foot] = (tuple(P[4]), knee)
            m.legs.append((hip, knee, foot, tuple(P[4]), q))
        P = rows[0]
        fine = spline(P, np.linspace(0, 1, 120))
        tree = cKDTree(fine)
        u1 = tree.query(P[1])[1] / 119

        def weights(v, tree=tree, u1=u1, j=j):
            k = tree.query(v)[1] / 119
            kn = step(u1 - 0.09, u1 + 0.09, k)
            ft = step(0.93, 0.985, k)
            return {f"hip{j}.L": 1 - kn, f"knee{j}.L": kn * (1 - ft), f"foot{j}.L": kn * ft}
        wk = w * K

        def bump(u, v, j=j, wk=wk):
            a = 2 * math.pi * u
            q = np.stack([np.cos(a), np.sin(a), v * 9], -1).reshape(-1, 3)
            n = (paint.noise(q, 0.9, 2, 3 + j) - 0.5).reshape(u.shape)
            cords = np.abs(np.sin(a * 2.5 + 2.2 * np.sin(v * 7 + j))) ** 0.8
            rings = np.abs(np.sin(v * math.pi * 15 + 0.7 * np.sin(a * 2))) ** 8
            at_knee = np.exp(-((v - u1) / 0.07) ** 2) + np.exp(-((v - 0.90) / 0.05) ** 2)
            return wk * (0.26 * n + 0.13 * cords - 0.13 * rings * np.minimum(at_knee, 1))
        rad = np.array((1.15, 1.30, 1.08, 0.70, 1.02, 0.66, 0.84, 0.90, 0.58, 0.38, 0.58)) * wk
        path = spline(P, np.linspace(0, 1, 11))
        leg = limb(path, rad, (14, 26), (150, 420), hide, up=(1, 0, 0), bump=bump).on(weights).set(name="leg", soft=70, ghost=True, dens=1.0)
        m.add(leg, leg.mirror())
        mids = at(np.array((0.3, pts[0][1], Z - 0.6)))
        for n_, (u_, l, big) in enumerate(((0.27, 1.00, 1), (0.38, 0.74, 0))):
            c = spline(P, np.array([u_]))[0]
            d = norm((spline(P, np.array([u_ + 0.01])) - spline(P, np.array([u_ - 0.01]))))[0]
            o = c - mids * (1, 1, 1)
            o[0] *= 0.5
            o = o - d * (o @ d)
            o = o / np.linalg.norm(o)
            l = l * w / 0.36 * K
            path = [c + o * wk * 0.5, c + o * (wk + l * 0.45) - d * 0.05 * K, c + o * (wk + l) - d * l * 0.45]
            bone = f"hip{j}" if u_ < u1 else f"knee{j}"
            make = great if big else small
            make(path, 0.34 * wk, bone + ".L", "spur")
            make(np.array(path) * (1, -1, 1), 0.34 * wk, bone + ".R", "spur")
        F = P[4]
        for a in (-0.80, -0.27, 0.27, 0.80):
            d = norm(V(math.cos(a), math.sin(a) + 0.22, 0)[None])[0]
            k = w / 0.36 * K
            path = [F + V(0, 0, 0.05 * K), F + d * 0.34 * k + V(0, 0, 0.16 * K), F + d * 0.80 * k + V(0, 0, -0.08 * K)]
            small(path, 0.44 * wk, f"foot{j}.L", "claw")
            small(np.array(path) * (1, -1, 1), 0.44 * wk, f"foot{j}.R", "claw")
