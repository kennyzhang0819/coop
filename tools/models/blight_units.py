"""The Blight: rotten skin melted into one, violet growths on every back, bone where it broke through, the team's colour in rags."""
import math

from kit import *

RAMPS.update({
    "rot": ["#18251a", "#33502c", "#5c803c", "#90ad55", "#d3e08e"],
    "rot_dark": ["#101c1b", "#1f3a34", "#38624a", "#5d8a5e", "#a3c488"],
    "rot_pale": ["#2f3320", "#5c5f3a", "#918f5c", "#c0bb84", "#ece8bc"],
    "violet": ["#1a0d36", "#38206c", "#6538b4", "#9a64e6", "#dcbcff"],
    "rag": ["#120d1a", "#251a36", "#40305a", "#62507e", "#9c88ba"],
    "flesh": ["#26080f", "#541226", "#8a2434", "#ba4640", "#ea8e6c"],
    "old_bone": ["#46372f", "#836d56", "#bfa885", "#e0cfa8", "#fff6dc"],
    "iron": ["#17171d", "#2c2c35", "#494a55", "#6d6f7a", "#a6a8b0"],
    "rust": ["#2b120a", "#582612", "#8c441c", "#bc6c30", "#eaa862"],
})
LIN.update({k: np.array([lin(h) for h in v]) for k, v in RAMPS.items()})
TEAM["blight"] = "#d8402f"
SURFACE["blight"] = (0.8, 0.0)
HOT, RED = "#fff2c8", "#ff2a14"
PUS, ACID = "#fbffc4", "#8fe02a"
CORE, HEX = "#fbe4ff", "#a636ff"


def eye(at, size, d=(1, 0.5, 0.1), hot=HOT, cold=RED):
    """A slit that burns: wide, low, drawn down to the nose."""
    a, b = size
    return hull([(0, a, b * 0.5), (0, -a, -b * 0.7), (0, 0, b), (0, 0.2 * a, -b), (b * 0.45, 0, 0), (-b * 0.6, 0, 0)], bevel=0).aim(d).move(*at).glow(hot, cold, at, a * 1.1)


def horn(path, r, ramp="old_bone", n=6):
    k = len(path) - 1
    return tube(path, [r * (1 - (i / k) ** 1.6) if i < k else 0 for i in range(k + 1)], n, ramp, smooth=50)


def shard(at, d, length, r, ramp="violet", n=5):
    """A growth: a crooked spine with cut faces."""
    a, d = Vector(at), Vector(d).normalized()
    side = d.orthogonal().normalized() * length * 0.06
    return tube([a - d * r, a + d * length * 0.35 + side, a + d * length], [r * 0.75, r, 0], n, ramp, smooth=20)


def boil(at, size, d=(0, 0, 1), hot=PUS, cold=ACID, ramp="violet", n=7):
    """A lid of skin burst open, with something bright in it."""
    lip = lathe([(-size * 0.5, size * 1.25), (size * 0.12, size * 1.12), (size * 0.3, size * 0.8), (size * 0.05, size * 0.7)], n, ramp, smooth=40)
    wet = lathe([(0, size * 0.78), (size * 0.38, size * 0.6), (size * 0.62, 0)], n)
    p = Vector(at) + Vector(d).normalized() * size * 0.6
    return [lip.aim(d).move(*at), wet.aim(d).move(*at).glow(hot, cold, p[:], size * 0.8)]


def rags(z0, z1, r0, r1, n, ramp, seed=1, tear=0.1, x=0.0, x1=None, smooth=25):
    """A torn skirt or shirt hanging round z: the lower rim is cut into tongues."""
    rnd = random.Random(seed)
    x1 = x if x1 is None else x1
    p = tube([(x, 0, z0), ((x + x1) / 2, 0, (z0 + z1) / 2), (x1, 0, z1)], [r0, tuple((a + b) / 2 for a, b in zip(r0, r1)), r1], n, ramp, smooth=smooth)
    drop = [rnd.uniform(-0.3, 0.3) * tear + (tear if i % 2 else -tear) * 0.6 for i in range(n)]
    for i in range(n):
        p.v[2 * n + i][2] += drop[i]
    return p


def fist(at, s, bone, ramp="rot", nails="old_bone", d=(1, 0, 0), spread=1.0, count=3):
    """A hand with claws, palm down, reaching along d."""
    palm = hull([(-0.5, 0.45, -0.25), (-0.5, 0.4, 0.3), (0.55, 0.62 * spread, -0.2), (0.5, 0.55 * spread, 0.28)], ramp, 0.12, both=True)
    out = [palm.scale(s).aim(d).move(*at).on(bone)]
    for i in range(count):
        a = (i - (count - 1) / 2) * 0.55 * spread
        out.append(tube([(0.35, a, 0.05), (1.0, a * 1.35, 0.15), (1.75, a * 1.6, -0.35)], [0.24, 0.2, 0], 5, nails, smooth=45).scale(s).aim(d).move(*at).on(bone))
    return out


def shamble(m, tint, glob=False):
    """What Shambler and Slinger share: few bones and few faces, for they come by the hundred."""
    m.bone("hips", (0, 0, 0.36))
    m.bone("chest", (-0.02, 0, 0.44), "hips")
    m.bone("head", (0.08, 0, 0.78), "chest")
    m.bone("arm.L", (0.04, 0.21, 0.7), "chest")
    m.bone("leg.L", (0, 0.11, 0.38), "hips")
    m.add(both(tube([(0, 0.11, 0.42), (0.035, 0.125, 0.22), (-0.01, 0.125, 0.07)], [0.09, 0.07, 0.075], 6, "rot").set(lift=-0.08).on("leg.L"),
               hull([(-0.09, 0.05, 0), (-0.09, 0.2, 0), (0.2, 0.04, 0), (0.19, 0.22, 0), (-0.06, 0.07, 0.12), (-0.06, 0.18, 0.12), (0.14, 0.07, 0.08), (0.14, 0.19, 0.08)], "rot", 0.016).on("leg.L"),
               tube([(0.02, 0.2, 0.71), (0.2, 0.245, 0.62), (0.37, 0.2, 0.64)], [0.085, 0.062, 0.058], 6, "rot").on("arm.L")))
    m.add(both(*fist((0.41, 0.2, 0.645), 0.085, "arm.L")))


def head(m, at=(0.08, 0, 0.82), s=1.0, ramp="rot", jaw="head", tusk=0.02, wide=1.0):
    """Too big, thrust forward, the brow a shelf over two burning slits, the jaw hanging. `at` is where the neck ends."""
    skull = [hull([(-0.18, 0.12, 0.02), (-0.21, 0.13, 0.18), (-0.13, 0.1, 0.28), (0.04, 0.1, 0.27), (0.16, 0.12, 0.18), (0.11, 0.15, 0.14), (0.18, 0.05, 0.04), (0.1, 0.12, 0.02), (-0.08, 0.16, 0.13)], ramp, 0.02, both=True).set(lift=0.06),
             *both(hull([(0.13, 0.03, 0.13), (0.13, 0.13, 0.17), (0.12, 0.13, 0.08), (0.185, 0.03, 0.08), (0.07, 0.1, 0.13)], "ink", 0), eye((0.152, 0.08, 0.145), (0.07, 0.042), (1, 0.45, 0.75)))]
    chin = [hull([(-0.03, 0.1, 0.02), (-0.02, 0.08, -0.05), (0.17, 0.07, -0.02), (0.15, 0.06, -0.08), (0.2, 0.0, -0.03)], ramp, 0.014, both=True).set(lift=-0.06),
            *both(horn([(0.16, 0.05, -0.04), (0.19, 0.056, 0.0), (0.19, 0.05, 0.04 + tusk * 2)], tusk, n=5))]
    for bone, parts in (("head", skull), (jaw, chin)):
        for p in parts:
            put(p.scale(1, wide, 1), at, s)
            m.add(p, bone=bone)


def put(p, at, s=1.0):
    """Scales and moves a part with its glow."""
    p.scale(s).move(*at)
    if p.mat == "glow":
        old = p.flat_glow
        p.flat_glow = lambda q: old((np.array(q) - at) / s)
    return p


def gash(path, w, n=(0, 0, 1), stitches=0, glow=True):
    """A wound along the skin: raw lips, violet light between them, stitched with bone if it was ever closed."""
    P, n = [Vector(p) for p in path], Vector(n).normalized()
    k = len(P)
    fat = [0 if i in (0, k - 1) else 1 for i in range(k)]
    out = [tube(P, [(w * f, w * 0.45 * f) if f else 0 for f in fat], 6, "flesh", up=n, smooth=20)]
    if glow:
        c = P[0].lerp(P[-1], 0.5)
        Q = [P[0].lerp(P[1], 0.3), *P[1:-1], P[-1].lerp(P[-2], 0.3)]
        Q = [q + n * w * 0.3 for q in Q]
        out.append(tube(Q, [(w * 0.5 * f, w * 0.32 * f) if f else 0 for f in fat], 6, up=n).glow(CORE, HEX, (P[k // 2] + n * w * 0.5)[:], (P[-1] - P[0]).length * 0.45))
    for i in range(stitches):
        t = (i + 1) / (stitches + 1) * (k - 1)
        a = P[int(t)].lerp(P[min(int(t) + 1, k - 1)], t % 1)
        side = (P[-1] - P[0]).cross(n).normalized() * w * 1.5
        out.append(tube([a - side, a + n * w * 0.62, a + side], [w * 0.16] * 3, 4, "old_bone"))
    return out


LEAN = {"chest": (4, 14, 0), "head": (-10, -8, 6)}   # nobody dead stands straight


def shuffle(m):
    m.info["stride"] = 0.8

    def idle(t):
        b = wave(t)
        return mix(LEAN, {"chest": (3 * b, 2 * wave(t, 1, 0.3), 0), "head": (5 * wave(t, 1, 0.2), 0, 7 * wave(t, 1, 0.1)), "arm.L": (0, 28 + 5 * b, 0), "arm.R": (0, 8 + 6 * wave(t, 1, 0.3), 0), "hips": dict(p=(0, 0, -0.006 * (1 + b)))})

    def walk(t):
        d = mix(LEAN, {"hips": dict(p=(0, 0.02 * wave(t, 1, 0.25), 0.022 * wave(t, 2, 0.1)), r=(7 * wave(t, 1, 0.25), 0, 5 * wave(t))), "chest": (-4 * wave(t, 1, 0.25), 6 + 3 * wave(t, 2), -8 * wave(t)), "head": (-8 * wave(t, 1, 0.15), 0, 4 * wave(t)),
                       "arm.L": (0, -6 + 9 * wave(t, 1, 0.5), 0), "arm.R": (0, 4 + 9 * wave(t), 0)})
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 31, 18)
            d[f"leg.{s}"] = dict(r=(0, a, 0), p=(0, 0, 0.0016 * k))
        return d
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 0.7, walk, True)

    def death(t):
        k = curve(t, (0, 0), (0.55, 1), (0.7, 0.94), (1, 1))
        kn = curve(t, (0, 0), (0.3, 1), (0.7, 0))
        return mix(LEAN, {"root": dict(r=(0, 86 * k, 10 * k), p=(-0.35 * k, 0, 0.13 * k)), "hips": dict(p=(0, 0, -0.1 * kn)), "chest": (0, -14 * k, 12 * k), "head": (0, -30 * k, 24 * k), "arm.L": (0, -70 * k, 30 * k), "arm.R": (0, -40 * k, -50 * k), "leg.L": (0, 24 * kn - 8 * k, 12 * k), "leg.R": (0, -30 * kn, -10 * k)})
    m.clip("death", 0.9, death)


def basic_b():
    m = Model("basic_b", "blight")
    shamble(m, "rot")
    m.bone("glob", (0.44, -0.2, 0.74), "arm.R")
    m.bone("tip", (0.5, -0.2, 0.8), "chest")
    # Bare chest with a gash, a skirt of the team's colour, an old helmet split by what grows under it.
    m.add(rags(0.48, 0.22, (0.17, 0.15), (0.21, 0.21), 8, "white", 8, 0.1).team(), bone="hips")
    m.add(hull([(0.12, 0.1, 0.42), (-0.14, 0.1, 0.42), (0.19, 0.12, 0.66), (-0.2, 0.15, 0.62), (0.06, 0.2, 0.74), (-0.12, 0.2, 0.75), (0.09, 0.08, 0.81), (-0.12, 0.08, 0.84)], "rot", 0.02, both=True).set(lift=-0.04), bone="chest")
    m.add(hull([(0.16, -0.06, 0.6), (0.21, 0.0, 0.62), (0.13, 0.02, 0.48), (0.17, 0.05, 0.6), (0.18, 0.09, 0.7)], bevel=0).glow(CORE, HEX, (0.19, 0.02, 0.6), 0.1), bone="chest")
    head(m)
    half = [(0.2, 0.02, 1.07), (0.19, 0.14, 1.03), (0.04, 0.18, 0.97), (-0.15, 0.16, 0.93), (-0.19, 0.03, 0.96), (0.14, 0.02, 1.14), (0.1, 0.1, 1.15), (-0.08, 0.02, 1.16), (-0.08, 0.11, 1.13), (-0.17, 0.05, 1.08)]
    m.add(hull(half, "iron", 0.014).set(lift=0.1).rot("x", -9, (0, 0.1, 1)), hull(half, "iron", 0.014).scale(1, -1, 1).set(lift=0.05).rot("x", 13, (0, -0.1, 1)), bone="head")
    m.add(tube([(0.19, 0.0, 1.05), (0.05, 0.01, 1.165), (-0.12, 0, 1.15), (-0.2, 0, 1.0)], [0.0, (0.045, 0.025), (0.05, 0.03), 0], 5).glow(CORE, HEX, (0.05, 0, 1.19), 0.22), bone="head")
    for at, d, l, r in (((-0.12, 0.03, 1.1), (-1, 0.3, 0.75), 0.27, 0.07), ((-0.15, -0.05, 1.0), (-1, -0.35, 0.3), 0.26, 0.07)):
        m.add(shard(at, d, l, r), bone="head")
    # A sack of bile on the back, out of which it takes what it throws.
    m.add(lathe([(-0.2, 0), (-0.13, 0.12), (0, 0.18), (0.11, 0.14), (0.17, 0)], 8, "violet", 40, "z").move(-0.25, 0, 0.66), bone="chest")
    m.add(*boil((-0.29, 0.08, 0.77), 0.085, (-0.5, 0.45, 1)), *boil((-0.33, -0.09, 0.72), 0.07, (-0.8, -0.6, 0.8)), bone="chest")
    m.add(rock((0.45, -0.2, 0.745), (0.085, 0.085, 0.085), 3, bevel=0, n=12).glow(PUS, ACID, (0.45, -0.2, 0.83), 0.13), bone="glob")
    shuffle(m)

    def throw(t):
        # It lets go at once, then digs out the next.
        a = curve(t, (0, 1), (0.3, 0.5), (0.55, -0.6), (0.85, 0), (1, 0))
        back = curve(t, (0.3, 0), (0.6, 1), (0.95, 0))
        return mix(LEAN, {"chest": (0, 10 * a, 26 * a), "head": (0, -4 * a, -20 * a), "arm.R": (0, 8 + 44 * a - 100 * back, 0), "arm.L": (0, 28 - 24 * a, 0), "leg.R": (0, -14 * max(0, a), 0), "leg.L": (0, 14 * max(0, a), 0),
                          "glob": dict(s=max(0.001, curve(t, (0, 0), (0.55, 0), (0.75, 1.1), (1, 1))))})
    m.clip("attack", 0.8, throw, hit=0.0)
    m.build()


def giant_walk(t, stride=24, lift=30, sway=5, bob=0.04):
    """Legs and trunk of something heavy: it falls from one foot to the other."""
    d = {"hips": dict(p=(0, bob * wave(t, 1, 0.25), bob * wave(t, 2, 0.12)), r=(sway * wave(t, 1, 0.25), 0, sway * wave(t))),
         "chest": (-sway * 0.8 * wave(t, 1, 0.22), 3 * wave(t, 2, 0.1), -sway * 1.8 * wave(t))}
    for s, ph in (("L", 0.0), ("R", 0.5)):
        a, k = step(t, ph, stride, lift, 0.55)
        d[f"leg.{s}"], d[f"shin.{s}"] = (0, a, 0), (0, k, 0)
    return d


def toes(x, y, size, bone, count=3):
    return [tube([(x, y + (i - (count - 1) / 2) * size * 0.75, size * 0.4), (x + size * 0.55, y + (i - (count - 1) / 2) * size * 0.85, size * 0.38), (x + size * 1.15, y + (i - (count - 1) / 2) * size * 0.9, 0)],
                 [size * 0.3, size * 0.27, 0], 5, "old_bone").on(bone) for i in range(count)]


RAMPS.update({
    "olive": ["#1d2010", "#3e431e", "#6c6f30", "#9c9a4a", "#d6d088"],
    "fur": ["#1c1614", "#3a2f2a", "#665448", "#93806c", "#cdbb9c"],
    "brass": ["#22200f", "#5a4316", "#9c6e20", "#d0a03a", "#f8de88"],
})
LIN.update({k: np.array([lin(h) for h in v]) for k, v in RAMPS.items()})
AMBER, FIRE = "#fff6b4", "#ff9a14"


def bloater():
    m = Model("bloater", "blight")
    m.bone("hips", (-0.05, 0, 0.34))
    m.bone("belly", (0.05, 0, 0.62), "hips")
    m.bone("chest", (-0.12, 0, 0.95), "hips")
    m.bone("head", (0.16, 0, 1.18), "chest")
    m.bone("jaw", (0.2, 0, 1.14), "head")
    m.bone("arm.L", (-0.1, 0.36, 1.08), "chest")
    m.bone("fore.L", (0.02, 0.6, 0.8), "arm.L")
    m.bone("leg.L", (-0.05, 0.22, 0.34), "hips")
    g = "rot"
    skin = fuse([
        tube([(-0.44, 0, 0.6), (-0.2, 0, 0.62), (0.12, 0, 0.6), (0.4, 0, 0.56), (0.55, 0, 0.55)], [(0.2, 0.2), (0.46, 0.42), (0.55, 0.47), (0.42, 0.37), (0.17, 0.16)], 14, g).on("belly"),
        tube([(-0.12, 0, 0.85), (-0.1, 0, 1.05), (-0.02, 0, 1.2)], [(0.42, 0.36), (0.36, 0.28), (0.2, 0.17)], 11, g).on("chest"),
        *both(tube([(-0.12, 0.28, 1.1), (-0.06, 0.52, 0.97), (0.03, 0.62, 0.8)], [0.17, 0.14, 0.09], 8, g).on("arm.L"),
              tube([(0.03, 0.62, 0.83), (0.16, 0.65, 0.68), (0.28, 0.62, 0.6)], [0.095, 0.1, 0.075], 8, g).on("fore.L"),
              tube([(-0.05, 0.2, 0.42), (-0.03, 0.26, 0.22), (0.0, 0.27, 0.06)], [0.19, 0.16, (0.18, 0.08)], 9, g).on("leg.L"))], 0.04, 1200, 3)
    skin.paint = lambda p, n: ("rot_pale", 0.02) if (p[0] - 0.42) / 0.62 + abs(p[1]) * 0.7 + abs(p[2] - 0.62) * 0.9 > 0.12 and p[2] < 1.0 and p[0] > 0.0 and abs(p[1]) < 0.55 else (g, -0.05 + 0.05 * math.sin(p[0] * 23 + p[2] * 15))
    m.add(skin)
    m.add(both(*toes(0.12, 0.27, 0.11, "leg.L")), both(*fist((0.31, 0.62, 0.57), 0.1, "fore.L", d=(0.9, -0.1, -0.35))))
    head(m, (0.2, 0, 1.17), 1.35, jaw="jaw", tusk=0.018, wide=1.05)
    m.add(tube([(0.3, 0.09, 1.52), (0.14, 0.04, 1.565), (-0.03, -0.02, 1.5)], [0, (0.055, 0.03), 0], 5).glow(AMBER, FIRE, (0.14, 0.04, 1.59), 0.15), bone="head")
    # The belly is about to go: cracks full of fire run over the top of it, where they are seen from above.
    on, mid = BVHTree.FromPolygons([tuple(p) for p in skin.v], skin.f), Vector((0.08, 0, 0.62))
    for path, w in (([(0, 62), (12, 44), (-6, 28), (8, 8), (-4, -12)], 0.1), ([(12, 44), (34, 36), (44, 18), (62, 14)], 0.075), ([(-6, 28), (-28, 32), (-42, 14), (-60, 20), (-72, 8)], 0.08), ([(8, 8), (26, -4), (34, -20)], 0.06), ([(-2, 50), (-26, 54), (-50, 46)], 0.055)):
        pts, ns = [], []
        for a, e in path:   # by compass and height, felt for from outside
            a, e = math.radians(a), math.radians(e)
            d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            pts.append(on.ray_cast(mid + d * 2, -d)[0] + d * 0.006)
            ns.append(d)
        k = len(pts)
        n = sum(ns, Vector()).normalized()
        m.add(tube(pts, [w * 0.5] + [(w * 1.05, w * 0.32)] * (k - 2) + [0], 6, "flesh", up=n, smooth=20), bone="belly")
        m.add(tube([p + d * w * 0.17 for p, d in zip(pts, ns)], [w * 0.3] + [(w * 0.62, w * 0.3)] * (k - 2) + [0], 6, up=n).glow(AMBER, FIRE, pts[1][:], 0.38), bone="belly")
    # Boils on the hump, violet round them.
    for at, s, d in (((-0.36, 0.17, 1.12), 0.14, (-0.7, 0.35, 1)), ((-0.4, -0.13, 1.0), 0.17, (-1, -0.3, 0.8)), ((-0.17, -0.22, 1.24), 0.11, (-0.3, -0.5, 1)), ((-0.47, 0.18, 0.78), 0.12, (-1, 0.4, 0.3))):
        m.add(*boil(at, s, d, AMBER, FIRE, n=8), bone="chest")
    for at, d, l, r in (((-0.2, 0.08, 1.25), (-0.5, 0.15, 1), 0.3, 0.08), ((-0.35, 0.03, 1.15), (-1, 0, 0.9), 0.3, 0.085), ((-0.12, 0.27, 1.17), (-0.2, 0.7, 1), 0.22, 0.065), ((-0.3, -0.3, 1.07), (-0.6, -0.9, 0.7), 0.24, 0.07)):
        m.add(shard(at, d, l, r), bone="chest")
    # A strap that no longer meets, and an apron in the team's colour.
    m.add(tube([(-0.02, 0, 0.98), (-0.06, 0, 1.12), (0.02, 0, 1.27)], [(0.46, 0.41), (0.42, 0.35), (0.2, 0.18)], 11, "white", smooth=22).rough(0.025, 4).team(), bone="chest")
    for a, l in ((70, 0.3), (110, 0.4), (150, 0.26), (-75, 0.36), (-120, 0.28), (185, 0.3)):   # torn below
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tuft((-0.06 + 0.38 * c, 0.42 * q, 1.02), (c * 0.5, q * 0.5, -1), l, 0.26, "white", 10, (c, q, 0.4), 0.04).team(), bone="chest")
    m.add(slab([(-0.24, 0.05), (0.24, 0.05), (0.27, -0.16), (0.14, -0.3), (0.05, -0.18), (-0.08, -0.33), (-0.26, -0.2)], 0.04, bevel=0.01).rot("z", 90).rot("y", 14).move(0.42, 0, 0.36).team(), bone="hips")
    m.info["stride"] = 0.75

    def idle(t):
        b = wave(t, 2)
        return {"belly": dict(s=(1 + 0.025 * b, 1 + 0.035 * b, 1 + 0.03 * b)), "chest": (3 * wave(t), 2 * b, 0), "head": (6 * wave(t, 1, 0.2), 0, 8 * wave(t, 1, 0.1)), "jaw": (0, 8 + 6 * b, 0), "arm.L": (4 * b, 0, 0), "arm.R": (-4 * b, 0, 0)}

    def walk(t):
        d = {"hips": dict(p=(0, 0.045 * wave(t, 1, 0.25), 0.03 * wave(t, 2, 0.1)), r=(10 * wave(t, 1, 0.25), 0, 9 * wave(t))), "belly": dict(r=(-5 * wave(t, 1, 0.15), 3 * wave(t, 2), 0), s=(1, 1 + 0.03 * wave(t, 2), 1 - 0.03 * wave(t, 2))), "chest": (-9 * wave(t, 1, 0.22), 6, -10 * wave(t)),
             "head": (0, -4, 6 * wave(t)), "jaw": (0, 12, 0), "arm.L": (0, 16 * wave(t, 1, 0.5), 0), "arm.R": (0, 16 * wave(t), 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            d[f"leg.{s}"] = dict(r=(0, step(t, ph, 28, 0)[0], 0), p=(0, 0, 0.05 * step(t, ph, 28, 1)[1]))
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.3, -1), (0.5, 1), (0.7, 0.7), (1, 0))
        return {"hips": dict(p=(0.12 * k, 0, 0), r=(0, 10 * k, 0)), "belly": dict(s=1 + 0.1 * max(0, -k)), "chest": (0, 14 * k, 0), "head": (0, -12 * k, 0), "jaw": (0, 24 * abs(k), 0), "arm.L": (0, -30 + 30 * (1 - abs(k)) - 40 * max(0, -k), 0), "arm.R": (0, -30 + 30 * (1 - abs(k)) - 40 * max(0, -k), 0)}

    def death(t):   # swells, and is gone but for the legs and what the rest was hung on
        sw = curve(t, (0, 0), (0.32, 1), (0.36, 1.25), (0.42, 0))
        go = curve(t, (0.34, 0), (0.6, 1))
        return {"belly": dict(s=(1 + 0.28 * sw + 0.2 * go, 1 + 0.32 * sw + 0.25 * go, 1 + 0.3 * sw - 0.82 * go), p=(0, 0, -0.38 * go)), "chest": dict(p=(-0.12 * go, 0, -0.62 * go), r=(8 * go, 10 * go, 0), s=(1 + 0.1 * go, 1 + 0.12 * go, 1 - 0.5 * go)),
                "head": dict(p=(0.45 * go, 0.12 * go, -0.1 * go), r=(40 * go, 60 * go, 0), s=1 + 0.3 * go), "jaw": (0, 24 * sw, 0), "arm.L": (-40 * go, -30 * go, 0), "arm.R": (30 * go, 20 * go, 0), "leg.L": (-50 * go, 0, 0), "leg.R": (50 * go, 0, 0), "hips": dict(p=(0, 0, -0.14 * go))}
    m.clip("idle", 1.8, idle, True)
    m.clip("walk", 0.8, walk, True)
    m.clip("attack", 0.7, attack, hit=0.32)
    m.clip("death", 1.0, death)
    m.build()


def sheet(outline, thick, ramp="violet"):
    """A thin skin through points in space, going round; the first is its root."""
    P = [Vector(p) for p in outline]
    n = Vector((0, 0, 0))
    for a, b in zip(P[1:], P[2:]):
        n += (a - P[0]).cross(b - P[0])
    n = n.normalized() * thick / 2
    if n.z < 0:
        P, n = P[::-1], -n
    k = len(P)
    root = P.index(Vector(outline[0]))
    fan = [(root, (root + i) % k, (root + i + 1) % k) for i in range(1, k - 1)]
    return Part([(p + n)[:] for p in P] + [(p - n)[:] for p in P], fan + [(a + k, c + k, b + k) for a, b, c in fan] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], ramp, 25)


def ghoul():
    m = Model("ghoul", "blight", ground=False)
    m.bone("body", (-0.05, 0, 0.55))
    m.bone("head", (0.3, 0, 0.62), "body")
    m.bone("jaw", (0.36, 0, 0.58), "head")
    m.bone("wing.L", (0.02, 0.1, 0.7), "body")
    m.bone("tipw.L", (0.1, 0.44, 0.82), "wing.L")
    m.bone("arm.L", (0.16, 0.14, 0.55), "body")
    m.bone("leg.L", (-0.34, 0.07, 0.46), "body")
    m.bone("shin.L", (-0.56, 0.1, 0.34), "leg.L")
    m.bone("rag", (-0.32, 0, 0.5), "body")
    m.bone("tip", (0.58, 0, 0.62), "head")
    g = "rot"
    skin = fuse([
        tube([(0.32, 0, 0.62), (0.16, 0, 0.61), (0.0, 0, 0.58), (-0.2, 0, 0.51), (-0.4, 0, 0.45)], [(0.08, 0.08), (0.18, 0.13), (0.15, 0.12), (0.085, 0.075), (0.11, 0.08)], 10, g).on("body"),
        *both(tube([(0.16, 0.13, 0.58), (0.2, 0.25, 0.42), (0.36, 0.24, 0.3)], [0.075, 0.052, 0.045], 7, g).on("arm.L"),
              tube([(-0.34, 0.06, 0.47), (-0.46, 0.1, 0.42), (-0.57, 0.11, 0.33)], [0.08, 0.07, 0.045], 7, g).on("leg.L"),
              tube([(-0.55, 0.11, 0.34), (-0.72, 0.1, 0.25), (-0.8, 0.1, 0.14)], [0.047, 0.04, 0.03], 7, g).on("shin.L"))], 0.024, 760, 3)
    skin.paint = lambda p, n: (g, 0.05 * math.sin(p[0] * 32) - (0.08 if n.z < 0 else 0))
    m.add(skin)
    m.add(both(*fist((0.4, 0.235, 0.27), 0.085, "arm.L", ramp="old_bone", d=(0.9, -0.05, -0.5)), *[tube([(-0.8, 0.1 + a, 0.16), (-0.8, 0.1 + a * 1.7, 0.08), (-0.76, 0.1 + a * 1.8, 0.02)], [0.022, 0.018, 0], 4, "old_bone").on("shin.L") for a in (-0.028, 0.028)]))
    head(m, (0.36, 0, 0.62), 0.92, jaw="jaw", tusk=0.022)
    # A cap of bare skull.
    m.add(hull([(0.46, 0.06, 0.83), (0.42, 0.115, 0.79), (0.24, 0.13, 0.77), (0.18, 0.1, 0.78), (0.42, 0.05, 0.89), (0.26, 0.06, 0.92), (0.19, 0.05, 0.87)], "old_bone", 0.014, both=True).set(lift=0.04), bone="head")
    # Wings swept back: an arm, a hand, three long fingers with torn skin between.
    sh, el, wr = (0.0, 0.09, 0.69), (0.08, 0.36, 0.86), (0.18, 0.55, 0.84)
    f1, f2, f3 = (-0.42, 0.665, 0.76), (-0.72, 0.5, 0.68), (-0.74, 0.27, 0.64)
    root = (-0.34, 0.05, 0.58)
    lo = Vector((0, 0, -0.015))
    skins = [sheet([el, wr, f1, (-0.35, 0.52, 0.76), f2], 0.016).set(lift=0.12).on("tipw.L"),
             sheet([el, f2, (-0.5, 0.36, 0.7), f3], 0.016).set(lift=0.02).on("tipw.L"),
             sheet([el, f3, (-0.44, 0.17, 0.62), root, sh], 0.016).set(lift=-0.03).on("wing.L")]
    bones = [tube([sh, el], [0.05, 0.036], 6, "rag").set(lift=0.12).on("wing.L"), tube([el, wr], [0.036, 0.03], 6, "rag").set(lift=0.12).on("tipw.L"),
             *[tube([a, tuple((Vector(a) * 0.45 + Vector(b) * 0.55) + Vector((0, 0, 0.03))), b], [0.028, 0.022, 0], 5, "violet").set(lift=0.22).on("tipw.L") for a, b in ((wr, f1), (el, f2), (el, f3))],
             horn([wr, (0.29, 0.6, 0.86), (0.35, 0.56, 0.8)], 0.032, n=5).on("tipw.L")]
    m.add(both(*skins, *bones))
    for x, z, l in ((0.12, 0.74, 0.2), (0.0, 0.7, 0.23), (-0.13, 0.64, 0.19)):
        m.add(shard((x, 0, z), (-0.85, 0, 1), l, 0.045), bone="body")
    m.add(tube([(0.15, 0, 0.735), (0.03, 0, 0.72), (-0.1, 0, 0.665)], [0, (0.06, 0.025), 0], 6).glow(CORE, HEX, (0.03, 0, 0.74), 0.1), bone="body")
    # A scarf and a rag of the team's colour blown back.
    m.add(tube([(0.26, 0, 0.62), (0.2, 0, 0.62), (0.14, 0, 0.6)], [(0.13, 0.12), (0.19, 0.155), (0.2, 0.155)], 9, smooth=25).team(), bone="body")
    m.add(tube([(-0.24, 0, 0.5), (-0.34, 0, 0.47), (-0.44, 0, 0.44)], [(0.11, 0.1), (0.135, 0.115), (0.15, 0.12)], 8, smooth=25).team(), bone="body")
    for y, a, l in ((0.05, 0.12, 0.34), (-0.05, -0.18, 0.42), (0.0, 0.0, 0.5)):
        m.add(tuft((-0.36, y, 0.55 - abs(y)), (-1, a, 0.0), l, 0.15, "white", 22, thick=0.025).team(), bone="rag")
    m.info["air"] = True

    def flap(t, turns=1, deep=1.0):
        w = wave(t, turns)
        return {"wing.L": (deep * (26 * w + 6), 0, 0), "wing.R": (-deep * (26 * w + 6), 0, 0), "tipw.L": (deep * 24 * wave(t, turns, -0.18), 0, 0), "tipw.R": (-deep * 24 * wave(t, turns, -0.18), 0, 0), "body": dict(p=(0, 0, -0.05 * deep * wave(t, turns, -0.05)))}

    def idle(t):
        return mix(flap(t, 2, 0.9), {"head": (0, 6, 12 * wave(t, 1, 0.1)), "jaw": (0, 8 + 6 * wave(t, 1), 0), "body": (0, -12, 0), "leg.L": (0, -18 + 4 * wave(t), 0), "leg.R": (0, -26 - 4 * wave(t), 0), "shin.L": (0, -14, 0), "shin.R": (0, -10, 0), "arm.L": (0, 6 * wave(t, 1, 0.2), 0), "rag": (0, -14 + 6 * wave(t, 2, 0.2), 5 * wave(t))})

    def walk(t):
        return mix(flap(t), {"head": (0, -6, 0), "jaw": (0, 16, 0), "body": (0, 6, 0), "arm.L": (0, 20 + 5 * wave(t), 0), "arm.R": (0, 26 - 5 * wave(t), 0), "rag": (0, 5 * wave(t, 1, 0.3), 6 * wave(t)), "shin.L": (0, 8 * wave(t), 0), "shin.R": (0, -8 * wave(t), 0)})

    def attack(t):
        k = curve(t, (0, 0), (0.2, -1), (0.42, 1), (0.6, 0.7), (1, 0))
        up, lo = max(0, k), max(0, -k)
        return mix(flap(t, 1, 1.0), {"body": dict(p=(0.2 * k, 0, 0.1 * lo - 0.06 * up), r=(0, -34 * lo + 14 * up, 0)), "head": (0, 24 * lo - 12 * up, 0), "jaw": (0, 34 * abs(k), 0), "arm.L": (0, -70 * lo - 30 * up, 0), "arm.R": (0, -84 * lo - 30 * up, 0), "leg.L": (0, -50 * abs(k), 0), "leg.R": (0, -40 * abs(k), 0)})

    def death(t):
        k = curve(t, (0, 0), (1, 1))
        return mix({"body": dict(p=(0.3 * k, 0, -2.9 * k * k), r=(200 * k, 40 * k, 60 * k)), "wing.L": (70 * k, 0, 0), "wing.R": (-50 * k, 0, 0), "tipw.L": (60 * k, 0, 0), "tipw.R": (-70 * k, 0, 0), "head": (0, -30 * k, 0), "jaw": (0, 30 * k, 0), "arm.L": (0, -40 * k, 0), "leg.L": (0, -40 * k, 0), "leg.R": (0, 20 * k, 0)})
    m.clip("idle", 1.6, idle, True)
    m.clip("walk", 0.6, walk, True)
    m.clip("attack", 0.7, attack, hit=0.26)
    m.clip("death", 0.9, death)
    m.build()


def orc_warlord():
    m = Model("orc_warlord", "blight")
    m.bone("hips", (-0.15, 0, 1.25))
    m.bone("chest", (-0.12, 0, 1.6), "hips")
    m.bone("head", (0.36, 0, 2.62), "chest")
    m.bone("jaw", (0.5, 0, 2.58), "head")
    m.bone("cape", (-0.62, 0, 2.3), "chest")
    m.bone("hem", (-0.95, 0, 1.25), "cape")
    m.bone("flap", (0.35, 0, 1.25), "hips")
    m.bone("arm.L", (0.05, 0.9, 2.4), "chest")
    m.bone("fore.L", (0.35, 1.3, 1.85), "arm.L")
    m.bone("tip", (1.2, 1.05, 2.2), "fore.L")
    m.bone("axe", (0.95, -1.2, 1.5), "fore.R")
    m.bone("leg.L", (-0.1, 0.42, 1.2), "hips")
    m.bone("shin.L", (0.06, 0.5, 0.66), "leg.L")
    g = "olive"
    skin = fuse([
        tube([(-0.2, 0, 1.0), (-0.12, 0, 1.35), (-0.08, 0, 1.7)], [(0.52, 0.42), (0.66, 0.58), (0.7, 0.6)], 12, g).on("hips"),
        tube([(-0.08, 0, 1.6), (-0.1, 0, 2.0), (-0.04, 0, 2.42), (0.1, 0, 2.62)], [(0.7, 0.6), (0.86, 0.64), (0.82, 0.48), (0.4, 0.3)], 12, g).on("chest"),
        tube([(0.05, 0, 2.5), (0.42, 0, 2.62)], [0.36, 0.26], 9, g).on("head"),
        *both(tube([(-0.05, 0.75, 2.42), (0.12, 1.12, 2.25), (0.34, 1.32, 1.86)], [0.4, 0.34, 0.24], 9, g).on("arm.L"),
              tube([(0.34, 1.32, 1.92), (0.62, 1.3, 1.68), (0.86, 1.2, 1.56)], [0.25, 0.29, 0.2], 9, g).on("fore.L"),
              tube([(-0.12, 0.36, 1.25), (0.02, 0.5, 0.92), (0.06, 0.52, 0.6)], [0.38, 0.36, 0.25], 9, g).on("leg.L"),
              tube([(0.06, 0.52, 0.68), (-0.04, 0.53, 0.32), (0.0, 0.53, 0.12)], [0.25, 0.22, (0.24, 0.14)], 9, g).on("shin.L"))], 0.085, 1700, 3)
    skin.paint = lambda p, n: (g, 0.05 * math.sin(p[0] * 9 + p[2] * 7) + (0.07 if p[0] > 0.3 else 0))
    m.add(skin)
    # Legs in wrappings, boots shod with iron.
    m.add(both(tube([(-0.02, 0.52, 0.62), (-0.03, 0.53, 0.4), (-0.02, 0.53, 0.2)], [0.29, 0.31, 0.33], 9, "fur", smooth=25).rough(0.02, 3).set(lift=0.05).on("shin.L"),
               hull([(-0.28, 0.3, 0), (-0.28, 0.76, 0), (0.4, 0.3, 0), (0.4, 0.78, 0), (0.55, 0.54, 0.02), (-0.24, 0.34, 0.3), (-0.24, 0.72, 0.3), (0.25, 0.36, 0.3), (0.25, 0.7, 0.3)], "leather", 0.04).set(lift=-0.18).on("shin.L"),
               hull([(0.3, 0.28, 0.0), (0.3, 0.8, 0.0), (0.58, 0.54, 0.0), (0.28, 0.34, 0.27), (0.28, 0.74, 0.27), (0.5, 0.54, 0.14)], "iron", 0.025).set(lift=0.1).on("shin.L")))
    # Head: tusks, war paint, a crest in the team's colour from brow to nape.
    head(m, (0.5, 0, 2.62), 2.1, g, "jaw", 0.034, 1.1)
    m.add(both(hull([(0.42, 0.28, 2.94), (0.3, 0.3, 2.92), (0.34, 0.3, 3.04), (0.16, 0.62, 3.05), (0.36, 0.4, 2.9)], g, 0.02),
               tube([(0.88, 0.2, 2.75), (0.8, 0.31, 2.86), (0.62, 0.35, 2.94)], [0, 0.045, 0], 4, "white").team()), bone="head")
    for i in range(6):
        x, z = 0.74 - i * 0.15, (3.17, 3.21, 3.22, 3.2, 3.08, 2.9)[i]
        m.add(tuft((x, 0, z - 0.06), (-0.55 - 0.14 * i, 0, 1 - 0.13 * i), 0.55 - 0.02 * i, 0.26, "white", 20, (1, 0, 0.6), 0.09).rot("x", (-6, 7)[i % 2], (x, 0, z)).set(lift=-0.05 + 0.03 * (i % 3)).team(), bone="head")
        m.add(both(tuft((x, 0.05, z - 0.08), (-0.6 - 0.14 * i, 0.42, 0.9 - 0.13 * i), 0.36, 0.2, "ink", 20, (0.5, 1, 0.4), 0.06).set(lift=0.3)), bone="head")
    # A mantle of fur over the shoulders and down the back.
    rnd = random.Random(21)
    for row, (n, lift, r1, l) in enumerate(((11, 2.32, 0.98, 0.58), (10, 2.5, 0.8, 0.56), (8, 2.68, 0.55, 0.5))):
        for k in range(n):
            a = math.radians(180 + (k - (n - 1) / 2) * 236 / (n - 1))
            c, q = math.cos(a), math.sin(a)
            m.add(tuft((-0.1 + 0.66 * r1 * c, 1.02 * r1 * q, lift), (c * 0.8, q * 0.85, -0.5 + 0.22 * row), l * rnd.uniform(0.85, 1.2), 0.4, "fur", 42, (0.2 * c, 0.2 * q, 1), 0.07).set(lift=-0.02 + 0.07 * row + rnd.uniform(-0.08, 0.05)), bone="chest")
    for bone, x0, x1, z0, z1, a, b in (("cape", -0.72, -0.98, 2.3, 1.22, 0.62, 0.72), ("hem", -0.95, -1.15, 1.28, 0.42, 0.72, 0.8)):
        m.add(hull([(x0, a, z0), (x0 - 0.12, a * 0.5, z0), (x1, b, z1), (x1 - 0.14, b * 0.5, z1 - 0.1), (x1 - 0.05, 0, z1 + (0.1 if bone == "hem" else 0)), (x0 + 0.08, a, z0), (x1 + 0.08, b, z1), (x0 - 0.05, 0, z0)], "rag", 0.03, both=True).set(lift=0.06), bone=bone)
    for y in (-0.6, -0.3, 0.02, 0.34, 0.62):
        m.add(tuft((-1.17, y, 0.5), (-0.25, y * 0.15, -1), rnd.uniform(0.3, 0.42), 0.34, "rag", 5, (-1, 0, 0), 0.06), bone="hem")
    # Iron over the shoulders, each with its spikes.
    for q in (1, -1):
        p = [hull([(-0.34, -0.34, -0.12), (0.36, -0.34, -0.12), (-0.3, 0.42, -0.26), (0.34, 0.42, -0.26), (-0.24, -0.26, 0.14), (0.27, -0.26, 0.14), (-0.22, 0.2, 0.1), (0.25, 0.2, 0.1)], "iron", 0.045).set(lift=0.06),
             hull([(-0.3, 0.3, -0.24), (0.3, 0.3, -0.24), (-0.25, 0.56, -0.5), (0.26, 0.56, -0.5), (-0.27, 0.42, -0.14), (0.28, 0.42, -0.14), (-0.2, 0.62, -0.42), (0.22, 0.62, -0.42)], "iron", 0.03).set(lift=0.0),
             horn([(0.0, -0.02, 0.08), (0.0, 0.1, 0.4), (-0.06, 0.02, 0.66)], 0.13, n=7), horn([(0.02, 0.32, -0.05), (0.02, 0.54, 0.14), (-0.03, 0.6, 0.4)], 0.1, n=6),
             tube([(0.16, -0.2, 0.15), (0.14, 0.18, 0.11), (0.2, 0.44, -0.18)], [(0.055, 0.02)] * 3, 4, "white").team()]
        for x in p:
            if q < 0:
                x.scale(1, -1, 1)
            m.add(x.move(0.02, q * 0.98, 2.66), bone="arm.L" if q > 0 else "arm.R")
    # The growth has him too: the spine through the fur, and hex light in it.
    m.add(*gash([(-0.15, 0, 2.98), (-0.42, 0, 2.93), (-0.72, 0, 2.7), (-0.92, 0, 2.38)], 0.19, (-0.7, 0, 1)), bone="chest")
    for x, y, z, d, l, r in ((-0.35, 0.3, 2.85, (-0.6, 0.35, 1), 0.72, 0.15), (-0.35, -0.3, 2.85, (-0.6, -0.35, 1), 0.62, 0.14), (-0.68, 0.33, 2.62, (-1, 0.45, 0.8), 0.78, 0.16), (-0.68, -0.33, 2.62, (-1, -0.45, 0.8), 0.84, 0.16), (-0.88, 0.26, 2.3, (-1, 0.4, 0.3), 0.5, 0.13), (-0.88, -0.26, 2.3, (-1, -0.4, 0.3), 0.5, 0.13)):
        m.add(shard((x, y, z), d, l, r), bone="chest")
    # Belt with a skull, tabard, paint on the belly.
    m.add(tube([(-0.17, 0, 1.18), (-0.15, 0, 1.34)], [(0.68, 0.6), (0.7, 0.62)], 12, "leather", smooth=30).bevel(0.025).set(lift=-0.15), bone="hips")
    m.add(hull([(0.42, 0.12, 1.18), (0.42, 0.17, 1.36), (0.46, 0.1, 1.46), (0.6, 0.1, 1.36), (0.6, 0.06, 1.18), (0.58, 0.08, 1.12)], "old_bone", 0.025, both=True), both(hull([(0.6, 0.04, 1.28), (0.6, 0.11, 1.31), (0.62, 0.07, 1.36), (0.55, 0.07, 1.3)], "ink", 0)), bone="hips")
    m.add(slab([(-0.34, 0.05), (0.34, 0.05), (0.38, -0.45), (0.22, -0.8), (0.08, -0.6), (-0.06, -0.86), (-0.2, -0.62), (-0.36, -0.76)], 0.07, bevel=0.015).rot("z", 90).rot("y", -9).move(0.46, 0, 1.2).team(), bone="flap")
    for y in (-0.2, 0.02, 0.24):
        m.add(tube([(0.545, y, 1.92), (0.6, y + 0.03, 1.74), (0.55, y + 0.05, 1.54)], [0, (0.055, 0.03), 0], 4, "white", up=(1, 0, 0)).team(), bone="chest")
    # Bracers and hands.
    m.add(both(tube([(0.5, 1.31, 1.78), (0.66, 1.28, 1.655), (0.8, 1.22, 1.585)], [0.31, 0.34, 0.27], 9, "leather", smooth=28).bevel(0.02, 40).set(lift=-0.15).on("fore.L"),
               horn([(0.62, 1.56, 1.74), (0.56, 1.76, 1.86), (0.4, 1.84, 1.98)], 0.08, n=6).on("fore.L")))
    m.add(*fist((0.95, 1.14, 1.56), 0.25, "fore.L", g, d=(0.9, -0.2, 0.35), spread=1.2))
    m.add(hull([(0.78, -1.36, 1.38), (0.78, -1.04, 1.38), (1.1, -1.36, 1.36), (1.1, -1.04, 1.36), (0.78, -1.34, 1.7), (0.78, -1.06, 1.7), (1.08, -1.34, 1.66), (1.08, -1.06, 1.66), (1.16, -1.2, 1.5)], g, 0.05).set(lift=0.05), bone="fore.R")
    # The hex he throws: a white heart in violet, slivers going round it.
    orb = (1.2, 1.06, 2.16)
    m.add(lathe([(-0.13, 0), (-0.09, 0.1), (0, 0.13), (0.09, 0.1), (0.13, 0)], 8, axis="z").move(orb[0], orb[1], orb[2] + 0.12).glow("#ffffff", CORE, (orb[0], orb[1], orb[2] + 0.24), 0.25), bone="tip")
    for k in range(5):
        a = 2 * math.pi * k / 5
        p = Vector(orb) + Vector((0.27 * math.cos(a), 0.27 * math.sin(a), 0.04 * (k % 2)))
        m.add(tube([p, p + Vector((-0.16 * math.sin(a), 0.16 * math.cos(a), 0.05)), p + Vector((-0.3 * math.sin(a) - 0.12 * math.cos(a), 0.3 * math.cos(a) - 0.12 * math.sin(a), 0.14))], [0, 0.065, 0], 4).glow("#d58cff", HEX, p[:], 0.3), bone="tip")
    # Axe: as long as he is tall, held out aslant so that it is seen from above.
    haft = tube([(-1.35, 0, 0), (-0.4, 0, 0.02), (0.5, 0, -0.01), (1.32, 0, 0)], [0.065, 0.075, 0.075, 0.07], 7, "bark_dark")
    wraps = [lathe([(-0.09, 0.09), (0.09, 0.09)], 7, "leather").move(x) for x in (-0.3, 0.32)]
    cap = [shard((-1.3, 0, 0), (-1, 0, 0), 0.4, 0.12, "iron"), lathe([(-0.24, 0.12), (-0.2, 0.16), (0.2, 0.16), (0.24, 0.12)], 8, "iron", 25).move(1.05).set(lift=0.08)]
    big = slab([(0.84, 0.1), (0.7, 0.5), (0.36, 0.9), (0.78, 0.98), (1.16, 0.92), (1.52, 0.72), (1.78, 0.36), (1.4, 0.42), (1.26, 0.1)], 0.13, "iron", 0.035, 0.86, "xy").set(lift=0.04)
    edge = slab([(0.3, 0.915), (0.78, 1.06), (1.2, 1.0), (1.6, 0.77), (1.85, 0.33), (1.52, 0.68), (1.14, 0.88), (0.76, 0.94)], 0.09, bevel=0, plane="xy").glow(CORE, HEX, (1.2, 0.93, 0), 0.75)
    pick = tube([(1.05, -0.08, 0), (1.05, -0.36, 0), (0.88, -0.72, 0)], [(0.17, 0.07), (0.12, 0.06), 0], 6, "iron", up=(0, 0, 1)).set(lift=0.05)
    rune = [tube([(1.0 + d, 0.3, 0.075), (1.06 + d * 1.6, 0.48, 0.08), (1.0 + d * 2.2, 0.68, 0.075)], [0, (0.035, 0.02), 0], 4).glow(CORE, HEX, (1.0 + d, 0.48, 0.1), 0.2) for d in (-0.05, 0.1)]
    m.add([(p if p.mat != "glow" else p).rot("x", 180 + 20).rot("y", -38).rot("z", 8).move(0.95, -1.2, 1.5) for p in (haft, *wraps, *cap, big, pick)], bone="axe")
    for p in (edge, *rune):   # glow is set by place, so keep where it was
        old, was = p.flat_glow, p.v.copy()
        p.rot("x", 180 + 20).rot("y", -38).rot("z", 8).move(0.95, -1.2, 1.5)
        back = {tuple(np.round(b, 5)): old(a) for a, b in zip(was, p.v)}
        p.flat_glow = lambda q, back=back: back[tuple(np.round(q, 5))]
        m.add(p, bone="axe")
    m.info["stride"] = 1.9

    def orbit(t, s=1.0, turns=1):
        return {"tip": dict(r=(0, 0, 360 * turns * t), s=s)}

    def idle(t):
        b = wave(t)
        return {**orbit(t), "hips": dict(p=(0, 0, -0.018 * (1 + b))), "chest": (0, 1.6 * b, 2 * wave(t, 1, 0.3)), "head": (0, -2 * b, 9 * wave(t, 1, 0.35)), "jaw": (0, 3 + 3 * b, 0), "arm.L": (0, 4 * wave(t, 1, 0.2), 0), "fore.L": (0, -6 + 5 * wave(t, 1, 0.3), 0), "arm.R": (0, 2 * wave(t, 1, 0.1), 0), "cape": (0, 2 * wave(t, 1, 0.1), 0), "hem": (0, 4 * wave(t), 0), "flap": (0, 3 * b, 0)}

    def walk(t):
        return mix(orbit(t), giant_walk(t, 26, 32, 4, 0.06), {"chest": (0, 5, 0), "head": (0, -5, 6 * wave(t)), "arm.L": (0, 9 * wave(t, 1, 0.5), 0), "arm.R": (0, 9 * wave(t), 0), "cape": (0, 9 + 4 * wave(t, 2), 0), "hem": (0, 8 + 8 * wave(t, 2, -0.2), 0), "flap": (0, -10 + 12 * wave(t, 2), 0)})

    def attack(t):   # throws the hex, gathers the next
        k = curve(t, (0, 0.6), (0.1, 1), (0.35, 0.8), (0.7, -0.35), (1, 0))
        k -= 0.6 * curve(t, (0, 1), (0.1, 0))
        s = curve(t, (0, 1), (0.05, 0.02), (0.4, 0.02), (0.85, 1.15), (1, 1))
        return {**orbit(t, s), "hips": dict(p=(0.1 * k, 0, 0), r=(0, 3 * k, 0)), "chest": (0, 7 * k, -20 * k), "head": (0, -4 * k, 16 * k), "jaw": (0, 24 * max(0, k), 0), "arm.L": (0, -34 * k, 0), "fore.L": (0, 18 * k, 0), "arm.R": (0, 12 * k, 0), "cape": (0, -6 * k, 0), "hem": (0, -10 * k, 0)}

    def cast(t):   # both arms up, the axe over all, then brought down
        up = curve(t, (0, 0), (0.35, 1), (0.62, 1), (0.74, 0))
        dn = curve(t, (0.6, 0), (0.74, 1), (0.86, 1), (1, 0))
        shake = up * wave(t, 12) * (1 if 0.3 < t < 0.65 else 0)
        return {**orbit(t, 1 + 1.3 * up - 0.7 * dn, 2), "hips": dict(p=(0, 0, 0.06 * up - 0.1 * dn)), "chest": (0, -16 * up + 14 * dn + shake, 0), "head": (0, -16 * up + 4 * dn, 0), "jaw": (0, 34 * up, 0), "arm.L": (0, -92 * up - 10 * dn, 0), "fore.L": (0, -24 * up, 0), "arm.R": (0, -82 * up - 12 * dn, 0), "fore.R": (0, -20 * up, 0), "axe": (0, 58 * up + 10 * dn, 0),
                "cape": (0, 16 * up, 0), "hem": (0, 20 * up + 6 * shake, 0), "flap": (0, -10 * up, 0)}

    def death(t):
        kn = curve(t, (0, 0), (0.35, 1), (1, 1))
        k = curve(t, (0.42, 0), (0.75, 1), (0.83, 0.95), (0.9, 1))
        f = kn * (1 - k)
        return {"tip": dict(s=max(0.001, curve(t, (0, 1), (0.1, 1.8), (0.25, 0))), r=(0, 0, 200 * t)), "root": dict(r=(0, 78 * k, 0), p=(-0.8 * k, 0, 0.35 * k)), "hips": dict(p=(0, 0, -0.42 * f)), "leg.L": (0, -46 * f, 0), "shin.L": (0, 94 * f, 0), "leg.R": (0, -46 * f + 8 * k, 0), "shin.R": (0, 94 * f, 0), "chest": (0, 10 * f, 8 * k), "head": (0, 20 * f - 34 * k, 16 * k), "jaw": (0, 24 * kn, 0),
                "arm.L": (0, 20 * f - 50 * k, 10 * k), "arm.R": (0, 24 * f - 118 * k, -14 * k), "axe": (0, 52 * k, 0), "cape": (0, 10 * f, 0)}
    m.clip("idle", 3.2, idle, True)
    m.clip("walk", 1.0, walk, True)
    m.clip("attack", 1.1, attack, hit=0.05)
    m.clip("cast", 1.8, cast, hit=1.3)
    m.clip("death", 1.9, death)
    m.build()
