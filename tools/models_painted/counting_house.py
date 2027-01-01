"""The War College: a hall with a book for a roof, so large that one turns its leaves with a winch, and a quill as high as a tower that writes
by itself. On the left page is the plan of the next battle, on the right how a breastplate is made. What they are proud of: the book; what
is mended: one corner of its cover, with oak. The ribbon that marks the page hangs over the gate and is the owner's."""
from humans_houses import *
from model import Model
import counting_house_moves

OAK, PLASTER, IRONWORK = "#5f3f2b", "#b3a384", "#5c5964"
TILT = 21                            # the book leans toward who looks
B = V(0.0, 0.22, 1.47)               # the middle of its spine
HALF, DEEP = 1.30, 0.86              # of the cover
POT = V(1.06, -1.06, 0.13)
NIB = V(1.06, -1.06, 0.34)           # where the quill stands in its ink
PAGE = "#d3c4a0"


def tilted(p):
    return p.rot("x", TILT).move(*B)


def at_book(x, y, z):
    """A place of the book, lying flat, in the model."""
    k = math.radians(TILT)
    return B + V(x, y * math.cos(k) - z * math.sin(k), y * math.sin(k) + z * math.cos(k))


JOINTS = (0.04, 0.14, 0.30, 0.55, 0.90, 1.22)   # where the curve of the pages bends


def crown(x):
    """How high the leaves lie over the cover, by the distance from the spine."""
    return np.interp(np.abs(x), [0, 0.04, 0.14, 0.30, 0.55, 0.90, 1.22], [0.045, 0.08, 0.165, 0.215, 0.215, 0.165, 0.10])


def hall(m):
    m.bone("house", (0, 0, 0.1), "root")
    x0, x1, y0, y1 = -1.06, 1.06, -0.50, 1.08

    def top(y):
        return B[2] - 0.10 + (y - B[1]) * math.tan(math.radians(TILT))

    def wall(c):
        u, z = flat(c)
        d = cloth(PLASTER)(c)
        post = np.abs((u / 0.53 + 0.5) % 1 - 0.5) > 0.42
        d = lay(d, boards(OAK, 0.2)(c), (post | (np.abs(z - 0.52) < 0.05) | (z > top(c.P[:, 1]) - 0.14)).astype(np.float32))
        d = lay(d, stone("#6f6972", h=0.13, w=0.25)(c), (z < 0.47).astype(np.float32))
        return windows(d, c, [(0.02, 0.62, (-1, 0)), (0.55, 0.62, (-1, 0)), (0.02, 0.62, (1, 0)), (0.55, 0.62, (1, 0)), (-0.795, 0.50, (0, -1)), (0.795, 0.50, (0, -1))], 0.21, 0.42)
    body = block([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.10, top(y))], 0.016, wall)
    out = [body.on("house").set(name="walls", dens=0.95)]
    for x in (x0, x1):                                                                 # two lions' paws of brass hold the book in front
        out.append(block([(x + a, y0 + b, z) for a in (-0.11, 0.11) for b, zs in ((-0.13, (0.10, top(y0) - 0.04)), (0.06, (0.10, top(y0) + 0.0))) for z in zs], 0.018, lambda c: lay(stone("#8a848c", h=0.15, w=0.24)(c), gold()(c), (np.abs(c.P[:, 2] - 0.92) < 0.05).astype(np.float32))).on("house").set(name="buttress", dens=0.7))
    y = y0 - 0.03
    gate = plate([(-0.36, 0.0), (-0.36, 0.52), (-0.21, 0.74), (0.0, 0.87), (0.21, 0.74), (0.36, 0.52), (0.36, 0.0)], 0.11, corner=0.012, rim=0.010, lo=0.10, hi=0.012,
                 skin=lambda c: lay(stone("#8a848c", h=0.13, w=0.2)(c), lay(boards("#7a5334", 0.095)(c), gold()(c), ((np.abs(c.q[:, 1] - 0.16) < 0.024) | (np.abs(c.q[:, 1] - 0.46) < 0.024) | (np.abs(c.q[:, 0]) < 0.010) | (np.hypot(np.abs(c.q[:, 0]) - 0.055, c.q[:, 1] - 0.31) < 0.026)).astype(np.float32)), (arch(c.q[:, 0], c.q[:, 1], 0.52, 0.74) < 0).astype(np.float32)))
    out.append(gate.face((0, -1, 0), (0, 0, 1), (0, y, 0.10)).on("house").set(name="portal"))
    for b, z in ((-0.98, 0.17), (-0.78, 0.22)):
        out.append(block([(a, q, h) for a in (-0.46, 0.46) for q in (b, y0 - 0.02) for h in (0.08, z)], 0.012, stone("#7f7982", h=0.3, w=0.3)).on("root").set(name="step", dens=0.6))
    return out


def text(c, x0, x1, y0, y1, pitch=0.085):
    """Lines of writing in a field of the page: 1 where there is ink."""
    x, y = c.q[:, 0], c.q[:, 1]
    row = np.floor(y / pitch)
    end = x1 - 0.22 * np.abs(np.sin(row * 7.1)) * (row % 3 == 0)
    word = np.abs(((x / 0.085 + 2.7 * np.sin(row * 3.3) + 0.5 * np.sin(x * 23 + row)) % 1) - 0.5) < 0.39
    return (np.abs(y / pitch - row - 0.5) < 0.19) & (x > x0) & (x < end) & (y > y0) & (y < y1) & word


def written(c, leaf=False):
    """Both pages. x runs over the spine, y up the page."""
    x, y = c.q[:, 0], c.q[:, 1]
    n = c.noise(0.5, 2, 6)
    d = plain(c, mix(np.tile(rgb("#bfae87"), (c.n, 1)), np.tile(rgb(PAGE), (c.n, 1)), step(0.25, 0.7, n + 0.25 * step(0.02, 0.35, np.abs(x)))), 0.9, edge="#efe4c4", edgy=0.3)
    ink = np.zeros(c.n, bool)
    # left: the field of battle, a river, three blocks of men, and the way they are to go
    u, v = x + 0.66, y + 0.02
    left = x < -0.04
    river = np.abs(v - 0.16 * np.sin(u * 5.2 + 0.6) + 0.10 - 0.5 * u) < 0.030
    d = lay(d, plain(c, "#5f8f9a", 0.9), (left & river & (np.abs(u) < 0.48) & (np.abs(v) < 0.56)).astype(np.float32))
    frame_ = np.abs(np.maximum(np.abs(u) - 0.50, np.abs(v) - 0.60)) < 0.014
    for a, b in ((-0.30, -0.36), (0.0, -0.42), (0.30, -0.36)):
        ink |= left & (np.abs(u - a) < 0.095) & (np.abs(v - b) < 0.045)
    for a, b, a2, b2 in ((-0.30, -0.27, -0.34, 0.20), (0.0, -0.33, 0.02, 0.10), (0.30, -0.27, 0.36, 0.26)):
        t = np.clip((v - b) / (b2 - b), 0, 1)
        way = a + (a2 - a) * t + 0.07 * np.sin(t * math.pi) * np.sign(a + 1e-3)
        ink |= left & (np.abs(u - way) < 0.020) & (v > b) & (v < b2)
        ink |= left & (v > b2 - 0.02) & (v < b2 + 0.10) & (np.abs(u - a2) < 0.075 * (b2 + 0.10 - v) / 0.10)
    d = lay(d, plain(c, "#9a5a2c", 0.9), (left & (np.hypot(u, v - 0.44) < 0.10) & (np.hypot(u, v - 0.44) > 0.055)).astype(np.float32))
    ink |= left & frame_
    # right: writing, and a breastplate among it
    u, v = x - 0.68, y - 0.12
    w = np.interp(v, [-0.30, -0.22, 0.0, 0.16, 0.24], [0.0, 0.17, 0.20, 0.25, 0.16])
    shape = np.abs(u) - w
    right = x > 0.04
    d = lay(d, plain(c, "#8e9aa0", 0.9), (right & (shape < 0) & (v < 0.24) & (v > -0.29) & ~((np.abs(u) < 0.085) & (v > 0.17))).astype(np.float32))
    ink |= right & (np.abs(shape) < 0.014) & (v < 0.25) & (v > -0.30)
    ink |= right & (np.abs(u) < 0.008) & (v < 0.17) & (v > -0.27)
    ink |= text(c, 0.18, 1.16, -0.72, -0.26) | text(c, 0.18, 1.16, 0.44, 0.72) | text(c, 0.16, 0.38, -0.20, 0.40) | text(c, 0.98, 1.16, -0.20, 0.40)
    d = lay(d, plain(c, "#3f3026", 0.9), ink.astype(np.float32))
    return d


def book(m):
    m.bone("book", tuple(B), "house")

    def cover(c):
        x, y = c.q[:, 0], c.q[:, 1]
        d = leather("#4f3a34")(c)
        rim = np.maximum(np.abs(x) - HALF, np.abs(y) - DEEP)
        d = lay(d, gold()(c), (np.abs(rim + 0.030) < 0.014).astype(np.float32))
        return d
    k = block([(x, y, z) for x in (-HALF, HALF) for y in (-DEEP, DEEP) for z in (-0.075, 0.0)], 0.016, cover)
    for g in (k.lo, k.hi):
        g.q = g.v.copy()
    out = [tilted(k).on("book").set(name="cover", dens=0.8)]
    back = limb([(0, -DEEP - 0.01, -0.055), (0, 0, -0.055), (0, DEEP + 0.01, -0.055)], [(0.15, 0.075)] * 3, (9, 5), (34, 60), lambda c: lay(leather("#4f3a34")(c), gold()(c), (np.abs((c.q[:, 0] / 0.43) % 1 - 0.5) < 0.07).astype(np.float32)), up=(1, 0, 0))
    out.append(tilted(back).on("book").set(name="spine", dens=0.7))
    xs = np.array([0.012, 0.04, 0.09, 0.14, 0.22, 0.30, 0.42, 0.55, 0.72, 0.90, 1.06, 1.22])

    def leaves(c):
        d = written(c)
        z = c.q[:, 2]
        side = (np.abs(c.q[:, 1]) > 0.785) | (np.abs(c.q[:, 0]) > 1.215) | (z < 0.03)
        lines = plain(c, "#bcae8c", 0.9)
        lines["col"] = lines["col"] * (0.74 + 0.34 * (np.abs((z / 0.030) % 1 - 0.5) > 0.22))[:, None]
        return lay(d, lines, side.astype(np.float32))
    for s in (1, -1):
        p = block([(s * x, y, z) for x in xs for y in (-0.79, 0.79) for z in (0.0, float(crown(x)))], 0.006, leaves)
        for g in (p.lo, p.hi):
            g.q = g.v.copy()
        out.append(tilted(p).on("book").set(name="pages", dens=1.6))
    # The leaf that turns is two sheets, back to back: `leaf` rests on the right-hand page and looks like it, `over` rests turned, on the
    # left-hand page, and looks like that. So neither is seen at rest, and what comes down is the plan, not its own writing in a mirror.
    # A bone for each straight piece of the page's curve (JOINTS), so that it lies as the pages lie on either side.
    ends = np.array([0.04, 0.09, 0.14, 0.22, 0.30, 0.42, 0.55, 0.72, 0.90, 1.06, 1.20])
    for side, name in ((1, "leaf"), (-1, "over")):
        for i, x in enumerate(JOINTS[:-1]):
            m.bone(f"{name}{i}", tuple(at_book(side * x, 0, crown(x) + 0.014)), "book" if i == 0 else f"{name}{i - 1}")

        def fn(u, v, side=side):
            x = np.interp(1 - u if side > 0 else u, np.linspace(0, 1, len(ends)), ends)
            return np.stack([side * x, -0.775 + 1.55 * (1 - v), crown(x) + 0.024 + 0 * x], -1)

        def skin(c):
            return lay(written(c), plain(c, PAGE, 0.9), (c.q[:, 2] < -0.5).astype(np.float32))
        leaf = sheet(fn, (len(ends), 3), (71, 60), 0.008, skin)
        for g in (leaf.lo, leaf.hi):
            g.q = np.concatenate([g.v[:, :2], g.q[:, 2:3]], 1)

        def who(P, side=side, name=name):
            x = side * P[:, 0]
            past = [np.ones(len(x))] + [smooth((x - j + 0.03) / 0.06) for j in JOINTS[1:-1]] + [np.zeros(len(x))]
            return {f"{name}{i}": past[i] * (1 - past[i + 1]) for i in range(len(JOINTS) - 1)}
        out.append(tilted(leaf).on(who).set(name=name, ghost=True, dens=1.6))
    # corners of brass; one is of oak
    for sx in (1, -1):
        for sy in (1, -1):
            bad = sx < 0 and sy < 0
            q = block([(sx * (HALF + 0.018 - a), sy * (DEEP + 0.018 - b), z) for a, b in ((0, 0), (0.30, 0), (0, 0.30)) for z in (-0.095, 0.020)], 0.012, boards("#8a6238", 0.09) if bad else gold())
            out.append(tilted(q).on("book").set(name="corner", dens=0.7))
            if bad:
                for a, b in ((0.06, 0.06), (0.20, 0.05), (0.05, 0.20)):
                    out.append(tilted(ball(0.026, 5, 14, steel(IRONWORK)).move(sx * (HALF - a), sy * (DEEP - b), 0.024)).on("book").set(name="nail", dens=0.5))
    # the winch at the right edge that helps with the leaves
    w = lathe([(-0.16, 0.0), (-0.16, 0.085), (-0.12, 0.085), (-0.10, 0.045), (0.10, 0.045), (0.12, 0.085), (0.16, 0.085), (0.16, 0.0)], 10, 44, gold(), 0.006, "y").move(HALF + 0.075, 0.30, 0.03)
    m.bone("winch", tuple(at_book(HALF + 0.075, 0.30, 0.03)), "book")
    out.append(tilted(w).on("winch").set(name="winch", dens=0.7))
    return out


def ribbon(m):
    """It lies in the fold, comes over the edge and hangs down before the gate."""
    w = 0.17
    path = [at_book(0, 0.50, 0.115), at_book(0, 0.0, 0.115), at_book(0, -0.70, 0.115), at_book(0, -0.86, 0.10), at_book(0, -0.935, 0.0), at_book(0, -0.94, -0.14) + V(0, -0.01, -0.06)]
    low = path[-1] + V(0, 0.0, -0.36)
    path += [(path[-1] + low) / 2 + V(0, -0.02, 0), low]
    knots = np.array(path)
    m.bone("ribbon", tuple(path[4]), "book")

    def fn(u, v):
        t = np.clip(v, 0, 1)
        Q = spline(knots, t.ravel()).reshape(t.shape + (3,))
        x = (u - 0.5) * 2
        Q[..., 0] += x * w * (0.55 + 0.45 * smooth((t - 0.45) / 0.3))
        Q[..., 2] -= 0.15 * np.maximum(t - 0.93, 0) / 0.07 * np.abs(x) - 0.0
        return Q
    skin = cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), (np.abs(np.abs(c.q[:, 0]) - np.abs(c.q[:, 0]).max() * 0.86) < 0.010).astype(np.float32)))
    edge = path[4][2]
    return [sheet(fn, (4, 16), (30, 120), 0.016, skin).on(lambda P: (lambda t: {"book": 1 - t, "ribbon": t})(smooth((edge - P[:, 2]) / 0.12))).set(name="ribbon", ghost=True, dens=1.0)]


def quill(m):
    m.bone("quill", tuple(NIB), "house")
    pot = lathe([(0.0, 0.0), (0.0, 0.30), (0.05, 0.33), (0.20, 0.335), (0.34, 0.26), (0.40, 0.19), (0.50, 0.185), (0.54, 0.225), (0.58, 0.225), (0.58, 0.155), (0.46, 0.14), (0.46, 0.0)], 18, 90,
                lambda c: lay(lay(lay(steel("#3f5f68")(c), gold()(c), ((np.abs(c.q[:, 0] - 0.05) < 0.03) | (c.q[:, 0] > 0.47)).astype(np.float32)), cloth(PAGE)(c), ((np.abs(np.arctan2(c.P[:, 1] - POT[1], c.P[:, 0] - POT[0]) + 1.75) < 0.55) & (np.abs(c.q[:, 0] - 0.18) < 0.075)).astype(np.float32)), plain(c, "#1b1a26", 0.2), ((c.q[:, 2] < 0.15) & (c.q[:, 0] > 0.3)).astype(np.float32)), 0.010, "z").move(*POT)
    out = [pot.on("house").set(name="inkwell", dens=1.0)]
    P = [NIB, NIB + V(0.06, 0.0, 0.52), NIB + V(0.11, 0.03, 1.10), NIB + V(0.11, 0.10, 1.65), NIB + V(0.05, 0.20, 2.05)]
    out.append(limb(P, [0.030, 0.042, 0.034, 0.022, 0.006], (7, 8), (26, 90), lambda c: lay(plain(c, "#cdbf9a", 0.6, edge="#fff4d4", edgy=0.5), gold()(c), (c.q[:, 0] < 0.16).astype(np.float32)), up=(0, 1, 0)).on("quill").set(name="shaft", ghost=True, dens=0.8))
    knots = np.array(P)

    def vane(u, v):
        t = 0.24 + 0.76 * np.clip(v, 0, 1)
        x = (0.5 - u) * 2
        Q = spline(knots, t.ravel()).reshape(t.shape + (3,))
        w = np.where(x > 0, 0.25, 0.20) * np.sin(np.clip((v * 0.96 + 0.04), 0, 1) * math.pi) ** 0.5 * (1 - 0.14 * (np.abs(((v * 7 + 0.5 * np.abs(x)) % 1) * 2 - 1) > 0.86)) + 0.01
        Q[..., 0] += x * w * 0.94
        Q[..., 1] -= np.abs(x) * w * 0.25
        Q[..., 2] += np.abs(x) * w * 0.55                                              # barbs point up
        return Q

    def skin(c):
        x, v = c.q[:, 0], c.q[:, 1]
        k = np.abs(((v * 9 - 3.0 * np.abs(x)) % 1) - 0.5) * 2
        d = plain(c, mix(np.tile(rgb("#a7b0b4"), (c.n, 1)), np.tile(rgb("#e9ebe6"), (c.n, 1)), smooth(k * 1.3)), 0.9, edge="#ffffff", edgy=0.4)
        return lay(d, light(*BLUE, by=lambda c: 0.35 + 0 * x)(c), (v > 0.90 * v.max()).astype(np.float32))
    out.append(sheet(vane, (6, 12), (44, 120), 0.022, skin).on("quill").set(name="vane", ghost=True, dens=1.0))
    return out


def counting_house(textures=True):
    m = Model("counting_house", "humans")
    m.zoom = 1.0
    m.add(footing(), hall(m), book(m), ribbon(m), quill(m))
    at = (-1.30, 1.28, 2.95)
    pole = limb([(-1.30, 1.28, 0.1), (-1.30, 1.28, 1.6), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "root", 0.95, 0.27)
    m.add(pole.on("root").set(name="pole"), tip_.on("root").set(name="tip"), flag)
    counting_house_moves.clips(m, chain)
    m.build(textures)
    return m
