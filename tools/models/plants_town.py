"""The Plants' buildings. They do not turn: their front is -y here, where the camera is. docs/models-plants.md."""
from plants_units import *

ramp("brass", "#542e08", "#965c10", "#d59724", "#f6cb50", "#fff4bc")
ramp("violet", "#191538", "#2c2660", "#474088", "#726cba", "#bab6ee")
ROSE = ("#7a2a86", "#e85a9c", "#ffffff", "#7cecf4", "#22a8d8")


def plot(m, b):
    """Makes the model fill its plot of b cells."""
    v = np.vstack([p.v for p in m.parts])
    lo, hi = v.min(0), v.max(0)
    fit(m, b / max(hi[0] - lo[0], hi[1] - lo[1]), ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0))


def finish(m, b, idle, death, seconds=5.0):
    plot(m, b)
    m.clip("idle", seconds, idle, True)
    m.clip("death", 1.6, death)
    m.build()


def sink(t, *bones, low=0.5, tilt=9):
    """A building goes down into the ground, and what stood on it falls outward."""
    k = curve(t, (0, 0), (1, 1)) ** 1.4
    d = {"base": dict(p=(0, 0, -low * 0.25 * k), r=(0.4 * tilt * k, 0.5 * tilt * k, 0), s=(1, 1, 1 - 0.5 * k))}
    for i, b in enumerate(bones):
        a = 2.4 * i + 0.6
        d[b] = dict(p=(0.35 * math.cos(a) * k, 0.35 * math.sin(a) * k, -low * k), r=(-46 * math.sin(a) * k, 46 * math.cos(a) * k, 20 * k))
    return d


def hoop(profile, n, ramp, smooth=30):
    """A ring turned round x: the profile is closed, and there is nothing in the middle."""
    p = lathe(profile + profile[:1], n, ramp, smooth)
    p.f = p.f[:-2]
    p.edge = p.edge[:-2]
    return p


def facet(at, h, r, tones=ROSE, n=6, low=0.7, waist=0.0, tilt=(0, 0, 1)):
    """A tall cut stone: rose on the left, white in the middle, blue on the right. waist is how long its straight part is."""
    out = []
    if tones is ROSE and n == 6:
        tones = ("#e0508f", "#ffffff", "#35b8e4")
    ring = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    A = Vector(tilt).normalized()
    s = Vector((1, 0, 0))
    s = (s - A * s.dot(A)).normalized()
    t = A.cross(s)
    put = lambda x, y, z: tuple(Vector(at) + s * x + t * y + A * z)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        mx = (a[0] + b[0]) / 2 / r
        front = -(a[1] + b[1]) / 2 / r
        k = (mx * 0.5 + 0.5) if front > -0.2 else 0.95 if mx > 0 else 0.0
        c = tones[min(len(tones) - 1, max(0, int(k * len(tones))))]
        quads = [([put(*a, waist), put(*b, waist), put(0, 0, waist + h)], 0.18), ([put(*b, 0), put(*a, 0), put(0, 0, -h * low)], -0.25)]
        if waist > 0:
            quads.append(([put(*a, 0), put(*b, 0), put(*b, waist), put(*a, waist)], 0.0))
        for q, lift in quads:
            base = lin(c)
            col = base + (np.ones(3) - base) * lift if lift > 0 else base * (1 + 1.6 * lift)
            out.append(Part(q, [tuple(range(len(q)))]).set(mat="glow", flat_glow=lambda p, col=col: col))
    return out


def lotus(m, n=10, start=0.0, teams=True, metal="brass", leafy="violet"):
    """What the later buildings stand on: a flat lotus of brass with the team's petals in it. It reaches 1.5 out."""
    m.bone("base", (0, 0, 0))
    m.add(lathe([(0.0, 0.95), (0.16, 1.02), (0.24, 0.96), (0.27, 0.78), (0.34, 0.74), (0.38, 0.66), (0.38, 0)], 20, metal, 30, "z"), bone="base")
    m.add(whorl((0, 0, 0.14), (0, 0, 1), n, 0.86, 0.72, 83, leafy, 14, start + 180 / n, 0.6, 0.06, 0.5), bone="base")
    m.add(whorl((0, 0, 0.22), (0, 0, 1), n, 0.74, 0.62, 78, metal, 22, start, 0.62, 0.07, 0.5), bone="base")
    ring = whorl((0, 0, 0.3), (0, 0, 1), n, 0.66, 0.52, 74, metal, 26, start + 180 / n, 0.56, 0.05, 0.5)
    m.add(team(ring) if teams else ring, bone="base")


def blade(path, radii, ramp="brass", up=(0, 0, 1)):
    """A long leaf of brass that curves: flat, with a spine."""
    return tube(path, [(r, r * 0.42) if r else 0 for r in radii], 8, ramp, 1.6, up, 25).set(lift=0.06)


def glass_bud():
    """A shining stone as a bud, held by four pale roots that arch over it, over a seed of amber, in a wreath of the team's leaves."""
    m = Model("glass_bud", "plants")
    m.bone("base", (0, 0, 0))
    m.bone("stone", (0, 0, 1.2), "base")
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        c, q = math.cos(a), math.sin(a)
        m.add(tube([(0.25 * c, 0.25 * q, 0.34), (0.62 * c - 0.1 * q, 0.62 * q + 0.1 * c, 0.24), (0.98 * c, 0.98 * q, 0.02)], [0.2, 0.13, 0], 7, "bark_dark", ridge=(3, 0.1), smooth=45), bone="base")
    m.add(rock((0, 0, 0.32), (0.44, 0.44, 0.28), 6, "bark", 0.04), bone="base")
    for a in (-90, 30, 150):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(gem_of((0, 0, 0), 0.1).rot("z", a).move(0.41 * c, 0.41 * q, 0.36).set(flat_glow=lambda p: lin("#ffc040")), bone="base")
    m.add(team(whorl((0, 0, 0.42), (0, 0, 1), 10, 0.68, 0.44, 66, bend=44, start=0, r=0.22, thick=0.05)), bone="base")
    m.add(whorl((0, 0, 0.5), (0, 0, 1), 9, 0.5, 0.36, 46, "leaf_dark", 34, 15, 0.14, 0.05), bone="base")
    for i in range(4):
        a = math.radians(90 * i + 45)
        c, q = math.cos(a), math.sin(a)
        m.add(tube([(0.42 * c, 0.42 * q, 0.2), (0.76 * c, 0.76 * q, 0.55), (0.78 * c, 0.78 * q, 1.02), (0.56 * c, 0.56 * q, 1.42), (0.3 * c, 0.3 * q, 1.6)], [0.13, 0.13, 0.11, 0.09, 0.0], 12, "husk", ridge=(3, 0.08), smooth=50), bone="base")
    ice = ("#0f4f86", "#1f8cc4", "#5fd8f0", "#e8ffff", "#8fecf8")
    m.add(facet((0, 0, 1.2), 0.98, 0.42, ice, 8, 0.72, 0.12), bone="stone")
    finish(m, 2, lambda t: {"stone": dict(p=(0, 0, 0.04 * wave(t)), r=(0, 0, 6 * wave(t, 1, 0.25)), s=1 + 0.012 * wave(t, 2))}, lambda t: sink(t, "stone", low=0.9))


def sap_tap():
    """A stump with a spout, a stream of blue into a bowl of leaves in front, long drooping leaves on the stump, the team's flower on its side."""
    m = Model("sap_tap", "plants")
    m.bone("base", (0, 0, 0))
    m.bone("crown", (-0.45, 0.45, 1.7), "base")
    m.bone("stream", (0.42, -0.4, 1.2), "base")
    m.bone("pool", (0.42, -0.42, 0.42), "base")
    S = np.array((-0.45, 0.45, 0))
    m.add(tube([S, S + (0, 0, 0.3), S + (0.02, 0, 0.8), S + (0, 0, 1.3), S + (0, 0, 1.62)], [0.78, 0.66, 0.56, 0.52, 0.6], 16, "bark", ridge=(8, 0.07), twist=8, smooth=40), bone="base")
    m.add(lathe([(1.6, 0.42), (1.63, 0.0)], 12, "husk", axis="z").move(*S), bone="base")
    for i in range(9):
        a = math.radians(40 * i + 8)
        c, q = math.cos(a), math.sin(a)
        r = min(1.02 / max(abs(c), 1e-3), 1.02 / max(abs(q), 1e-3), 1.25)
        r = min(r, 1.05) if c * -1 > 0.3 or q > 0.3 else r
        m.add(tube([S + (0.4 * c, 0.4 * q, 0.42), S + (0.72 * c, 0.72 * q, 0.2), S + (r * c, r * q, 0.02)], [0.26, 0.17, 0], 7, "bark_dark", ridge=(3, 0.1)), bone="base")
    m.add(tube([S + (0.3, -0.3, 1.2), (0.1, -0.1, 1.32), (0.36, -0.34, 1.28), (0.44, -0.42, 1.2)], [0.2, 0.17, 0.15, 0.15], 9, "husk", ridge=(3, 0.08)), bone="base")
    m.add(lathe([(-0.02, 0.1), (0.03, 0.1)], 8).aim((0.6, -0.6, -0.4)).move(0.45, -0.43, 1.2).glow("#c8ffff"), bone="base")
    m.add(tube([(0.42, -0.4, 1.26), (0.47, -0.45, 0.9), (0.47, -0.45, 0.4)], [0.09, 0.075, 0.1], 7).set(mat="glow", flat_glow=lambda p: lin("#e8ffff") if int(p[2] * 8) % 2 else lin("#58d0ea")), bone="stream")
    # The bowl.
    B = (0.45, -0.45, 0.08)
    m.add(lathe([(0, 0.4), (0.1, 0.66), (0.3, 0.8), (0.4, 0.8), (0.4, 0.7), (0.3, 0.62), (0.28, 0)], 18, "leaf_dark", 45, "z").move(*B), bone="base")
    m.add(lathe([(0.26, 0.7), (0.32, 0.7), (0.33, 0)], 18, axis="z").move(*B).glow("#dfffff", "#1496c8", (0.4, -0.52, 0.41), 0.62), bone="pool")
    m.add(whorl((B[0], B[1], 0.12), (0, 0, 1), 9, 0.72, 0.56, 62, "leaf", 22, 10, 0.42, 0.05, 0.55), bone="base")
    m.add(team(whorl((B[0], B[1], 0.2), (0, 0, 1), 9, 0.46, 0.36, 54, bend=34, start=30, r=0.6, thick=0.045, tip=0.55)), bone="base")
    for i, (a, l) in enumerate(((-20, 1.1), (45, 0.95), (100, 0.95), (150, 0.95), (205, 0.95), (262, 1.15))):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tipped(4, "leaf" if i % 2 else "leaf_dark", "fern", tuple(S + (0.1 * c, 0.1 * q, 1.62)), (c, q, 0.75), l, 0.5, 105, thick=0.05, rib="moss"), bone="crown")
    m.add(whorl(tuple(S + (0, 0, 1.6)), (0, 0, 1), 5, 0.7, 0.4, 24, "leaf", 26, 12, 0.08, 0.05), bone="crown")
    m.add(flower(tuple(S + (-0.12, -0.6, 0.85)), (-0.1, -1, 0.55), 0.42), bone="base")
    m.add(flower(tuple(S + (0.56, 0.1, 1.2)), (1, 0.1, 0.6), 0.3), bone="base")
    finish(m, 3, lambda t: {"crown": (3 * wave(t), 3 * wave(t, 1, 0.25), 0), "stream": dict(s=(1 + 0.12 * wave(t, 8), 1 + 0.12 * wave(t, 8, 0.3), 1)), "pool": dict(p=(0, 0, 0.012 * wave(t, 4)), s=(1 + 0.01 * wave(t, 4),) * 2 + (1,))},
           lambda t: {**sink(t, "crown"), "stream": dict(s=max(0.02, 1 - 3 * t)), "pool": dict(p=(0, 0, -0.2 * t))})


def bower():
    """Two trunks as gateposts, a roof of leaves over them, the team's enormous flower in the middle of it, a floor of golden light between."""
    m = Model("bower", "plants")
    m.bone("base", (0, 0, 0))
    m.bone("roof", (0, 0, 2.0), "base")
    m.bone("bloom", (0, -0.35, 2.3), "roof")
    m.bone("gate", (0, -0.2, 0.2), "base")
    m.add(hull([(1.45, 0.9, 0), (0.9, 1.45, 0), (1.4, 0.85, 0.14), (0.85, 1.4, 0.14), (-1.45, 0.9, 0), (-0.9, 1.45, 0), (-1.4, 0.85, 0.14), (-0.85, 1.4, 0.14), (1.45, -0.9, 0), (0.9, -1.4, 0), (1.4, -0.85, 0.14), (0.85, -1.35, 0.14), (-1.45, -0.9, 0), (-0.9, -1.4, 0), (-1.4, -0.85, 0.14), (-0.85, -1.35, 0.14)], "moss", 0.04), bone="base")
    m.add(lathe([(0.12, 0.7), (0.2, 0.66), (0.21, 0)], 18, axis="z").scale(1, 1.55, 1).move(0, -0.3, 0).glow(HOT, "#f59410", (0, -0.45, 0.2), 0.95), bone="gate")
    m.add(lathe([(0.1, 0.78), (0.2, 0.76), (0.24, 0.7), (0.2, 0.62), (0.1, 0.62)], 18, "husk", 30, "z").scale(1, 1.55, 1).move(0, -0.3, 0), bone="base")
    for i in range(5):
        a = math.radians(72 * i + 54)
        m.add(tuft((0.3 * math.cos(a), -0.3 + 0.46 * math.sin(a), 0.2), (math.cos(a), 1.5 * math.sin(a), 0.03), 0.42, 0.24, "sun", 8, (0, 0, 1), 0.03, 0.6), bone="base")
    for s in (1, -1):
        for y, r, h in ((-0.35, 0.36, 1.9), (0.62, 0.32, 1.8)):
            m.add(tube([(s * 1.02, y, 0.05), (s * 0.98, y, 0.5), (s * 0.94, y, 1.2), (s * 0.8, y, h)], [r * 1.2, r, r * 0.86, r * 0.95], 12, "bark_dark" if y > 0 else "bark", ridge=(6, 0.09), twist=9, smooth=40), bone="base")
            for a in (-80, -20, 40, 100, 200):
                c, q = math.cos(math.radians(a)) * s, math.sin(math.radians(a))
                m.add(tube([(s * 1.0 + 0.2 * c, y + 0.2 * q, 0.38), (s * 1.0 + 0.36 * c, y + 0.4 * q, 0.2), (s * 1.0 + 0.44 * c, y + 0.62 * q, 0.1)], [0.15, 0.11, 0.02], 6, "bark_dark"), bone="base")
        m.add(tube([(s * 0.85, -0.35, 1.7), (s * 0.5, -0.36, 2.02), (0, -0.36, 2.14)], [0.24, 0.19, 0.18], 8, "bark", ridge=(3, 0.1)), bone="base")
        for x, y, r in ((0.98, -0.72, 0.24), (0.76, -0.68, 0.18)):
            m.add(flower((s * x, y, 1.9 - 0.9 * abs(x - 0.76)), (s * 0.2, -1, 0.7), r), bone="roof")
    # The roof: leaves in rows that part before the flower.
    for s in (1, -1):
        m.add(dome((0.72 * s, 0.18, 2.05), (0.72, 0.86, 0.42), 24, 0.6, ("leaf", "leaf_dark", "leaf_dark"), seed=6 + s), bone="roof")
    m.add(dome((0, 0.62, 2.18), (0.66, 0.62, 0.4), 15, 0.56, ("leaf_dark", "leaf"), seed=8), bone="roof")
    ax = Vector((0, -0.62, 1)).normalized()
    at = Vector((0, -0.42, 2.34))
    m.add(whorl(at - ax * 0.06, ax, 9, 0.98, 0.5, 86, "fern", 16, 20, 0.12, 0.05), bone="bloom")
    m.add(team(whorl(at, ax, 8, 0.8, 0.6, 76, bend=16, start=0, r=0.12, thick=0.06, tip=0.55)), bone="bloom")
    m.add(team(whorl(at + ax * 0.08, ax, 6, 0.52, 0.42, 52, bend=14, start=20, r=0.1, thick=0.05, tip=0.55)), bone="bloom")
    m.add(lathe([(0.02, 0.2), (0.16, 0.2), (0.26, 0.1), (0.29, 0)], 10).aim(ax).move(*at).glow(HOT, SAP, at + ax * 0.3, 0.24), bone="bloom")
    for x, l in ((-0.45, 0.5), (-0.2, 0.34), (0.25, 0.42), (0.48, 0.3)):
        m.add(tube([(x, -0.52, 2.02), (x + 0.02, -0.56, 2.02 - l * 0.5), (x, -0.54, 2.02 - l)], [0.04, 0.035, 0.0], 5, "moss"), bone="roof")
    finish(m, 3, lambda t: {"roof": (1 * wave(t), 1 * wave(t, 1, 0.25), 0), "bloom": dict(r=(1.5 * wave(t, 1, 0.1), 0, 4 * wave(t)), s=1 + 0.02 * wave(t, 2)), "gate": dict(s=(1 + 0.03 * wave(t, 2), 1 + 0.03 * wave(t, 2), 1))}, lambda t: {**sink(t, "roof", low=1.1), "bloom": (20 * t, 30 * t, 0), "gate": dict(s=max(0.02, 1 - 1.4 * t))})


def spore_house():
    """A house under one huge cap, rust red with pale patches and the team's rim, a door like a forge's mouth, two small caps beside it, flowers at the step."""
    m = Model("spore_house", "plants")
    m.bone("base", (0, 0, 0))
    m.bone("cap", (0, 0.2, 1.4), "base")
    m.bone("fire", (0, -0.75, 0.5), "base")
    m.bone("small0", (-1.08, -0.72, 0.5), "base")
    m.bone("small1", (1.1, -0.5, 0.5), "base")
    m.add(tube([(0, 0.15, 0), (0, 0.15, 0.4), (0, 0.18, 0.95), (0, 0.2, 1.5)], [0.95, 0.84, 0.72, 0.8], 18, "bark", ridge=(9, 0.05), smooth=35), bone="base")
    m.add(lathe([(0, 1.3), (0.08, 1.32), (0.13, 1.2), (0.13, 0)], 20, "moss", 30, "z").move(0, 0.06, 0), bone="base")
    def bell(at, r, h, spots, bone, seed, n=20):
        x, y, z = at
        k = lambda p: p.scale(r, r, h).move(x, y, z)
        wob = lambda a, b, c: (a * (1 + 0.03 * math.sin(3 * math.atan2(b, a) + seed)), b * (1 + 0.03 * math.sin(3 * math.atan2(b, a) + seed)), c)
        m.add(k(lathe([(-0.02, 0.8), (0.04, 0.98), (0.2, 0.96), (0.45, 0.84), (0.7, 0.62), (0.88, 0.36), (0.97, 0.14), (1.0, 0)], n, "wine", 50, "z").warp(wob)).set(lift=0.06), bone=bone)
        m.add(k(lathe([(-0.14, 0.86), (-0.17, 0.98), (-0.08, 1.06), (0.05, 1.05), (0.09, 0.98), (0.0, 0.85)], n, smooth=50, axis="z").warp(wob)).team(), bone=bone)
        m.add(k(lathe([(-0.32, 0.3), (-0.12, 0.92), (0.0, 0.9)], n, "husk", 25, "z")), bone=bone)
        rnd = random.Random(seed)
        for i in range(spots):
            a = i * 2.399963 + 0.3 * rnd.random()
            u = 0.24 + 0.68 * ((i + 0.5) / spots) ** 0.7
            zz = float(np.interp(u, [0, 0.14, 0.36, 0.62, 0.84, 0.96], [1.0, 0.97, 0.88, 0.7, 0.45, 0.2]))
            nn = Vector((math.cos(a) * u ** 1.7 / r, math.sin(a) * u ** 1.7 / r, zz ** 0.8 * 0.75 / h + 0.12)).normalized()
            s = r * rnd.uniform(0.09, 0.19)
            sp = lathe([(-0.03, s), (0.02, s * 0.94), (0.05, s * 0.6), (0.055, 0)], 7, "cream", 30).rot("x", rnd.uniform(0, 50)).scale(1, rnd.uniform(0.7, 1), 1)
            m.add(sp.aim(nn).move(x + math.cos(a) * u * r, y + math.sin(a) * u * r, z + zz * h), bone=bone)
    bell((0, 0.24, 1.42), 1.22, 1.08, 17, "cap", 3, 22)
    for i, (x, y, h, r) in enumerate(((-1.08, -0.72, 0.62, 0.42), (1.1, -0.5, 0.48, 0.38))):
        m.add(tube([(x, y, 0.05), (x, y, h * 0.6), (x, y, h)], [0.2, 0.16, 0.17], 9, "husk", ridge=(4, 0.06)), bone=f"small{i}")
        bell((x, y, h), r, 0.4, 7, f"small{i}", 5 + i, 12)
    arch = [(-0.36, 0), (-0.36, 0.5), (-0.2, 0.86), (0, 1.0), (0.2, 0.86), (0.36, 0.5), (0.36, 0)]
    m.add(slab([(x * 1.42, z * 1.17) for x, z in arch], 0.34, "bark_dark", 0.04).move(0, -0.7, 0.1).set(lift=0.1), bone="base")
    m.add(slab(arch, 0.4, bevel=0).move(0, -0.71, 0.12).glow(HOT, "#ff8a14", (0, -0.92, 0.38), 0.6), bone="fire")
    m.add(box(0.9, 0.42, 0.16, "bark", 0.03).move(0, -1.12, 0.05), bone="base")
    m.add(slab([(-0.36, 0.0), (0.36, 0), (0.3, 0.3), (-0.3, 0.3)], 0.3, "bark", 0.04).move(0, -1.02, 0.18), bone="base")
    for s in (1, -1):
        m.add(flower((s * 0.66, -1.1, 0.26), (s * 0.2, -0.7, 1), 0.27), bone="base")
        m.add(tuft((s * 0.9, 0.9, 0.12), (s, 0.8, 0.5), 0.6, 0.4, "leaf", 60), bone="base")
    finish(m, 3, lambda t: {"cap": dict(r=(0.8 * wave(t), 0.8 * wave(t, 1, 0.25), 0), s=(1 + 0.012 * wave(t, 2), 1 + 0.012 * wave(t, 2), 1 - 0.016 * wave(t, 2))), "small0": (2 * wave(t, 1, 0.3), 0, 0), "small1": (2 * wave(t, 1, 0.6), 0, 0), "fire": dict(s=(1 + 0.03 * wave(t, 5), 1, 1 + 0.04 * wave(t, 7)))}, lambda t: {**sink(t, "cap", "small0", "small1", low=0.8), "fire": dict(s=max(0.02, 1 - 1.5 * t))})


def lattice():
    """A web of stones and shining threads, hung between two tall leaves of brass; it leans back, so that it shows from above."""
    m = Model("lattice", "plants")
    lotus(m, 10)
    m.bone("web", (0, 0.1, 0.5), "base")
    tilt = 28
    lay = lambda x, z: tuple(Vector((x, 0.0, 0)) + Vector((0, math.sin(math.radians(tilt)), math.cos(math.radians(tilt)))) * z + Vector((0, -0.3, 0.42)))
    for s in (1, -1):
        path = [(0.5 * s, 0.15, 0.3), (1.05 * s, 0.1, 0.8), (1.22 * s, 0.32, 1.55), (0.98 * s, 0.62, 2.3), (0.62 * s, 0.82, 2.75)]
        m.add(blade(path, [0.22, 0.36, 0.36, 0.24, 0], "brass", (0, 1, 0)), bone="base")
        m.add(blade([(x * 1.08, y + 0.1, z * 0.82) for x, y, z in path], [0.2, 0.32, 0.3, 0.2, 0], "violet", (0, 1, 0)), bone="base")
    N = {"a": (0, 2.3), "b": (-0.62, 1.92), "c": (0.62, 1.92), "d": (-0.36, 1.35), "e": (0.36, 1.35), "f": (-0.78, 0.95), "g": (0.78, 0.95), "h": (0, 0.9), "i": (-0.42, 0.45), "j": (0.42, 0.45)}
    for a, b in ("ab", "ac", "bd", "ce", "de", "df", "eg", "dh", "eh", "fi", "gj", "hi", "hj", "bf", "cg"):
        p, q = lay(*N[a]), lay(*N[b])
        m.add(tube([p, q], [0.034, 0.034], 5).glow("#7cecf4" if ord(a) % 2 else "#f07ab4"), bone="web")
    for k, (x, z) in N.items():
        big = k in "ah"
        m.add(facet(lay(x, z), 0.34 if big else 0.25, 0.2 if big else 0.15, tilt=(0, 0.45, 1), low=0.9), bone="web")
    m.add(facet((0, -0.86, 0.34), 0.24, 0.13), bone="base")
    finish(m, 3, lambda t: {"web": dict(p=(0, 0, 0.02 * wave(t)), r=(1.5 * wave(t, 1, 0.2), 0, 0), s=1 + 0.01 * wave(t, 2))}, lambda t: sink(t, "web", low=1.0))


def pitcher_pit():
    """A red mouth wide open to the sky, a ring of teeth, amber deep inside, a spotted lid that stands behind it, a collar of leaves. It spits."""
    m = Model("pitcher_pit", "plants")
    m.bone("base", (0, 0, 0))
    m.bone("mouth", (0, 0, 0.4), "base")
    m.bone("sap", (0, 0, 0.75), "mouth")
    m.bone("lid", (0, 0.62, 1.05), "mouth")
    m.bone("tip", (0, 0, 1.25), "mouth")
    m.add(whorl((0, 0, 0.08), (0, 0, 1), 8, 0.84, 0.56, 72, "leaf_dark", 30, 0, 0.22, 0.05), bone="base")
    m.add(team(whorl((0, 0, 0.2), (0, 0, 1), 8, 0.7, 0.46, 60, bend=42, start=22.5, r=0.36, thick=0.05)), bone="base")
    n = 20
    belly = lathe([(0.02, 0.36), (0.25, 0.62), (0.6, 0.7), (0.85, 0.62), (0.98, 0.64), (1.08, 0.78), (1.17, 0.8), (1.22, 0.7), (1.16, 0.58), (1.0, 0.5), (0.7, 0.5), (0.7, 0)], n, "wine", 40, "z")
    belly.warp(lambda x, y, z: (x * (1 + 0.03 * math.cos(10 * math.atan2(y, x))), y * (1 + 0.03 * math.cos(10 * math.atan2(y, x))), z + 0.12 * y))
    belly.paint = lambda p, q: ("wine", -0.3) if math.hypot(p[0], p[1]) < 0.59 and p[2] > 0.66 else (("ember", 0.05) if p[2] > 1.0 and int((math.atan2(p[1], p[0]) + math.pi) / math.pi * 10) % 2 else ("wine", 0.12)) if p[2] > 0.95 else ("leaf", 0) if p[2] < 0.35 else ("wine", 0.0)
    m.add(belly, bone="mouth")
    m.add(lathe([(0.72, 0.5), (0.86, 0.49), (0.88, 0)], 16, axis="z").glow(HOT, "#f08408", (0.1, -0.14, 0.88), 0.42), bone="sap")
    for i in range(12):
        a = math.radians(30 * i + 15)
        c, q = math.cos(a), math.sin(a)
        z = 1.17 + 0.085 * q
        m.add(tube([(0.68 * c, 0.68 * q, z), (0.54 * c, 0.54 * q, z + 0.12), (0.36 * c, 0.36 * q, z + 0.1)], [0.065, 0.045, 0], 5, "bone"), bone="mouth")
    m.add(tube([(0, 0.6, 0.85), (0, 0.82, 1.15), (0, 0.8, 1.42)], [0.16, 0.13, 0.12], 8, "leaf_dark"), bone="lid")
    d = Vector((0, 0.12, 1)).normalized()
    m.add(tipped(5, "leaf", "wine", (0, 0.76, 1.32), d, 1.0, 1.15, -34, (0, -1, 0.2), 0.09, 0.42, 7, rib="wine"), bone="lid")
    for x, z, s in ((-0.28, 1.72, 0.08), (0.3, 1.62, 0.09), (0.2, 1.95, 0.06), (-0.2, 1.5, 0.06), (-0.16, 2.0, 0.055)):
        y = 0.76 + 0.02 - 0.2 * ((z - 1.32) / 0.9) ** 2 - 0.36 * abs(x)
        m.add(lathe([(-0.06, s), (0.02, s * 0.8), (0.03, 0)], 7, "wine", 30).aim((0, -1, 0.3)).move(x, y, z), bone="lid")

    def idle(t):
        return {"mouth": dict(s=(1 + 0.015 * wave(t), 1 + 0.015 * wave(t), 1 - 0.015 * wave(t))), "lid": (3 * wave(t, 1, 0.2), 2 * wave(t, 1, 0.4), 0), "sap": dict(p=(0, 0, 0.02 * wave(t, 2)))}

    def attack(t):
        k = curve(t, (0, 1), (0.12, 1), (0.4, -0.25), (0.7, 0))
        return {"mouth": dict(s=(1 + 0.1 * k, 1 + 0.1 * k, 1 - 0.14 * k)), "lid": (-16 * k, 0, 0), "sap": dict(p=(0, 0, 0.16 * k), s=1 - 0.05 * k)}
    m.clip("attack", 0.7, attack, hit=0.0)
    finish(m, 2, idle, lambda t: {**sink(t, "lid", low=0.6), "sap": dict(s=max(0.02, 1 - 1.3 * t))}, 3.0)


def dew_still():
    """One great drop of dew, dark below and white above, held between two blades of brass."""
    m = Model("dew_still", "plants")
    lotus(m, 8, 22.5)
    m.bone("drop", (0, 0, 1.6), "base")
    for s in (1, -1):
        path = [(0.45 * s, 0.05, 0.3), (1.12 * s, 0.05, 0.85), (1.28 * s, 0.08, 1.6), (1.0 * s, 0.1, 2.4), (0.6 * s, 0.1, 2.95)]
        m.add(blade(path, [0.24, 0.4, 0.4, 0.26, 0], "brass", (0, 1, 0)), bone="base")
        m.add(tube([(0.95 * s, -0.42, 0.3), (1.1 * s, -0.56, 0.62), (1.02 * s, -0.55, 0.98)], [0.13, 0.1, 0], 7, "violet"), bone="base")
        m.add(tube([(0.95 * s, 0.52, 0.3), (1.1 * s, 0.66, 0.62), (1.02 * s, 0.65, 0.98)], [0.13, 0.1, 0], 7, "violet"), bone="base")
    m.add(tube([(0, 0, 0.36), (0, 0, 0.62), (0, 0, 0.86)], [0.2, 0.11, 0.0], 8, "brass"), bone="base")
    prof = [(-0.72, 0), (-0.68, 0.2), (-0.5, 0.46), (-0.24, 0.62), (0.02, 0.64), (0.3, 0.52), (0.58, 0.32), (0.84, 0.14), (1.1, 0)]
    drop = lathe(prof, 22, axis="z").move(0, 0, 1.58)
    deep, mid, pale = lin("#0b4568"), lin("#1a93ae"), lin("#8ff0ea")

    def water(p):
        d = (Vector(p) - Vector((0, 0, 1.6)))
        d.normalize()
        k = d.dot(Vector((-0.35, -0.5, 0.79)))
        c = deep + (mid - deep) * min(1, max(0, 0.45 + k * 0.9))
        c = c + (pale - c) * min(1, max(0, (k - 0.35) * 1.4))
        return c + (np.ones(3) - c) * min(1, max(0, (k - 0.9) * 12))
    m.add(drop.set(mat="glow", flat_glow=water), bone="drop")
    for a, h in ((20, 0.9), (140, 1.2), (260, 1.0)):
        p = (0.86 * math.cos(math.radians(a)), 0.86 * math.sin(math.radians(a)), h + 0.6)
        m.add(lathe([(-0.09, 0), (-0.02, 0.07), (0.12, 0)], 7, axis="z").move(*p).glow("#ffffff", "#36b8cc", p, 0.1), bone="drop")
    finish(m, 2, lambda t: {"drop": dict(p=(0, 0, 0.05 * wave(t)), s=(1 - 0.02 * wave(t, 2), 1 - 0.02 * wave(t, 2), 1 + 0.03 * wave(t, 2)))}, lambda t: {**sink(t), "drop": dict(s=curve(t, (0, 1), (0.2, 1.15), (0.4, 0.02)), p=(0, 0, -0.4 * t))}, 4.0)


def loom():
    """Ribs of brass bent to a frame, threads of light strung across it one above the other, a shuttle of stone that runs along them."""
    m = Model("loom", "plants")
    lotus(m, 10, 0)
    m.bone("frame", (0, 0.1, 0.4), "base")
    m.bone("shuttle", (0, -0.15, 1.35), "frame")
    lean = lambda x, z, y=0.0: (x, -0.42 + y + 0.52 * z * 0.75, 0.42 + z * 0.88)
    for s in (1, -1):
        path = [lean(0.62 * s, 0), lean(1.12 * s, 0.5), lean(1.25 * s, 1.2), lean(1.05 * s, 1.95), lean(0.62 * s, 2.5)]
        m.add(blade(path, [0.22, 0.32, 0.34, 0.26, 0.0], "brass", (0, 1, 0)), bone="frame")
        for z, x in ((0.55, 1.22), (1.15, 1.36), (1.75, 1.24)):   # lapped scales on the outside of the ribs
            m.add(tuft(lean(x * s, z - 0.2, 0.04), (0.35 * s, 0.3, 1), 0.62, 0.32, "brass", 30, (s, -0.3, 0), 0.06, 0.55).set(lift=0.08), bone="frame")
        m.add(tube([lean(0.72 * s, 2.3), lean(0.85 * s, 2.5, 0.06), lean(0.8 * s, 2.78, 0.05)], [0.08, 0.07, 0], 6, "violet"), bone="frame")
        # Legs behind, so that it stands.
        m.add(tube([lean(1.12 * s, 1.7), (1.1 * s, 0.95, 0.95), (0.95 * s, 0.98, 0.25)], [0.1, 0.12, 0.14], 7, "violet"), bone="frame")
    for i in range(11):
        z = 0.42 + 0.185 * i
        w = float(np.interp(z, [0, 0.5, 1.2, 1.95, 2.5], [0.62, 1.12, 1.25, 1.05, 0.62])) - 0.08
        c = ("#7cecf4", "#36b4ea", "#7cecf4", "#f07ab4")[i % 4]
        m.add(tube([lean(-w, z), lean(w, z)], [0.034, 0.034], 5).glow(c), bone="frame")
    m.add(tube([lean(-0.9, 2.18), lean(0, 2.42), lean(0.9, 2.18)], [0.08, 0.11, 0.08], 7, "brass"), bone="frame")
    m.add(facet(lean(0, 1.18, -0.12), 0.42, 0.17, tilt=(0, 0.4, 1), low=1.0), bone="shuttle")
    m.add(both(tuft(lean(0, 1.05, -0.12), (0, 1, 0.25), 0.1, 0.1, "brass", 20)), bone="shuttle")
    for s in (1, -1):
        m.add(tuft(lean(0.04 * s, 0.98, -0.12), (s, 0, 0.45), 0.46, 0.24, "brass", 50, (0, -0.5, 1), 0.05), bone="shuttle")
    # Cloth half done falls over the lotus in the team's colour.
    m.add(slab([(-0.52, 0), (0.52, 0), (0.46, 0.95), (0.2, 1.05), (0, 0.95), (-0.2, 1.05), (-0.46, 0.95)], 0.05, bevel=0, plane="xy").warp(lambda x, y, z: (x, -0.36 - y * 0.78, 0.68 + z - 0.45 * y * y)).team().set(lift=0.45), bone="frame")
    finish(m, 3, lambda t: {"shuttle": dict(p=(0.72 * wave(t), 0, 0), r=(0, 12 * wave(t, 1, 0.25), 0))}, lambda t: {**sink(t, "frame", low=1.0), "shuttle": dict(p=(0.4 * t, -0.5 * t, -0.8 * t * t), r=(0, 100 * t, 0))}, 3.0)


def ring_dock():
    """A great ring of brass that leans back, night with stars turning in it, one tall stone in the middle, four points like a compass."""
    m = Model("ring_dock", "plants")
    lotus(m, 10, 18)
    ax = Vector((0, -0.75, 0.75)).normalized()
    C = Vector((0, 0.12, 1.62))
    m.bone("ring", C, "base")
    m.bone("night", C, "ring")
    m.bone("stone", C + ax * 0.1, "ring")
    put = lambda p: p.aim(ax, (0, 0.7, 0.7)).move(*C)
    m.add(put(hoop([(-0.2, 0.98), (-0.16, 1.22), (0.0, 1.34), (0.16, 1.24), (0.2, 1.02), (0.12, 0.93), (-0.12, 0.93)], 26, "brass", 30)), bone="ring")
    m.add(put(hoop([(0.17, 1.2), (0.225, 1.16), (0.225, 1.08), (0.18, 1.05)], 26, "cream", 30)).set(lift=0.1), bone="ring")
    m.add(put(lathe([(-0.12, 0.95), (-0.06, 0.95), (-0.02, 0)], 26, "violet", 30)).set(lift=-0.18), bone="ring")
    side = Vector((1, 0, 0))
    up = ax.cross(side)
    for k in range(5):    # arms of the whirl
        path = []
        for i in range(6):
            a = math.radians(72 * k + 26 * i)
            r = 0.86 - 0.12 * i
            path.append(C + (side * math.cos(a) + up * math.sin(a)) * r + ax * (0.01 + 0.012 * i))
        m.add(tube(path, [0.03, 0.075, 0.085, 0.08, 0.06, 0.02], 5, "violet").set(lift=0.22), bone="night")
    rnd = random.Random(8)
    for i in range(16):
        a, r = i * 2.399963, 0.42 + 0.46 * rnd.random()
        p = C + (side * math.cos(a) + up * math.sin(a)) * r + ax * 0.09
        s = rnd.choice((0.025, 0.035, 0.045))
        m.add(lathe([(-s, 0), (0, s), (s, 0)], 4).move(*p).glow("#ffffff" if i % 3 else "#8ff0ff"), bone="night")
    m.add(facet(tuple(C + ax * 0.16 - Vector((0, 0, 0.05))), 0.5, 0.27, tilt=(0, 0.6, 0.8), low=1.0, waist=0.1), bone="stone")
    for a in (0, 90, 180, 270):
        d = side * math.cos(math.radians(a)) + up * math.sin(math.radians(a))
        m.add(tube([C + d * 1.2, C + d * 1.42, C + d * 1.62], [0.13, 0.09, 0.0], 6, "cream" if a % 180 else "brass"), bone="ring")
    for s in (1, -1):
        m.add(blade([(0.5 * s, 0.3, 0.3), (1.0 * s, 0.42, 0.7), (1.18 * s, 0.4, 1.3)], [0.26, 0.24, 0.0], "brass", (0, 1, 0)), bone="base")
        m.add(tuft(tuple(C + side * 0.9 * s - up * 0.75 + ax * 0.2), side * s - up * 0.6 + ax * 0.2, 0.62, 0.42, "white", 40, ax, 0.05, 0.55).team(), bone="ring")
        m.add(tuft(tuple(C + side * 0.9 * s + up * 0.75 + ax * 0.2), side * s + up * 0.6 + ax * 0.2, 0.62, 0.42, "white", 40, ax, 0.05, 0.55).team(), bone="ring")
    m.add(tube([(0, 0.7, 0.2), (0, 0.95, 0.8), (0, 0.62, 1.3)], [0.24, 0.18, 0.14], 8, "violet"), bone="base")

    def idle(t):
        q = Matrix.Rotation(2 * math.pi * t, 3, ax).to_euler("XYZ")
        return {"night": tuple(math.degrees(x) for x in q), "stone": dict(p=tuple(ax * 0.05 * wave(t)), s=1 + 0.02 * wave(t, 2))}
    finish(m, 3, idle, lambda t: {**sink(t, "ring", low=1.0), "stone": dict(s=max(0.02, 1 - 1.2 * t))}, 8.0)


def mirror_court():
    """Two mirrors of brass, tall shells that face each other, and between them one stone that both of them hold."""
    m = Model("mirror_court", "plants")
    lotus(m, 8, 22.5)
    m.bone("stone", (0, 0, 1.45), "base")
    m.bone("left", (-0.9, 0, 0.5), "base")
    m.bone("right", (0.9, 0, 0.5), "base")
    for s, b in ((-1, "left"), (1, "right")):
        # A shell: rows across, hollow toward the middle.
        v, f, n, k = [], [], 9, 9
        for lay in (0, 1):
            for j in range(k):
                z = j / (k - 1)
                half = 0.78 * math.sin(math.pi * (0.1 + 0.9 * z)) ** 0.8 * (1 - 0.35 * z) if j < k - 1 else 0.0
                for i in range(n):
                    u = -1 + 2 * i / (n - 1)
                    bow = 0.44 * (1 - u * u) * half + 0.16 * math.sin(math.pi * z)
                    v.append((s * (0.82 + bow - 0.45 * max(0, z - 0.45) - (0.1 if lay else 0)), u * half, 0.35 + 2.2 * z))
        for j in range(k - 1):
            for i in range(n - 1):
                a = j * n + i
                f.append((a, a + 1, a + n + 1, a + n))
                c = a + n * k
                f.append((c, c + n, c + n + 1, c + 1))
        for j in range(k - 1):
            for i in (0, n - 1):
                a, c = j * n + i, j * n + i + n * k
                q = (a, a + n, c + n, c)
                f.append(q if i == 0 else q[::-1])
        for i in range(n - 1):
            f.append((i, i + n * k, i + 1 + n * k, i + 1))
        bm = to_bm(Part(v, f, "brass", 40))
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        shell = from_bm(bm, "brass", 40)
        shell.paint = lambda p, q, s=s: ("cream", 0.12) if (q.x * math.cos(math.radians(34)) * s + q.y * math.sin(math.radians(34))) < -0.2 else ("brass", 0.0)
        m.add(shell.rot("z", 34 * s, (s * 0.85, 0, 0)).set(lift=0.05), bone=b)
        for y in (-0.5, 0.5):    # claws of violet that carry it
            m.add(tube([(s * 0.85, y * 1.2, 0.3), (s * 1.2, y * 1.3, 0.75), (s * 1.1, y * 1.1, 1.25)], [0.15, 0.13, 0], 7, "violet"), bone="base")
            m.add(tube([(s * 0.78, y * 0.9, 1.0), (s * 0.55, y * 0.75, 1.25), (s * 0.3, y * 0.3, 1.4)], [0.07, 0.06, 0], 6, "violet"), bone=b)
        for y, l in ((-0.5, 0.75), (0.3, 0.95)):
            m.add(tuft((s * 1.12, y, 0.5), (s * 0.7, y * 0.6, 1), l, 0.5, "white", 60, (s, 0, -0.3), 0.05, 0.55).team(), bone=b)
    m.add(facet((0, 0, 1.35), 0.72, 0.34, low=1.0, waist=0.25), bone="stone")
    m.add(tube([(0, 0, 0.36), (0, 0, 0.55), (0, 0, 0.74)], [0.24, 0.13, 0], 8, "brass"), bone="base")
    m.add(facet((0, -0.95, 0.36), 0.26, 0.14), bone="base")
    finish(m, 3, lambda t: {"stone": dict(p=(0, 0, 0.06 * wave(t)), r=(0, 0, 14 * wave(t, 1, 0.1)), s=1 + 0.015 * wave(t, 2)), "left": (0, 1.5 * wave(t, 1, 0.2), 0), "right": (0, -1.5 * wave(t, 1, 0.2), 0)}, lambda t: sink(t, "left", "stone", "right", low=0.8), 5.0)


def recall_lotus():
    """A great lotus the colour of dusk, open round an egg of gold, on a stump that stands on four root feet."""
    m = Model("recall_lotus", "plants")
    m.bone("base", (0, 0, 0))
    m.bone("flower", (0, 0, 0.9), "base")
    m.bone("egg", (0, 0, 1.5), "flower")
    m.add(tube([(0, 0, 0.0), (0, 0, 0.35), (0, 0, 0.75), (0, 0, 1.0)], [0.95, 0.8, 0.78, 0.92], 18, "bark", ridge=(9, 0.06), smooth=38), bone="base")
    for i in range(4):
        a = math.radians(90 * i + 45)
        c, q = math.cos(a), math.sin(a)
        m.add(tube([(0.6 * c, 0.6 * q, 0.62), (1.12 * c, 1.12 * q, 0.72), (1.55 * c, 1.55 * q, 0.48), (1.72 * c, 1.72 * q, 0.1)], [0.3, 0.27, 0.23, 0.17], 9, "bark", ridge=(3, 0.1), smooth=45), bone="base")
        for d in (-0.22, 0.0, 0.22):
            m.add(tube([(1.68 * c - d * q, 1.68 * q + d * c, 0.2), (1.82 * c - d * 1.5 * q, 1.82 * q + d * 1.5 * c, 0.12), (1.95 * c - d * 1.7 * q, 1.95 * q + d * 1.7 * c, 0.0)], [0.09, 0.07, 0], 5, "bone"), bone="base")
        a += math.pi / 4
        c, q = math.cos(a), math.sin(a)
        m.add(gem_of((0, 0, 0), 0.11).set(flat_glow=lambda p: lin("#ffc850")).rot("z", math.degrees(a)).move(0.78 * c, 0.78 * q, 0.5), bone="base")
        m.add(tuft((1.0 * c, 1.0 * q, 0.42), (c, q, 0.2), 0.55, 0.42, "moss", 60), bone="base")
    m.add(team(whorl((0, 0, 0.86), (0, 0, 1), 12, 0.9, 0.56, 84, bend=26, start=15, r=0.72, thick=0.06, tip=0.55)), bone="flower")
    for n, r, l, w, o, st, z in ((12, 0.62, 1.06, 0.62, 70, 0, 0.94), (10, 0.5, 0.98, 0.58, 50, 18, 1.0), (8, 0.36, 0.86, 0.5, 30, 0, 1.04)):
        m.add([q for i in range(n) for q in petal_ring(i, n, st, (0, 0, z), r, l, w, o, -24)], bone="flower")
    m.add(whorl((0, 0, 1.1), (0, 0, 1), 12, 0.42, 0.12, 40, "sun", 20, 0, 0.24, 0.03, 0.5), bone="flower")
    m.add(lathe([(-0.4, 0), (-0.3, 0.24), (-0.1, 0.36), (0.14, 0.34), (0.36, 0.2), (0.5, 0)], 16, axis="z").move(0, 0, 1.55).glow("#fffbe0", "#f0a014", (-0.06, -0.2, 1.78), 0.42), bone="egg")
    finish(m, 3, lambda t: {"flower": dict(r=(0, 0, 3 * wave(t)), s=1 + 0.02 * wave(t, 1, 0.2)), "egg": dict(p=(0, 0, 0.06 * wave(t)), s=1 + 0.03 * wave(t, 2))}, lambda t: {**sink(t, "flower", low=0.7), "egg": dict(s=curve(t, (0, 1), (0.3, 1.3), (0.55, 0.02)))}, 5.0)


def halo_shrine():
    """A dark sun: a disc of stone in a brass rim with a halo of blades round it, brass and violet in turn, that turns slowly."""
    m = Model("halo_shrine", "plants")
    lotus(m, 8, 22.5)
    ax = Vector((0, -0.72, 0.8)).normalized()
    C = Vector((0, 0.05, 1.7))
    m.bone("halo", C, "base")
    m.bone("disc", C, "base")
    side = Vector((1, 0, 0))
    up = ax.cross(side)
    for i in range(16):
        a = math.radians(22.5 * i)
        d = side * math.cos(a) + up * math.sin(a)
        l = 0.72 if i % 2 == 0 else 0.6
        t = up * math.cos(a) - side * math.sin(a)
        base = C + d * 0.52
        ramp_ = ("brass", "violet")[i % 2]
        m.add(tuft(tuple(base), d + t * 0.22, l, 0.3, ramp_, -10, ax, 0.09, 0.5).set(lift=0.05 if i % 2 == 0 else 0.0), bone="halo")
        if i % 4 == 2:
            m.add(tube([base + d * 0.55, base + d * 0.78 + t * 0.12, base + d * 1.0 + t * 0.34], [0.07, 0.05, 0], 5, "brass"), bone="halo")
    put = lambda p: p.aim(ax, (0, 0.7, 0.7)).move(*C)
    m.add(put(lathe([(-0.14, 0.45), (-0.06, 0.62), (0.08, 0.64), (0.15, 0.55), (0.12, 0.45), (-0.1, 0.4)], 20, "brass", 30)), bone="disc")
    m.add(put(lathe([(-0.12, 0.42), (-0.12, 0)][::-1], 20, "violet", 30)), bone="disc")
    # The stone's face in bands, as in the drawing.
    e, g = (side * 0.8 - up * 0.6), (side * 0.6 + up * 0.8)
    cuts = [-0.47, -0.3, -0.16, 0.0, 0.14, 0.26, 0.36, 0.47]
    for x0, x1, col in zip(cuts, cuts[1:], ("#ffb0d0", "#e85a9c", "#22a8d8", "#7cecf4", "#22a8d8", "#7cecf4", "#ffffff")):
        for y0, y1 in ((-1, 0), (0, 1)):
            pts = []
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                w = math.sqrt(max(0, 0.47 ** 2 - x * x))
                pts.append(C + ax * 0.15 + e * x + g * w * y)
            xm = (x0 + x1) / 2
            w = math.sqrt(0.47 ** 2 - xm * xm)
            pts.insert(1 if y0 < 0 else 3, C + ax * 0.15 + e * xm + g * w * (y0 if y0 < 0 else y1))
            m.add(Part(pts, [tuple(range(5))]).glow(col), bone="disc")
    m.add(tube([(0, 0.1, 0.3), (0, 0.42, 0.75), (0, 0.35, 1.35)], [0.24, 0.17, 0.13], 8, "brass"), bone="base")
    for s in (1, -1):
        for y in (-0.6, 0.6):
            m.add(tube([(s * 0.85, y, 0.28), (s * 1.02, y * 1.15, 0.6), (s * 0.95, y * 1.1, 0.95)], [0.13, 0.1, 0], 7, "violet"), bone="base")

    def idle(t):
        q = Matrix.Rotation(2 * math.pi * t, 3, ax).to_euler("XYZ")
        return {"halo": tuple(math.degrees(x) for x in q), "disc": dict(p=tuple(ax * 0.03 * wave(t, 2)))}
    finish(m, 2, idle, lambda t: sink(t, "halo", "disc", low=1.0), 12.0)


def sundial():
    """A dial the colour of night with brass hours on it, and a tall stone in a brass sheath that stands in its middle as the hand."""
    m = Model("sundial", "plants")
    lotus(m, 10, 0)
    m.bone("dial", (0, 0, 0.6), "base")
    m.bone("stone", (0, 0.1, 1.9), "base")
    ax = Vector((0, -0.32, 1)).normalized()
    C = Vector((0, 0, 0.78))
    put = lambda p: p.aim(ax, (0, 0.7, 0.7)).move(*C)
    m.add(put(lathe([(-0.3, 0.4), (-0.16, 1.0), (-0.05, 1.2), (0.05, 1.22), (0.1, 1.14), (0.06, 1.06), (0.04, 0)], 28, "brass", 28)), bone="dial")
    m.add(put(lathe([(0.03, 1.08), (0.075, 1.05), (0.08, 0)], 28, "violet", 28)).set(lift=0.12), bone="dial")
    side = Vector((1, 0, 0))
    up = ax.cross(side)
    for i in range(12):
        a = math.radians(30 * i)
        d = side * math.cos(a) + up * math.sin(a)
        big = i % 3 == 0
        p = C + d * 0.88 + ax * 0.09
        t = up * math.cos(a) - side * math.sin(a)
        r = 0.13 if big else 0.075
        m.add(Part([p + d * r, p + t * r * 0.6, p - d * r, p - t * r * 0.6, p + ax * 0.06], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], "sun", 10).set(lift=0.15), bone="dial")
    m.add(put(lathe([(0.075, 0.66), (0.11, 0.64), (0.11, 0.58), (0.075, 0.56)], 28, "brass", 28)), bone="dial")
    ray = [C + ax * 0.1 + d for d in (side * 0.2 - up * 0.12, side * 0.82 - up * 0.44, side * 0.86 - up * 0.36, side * 0.24 + up * 0.0)]
    m.add(Part(ray, [(0, 1, 2, 3)]).glow("#dffcff"), bone="dial")
    # Sheath and stone.
    for i in range(4):
        a = math.radians(90 * i + 45)
        c, q = math.cos(a), math.sin(a)
        m.add(tuft((0.3 * c, 0.06 + 0.3 * q, 0.7), (0.1 * c, 0.1 * q, 1), 1.32, 0.5, "brass", -10, (-c, -q, 0), 0.1, 0.5), bone="stone")
    m.add(facet((0, 0.06, 1.75), 0.66, 0.34, low=1.6, waist=0.72, n=8), bone="stone")
    for s in (1, -1):
        m.add(tube([(s * 1.02, -0.55, 0.28), (s * 1.22, -0.68, 0.6), (s * 1.14, -0.66, 0.95)], [0.13, 0.1, 0], 7, "violet"), bone="base")
        m.add(tube([(s * 1.02, 0.6, 0.28), (s * 1.22, 0.75, 0.7), (s * 1.14, 0.72, 1.15)], [0.13, 0.1, 0], 7, "violet"), bone="base")
    finish(m, 3, lambda t: {"stone": dict(p=(0, 0, 0.04 * wave(t)), s=1 + 0.01 * wave(t, 2)), "dial": dict(s=1 + 0.006 * wave(t, 1, 0.3))}, lambda t: sink(t, "stone", "dial", low=0.7))


def first_light():
    """The tallest stone of all, two lesser at its foot, a crown of blades in brass and violet round it, and a dark ring that circles it."""
    m = Model("first_light", "plants")
    lotus(m, 12, 0)
    m.bone("stone", (0, 0, 1.6), "base")
    m.bone("ring", (0, 0, 1.5), "base")
    m.add(facet((0, 0, 0.95), 0.95, 0.52, low=0.8, waist=1.45, n=8), bone="stone")
    for x, y in ((-0.72, -0.42), (0.74, -0.36), (0.1, 0.8)):
        m.add(facet((x, y, 0.62), 0.32, 0.17, waist=0.3, low=1.0), bone="base")
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        c, q = math.cos(a), math.sin(a)
        h = 2.3 if q > 0 else 1.25     # low in front, so that the stone is seen
        r = "violet" if i % 2 else "brass"
        m.add(blade([(0.7 * c, 0.7 * q, 0.25), (1.18 * c, 1.18 * q, 0.55), (1.32 * c, 1.32 * q, 0.6 + h * 0.4), (1.12 * c, 1.12 * q, 0.35 + h)], [0.26, 0.32, 0.25, 0], r, (-q, c, 0)).rot("z", 0), bone="base")
    ax = Vector((0.22, -0.12, 1)).normalized()
    s = Vector((1, 0, 0))
    s = (s - ax * s.dot(ax)).normalized()
    t = ax.cross(s)
    C = Vector((0, 0, 1.62))
    ring = [C + (s * math.cos(math.radians(a)) + t * math.sin(math.radians(a))) * 0.98 for a in range(0, 361, 18)]
    m.add(tube(ring, [0.075] * len(ring), 7, "violet", up=tuple(ax), smooth=50).set(lift=0.1), bone="ring")
    for a in range(0, 360, 45):
        p = C + (s * math.cos(math.radians(a)) + t * math.sin(math.radians(a))) * 0.98
        m.add(lathe([(-0.11, 0), (0, 0.11), (0.11, 0)], 6, "sun", axis="z").move(*p), bone="ring")
    finish(m, 3, lambda u: {"stone": dict(p=(0, 0, 0.05 * wave(u)), s=1 + 0.012 * wave(u, 2)), "ring": dict(p=(0, 0, 0.06 * wave(u, 1, 0.25)), r=(5 * wave(u), 5 * wave(u, 1, 0.25), 360 * u))}, lambda u: sink(u, "stone", "ring", low=1.1), 16.0)
