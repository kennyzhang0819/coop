"""The Vault: the field marshal's pocket watch, lying open on its back. What drives it is the thing that is kept here: a light that the
works turn round, for nobody has yet dared to stop it. Under the lid, on enamel, one sees what hour it is. What they are proud of: that it
has never been late. What is mended: a crack in the enamel, with staples. The owner's are the two cloths beside the gate, and the flag."""
from humans_houses import *
from model import Model
from shapes import slab
import vault_moves

OAK, IRONWORK = "#5f3f2b", "#5c5964"
C = V(0.0, -0.24, 0)                 # the middle of the case
R = 1.10
WALL = 0.80
HINGE = V(0.0, C[1] + R + 0.02, 0.86)
LEAN = 76                            # degrees the lid stands open
DIAL = 1.02                          # its inner half width
CORE = C + V(0, 0, 0.92)
WHEELS = [(45 + 90 * i, 0.575, 0.345, 0.60 + 0.045 * (i % 2)) for i in range(4)]
TEETH = 16
UP = V(0, math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN)))         # along the open lid, away from the hinge
OUT = V(0, -math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN)))       # the way the dial looks
FACE = HINGE + UP * 1.13


def case(m):
    m.bone("house", (0, 0, 0.1), "root")

    def skin(c):
        x, y, z = c.P[:, 0] - C[0], c.P[:, 1] - C[1], c.P[:, 2]
        r, a = np.hypot(x, y), np.arctan2(y, x)
        d = steel("#85828e")(c)
        d["col"] = d["col"] * (0.88 + 0.16 * (np.abs(((a / math.tau * 72) % 1) - 0.5) < 0.30) * ((z < 0.27) | (z > 0.69)))[:, None]   # milled edges
        d = lay(d, gold()(c), ((np.abs(z - 0.285) < 0.016) | (np.abs(z - 0.675) < 0.016) | (z > WALL - 0.02)).astype(np.float32))
        outer = (r > R - 0.06) & (z < 0.66)
        for s in range(0, 360, 30):
            if s == 270:
                continue
            u = np.angle(np.exp(1j * (a - math.radians(s)))) * r
            k = arch(u, z - 0.33, 0.17, 0.32)
            d = lay(d, gold()(c), ((k < 0.028) & outer).astype(np.float32))
            d = lay(d, light(*EMBER, by=lambda c, k=k: np.clip(-k * 9 + 0.15, 0, 1))(c), ((k < 0) & outer & (np.abs(u) > 0.010) & (np.abs(z - 0.47) > 0.010)).astype(np.float32))
        floor = (r < R - 0.10) & (z < WALL - 0.03)
        plate_ = steel("#4f4b58")(c)
        plate_["col"] = plate_["col"] * (0.84 + 0.24 * (np.abs(((x * 0.8 + y * 0.6) / 0.16) % 1 - 0.5) < 0.25))[:, None]        # stripes, as watchmakers grind them
        glowing = step(0.62, 0.15, r)
        plate_["col"] = mix(plate_["col"], np.tile(rgb("#4fb4d8"), (c.n, 1)), glowing * 0.7)
        return lay(d, plate_, floor.astype(np.float32))
    prof = [(0.13, 0.0), (0.13, R - 0.02), (0.17, R + 0.02), (0.27, R + 0.02), (0.30, R - 0.02), (0.66, R - 0.02), (0.69, R + 0.02), (WALL - 0.03, R + 0.02), (WALL, R - 0.01), (WALL, R - 0.09), (WALL - 0.05, R - 0.12), (0.54, R - 0.12), (0.54, 0.0)]
    out = [lathe(prof, 32, 150, skin, 0.010, "z").move(C[0], C[1], 0).on("house").set(name="case", dens=1.2)]
    y = C[1] - R
    w, h = 0.46, 0.60
    gate = plate([(-0.34, 0.0), (-0.34, 0.40), (-0.20, 0.60), (0.0, 0.72), (0.20, 0.60), (0.34, 0.40), (0.34, 0.0)], 0.13, corner=0.012, rim=0.010, lo=0.10, hi=0.012,
                 skin=lambda c: lay(stone("#8a848c", h=0.13, w=0.2)(c), lay(steel(IRONWORK)(c), gold()(c), ((np.abs(np.hypot(c.q[:, 0], c.q[:, 1] - 0.27) - 0.13) < 0.018) | ((np.hypot(c.q[:, 0], c.q[:, 1] - 0.27) < 0.13) & (np.minimum(np.abs(c.q[:, 0]), np.abs(c.q[:, 1] - 0.27)) < 0.013)) | (np.hypot(c.q[:, 0], c.q[:, 1] - 0.27) < 0.035)).astype(np.float32)), (arch(c.q[:, 0], c.q[:, 1], w, h) < 0).astype(np.float32)))
    out.append(gate.face((0, -1, 0), (0, 0, 1), (0, y - 0.01, 0.11)).on("house").set(name="portal"))
    out.append(block([(a, b, z) for a in (-0.38, 0.38) for b in (-1.45, y - 0.05) for z in (0.06, 0.165)], 0.012, stone("#7f7982", h=0.3, w=0.3)).on("root").set(name="step", dens=0.5))
    # the crown with which it is wound, and the bow that the chain runs to
    p = V(C[0] + R + 0.02, C[1], 0.47)
    m.bone("crown", p, "house")
    out.append(lathe([(-0.06, 0.0), (-0.06, 0.07), (0.05, 0.07), (0.06, 0.155), (0.09, 0.17), (0.22, 0.17), (0.25, 0.14), (0.25, 0.0)], 16, 70, lambda c: lay(gold()(c), steel("#7a5a2c")(c), ((np.abs(((np.arctan2(c.q[:, 1], c.q[:, 2]) / math.tau * 18) % 1) - 0.5) < 0.18) & (c.q[:, 0] > 0.08) & (c.q[:, 2] > 0.15)).astype(np.float32)), 0.006).move(*p).on("crown").set(name="crown", ghost=True, dens=0.8))
    first = None
    links = [V(1.30, -0.62, 0.16), V(1.26, -0.82, 0.18), V(1.16, -1.00, 0.16), V(1.00, -1.14, 0.18), V(0.82, -1.25, 0.16), V(0.63, -1.32, 0.18)]
    for i, q in enumerate(links):
        d = norm((links[i + 1] if i + 1 < len(links) else q + (q - links[i - 1])) - (links[i - 1] if i else q - (links[1] - q)))
        loop = [V(0.135 * math.cos(a), 0.070 * math.sin(a), 0) for a in np.linspace(0, math.tau, 13)]
        out.append(limb(loop, [0.028] * 13, (5, 12), (18, 60), gold(), up=(0, 0, 1)).rot("x", 65 if i % 2 else 8).rot("z", math.degrees(math.atan2(d[1], d[0]))).move(*q).on("root").set(name="chain", dens=0.5))
    return out


def cogwheel(r, teeth, thick, spokes=4):
    o = []
    for i in range(teeth):
        for d_, k in ((0.0, 0.86), (0.20, 1.0), (0.50, 1.0), (0.70, 0.86)):
            a = math.tau * (i + d_ - 0.35) / teeth
            o.append((r * k * math.cos(a), r * k * math.sin(a)))

    def skin(c):
        x, z = c.q[:, 0], c.q[:, 2]
        q, a = np.hypot(x, z) / r, np.arctan2(z, x)
        d = gold()(c)
        half = (math.tau / spokes) / 2
        off = np.abs(np.angle(np.exp(1j * (a * spokes))) / spokes)
        gap = (q < 0.70) & (q > 0.28) & (off * q * r > 0.030)
        d = lay(d, plain(c, "#3a3442", 0.9), gap.astype(np.float32))
        return lay(d, steel("#a5a1aa")(c), (q < 0.13).astype(np.float32))
    p = slab(o, thick, 0.008, skin)
    for g in (p.lo, p.hi):
        g.q = g.v.copy()
    return p.rot("x", -90)


def works(m):
    out = []
    for i, (a, far, r, z) in enumerate(WHEELS):
        at = C + V(far * math.cos(math.radians(a)), far * math.sin(math.radians(a)), z)
        m.bone(f"wheel{i}", at, "house")
        g = cogwheel(r, TEETH, 0.075)
        if i % 2:
            g.rot("z", 180 / TEETH)
        out.append(g.move(*at).on(f"wheel{i}").set(name="cog", ghost=True, dens=1.0))
        out.append(lathe([(-0.10, 0.0), (-0.10, 0.045), (0.06, 0.045), (0.085, 0.03), (0.085, 0.0)], 8, 30, steel("#8e8a94"), 0.005, "z").move(*at).on("house").set(name="pin", dens=0.5))
    # the balance: a ring that swings to and fro over all of it
    b = C + V(0, 0, 0.765)
    m.bone("balance", b, "house")
    ring_ = [b + V(0.345 * math.cos(a), 0.345 * math.sin(a), 0) for a in np.linspace(0, math.tau, 25)]
    out.append(limb(ring_, [(0.030, 0.022)] * 25, (5, 24), (18, 120), steel("#b9b4bc"), up=(0, 0, 1)).on("balance").set(name="balance", ghost=True, dens=0.7))
    for a in (0, 60, 120):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) * 0.345
        out.append(ball(0.040, 5, 16, gold()).move(*(b + d)).on("balance").set(name="weight", ghost=True, dens=0.5))
        out.append(ball(0.040, 5, 16, gold()).move(*(b - d)).on("balance").set(name="weight", ghost=True, dens=0.5))
    # and the light
    m.bone("core", CORE, "house")
    m.bone("glow", CORE, "core")
    out.append(lathe([(0.0, 0.0), (0.0, 0.215), (0.10, 0.215), (0.14, 0.17), (0.20, 0.155), (0.20, 0.0)], 12, 56, lambda c: lay(steel(IRONWORK)(c), gold()(c), (c.q[:, 0] > 0.13).astype(np.float32)), 0.008, "z").move(C[0], C[1], 0.54).on("house").set(name="seat", dens=0.7))
    out.append(lathe([(-0.20, 0.0), (-0.13, 0.15), (0.0, 0.20), (0.14, 0.145), (0.30, 0.0)], 7, 40, light(*BLUE, by=lambda c: np.clip(0.95 - 0.9 * np.abs(c.N @ norm(V(-0.5, -0.6, 0.6)) - 1), 0, 1)), 0.0, "z").move(*CORE).on("core").set(name="core", ghost=True, dens=1.2, soft=30))
    for a in (30, 150, 270):                                                           # three claws of brass hold it
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        o = C + V(0, 0, 0.70)
        out.append(limb([o + d * 0.15, o + d * 0.25 + V(0, 0, 0.12), o + d * 0.25 + V(0, 0, 0.28), o + d * 0.15 + V(0, 0, 0.42)], [0.030, 0.028, 0.024, 0.008], (5, 6), (20, 40), gold(), up=(-d[1], d[0], 0)).on("house").set(name="claw", dens=0.7))
    return out


def lid(m):
    """Flat it would be the watch's glass and dial; open it stands behind the works like a clock on a tower."""
    m.bone("lid", HINGE, "house")
    side = V(1, 0, 0)

    def put(p):
        return p.face(OUT, UP, FACE)

    def enamel(c):
        x, y = c.q[:, 0], c.q[:, 1]
        r, a = np.hypot(x, y), np.arctan2(x, y)
        d = plain(c, mix(np.tile(rgb("#cfc4a8"), (c.n, 1)), np.tile(rgb("#eee6d0"), (c.n, 1)), step(0.3, 0.6, c.noise(0.5, 2, 4))), 0.35, edge="#fffaf0", edgy=0.3)
        ink = np.zeros(c.n, bool)
        u12 = (a / math.tau * 12 + 0.5) % 1 - 0.5
        along = u12 * math.tau * r / 12
        big = np.abs(((a / math.tau * 4 + 0.5) % 1) - 0.5) < 0.04
        ink |= (np.abs(along) < np.where(big, 0.045, 0.024)) & (r > np.where(big, 0.58, 0.66)) & (r < 0.84)
        ink |= (np.abs(r - 0.90) < 0.008) | ((np.abs(r - 0.925) < 0.02) & (np.abs(((a / math.tau * 60 + 0.5) % 1) - 0.5) < 0.10))
        d = lay(d, plain(c, "#33293a", 0.6), ink.astype(np.float32))
        sun = np.hypot(x, y + 0.33)                                                    # a small dial of its own at the six
        d = lay(d, steel("#39506a")(c), (sun < 0.17).astype(np.float32))
        d = lay(d, gold()(c), ((np.abs(sun - 0.18) < 0.015) | ((np.hypot(x + 0.045, y + 0.31) < 0.085) & (np.hypot(x - 0.005, y + 0.295) > 0.075))).astype(np.float32))
        crack = np.abs(x - 0.42 - 0.30 * (y - 0.35) - 0.05 * np.sin(y * 17)) < 0.008
        d = lay(d, plain(c, "#4a4048", 0.9), (crack & (y > 0.08) & (r < 0.95)).astype(np.float32))
        return lay(d, gold()(c), (r > 0.965).astype(np.float32))
    disc = [(1.0 * math.cos(a), 1.0 * math.sin(a)) for a in np.linspace(0, math.tau, 40, endpoint=False)]
    dial = plate(disc, 0.05, corner=0.0, rim=0.006, lo=0.16, hi=0.012, skin=enamel)
    out = [put(dial).on("lid").set(name="dial", dens=1.4)]
    n = 41
    P = [FACE + side * (1.055 * math.sin(a)) + UP * (1.055 * math.cos(a)) - OUT * 0.01 for a in np.linspace(0, math.tau, n)]
    out.append(limb(P, [(0.075, 0.085)] * n, (8, 40), (26, 190), lambda c: lay(steel("#85828e")(c), gold()(c), (np.abs((c.q[:, 0] / 0.0905) % 1 - 0.5) < 0.10).astype(np.float32)), up=tuple(OUT)).on("lid").set(name="rim", dens=1.0))
    back = lathe([(0.0, 0.0), (0.0, 1.04), (0.05, 1.02), (0.13, 0.72), (0.16, 0.0)], 26, 110, lambda c: lay(steel("#85828e")(c), gold()(c), ((np.abs(c.q[:, 2] - 0.55) < 0.02) | (np.abs(c.q[:, 2] - 0.90) < 0.02)).astype(np.float32)), 0.008)
    k = math.radians(LEAN)
    out.append(back.rot("y", 90 - LEAN + 0).rot("z", 90).move(*(FACE - OUT * 0.03)).on("lid").set(name="back", dens=0.6))
    for dy, t in ((0.20, 25), (0.42, 5), (0.62, 20)):                                   # staples over the crack
        x = 0.42 + 0.30 * (dy - 0.35) + 0.05 * math.sin(dy * 17)
        b = block([(a, e, z) for a in (-0.085, 0.085) for e in (-0.020, 0.020) for z in (0.0, 0.030)], 0.006, steel("#8a5a38")).rot("z", t)
        out.append(b.basis(side, UP, OUT, FACE + side * x + UP * dy + OUT * 0.030).on("lid").set(name="staple", dens=0.7))
    for n_, l, w, z in (("hour", 0.46, 0.060, 0.050), ("minute", 0.74, 0.042, 0.075)):
        m.bone(n_, FACE, "lid")
        o = [(-w * 0.6, -0.14), (w * 0.6, -0.14), (w * 0.45, l * 0.55), (w * 1.5, l * 0.72), (0, l), (-w * 1.5, l * 0.72), (-w * 0.45, l * 0.55)]
        h = plate(o, 0.022, corner=0.004, rim=0.004, lo=0.10, hi=0.012, skin=steel("#2f3a55"))
        out.append(h.face(OUT, UP, FACE + OUT * z).on(n_).set(name="hand", ghost=True, dens=0.9))
    out.append(ball(0.060, 7, 24, gold()).move(*(FACE + OUT * 0.095)).on("lid").set(name="arbor", dens=0.6))
    out.append(lathe([(-0.26, 0.0), (-0.26, 0.070), (0.26, 0.070), (0.26, 0.0)], 10, 40, gold(), 0.008).move(*HINGE).on("house").set(name="hinge", dens=0.6))
    # the mainspring: tiny, and so unseen, until all is over
    s0 = C + V(0, 0, 0.45)
    m.bone("spring", s0, "house")
    t = np.linspace(0, 1, 46)
    Q = [s0 + V((0.10 + 0.24 * q) * math.cos(q * 5.5 * math.tau), (0.10 + 0.24 * q) * math.sin(q * 5.5 * math.tau), 0.95 * q) for q in t]
    out.append(limb(Q, [(0.018, 0.034)] * 46, (4, 46), (12, 200), steel("#6d7fa0"), up=(0, 0, 1)).on("spring").set(name="spring", ghost=True, dens=0.4))
    return out


def vault(textures=True):
    m = Model("vault", "humans")
    m.zoom = 1.0
    m.add(footing(), case(m), works(m), lid(m))
    for s in (1, -1):
        a = math.radians(-90 + 29 * s)
        o = V(math.cos(a), math.sin(a), 0)
        m.add(banner(C + o * (R + 0.015) + V(0, 0, 0.72), 0.22, 0.52, out=tuple(o)).on("house"))
    at = (-1.30, 1.28, 3.42)                                                            # over the lid
    pole = limb([(-1.30, 1.28, 0.1), (-1.30, 1.28, 1.6), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, wind = pennant(m, at, "root", 0.95, 0.27)
    m.add(pole.on("root").set(name="pole"), tip_.on("root").set(name="tip"), flag)
    vault_moves.clips(m, wind)
    m.build(textures)
    return m
