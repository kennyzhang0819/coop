"""The Recall Lotus: its flower is long over, and what it has kept of it is the pod. On it lie seven seeds, large and round, and every seed is
something it has seen; when it thinks of one, that one lights up and lifts. On its leaf sits a frog who keeps the order and has not yet forgotten one. Here
the Sporecallers learn the storm. The owner's are the last petals, which hang from under the pod."""
from model import Model
from plants_houses_wild import *
import recall_lotus_motion

NECK = V(0, 0.42, 1.28)                                 # where the pod sits on its stalk
N = norm(V(0, -0.66, 0.75))                              # where the pod looks
X = V(1, 0, 0)
U = np.cross(N, X) * -1 if np.cross(N, X)[2] < 0 else np.cross(N, X)
DEEP, WIDE = 0.86, 1.04
FACE = NECK + N * DEEP
PAD = V(-0.58, -0.86, 0.50)                              # the frog's leaf
FROG, BIG = PAD + V(0, -0.02, 0.05), 1.15
OCHRE, OCHRE_DARK, OCHRE_PALE = "#6b6446", "#39362a", "#a29a72"
CREAM = "#c2b48c"
SEEDS = [(0.0, 0.0)] + [(0.635, TAU * k / 6 + 0.26) for k in range(6)]          # few, large, in low pale cups: many small holes side by side are a picture that people cannot bear
SEED, CUP = 0.205, 0.255                                 # the bead, and how far its cup reaches


def on(r, a, d=0.0):
    return FACE + (X * np.cos(a) + U * np.sin(a)) * r + N * d


def spot(i):
    r, a = SEEDS[i]
    return on(r, a, 0.05 * (1 - r ** 2))


def pod():
    from blight_sculpt import Clay, mould
    c = Clay()

    def fn(P):
        w = P - NECK
        h = w @ N
        x, y = w @ X, w @ U
        q, a = np.hypot(x, y), np.arctan2(y, x)
        r = np.interp(h, [-0.05, 0.10, 0.30, 0.55, 0.76, 0.86, 0.95], [0.20, 0.30, 0.56, 0.86, 1.00, 1.02, 0.96])
        r = r * (1 + (0.030 * np.cos(10 * a + 0.4)) * np.clip(h / 0.5, 0, 1))
        top = DEEP + 0.07 * (1 - q ** 2) + 0.045 * np.exp(-((q - 0.99) / 0.05) ** 2)
        d = np.min([np.hypot(x - sr * math.cos(sa), y - sr * math.sin(sa)) for sr, sa in SEEDS], axis=0)
        top = top + 0.040 * np.exp(-((d - CUP) / 0.055) ** 2) - 0.055 * np.exp(-(d / 0.17) ** 4)
        return np.maximum(np.maximum((q - r) * 0.8, h - top), -h - 0.05)
    m = WIDE + 0.15
    mid = NECK + N * 0.45
    c.field(fn, tuple(mid - m), tuple(mid + m), "pod")
    c.dent = lambda P: -0.02 * np.abs(np.sin(np.arctan2((P - NECK) @ U, (P - NECK) @ X) * 15 + 2 * noise(P, 0.4, 2, 3))) * ((P - NECK) @ N < DEEP - 0.08)

    def skin(c_):
        w = c_.P - NECK
        x, y, h = w @ X, w @ U, w @ N
        q, a = np.hypot(x, y), np.arctan2(y, x)
        n = hand(c_.P, 0.35, 5)
        rib = np.abs(np.sin(a * 15 + 2 * noise(c_.P, 0.4, 2, 3)))
        side = mix(tile(c_, "#4d4a30"), tile(c_, OCHRE), step(0.25, 0.45, rib + 0.15 * n))
        side = mix(side, tile(c_, OCHRE_PALE), step(0.5, 0.95, h / DEEP + 0.15 * n) * 0.45)
        face = mix(tile(c_, "#665d42"), tile(c_, "#8b8160"), step(-0.25, 0.25, n + 0.6 * (1 - q) - 0.1))
        near = np.min([np.linalg.norm(c_.P - spot(i), axis=1) for i in range(len(SEEDS))], axis=0)
        face = mix(face, tile(c_, CREAM), step(CUP + 0.060, CUP + 0.020, near) * 0.9)
        up = step(0.3, 0.5, c_.N @ N.astype(np.float32)) * step(DEEP - 0.07, DEEP - 0.04, h)
        col = mix(side, face, up)
        col = mix(col, tile(c_, CREAM), step(0.94, 0.97, q) * up)
        return plain(c_, col, 0.85, edge="#efe0b0", edgy=0.4)
    return mould(c, 2000, 0.017, skin, reach=0.06).on("pod").set(name="pod", dens=1.15)


def seeds():
    out = []
    for i in range(len(SEEDS)):
        o = spot(i)
        col = (AMBER, "#ffb347", "#f0a050")[i % 3]

        def skin(c, o=o, col=col):
            k = (c.P - o) @ N.astype(np.float32) / SEED
            a = mix(tile(c, "#7d4322"), tile(c, "#b5743c"), step(0.35, 0.65, k + 0.12 * hand(c.P, 0.10, i)))      # the side it sleeps on top
            low = step(0.08, -0.04, k)                                                                              # and the one that shines: a clip rolls it over
            a = mix(a, mix(tile(c, col), tile(c, AMBER_CORE), step(-0.10, -0.45, k)), low)
            d = plain(c, a, 0.35, edgy=0.0)
            d["emit"] = 0.06 + 0.84 * low
            return d
        out.append(ball(SEED, 11, 44, skin).move(*(o + N * 0.11)).on(f"seed{i}").set(name="seed", dens=0.9, alone=True))
    return out


def stalk():
    green = lambda c: plain(c, mix(mix(tile(c, "#35513c"), tile(c, "#6f8f56"), step(-0.3, 0.3, np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 4 + 2 * hand(c.P, 0.4, 2)))), tile(c, OCHRE), step(0.95, 1.25, c.P[:, 2] + 0.06 * hand(c.P, 0.15, 3))), 0.7, edge="#a9bd7a", edgy=0.4)
    out = [limb([V(0, 0.18, 0.10), V(0.05, 0.34, 0.50), V(0.02, 0.44, 0.92), NECK + N * 0.05], [0.32, 0.23, 0.21, 0.25], (11, 8), (44, 70), green).on("stem").set(name="stalk", dens=0.9)]
    # the last petals, under the pod
    for i, (a, l) in enumerate(((-158, 0.86), (-112, 0.96), (-66, 0.94), (-22, 0.84), (28, 0.70), (152, 0.70))):
        k = math.radians(a)
        d = X * math.cos(k) + U * math.sin(k)
        o = NECK + N * 0.16 + d * 0.30
        p = [o, o + d * 0.42 + N * 0.02, o + d * 0.80 - N * 0.05 - V(0, 0, 0.10), o + d * 1.02 - V(0, 0, 0.30 + 0.2 * l)]
        up = [norm(N - d * 0.3), N, norm(N + d * 0.4), norm(d + N * 0.5)]
        out.append(leaf(p, 0.295, up, cup=-0.35, keel=-0.06, profile="petal", thick=0.026, lo=(6, 8), hi=(70, 100), puff=0.0, veins=7, skin=blade(team=1.0, rim=0.6, lit=1 if i % 2 else -1)).on(f"petal{i}").set(name="petal", dens=0.9, through=0.3))
    return out


def pads():
    """Round leaves that carry: the frog's, and two lower ones."""
    out = []
    for i, (o, r, tilt, col) in enumerate(((PAD, 0.50, (-0.05, -0.22, 1), ("#4f7a4c", "#2b4f38", "#9ab878")), (V(0.84, -0.80, 0.30), 0.44, (0.15, -0.2, 1), ("#466f49", "#284a36", "#8cab6e")), (V(1.02, 0.42, 0.52), 0.40, (0.2, -0.1, 1), ("#54794b", "#2c4f38", "#9ab878")))):
        n = norm(V(*tilt))
        e = norm(np.cross(V(0, 1, 0), n))
        g = np.cross(n, e)

        def disc(u, v, o=o, r=r, e=e, g=g, n=n, i=i):
            a = TAU * (0.02 + 0.96 * u) + (-1.9, 0.9, 0.4)[i]
            q = r * v * (1 + 0.03 * np.sin(5 * a))
            z = 0.10 * v ** 3 * r + 0.03 * r * np.sin(6 * a) * v ** 2
            return o + e * (np.cos(a) * q)[..., None] + g * (np.sin(a) * q)[..., None] + n * z[..., None]

        def skin(c, o=o, r=r, e=e, g=g, n=n, col=col):
            w = c.P - o
            x, y = w @ e, w @ g
            q, a = np.hypot(x, y) / r, np.arctan2(y, x)
            h = hand(c.P, 0.25, 7)
            b = mix(tile(c, col[1]), tile(c, col[0]), step(0.15, 0.55, q + 0.2 * h))
            vein = np.abs(((a / TAU * 13) % 1) - 0.5) * 2
            b = mix(b, tile(c, col[2]), step(0.93, 0.975, vein) * step(0.08, 0.2, q) * 0.7)
            b = mix(b, tile(c, col[2]), step(0.90, 0.94, q))
            under = c.N @ n.astype(np.float32) < -0.1
            b = np.where(under[:, None], b * 0.6, b)
            return plain(c, b, 0.6, edge=col[2], edgy=0.4)
        out.append(sheet(disc, (18, 5), (120, 50), 0.030, skin).on(f"pad{i}").set(name="pad", dens=0.9, through=0.2))
        foot = V(o[0] * 0.45, o[1] * 0.35 + 0.05, 0.10)
        out.append(limb([foot, foot * 0.4 + o * 0.6 - V(0, 0, 0.22), o - n * 0.02], [0.06, 0.05, 0.045], (6, 6), (20, 40), spike("#6f8a55", "#35513c", 0.2)).on(f"pad{i}").set(name="pad stalk", dens=0.6))
    return out


def frog():
    """Built looking along -y; it sits on its pad and looks up at the seeds now and then."""
    SKIN, BACK, BELLY = "#8a9a4a", "#55662f", "#e2d6a6"

    def coat(c):
        p = (c.P - FROG) / BIG
        h = hand(c.P, 0.10, 4)
        a = mix(tile(c, BACK), tile(c, SKIN), step(0.20, 0.05, np.abs(np.abs(p[:, 0]) - 0.085 + 0.02 * h) * 4))
        a = mix(a, tile(c, BELLY), step(0.05, -0.05, c.N[:, 2] + 0.35 * (p[:, 1] + 0.1) + 0.1 * h) * step(0.02, -0.06, p[:, 1]))
        mouth = np.abs(p[:, 2] - 0.262 - 0.25 * p[:, 0] ** 2) < 0.007
        a = mix(a, tile(c, "#2c3018"), (mouth & (p[:, 1] < -0.10)) * 0.9)
        return plain(c, a, 0.45, edge="#c9d38a", edgy=0.45)
    F = lambda *v: FROG + V(*v) * BIG
    R = lambda *r: [x * BIG for x in r]
    out = [limb([F(0, 0.20, 0.07), F(0, 0.10, 0.13), F(0, -0.04, 0.20), F(0, -0.10, 0.25)], R(0.09, 0.17, 0.165, 0.13), (10, 8), (44, 56), coat).on("frog").set(name="frog", dens=1.3, ghost=True),
           ball(0.17 * BIG, 11, 48, coat).scale(1.14, 0.95, 0.70).move(*F(0, -0.14, 0.285)).on("froghead").set(name="frog head", dens=1.5, ghost=True)]
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        e = F(0.105 * s, -0.15, 0.385)

        def eye(c, e=e):
            d = (c.P - e) / BIG
            front = -d[:, 1] * 0.8 + d[:, 2] * 0.35 + 0.15 * d[:, 0] * s
            a = mix(tile(c, SKIN), tile(c, "#ffc64a"), step(0.030, 0.036, front))
            a = mix(a, tile(c, "#15110c"), (np.hypot(d[:, 0] * 0.6, d[:, 2] - 0.016) < 0.020) & (front > 0.03))
            return plain(c, a, 0.3, edgy=0.2)
        out.append(ball(0.062 * BIG, 8, 32, eye).move(*e).on("froghead").set(name="frog eye", ghost=True, dens=1.8))
        out.append(limb([F(0.12 * s, 0.12, 0.10), F(0.25 * s, 0.02, 0.15), F(0.24 * s, 0.17, 0.05), F(0.27 * s, -0.04, 0.025)], R(0.085, 0.080, 0.050, 0.035), (7, 8), (26, 50), coat).on("frog").set(name="frog leg", ghost=True, dens=1.0))
        out.append(limb([F(0.11 * s, -0.09, 0.19), F(0.155 * s, -0.14, 0.09), F(0.14 * s, -0.19, 0.015)], R(0.050, 0.036, 0.040), (6, 5), (22, 34), coat).on("frog").set(name="frog arm", ghost=True, dens=1.0))
    # the throat swells
    out.append(ball(0.10 * BIG, 8, 30, lambda c: plain(c, tile(c, BELLY), 0.5, edge="#fff6cc", edgy=0.3)).scale(1.15, 0.8, 0.72).move(*F(0, -0.205, 0.215)).on("throat").set(name="throat", ghost=True))
    return out


def recall_lotus(textures=True):
    m = Model("recall_lotus", "plants")
    b = m.bone
    b("ground", (0, 0, 0))
    b("stem", (0, 0.18, 0.12), "ground")
    b("pod", NECK, "stem")
    for i in range(len(SEEDS)):
        b(f"seed{i}", spot(i) + N * 0.11, "pod")
    for i, a in enumerate((-158, -112, -66, -22, 28, 152)):
        k = math.radians(a)
        b(f"petal{i}", NECK + N * 0.16 + (X * math.cos(k) + U * math.sin(k)) * 0.30, "pod")
    for i, o in enumerate((PAD, V(0.84, -0.80, 0.30), V(1.02, 0.42, 0.52))):
        b(f"pad{i}", (o[0] * 0.45, o[1] * 0.35 + 0.05, 0.10), "ground")
    b("frog", FROG, "pad0")
    b("froghead", FROG + V(0, -0.02, 0.24) * BIG, "frog")
    b("throat", FROG + V(0, -0.16, 0.24) * BIG, "froghead")
    m.add(rootwork([(a, 0.16, r, w, 0.34, e) for a, r, w, e in ((-84, 1.34, 0.15, 0.14), (-36, 1.46, 0.16, 0.16), (12, 1.44, 0.15, 0.16), (60, 1.42, 0.15, 0.14), (112, 1.42, 0.15, 0.14), (164, 1.46, 0.16, 0.16), (214, 1.46, 0.15, 0.16))], ([(0, 0.16, 0.0), (0, 0.18, 0.44)], [0.50, 0.34]), tris=1500), stalk(), pod(), seeds(), pads(), frog())
    recall_lotus_motion.clips(m)
    m.build(textures)
    return m
