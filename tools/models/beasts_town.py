"""The Beasts' buildings but the Great Den (beasts.py). Their front is -y, toward the camera; they do not turn."""
from beasts_kit import *


def twin(*parts):
    """The parts and their mirror images left and right (x to -x); a bone ending in .L becomes .R."""
    out = []
    for p in parts:
        q = p.copy().scale(-1, 1, 1)
        if p.flat_glow:
            q.flat_glow = lambda v, f=p.flat_glow: f((-v[0], v[1], v[2]))
        if isinstance(p.bone, str) and p.bone.endswith(".L"):
            q.bone = p.bone[:-2] + ".R"
        out += [p, q]
    return out


def polar(r, deg, z=0.0, mid=(0, 0)):
    a = math.radians(deg)
    return Vector((mid[0] + r * math.cos(a), mid[1] + r * math.sin(a), z))


def pad(m, r, seed, h=0.12, stones=9, bone="pad", skip=()):
    """Trodden earth with stones and gnawed bones on its rim."""
    rnd = random.Random(seed)
    m.add(lathe([(-0.02, 1.0), (h * 0.55, 0.95), (h, 0.8), (h, 0)], 18, "dirt", 25, "z").scale(r, r * 0.97, 1).rough(0.03, seed, lambda p: p[2] > 0.02 and p[2] < h * 0.9).set(noise=0.12), bone=bone)
    for k in range(stones):
        a = 360 / stones * (k + rnd.uniform(-0.25, 0.25))
        if any(abs((a - s + 180) % 360 - 180) < 24 for s in skip):
            continue
        s = rnd.uniform(0.1, 0.19)
        m.add(rock(polar(r * 0.88, a, s * 0.35), (s * 1.15, s, s * 0.8), seed + k, "b_wart", 0.02, 11), bone=bone)
    for k in range(3):
        a = 360 * rnd.random()
        p, d = polar(r * 0.8, a, h + 0.03), polar(0.13, a + 70)
        m.add(tube([p - d * 1.2, p - d * 0.9, p + d * 0.9, p + d * 1.2], [0.045, 0.025, 0.025, 0.045], 6, "bone").set(lift=-0.1), bone=bone)


def binding(at, d, r, ramp_="mane"):
    """Cord round a tusk."""
    d = Vector(d).normalized()
    return [ring_of(Vector(at) + d * r * k, d, r * 1.12, ramp_).scale(1).set(lift=-0.05 * i) for i, k in enumerate((-0.25, 0.25))]


def tusk(path, r, n=8):
    """A great tusk that swells a little above its root."""
    k = len(path) - 1
    return tube(path, [r * (0.86 + 0.6 * i / k) * (1 - (i / k) ** 2.2) ** 0.7 if i < k else 0 for i in range(k + 1)], n, "bone", smooth=45)


def fit(m, k):
    """Everything drawn in to the plot."""
    for p in m.parts:
        p.scale(k, k, 1)
    m.bones = {n: ((x * k, y * k, z), up) for n, ((x, y, z), up) in m.bones.items()}


def ruin(m, sink, *loose, squash=0.35, lean=5):
    """A death: the whole goes into the ground, what is loose falls outward. loose = (bone, turn, how far down)."""
    def death(t):
        k = curve(t, (0, 0), (1, 1)) ** 1.3
        d = {"root": dict(p=(0.03 * wave(t, 7) * (1 - t), 0, 0)), "mass": dict(p=(0, 0, -sink * k), r=(lean * k, -lean * k, 4 * k), s=(1 + 0.08 * k, 1 + 0.08 * k, 1 - squash * k))}
        for i, (bone, turn, drop) in enumerate(loose):
            j = curve(t, (0.08 * i, 0), (min(1, 0.5 + 0.1 * i), 1)) ** 1.6
            d[bone] = dict(r=tuple(x * j for x in turn), p=(0, 0, -drop * j))
        return d
    m.clip("death", 1.8, death)


# A red bladder that beats between ribs of bone over a pool of bile, a thick vein from its top to a column of glass. The team's: the collar of hide, the pennant.
def bile_pump():
    m = Model("bile_pump", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("heart", (-0.25, 0.1, 1.15), "mass")
    m.bone("vein", (0.3, 0.2, 2.2), "mass")
    m.bone("pool", (-0.1, -0.1, 0.3), "mass")
    m.bone("flag", (1.18, -0.42, 1.7), "mass")
    BILE, DEEP = "#b8fff0", "#0e8f9a"
    rnd = random.Random(1)
    for k in range(14):   # the wall round the pool
        a = 360 / 14 * k
        s = rnd.uniform(0.9, 1.1)
        m.add(hull([(x, y, z) for x, w, z in ((-0.24, 0.27, -0.05), (0.2, 0.33, -0.05), (-0.2, 0.25, 0.4), (0.13, 0.29, 0.37)) for y in (-w, w)], "b_wart", 0.05).scale(1, 1, s).rot("z", a + rnd.uniform(-5, 5)).move(*polar(1.2, a)).set(lift=rnd.uniform(-0.04, 0.08)), bone="pad")
    pool = lathe([(0.26, 1.06), (0.28, 0.0)], 18, axis="z")
    m.add(pool.glow("#3fd8d0", "#0a5f70", (0.1, -0.3, 0.28), 1.0), bone="pool")
    for x, y, r in ((-0.55, -0.62, 0.11), (-0.18, -0.78, 0.08), (0.42, -0.62, 0.13), (-0.8, -0.2, 0.09)):
        m.add(ell((x, y, 0.28), (r, r, r * 0.7), n=9, rings=6, smooth=70).glow(BILE, DEEP, (x, y, 0.4), r * 1.7), bone="pool")
    # The heart.
    c = (-0.25, 0.1)
    heart = lathe([(0.5, 0.0), (0.56, 0.16), (0.72, 0.38), (0.98, 0.58), (1.3, 0.64), (1.6, 0.54), (1.85, 0.34), (2.02, 0.22), (2.12, 0.2)], 16, "b_flesh", 60, "z").warp(lambda x, y, z: (x * (1 + 0.05 * math.sin(3 * z)), y, z)).move(*c)
    heart.paint = lambda p, n: ("b_flesh", 0.1 * math.sin(5 * math.atan2(p[1] - c[1], p[0] - c[0]) + 3 * p[2]))
    m.add(heart, bone="heart")
    for k in range(6):
        a0 = 60 * k + 20
        prof = ((0.72, 0.4), (0.98, 0.6), (1.3, 0.66), (1.6, 0.56), (1.85, 0.36))
        m.add(tube([polar(r, a0 + 14 * math.sin(i * 1.5 + k), z, c) for i, (z, r) in enumerate(prof)], [0.03, 0.05, 0.055, 0.045, 0.03], 5, "b_flesh").set(lift=-0.14), bone="heart")
    for k in range(9):   # collar
        a = 40 * k
        d = polar(1, a)
        m.add(tuft(polar(0.25, a, 1.95, c), d + Vector((0, 0, -0.75)), 0.5, 0.36, "white", 35, (d.x, d.y, 1), 0.05, 0.5).team(), bone="heart")
    # Ribs that hold it.
    for a in (35, 100, 165, 215, 270, 325):
        m.add(tusk([polar(1.02, a, 0.2, c), polar(0.98, a, 0.8, c), polar(0.84, a, 1.45, c), polar(0.52, a, 2.0, c), polar(0.2, a, 2.28, c)], 0.13), bone="mass")
        m.add(ring_of(polar(0.99, a, 0.72, c), (0, 0, 1), 0.165).scale(1).team(), bone="mass")
    # The vein over to the column.
    m.add(tube([(c[0], c[1], 2.02), (-0.22, 0.12, 2.4), (0.1, 0.12, 2.68), (0.6, 0.08, 2.66), (0.95, 0.02, 2.36), (1.0, 0.0, 1.95)], [0.24, 0.25, 0.24, 0.23, 0.22, 0.2], 11, "b_flesh", smooth=50), bone="vein")
    for p, d in (((-0.12, 0.12, 2.52), (0.6, 0, 0.75)), ((0.35, 0.1, 2.7), (1, 0, 0.0)), ((0.82, 0.05, 2.5), (0.7, 0, -0.7))):
        m.add(ring_of(p, d, 0.27, "b_slate"), bone="vein")
    m.add(lathe([(0.35, 0.21), (1.85, 0.21)], 12, axis="z", smooth=50).move(1.0, 0, 0).glow("#7ff0e4", "#0c7886", (0.9, -0.2, 1.1), 0.85), bone="pool")
    m.add(lathe([(1.76, 0.3), (1.84, 0.36), (1.98, 0.36), (2.05, 0.27)], 12, "bone", 30, "z").move(1.0, 0, 0), bone="mass")
    m.add(lathe([(0.1, 0.42), (0.42, 0.36), (0.52, 0.26)], 12, "b_wart", 30, "z").move(1.0, 0, 0).set(lift=0.05), bone="mass")
    for a in (0, 120, 240):
        m.add(tube([polar(0.25, a + 30, 0.4, (1.0, 0)), polar(0.245, a + 30, 1.85, (1.0, 0))], [0.05, 0.05], 5, "bone").set(lift=-0.1), bone="mass")
    for a in (-128, -90, -52, 130):   # hides over the wall
        d = polar(1, a)
        m.add(tuft(polar(1.05, a, 0.42), d + Vector((0, 0, 0.0)), 0.46, 0.44, "white", 75, (0, 0, 1), 0.05, 0.4).team(), bone="pad")
    m.add(tube([(1.18, -0.42, 0.3), (1.18, -0.42, 1.95)], [0.045, 0.03], 6, "bone"), bone="mass")
    m.add(slab([(1.17, 1.85), (0.62, 1.78), (0.7, 1.6), (0.55, 1.42), (1.17, 1.3)], 0.04, bevel=0).move(0, -0.42, 0).team(), bone="flag")

    def beat(t):
        a = curve(t % 1, (0, 0), (0.12, 1), (0.3, 0), (0.4, 0.55), (0.6, 0))
        return a

    def idle(t):
        b, v = beat((t * 3) % 1), beat((t * 3 - 0.15) % 1)
        return {"heart": dict(s=(1 + 0.07 * b, 1 + 0.07 * b, 1 - 0.03 * b)), "vein": dict(s=1 + 0.03 * v), "pool": dict(p=(0, 0, 0.012 * wave(t, 2))), "flag": (0, 0, 14 * wave(t, 3))}
    m.clip("idle", 3.6, idle, True)
    ruin(m, 1.3, ("vein", (0, 40, 20), 0.9), ("heart", (10, 0, 0), 0.4), ("flag", (0, 0, 60), 0.3))
    m.build()


# A pit walled with leaning bones, a heap of glowing eggs in it, a red arm that curls over them. The team's: hides over the rim.
def brood_pit():
    m = Model("brood_pit", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("arm", (1.0, 0.35, 0.3), "mass")
    m.bone("arm2", (1.15, 0.5, 1.7), "arm")
    m.bone("arm3", (0.55, 0.3, 2.45), "arm2")
    for i in range(3):
        m.bone(f"egg{i}", polar((0.42, 0.45, 0.4)[i], (215, 325, 90)[i], 0.6)[:], "mass")
    pad(m, 1.4, 3, stones=0)
    m.add(lathe([(0.05, 1.3), (0.45, 1.16), (0.66, 1.02), (0.68, 0.9), (0.4, 0.8), (0.32, 0.0)], 18, "bark_dark", 30, "z").rough(0.035, 2, lambda p: p[2] > 0.1).set(noise=0.1), bone="mass")
    m.add(lathe([(0.36, 0.84), (0.42, 0.0)], 14, "mane", axis="z").set(lift=-0.32), bone="mass")
    rnd = random.Random(4)
    n = 17
    for k in range(n):   # the fence of ribs
        a = 360 / n * k - 90
        if 5 < (a + 360) % 360 < 40:
            continue
        back = 0.5 + 0.5 * math.sin(math.radians(a))
        h = 0.62 + 0.55 * back + rnd.uniform(-0.08, 0.1)
        m.add(tusk([polar(1.14, a, 0.1), polar(1.33, a, 0.4), polar(1.38, a, 0.42 + h * 0.5), polar(1.24, a, 0.42 + h)], 0.12, 7).set(lift=rnd.uniform(-0.08, 0.04)), bone="mass")
    for a in (-90, -148, -32, 145, 95):   # hides
        d = polar(1, a)
        m.add(tuft(polar(0.88, a, 0.74), d + Vector((0, 0, -0.25)), 0.68, 0.8, "white", 62, (0, 0, 1), 0.05, 0.4).team(), bone="mass")
    for i, (r, a, z, s) in enumerate(((0.44, 215, 0.78, 0.4), (0.46, 325, 0.74, 0.37), (0.42, 90, 0.76, 0.41))):
        p = polar(r, a, z)
        e = ell(p, (s, s, s * 1.1), n=14, rings=10, smooth=70)
        m.add(e.glow("#fff0a0", "#e8820c", p + Vector((-0.08, -0.12, s * 1.1)), s * 1.45), bone=f"egg{i}")
        for q in range(3):   # what grows in them
            m.add(rock(p + Vector((math.cos(q * 2.2 + i) * s * 0.75, math.sin(q * 2.2 + i) * s * 0.75 - 0.05, s * 0.6)), (0.075, 0.075, 0.075), q, "mane", 0, 8).set(lift=0.1), bone=f"egg{i}")
    for r, a, z, s in ((0.72, 268, 0.6, 0.2), (0.05, 0, 1.02, 0.22), (0.74, 30, 0.6, 0.2), (0.76, 150, 0.6, 0.19), (0.7, 185, 0.58, 0.17)):
        p = polar(r, a, z)
        m.add(ell(p, (s, s, s * 1.1), n=10, rings=7, smooth=70).glow("#ffe88a", "#d86c08", p + Vector((0, -0.05, s)), s * 1.4), bone="mass")
    # The arm.
    m.add(tube([(1.0, 0.25, 0.15), (1.17, 0.4, 0.7), (1.22, 0.5, 1.25), (1.15, 0.52, 1.75)], [0.33, 0.3, 0.27, 0.24], 11, "b_flesh", smooth=50), bone="arm")
    m.add(tube([(1.16, 0.52, 1.68), (1.0, 0.48, 2.12), (0.74, 0.38, 2.4), (0.5, 0.28, 2.48)], [0.245, 0.225, 0.19, 0.165], 11, "b_flesh", smooth=50), bone="arm2")
    m.add(tube([(0.56, 0.31, 2.47), (0.26, 0.17, 2.42), (0.06, 0.04, 2.2), (0.0, -0.05, 1.9)], [0.17, 0.14, 0.1, 0], 10, "b_flesh", smooth=50).set(lift=0.05), bone="arm3")
    path = [((0.93, 0.3, 0.65), "arm"), ((1.0, 0.36, 1.05), "arm"), ((0.98, 0.42, 1.5), "arm"), ((0.86, 0.4, 1.9), "arm2"), ((0.64, 0.3, 2.18), "arm2"), ((0.34, 0.2, 2.27), "arm3")]
    for i, (p, b) in enumerate(path):
        for y in (-0.11, 0.1):
            m.add(rock((p[0], p[1] + y, p[2]), (0.065, 0.065, 0.065), i, "b_wing_rose", 0, 8).set(lift=0.1), bone=b)
    for (p, d), b in ((((1.42, 0.62, 0.9), (0.6, 0.3, 0.5)), "arm"), (((1.38, 0.7, 1.45), (0.5, 0.4, 0.5)), "arm"), (((1.05, 0.6, 2.32), (0.4, 0.3, 0.8)), "arm2"), (((0.6, 0.35, 2.64), (0.0, 0.2, 1)), "arm2")):
        p, d = Vector(p), Vector(d).normalized()
        m.add(horn([p - d * 0.14, p + d * 0.04, p + d * 0.17 + Vector((0, 0, 0.05))], 0.075, n=6), bone=b)

    def idle(t):
        return {"arm": (3 * wave(t), 4 * wave(t, 1, 0.2), 0), "arm2": (0, 6 * wave(t, 1, 0.05), 5 * wave(t)), "arm3": (0, 12 * wave(t, 1, -0.1), 10 * wave(t, 2)), **{f"egg{i}": dict(s=1 + 0.035 * wave(t, 3, 0.33 * i)) for i in range(3)}}
    m.clip("idle", 4.8, idle, True)
    ruin(m, 0.8, ("arm", (20, 50, 0), 0.3), ("arm2", (0, 30, 0), 0.0), ("egg0", (0, 0, 0), 0.4), ("egg1", (0, 0, 0), 0.4), ("egg2", (0, 0, 0), 0.4))
    m.build()


# A round altar of grey stone with a burning bowl under two great tusks that nearly meet. The team's: two hangings behind the fire.
def bone_altar():
    m = Model("bone_altar", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("tusk.L", (1.15, 0.15, 0.2), "pad")
    m.bone("fire", (0, -0.1, 1.42), "mass")
    m.bone("fire2", (0, -0.1, 1.42), "mass")
    m.bone("cloth.L", (0.72, 0.62, 2.2), "pad")
    m.bone("rune", (0, -0.98, 0.62), "mass")
    pad(m, 1.4, 5, stones=13, skip=(270,))
    m.add(lathe([(0.0, 1.08), (0.16, 1.1), (0.2, 1.0)], 10, "b_slate", 25, "z", 0.5).bevel(0.03).set(lift=-0.05), bone="mass")
    drum = lathe([(0.18, 0.9), (0.55, 0.76), (0.9, 0.86)], 10, "b_slate", 25, "z", 0.5).bevel(0.03)
    m.add(drum, bone="mass")
    m.add(lathe([(0.88, 0.98), (0.94, 1.08), (1.08, 1.08), (1.13, 0.98), (1.13, 0)], 10, "b_slate", 25, "z", 0.5).bevel(0.03).set(lift=0.1), bone="mass")
    for k in range(10):   # slits
        a = 36 * k + 18
        if abs((a - 270 + 180) % 360 - 180) < 10:
            continue
        m.add(hull([(0.02, y, z) for y, z in ((-0.045, -0.13), (0.045, -0.13), (-0.045, 0.13), (0.045, 0.13))] + [(-0.1, 0, 0)], "ink", 0).rot("z", a).move(*polar(0.775, a, 0.58)), bone="mass")
    # The rune in front.
    m.add(hull([(0.0, y, z) for y, z in ((-0.26, 0), (0, -0.29), (0.26, 0), (0, 0.29))] + [(0.1, y, z) for y, z in ((-0.2, 0), (0, -0.23), (0.2, 0), (0, 0.23))], "b_chitin", 0.02).rot("z", -90).move(0, -0.76, 0.58), bone="mass")
    m.add(hull([(0.0, y, z) for y, z in ((-0.14, 0), (0, -0.17), (0.14, 0), (0, 0.17))] + [(0.05, 0, 0)], bevel=0).rot("z", -90).move(0, -0.87, 0.58).glow("#fff8c0", "#ff9e18", (0, -0.9, 0.58), 0.17), bone="rune")
    # Bowl and fire.
    m.add(lathe([(1.12, 0.3), (1.2, 0.36), (1.42, 0.62), (1.5, 0.64), (1.47, 0.52), (1.38, 0.42), (1.38, 0)], 14, "bone", 35, "z").move(0, -0.1, 0).set(lift=-0.12), bone="mass")
    for k in range(7):
        a = 360 / 7 * k + 12
        m.add(rock(polar(0.36, a, 1.44, (0, -0.1)), (0.15, 0.13, 0.1), k, "ink", 0.01, 10).set(lift=0.25), bone="mass")
    flames = (((0, 0), 1.15, 0.27, 0), ((0.24, 0.02), 0.72, 0.17, 1), ((-0.24, 0.05), 0.8, 0.18, 1), ((0.06, -0.24), 0.6, 0.16, 1), ((-0.08, 0.26), 0.7, 0.17, 0), ((0.2, 0.24), 0.5, 0.14, 0), ((-0.24, -0.2), 0.5, 0.14, 0))
    for (x, y), h, w, b in flames:
        p = Vector((x, y - 0.1, 1.4))
        path = [p, p + Vector((x * 0.5, y * 0.5, h * 0.25)), p + Vector((x * 0.55 + 0.05, y * 0.5, h * 0.6)), p + Vector((x * 0.2 - 0.05, y * 0.2, h))]
        m.add(tube(path, [w * 0.8, w, w * 0.6, 0], 8, smooth=60).glow("#ffe27a", "#e23c06", p + Vector((0, 0, h * 0.1)), h * 0.85), bone="fire2" if b else "fire")
    for x, y, z in ((0.3, -0.1, 2.5), (-0.2, 0.1, 2.72), (0.05, -0.2, 2.9)):
        m.add(rock((x, y, z), (0.04, 0.04, 0.05), 1, "gold", 0, 7).glow("#ffe080", "#ff7a14"), bone="fire2")
    for x, l in ((-0.24, 0.5), (0.24, 0.5), (0.0, 0.64)):   # a runner over the edge of the table
        m.add(sheet([[(x + w, y, z) for w in (-0.16, 0, 0.16)] for y, z in ((-0.42, 1.17), (-0.85, 1.165), (-1.09, 1.13), (-1.14, 1.0), (-1.15, 1.15 - l))], thick=0.04, smooth=35).team(), bone="mass")
    # The tusks.
    t = tusk([(1.02, 0.1, 0.0), (1.3, 0.1, 0.55), (1.38, 0.08, 1.3), (1.22, 0.05, 2.1), (0.82, 0.0, 2.75), (0.28, -0.08, 3.15)], 0.27, 9)
    m.add(twin(t.on("tusk.L"), *[b.on("tusk.L") for z in (0.75, 1.02) for b in binding((1.35, 0.1, z), (0.1, 0, 1), 0.27)]))
    for s, a in ((0.3, 0), (0.24, 38), (0.24, -38)):   # stones at their feet
        m.add(twin(rock((1.13 + 0.18 * math.cos(math.radians(a)), 0.1 + 0.5 * math.sin(math.radians(a)), 0.14), (s, s * 0.9, s * 0.8), a + 60, "b_wart", 0.03, 13)), bone="pad")
    # Hangings on a bar of bone behind the fire.
    m.add(tube([(-1.25, 0.62, 2.22), (-1.05, 0.62, 2.26), (1.05, 0.62, 2.26), (1.25, 0.62, 2.22)], [0.09, 0.055, 0.055, 0.09], 7, "bone").set(lift=-0.05), bone="pad")
    m.add(twin(tube([(1.0, 0.64, 0.05), (1.03, 0.64, 2.3)], [0.075, 0.06], 6, "bone")), bone="pad")
    for x0, bone in ((0.72, "cloth.L"), (-0.72, "cloth.R")):
        rows = []
        for i in range(6):
            z = 2.24 - 0.29 * i
            rows.append([(x0 + x, 0.55 - 0.03 * i + 0.03 * math.sin(i * 1.4 + x * 9), z - (0.0 if i < 5 else 0.18 * (1 - abs(x) / 0.27))) for x in (-0.27, 0, 0.27)])
        m.add(sheet([r[::-1] for r in rows], thick=0.05, smooth=30).team(), bone=bone)
        m.add(hull([(x0 + x, 0.44, 1.52 + z) for x, z in ((-0.13, 0), (0, -0.17), (0.13, 0), (0, 0.17))] + [(x0, 0.4, 1.52), (x0, 0.5, 1.52)], "bone", 0), bone=bone)

    def idle(t):
        return {"fire": dict(r=(3 * wave(t, 5), 4 * wave(t, 3), 0), s=(1 + 0.05 * wave(t, 7), 1, 1 + 0.13 * wave(t, 6))), "fire2": dict(r=(4 * wave(t, 4, 0.3), 5 * wave(t, 5, 0.5), 0), s=(1, 1 + 0.06 * wave(t, 6), 1 + 0.18 * wave(t, 7, 0.4))), "rune": dict(s=1 + 0.08 * wave(t, 2)),
                "cloth.L": (5 * wave(t, 2), 0, 3 * wave(t, 2, 0.2)), "cloth.R": (5 * wave(t, 2, 0.3), 0, 3 * wave(t, 2, 0.5))}
    for q in m.parts:
        q.scale(0.91, 1, 1)
    m.bones = {n: ((x * 0.91, y, z), up) for n, ((x, y, z), up) in m.bones.items()}
    m.clip("idle", 4.0, idle, True)
    ruin(m, 0.9, ("tusk.L", (0, 62, 10), 0.1), ("tusk.R", (0, -70, 0), 0.1), ("cloth.L", (30, 0, 0), 1.5), ("cloth.R", (20, 0, 0), 1.5), ("fire", (0, 0, 0), 2.2), ("fire2", (0, 0, 0), 2.4))
    m.build()


# A ring of boulders with three young puffers asleep in it, tusks between the stones. The team's: hides thrown over the rim and tied to the tusks.
def puffer_pit():
    m = Model("puffer_pit", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    where = ((-0.44, 0.34), (0.5, 0.3), (0.0, -0.5))
    for i, (x, y) in enumerate(where):
        m.bone(f"ball{i}", (x, y, 0.3), "pad")
    for i, a in enumerate((90, 205, 335)):
        m.bone(f"hide{i}", polar(1.0, a, 0.85)[:], "mass")
    rnd = random.Random(9)
    m.add(lathe([(-0.02, 1.35), (0.1, 1.2), (0.16, 0.0)], 16, "dirt", 25, "z").set(lift=-0.05), bone="pad")
    for k in range(12):
        a = 30 * k + 15
        s = rnd.uniform(0.33, 0.4)
        m.add(rock(polar(1.12, a, 0.28), (s * 0.86, s * 1.0, s * rnd.uniform(1.05, 1.35)), k + 5, "b_wart", 0.05).rot("z", 0).set(lift=rnd.uniform(-0.04, 0.12)), bone="mass")
    for k in range(5):
        a = 72 * k + 18
        m.add(tusk([polar(1.12, a, 0.4), polar(1.2, a, 0.95), polar(1.1, a, 1.4), polar(0.82, a, 1.72)], 0.13, 7), bone="mass")
        m.add(ring_of(polar(1.19, a, 0.84), (0.1, 0, 1), 0.16, "mane"), bone="mass")
    for i, a in enumerate((90, 205, 335)):
        d = polar(1, a)
        for k, (da, l) in enumerate(((-13, 0.56), (13, 0.52), (0, 0.66))):
            q = polar(0.86, a + da, 0.86 + 0.03 * k)
            m.add(tuft(q, polar(1, a + da * 1.4) + Vector((0, 0, -0.35)), l, 0.46, "white", 66, (0, 0, 1), 0.05, 0.42).team(), bone=f"hide{i}")
        m.add(tuft(polar(0.96, a, 0.9), -d + Vector((0, 0, -0.5)), 0.3, 0.5, "white", 30, (0, 0, 1), 0.05, 0.4).team(), bone=f"hide{i}")
    for i, ((x, y), R) in enumerate(zip(where, (0.42, 0.44, 0.45))):
        c = Vector((x, y, 0.16 + R * 0.82))
        ball = ell(c, (R, R, R * 0.92), "b_flesh", 14, 10, smooth=60)
        ball.paint = lambda p, n: ("b_flesh", 0.06 * math.sin(p[0] * 15) * math.cos(p[1] * 13))
        m.add(ball, bone=f"ball{i}")
        look = (-60, -125, -80)[i]
        for a, e, s in ((look + 95, 45, 0.18), (look - 95, 48, 0.17), (look + 180, 40, 0.19), (look + 150, 72, 0.13), (look + 50, 8, 0.12), (look - 48, 10, 0.12)):
            a, e = math.radians(a), math.radians(e)
            d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            p = c + d * R * 0.93
            m.add(lathe([(-0.03, s * 1.1), (0.03, s * 1.12), (0.045, s * 0.9), (0.0, s * 0.8)], 9, "b_flesh", 30).aim(d).move(*p).set(lift=-0.12), bone=f"ball{i}")
            m.add(lathe([(0, s * 0.92), (s * 0.35, s * 0.75), (s * 0.58, s * 0.4), (s * 0.64, 0)], 9, smooth=60).aim(d).move(*p).glow(SAC, SAC_RIM, p + d * s * 0.7, s * 0.85), bone=f"ball{i}")
        d = (polar(1, look) + Vector((0, 0, 0.75))).normalized()
        w = polar(1, look + 90)
        f = c + d * R * 0.9
        m.add(hull([f + w * (a * 0.17) + Vector((0, 0, z)) + d * o for a, z, o in ((-1, -0.1, 0), (1, -0.1, 0), (-0.9, 0.16, -0.04), (0.9, 0.16, -0.04), (-0.6, -0.12, 0.17), (0.6, -0.12, 0.17), (-0.6, 0.04, 0.16), (0.6, 0.04, 0.16))], "b_flesh", 0.02).set(lift=0.1), bone=f"ball{i}")
        for s in (1, -1):
            e = f + w * 0.1 * s + d * 0.13 + Vector((0, 0, 0.08))
            m.add(eye(e, (0.05, 0.035), d + w * 0.4 * s + Vector((0, 0, 0.7))), bone=f"ball{i}")
            q = f + w * 0.09 * s + d * 0.17 - Vector((0, 0, 0.1))
            m.add(horn([q, q + d * 0.05 + w * 0.02 * s + Vector((0, 0, 0.07)), q + d * 0.03 + Vector((0, 0, 0.17))], 0.03, n=5), bone=f"ball{i}")
        for a, e in ((look + 40, 58), (look - 40, 58), (look + 140, 66), (look - 140, 12), (look + 138, 10)):
            a, e = math.radians(a), math.radians(e)
            d2 = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            p = c + d2 * R * 0.93
            m.add(horn([p, p + d2 * 0.12, p + d2 * 0.23 + Vector((0, 0, 0.03))], 0.055, n=6), bone=f"ball{i}")

    def idle(t):
        d = {}
        for i in range(3):
            b = wave(t, 2, 0.3 * i)
            d[f"ball{i}"] = dict(s=(1 + 0.025 * b, 1 + 0.025 * b, 1 + 0.04 * b), r=(0, 0, 7 * wave(t, 1, 0.33 * i)))
            d[f"hide{i}"] = (2 * wave(t, 2, 0.2 * i), 2 * wave(t, 1, 0.2 * i), 0)
        return d
    m.clip("idle", 5.0, idle, True)

    def death(t):
        k = curve(t, (0.35, 0), (1, 1)) ** 1.3
        d = {"mass": dict(p=(0, 0, -0.55 * k), s=(1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.3 * k), r=(4 * k, -4 * k, 0))}
        for i in range(3):   # the young burst one after the other
            a = 0.12 + 0.16 * i
            up, gone = curve(t, (a - 0.12, 0), (a, 1)), curve(t, (a, 0), (a + 0.1, 1))
            d[f"ball{i}"] = dict(s=(1 + 0.3 * up - 0.1 * gone, 1 + 0.3 * up - 0.1 * gone, 1 + 0.3 * up - 1.15 * gone))
            d[f"hide{i}"] = dict(r=(20 * k, 0, 0), p=(0, 0, -0.1 * k))
        return d
    m.clip("death", 1.8, death)
    m.build()


# A crystal of cold blue standing out of a rocky mound, ribs of bone round it, eggs at the mouth of the burrow. The team's: hides that run down the mound.
def warren():
    m = Model("warren", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("ice", (0, 0.1, 1.2), "mass")
    m.bone("eggs", (0, -1.0, 0.1), "pad")
    m.bone("eyes", (0, -0.9, 0.5), "mass")
    for i in range(3):
        m.bone(f"hide{i}", polar(0.5, (215, 325, 90)[i], 1.35, (0, 0.1))[:], "mass")
    rnd = random.Random(14)
    pad(m, 1.4, 8, stones=0)
    for k in range(11):
        a = 360 / 11 * k - 90
        if k == 0:
            continue
        s = rnd.uniform(0.42, 0.5)
        m.add(rock(polar(0.93, a, 0.36, (0, 0.05)), (s, s, s * rnd.uniform(0.95, 1.2)), k + 70, "b_wart" if k % 3 else "b_slate", 0.05).set(lift=rnd.uniform(-0.06, 0.06)), bone="mass")
    for k in range(7):
        a = 360 / 7 * k - 64
        s = rnd.uniform(0.4, 0.46)
        m.add(rock(polar(0.52, a, 0.92, (0, 0.1)), (s, s, s * 0.95), k + 50, "b_slate" if k % 3 else "b_wart", 0.05).set(lift=0.02), bone="mass")
    m.add(rock((0, 0.1, 1.1), (0.52, 0.5, 0.36), 31, "b_wart", 0.05), bone="mass")
    # The burrow.
    arch = [(-0.42, 0.0), (-0.46, 0.36), (-0.3, 0.68), (0, 0.8), (0.3, 0.68), (0.46, 0.36), (0.42, 0.0)]
    m.add(slab([(x * 1.32, z * 1.22) for x, z in arch], 0.5, "b_wart", 0.06).move(0, -0.72, 0.03).set(lift=-0.05), bone="mass")
    m.add(slab(arch, 0.56, "ink", 0).move(0, -0.725, 0.06), bone="mass")
    for s in (1, -1):
        m.add(eye((0.14 * s, -1.01, 0.42), (0.085, 0.055), (0, -1, 0.3)), bone="eyes")
        m.add(tusk([(0.56 * s, -0.95, 0.05), (0.62 * s, -1.05, 0.45), (0.42 * s, -1.12, 0.8), (0.1 * s, -1.12, 0.98)], 0.1, 7), bone="mass")
    # Ribs.
    m.add(twin(*[tusk([(x * 0.86, y, 0.3), (x * 1.0, y, 0.95), (x * 0.96, y * 0.9, 1.7), (x * 0.7, y * 0.8, h)], 0.15) for x, y, h in ((1.25, 0.05, 2.55), (1.0, 0.85, 2.85))]), bone="mass")
    m.add(twin(*[ring_of((1.2, 0.05, 0.86), (0.12, 0, 1), 0.185, "mane"), ring_of((0.97, 0.83, 0.86), (0.12, 0, 1), 0.185, "mane")]), bone="mass")
    # Crystals: long prisms, light at the heart.
    for x, y, h, r, lx, ly in ((0.0, 0.1, 2.15, 0.33, 0.0, 0.0), (-0.34, -0.02, 1.15, 0.21, -0.26, -0.12), (0.35, 0.02, 1.25, 0.22, 0.28, -0.1), (0.12, 0.42, 1.2, 0.21, 0.1, 0.24), (-0.22, 0.4, 0.9, 0.17, -0.24, 0.2), (0.06, -0.3, 0.72, 0.15, 0.05, -0.2)):
        b = Vector((x, y, 1.1))
        top = Vector((x + lx, y + ly, 1.1 + h))
        for ro, rr, inner, outer in ((0, r, "#36a8e8", "#123f9c"),):
            p = tube([b, b.lerp(top, 0.12), b.lerp(top, 0.68), top], [rr * 0.75, rr, rr * 0.82, 0], 6, smooth=10)
            # Each face its own tone, so that it is cut and not blown.
            faces = []
            for i, f in enumerate(p.f):
                q = Part(p.v[list(f)], [tuple(range(len(f)))])
                n = Vector(q.v[1] - q.v[0]).cross(Vector(q.v[2] - q.v[0])).normalized()
                t = 0.5 + 0.35 * n.z + 0.3 * (-0.5 * n.x - 0.5 * n.y)
                cols = ("#1d4fb8", "#2f8fe0", "#53c8f0", "#b4f2ff")
                c = cols[max(0, min(3, int(t * 4)))]
                faces.append(q.glow("#e6fdff" if t > 0.8 else "#8fe6fa", c, b, h * (0.35 if t < 0.8 else 0.5)))
            m.add(*faces, bone="ice")
    for i, a in enumerate((215, 325, 90)):   # hides
        d = polar(1, a)
        for q, l, w in ((0.0, 0.8, 0.5), (0.34, 0.66, 0.46)):
            m.add(tuft(polar(0.42 + q, a, 1.4 - q * 0.62, (0, 0.1)), d + Vector((0, 0, -0.3)), l, w + 0.1, "white", 48, (d.x * 0.4, d.y * 0.4, 1), 0.05, 0.42).team(), bone=f"hide{i}")
    for x, y, s in ((-0.86, -0.92, 0.23), (-0.62, -1.12, 0.17), (-1.06, -0.72, 0.16), (0.84, -0.95, 0.24), (1.08, -0.72, 0.17), (0.6, -1.14, 0.16), (0.98, -1.05, 0.13)):
        m.add(ell((x, y, s * 0.95), (s, s, s * 1.15), n=11, rings=8, smooth=70).glow("#fff0a0", "#e8820c", (x - 0.03, y - 0.06, s * 2.1), s * 1.6), bone="eggs")

    def idle(t):
        blink = curve(t, (0.55, 1), (0.58, 0.05), (0.61, 1))
        return {"ice": dict(s=1 + 0.012 * wave(t, 2)), "eggs": dict(s=(1, 1, 1 + 0.05 * wave(t, 3))), "eyes": dict(p=(0.05 * wave(t), 0, 0), s=(1, 1, blink)), **{f"hide{i}": (2.5 * wave(t, 2, 0.3 * i), 2.5 * wave(t, 2, 0.3 * i + 0.2), 0) for i in range(3)}}
    m.clip("idle", 5.0, idle, True)
    ruin(m, 1.15, ("ice", (18, 24, 0), 0.6), ("eyes", (0, 0, 0), 1.0), ("hide0", (20, 0, 0), 0.0), ("hide1", (20, 0, 0), 0.0), ("hide2", (-20, 0, 0), 0.0))
    m.build()


# A long house of bone under a stitched hide, two doors: a wolf looks out of one, eyes out of the other. The team's: the broad band of hide over the ridge.
def kennel():
    m = Model("kennel", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("roof", (0, 0, 1.4), "mass")
    m.bone("dog", (-0.6, -0.7, 0.55), "pad")
    m.bone("jaw", (-0.6, -1.05, 0.5), "dog")
    m.bone("eyes", (0.6, -1.0, 0.75), "mass")
    rnd = random.Random(17)
    m.add(box(2.8, 2.55, 0.14, "dirt", 0.05, (0.94, 0.94)).set(noise=0.12), bone="pad")
    for x, y in ((-1.3, -1.05), (-1.32, 0.1), (-1.25, 1.1), (1.3, -1.08), (1.33, 0.2), (1.24, 1.12), (0.0, -1.2), (0.45, 1.2), (-0.5, 1.22), (0.95, -1.22), (-0.95, -1.24)):
        s = rnd.uniform(0.15, 0.22)
        m.add(rock((x * 0.98, y * 0.98, 0.14), (s, s * 0.9, s * 0.85), int(x * 90 + y * 7), "b_wart", 0.02, 12), bone="pad")
    m.add(box(2.3, 1.9, 1.35, "bark_dark", 0.05).move(0, 0.12, 0.1).set(lift=-0.05), bone="mass")
    door = [(-0.4, 0.0), (-0.42, 0.55), (-0.27, 0.92), (0, 1.02), (0.27, 0.92), (0.42, 0.55), (0.4, 0.0)]
    for x in (-0.6, 0.6):
        m.add(slab([(a * 1.14, b * 1.08) for a, b in door], 0.16, "mane", 0.0).move(x, -0.82, 0.12).set(lift=-0.18), bone="mass")
        m.add(slab(door, 0.2, "ink", 0).move(x, -0.815, 0.12), bone="mass")
    for x in (-1.16, 0.0, 1.16):   # posts with knuckles, a lintel of one long bone
        m.add(tube([(x, -0.95, 0.1), (x, -0.95, 0.24), (x, -0.95, 1.22), (x, -0.95, 1.38)], [0.17, 0.115, 0.105, 0.16], 8, "bone", smooth=45), bone="mass")
    m.add(tube([(-1.4, -1.0, 1.46), (-1.24, -1.0, 1.44), (1.24, -1.0, 1.44), (1.4, -1.0, 1.46)], [0.2, 0.125, 0.125, 0.2], 9, "bone", smooth=45).set(lift=0.05), bone="mass")
    for x in (-1.16, 1.16):
        m.add(tube([(x, 1.05, 0.1), (x, 1.05, 1.3)], [0.13, 0.11], 8, "bone"), bone="mass")
    # Roof: strips of hide over a round ridge that runs left to right, bone rafters between.
    prof = [(-1.14, 1.34), (-1.02, 1.62), (-0.72, 1.96), (-0.3, 2.2), (0.15, 2.26), (0.6, 2.1), (0.98, 1.74), (1.24, 1.34)]
    edges = (-1.3, -0.82, -0.36, 0.36, 0.82, 1.3)
    for i in range(5):
        a, b = edges[i], edges[i + 1]
        lift = 0.07 if i == 2 else (0.0 if i in (1, 3) else -0.05)
        rows = []
        for y, z in prof:
            rows.append([(x, y * (1 + 0.02 * (i == 2)), z + lift + rnd.uniform(-0.02, 0.02)) for x in (a - 0.03, (a + b) / 2, b + 0.03)])
        q = sheet([r[::-1] for r in rows], "leather", 0.09, 25).set(noise=0.1)
        m.add(q.team() if i in (0, 2, 4) else q.set(lift=-0.05), bone="roof")
        for k, x in enumerate((a + 0.1, (a + b) / 2, b - 0.1)):   # frayed edge
            m.add(tuft((x, -1.12, 1.4 + lift), (0, -0.25, -1), 0.26, (b - a) * 0.42, "leather", 10, (0, -1, 0), 0.04, 0.5).set(lift=-0.1) if i in (1, 3) else tuft((x, -1.12, 1.4 + lift), (0, -0.25, -1), 0.28, (b - a) * 0.42, "white", 10, (0, -1, 0), 0.04, 0.5).team(), bone="roof")
    for x in (-1.12, 1.12):   # gables
        m.add(slab([(y * 0.9, z - 0.03) for y, z in prof], 0.1, "bark_dark", 0).rot("z", 90).move(x, 0, 0), bone="roof")
    for x in (-0.84, 0.84, -0.36, 0.36):
        big = abs(x) > 0.5
        path = [(x, y * 1.03, z + 0.09) for y, z in prof[(0 if big else 1):(8 if big else 7)]]
        m.add(tube(path, [0.075 if big else 0.035] * len(path), 6, "bone" if big else "leather", smooth=50).set(lift=0.0 if big else -0.15), bone="roof")
    m.add(twin(tusk([(1.32, -0.95, 1.4), (1.42, -1.02, 1.8), (1.34, -1.0, 2.2), (1.08, -0.92, 2.48)], 0.12, 7)), bone="roof")
    for i in range(3):   # stitches down the band
        y, z = prof[1 + i]
        y2, z2 = prof[2 + i]
        c = Vector((0, (y + y2) / 2, (z + z2) / 2 + 0.12))
        for s in (1, -1):
            m.add(tube([c + Vector((-0.12, -0.05 * s, -0.05 * s)), c + Vector((0.12, 0.05 * s, 0.05 * s))], [0.024, 0.024], 5, "bone"), bone="roof")
    # The dog in the left door.
    g = "hide_grey"
    D = Vector((-0.6, -0.92, 0.62))
    m.add(ell(D + Vector((0, 0.18, -0.08)), (0.3, 0.32, 0.36), "b_slate", 10, 7).set(lift=-0.15), bone="dog")
    m.add(hull([D + Vector(p) for x, y, z in ((0.16, 0.05, -0.12), (0.19, 0.08, 0.1), (0.13, 0.0, 0.24), (0.18, -0.1, 0.08), (0.11, -0.14, 0.18), (0.16, -0.12, -0.1)) for p in ((x, y, z), (-x, y, z))], g, 0.022).set(lift=0.12), bone="dog")
    m.add(hull([D + Vector(p) for x, y, z in ((0.1, -0.1, -0.1), (0.1, -0.1, 0.1), (0.07, -0.42, -0.06), (0.06, -0.4, 0.04), (0.02, -0.12, 0.14)) for p in ((x, y, z), (-x, y, z))], g, 0.018).set(lift=0.25), bone="dog")
    m.add(hull([D + Vector(p) for x, y, z in ((0.045, -0.4, -0.01), (0.04, -0.4, 0.06), (0.04, -0.47, 0.0), (0.03, -0.45, 0.05)) for p in ((x, y, z), (-x, y, z))], "ink", 0.006), bone="dog")
    m.add(hull([D + Vector(p) for x, y, z in ((0.09, -0.05, -0.12), (0.08, -0.05, -0.2), (0.05, -0.38, -0.12), (0.04, -0.36, -0.16)) for p in ((x, y, z), (-x, y, z))], g, 0.014), bone="jaw")
    for s in (1, -1):
        m.add(hull([D + Vector((x * s, y, z)) for x, y, z in ((0.06, 0.0, 0.2), (0.18, 0.02, 0.16), (0.12, 0.08, 0.2), (0.17, 0.02, 0.46))], g, 0.012).set(lift=0.05), bone="dog")
        m.add(eye(D + Vector((0.115 * s, -0.17, 0.115)), (0.06, 0.042), (0.5 * s, -1, 0.5)), bone="dog")
        m.add(horn([D + Vector((0.055 * s, -0.37, -0.06)), D + Vector((0.065 * s, -0.4, -0.12)), D + Vector((0.06 * s, -0.38, -0.19))], 0.026, n=5), bone="dog")
        m.add(eye((0.6 + 0.15 * s, -0.97, 0.75), (0.1, 0.062), (0.1 * s, -1, 0.35)), bone="eyes")
    # A gnawed bone before the door.
    m.add(tube([(-0.36, -1.16, 0.2), (-0.26, -1.16, 0.2), (0.26, -1.2, 0.2), (0.36, -1.2, 0.2)], [0.1, 0.055, 0.055, 0.1], 7, "bone"), bone="pad")

    def idle(t):
        look = curve(t, (0, 0), (0.15, 24), (0.35, 24), (0.5, -18), (0.7, -18), (0.85, 0))
        blink = curve(t, (0.3, 1), (0.33, 0.05), (0.36, 1), (0.8, 1), (0.83, 0.05), (0.86, 1))
        return {"dog": dict(r=(3 * wave(t, 2), 0, look), p=(0, 0.02 * wave(t, 2), 0)), "jaw": (10 + 8 * wave(t, 6), 0, 0), "eyes": dict(p=(0.05 * wave(t), 0, 0), s=(1, 1, blink)), "roof": dict(s=(1, 1, 1 + 0.008 * wave(t, 2)))}
    fit(m, 0.98)
    m.clip("idle", 6.0, idle, True)
    ruin(m, 0.95, ("roof", (0, 8, 4), 0.35), ("dog", (0, 0, 0), 1.6), ("eyes", (0, 0, 0), 1.0))
    m.build()


# A comb of honey as tall as a man hangs from an arch of tusks under a cap of stone, and drips into a bowl. The team's: the cloth over the stones and round the bowl.
def milk_den():
    m = Model("milk_den", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("comb", (0, 0.05, 2.7), "mass")
    m.bone("drop", (0, -0.02, 0.95), "mass")
    m.bone("milk", (0, 0, 0.5), "mass")
    for i in range(4):
        m.bone(f"flap{i}", polar(0.42, 90 * i + 45, 2.95, (0, 0.05))[:], "mass")
    pad(m, 1.4, 12, stones=0)
    rnd = random.Random(19)
    # Four tusks lean together.
    for a in (35, 145, 215, 325):
        m.add(tusk([polar(1.2, a, 0.0), polar(1.3, a, 0.7), polar(1.22, a, 1.55), polar(0.9, a, 2.35), polar(0.35, a, 2.85)], 0.2, 9), bone="mass")
        for z in (0.62, 0.86):
            m.add(ring_of(polar(1.29, a, z), (0, 0, 1), 0.235, "mane").set(lift=-0.05), bone="mass")
        for k, da in enumerate((-13, 12, 0)):
            s = 0.26 - 0.03 * k
            m.add(rock(polar(1.22 - 0.0 * k, a + da, 0.14), (s, s * 0.9, s * 0.8), int(a) + k, "b_wart", 0.03, 12), bone="pad")
    # The comb: a skin of cells laid in rows.
    c = Vector((0, 0.05, 0))
    prof = [(1.12, 0.12), (1.3, 0.34), (1.55, 0.58), (1.85, 0.74), (2.15, 0.78), (2.45, 0.68), (2.7, 0.46)]
    core = lathe([(1.08, 0.0)] + [(z, r * 0.93) for z, r in prof] + [(2.78, 0.0)], 14, "b_honey", 60, "z").move(*c)
    m.add(core.set(lift=-0.3), bone="comb")

    def width(z):
        for (a, x), (b, y) in zip(prof, prof[1:]):
            if z <= b:
                return x + (y - x) * (z - a) / (b - a), (y - x) / (b - a)
        return prof[-1][1], -1
    for i, z in enumerate((1.3, 1.52, 1.74, 1.96, 2.18, 2.4, 2.6)):
        r, slope = width(z)
        n = max(5, round(2 * math.pi * r / 0.37))
        for k in range(n):
            a = 360 / n * (k + 0.5 * (i % 2))
            d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), -slope)).normalized()
            hot = rnd.random() < 0.34
            s = 0.185
            cell = lathe([(-0.04, s), (0.05, s * 0.94), (0.075, s * 0.68), (0.04, s * 0.55), (0.045, 0.0)], 6, "b_honey", 25, turn=0.5).aim(d)
            m.add(cell.move(*(c + polar(r, a, z))).set(lift=rnd.uniform(-0.04, 0.12)), bone="comb")
            if hot:
                p = c + polar(r, a, z) + d * 0.052
                m.add(lathe([(0, s * 0.62), (0.03, s * 0.4), (0.035, 0)], 6, turn=0.5, smooth=60).aim(d).move(*p).glow("#fff8c0", "#ffb020", p, s * 0.6), bone="comb")
    for x, y, z, l in ((0.0, -0.05, 1.18, 0.34), (-0.38, -0.12, 1.36, 0.22), (0.38, -0.08, 1.36, 0.24), (0.05, 0.4, 1.38, 0.2)):   # teats
        m.add(tube([(x, y, z + 0.08), (x, y, z - l * 0.3), (x, y, z - l * 0.75), (x, y, z - l)], [0.1, 0.12, 0.07, 0.05], 8, "b_flesh"), bone="comb")
    m.add(tube([(0, -0.05, 0.96), (0, -0.05, 0.86), (0, -0.05, 0.78), (0, -0.05, 0.72)], [0, 0.045, 0.06, 0.0], 8, smooth=70).glow("#fff8c8", "#ffc030", (0, -0.05, 0.8), 0.12), bone="drop")
    # The bowl.
    m.add(lathe([(0.08, 0.34), (0.16, 0.42), (0.32, 0.74), (0.52, 0.88), (0.6, 0.86), (0.56, 0.76), (0.46, 0.68), (0.46, 0)], 16, "bone", 35, "z").set(lift=-0.12), bone="mass")
    milk = lathe([(0.5, 0.75), (0.515, 0.4), (0.52, 0.0)], 16, axis="z", smooth=60)
    m.add(milk.glow("#fff0b0", "#ee9a18", (0, -0.1, 0.5), 0.78), bone="milk")
    for k in range(10):   # cloth under its rim
        a = 36 * k + 18
        d = polar(1, a)
        m.add(tuft(polar(0.84, a, 0.55), d * 0.7 + Vector((0, 0, -0.8)), 0.36, 0.42, "white", 20, (d.x, d.y, 0.5), 0.045, 0.45).team(), bone="mass")
    # The cap: cloth, and stones that weigh it down.
    for i in range(4):
        a = 90 * i + 45
        for da, l in ((-24, 0.6), (24, 0.6), (0, 0.74)):
            m.add(tuft(polar(0.24, a + da, 2.98 + (0.03 if da == 0 else 0), c[:2]), polar(1, a + da) + Vector((0, 0, -0.25)), l, 0.52, "white", 50, (0, 0, 1), 0.05, 0.42).team(), bone=f"flap{i}")
    m.add(rock((0, 0.05, 2.98), (0.5, 0.48, 0.2), 3, "b_slate", 0.04).set(lift=0.05), bone="mass")
    m.add(rock((0.03, 0.06, 3.2), (0.32, 0.3, 0.16), 8, "b_slate", 0.03).set(lift=0.12), bone="mass")

    def idle(t):
        u = (t * 3) % 1
        fall = curve(u, (0, 0), (0.5, 0.0), (0.62, 1)) ** 1.6 if u < 0.62 else 1.0
        size = curve(u, (0, 0.05), (0.45, 1.0), (0.6, 1.0), (0.64, 0.05))
        return {"comb": dict(r=(1.6 * wave(t), 1.6 * wave(t, 1, 0.25), 0)), "drop": dict(p=(0, 0, -0.3 * fall * (size > 0.06)), s=size), "milk": dict(s=(1, 1, 1 + 0.03 * wave(t, 3, 0.4))), **{f"flap{i}": (2.5 * wave(t, 2, 0.25 * i), 2.5 * wave(t, 2, 0.25 * i + 0.2), 0) for i in range(4)}}
    m.clip("idle", 4.8, idle, True)
    ruin(m, 1.3, ("comb", (24, 12, 0), 1.0), ("drop", (0, 0, 0), 1.0), ("milk", (0, 0, 0), 0.3), ("flap0", (0, 20, 0), 0.0), ("flap1", (0, -20, 0), 0.0))
    m.build()


# A tall chimney of scales, one ring lapped over the next, a crooked stone spout on top, three warm mouths of pipes at its foot. The team's: every other ring.
def flue():
    m = Model("flue", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("top", (0, 0, 2.2), "mass")
    m.bone("spout", (0, 0, 2.9), "top")
    m.bone("glow", (0, -0.7, 0.3), "mass")
    m.bone("smoke", (0.24, 0, 3.42), "spout")
    for i in range(4):
        m.bone(f"ring{i}", (0, 0, 0.6 + 0.5 * i), "mass" if i < 3 else "top")
    pad(m, 0.97, 21, 0.1, stones=0)
    prof = [(0.05, 0.86), (0.6, 0.8), (1.2, 0.66), (1.8, 0.5), (2.4, 0.35), (2.95, 0.22)]
    m.add(lathe([(z, r * 0.84) for z, r in prof], 12, "b_chitin", 40, "z").set(lift=-0.15), bone="mass")
    rnd = random.Random(23)
    for i in range(9):   # scales, lowest first; the upper rings lie over the lower
        z = 0.62 + 0.285 * i
        r = 0.8 - 0.071 * i
        n = max(5, 11 - i // 2 - (i > 5))
        for k in range(n):
            a = 360 / n * (k + 0.5 * (i % 2)) - 90
            d = polar(1, a)
            l = 0.56 * rnd.uniform(0.94, 1.08)
            w = 2 * math.pi * r / n * 1.42
            t = tuft(polar(r * 0.8, a, z + 0.08), d * 0.42 + Vector((0, 0, -1)), l, w, "b_rust", -14, (d.x, d.y, 0.35), 0.06, 0.55)
            m.add(t.team() if i % 3 == 1 else t.set(lift=rnd.uniform(-0.08, 0.08)), bone=f"ring{min(3, i * 4 // 9)}")
    # The spout.
    m.add(tube([(0, 0, 2.75), (0, 0, 3.0), (0.02, 0, 3.2), (0.16, 0, 3.4), (0.36, 0, 3.46)], [0.26, 0.24, 0.2, 0.17, 0.2], 9, "b_slate", smooth=35).set(lift=0.05), bone="spout")
    m.add(ring_of((0, 0, 2.96), (0, 0, 1), 0.27, "bone").set(lift=-0.1), bone="spout")
    m.add(ell((0.4, 0, 3.465), (0.03, 0.14, 0.14), n=9, rings=5).glow("#ffd070", "#e84a0c", (0.42, 0, 3.47), 0.16), bone="spout")
    for i, (x, z, s) in enumerate(((0.44, 3.5, 0.075), (0.5, 3.56, 0.055))):
        m.add(ell((x, 0, z), (s, s, s), "b_slate", 7, 5).set(lift=0.15), bone="smoke")
    # Pipes at the foot.
    for a in (-90, -142, -38, 60, 125):
        d = polar(1, a)
        p = polar(0.6, a, 0.3)
        m.add(tube([p, p + d * 0.2, p + d * 0.31], [0.21, 0.2, 0.225], 10, "b_slate", smooth=30).set(lift=0.05), bone="mass")
        m.add(tube([p + d * 0.29, p + d * 0.335], [0.235, 0.215], 10, "bone", smooth=20), bone="mass")
        q = p + d * 0.335
        m.add(lathe([(0, 0.17), (0.012, 0.1), (0.015, 0)], 10, smooth=60).aim(d).move(*q).glow("#fff0a0", "#f0640c", q, 0.18), bone="glow")
    for a in (-116, -64, 0, 90, 180):
        m.add(tusk([polar(0.86, a, 0.02), polar(0.95, a, 0.3), polar(0.86, a, 0.62)], 0.09, 6), bone="pad")

    def idle(t):
        d = {f"ring{i}": dict(s=(1 + 0.022 * wave(t, 2, -0.12 * i), 1 + 0.022 * wave(t, 2, -0.12 * i), 1)) for i in range(4)}
        u = (t * 2) % 1
        return {**d, "spout": (0, 2 * wave(t, 2), 0), "glow": dict(s=(1 + 0.02 * wave(t, 4), 1, 1 + 0.02 * wave(t, 4))), "smoke": dict(p=(0.2 * u, 0, 0.5 * u), s=max(0.03, math.sin(math.pi * u) * 1.6))}
    fit(m, 0.985)
    m.clip("idle", 4.0, idle, True)
    ruin(m, 1.0, ("top", (10, 58, 0), 0.7), ("spout", (0, 30, 0), 0.0), ("smoke", (0, 0, 0), 1.0), ("glow", (0, 0, 0), 0.6), squash=0.45)
    m.build()


# The mouth of a worm that opens at the sky: rings of teeth round a glowing throat, two tusks, its body coiled about the hole. The team's: the lip, ring on ring.
def tunnel_worm():
    m = Model("tunnel_worm", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("neck", (0, 0.1, 0.6), "mass")
    m.bone("mouth", (0, 0.0, 1.35), "neck")
    m.bone("teeth", (0, 0.0, 1.4), "mouth")
    m.bone("throat", (0, 0.1, 1.2), "mouth")
    m.bone("tail", (1.15, -0.6, 0.25), "pad")
    pad(m, 1.4, 30, stones=0)
    d = Vector((0, -0.62, 1)).normalized()   # where the mouth looks
    base = Vector((0, 0.28, 0.1))
    # Neck in folds.
    for i in range(4):
        k = i / 3
        c = base.lerp(Vector((0, 0.16, 0.86)), k)
        r = 0.98 - 0.1 * math.sin(k * 3.14) - 0.02 * i
        ax = Vector((0, -0.62 * k, 1)).normalized()
        m.add(lathe([(-0.16, r * 0.9), (-0.08, r * 1.03), (0.06, r * 1.05), (0.17, r * 0.93), (0.22, r * 0.86)], 16, "b_flesh" if i % 2 else "b_wart", 40).aim(ax, (0, 1, 0)).move(*c).set(lift=-0.05), bone="mass" if i < 2 else "neck")
    C = Vector((0, 0.02, 1.35))
    m.add(lathe([(-0.12, 0.92), (0.0, 1.1), (0.12, 1.16), (0.2, 1.08), (0.16, 0.96), (0.02, 0.84), (-0.14, 0.62), (-0.3, 0.5)], 20, "b_flesh", 40).aim(d, (0, 1, 0)).move(*C).set(lift=-0.02), bone="mouth")
    u = Vector((1, 0, 0))
    v = d.cross(u)
    ring = lambda r, a, h: C + (u * math.cos(math.radians(a)) + v * math.sin(math.radians(a))) * r + d * h
    for k in range(14):   # the lip, in the team's colour
        a = 360 / 14 * k
        out = (ring(1, a, 0) - C).normalized()
        m.add(tuft(ring(1.0, a, 0.17), out + d * 0.25, 0.4, 0.5, "white", 78, d, 0.06, 0.42).team(), bone="mouth")
    for r, n, l, h, w in ((0.93, 15, 0.42, 0.13, 0.085), (0.66, 11, 0.3, -0.06, 0.07)):   # teeth, pointing in
        for k in range(n):
            a = 360 / n * (k + (0.5 if n == 11 else 0))
            p, q = ring(r, a, h), ring(r - l, a, h - 0.02)
            mid = ring(r - l * 0.45, a, h + 0.13)
            m.add(tube([p, mid, q], [w, w * 0.86, 0], 6, "bone", smooth=50).set(lift=-0.04), bone="teeth")
    th = lathe([(-0.2, 0.52), (-0.16, 0.3), (-0.12, 0.0)], 14, smooth=60).aim(d, (0, 1, 0)).move(*C)
    m.add(th.glow("#fff2a0", "#e2500a", C - d * 0.12, 0.5), bone="throat")
    # Tusks at the sides.
    m.add(twin(tusk([(0.95, 0.05, 0.75), (1.28, -0.05, 0.98), (1.36, -0.28, 1.4), (1.18, -0.5, 1.8)], 0.17, 8), ring_of((1.14, 0.0, 0.88), (1, -0.2, 0.7), 0.215, "mane")), bone="neck")
    # The rest of it lies round the hole.
    n = 15
    pts = []
    for i in range(n + 1):
        a = 160 + 262 * i / n
        pts.append(polar(1.13, a, 0.22))
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        t = 0.29 - 0.10 * max(0, (i - 9) / 6)
        dd = (b - a).normalized()
        m.add(tube([a - dd * 0.02, a + dd * 0.05, b - dd * 0.07, b], [(t * 0.86, t * 0.8), (t, t * 0.95), (t * 0.99, t * 0.93), (t * 0.84, t * 0.78)], 10, "b_slate" if i % 3 == 2 else "b_wart", smooth=35).set(lift=0.06), bone="pad" if i < n - 3 else "tail")
        if i % 3 == 1:
            o = polar(1, 160 + 262 * (i + 0.5) / n)
            m.add(horn([(a + b) / 2 + Vector((0, 0, t * 0.8)), (a + b) / 2 + Vector((0, 0, t * 1.4)) + o * 0.03, (a + b) / 2 + Vector((0, 0, t * 1.9)) + o * 0.1], 0.07, n=6), bone="pad" if i < n - 3 else "tail")
    e = pts[-1]
    dd = (pts[-1] - pts[-2]).normalized()
    m.add(horn([e - dd * 0.06, e + dd * 0.14, e + dd * 0.27 + Vector((0, 0, 0.12))], 0.15, "bone", 8), bone="tail")

    def idle(t):
        b = wave(t, 2)
        return {"neck": (3 * wave(t), 3 * wave(t, 1, 0.25), 0), "mouth": dict(s=(1 + 0.02 * b, 1 + 0.02 * b, 1 + 0.02 * b)), "teeth": dict(r=(0, 0, 0), s=1 - 0.05 * max(0, wave(t, 2, 0.2))), "throat": dict(s=1 + 0.07 * wave(t, 4)), "tail": (0, 0, 7 * wave(t, 2, 0.1))}
    m.clip("idle", 4.8, idle, True)
    ruin(m, 0.9, ("neck", (-28, 18, 0), 0.7), ("throat", (0, 0, 0), 0.3), ("tail", (0, 0, 30), 0.0))
    m.build()


# Half worm, half whip: a ringed body in a loop on the ground, its head raised at one side, its tail high over it with a sickle of bone. The team's: bands on the tail and the crest.
def whip_worm():
    m = Model("whip_worm", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("head", (0.45, -0.45, 0.5), "mass")
    m.bone("jaw", (0.55, -0.62, 0.45), "head")
    N = 7
    path = [(-0.46, 0.32, 0.42), (-0.56, 0.3, 0.85), (-0.55, 0.26, 1.28), (-0.42, 0.2, 1.68), (-0.18, 0.1, 2.0), (0.12, -0.02, 2.2), (0.42, -0.14, 2.22)]
    up = "mass"
    for i, p in enumerate(path):
        m.bone(f"whip{i}", p, up)
        up = f"whip{i}"
    m.bone("tip", (0.72, -0.5, 1.4), "whip6")
    pad(m, 0.97, 33, 0.1, stones=7, skip=(270, 300))
    # The loop on the ground.
    loop = [polar(0.56, a, z) for a, z in ((-52, 0.42), (-8, 0.3), (32, 0.28), (70, 0.28), (108, 0.3), (146, 0.38))]
    loop = [Vector((0.42, -0.5, 0.52))] + loop[1:] + [Vector(path[0])]
    for i in range(len(loop) - 1):
        a, b = loop[i], loop[i + 1]
        for h in range(2):
            p, q = a.lerp(b, h / 2), a.lerp(b, (h + 1) / 2)
            r = 0.27 - 0.012 * i
            t = (q - p).normalized()
            s = tube([p - t * 0.03, p + t * 0.03, q - t * 0.05, q + t * 0.02], [r * 0.86, r * 1.04, r * 1.02, r * 0.84], 10, "b_slate", smooth=35)
            s.paint = lambda v, n: ("b_flesh", 0.0) if n.z < -0.05 else ("b_slate", 0.08)
            m.add(s, bone="mass")
        o = (a + b) / 2
        m.add(horn([o + Vector((0, 0, 0.2)), o + Vector((o.x * 0.1, o.y * 0.1, 0.36)), o + Vector((o.x * 0.25, o.y * 0.25, 0.46))], 0.07, n=6), bone="mass")
    # The whip.
    for i in range(N):
        a = Vector(path[i])
        b = Vector(path[i + 1]) if i < N - 1 else a + Vector((0.2, -0.1, -0.06))
        r = 0.235 - 0.021 * i
        for h in range(2):
            p, q = a.lerp(b, h / 2), a.lerp(b, (h + 1) / 2)
            t = (q - p).normalized()
            s = tube([p - t * 0.03, p + t * 0.02, q - t * 0.04, q + t * 0.02], [r * 0.84, r * 1.04, r * 1.0, r * 0.82], 9, "b_slate", smooth=35)
            m.add(s.team() if h == 0 and i % 2 == 1 else s.set(lift=0.08 if h else 0.0), bone=f"whip{i}")
        back = (Vector((-0.7, 0.35, 0.0)) if i < 3 else Vector((-0.3, 0.15, 0.9))).normalized()
        o = a.lerp(b, 0.4) + back * r * 0.8
        m.add(horn([o, o + back * 0.12, o + back * 0.24 + Vector((0, 0, 0.06))], 0.07 - 0.004 * i, n=6), bone=f"whip{i}")
    m.add(ring_of(Vector((0.6, -0.23, 2.17)), (0.8, -0.45, -0.25), 0.14, "b_flesh"), bone="whip6")
    sick = tube([(0.56, -0.21, 2.2), (0.78, -0.33, 2.08), (0.9, -0.44, 1.82), (0.86, -0.5, 1.5), (0.7, -0.5, 1.22)], [(0.1, 0.13), (0.09, 0.17), (0.07, 0.16), (0.045, 0.11), 0], 8, "bone", smooth=40)
    m.add(sick, bone="whip6")
    # Head.
    H = Vector((0.5, -0.56, 0.56))
    f = Vector((0.45, -0.8, 0.1)).normalized()
    w = f.cross(Vector((0, 0, 1))).normalized()
    at = lambda x, y, z: H + f * x + w * y + Vector((0, 0, z))
    pair = lambda pts: [at(x, s * y, z) for x, y, z in pts for s in (1, -1)]
    m.add(hull(pair(((-0.12, 0.24, -0.08), (-0.12, 0.25, 0.14), (-0.05, 0.12, 0.28), (0.18, 0.2, 0.12), (0.2, 0.2, -0.06), (0.36, 0.09, 0.05), (0.36, 0.1, -0.06), (0.14, 0.1, 0.24))), "b_slate", 0.025).set(lift=0.1), bone="head")
    m.add(hull(pair(((-0.1, 0.2, -0.08), (-0.08, 0.17, -0.22), (0.32, 0.09, -0.08), (0.28, 0.07, -0.18))), "b_flesh", 0.02), bone="jaw")
    m.add(hull(pair(((0.12, 0.09, 0.26), (-0.12, 0.13, 0.29), (0.1, 0.0, 0.33), (-0.18, 0.0, 0.38), (0.16, 0.08, 0.2), (-0.14, 0.13, 0.2))), bevel=0.016).team(), bone="head")
    for s in (1, -1):
        m.add(eye(at(0.17, 0.185 * s, 0.1), (0.07, 0.05), f + w * s * 1.2 + Vector((0, 0, 0.5))), bone="head")
        m.add(horn([at(0.3, 0.075 * s, -0.04), at(0.36, 0.09 * s, -0.12), at(0.34, 0.085 * s, -0.22)], 0.036, n=5), bone="head")
        m.add(horn([at(-0.02, 0.2 * s, 0.18), at(-0.14, 0.31 * s, 0.27), at(-0.28, 0.35 * s, 0.32)], 0.055, n=6), bone="head")

    def sway(t, a, turns=1):
        return {f"whip{i}": (a * wave(t, turns, -0.09 * i), a * wave(t, turns, 0.25 - 0.09 * i), 0) for i in range(N)}

    def idle(t):
        d = sway(t, 2.6)
        d.update({"head": (0, 3 * wave(t, 1, 0.2), 9 * wave(t, 1, 0.4)), "jaw": (4 + 4 * wave(t, 2), 0, 0)})
        return d

    def attack(t):   # draws back, cracks right over, down to the ground before it
        d = {}
        for i in range(N):
            s = 0.018 * i
            k = curve(t, (0, 0), (0.16 + s, -1), (0.3 + s, 1.0), (0.42 + s, 0.8), (0.9, 0), (1, 0))
            d[f"whip{i}"] = (10 * k + 3 * max(0, k), (13 if i < 4 else 7) * k, 0)
        k = curve(t, (0, 0), (0.16, 1), (0.4, 1), (0.8, 0))
        d.update({"head": (6 * k, -6 * k, 0), "jaw": (24 * k, 0, 0)})
        return d
    def rise(t):   # it unrolls out of the ground
        k = 1 - curve(t, (0.1, 0), (0.85, 1))
        g = 1 - curve(t, (0, 0), (0.5, 1))
        return {**{f"whip{i}": ((14 - 3 * i) * k, (22 - 2 * i) * k, 0) for i in range(N)}, "mass": dict(p=(0, 0, -0.75 * g)), "head": (24 * k, 0, 0), "jaw": (26 * math.sin(math.pi * t), 0, 0)}
    # data/units.json gives it the prefix of a second form, though it has only one.
    m.clip("set", 1.2, rise)
    for pre in ("", "s_"):
        m.clip(pre + "idle", 3.6, idle, True)
        m.clip(pre + "attack", 0.9, attack, hit=0.27)

    def death(t):
        k = curve(t, (0, 0), (0.7, 1)) ** 1.4
        g = curve(t, (0.5, 0), (1, 1))
        return {**{f"whip{i}": ((14 - 3 * i) * k, (22 - 2 * i) * k, 0) for i in range(N)}, "mass": dict(p=(0, 0, -0.55 * g), s=(1, 1, 1 - 0.3 * g)), "head": (30 * k, 0, 10 * k), "jaw": (30 * k, 0, 0)}
    m.clip("death", 1.5, death)
    m.build()


# A hump of scales grown round a steel drum: the drum turns in front, on top the scales stand open and a sheaf of darts points at the sky. The team's: the open scales.
def drill_nest():
    m = Model("drill_nest", "beasts")
    m.bone("mass", (0, 0, 0))
    m.bone("pad", (0, 0, 0))
    m.bone("drum", (0, -0.62, 0.62), "mass")
    m.bone("lids", (0, 0.15, 1.35), "mass")
    m.bone("darts", (0, 0.12, 1.2), "mass")
    m.bone("heart", (0, -0.95, 0.62), "drum")
    m.bone("tip", (0, 0.05, 2.15), "darts")
    pad(m, 0.97, 41, 0.1, stones=0)
    m.add(lathe([(0.05, 0.84), (0.5, 0.8), (0.95, 0.66), (1.25, 0.48), (1.3, 0.36), (1.1, 0.3), (1.1, 0)], 14, "b_chitin", 40, "z").move(0, 0.1, 0), bone="mass")
    rnd = random.Random(43)
    for i, (z, r, n, l) in enumerate(((0.55, 0.78, 9, 0.62), (0.88, 0.7, 9, 0.6), (1.18, 0.55, 8, 0.52))):
        for k in range(n):
            a = 360 / n * (k + 0.5 * (i % 2)) + 90
            q = abs((a - 270 + 180) % 360 - 180)
            if q < (50, 38, 14)[i]:
                continue
            d = polar(1, a)
            t = tuft(polar(r * 0.84, a, z + 0.12, (0, 0.1)), d * 0.5 + Vector((0, 0, -1)), l * rnd.uniform(0.95, 1.06), 2 * math.pi * r / n * 1.45, "b_rust", -10, (d.x, d.y, 0.4), 0.065, 0.55)
            m.add(t.set(lift=rnd.uniform(-0.08, 0.08)), bone="mass")
    # The drum: rings of steel with a blade wheel, light at the hub.
    f = Vector((0, -1, 0.42)).normalized()
    c = Vector((0, -0.58, 0.62))
    m.add(lathe([(-0.2, 0.58), (0.16, 0.6), (0.24, 0.56), (0.24, 0.45), (0.14, 0.42), (0.14, 0)], 14, "mech_dark", 25).bevel(0.018).aim(f).move(*c), bone="mass")
    for k in range(8):
        a = math.radians(45 * k)

        pts = []
        for r, da, x in ((0.12, -0.3, 0.16), (0.12, 0.5, 0.16), (0.41, 0.12, 0.17), (0.4, 0.62, 0.17), (0.38, 0.5, 0.26), (0.14, 0.1, 0.24)):
            pts.append((x, r * math.cos(a + da), r * math.sin(a + da)))
        m.add(hull(pts, "mech_pale", 0.012).aim(f).move(*c), bone="drum")
    m.add(lathe([(0.14, 0.15), (0.25, 0.14), (0.28, 0.1)], 8, "gold", 25).aim(f).move(*c), bone="drum")
    m.add(lathe([(0.27, 0.1), (0.31, 0.06), (0.32, 0)], 8, smooth=60).aim(f).move(*c).glow("#fff8c0", "#ff9a1e", c + f * 0.32, 0.11), bone="heart")
    # Scales that stand open, and the darts.
    for k in range(7):
        a = 360 / 7 * k + 90
        d = polar(1, a)
        m.add(tuft(polar(0.36, a, 1.24, (0, 0.1)), d * 0.85 + Vector((0, 0, 0.75)), 0.6, 0.42, "white", 42, (-d.x, -d.y, 0.9), 0.06, 0.5).team(), bone="lids")
    for x, y, h in [(0.0, 0.1, 2.12)] + [(0.17 * math.cos(math.radians(a)), 0.1 + 0.17 * math.sin(math.radians(a)), 1.92) for a in range(30, 390, 60)]:
        o = Vector((x * 1.5, 0.1 + (y - 0.1) * 1.5, h))
        b = Vector((x, y, 1.0))
        m.add(tube([b, b.lerp(o, 0.62), b.lerp(o, 0.68), o], [0.055, 0.055, 0.085, 0], 6, "bone", smooth=40), bone="darts")
        m.add(tube([b.lerp(o, 0.5), b.lerp(o, 0.6)], [0.07, 0.07], 6, "mane", smooth=20), bone="darts")
    m.add(lathe([(1.12, 0.33), (1.16, 0.0)], 12, axis="z", smooth=60).move(0, 0.1, 0).glow("#ffd060", "#c03a08", (0, 0.1, 1.16), 0.34), bone="darts")
    # Struts of steel at the sides, bone claws at the foot.
    m.add(twin(hull([(0.62, -0.62, 0.02), (0.85, -0.55, 0.02), (0.66, -0.36, 0.02), (0.88, -0.3, 0.02), (0.62, -0.55, 0.72), (0.74, -0.42, 0.78), (0.6, -0.38, 0.72)], "mech_dark", 0.03).set(lift=0.05)), bone="mass")
    m.add(twin(tusk([(0.5, -0.86, 0.02), (0.56, -0.95, 0.24), (0.42, -0.97, 0.46)], 0.07, 6), tusk([(0.9, 0.1, 0.02), (0.98, 0.1, 0.28), (0.88, 0.1, 0.55)], 0.08, 6)), bone="pad")

    def turn(a):   # about the drum's own axis
        q = Matrix.Rotation(math.radians(a), 3, f).to_euler()
        return tuple(math.degrees(x) for x in q)

    def idle(t):
        return {"drum": turn(360 * t), "heart": dict(s=1 + 0.08 * wave(t, 4)), "lids": dict(s=(1 + 0.03 * wave(t, 2), 1 + 0.03 * wave(t, 2), 1)), "darts": dict(p=(0, 0, 0.02 * wave(t, 2, 0.2)))}

    def attack(t):
        k = curve(t, (0, 0), (0.1, 1), (0.3, 0.6), (0.45, -1), (1, 0))
        up, lo = max(0, k), max(0, -k)
        return {"drum": turn(360 * t), "darts": dict(p=(0, 0, 0.34 * up - 0.28 * lo), s=(1, 1, 1 - 0.3 * lo)), "lids": dict(s=(1 + 0.18 * up, 1 + 0.18 * up, 1 - 0.1 * up)), "mass": dict(s=(1 + 0.03 * up, 1 + 0.03 * up, 1 - 0.05 * up))}
    fit(m, 0.965)
    m.clip("idle", 4.0, idle, True)
    m.clip("attack", 0.6, attack, hit=0.05)
    ruin(m, 0.75, ("drum", (0, 0, 0), 0.2), ("lids", (12, 10, 0), 0.2), ("darts", (0, 24, 0), 0.4))
    m.build()


UNITS = (bile_pump, brood_pit, bone_altar, puffer_pit, warren, kennel, milk_den, flue, tunnel_worm, whip_worm, drill_nest)
