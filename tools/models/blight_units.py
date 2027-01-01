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
