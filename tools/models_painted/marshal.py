"""The Marshal (commander of the Humans): has won more wars than he has ironed shirts. A hat as wide as his shoulders, a breastplate
that runs on clockwork, a cane that is a telescope and a map he does not need. What he is proud of: the moustache. What is mended: the
third medal is a button."""
from people_kit import *
from humans_kit import EMBER, IRON, IRON_MID, IRON_PALE
from model import Model
from paint import cloth, lay, leather, light, steel
from shapes import box, lathe, slab, strap
import marshal_moves
import paint

COAT = "#3c4a38"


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
    f = Face(m, wide=1.14, heavy=1.22, nose=1.10, hook=0.8, chin=1.22, lips=0.7, neck=0.145)
    m.add(f.parts(flesh(f, "#aa8068", "#7a594c", "#cba68c", "#b06c58", age=1.0), iris="#77704a", lid_rest=20))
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
        d = lay(d, gold()(t), ((v > 0.90) | (np.abs(v - 0.06) < 0.045)).astype(np.float32))
        return lay(d, gold("#a8803c")(t), (np.abs(v - 0.80 - 0.016 * np.sin(t.P[:, 1] * 75)) < 0.014).astype(np.float32))
    m.add(sheet(flap(True), (26, 5), (180, 60), 0.022, brim).on("hat").set(name="hat", dens=1.3), sheet(lambda u, v: flap(False)(1 - u, v), (22, 4), (160, 50), 0.022, brim).on("hat").set(name="hat back"))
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

    # sash, medals
    A = np.linspace(-0.95, 0.80, 14)
    zs = np.linspace(1.12, 0.33, 14)
    path = [trunk(z, a, 0.022) for z, a in zip(zs, A)]
    outs = [(math.cos(a), math.sin(a), 0.1) for a in A]
    m.add(strap(path, outs, 0.165, 0.016, dyed_band(), lo=14).on(_waist).set(name="sash", dens=1.2))
    for k, (a, z) in enumerate(((0.27, 1.030), (0.47, 1.035), (0.68, 1.040))):
        at = trunk(z, a, 0.022)
        d = norm(V(math.cos(a), math.sin(a), 0)[None])[0]
        b(f"medal{k}", tuple(at + (0, 0, 0.055)), "chest")
        rib_ = sheet(lambda u, v, at=at, d=d: at + d * 0.006 + np.stack([-(u - 0.5) * 0.058 * d[1], (u - 0.5) * 0.058 * d[0], 0.065 - 0.085 * v], -1), (2, 2), (16, 20), 0.006, stuff(("#4e6a4c", "#c9b88f", "#6a4a34")[k]))
        disc = lathe([(-0.008, 0.0), (-0.008, 0.036), (0.006, 0.038), (0.010, 0.028), (0.007, 0.0)], 12, 50, gold() if k < 2 else stuff("#a08a6a"), 0.002).aim(d, (0, 0, 1), tuple(at + d * 0.012 - (0, 0, 0.048)))
        m.add(rib_.on(f"medal{k}").set(name="ribbon", ghost=True), disc.on(f"medal{k}").set(name="medal", ghost=True, dens=1.3))

    # collar and neckcloth
    def collar(u, v):
        a = (u - 0.5) * 2 * 2.72 + math.pi
        r = 0.205 + 0.040 * v
        return np.stack([-0.065 + r * np.cos(a) * 1.02, r * np.sin(a) * 1.05, 1.205 + 0.215 * v - 0.05 * np.cos(a) * v], -1)
    m.add(sheet(collar, (22, 4), (140, 50), 0.022, lambda t: lay(stuff(COAT)(t), gold()(t), (((t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1]) > 0.86) | (t.q[:, 0] < t.q[:, 0].min() + 0.035) | (t.q[:, 0] > t.q[:, 0].max() - 0.035)).astype(np.float32))).on("chest").set(name="collar"))
    linen = stuff("#c4b79f", 1.12, 0.80)
    m.add(limb([(-0.06 + 0.185 * math.cos(a), 0.185 * math.sin(a), 1.315 + 0.014 * math.sin(3 * a)) for a in np.linspace(0, 2 * math.pi, 21)], [(0.036, 0.058)] * 21, (8, 20), (30, 130), linen, up=(0, 0, 1)).on("chest").set(name="neckcloth"))
    m.add(rows([([V(0.125, 0.004, 1.305), V(0.215, 0.030, 1.235), V(0.270, 0.045, 1.130)], 0.115, (1, 0.1, 0.4), "chest"), ([V(0.125, -0.01, 1.300), V(0.235, -0.015, 1.225), V(0.295, -0.030, 1.090)], 0.120, (1, -0.1, 0.4), "chest")], linen, "jabot", one=True, taper=3.0, strands=4))

    # arms
    arms(m)
    props(m)
    cape(m)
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
    return plate([(-0.085, -0.062), (0.085, -0.062), (0.085, 0.062), (-0.085, 0.062)], 0.022, corner=0.018, rim=0.010, lo=0.06, back=False, skin=lambda t: lay(gold()(t), steel(IRON)(t), ((np.abs(t.q[:, 0]) < 0.050) & (np.abs(t.q[:, 1]) < 0.030)).astype(np.float32))).face((1, 0, 0), (0, 0, 1), tuple(at)).on("hips").set(name="buckle")


JOINTS = {"L": [V(-0.03, 0.535, 1.085), V(-0.05, 0.745, 0.680), V(0.330, 0.520, 0.500)], "R": [V(-0.03, -0.535, 1.085), V(0.000, -0.770, 0.700), V(0.410, -0.500, 0.690)]}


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
        m.add(limb([E + d * L * 0.22, E + d * L * 0.45, E + d * L * 0.80, W - d * 0.005], [0.138, 0.140, 0.108, 0.100], (16, 6), (90, 70), lambda t, L=L: lay(iron()(t), gold()(t), ((t.q[:, 0] < 0.035) | (t.q[:, 0] > L * 0.70) | (np.abs(t.q[:, 0] - L * 0.30) < 0.012)).astype(np.float32)), up=(0, 0, 1)).on(f"fore.{s}").set(name="vambrace", ghost=True))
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
            return lay(d, gold()(t), (v > 0.86).astype(np.float32))
        for k, drop, lo_, hi_ in ((0.98, 1.55, 38, 86), (1.0, 0.80, 34, 84), (1.04, 0.0, 1, 80)):
            fn = dome(k, drop, lo_, hi_)
            g = sheet(fn if q < 0 else (lambda u, v, fn=fn: fn(1 - u, v)), (24, 5), (130, 50), 0.020, plate_)
            m.add(g.on(f"pad.{s}").set(name="pauldron", ghost=True, soft=50))
        boss = lathe([(-0.01, 0.0), (-0.01, 0.060), (0.014, 0.055), (0.030, 0.030), (0.036, 0.0)], 14, 50, gold(), 0.004).aim(axis, (1, 0, 0), tuple(C + axis * 0.250))
        m.add(boss.on(f"pad.{s}").set(name="boss", ghost=True))


def props(m):
    hide_ = stuff("#6e4a34", 1.2, 0.75)
    # right: the cane; it is a telescope
    W = JOINTS["R"][2]
    top, foot_ = V(0.500, -0.405, 1.250), V(0.560, -0.400, -0.04)
    d = norm((top - foot_)[None])[0]
    L = np.linalg.norm(top - foot_)
    m.bones["cane"] = (tuple(V(0.53, -0.402, 0.69)), "root")
    brass = lathe([(0.0, 0.0), (0.0, 0.034), (0.44, 0.036), (0.45, 0.046), (0.48, 0.046), (0.49, 0.040), (0.83, 0.042), (0.84, 0.054), (0.88, 0.054), (0.89, 0.048), (1.16, 0.050), (1.17, 0.066), (L - 0.05, 0.070), (L, 0.078), (L, 0.058), (L - 0.02, 0.050), (L - 0.02, 0.0)], 16, 90,
                  lambda t: lay(lay(leather("#4e3226")(t), gold("#b8863a")(t), (t.q[:, 0] > 0.46).astype(np.float32)), gold()(t), (((t.q[:, 0] > 0.44) & (t.q[:, 0] < 0.495)) | ((t.q[:, 0] > 0.83) & (t.q[:, 0] < 0.895)) | (t.q[:, 0] > 1.165)).astype(np.float32)), 0.006)
    m.add(brass.aim(d, (1, 0, 0), tuple(foot_)).on("cane").set(name="cane", ghost=True, dens=1.2))
    way = norm((V(0.530, -0.402, 0.690) - W)[None])[0]
    k = 2.35
    at = V(0.530, -0.402, 0.690) - way * 0.055 * k
    m.add(put(grip(hide_), k, way, tuple(d), at + np.cross(d, way) * 0.016 * k * -1, "hand.R", flip=True))
    m.add(lathe([(-0.05, 0.085), (-0.05, 0.125), (0.05, 0.110), (0.05, 0.080)], 16, 70, hide_, 0.010).aim(way, (0, 0, 1), tuple(W + way * 0.01)).on("hand.R").set(name="cuff", ghost=True))

    # left: the map
    W = JOINTS["L"][2]
    way = norm(V(0.85, -0.45, 0.10)[None])[0]
    roll = norm(V(0.10, 0.50, 0.86)[None])[0]
    roll = norm((roll - way * (roll @ way))[None])[0]
    at = W + way * 0.02
    m.add(put(grip(hide_), k, way, tuple(roll), at, "hand.L"))
    m.add(lathe([(-0.05, 0.085), (-0.05, 0.125), (0.05, 0.110), (0.05, 0.080)], 16, 70, hide_, 0.010).aim(way, (0, 0, 1), tuple(at)).on("hand.L").set(name="cuff", ghost=True))
    mid = at + (way * 0.050 + np.cross(roll, way) * -0.016) * k

    def chart(t):
        s, a = t.q[:, 0], t.q[:, 1]
        d_ = stuff("#bfa982", 1.14, 0.82)(t)
        x = t.P @ np.cross(roll, way)
        line = np.abs(np.sin(s * 9 + 2.0 * np.sin(x * 22)))
        ink_ = step(0.10, 0.05, line)
        d_["col"] = mix(d_["col"], tile("#6b5136", t.n), ink_ * 0.9).astype(np.float32)
        return d_
    m.add(limb([mid - roll * 0.34, mid - roll * 0.10, mid, mid + roll * 0.14, mid + roll * 0.46], [0.072, 0.064, 0.055, 0.064, 0.074], (16, 8), (70, 110), chart, up=tuple(way)).on("hand.L").set(name="map", ghost=True, dens=1.3))
    for e in (-0.345, 0.465):
        m.add(limb([mid + roll * (e - 0.004), mid + roll * (e + 0.004)], [0.050, 0.050], (14, 2), (50, 6), stuff("#6b5136"), up=tuple(way)).on("hand.L").set(name="map end", ghost=True))


def cape(m):
    for i, z in enumerate((1.20, 0.72)):
        m.bones[f"cape{i}"] = ((-0.30, 0, z), f"cape{i - 1}" if i else "chest")

    def fn(u, v):
        a = math.pi + (u - 0.5) * 2 * 1.95
        k = v ** 0.8
        rx, ry = 0.265 + 0.20 * k, 0.420 + 0.42 * k
        fold = 0.032 * k * np.sin(u * 44) + 0.02 * k * np.sin(u * 17 + 1)
        return np.stack([np.cos(a) * (rx + fold) - 0.06 - 0.10 * k, np.sin(a) * (ry + fold), 1.245 - 1.29 * v], -1)

    def dye(t):
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        d = stuff("", team=1.0, size=0.2)(t)
        d = lay(d, stuff("#4a3d36")(t), (t.q[:, 2] < -0.5).astype(np.float32))
        return lay(d, gold()(t), ((np.minimum(u, 1 - u) < 0.020) | (v > 0.965)).astype(np.float32))
    c = sheet(lambda u, v: fn(1 - u, v), (34, 9), (220, 110), 0.020, dye)
    c.bone = lambda P: (lambda k: {"chest": step(1.10, 1.22, P[:, 2]), "cape0": (1 - step(1.10, 1.22, P[:, 2])) * (1 - k), "cape1": k})(step(0.85, 0.55, P[:, 2]))
    m.add(c.set(name="cape", ghost=True, dens=0.8))
