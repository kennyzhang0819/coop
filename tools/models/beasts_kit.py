"""What the beasts share beyond kit.py: their ramps, shells, wings, legs of insects, and the earth they dig into."""
import math
import random

from kit import *
# Ramps are known by name in all files, so ours begin with b_.
from beasts import eye, horn, claws, legs4, ring_of, EYE, EMBER


class Model(Model):
    def add(self, *parts, bone=None):
        """As in the kit, but what lies on the right side of a pair goes on the right bone."""
        for p in parts:
            if isinstance(p, (list, tuple)):
                self.add(*p, bone=bone)
            else:
                right = bone and bone.endswith(".L") and p.v[:, 1].mean() < 0
                super().add(p, bone=bone[:-2] + ".R" if right else bone)
        return parts[0] if len(parts) == 1 else parts

    def build(self):
        for p in self.parts:   # the game's light is brighter than that of a picture and would burn what glows to cream
            if p.flat_glow:
                p.flat_glow = lambda q, f=p.flat_glow: 0.8 * np.asarray(f(q)) ** 1.5
        super().build()


ramp("b_flesh", "#34101a #661b20 #a33028 #d0503a #f7966c")
ramp("b_chitin", "#14161e #272c38 #454c5b #6c7484 #adb6c1")
ramp("b_honey", "#54260a #93500e #cf8218 #f3b132 #ffe28a")
ramp("b_rust", "#33140c #64270f #9c4517 #cb6c28 #f5ac5c")
ramp("b_tan", "#33211a #5f4027 #946a3c #c29550 #efcf92")
ramp("b_wing_pale", "#53463f #83746a #b5a595 #dccdbb #fbf2e2")
ramp("b_wing_blue", "#1d4570 #3673a8 #6db0d8 #a9daf2 #effaff")
ramp("b_wing_rose", "#46202c #773d4b #aa6a72 #d6a09a #f7dcd0")
ramp("b_wing_moth", "#1e1d2a #39374a #625f75 #9a9398 #dccfb8")
ramp("b_wart", "#241813 #4a3527 #745840 #9d7d5a #d0b186")   # the toad's
ramp("b_slate", "#1f1e2a #3c3a49 #625f71 #8a8698 #c0bccb")
ramp("dirt", "#231711 #3a281b #574029 #775b3f #9c8060")
ramp("b_grub", "#54392f #8d6a56 #c4a180 #e4cba6 #fff0d2")
ramp("b_purple", "#1f1633 #3a2860 #5d4296 #8a69c8 #c5a5f2")


SAC, SAC_RIM = "#fff0a0", "#f08c0c"   # bile and honey that shine


def ell(at, r, ramp="hide_grey", n=10, rings=7, power=1.0, smooth=50):
    """An egg along x: r is half its length, width and height."""
    prof = []
    for i in range(rings + 1):
        a = math.pi * i / rings
        prof.append((-math.cos(a), max(0.0, math.sin(a)) ** power if 0 < i < rings else 0))
    return lathe(prof, n, ramp, smooth, turn=0.5).scale(*r).move(*at)


def shell(at, r, ramp="shell", az=(0, 180), el=(0, 90), n=(6, 4), bevel=0.016, thick=0.0):
    """A chiselled piece of an egg's skin: az goes round z from the front, el from the rim to the top."""
    pts = []
    for i in range(n[0] + 1):
        for j in range(n[1] + 1):
            a = math.radians(az[0] + (az[1] - az[0]) * i / n[0])
            e = math.radians(el[0] + (el[1] - el[0]) * j / n[1])
            for k in ((1.0, 1 - thick) if thick else (1.0,)):
                pts.append((at[0] + r[0] * math.cos(a) * math.cos(e) * k, at[1] + r[1] * math.sin(a) * math.cos(e) * k, at[2] + r[2] * math.sin(e) * k))
    return hull(pts, ramp, bevel, flat=7)


def sheet(rows, ramp="b_wing_pale", thick=0.02, smooth=40):
    """A skin over a grid of points, rows of the same length: wings, cloth."""
    rows = [[Vector(p) for p in r] for r in rows]
    a, b = len(rows), len(rows[0])
    up = [[None] * b for _ in rows]
    for i in range(a):
        for j in range(b):
            u = rows[min(i + 1, a - 1)][j] - rows[max(i - 1, 0)][j]
            w = rows[i][min(j + 1, b - 1)] - rows[i][max(j - 1, 0)]
            up[i][j] = u.cross(w).normalized() if u.cross(w).length > 1e-9 else Vector((0, 0, 1))
    v = [tuple(rows[i][j] + up[i][j] * thick / 2) for i in range(a) for j in range(b)]
    v += [tuple(rows[i][j] - up[i][j] * thick / 2) for i in range(a) for j in range(b)]
    m = a * b
    f = []
    for i in range(a - 1):
        for j in range(b - 1):
            q = (i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1)
            f += [q, tuple(x + m for x in q[::-1])]
    edge = [i * b for i in range(a)] + [(a - 1) * b + j for j in range(1, b)] + [i * b + b - 1 for i in range(a - 2, -1, -1)] + [j for j in range(b - 2, 0, -1)]
    for x, y in zip(edge, edge[1:] + edge[:1]):
        f.append((y, x, x + m, y + m))
    p = Part(v, f, ramp, smooth)
    p.grid = (a, b)
    return p


def wing(root, tip, lead, trail, ramp="b_wing_pale", n=(6, 3), bulge=0.0, thick=0.018, blunt=0.35):
    """An insect's wing from root to tip: lead and trail are how far it swells to either side at its widest."""
    root, tip = Vector(root), Vector(tip)
    d = tip - root
    side = Vector((0, 0, 1)).cross(d).normalized()
    if side.x < 0:
        side = -side
    rows = []
    for i in range(n[0] + 1):
        t = i / n[0]
        w = math.sin(math.pi * min(1.0, 0.06 + 0.94 * t) ** (0.6 + blunt)) ** 0.75 if t < 1 else 0.12
        c = root + d * t + Vector((0, 0, bulge * math.sin(math.pi * t)))
        rows.append([c + side * (lead * w + (-trail - lead) * w * j / n[1]) for j in range(n[1] + 1)])
    p = sheet(rows, ramp, thick)
    if np.cross(p.v[p.f[0][1]] - p.v[p.f[0][0]], p.v[p.f[0][2]] - p.v[p.f[0][0]])[2] < 0:
        p.f = [f[::-1] for f in p.f]
    return p


def veins(root, tip, lead, trail, ramp, r=0.01, count=3, bulge=0.0, n=5):
    root, tip = Vector(root), Vector(tip)
    d = tip - root
    side = Vector((0, 0, 1)).cross(d).normalized()
    if side.x < 0:
        side = -side
    out = []
    for k in range(count):
        o = lead * 0.95 - (lead + trail) * 0.92 * k / max(1, count - 1)
        path = []
        for i in range(n):
            t = i / (n - 1) * (0.97 if k == 0 else 0.86)
            path.append(tuple(root + d * t + side * o * math.sin(math.pi * min(1, t * 0.95 + 0.03)) ** 0.8 + Vector((0, 0, bulge * math.sin(math.pi * t) + r * 0.6))))
        out.append(tube(path, [r * (1.7 if k == 0 else 1)] * (n - 1) + [r * 0.5], 4, ramp, smooth=50))
    return out


def limb(bone, path, radii, ramp="b_chitin", foot="bone", n=6):
    """An insect's leg on one bone, straight pieces with thick joints; the last piece is a claw in `foot`."""
    k = len(path) - 1
    out = []
    for i in range(k):
        a, b = Vector(path[i]), Vector(path[i + 1])
        r0, r1 = radii[i], radii[i + 1]
        if i == k - 1 and foot:
            out.append(tube([a, a.lerp(b, 0.55), b], [r0 * 1.05, r0 * 0.75, 0], n, foot, smooth=50).on(bone))
        else:
            out.append(tube([a, a.lerp(b, 0.2), a.lerp(b, 0.8), b], [r0 * 0.8, r0 * 1.15, r1 * 1.1, r1 * 0.75], n, ramp, smooth=50).on(bone))
    return out


def scuttle(t, legs, swing=22, lift=18, stand=0.55):
    """Legs that sweep about the upright axis: [(bone, phase)]."""
    d = {}
    for name, ph in legs:
        a, k = step(t, ph, swing, lift, stand)
        s = 1 if name.endswith(".L") else -1
        d[name] = (s * k, 0, s * a)
    return d


def tripod(n=3):
    return [(f"leg{i}.{s}", 0.5 * ((i + (s == "R")) % 2)) for i in range(n) for s in "LR"]


def earth(m, at, r, h, seed=1, count=9, bone="dirt"):
    """A ring of clods round a burrow. Hidden (tiny) but in the clips that dig: see `dug`."""
    rnd = random.Random(seed)
    out = []
    for i in range(count):
        a = 2 * math.pi * (i + rnd.uniform(-0.2, 0.2)) / count
        c, q = math.cos(a), math.sin(a)
        s = rnd.uniform(0.85, 1.2)
        big = 2 * math.pi * (r[0] + r[1]) / 2 / count * 0.62
        k = rock((0, 0, 0), (big * 0.8 * s, big * s, h * s * 0.75), seed * 10 + i, "dirt", 0.018, 11).rot("y", 20).rot("z", math.degrees(a))
        out.append(k.move(at[0] + r[0] * c, at[1] + r[1] * q, h * 0.35))
    top = lathe([(0, 1.0), (0.45, 0.8), (0.7, 0.45), (0.78, 0)], 11, "dirt", 25, "z").scale(r[0], r[1], h).rough(h * 0.09, seed).move(at[0], at[1], 0.0)
    out.append(top.set(lift=-0.08))
    for p in out:
        p.v[:, 2] = np.maximum(p.v[:, 2], 0.0)
        m.add(p.set(ghost=True, noise=0.12), bone=bone)


def dug(k, t=0.0):
    """The earth's scale: k from 0 (hidden) to 1. It never stands still, or the exporter would leave it out."""
    return dict(s=max(0.012 + 0.004 * wave(t), k * (1 + 0.004 * wave(t))))
