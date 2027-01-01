"""The Freight Car: a low waggon heaped with coffins under the owner's tarpaulin. The growth holds the heap together and has hung a
light on each corner, one for each of those who are not yet lying still: a lid claps, a hand feels for the edge."""
from blight_rails import *
from model import *

R = 0.36
AXLES = {"A": -1.62, "B": -0.80, "C": 0.80, "D": 1.62}
FLOOR, SIDE = 0.90, 1.32
# at, yaw, roll, length: the heap, from below
HEAP = [((-1.10, -0.42, FLOOR), 2, 0, 1.62), ((-1.08, 0.42, FLOOR), 177, 0, 1.58), ((0.62, -0.42, FLOOR), -3, 0, 1.66), ((0.66, 0.42, FLOOR), 182, 0, 1.60),
        ((-0.98, -0.28, FLOOR + 0.43), 4, 3, 1.40), ((-0.94, 0.30, FLOOR + 0.42), 176, -3, 1.36), ((-0.92, 0.02, FLOOR + 0.80), 3, 0, 1.50)]
LOOSE = (6, 4, 5, 2)                                  # of these each has bones of its own: box0 ..., its lid boxlid0 ...
OPEN = V(0.98, -0.14, FLOOR + 0.43)                  # the one with somebody at home
STANDING = V(1.52, 0.52, FLOOR)
CORNERS = [(2.02, 0.90, "L1"), (2.02, -0.90, "R1"), (-2.02, 0.90, "L2"), (-2.02, -0.90, "R2")]
POST = 2.16


def waggon():
    out = [box(4.36, 1.10, 0.24, 0.02, iron(rusty=0.6)).move(0, 0, 0.74).on("body").set(name="frame", dens=0.6)]
    out.append(box(4.20, 1.92, 0.08, 0.012, wood(wide=0.22, across=0)).move(0, 0, FLOOR - 0.04).on("body").set(name="floor", dens=0.5))
    boards = wood("#3b3138", "#211c24", wide=0.25, across=5)
    out += both(box(4.24, 0.09, 0.50, 0.018, boards).move(0, 0.95, 1.08).on("body").set(name="side", dens=0.9))
    for x in (-2.12, 2.12):
        out.append(box(0.09, 1.98, 0.50, 0.018, boards).move(x, 0, 1.08).on("body").set(name="end", dens=0.8))
    for x in (-1.45, -0.50, 0.50, 1.45):
        out += both(box(0.13, 0.07, 0.60, 0.012, iron(rusty=0.5)).move(x, 1.00, 1.05).on("body").set(name="stake", dens=0.6))
    out += both(box(4.30, 0.06, 0.08, 0.012, iron(rusty=0.3)).move(0, 1.00, SIDE + 0.01).on("body").set(name="rail", dens=0.5))
    for x in (-1.21, 1.21):
        out += both(box(1.26, 0.10, 0.17, 0.02, iron(rusty=0.45)).move(x, GAUGE + 0.20, FLANGE + R).on("body").set(name="bogie", dens=0.5))
    for n, x in AXLES.items():
        out += wheel(x, R, f"wheel{n}", False)
    return out + coupling(-2.40) + coupling(2.40, False)


def sleeper(l, k):
    """Who lies in it, in his linen: no higher than the lid is thick."""
    h = l * 0.19
    dark = coffin(l * 0.90, lambda c: plain(c, "#1b1420", 0.9, edgy=0.05), False)[0].scale(1, 1, 0.10).move(0, 0, h - 0.012)
    linen = lambda c: plain(c, mix(tile(c, "#a79f8e"), tile(c, "#6f685f"), step(0.25, 0.10, np.abs((c.P[:, 0] * 7 + 2 * c.P[:, 1]) % 1 - 0.5))), 0.9, edge="#d8d0bc", edgy=0.5)
    body = limb([(-l * 0.36, 0, h + 0.02), (-l * 0.10, 0, h + 0.03), (l * 0.12, 0, h + 0.035), (l * 0.24, 0, h + 0.02)], [(0.06, 0.035), (0.10, 0.045), (0.14, 0.050), (0.08, 0.035)], (7, 6), (28, 50), linen, up=(0, 0, 1))
    bone = lambda c: plain(c, mix(tile(c, "#b9b1a0"), tile(c, "#241a24"), step(0.030, 0.022, np.hypot(np.abs(c.q[:, 1]) - 0.032, c.q[:, 0] + 0.005)) * (c.N[:, 2] > 0.1)), 0.7, edge="#e0d8c6", edgy=0.5)
    skull = ball(0.085, 7, 26, bone).scale(1.1, 0.95, 0.60).move(l * 0.33, 0, h + 0.04)
    return [dark.set(name="dark", dens=0.3), body.set(name="linen", dens=0.7), skull.set(name="skull", dens=1.0)]


def heap():
    out = []
    tones = ("#7d6a58", "#5c4a42", "#85745f", "#6b574a")
    for i, (at, yaw, roll, l) in enumerate(HEAP):
        case, lid = turned(coffin(l, wood(tones[i % 4], wide=0.13, across=1)), at, yaw, 0, roll)
        if i not in LOOSE:
            out += [case.on("heap"), lid.on("heap")]
            continue
        k = LOOSE.index(i)
        out += [case.on(f"box{k}"), lid.on(f"boxlid{k}")] + [p.on(f"box{k}") for p in turned(sleeper(l, k), at, yaw, 0, roll)]
    # the open one: what is in it pushes at its lid
    l = 1.62
    case, lid = turned(coffin(l, wood("#94826b", "#5a4a40", wide=0.16, across=1)), OPEN, -7, 0, 3)
    out += [case.on("heap"), lid.on("lid")]
    dark = coffin(l * 0.88, lambda c: plain(c, "#1b1420", 0.9, edgy=0.05), False)
    out += [p.scale(1, 1, 0.3).on("heap").set(name="dark", dens=0.2) for p in turned(dark, OPEN + (0, 0, 0.235), -7, 0, 3)]
    fore = OPEN + (0.30, -0.16, 0.16)
    out.append(limb([fore, fore + (0.03, -0.05, 0.16), fore + (0.04, -0.08, 0.30)], [0.055, 0.045, 0.055], (6, 3), (20, 24), hide("#6f6a70", "#4b4650", "#8d868c", veins=0.0, rot=0.0, fold=0.2), up=(1, 0, 0)).on("hand").set(name="wrist", dens=0.8))
    for k, (dx, l_) in enumerate(((-0.09, 0.17), (-0.03, 0.21), (0.03, 0.21), (0.09, 0.17))):
        a = fore + V(0.04 + dx * 0.6, -0.08, 0.30)
        out.append(spur([a, a + (dx * 0.4, -0.04, l_ * 0.6), a + (dx * 0.6, -0.14, l_), a + (dx * 0.6, -0.24, l_ * 0.75)], [0.036, 0.031, 0.026, 0.006], fang(), (5, 3)).on("hand").set(name="finger", dens=0.8))
    # one stands in the corner, a bone cross on its lid
    bone = lambda c: plain(c, "#b9b1a0", 0.7, edge="#e0d8c6", edgy=0.6)
    cross = [box(0.62, 0.075, 0.05, 0.012, bone).move(0.10, 0, 0.38).set(name="cross", dens=0.8), box(0.075, 0.30, 0.05, 0.012, bone).move(0.24, 0, 0.38).set(name="cross", dens=0.8)]
    up = turned(coffin(1.50, wood("#5a463c", wide=0.13, across=1)) + cross, (0, 0, 0), 0, -90, 0)
    out += [p.rot("z", 200).rot("y", -6).move(STANDING[0] + 0.02, STANDING[1] - 0.04, STANDING[2] + 0.76).on("upright") for p in up]
    return out


def tarpaulin():
    """Thrown over the after part, roped down; a skull of a beast holds it on top."""
    top = FLOOR + 1.34

    def fn(u, v):
        s = (v - 0.5) * 2                                                                # over from his left side to his right
        a = np.abs(s)
        soft = lambda ys: sum(np.interp(np.abs(s + o), [0, 0.24, 0.50, 0.66, 1.0], ys) for o in (-0.15, -0.10, -0.05, 0, 0.05, 0.10, 0.15)) / 7
        y = -np.sign(s) * np.interp(a, [0, 0.24, 0.50, 0.66, 1.0], [0, 0.46, 0.88, 1.08, 1.12])
        z = soft([top + 0.13, top + 0.08, top - 0.30, SIDE + 0.16, 0.84])
        x = -0.04 - 2.02 * u + 0.05 * np.sin(s * 9)
        end = np.exp(-((u - 0.0) / 0.10) ** 2) + 0.7 * np.exp(-((u - 1.0) / 0.10) ** 2)
        low = 0.07 * end * (1 - a ** 2) + 0.05 * np.abs(((u * 4) % 1) * 2 - 1) * (a > 0.9)
        return np.stack([x, y, z - low + 0.05 * np.sin(u * 9 + 1) * (1 - a)], -1)

    def sign(c_, d):                                                                     # a coffin and a light over it
        x, z = c_.P[:, 0] + 1.05, c_.P[:, 2] - 1.58
        body = np.maximum(np.abs(x) - np.interp(z, [-0.24, 0.06, 0.20], [0.08, 0.15, 0.10]), np.abs(z + 0.02) - 0.22)
        k = step(0.012, -0.006, body) * (np.abs(c_.P[:, 1]) > 0.60)
        hole = step(0.055, 0.040, np.hypot(x, z - 0.06))
        k = k * (1 - hole)
        d["col"] = mix(d["col"], tile(c_, "#cfc3a4"), k)
        d["team"] = d["team"] * (1 - k)
        return d
    hem = lambda c_: step(0.98, 0.93, c_.P[:, 2] + 0.03 * np.sin(c_.P[:, 0] * 17))
    out = [sheet(fn, (10, 21), (90, 150), 0.08, dyed(hem, sign), bump=lambda u, v: 0.007 * np.sin(u * 27 + 2 * np.sin(v * 9))).on("tarp").set(name="tarpaulin", dens=1.0)]
    for u in (0.24, 0.74):
        P = np.array([fn(np.array(u), np.array(v)) for v in np.linspace(0.02, 0.98, 15)]) 
        N = np.array([(0, p[1] * 0.9, max(p[2] - 1.25, 0.02)) for p in P])
        out.append(strap(P + norm(N) * 0.022, N, 0.075, 0.030, lambda c: plain(c, mix(tile(c, "#8a7a62"), tile(c, "#55483c"), step(0.35, 0.15, np.abs((c.q[:, 0] * 7) % 1 - 0.5))), 0.9, edgy=0.5), lo=14, hi=90).on("tarp").set(name="rope", dens=0.6))
    return out


def growth_():
    """It has come up through the floor and holds on to everything."""
    out = []
    arms = [[(0.14, 0.92, 0.84), (0.22, 1.12, 1.24), (0.16, 0.86, 1.62), (0.30, 0.36, 1.76), (0.16, -0.20, 1.72), (0.34, -0.72, 1.44), (0.30, -1.06, 1.20), (0.40, -1.08, 0.90)],
            [(1.96, -0.60, 0.92), (2.24, -0.52, 1.30), (1.98, -0.30, 1.62), (1.60, 0.10, 1.66), (1.30, 0.46, 1.62), (1.20, 0.90, 1.44), (1.28, 1.08, 1.10)]]
    for P in arms:
        n = len(P)
        out.append(spur([V(*p) for p in P], [0.125 - 0.10 * (k / (n - 1)) ** 1.4 for k in range(n)], cane(3.0), (7, 3 * n), (24, 90)).on("heap").set(name="arm", dens=0.9))
    for at, d, l, r in (((1.84, -0.66, 1.28), (0.5, -0.4, 1), 0.58, 0.13), ((1.66, -0.70, 1.28), (-0.1, -0.5, 1), 0.44, 0.11), ((0.10, 0.84, 1.50), (-0.2, 0.7, 1), 0.46, 0.11), ((0.28, 0.98, 1.34), (0.4, 0.9, 0.8), 0.34, 0.09)):
        out.append(crystal(at, d, l, r, 6, 3, skin=growth(glow=0.5)).on("heap").set(name="crystal", dens=0.8))
    for x, y, n in CORNERS:
        o = V(np.sign(x), np.sign(y), 0) / 1.414
        a = V(x, y, 1.20)
        b = a + o * 0.30 + (0, 0, POST - 1.20 + 0.06)
        out.append(spur([a - (0, 0, 0.1), a + o * 0.05 + (0, 0, 0.42), a + o * 0.10 + (0, 0, 0.86), b, b + o * 0.05 - (0, 0, 0.10)], [0.095, 0.080, 0.065, 0.048, 0.024], cane(1.4), (6, 9)).on("heap").set(name="post", dens=0.7))
        e = b + o * 0.05 - (0, 0, 0.08)
        low = e - (0, 0, 0.38)
        out.append(tight(e, low + (0, 0, 0.09), 0.018, lambda c: plain(c, "#7a46c8", 0.5, edgy=0.4)).on(f"lamp{n}").set(name="thread", dens=0.3, ghost=True))
        out += lamp(low, 0.185, f"lamp{n}")
    return out


def hook(x, y):
    o = V(np.sign(x), np.sign(y), 0) / 1.414
    return V(x, y, 1.20) + o * 0.35 + (0, 0, POST - 1.22)


def freighter(textures=True):
    m = Model("freighter", "blight")
    b = m.bone
    b("body", (0, 0, 0.74))
    b("heap", (0, 0, FLOOR), "body")
    b("tarp", (-1.05, 0, 1.40), "heap")
    b("lid", tuple(OPEN + (-0.76, 0.10, 0.31)), "heap")
    for k, i in enumerate(LOOSE):
        at, yaw, _, l = HEAP[i]
        b(f"box{k}", tuple(V(*at) + (0, 0, 0.12)), "heap")
        b(f"boxlid{k}", tuple(V(*at) + (0, l * 0.19, l * 0.19)), f"box{k}")          # hinged on its left side
    b("hand", tuple(OPEN + (0.30, -0.16, 0.16)), "heap")
    b("upright", (1.70, 0.52, FLOOR), "heap")
    for x, y, n in CORNERS:
        b(f"lamp{n}", tuple(hook(x, y)), "heap")
    for n, x in AXLES.items():
        b(f"wheel{n}", (x, 0, FLANGE + R))
    m.add(waggon(), heap(), tarpaulin(), growth_())
    import freighter_moves
    freighter_moves.clips(m)
    m.build(textures)
    return m
