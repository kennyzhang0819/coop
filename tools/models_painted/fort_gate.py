"""The gate: an arch over a way six cells wide, teeth and a walk on it, two leaves of oak and iron that open inwards, and the great banner over
them. old_gate.py is the inner ring's, four wide. It lies along x, outside is -y; towers stand at both ends."""
from fort_kit import *


def gate(m, s, way):
    out = []
    k = way / 2                                # half the way
    end = k + 1.0
    spring, crown = (2.5, 3.75) if way > 5 else (2.1, 3.1)
    top = crown + 0.45
    skin = masonry(s, faces="y")
    for q, n in ((-1, "L"), (1, "R")):
        m.bone(f"low{n}", (q * (k + 0.5), 0, 0))
        m.bone(f"jamb{n}", (q * (k + 0.5), 0, 1.2))
        pts = lambda z0, z1, x=q: [(x * k, z0), (x * end, z0), (x * end, z1), (x * k, z1)]
        out.append(chunk(pts(0, 1.22), -1.0, 1.0, masonry(s, faces="xy")).on(f"low{n}").set(name="foot", dens=0.8))
        out.append(chunk(pts(1.18, spring), -0.94, 0.94, masonry(s, faces="xy")).on(f"jamb{n}").set(name="jamb", dens=0.8))
    # the arch in three: two haunches and the middle
    bow = lambda x: spring + (crown - spring) * math.sqrt(max(0.0, 1 - (x / k) ** 2))
    c0 = k * 0.36
    parts = {"archL": [(-k, spring)] + [(x, bow(x)) for x in np.linspace(-k * 0.94, -c0, 4)] + [(-c0 * 1.12, top), (-end, top), (-end, spring)],
             "key": [(x, bow(x)) for x in np.linspace(-c0, c0, 5)] + [(c0 * 1.12, top), (-c0 * 1.12, top)],
             "archR": [(k, spring)] + [(x, bow(x)) for x in np.linspace(k * 0.94, c0, 4)] + [(c0 * 1.12, top), (end, top), (end, spring)]}

    def vault(c):
        d = skin(c)
        # the ring of wedge stones round the way
        r = np.where(c.P[:, 2] > spring, np.hypot(c.P[:, 0], (c.P[:, 2] - spring) * k / (crown - spring)) - k, np.abs(c.P[:, 0]) - k)
        a = np.arctan2((c.P[:, 2] - spring) * k / (crown - spring), c.P[:, 0])
        on = (r < 0.42) & (np.abs(c.N[:, 1]) > 0.6)
        one = np.abs(np.sin(np.floor(a / math.pi * 15) * 7.7))
        v = plain(c, mix(np.tile(rgb(s["col"]), (c.n, 1)), np.tile(rgb(s["trim"]), (c.n, 1)), one), 0.9, edge="#e6dccb", edgy=0.7)
        v["col"] = mix(v["col"], np.tile(rgb("#4a4440"), (c.n, 1)), np.maximum(step(0.44, 0.48, np.abs((a / math.pi * 15) % 1 - 0.5)), step(0.03, 0.01, 0.42 - r)))
        return lay(d, v, on.astype(np.float32))
    for b, o in parts.items():
        mid = {"archL": -k, "key": 0, "archR": k}[b]
        m.bone(b, (mid, 0, (spring + top) / 2 + 0.2))
        out.append(chunk(o, -0.94, 0.94, vault).on(b).set(name="arch", dens=0.9))
    # teeth and walk
    n = 5 if way > 5 else 4
    cuts = np.linspace(-end, end, n + 1)
    for i in range(n):
        x0, x1 = cuts[i], cuts[i + 1]
        mid, w = (x0 + x1) / 2, (x1 - x0) * 0.56
        up = "archL" if mid < -c0 else ("archR" if mid > c0 else "key")
        b = f"tooth{i}"
        m.bone(b, (mid, -0.8, top + 0.2), up)
        h = top + 0.80
        out.append(chunk([(x0, top - 0.14), (x1, top - 0.14), (x1, top + 0.30), (mid + w / 2, top + 0.30), (mid + w / 2, h), (mid - w / 2, h), (mid - w / 2, top + 0.30), (x0, top + 0.30)], -1.0, -0.56, masonry(s, faces="xy")).on(b).set(name="tooth", dens=0.8))
    for b, x0, x1 in (("archL", -end, -c0), ("key", -c0, c0), ("archR", c0, end)):
        out.append(plank(x0, x1, -0.58, 0.96, top + 0.07, WOOD_PALE if s is NEW else "#6a6152", 0.08).on(b))
    # the leaves
    for q, n_ in ((-1, "L"), (1, "R")):
        b = f"leaf{n_}"
        m.bone(b, (q * (k - 0.04), 0.25, 0.0))

        def oak(c, q=q):
            x, z = np.abs(c.P[:, 0]), c.P[:, 2]
            d = boards(WOOD, 0.30)(c)
            band = np.minimum.reduce([np.abs(z - h_) for h_ in (0.45, 1.45, 2.45)]) < 0.11
            rim = (x < 0.10) | (x > k - 0.16)
            d = lay(d, steel(IRON_MID)(c), (band | rim).astype(np.float32))
            stud = np.hypot(((x / 0.36) % 1 - 0.5) * 0.36, np.minimum.reduce([np.abs(z - h_) for h_ in (0.45, 1.45, 2.45)])) < 0.045
            d = lay(d, gold()(c), (stud & band).astype(np.float32))
            e = np.hypot(c.P[:, 0], (z - 1.9))
            front = np.abs(c.N[:, 1]) > 0.6
            d = lay(d, gold()(c), ((np.abs(e - 0.80) < 0.07) & front).astype(np.float32))
            return d
        xs = np.linspace(0.02, k - 0.05, 5)
        o = [(0.02, 0.04), (k - 0.05, 0.04)] + [(x, max(spring * 0.9, bow(x) - 0.06)) for x in xs[::-1]]
        out.append(chunk([(q * x, z) for x, z in o], 0.16, 0.36, oak, 0.02).on(b).set(name="leaf", dens=1.0))
    m.bone("flag", (0, -1.0, top + 0.15), "key")
    out.append(timber((-0.85, -1.06, top + 0.14), (0.85, -1.06, top + 0.14), 0.045).on("flag"))
    out.append(colours((0, -1.08, top + 0.13), 1.35 if way > 5 else 1.0, 1.75 if way > 5 else 1.4).on("flag"))
    m.bone("flag2", (0, 1.0, top + 0.10), "key")      # and one the defenders see
    out.append(timber((-0.85, 1.03, top + 0.06), (0.85, 1.03, top + 0.06), 0.045).on("flag2"))
    out.append(colours((0, 1.06, top + 0.05), 1.25 if way > 5 else 0.95, 1.45 if way > 5 else 1.15, (0, 1, 0)).on("flag2"))
    for q in (-1, 1):                          # a lantern at either side
        x = q * (k + 0.5)
        out.append(lathe([(0.0, 0.0), (0.02, 0.10), (0.10, 0.14), (0.42, 0.17), (0.46, 0.22), (0.62, 0.05), (0.70, 0.0)], 6, 30, lambda c: lay(steel(IRON_MID)(c), light(*EMBER, by=lambda c: 0.8 + 0 * c.q[:, 0])(c), ((c.q[:, 0] > 0.11) & (c.q[:, 0] < 0.42)).astype(np.float32)), 0.006, "z").move(x, -1.08, 1.75).on("jambL" if q < 0 else "jambR").set(name="lantern", dens=0.8))
    return out, top


def clips(m, way, top):
    k = way / 2
    d = -(top + 0.1)
    n = 5 if way > 5 else 4
    loose = {"tooth1": [(1, 0.10, 0.65, (0.1, -0.85, d), (100, 10, 15))], f"tooth{n - 2}": [(1, 0.30, 0.65, (-0.1, -0.70, d), (80, -8, -20))],
             "flag": [(2, 0.10, 0.9, (-0.5, -0.5, d + 0.35), (68, 14, 20))],
             "key": [(2, 0.30, 0.75, (0.15, -0.55, -(top - 0.25)), (28, 16, 12))],
             "leafR": [(2, 0.55, 0.70, (-0.2, 0.35, 0.05), (-86, 0, 6))],
             "leafL": [(3, 0.10, 0.70, (0.2, 0.30, 0.02), (-87, 0, -8))],
             "archL": [(3, 0.15, 0.85, (-0.1, -0.30, -(top - 0.5)), (16, -18, 8))], "archR": [(3, 0.30, 0.85, (0.1, 0.30, -(top - 0.5)), (-14, 18, -6))],
             "jambL": [(3, 0.50, 0.7, (-0.1, 0.1, -2.1), (-8, -12, 6))], "jambR": [(3, 0.60, 0.7, (0.1, -0.1, -2.1), (8, 12, -6))],
             "lowL": [(3, 0.85, 0.5, (0, 0, -1.05), (4, -3, 0))], "lowR": [(3, 0.90, 0.5, (0, 0, -1.05), (-4, 3, 0))]}
    leans = {"key": {1: (0, -0.03, -0.10, 2, 2.5, 0), 2: (0, -0.03, -0.10, 2, 2.5, 0)}, "leafR": {1: (0, 0, 0, 0, 0, -9), 2: (0, 0, 0, 0, 0, -9)},
             "archL": {2: (-0.05, 0, -0.05, 0, -3, 0), 3: (-0.05, 0, -0.05, 0, -3, 0)}, "archR": {2: (0.05, 0, -0.04, 0, 3, 0), 3: (0.05, 0, -0.04, 0, 3, 0)}}

    def idle(p, t):
        p.turn("flag", x=-1.5 + 1.5 * wave(t, 2), z=0.6 * wave(t, 1))
        p.turn("flag2", x=1.5 - 1.5 * wave(t, 2, 0.3), z=0.6 * wave(t, 1, 0.2))
    m.info["fronts"] = True
    m.info["fires"] = [[0.0, 0.2, 0.6], [-k, 0.0, top]]
    fall = Fall(m, loose, leans, (1.3, 1.9, 2.3), idle)

    def opens(stage):
        def f(p, t):
            if stage:
                fall.at(p, stage, 9.0)
            a = ease(t, (0, 0), (0.15, 0.04), (0.85, 1.02), (1, 1))
            p.turn("leafL", z=98 * a)
            if stage < 2:
                p.turn("leafR", z=-98 * a)
        return f
    for i in range(3):
        m.clip("open" + ("" if i == 0 else str(i)), 1.2, opens(i), False)


def make(name, s, way, textures):
    m = Model(name, "humans", size=1024)
    parts, top = gate(m, s, way)
    m.add(parts)
    clips(m, way, top)
    m.build(textures)
    return m


def fort_gate(textures=True):
    return make("fort_gate", NEW, 6.0, textures)
