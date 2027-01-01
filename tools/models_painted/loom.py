"""The Loom: two saplings bent toward each other, threads between them, and a cloth of leaf that grows and runs down over the ground
like a path. Who weaves it is a fat caterpillar on the upper bough; the walkers of the Plants come out of the cloth. It looks along -y,
as all houses do."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain, cushion

GREEN, GREEN_DARK, GREEN_PALE = "#4a7a4e", "#22432f", "#93b377"
HIGH = V(0, 0.46, 2.02)                   # the upper bough, over its middle
LOW = V(0, -0.02, 0.60)                   # the roll the cloth goes round
W = 0.74                                  # half the cloth's width
WOVEN = 0.62                              # how far up the cloth is finished
CRAWL = V(-0.20, 0.44, 2.13)              # where the caterpillar sits, looking along +x
SEGS = 6


def on_cloth(x, t):
    """On the plane of the loom: t is 0 at the roll, 1 at the bough."""
    return V(x, 0, 0) + LOW * (1 - t) + HIGH * t + V(0, -0.10, 0)


def saplings():
    out = []
    for q, n in ((1, "R"), (-1, "L")):             # each a body of its own, so that they can spring apart
        l = []
        l.append(Limb([(1.12 * q, 0.30, 0.0), (1.22 * q, 0.42, 0.70), (1.10 * q, 0.56, 1.45), (0.78 * q, 0.62, 2.08), (0.30 * q, 0.64, 2.50), (-0.12 * q, 0.64 + 0.10 * q, 2.66)], [0.235, 0.190, 0.160, 0.130, 0.095, 0.055], 0.018, 2.4, 0.08))
        for i, (a, far) in enumerate(((-70, 0.50), (-15 if q > 0 else 195, 0.30), (75, 0.62), (-120 if q > 0 else -60, 0.58))):
            a = math.radians(a)
            d = V(math.cos(a), math.sin(a), 0)
            o = V(1.12 * q, 0.30, 0)
            l.append(Limb([o + (0, 0, 0.32), o + d * 0.20 + (0, 0, 0.18), o + d * far * 0.65 + (0, 0, 0.08), o + d * far + (0, 0, 0.015)], [0.15, 0.13, 0.085, 0.016], 0.018, 3, 0.07))
        w = lambda v, n=n: (lambda k: {f"tree{n}": 1 - k, f"top{n}": k})(smooth((v[:, 2] - 0.5) / 0.7))
        out.append(grown(l, 1300, 0.035, 0.014, wood(moss=0.4, foot=0.3), cut=lambda x: 0.004 - x[:, 2]).on(w).set(name="sapling", dens=0.8, reach=0.06))
    # the bough above and the roll below, tied on with vine
    out.append(limb([HIGH + (-1.13, 0.03, 0.02), HIGH + (-0.4, 0, -0.01), HIGH + (0.4, 0, 0.015), HIGH + (1.13, 0.03, 0.0)], [0.085, 0.078, 0.080, 0.085], (9, 8), (50, 130), spike("#a5835c", "#6a4a3b", 0.04)).on("bough").set(name="bough", dens=0.9))
    out.append(limb([LOW + (-1.10, 0.04, 0.02), LOW + (-0.4, 0.02, 0), LOW + (0.4, 0.02, 0), LOW + (1.10, 0.04, 0.02)], [0.095, 0.105, 0.105, 0.095], (9, 7), (50, 120), spike("#a5835c", "#6a4a3b", 0.04)).on("roll").set(name="roll", dens=0.9))
    for q in (1, -1):
        for at, b in ((HIGH, "bough"), (LOW, "roll")):
            for k in (-1, 0, 1):
                c_ = at + V(q * (0.985 + 0.055 * k), 0.03, 0.01)
                out.append(lathe([(-0.028, 0.085), (-0.022, 0.120), (0.022, 0.120), (0.028, 0.085)], 8, 36, spike("#8a9a5c", "#4a5c3c", 0.0), 0.01).move(*c_).on(b).set(name="tie", dens=0.5))
    # blossom of the elder on both crowns, behind and over the sign
    for q, at, r in ((1, V(0.66, 1.00, 2.40), 0.39), (-1, V(-0.68, 1.00, 2.36), 0.38), (1, V(0.02, 1.02, 2.62), 0.38)):
        cream = [blade("#cfc39a", "#93a06c", "#efe8cc", rim=0.2, veins=0.2), blade("#d8ceaa", "#a3a878", "#f6f0da", rim=0.2, veins=0.2), blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.2)]
        for p in cushion(at, r, r * 0.66, n=44, rim=11, leaf_=0.17, skins=cream, seed_=int(at[0] * 10) + 9, lo=(11, 5), under="#5a6a44"):
            out.append(p.on("topR" if at[0] > 0 else "topL").set(ghost=True))
    g = lambda lit: blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.5, lit=lit)
    out += fronds([((1.16, 0.34, 0.9), (0.55, -0.6, 0.35), 0.46, 0.14, (0.2, -0.3, 1), g(1), "twigR", 0.10), ((-1.17, 0.36, 1.1), (-0.5, -0.65, 0.35), 0.44, 0.14, (-0.2, -0.3, 1), g(-1), "twigL", 0.10)], "twig")
    return out


def pattern(c, x, y):
    """Woven of leaf: a ground of moss green, leaves in cream up the middle, a border of the owner's on both sides."""
    weave = np.sin(x * 105) * np.sin(y * 105)
    row = np.floor(y / 0.040) % 2
    g = mix(tile(c, "#36543a"), tile(c, "#486b45"), row)
    k = np.zeros(c.n, np.float32)
    v = (y / 0.40) % 1 - 0.5                                                  # a sprig of two leaves with a bud of amber
    w, yy, a = np.abs(x) - 0.012, v * 0.40 + 0.07, math.radians(42)
    lf = np.hypot((w * math.cos(a) + yy * math.sin(a) - 0.115) / 0.115, (yy * math.cos(a) - w * math.sin(a)) / 0.045)
    lf = np.minimum(lf, 9 - 8.5 * ((np.abs(x) < 0.013) & (np.abs(yy + 0.02) < 0.13)))
    bud = np.hypot(x, yy - 0.155) / 0.038
    g = mix(g, tile(c, "#dccf9f"), step(1.0, 0.92, lf))
    g = mix(g, tile(c, "#e08a2c"), step(1.0, 0.85, bud))
    b = np.abs(np.abs(x) - 0.47)
    band = step(0.110, 0.102, b)
    grey = np.repeat((0.44 + 0.12 * row)[:, None], 3, 1).astype(np.float32)
    g = mix(g, grey, band)
    k = np.maximum(k, band)
    thin = step(0.016, 0.010, np.abs(np.abs(np.abs(x) - 0.47) - 0.125))
    g = mix(g, tile(c, "#dccf9f"), thin)
    k = k * (1 - thin)
    g = mix(g, tile(c, "#7d9a5c"), step(W - 0.05, W - 0.04, np.abs(x)))
    d = plain(c, g * (0.95 + 0.07 * weave)[:, None], 0.85, edge="#d8d0a8", edgy=0.3, team=k.astype(np.float32))
    d["h"] = 0.005 * weave
    return d


def cloth_():
    out = []
    # from the roll up to where it is finished: the fell is uneven, for it is being woven
    def up(u, v):
        t = WOVEN * (1 - v) + 0.0
        x = (u * 2 - 1) * W
        fell = (0.025 * np.sin(u * 21) + 0.018 * np.sin(u * 47)) * (1 - v) ** 6
        P = V(0, 0, 0) + x[..., None] * V(1, 0, 0) + (LOW * 1.0)[None, None] * (1 - t - fell)[..., None] + HIGH[None, None] * (t + fell)[..., None]
        return P + V(0, -0.105, 0)[None, None] + V(0, 0.02, 0)[None, None] * np.sin(u * 9)[..., None]
    slope = float(np.linalg.norm(HIGH - LOW))

    def skin(c):
        t = ((c.P - LOW) @ (HIGH - LOW)) / slope
        return pattern(c, c.P[:, 0], t)
    w = lambda v: (lambda b: {"cloth": 1 - b, "bulge": b})(np.exp(-((v[:, 0] / 0.42) ** 2 + ((v[:, 2] - 1.08) / 0.34) ** 2)))
    out.append(sheet(up, (11, 9), (110, 110), 0.030, skin).on(w).set(name="cloth", dens=1.15, soft=75))

    # down from the roll and out over the ground
    path = np.array([LOW + (0, -0.105, 0.04), LOW + (0, -0.17, -0.16), LOW + (0, -0.28, -0.42), (0, -0.52, 0.075), (0, -0.92, 0.050), (0, -1.40, 0.045)])

    def down(u, v):
        p = spline(path, v)
        x = (u * 2 - 1) * W * (1 + 0.10 * v)
        z = 0.014 * np.sin(v * 26 + u * 2) * (v > 0.45) + 0.02 * np.abs(u * 2 - 1) ** 3
        return p + np.stack([x, 0 * x, z], -1)
    s_ = np.linspace(0, 1, 80)
    pts = spline(path, s_)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])

    def skin2(c):
        return pattern(c, c.P[:, 0] / (1 + 0.06), -c.q[:, 1])
    out.append(sheet(down, (9, 12), (100, 130), 0.030, skin2).on(lambda v: (lambda k: {"cloth": 1 - k, "train": k})(smooth((0.30 - v[:, 2]) / 0.25))).set(name="train", dens=1.0, soft=75))
    for i in range(9):                                                          # its fringe
        x = (i - 4) * 0.185
        out.append(limb([(x, -1.36, 0.05), (x * 1.02, -1.42, 0.05), (x * 1.04 + 0.01 * (-1) ** i, -1.475, 0.022)], [0.026, 0.030, 0.012], (4, 3), (14, 16), spike("#dccf9f", "#93b377", 0.2)).on("train").set(name="fringe", dens=0.5))
    # the threads that wait above it; every second one is lifted
    for i in range(13):
        x = (i - 6) * W / 6.3
        a, b = on_cloth(x, WOVEN - 0.03), HIGH + V(x, -0.07, 0.02)
        lift = V(0, -0.05 if i % 2 else 0.02, 0)
        out.append(limb([a, (a + b) / 2 + lift, b], [0.014] * 3, (4, 3), (12, 30), lambda c: plain(c, tile(c, "#e6dcb4"), 0.7, edge="#fff6d8", edgy=0.4)).on("threadA" if i % 2 else "threadB").set(name="thread", dens=0.5, ghost=True))
    # the shuttle: a seed with two points, amber in its eye
    at = on_cloth(-0.60, WOVEN + 0.06) + V(0, -0.05, 0)
    out.append(lathe([(-0.20, 0.0), (-0.12, 0.045), (0.0, 0.068), (0.12, 0.045), (0.20, 0.0)], 9, 44, lambda c: (lambda k, d: d)(0, _shuttle(c, at))).move(*at).on("shuttle").set(name="shuttle", ghost=True, dens=1.1))
    return out


def _shuttle(c, at):
    d = spike("#a5683c", "#5a3524", 0.1)(c)
    e = step(0.085, 0.070, np.hypot(c.P[:, 0] - at[0], 1.9 * (c.P[:, 2] - at[2]))) * (c.N[:, 1] < 0.2)
    d["col"] = mix(d["col"], tile(c, AMBER_CORE), e)
    d["emit"] = e * 0.9
    return d


def caterpillar():
    """Cream, with a stripe of green and feet like buttons."""
    out = []
    for i in range(SEGS):
        at = CRAWL + V(0.150 * (i - (SEGS - 1) / 2), 0, 0.045)
        head = i == SEGS - 1
        r = 0.118 if head else (0.098, 0.118, 0.126, 0.126, 0.120)[i]

        def skin(c, at=at, head=head):
            p = c.P - at
            a = mix(tile(c, "#c9ba86"), tile(c, "#f0e6c2"), step(-0.1, 0.4, c.N[:, 2]))
            if head:
                a = mix(tile(c, "#a8683a"), tile(c, "#c98a4e"), step(-0.1, 0.4, c.N[:, 2]))
                e = np.hypot(np.abs(p[:, 1]) - 0.055, p[:, 2] - 0.030) + 9 * (p[:, 0] < 0.05)
                a = mix(a, tile(c, "#1c120c"), step(0.034, 0.028, e))
                a = mix(a, tile(c, "#fff6de"), step(0.012, 0.008, np.hypot(np.abs(p[:, 1]) - 0.048, p[:, 2] - 0.042) + 9 * (p[:, 0] < 0.05)))
                a = mix(a, tile(c, "#4a2a1a"), step(0.010, 0.006, np.abs(p[:, 2] + 0.030 - 2.2 * p[:, 1] ** 2)) * (p[:, 0] > 0.07) * (np.abs(p[:, 1]) < 0.05))
            else:
                a = mix(a, tile(c, "#6f9152"), step(0.030, 0.022, np.abs(np.arctan2(np.abs(p[:, 1]), p[:, 2]) - 0.95) * 0.11))
                a = mix(a, tile(c, "#ee9a35"), step(0.030, 0.024, np.hypot(p[:, 0], (np.arctan2(np.abs(p[:, 1]), p[:, 2]) - 1.55) * 0.11)))
            return plain(c, a, 0.5, edge="#fff6de", edgy=0.4)
        out.append(ball(r, 10, 44, skin).scale(0.92, 1, 1).move(*at).on(f"seg{i}").set(name="caterpillar", dens=1.5 if head else 1.2, ghost=True))
        if head:
            for q in (1, -1):
                out.append(limb([at + (0.02, 0.045 * q, 0.09), at + (0.06, 0.075 * q, 0.17), at + (0.10, 0.09 * q, 0.20)], [0.014, 0.011, 0.020], (4, 4), (12, 20), spike("#6a3a20", "#4a2a1a", 0.1)).on(f"seg{i}").set(name="feeler", dens=0.6, ghost=True))
    # what it becomes, seen only at the end
    for q, s in ((1, "L"), (-1, "R")):
        for k, (dx, l, w_) in enumerate(((0.10, 0.40, 0.17), (-0.10, 0.30, 0.15))):
            b = CRAWL + V(0, 0, 0.05)
            p = [b + (0, 0.02 * q, 0), b + (dx, l * 0.45 * q, 0.05), b + (dx * 1.8, l * q, 0.03)]
            out.append(leaf(p, w_, (0, 0, 1), cup=0.2, keel=0.0, profile="petal", thick=0.02, lo=(4, 4), puff=0, veins=4, skin=blade("#d8ceaa", "#c98a4e", "#f6f0da", rim=0.6, lit=q)).on(f"moth.{s}").set(name="moth's wing", ghost=True, dens=0.6))
    return out


def loom(textures=True):
    m = Model("loom", "plants")
    m.zoom = 0.95
    m.bone("treeL", (-1.14, 0.30, 0.05))
    m.bone("treeR", (1.14, 0.30, 0.05))
    m.bone("topL", (-1.16, 0.50, 0.95), "treeL")
    m.bone("topR", (1.16, 0.50, 0.95), "treeR")
    m.bone("twigL", (-1.17, 0.36, 1.10), "topL")
    m.bone("twigR", (1.16, 0.34, 0.90), "topR")
    m.bone("leaf", (0.0, 0.7, 2.5), "topL")
    m.bone("bough", HIGH)
    m.bone("roll", LOW)
    m.bone("cloth", LOW + (0, -0.10, 0))
    m.bone("bulge", (0, 0.12, 1.10), "cloth")
    m.bone("glow", (0, 0.30, 1.10))
    m.bone("train", (0, -0.45, 0.08))
    for n in ("threadA", "threadB"):
        m.bone(n, HIGH, "bough")
    m.bone("shuttle", on_cloth(-0.60, WOVEN + 0.06) + V(0, -0.05, 0))
    m.bone("crawler", CRAWL - (0, 0, 0.06), "bough")
    for i in range(SEGS):
        m.bone(f"seg{i}", CRAWL + V(0.150 * (i - (SEGS - 1) / 2), 0, 0.045), "crawler")
    m.bone("moth", CRAWL + (0, 0, 0.05), "root")
    for s, q in (("L", 1), ("R", -1)):
        m.bones[f"moth.{s}"] = (tuple(CRAWL + V(0, 0.02 * q, 0.05)), "moth")
    m.add(saplings(), cloth_(), caterpillar())
    import loom_motion
    loom_motion.clips(m)
    m.build(textures)
    return m
