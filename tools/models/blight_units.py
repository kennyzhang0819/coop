"""The Blight: rotten skin melted into one, violet growths on every back, bone where it broke through, the team's colour in rags."""
import math

from kit import *

RAMPS.update({
    "rot": ["#18251a", "#33502c", "#5c803c", "#90ad55", "#d3e08e"],
    "rot_dark": ["#101c1b", "#1f3a34", "#38624a", "#5d8a5e", "#a3c488"],
    "rot_pale": ["#33372f", "#5c604c", "#8d9070", "#b9b994", "#e8e6c4"],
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


def basic():
    m = Model("basic", "blight")
    shamble(m, "rag")
    m.add(rags(0.5, 0.24, (0.17, 0.15), (0.2, 0.2), 8, "rag", 3, 0.09), bone="hips")
    m.add(hull([(0.13, 0.1, 0.42), (-0.15, 0.1, 0.42), (0.17, 0.13, 0.66), (-0.2, 0.15, 0.62), (0.07, 0.2, 0.75), (-0.12, 0.2, 0.76), (0.1, 0.08, 0.8), (-0.12, 0.08, 0.84)], "rag", 0.02, both=True), bone="chest")
    # Ribs through the shirt, one side only: it is what the wound is.
    m.add(*[tube([(0.13, 0.02, z), (0.19, 0.08, z + 0.01), (0.12, 0.17, z + 0.03)], [0.016, 0.02, 0.016], 4, "old_bone") for z in (0.5, 0.57)], bone="chest")
    # A scarf in the team's colour, torn, over both shoulders.
    m.add(rags(0.86, 0.66, (0.15, 0.17), (0.29, 0.33), 9, "white", 5, 0.09, -0.02, -0.04).team(), bone="chest")
    head(m)
    m.add(tube([(0.13, -0.02, 1.08), (0.1, -0.1, 1.06), (0.03, -0.15, 0.97)], [0.0, 0.03, 0.0], 4, "flesh"), bone="head")
    # Violet growth out of the skull and down the back.
    for at, d, l, r in (((-0.04, 0, 1.08), (-0.55, 0.1, 1), 0.3, 0.085), ((-0.12, 0.06, 1.0), (-1, 0.45, 0.6), 0.29, 0.08), ((-0.12, -0.07, 0.99), (-1, -0.5, 0.45), 0.25, 0.075), ((0.05, -0.07, 1.09), (-0.2, -0.5, 1), 0.2, 0.06)):
        m.add(shard(at, d, l, r), bone="head")
    m.add(tube([(-0.02, 0.0, 1.1), (-0.1, 0.0, 1.11), (-0.17, 0.01, 1.05)], [0, (0.055, 0.045), 0], 5).glow(CORE, HEX, (-0.1, 0, 1.15), 0.09), bone="head")
    m.add(shard((-0.14, 0.05, 0.76), (-1, 0.3, 0.5), 0.27, 0.075), shard((-0.15, -0.08, 0.66), (-1, -0.35, 0.25), 0.24, 0.065), bone="chest")
    shuffle(m)
    m.clip("attack", 0.7, claw, hit=0.2)
    m.build()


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


def claw(t):
    a, b = curve(t, (0, 0), (0.18, -1), (0.34, 1), (0.6, 0.6), (1, 0)), curve(t, (0, 0), (0.3, -0.6), (0.5, 1), (0.7, 0.5), (1, 0))
    return mix(LEAN, {"hips": dict(p=(0.07 * max(0, a), 0, 0)), "chest": (0, 12 * a, -20 * a + 14 * b), "head": (0, -10 * a, 10 * a), "arm.L": (0, 28 + 50 * a, -14 * a), "arm.R": (0, 8 + 46 * b, 14 * b), "leg.L": (0, -16 * a, 0), "leg.R": (0, 14 * a, 0)})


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


def runner():
    m = Model("runner", "blight")
    m.bone("body", (-0.12, 0, 0.44))
    m.bone("chest", (0.08, 0, 0.5), "body")
    m.bone("head", (0.24, 0, 0.56), "chest")
    m.bone("jaw", (0.27, 0, 0.5), "head")
    m.bone("gut", (-0.28, 0, 0.4), "body")
    m.bone("gut2", (-0.46, 0, 0.26), "gut")
    m.bone("legF.L", (0.14, 0.17, 0.52), "chest")
    m.bone("shinF.L", (0.12, 0.27, 0.28), "legF.L")
    m.bone("legB.L", (-0.22, 0.12, 0.4), "body")
    m.bone("shinB.L", (-0.1, 0.24, 0.27), "legB.L")
    g = "rot"
    skin = fuse([
        tube([(0.24, 0, 0.56), (0.1, 0, 0.54), (-0.02, 0, 0.5)], [(0.1, 0.09), (0.19, 0.15), (0.13, 0.12)], 10, g).on("chest"),
        tube([(0.02, 0, 0.51), (-0.14, 0, 0.47), (-0.3, 0, 0.41)], [(0.13, 0.12), (0.095, 0.085), (0.12, 0.1)], 10, g).on("body"),
        *both(tube([(0.12, 0.14, 0.56), (0.09, 0.25, 0.43), (0.12, 0.28, 0.27)], [0.09, 0.062, 0.05], 7, g).on("legF.L"),
              tube([(0.12, 0.28, 0.29), (0.2, 0.27, 0.14), (0.26, 0.26, 0.05)], [0.052, 0.05, (0.07, 0.045)], 7, g).on("shinF.L"),
              tube([(-0.26, 0.08, 0.42), (-0.17, 0.2, 0.38), (-0.08, 0.25, 0.27)], [0.1, 0.082, 0.05], 7, g).on("legB.L"),
              tube([(-0.08, 0.25, 0.29), (-0.24, 0.24, 0.13), (-0.2, 0.24, 0.045)], [0.05, 0.04, (0.06, 0.042)], 7, g).on("shinB.L"))], 0.026, 760, 3)
    skin.paint = lambda p, n: (g, (-0.16 if p[2] < 0.2 else 0) + 0.06 * math.sin(p[0] * 30))
    m.add(skin)
    m.add(both(*fist((0.29, 0.26, 0.05), 0.075, "shinF.L"), *[tube([(-0.17, 0.24 + a, 0.05), (-0.06, 0.24 + a * 1.5, 0.0)], [0.022, 0], 5, "old_bone").on("shinB.L") for a in (-0.03, 0.03)]))
    head(m, (0.29, 0, 0.55), 0.95, jaw="jaw", tusk=0.024)
    m.add(*gash([(0.33, -0.11, 0.8), (0.27, -0.05, 0.825), (0.2, 0.03, 0.835)], 0.04, (0, -0.2, 1), 2, False), bone="head")
    # The spine is through the skin, violet spikes in place of ribs.
    for x, z, l, r, b in ((0.16, 0.66, 0.2, 0.06, "chest"), (0.05, 0.65, 0.29, 0.07, "chest"), (-0.09, 0.57, 0.26, 0.062, "body"), (-0.2, 0.5, 0.2, 0.052, "body")):
        m.add(shard((x, 0, z), (-0.75, 0.0, 1), l, r), bone=b)
        m.add(both(shard((x - 0.01, 0.07, z - 0.03), (-0.6, 0.75, 0.6), l * 0.7, r * 0.75)), bone=b)
    m.add(tube([(0.2, 0, 0.655), (0.03, 0, 0.68), (-0.12, 0, 0.59)], [0, (0.075, 0.03), 0], 6).glow(CORE, HEX, (0.03, 0, 0.7), 0.13), bone="chest")
    # What is left of its shirt, and what it drags along.
    m.add(tube([(0.02, 0, 0.51), (-0.08, 0, 0.49), (-0.14, 0, 0.47)], [(0.155, 0.135), (0.135, 0.115), (0.125, 0.105)], 9, "white", smooth=25).team(), bone="body")
    for q in (1, -1):
        m.add(tuft((-0.08, q * 0.11, 0.52), (-0.8, q * 0.55, -0.05), 0.24, 0.15, "white", 40, (0, q, 0.6)).team(), bone="body")
    m.add(tube([(-0.3, 0, 0.42), (-0.4, 0.03, 0.36), (-0.48, 0, 0.26)], [0.085, 0.05, 0.062], 6, "flesh"), bone="gut")
    m.add(tube([(-0.46, 0, 0.27), (-0.56, -0.05, 0.17), (-0.66, 0.0, 0.12), (-0.8, 0.03, 0.05)], [0.055, 0.042, 0.055, 0], 6, "flesh"), bone="gut2")
    m.info["stride"] = 1.5

    def legs(t, order, stride, lift):
        d = {}
        for n, ph in zip(("legF.L", "legF.R", "legB.L", "legB.R"), order):
            a, k = step(t, ph, stride, lift, 0.45)
            d[n], d[n.replace("leg", "shin")] = (0, a, 0), (0, k if "F" in n else k * 0.7, 0)
        return d

    def idle(t):   # it twitches
        tw = curve(t, (0.5, 0), (0.54, 1), (0.6, -0.4), (0.66, 0))
        b = wave(t, 2)
        return {"chest": (0, 2 * b, 0), "head": (16 * tw + 5 * wave(t), 0, 12 * wave(t, 1, 0.3)), "jaw": (0, 8 + 6 * b, 0), "gut": (0, 0, 9 * wave(t)), "gut2": (0, 0, 14 * wave(t, 1, -0.2)), "body": dict(p=(0, 0, 0.006 * b))}

    def walk(t):   # a gallop on its hands
        d = legs(t, (0.0, 0.12, 0.5, 0.62), 42, 55)
        d.update({"body": dict(p=(0, 0, 0.055 * wave(t, 1, 0.1)), r=(0, -10 * wave(t, 1, 0.3), 0)), "chest": (0, 13 * wave(t, 1, 0.3), 0), "head": (0, 6 - 8 * wave(t, 1, 0.3), 0), "jaw": (0, 20, 0), "gut": (0, 12 * wave(t, 1, 0.1), 10 * wave(t)), "gut2": (0, 14 * wave(t, 1, -0.1), 16 * wave(t, 1, -0.2))})
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.2, -1), (0.38, 1), (0.55, 0.8), (1, 0))
        up, lo = max(0, k), max(0, -k)
        return {"body": dict(p=(0.16 * k, 0, 0.1 * up - 0.05 * lo), r=(0, -20 * up + 5 * lo, 0)), "head": (0, 14 * up - 10 * lo, 0), "jaw": (0, 34 * abs(k), 0), "legF.L": (0, -70 * up, -14 * up), "legF.R": (0, -84 * up, 14 * up), "shinF.L": (0, 30 * up, 0),
                "legB.L": (0, 26 * up, 0), "legB.R": (0, 20 * up, 0), "gut": (0, -20 * k, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.55, 1), (0.7, 0.93), (1, 1))
        return {"root": dict(r=(-100 * k, 0, 16 * k), p=(0.1 * k, 0.1 * k, 0.17 * k)), "head": (0, 26 * k, 20 * k), "jaw": (0, 26 * k, 0), "legF.L": (0, -30 * k, 0), "legF.R": (0, -60 * k, 0), "shinF.R": (0, 50 * k, 0), "legB.L": (0, 30 * k, 0), "legB.R": (0, 10 * k, 0), "gut": (0, 0, -24 * k), "gut2": (0, 0, 30 * k)}
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.5, attack, hit=0.18)
    m.clip("death", 0.8, death)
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


def brute():
    m = Model("brute", "blight")
    m.bone("hips", (-0.05, 0, 0.72))
    m.bone("chest", (0.0, 0, 0.92), "hips")
    m.bone("head", (0.42, 0, 1.42), "chest")
    m.bone("jaw", (0.5, 0, 1.36), "head")
    m.bone("flap", (0.3, 0, 0.72), "hips")
    m.bone("arm.L", (0.1, 0.62, 1.42), "chest")
    m.bone("fore.L", (0.22, 0.88, 0.98), "arm.L")
    m.bone("club", (0.56, -0.86, 0.6), "fore.R")
    m.bone("leg.L", (0, 0.27, 0.68), "hips")
    m.bone("shin.L", (0.1, 0.34, 0.38), "leg.L")
    g = "rot_dark"
    skin = fuse([
        tube([(-0.08, 0, 0.55), (-0.04, 0, 0.75), (0.0, 0, 0.98)], [(0.33, 0.27), (0.42, 0.36), (0.46, 0.4)], 12, g).on("hips"),
        tube([(0.0, 0, 0.92), (-0.02, 0, 1.2), (0.05, 0, 1.45), (0.18, 0, 1.58)], [(0.46, 0.4), (0.58, 0.46), (0.56, 0.36), (0.26, 0.2)], 12, g).on("chest"),
        tube([(0.15, 0, 1.45), (0.42, 0, 1.46)], [0.3, 0.2], 9, g).on("head"),
        *both(tube([(0.02, 0.5, 1.46), (0.12, 0.78, 1.26), (0.22, 0.89, 0.96)], [0.29, 0.25, 0.17], 9, g).on("arm.L"),
              tube([(0.22, 0.89, 1.0), (0.4, 0.89, 0.78), (0.54, 0.86, 0.62)], [0.18, 0.21, 0.14], 9, g).on("fore.L"),
              tube([(-0.02, 0.22, 0.74), (0.06, 0.32, 0.54), (0.1, 0.35, 0.36)], [0.23, 0.22, 0.17], 9, g).on("leg.L"),
              tube([(0.1, 0.35, 0.42), (0.02, 0.36, 0.2), (0.06, 0.36, 0.06)], [0.17, 0.15, (0.2, 0.09)], 9, g).on("shin.L"))], 0.05, 1700, 3)
    skin.paint = lambda p, n: ("rot_pale", -0.1) if p[0] > 0.24 and abs(p[1]) < 0.3 and p[2] < 1.2 and n.x > 0.5 else (g, 0.05 * math.sin(p[0] * 17 + p[2] * 11) + 0.04)
    m.add(skin)
    m.add(both(*toes(0.2, 0.36, 0.14, "shin.L")))
    rnd = random.Random(4)
    head(m, (0.52, 0, 1.4), 1.75, "rot", "jaw", 0.026, 1.05)
    m.add(*gash([(0.72, -0.2, 1.84), (0.58, -0.12, 1.885), (0.4, 0.02, 1.9)], 0.06, (0, -0.25, 1), 3, False), bone="head")
    # The back has burst: a long wound with violet light in it, bone and growth round it.
    m.add(*gash([(0.1, 0.02, 1.8), (-0.12, 0.05, 1.76), (-0.36, 0.03, 1.55), (-0.52, 0.0, 1.22)], 0.15, (-0.6, 0, 1)), bone="chest")
    for x, y, z, d, l, r in ((-0.05, 0.24, 1.74, (-0.4, 0.5, 1), 0.44, 0.1), (-0.05, -0.22, 1.75, (-0.5, -0.4, 1), 0.36, 0.09), (-0.33, 0.24, 1.55, (-1, 0.5, 0.7), 0.46, 0.11), (-0.33, -0.22, 1.54, (-1, -0.45, 0.8), 0.52, 0.11), (-0.48, 0.17, 1.22, (-1, 0.4, 0.3), 0.32, 0.09), (-0.48, -0.17, 1.24, (-1, -0.5, 0.2), 0.28, 0.085)):
        m.add(shard((x, y, z), d, l, r), bone="chest")
    for q, x, z in ((1, 0.24, 1.18), (1, 0.28, 1.05), (-1, 0.26, 1.12)):
        m.add(tube([(x + 0.12, q * 0.12, z), (x + 0.16, q * 0.26, z + 0.03), (x - 0.02, q * 0.42, z + 0.07)], [0.03, 0.04, 0.03], 5, "old_bone"), bone="chest")
    # Plates nailed onto one shoulder, the team's hide on the other.
    for i, (y, z, a) in enumerate(((0.6, 1.72, 18), (0.84, 1.52, 48))):
        plate = hull([(0.25, -0.17, 0), (0.25, 0.17, -0.02), (-0.25, -0.2, 0), (-0.27, 0.18, 0), (0.17, -0.12, 0.08), (0.17, 0.12, 0.08), (-0.18, -0.14, 0.09), (-0.18, 0.12, 0.09)], "iron", 0.022).set(lift=0.08)
        rivets = [horn([(x, 0, 0.06), (x - 0.02, 0, 0.17), (x - 0.06, 0, 0.27)], 0.06, "old_bone", 5) for x in (-0.12, 0.12)]
        m.add([p.rot("x", -a).move(0.07, y, z - 0.03) for p in (plate, *rivets)], bone="arm.L")
    hide = tube([(0.05, -0.36, 1.74), (0.07, -0.62, 1.74), (0.1, -0.88, 1.57), (0.14, -1.06, 1.28)], [(0.2, 0.05), (0.32, 0.1), (0.36, 0.13), (0.3, 0.07)], 10, smooth=20)
    hide.rough(0.022, 6).team()
    m.add(hide, bone="arm.R")
    for x, l in ((-0.12, 0.2), (0.05, 0.3), (0.22, 0.17), (0.36, 0.24)):
        m.add(tuft((x + 0.02, -1.03, 1.34), (0.1, -0.35, -1), l, 0.2, "white", 12, (0, -1, 0.2), 0.05).team(), bone="arm.R")
    for x, y, z in ((-0.1, -0.76, 1.74), (0.08, -0.79, 1.76), (0.27, -0.76, 1.735)):   # held by nails of bone
        m.add(horn([(x, y, z - 0.05), (x, y - 0.05, z + 0.09), (x - 0.03, y - 0.13, z + 0.2)], 0.055, n=5), bone="arm.R")
    # Belt of chain, and a loincloth.
    for k in range(12):
        a = 2 * math.pi * k / 12
        l = box(0.15, 0.075, 0.075, "rust", 0.018).rot("x", 45 * (k % 2)).rot("z", math.degrees(a) + 90)
        m.add(l.move(-0.04 + 0.41 * math.cos(a), 0.47 * math.sin(a), 0.68 + 0.03 * math.cos(a)), bone="hips")
    m.add(slab([(-0.19, 0.0), (0.19, 0.02), (0.22, -0.3), (0.1, -0.44), (0.02, -0.33), (-0.09, -0.48), (-0.2, -0.32)], 0.04, bevel=0.01).rot("z", 90).rot("y", -10).move(0.38, 0, 0.72).team(), bone="flap")
    m.add(slab([(-0.2, 0.0), (0.2, 0.02), (0.24, -0.3), (0.1, -0.4), (0.02, -0.3), (-0.12, -0.44), (-0.22, -0.3)], 0.04, "rag", 0.01).rot("z", 90).rot("y", 12).move(-0.44, 0, 0.72), bone="hips")
    m.add(*fist((0.6, 0.85, 0.53), 0.17, "fore.L", g, d=(0.8, -0.05, -0.55), spread=1.1), *fist((0.58, -0.86, 0.56), 0.17, "fore.R", g, count=0))
    # A tree for a club.
    log = tube([(-0.35, 0, 0.03), (0.0, 0, 0), (0.55, 0, 0.0), (0.95, 0, 0), (1.12, 0, 0)], [0.07, 0.085, 0.14, 0.2, 0.17], 9, "bark_dark", ridge=(4, 0.07), smooth=30)
    band = [lathe([(-0.06, 0.18), (-0.05, 0.225), (0.05, 0.235), (0.06, 0.18)], 9, "iron", 25).move(x).set(lift=0.12) for x in (0.68, 0.98)]
    nails = [horn([(0.83, 0.14 * math.cos(a), 0.14 * math.sin(a)), (0.84, 0.27 * math.cos(a), 0.27 * math.sin(a)), (0.88, 0.38 * math.cos(a), 0.38 * math.sin(a))], 0.05, "old_bone", 5) for a in (0.4, 1.5, 2.7, 3.9, 5.2)]
    m.add([p.scale(0.92).rot("y", 12).rot("z", 12).move(0.6, -0.87, 0.56) for p in (log, *band, *nails)], bone="club")
    m.info["stride"] = 1.25

    def idle(t):
        b = wave(t)
        return {"hips": dict(p=(0, 0, -0.012 * (1 + b))), "chest": (0, 3 + 2.4 * b, 0), "head": (0, -3 * b, 9 * wave(t, 1, 0.3)), "jaw": (0, 5 + 5 * b, 0), "arm.L": (0, -3 * b, 0), "fore.L": (0, 5 * wave(t, 1, 0.2), 0), "arm.R": (0, -2 * b, 0), "flap": (0, 4 * wave(t, 1, 0.1), 0)}

    def walk(t):
        return mix(giant_walk(t, 26, 34, 6, 0.045), {"chest": (0, 6, 0), "head": (-5 * wave(t, 1, 0.2), -5, 9 * wave(t)), "jaw": (0, 8, 0), "arm.L": (0, 24 * wave(t, 1, 0.5), 0), "fore.L": (0, -12, 0), "arm.R": (0, 14 * wave(t), 0), "fore.R": (0, -10, 0), "flap": (0, -14 + 12 * wave(t, 2), 0)})

    def attack(t):   # over the head and down
        up = curve(t, (0, 0), (0.26, 1), (0.34, 1), (0.46, 0))
        hit = curve(t, (0.3, 0), (0.46, 1), (0.68, 1), (1, 0))
        return {"hips": dict(p=(-0.06 * up + 0.14 * hit, 0, -0.05 * hit)), "chest": (0, -14 * up + 24 * hit, -26 * up + 22 * hit), "head": (0, 8 * up - 18 * hit, 16 * up - 12 * hit), "jaw": (0, 26 * up + 14 * hit, 0),
                "arm.R": (0, -118 * up - 36 * hit, 0), "fore.R": (0, -46 * up + 14 * hit, 0), "club": (0, -20 * up + 6 * hit, 0), "arm.L": (0, 30 * up - 10 * hit, 0), "leg.L": (0, -20 * hit, 0), "shin.L": (0, 14 * hit, 0), "leg.R": (0, 14 * hit, 0)}

    def death(t):
        kn = curve(t, (0, 0), (0.3, 1), (1, 1))
        k = curve(t, (0.3, 0), (0.7, 1), (0.8, 0.95), (1, 1))
        return {"root": dict(r=(0, 74 * k, 0), p=(-0.5 * k, 0, 0.15 * k)), "hips": dict(p=(0, 0, -0.26 * kn * (1 - k)), r=(0, 0, 0)), "leg.L": (0, -46 * kn * (1 - k), 0), "shin.L": (0, 92 * kn * (1 - k), 0), "leg.R": (0, -46 * kn * (1 - k) + 8 * k, 0), "shin.R": (0, 92 * kn * (1 - k), 0),
                "chest": (0, 10 * kn, 10 * k), "head": (0, 10 * kn - 44 * k, 14 * k), "jaw": (0, 20 * kn, 0), "arm.L": (0, 20 * kn - 60 * k, 20 * k), "arm.R": (0, 20 * kn - 80 * k, -24 * k), "club": (0, 40 * k, -40 * k)}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 0.9, walk, True)
    m.clip("attack", 0.95, attack, hit=0.43)
    m.clip("death", 1.3, death)
    m.build()
