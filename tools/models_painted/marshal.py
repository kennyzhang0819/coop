"""The Marshal, Keeper of the Last Road (commander of the Humans): past sixty, his nose broken twice, has seen every kind of night and
still makes the tea. A hat as wide as his shoulders, a breastplate that runs on clockwork under a long brick coat, a cane that is a
telescope, the folded banner on his shoulder, a tin mug in the hand without a glove. What he is proud of: the moustache. What is mended:
the third medal is a button."""
from people_kit import *
from humans_kit import EMBER, IRON, IRON_MID, IRON_PALE
from model import Model
from paint import cloth, lay, leather, light, steel
from shapes import box, lathe, strap
import marshal_moves
import paint

COAT = "#77493a"


def gold(col="#86683f"):
    """Old bronze: his own gold would be taken for the owner's."""
    def s(t):
        a = mix(tile(col, t.n) * 0.62, tile(col, t.n), step(-0.35, 0.05, t.N[:, 2] + 0.5 * t.N[:, 0] - 0.2))
        a = mix(a, tile("#c9ab78", t.n), step(0.55, 0.75, t.N[:, 2] + 0.35 * t.N[:, 0]))
        return paint.plain(t, a, 0.4, 0.5, 0.0, edgy=0.8)
    return s


def iron(col="#8b8783"):
    def s(t):
        n = paint.noise(t.P, 0.22, 2, 5)
        a = mix(tile(col, t.n) * 0.58, tile(col, t.n), step(-0.30, 0.12, t.N[:, 2] + 0.45 * t.N[:, 0] + 0.5 * (n - 0.5)))
        a = mix(a, tile("#bdb6aa", t.n), step(0.50, 0.66, t.N[:, 2] + 0.5 * t.N[:, 0] + 0.5 * (n - 0.5)) * 0.9)
        return paint.plain(t, a, 0.4, 0.35, 0.0, edgy=0.9)
    return s
CANE = V(0.56, -0.40, 0.0)
RINGS = np.array([(0.00, 0.33, 0.40), (0.16, 0.29, 0.355), (0.28, 0.275, 0.335), (0.52, 0.335, 0.400), (0.80, 0.385, 0.475), (1.00, 0.360, 0.470), (1.13, 0.270, 0.370), (1.22, 0.190, 0.240), (1.27, 0.165, 0.200)])


def trunk(z, a, out=0.0):
    rx, ry = np.interp(z, RINGS[:, 0], RINGS[:, 1]), np.interp(z, RINGS[:, 0], RINGS[:, 2])
    c, s = np.cos(a), np.sin(a)
    k = (np.abs(c) ** 2.5 + np.abs(s) ** 2.5) ** (-1 / 2.5)
    keel = 0.030 * np.exp(-(a / 0.16) ** 2) * np.clip(1 - np.abs(z - 0.72) / 0.42, 0, 1)
    return np.stack([(rx + out) * k * c - 0.02 + keel, (ry + out) * k * s, z], -1)


def marshal(textures=True):
    m = Model("marshal", "humans", size=size())
    b = m.bone
    b("hips", (0, 0, 0.10))
    b("chest", (0, 0, 0.45), "hips")
    f = Face(m, wide=1.14, heavy=1.22, nose=1.10, hook=0.8, chin=1.22, lips=0.7, neck=0.150)
    face = f.parts(flesh(f, "#ab826b", "#735b50", "#cfae95", "#b4705c", age=1.0), iris="#77704a", lid_rest=13, lash=0.35)
    for q in face:
        if q.name == "face":      # broken, and not set by a doctor
            q.warp(lambda v: v + np.stack([0 * v[:, 0], 0.024 * np.exp(-((v[:, 2] - EYE + 0.040) / 0.034) ** 2) * step(0.17, 0.25, v[:, 0] - f.at[0]) - 0.010 * np.exp(-((v[:, 2] - EYE + 0.110) / 0.030) ** 2) * step(0.20, 0.26, v[:, 0] - f.at[0]), 0 * v[:, 0]], -1))
    m.add(face)
    o = f.at
    H = lambda x, y, z: o + V(x, y, z)

    # hair, brows, and what he is proud of
    grey = hair("#a39c92", tip=1.38, root=0.62, vary=0.14)
    m.add(rows([([H(0.060, 0.205, 0.130), H(0.020, 0.235, 0.050), H(-0.010, 0.240, -0.060), H(0.050, 0.205, -0.165)], 0.110, (0.3, 1, 0), "head"),
                ([H(-0.040, 0.215, 0.150), H(-0.090, 0.245, 0.060), H(-0.120, 0.235, -0.060), H(-0.110, 0.205, -0.170)], 0.130, (0, 1, 0), "head"),
                ([H(-0.120, 0.180, 0.160), H(-0.190, 0.200, 0.040), H(-0.215, 0.180, -0.080), H(-0.190, 0.150, -0.190)], 0.140, (-0.6, 1, 0), "head"),
                ([H(-0.190, 0.090, 0.160), H(-0.270, 0.100, 0.020), H(-0.290, 0.090, -0.100), H(-0.250, 0.080, -0.210)], 0.160, (-1, 0.3, 0), "head"),
                ([H(0.030, 0.212, -0.075), H(0.050, 0.212, -0.150), H(0.075, 0.190, -0.235), H(0.085, 0.140, -0.285)], 0.105, (0.2, 1, 0), "head")], grey, "hair"))
    white = hair("#bcb5a8", tip=1.30, root=0.66, vary=0.10)
    m.add(rows([([H(0.245, 0.018, 0.058), H(0.245, 0.080, 0.096), H(0.200, 0.155, 0.098), H(0.130, 0.225, 0.080)], 0.078, (0.8, 0.1, 0.6), "brow.L"),
                ([H(0.250, 0.028, 0.046), H(0.252, 0.085, 0.074), H(0.215, 0.150, 0.076)], 0.050, (1, 0.1, 0.1), "brow.L")], white, "brow"))
    b("stache.L", tuple(H(0.235, 0.030, -0.155)), "head")
    b("curl.L", tuple(H(0.180, 0.170, -0.185)), "stache.L")
    def bend(P):
        k = step(0.10, 0.22, np.abs(P[:, 1]))
        return {"stache.L": 1 - k, "curl.L": k}
    st = rows([([H(0.262, -0.008, -0.146), H(0.276, 0.070, -0.176), H(0.215, 0.165, -0.190), H(0.140, 0.255, -0.160), H(0.115, 0.300, -0.085)], 0.130, (0.8, 0.1, 0.5), "stache.L"),
               ([H(0.258, -0.004, -0.172), H(0.258, 0.075, -0.216), H(0.195, 0.150, -0.235), H(0.130, 0.215, -0.235)], 0.105, (1, 0.2, 0), "stache.L")], white, "moustache", taper=1.5, thick=0.62, lo=(8, 9))
    for i, q in enumerate(st):
        s = "L" if i % 2 == 0 else "R"
        q.bone = lambda P, s=s: {k[:-1] + s: w for k, w in bend(P).items()}
    m.add(st)
    m.add(rows([([H(0.215, 0, -0.232), H(0.272, 0, -0.290), H(0.245, 0, -0.430)], 0.120, (1, 0, 0), "head"),
                ([H(0.205, 0.035, -0.240), H(0.245, 0.060, -0.295), H(0.215, 0.050, -0.385)], 0.095, (1, 0.5, 0), "head")], white, "chin"))

    # a glass for the eye that has seen too much
    E = V(f.E[0] + 0.088, -f.E[1] - 0.004, EYE)
    ring = [tuple(E + (0.022 * math.cos(a), 0.078 * math.cos(a), 0.078 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 25)]
    b("glass", tuple(E), "head")
    m.add(limb(ring, [0.0125] * 25, (7, 24), (18, 130), gold(), up=(1, 0, 0)).on("glass").set(name="monocle", ghost=True, dens=1.6))
    chain = [E + (0, -0.080, -0.02), E + (-0.05, -0.125, -0.16), E + (-0.10, -0.110, -0.34), E + (0.02, -0.03, -0.62)]
    m.add(limb(chain, [0.0065] * 4, (4, 16), (8, 120), gold(), bump=lambda u, v: 0.003 * np.sin(v * 190)).on(lambda P: (lambda k: {"glass": k, "chest": 1 - k})(step(EYE - 0.45, EYE - 0.05, P[:, 2]))).set(name="chain", ghost=True))

    # the hat
    b("hat", tuple(H(-0.03, 0, 0.16)), "head")
    felt = "#37322f"

    def flap(front):
        q = 1 if front else -1

        def fn(u, v):
            s = (u - 0.5) * 2
            low_ = np.stack([-0.045 + q * 0.262 * np.cos(s * math.pi / 2) ** 0.75, 0.480 * s, 0.165 - 0.030 * s ** 2 + (0.0 if front else -0.03)], -1)
            high_ = np.stack([-0.045 + q * (0.285 * np.cos(s * math.pi / 2) ** 0.75 + 0.020), 0.560 * s, 0.215 - 0.060 * np.abs(s) ** 3 + 0.285 * np.cos(s * math.pi / 2) ** 0.72 + (0.0 if front else 0.035)], -1)
            return o + low_ + (high_ - low_) * v[..., None] + np.stack([q * 0.030 * np.sin(np.pi * v) * np.cos(s * math.pi / 2), 0 * s, 0 * s], -1)
        return fn

    def brim(t):
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        d = stuff(felt, 1.25, 0.75)(t)
        d = lay(d, gold()(t), (v > 2).astype(np.float32))
        return lay(d, gold("#a8803c")(t), (np.abs(v - 0.80 - 0.016 * np.sin(t.P[:, 1] * 75)) < 0.014).astype(np.float32))
    m.add(sheet(flap(True), (26, 5), (180, 60), 0.022, brim).on("hat").set(name="hat", dens=1.3), sheet(lambda u, v: flap(False)(1 - u, v), (22, 4), (160, 50), 0.022, brim).on("hat").set(name="hat back"))
    for front, v0 in ((True, 1.0), (False, 1.0), (True, 0.0)):
        U = np.linspace(0.01, 0.99, 41)
        m.add(limb([tuple(x) for x in flap(front)(U, np.full(41, v0))], [0.0165] * 41, (7, 40), (18, 240), gold(), bump=lambda u, v: 0.0022 * np.sin(v * 260 + u * 6.28)).on("hat").set(name="braid"))
    m.add(globe((0.262, 0.250, 0.200), (18, 10), (80, 50), stuff(felt)).move(*H(-0.045, 0, 0.190)).on("hat").set(name="crown"))
    # a cockade, and the plume behind it
    C = H(0.215, -0.215, 0.285)
    cog = [(r * math.cos(a), r * math.sin(a)) for k in range(10) for r, a in ((0.060, k * 0.6283), (0.078, k * 0.6283 + 0.12), (0.078, k * 0.6283 + 0.34), (0.060, k * 0.6283 + 0.46))]
    face_ = (0.80, -0.55, 0.20)
    b("cock", tuple(C), "hat")
    m.add(slab(cog, 0.026, 0.005, gold()).rot("x", 90).face(face_, (0, 0, 1), tuple(C)).on("cock").set(name="cockade", ghost=True) if False else lathe([(-0.02, 0.0), (-0.02, 0.078), (0.012, 0.078), (0.020, 0.060), (0.014, 0.042), (0.026, 0.020), (0.030, 0.0)], 14, 70, lambda t: lay(gold()(t), light(*EMBER)(t), (t.q[:, 2] < 0.021).astype(np.float32)), 0.004).aim(face_, (0, 0, 1), tuple(C)).on("cock").set(name="cockade", ghost=True))
    b("plume", tuple(C + (-0.03, -0.01, 0.04)), "hat")
    b("plume2", tuple(C + (-0.13, -0.10, 0.24)), "plume")
    P0 = C + (-0.03, -0.01, 0.02)
    pl = rows([([P0, P0 + (-0.01, -0.07, 0.13), P0 + (-0.08, -0.19, 0.19), P0 + (-0.18, -0.34, 0.15), P0 + (-0.25, -0.44, 0.00)], 0.150, (0.6, -0.7, 0.3), "plume"),
               ([P0, P0 + (-0.04, -0.03, 0.13), P0 + (-0.13, -0.13, 0.19), P0 + (-0.25, -0.27, 0.13)], 0.120, (0.6, -0.7, 0.3), "plume"),
               ([P0, P0 + (0.00, -0.08, 0.06), P0 + (-0.05, -0.20, 0.07), P0 + (-0.14, -0.33, -0.02)], 0.100, (0.6, -0.7, 0.3), "plume")], hair("#8a8890", team=1.0, tip=1.3, root=0.6), "plume", one=True, strands=5, lo=(6, 9))
    for q in pl:
        q.bone = lambda P: (lambda k: {"plume": 1 - k, "plume2": k})(step(0.05, 0.28, np.linalg.norm(P - P0, axis=1)))
    m.add(pl)

    # the breastplate
    def breast(t):
        a, z = np.arctan2(t.P[:, 1], t.P[:, 0] + 0.02), t.P[:, 2]
        d = iron()(t)
        d = lay(d, stuff(COAT)(t), step(0.335, 0.325, z))
        y = np.abs(t.P[:, 1] - 0.05)
        d = lay(d, gold()(t), ((y < 0.014) & (z < 0.30) & (t.P[:, 0] > 0)).astype(np.float32))
        rib = np.abs(np.abs(a) - 0.95 - 0.5 * (0.9 - z)) < 0.028
        d = lay(d, gold()(t), ((np.abs(a) < 0.050) & (z > 0.34) | rib & (z > 0.34) & (z < 1.06) | (np.abs(z - 0.335) < 0.018) | (np.abs(z - 1.095 - 0.03 * np.cos(a)) < 0.018)).astype(np.float32))
        return d
    m.add(loft(lambda u, v: trunk(1.27 * v, 2 * math.pi * u), (40, 20), (200, 160), breast).on(_waist).set(name="plate", soft=50))
    belt = [trunk(0.245, a, 0.018) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
    m.add(strap(belt, [(math.cos(a), math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], 0.105, 0.026, leather("#5a3a28"), closed=True, lo=32).on("hips").set(name="belt"))
    m.add(block_buckle())

    # a window in it, and what runs there
    W = trunk(0.800, 0.52, 0.0)
    n = norm(V(0.90, 0.42, 0.10)[None])[0]
    m.add(lathe([(-0.03, 0.0), (-0.03, 0.155), (0.030, 0.155), (0.040, 0.135), (0.018, 0.112), (0.004, 0.110), (0.0, 0.0)], 26, 120, lambda t: lay(gold()(t), light("#ffcf70", "#b8480c", 0.55, by=lambda t: step(0.10, 0.02, t.q[:, 2]))(t), (t.q[:, 2] < 0.108).astype(np.float32)), 0.005).aim(n, (0, 0, 1), tuple(W)).on("chest").set(name="window"))
    up = norm(np.cross(n, V(0, 1, 0))[None])[0]
    up = up if up[2] > 0 else -up
    side = np.cross(up, n)
    for name, r, teeth, du, dv, col in (("gear1", 0.064, 11, -0.032, 0.026, "#5a5550"), ("gear2", 0.044, 8, 0.050, -0.040, "#6e6a64")):
        at = W + n * 0.020 + side * du + up * dv
        b(name, tuple(at), "chest")
        g = lathe([(-0.007, 0.0), (-0.007, r * 0.80), (0.007, r * 0.80), (0.007, r * 0.55), (0.003, r * 0.50), (0.003, r * 0.26), (0.010, r * 0.24), (0.010, 0.0)], 18, 60, iron(col), 0.002)
        for i in range(teeth):
            g.add(box(0.014, r * 0.34, r * 0.30, 0.003, iron(col)).move(0, 0, r * 0.88).rot("x", 360 * i / teeth))
        m.add(g.aim(n, tuple(up), tuple(at)).on(name).set(name=name, dens=1.3))

    # a strap of signal horns, medals
    A = np.linspace(-0.95, 0.80, 14)
    zs = np.linspace(1.12, 0.33, 14)
    path = [trunk(z, a, 0.020) for z, a in zip(zs, A)]
    outs = [(math.cos(a), math.sin(a), 0.1) for a in A]
    m.add(strap(path, outs, 0.100, 0.016, lambda t: lay(stuff("#5a3a28", 1.25, 0.7)(t), stuff("#b39a70")(t), (np.abs(np.abs(t.q[:, 1] - (t.q[:, 1].max() + t.q[:, 1].min()) / 2) - 0.038) < 0.005).astype(np.float32)), lo=14).on(_waist).set(name="bandolier", dens=1.2))
    for k, i in enumerate((4.0, 6.3, 8.6)):
        a, z = np.interp(i, range(14), A), np.interp(i, range(14), zs)
        at, d = trunk(z, a, 0.060), norm(V(math.cos(a), math.sin(a), 0)[None])[0]
        b(f"horn{k}", tuple(at + (0, 0, 0.05)), "chest")
        P = [at + (0, -0.030, 0.085), at + (0, -0.010, 0.030), at + (0, 0.020, -0.030), at + d * 0.022 + V(0, 0.050, -0.085)]
        m.add(limb(P, [0.011, 0.017, 0.027, 0.046], (14, 9), (50, 60), lambda t: lay(gold("#8f6b3c")(t), gold("#5f4a30")(t), ((np.abs(t.q[:, 0] - 0.03) < 0.006) | (np.abs(t.q[:, 0] - 0.06) < 0.006)).astype(np.float32))).on(f"horn{k}").set(name="signal horn", dens=1.3),
              limb([P[3] - (P[3] - P[2]) * 0.05, P[3] + (P[3] - P[2]) * 0.03], [0.036, 0.038], (14, 2), (40, 4), lambda t: paint.plain(t, tile("#2a1c18", t.n), 0.9, 0.0, 0.0, edgy=0.0)).on(f"horn{k}").set(name="signal horn mouth"),
              lathe([(-0.014, 0.0), (-0.014, 0.030), (0.014, 0.030), (0.014, 0.0)], 10, 30, stuff("#5a3a28"), 0.004).aim(norm((P[2] - P[1])[None])[0], (0, 0, 1), tuple((P[1] + P[2]) / 2)).on(f"horn{k}").set(name="loop"))
    for k, (a, z) in enumerate(((0.27, 1.030), (0.47, 1.035), (0.68, 1.040))):
        at = trunk(z, a, 0.022)
        d = norm(V(math.cos(a), math.sin(a), 0)[None])[0]
        b(f"medal{k}", tuple(at + (0, 0, 0.055)), "chest")
        rib_ = sheet(lambda u, v, at=at, d=d: at + d * 0.006 + np.stack([-(u - 0.5) * 0.058 * d[1], (u - 0.5) * 0.058 * d[0], 0.065 - 0.085 * v], -1), (2, 2), (16, 20), 0.006, stuff(("#4e6a4c", "#c9b88f", "#6a4a34")[k]))
        disc = lathe([(-0.008, 0.0), (-0.008, 0.036), (0.006, 0.038), (0.010, 0.028), (0.007, 0.0)], 12, 50, gold() if k < 2 else stuff("#a08a6a"), 0.002).aim(d, (0, 0, 1), tuple(at + d * 0.012 - (0, 0, 0.048)))
        m.add(rib_.on(f"medal{k}").set(name="ribbon", ghost=True), disc.on(f"medal{k}").set(name="medal", ghost=True, dens=1.3))

    # collar and neckcloth
    def collar(u, v):
        a = (u - 0.5) * 2 * 2.62 + math.pi
        rr = 0.195 + 0.055 * v
        return np.stack([-0.065 + rr * np.cos(a) * 1.02, rr * np.sin(a) * 1.05, 1.205 + 0.185 * v - 0.04 * np.cos(a) * v], -1)
    m.add(sheet(collar, (22, 4), (140, 50), 0.022, stuff(COAT)).on("chest").set(name="collar"))
    items = []
    rnd = np.random.default_rng(3)
    for lap, (n_, r0, z0, l, w_) in enumerate(((15, 0.215, 1.375, 0.185, 0.150), (17, 0.270, 1.300, 0.215, 0.165))):
        for i in range(n_):
            a = math.pi + (i + 0.5 * lap - (n_ - 1) / 2) * 2 * 2.55 / n_
            out_ = norm(V(math.cos(a), math.sin(a), 0.5)[None])[0]
            P = V(-0.065 + r0 * math.cos(a), r0 * 1.08 * math.sin(a), z0 - 0.05 * math.cos(a) * (1 - lap * 0.4))
            k = l * rnd.uniform(0.8, 1.25)
            dn = V(math.cos(a) * 0.75, math.sin(a) * 0.85, -0.55 - 0.2 * lap) + V(0, 0, rnd.uniform(-0.15, 0.15))
            items.append(([P, P + dn * k * 0.35 + out_ * 0.050, P + dn * k * 0.72 + out_ * 0.045, P + dn * k], w_ * rnd.uniform(0.8, 1.2), tuple(out_), "chest"))
    m.add(tufts(items, hair("#6e6257", tip=1.5, root=0.5, vary=0.3), "fur collar", seed=2, strands=5, lo=(6, 6), thick=0.5, taper=1.3, root=0.85))
    linen = stuff("#c4b79f", 1.12, 0.80)
    m.add(limb([(-0.06 + 0.185 * math.cos(a), 0.185 * math.sin(a), 1.315 + 0.014 * math.sin(3 * a)) for a in np.linspace(0, 2 * math.pi, 21)], [(0.036, 0.058)] * 21, (8, 20), (30, 130), linen, up=(0, 0, 1)).on("chest").set(name="neckcloth"))
    m.add(rows([([V(0.125, 0.004, 1.305), V(0.215, 0.030, 1.235), V(0.270, 0.045, 1.130)], 0.115, (1, 0.1, 0.4), "chest"), ([V(0.125, -0.01, 1.300), V(0.235, -0.015, 1.225), V(0.295, -0.030, 1.090)], 0.120, (1, -0.1, 0.4), "chest")], linen, "jabot", one=True, taper=3.0, strands=4))

    # arms
    arms(m)
    props(m)
    coat(m)
    banner(m)
    marshal_moves.clips(m)
    together(m).build(textures)
    return m


def _waist(P):
    k = step(0.22, 0.46, P[:, 2])
    return {"hips": 1 - k, "chest": k}


def _lay_flat(g, n, up, at):
    """A slab stands in x and z or lies in x and y: its thin side goes along n."""
    size = np.ptp(g.hi.v, axis=0)
    thin = int(size.argmin())
    side = np.cross(up, n)
    M = {0: (n, side, up), 1: (side, n, up), 2: (side, up, n)}[thin]
    return g.basis(*[tuple(x) for x in M], tuple(at))


def dyed_band():
    def s(t):
        w = np.abs(t.q[:, 1] - (t.q[:, 1].max() + t.q[:, 1].min()) / 2) / (np.ptp(t.q[:, 1]) / 2)
        d = stuff("", team=1.0)(t)
        return lay(d, gold()(t), ((w > 0.74) & (w < 0.90)).astype(np.float32))
    return s


def block_buckle():
    from shapes import plate
    at = trunk(0.245, 0.0, 0.045)
    return plate([(-0.085, -0.062), (0.085, -0.062), (0.085, 0.062), (-0.085, 0.062)], 0.022, corner=0.018, rim=0.010, lo=0.06, back=False, skin=lambda t: lay(gold()(t), stuff("#4a3024")(t), ((np.abs(t.q[:, 0]) < 0.050) & (np.abs(t.q[:, 1]) < 0.030)).astype(np.float32))).face((1, 0, 0), (0, 0, 1), tuple(at)).on("hips").set(name="buckle")


JOINTS = {"L": [V(-0.03, 0.520, 1.060), V(0.010, 0.720, 0.640), V(0.400, 0.440, 0.610)], "R": [V(-0.03, -0.530, 1.120), V(0.060, -0.800, 0.790), V(0.400, -0.560, 0.930)]}


def arms(m):
    wool = stuff(COAT)
    for s, q in (("L", 1), ("R", -1)):
        S_, E, W = JOINTS[s]
        m.bones[f"arm.{s}"] = (tuple(S_), "chest")
        m.bones[f"fore.{s}"] = (tuple(E), f"arm.{s}")
        m.bones[f"hand.{s}"] = (tuple(W), f"fore.{s}")
        m.bones[f"pad.{s}"] = (tuple(S_ * (1, 0.8, 1) + (0, 0, 0.06)), "chest")
        m.add(limb([S_ + (0, -0.06 * q, 0.03), (S_ + E) / 2 + (0.0, 0.015 * q, 0), E, E * 0.72 + W * 0.28], [0.150, 0.140, 0.118, 0.115], (14, 9), (80, 90), wool, bump=lambda u, v: 0.010 * np.sin(v * 30 + 3 * np.sin(u * 6.28))).on(lambda P, S_=S_, E=E, s=s: (lambda k: {f"arm.{s}": 1 - k, f"fore.{s}": k})(step(0.80, 1.02, (P - S_) @ (E - S_) / ((E - S_) @ (E - S_))))).set(name="sleeve", ghost=True))
        d = norm((W - E)[None])[0]
        L = np.linalg.norm(W - E)
        if s == "R":
            m.add(limb([E + d * L * 0.18, E + d * L * 0.45, E + d * L * 0.80, W - d * 0.005], [0.138, 0.142, 0.110, 0.100], (18, 6), (100, 70), iron(), up=(0, 0, 1)).on(f"fore.{s}").set(name="vambrace", ghost=True))
            for k_, r_ in ((0.18, 0.141), (0.44, 0.145), (0.94, 0.106)):
                m.add(hoop(E + d * L * k_, d, r_, 0.0125, gold()).on(f"fore.{s}").set(name="vambrace rim"))
        else:      # a wide cuff, turned back; brass buttons on it
            m.add(limb([E + d * L * 0.20, E + d * L * 0.55, E + d * L * 0.78], [0.120, 0.112, 0.106], (14, 5), (70, 50), wool, bump=lambda u, v: 0.008 * np.sin(v * 16 + 3 * np.sin(u * 6.28))).on(f"fore.{s}").set(name="lower sleeve"))
            m.add(limb([E + d * L * 0.50, E + d * L * 0.52, E + d * L * 0.84, E + d * L * 0.86], [0.118, 0.140, 0.134, 0.112], (18, 4), (90, 50), stuff("#8d5a46", 1.2, 0.7), power=2.3).on(f"fore.{s}").set(name="cuff"))
            for k_ in (-0.06, 0.0, 0.06):
                up_ = norm(np.cross(d, V(0, 0, 1))[None])[0]
                o_ = norm((-up_ * 0.9 + V(0, 0, 0.5))[None])[0]
                m.add(button(E + d * (L * 0.68 + k_) + o_ * 0.136, o_).on(f"fore.{s}"))
            continue
        # shoulder: a dome and two lames
        axis = norm(V(0.05, 0.80 * q, 0.72)[None])[0]
        a1 = norm(np.cross(V(1, 0, 0), axis)[None])[0]
        a2 = np.cross(axis, a1)
        C = S_ + (0.01, -0.045 * q, 0.0)

        def dome(k, drop, lo_, hi_):
            def fn(u, v):
                a, e = 2 * math.pi * u, np.radians(lo_ + (hi_ - lo_) * v)
                R = V(0.262, 0.262, 0.238) * k
                return C + np.array((0, 0.055 * q, -0.10)) * drop + axis * (R[2] * np.cos(e))[..., None] + a1 * (R[0] * np.sin(e) * np.cos(a))[..., None] + a2 * (R[1] * np.sin(e) * np.sin(a))[..., None]
            return fn

        def plate_(t):
            v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
            d = iron()(t)
            u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
            dot = np.hypot(((u * 26) % 1 - 0.5) * 1.1, (v - 0.74) * 5.5)
            d = lay(d, gold()(t), (dot < 0.30).astype(np.float32))
            return d
        for k, drop, lo_, hi_ in ((0.98, 1.55, 38, 86), (1.0, 0.80, 34, 84), (1.04, 0.0, 1, 80)):
            fn = dome(k, drop, lo_, hi_)
            g = sheet(fn if q < 0 else (lambda u, v, fn=fn: fn(1 - u, v)), (24, 5), (130, 50), 0.020, plate_)
            m.add(g.on(f"pad.{s}").set(name="pauldron", ghost=True, soft=50))
            U = np.linspace(0, 1, 33)
            m.add(limb([tuple(x) for x in fn(U, np.full(33, 1.0))], [0.0150] * 33, (7, 32), (18, 200), gold()).on(f"pad.{s}").set(name="pauldron rim"))
        boss = lathe([(-0.01, 0.0), (-0.01, 0.060), (0.014, 0.055), (0.030, 0.030), (0.036, 0.0)], 14, 50, gold(), 0.004).aim(axis, (1, 0, 0), tuple(C + axis * 0.250))
        m.add(boss.on(f"pad.{s}").set(name="boss", ghost=True))


def hoop(at, d, r_, thick, skin, squash=1.0):
    """A ring of metal round a limb: an edge one can see."""
    d = norm(np.asarray(d, float)[None])[0]
    a1 = norm(np.cross(d, V(0, 0, 1) if abs(d[2]) < 0.9 else V(1, 0, 0))[None])[0]
    a2 = np.cross(a1, d)
    return limb([at + a1 * r_ * math.cos(a) + a2 * r_ * squash * math.sin(a) for a in np.linspace(0, 2 * math.pi, 29)], [thick] * 29, (7, 28), (16, 130), skin)


def button(at, out_, r_=0.021):
    return lathe([(-0.012, 0.0), (-0.012, r_), (0.004, r_ * 1.05), (0.010, r_ * 0.70), (0.007, r_ * 0.5), (0.007, 0.0)], 12, 40, gold("#9a743f"), 0.002).aim(tuple(out_), (0, 0, 1), tuple(at)).set(name="button", dens=1.2)


def coat(m):
    """Open over the breastplate, long, worn at the edges."""
    def fn(u, v):
        a = 0.72 + (2 * math.pi - 1.44) * u
        z = 1.215 - 1.235 * v
        p = trunk(np.maximum(z, 0.0), a, 0.0)
        k = np.clip((0.34 - z) / 0.40, 0, 1)
        out_ = 0.030 + 0.13 * k + 0.020 * k * np.sin(u * 40)
        c, s_ = np.cos(a), np.sin(a)
        lap = np.exp(-(np.minimum(u, 1 - u) / 0.05) ** 2)
        return p + np.stack([c * out_ + 0.035 * lap, s_ * out_ - np.sign(s_) * 0.0 * lap, 0 * u], -1)

    def skin(t):
        u, v = ((t.q[:, i] - t.q[:, i].min()) / np.ptp(t.q[:, i]) for i in (0, 1))
        d = stuff(COAT, 1.25, 0.66, size=0.2)(t)
        e = np.minimum(u, 1 - u)
        d = lay(d, stuff("#9a6852", 1.2, 0.72)(t), (e < 0.020).astype(np.float32))
        d = lay(d, stuff("#3e2a26")(t), (t.q[:, 2] < -0.5).astype(np.float32))
        worn = step(0.62, 0.66, paint.noise(t.P, 0.13, 2, 31)) * step(0.05, 0.03, e)
        return lay(d, stuff("#a98570")(t), worn.astype(np.float32))
    c = sheet(lambda u, v: fn(1 - u, v), (44, 12), (240, 130), 0.026, skin)
    c.bone = _waist
    m.add(c.set(name="coat", dens=0.9))
    for z in (0.98, 0.80, 0.62, 0.44):
        for a in (0.80, -0.80):
            at = trunk(z, a, 0.075)
            m.add(button(at, norm(V(math.cos(a) + 0.2, math.sin(a), 0)[None])[0], 0.024).on(_waist))


def banner(m):
    """The one he plants in the field, folded over his left shoulder: a bundle of cloth, two cords, a fringe."""
    path = spline(np.array([(0.385, 0.330, 0.640), (0.400, 0.345, 0.820), (0.330, 0.370, 1.060), (0.140, 0.395, 1.255), (-0.080, 0.410, 1.290), (-0.270, 0.410, 1.160), (-0.360, 0.410, 0.860), (-0.370, 0.410, 0.600)]), np.linspace(0, 1, 25))
    wide = V(0, 1, 0)
    d = norm(np.gradient(path, axis=0))
    nrm = norm(np.cross(d, wide))
    nrm = np.where((nrm[:, 2:] + nrm[:, :1] * 0.3) * np.where(path[:, :1] < -0.1, -1, 1) < 0, nrm, nrm)
    flip = 1 if nrm[12][2] > 0 else -1
    nrm = nrm * flip
    for lap, (w, lift, a, b_) in enumerate(((0.255, 0.030, 0.0, 1.0), (0.225, 0.062, 0.10, 0.96), (0.165, 0.092, 0.20, 0.92))):
        def fn(u, v, w=w, lift=lift, a=a, b_=b_, lap=lap):
            k = (a + (b_ - a) * v) * (len(path) - 1)
            at = lambda g: np.stack([np.interp(k, range(len(path)), g[:, i]) for i in range(3)], -1)
            x = (u - 0.5) * 2
            bulge = lift * (1 - np.abs(x) ** 3.0) + 0.010 * np.sin(u * 21 + lap * 2) * (1 - x ** 2)
            return at(path) + wide * (x * w * 0.5 + 0.012 * np.sin(v * 9 + lap))[..., None] + at(nrm) * bulge[..., None]

        def dye(t, lap=lap):
            u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
            v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
            d_ = stuff("", team=1.0, size=0.14, seed=lap)(t)
            fold = step(0.030, 0.018, np.abs((u * 3 + 0.5 * lap) % 1 - 0.5) / 3)
            d_["col"] = (d_["col"] * (1 - 0.30 * fold)[:, None]).astype(np.float32)
            return lay(d_, stuff("#b9a47c", 1.2, 0.7)(t), ((np.abs(u - 0.5) > 0.455) & (lap == 2) | (np.minimum(v, 1 - v) < 0.022)).astype(np.float32))
        m.add(sheet(fn if flip * 1 > 0 else (lambda u, v, fn=fn: fn(1 - u, v)), (10, 24), (70, 200), 0.016, dye).on("chest").set(name="banner", dens=1.1))
    for i in (4, 19):
        P = path[i] + nrm[i] * 0.040
        ring = [P + wide * 0.096 * math.cos(a) + nrm[i] * 0.060 * math.sin(a) for a in np.linspace(0, 2 * math.pi, 21)]
        m.add(limb(ring, [0.016] * 21, (7, 20), (16, 100), stuff("#b9a47c", 1.25, 0.65), bump=lambda u, v: 0.004 * np.sin(v * 130 + u * 6.28)).on("chest").set(name="cord"))
    for k in range(7):
        P = path[0] + V(0.020, (k - 3) * 0.034, 0.008)
        m.add(limb([P, P + (0.006, 0, -0.045), P + (0.004, 0.003 * (k % 3 - 1), -0.105)], [0.013, 0.019, 0.011], (7, 5), (18, 30), stuff("#b9a47c", 1.25, 0.65, seed=k)).on("chest").set(name="fringe"))


def props(m):
    hide_ = stuff("#6e4a34", 1.2, 0.75)
    # right: the cane; it is a telescope
    W = JOINTS["R"][2]
    top, foot_ = V(0.520, -0.440, 1.130), V(0.640, -0.420, -0.16)
    d = norm((top - foot_)[None])[0]
    L = np.linalg.norm(top - foot_)
    m.bones["cane"] = (tuple(V(0.538, -0.437, 0.935)), "chest")
    brass = lathe([(0.0, 0.0), (0.0, 0.034), (0.44, 0.036), (0.45, 0.046), (0.48, 0.046), (0.49, 0.040), (0.83, 0.042), (0.84, 0.054), (0.88, 0.054), (0.89, 0.048), (1.16, 0.050), (1.17, 0.066), (L - 0.05, 0.070), (L, 0.078), (L, 0.058), (L - 0.02, 0.050), (L - 0.02, 0.0)], 16, 90,
                  lambda t: lay(lay(leather("#4e3226")(t), gold("#b8863a")(t), (t.q[:, 0] > 0.46).astype(np.float32)), gold()(t), (((t.q[:, 0] > 0.44) & (t.q[:, 0] < 0.495)) | ((t.q[:, 0] > 0.83) & (t.q[:, 0] < 0.895)) | (t.q[:, 0] > 1.165)).astype(np.float32)), 0.006)
    m.add(brass.aim(d, (1, 0, 0), tuple(foot_)).on("cane").set(name="cane", ghost=True, dens=1.2))
    way = norm((V(0.538, -0.437, 0.935) - W)[None])[0]
    k = 2.35
    at = V(0.538, -0.437, 0.935) - way * 0.055 * k
    m.add(put(grip(hide_, index=0.55), k, way, tuple(d), at + np.cross(d, way) * 0.016 * k * -1, "hand.R", flip=True))
    m.add(lathe([(-0.05, 0.085), (-0.05, 0.125), (0.05, 0.110), (0.05, 0.080)], 16, 70, hide_, 0.010).aim(way, (0, 0, 1), tuple(W + way * 0.01)).on("hand.R").set(name="cuff", ghost=True))

    # left, bare: the tea
    W = JOINTS["L"][2]
    skin_ = lambda t: paint.plain(t, mix(mix(tile("#735b50", t.n), tile("#ab826b", t.n), step(-0.35, -0.20, t.N[:, 2] + 0.35 * t.N[:, 0])), tile("#cfae95", t.n), step(0.45, 0.55, t.N[:, 2] + 0.35 * t.N[:, 0])), 0.7, 0.0, 0.0, edgy=0.3)
    nail = lambda t: paint.plain(t, tile("#d8bda8", t.n), 0.5, 0.0, 0.0, edgy=0.1)
    way = norm(V(0.90, -0.42, 0.06)[None])[0]
    up = norm((V(0.02, 0.06, 1.0) - way * (V(0.02, 0.06, 1.0) @ way))[None])[0]
    at = W + way * 0.02
    m.add(put(grip(skin_, nail, 0.25), k, way, tuple(up), at, "hand.L"))
    m.add(limb([W - way * 0.06, W + way * 0.01, W + way * 0.05], [0.082, 0.070, 0.066], (12, 4), (50, 30), skin_).on("hand.L").set(name="wrist"))
    mid = at + (way * 0.060 + np.cross(up, way) * -0.030) * k
    b = m.bone
    b("mug", tuple(mid), "hand.L")
    tin = lathe([(-0.105, 0.0), (-0.105, 0.088), (-0.085, 0.096), (0.110, 0.104), (0.120, 0.112), (0.124, 0.104), (0.112, 0.094), (0.060, 0.090), (0.060, 0.0)], 24, 110,
                lambda t: lay(lay(stuff("#b9b1a2", 1.15, 0.62)(t), stuff("#6a3d22", 1.3, 0.8)(t), ((t.q[:, 0] < 0.064) & (t.q[:, 2] < 0.088) & (t.q[:, 0] > 0.03)).astype(np.float32)), stuff("#5c5a56")(t), ((t.q[:, 0] > 0.113) | (step(0.66, 0.68, paint.noise(t.P, 0.10, 2, 4)) > 0.5) & (t.q[:, 2] > 0.09)).astype(np.float32)), 0.003)
    m.add(tin.aim(tuple(up), tuple(way), tuple(mid)).on("mug").set(name="mug", dens=1.4))
    side = np.cross(up, way)
    hd = [mid + way * (0.100 + 0.070 * math.sin(a)) + up * (0.012 + 0.066 * math.cos(a)) for a in np.linspace(0, math.pi, 9)]
    m.add(limb(hd, [0.0125] * 9, (8, 10), (20, 60), stuff("#8f887c", 1.2, 0.7), up=tuple(side)).on("mug").set(name="mug handle"))
    b("steam", tuple(mid + up * 0.16), "mug")
