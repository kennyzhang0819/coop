"""The Dew Lens: a drop of the first dew, as large as a man, that never touches what carries it. A crescent of old wood
closes round it from behind; a wreath of thorns turns between them and gathers the light."""
from model import *
from paint import *
from plants_kit import *
from shapes import *

DROP = V(0.26, 0, 0.92)
SIZE = 0.48
WREATH = 0.64
TILT = norm(V(0.42, 0, 1.0))         # what the wreath turns about
THORNS = 9
CYAN = "#39c8ee"
ROOTS = [(-0.42, 0.10, 0.62, 0.40), (-0.30, -0.16, 0.60, 0.50), (-0.56, -0.06, 0.66, 0.34), (-0.12, 0.24, 0.58, 0.33)]
CURL = V(-0.98, 0, 0.98)


def crescent():
    """Two arms that sweep forward round the drop, and a keel under it."""
    l = []
    for q in (1, -1):
        arm = [(-0.52, 0, 0.92), (-0.50, q * 0.42, 0.96), (-0.10, q * 0.80, 1.00), (0.42, q * 0.86, 0.97), (0.86, q * 0.62, 0.93), (1.10, q * 0.30, 0.92)]
        l.append(Limb(arm, [0.20, 0.175, 0.150, 0.125, 0.090, 0.040], 0.022, 1.6 * q, 0.075))
        # a second strand wound over the first
        t = np.linspace(0, 0.78, 9)
        p = spline(np.array(arm, float), t)
        w = np.stack([np.zeros(9), np.cos(t * 13) * 0.10 * q, np.sin(t * 13) * 0.12], 1) * (1.15 - t)[:, None]
        l.append(Limb(p + w, [0.075, 0.07, 0.065, 0.06, 0.055, 0.05, 0.045, 0.035, 0.02], 0.010, 3, 0.045))
    l.append(Limb([(-0.50, 0, 0.88), (-0.34, 0, 0.56), (0.02, 0, 0.36), (0.42, 0, 0.36), (0.70, 0, 0.50)], [0.16, 0.115, 0.085, 0.060, 0.022], 0.018, 5, 0.055))
    l.append(Limb([(-0.50, 0, 0.96), (-0.38, 0, 1.28), (-0.10, 0, 1.47), (0.16, 0, 1.50)], [0.16, 0.105, 0.065, 0.020], 0.016, -5, 0.055))
    l.append(Limb([(-0.36, 0, 0.93), (-0.62, 0, 0.92), (-0.80, 0, 0.90)], [0.17, 0.19, 0.10], 0.024, 5, 0.065))
    seg = {"frame": ((-0.5, 0, 0.5), (-0.5, 0, 1.4), 0.5), "claw.L": ((0.45, 0.84, 0.97), (1.1, 0.30, 0.92), 0.0), "claw.R": ((0.45, -0.84, 0.97), (1.1, -0.30, 0.92), 0.0)}

    def bone(v):
        w = smooth((v[:, 0] - 0.12) / 0.4) * (np.abs(v[:, 1]) > 0.2)
        return {"frame": 1 - w, "claw.L": w * (v[:, 1] > 0), "claw.R": w * (v[:, 1] <= 0)}
    return grown(l, 3600, 0.03, 0.010, bark("#53351f", "#1a0d09", "#93683e", moss=0.35)).on(bone).set(name="crescent", dens=0.75, reach=0.06)


def spikes():
    out = []
    for q, s in ((1, "L"), (-1, "R")):
        out.append(thorn([(1.04, q * 0.36, 0.92), (1.20, q * 0.20, 0.92), (1.42, q * 0.10, 0.93)], 0.052, base=0.15).on(f"claw.{s}"))
        for x, y, d, r in ((0.40, 0.94, (-0.10, 0.24, 0.08), 0.050), (-0.34, 0.72, (-0.24, 0.20, 0.10), 0.055)):
            a = V(x, q * y, 0.98)
            d = V(d[0], q * d[1], d[2])
            out.append(thorn([a - d * 0.4, a + d * 0.55, a + d * 1.25 + (-0.03, 0, 0.03)], r, base=0.2).on(f"claw.{s}" if x > 0.3 else "frame"))
    out.append(thorn([(0.10, 0, 1.50), (0.24, 0, 1.49), (0.42, 0, 1.40)], 0.032, base=0.1).on("frame"))
    out.append(thorn([(0.62, 0, 0.46), (0.76, 0, 0.55), (0.88, 0, 0.72)], 0.032, base=0.1).on("frame"))
    out.append(thorn([(-0.36, 0, 1.28), (-0.52, 0, 1.42), (-0.74, 0, 1.46)], 0.055, base=0.2).on("frame"))
    return out


def dew(c):
    """Deep above, a pool of light below, and a flame that swims in it; all of it shines."""
    n = norm(c.P - DROP)
    a = np.arctan2(n[:, 1], n[:, 0])
    z = n[:, 2]
    swirl = noise(np.column_stack([np.cos(a + 2.2 * z) * 0.5, np.sin(a + 2.2 * z) * 0.5, z * 0.6]), 0.34, 3, 21)
    k = 0.50 - 0.36 * z + 0.60 * (swirl - 0.5)
    col = mix(np.tile(rgb("#0c3f97"), (c.n, 1)), np.tile(rgb("#1583d4"), (c.n, 1)), step(0.05, 0.45, k))
    col = mix(col, np.tile(rgb("#3fcdf0"), (c.n, 1)), step(0.42, 0.72, k))
    col = mix(col, np.tile(rgb("#d2fbff"), (c.n, 1)), step(0.72, 0.98, k))
    # the caustic: a bright arc low down, and thin lines of light
    arc = np.exp(-((z + 0.12 + 0.10 * np.sin(2 * a)) / 0.05) ** 2)
    line = step(0.86, 0.99, 1 - np.abs(swirl - 0.5) * 5)
    col = mix(col, np.tile(rgb("#c9f8ff"), (c.n, 1)), np.clip(arc * 0.6 + line * 0.35, 0, 1))
    # the flame seen through the top: a star of three petals
    d = np.arccos(np.clip(n @ norm(V(0.38, 0, 1)), -1, 1))
    f = np.cos(3 * np.arctan2(n[:, 1], n[:, 0] - 0.36))
    k = step(0.36, 0.08, d - 0.18 * f)
    col = mix(col, np.tile(rgb("#7fe9f5"), (c.n, 1)), step(0.62, 0.22, d) * 0.55)
    col = mix(col, np.tile(rgb("#ffe89a"), (c.n, 1)), k)
    # toward the beam's turquoise: blue is an owner's colour
    r, g, b = col.T
    col = mix(col, np.column_stack([r * 0.9, g + (b - g) * 0.62, b * 0.92]), np.clip((b - r) * 4, 0, 1))
    s = plain(c, col, 0.08, 0.0, 0.0, edgy=0.0, dirt=0.0)
    s["emit"][:] = 0.74
    return s


def drop():
    prof = [(-SIZE * 1.0 * math.cos(a), SIZE * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    p = lathe(prof, 20, 64, dew, bevel=0, axis="z").move(*DROP).on("drop").set(name="drop", dens=1.3, soft=80, alone=True)
    small = [ball(r, 7, 24, light("#8ff2ff", "#1fa8dc", 0.8)).move(*(DROP + V(*d))).on(f"bead{i}").set(alone=True) for i, (d, r) in enumerate((((0.52, 0.18, 0.20), 0.055), ((0.34, -0.41, 0.34), 0.040), ((0.62, -0.08, -0.12), 0.034)))]
    return [p] + small


def wreath():
    """A plaited ring that lies tilted, with thorns that look inward and dew at their roots."""
    X = norm(np.cross(V(0, 1, 0), TILT))
    Y = np.cross(TILT, X)
    ring = lambda a, r, h=0.0: DROP + (X * math.cos(a) + Y * math.sin(a)) * r + TILT * h
    out = []
    n = 27
    for k, (dr, col, pale) in enumerate(((0.0, "#a8743c", "#ecca8c"),)):
        P = np.array([ring(TAU * i / n, WREATH) for i in range(n)])
        O = np.array([X * math.cos(TAU * i / n) + Y * math.sin(TAU * i / n) for i in range(n)])

        def plait(c):
            u = c.q[:, 0]
            long = TAU * WREATH
            g = noise(np.column_stack([u * 0.12, c.q[:, 1], np.zeros(c.n)]), 0.012, 3, 5)
            e = np.abs(c.q[:, 1])
            rim, cut = step(0.046, 0.051, e), 1 - step(0.004, 0.009, np.abs(e - 0.041))
            col_ = mix(np.tile(rgb("#5f381d"), (c.n, 1)), np.tile(rgb("#96622f"), (c.n, 1)), g)
            col_ = mix(col_, np.tile(rgb("#dba95c"), (c.n, 1)), rim)
            d = plain(c, col_, 0.34, 0.1, 0.4, edge="#e8bd78", edgy=0.6, dirt=0.2)
            line = (1 - step(0.004, 0.009, e)) * step(0.25, 0.6, np.abs(np.sin(u / long * math.pi * THORNS)))
            d["h"] = 0.005 * rim - 0.005 * cut
            d["col"] = mix(d["col"], np.tile(rgb("#5fe0f5"), (c.n, 1)), line)
            d["emit"] = line * 0.9
            return d
        out.append(strap(P, O, 0.115, 0.040, plait, closed=True, lo=36, hi=180).set(name="ring", dens=1.0))
        out.append(strap(P, -O, 0.115, 0.030, plait, closed=True, lo=36, hi=180).set(name="ring inner", dens=0.8))
    for k in range(THORNS):
        a = TAU * k / THORNS
        out.append(leaf([ring(a, WREATH + 0.01), ring(a + 0.06, WREATH + 0.12, 0.02), ring(a + 0.30, WREATH + 0.21, 0.0)], 0.075, TILT, cup=0.4, keel=0.25, profile=[1.0, 0.95, 0.8, 0.6, 0.35, 0.0], thick=0.016, lo=(5, 4), puff=0,
                        hi=(32, 40), skin=heartwood("#c99a56", "#7a4a26", "#efd095", 0.012)).set(name="thorn"))
        if k % 3 == 0:
            out.append(ball(0.050, 7, 24, light("#7ff0ff", "#1fa8dc", 0.85)).move(*ring(a, WREATH, 0.055)))
    return [p.set(alone=True).on("wreath") for p in out]


def curl():
    """A fern's crozier for a tail: it lies half over, so that one sees it from above."""
    t = np.linspace(0, 1, 30)
    a = -0.55 * math.pi + t * TAU * 1.62
    r = 0.30 * (1 - t) ** 0.8 + 0.035
    lean = V(0, 0.80, 0.60)
    c = CURL + V(-0.02, 0, 0.0)
    path = [V(-0.62, 0, 0.88), V(-0.80, 0, 0.74)] + [c + V(math.cos(x), 0, 0) * q * 1.0 + lean * math.sin(x) * q for x, q in zip(a, r)]
    rad = [0.10, 0.105] + list(0.098 * (1 - t) ** 0.7 + 0.026)
    p = limb(path, rad, (8, 34), (40, 260), stem("#3f8a45", "#9ed35e", "#173f32", knots=0.075), up=(0, -0.6, 0.8)).on("tail").set(name="curl", soft=80, dens=1.0)
    out = [p]
    # leaflets on its back
    for i in range(3, 20, 2):
        x, q = a[i], r[i] + rad[i + 2] * 0.9
        o = V(math.cos(x), 0, 0) + lean * math.sin(x)
        b = c + V(math.cos(x), 0, 0) * q + lean * math.sin(x) * q
        d = V(-math.sin(x), 0, 0) + lean * math.cos(x)
        w = 0.20 * (1 - i / 26)
        out.append(leaf([b - o * 0.03, b + o * w * 0.6 + d * w * 0.25, b + o * w + d * w * 0.8], w * 0.30, np.cross(o, d) * -1, cup=0.5, keel=0.1, thick=0.008, lo=(3, 4), hi=(24, 28), veins=4, skin=leafy("#3d8f49", "#1a4a38")).on("tail"))
    return out


def fins():
    """The owner's leaves: two broad ones a side, swept back like wings."""
    out = []
    for q, s in ((1, "L"), (-1, "R")):
        out.append(leaf([(-0.18, q * 0.58, 1.10), (-0.36, q * 0.80, 1.22), (-0.62, q * 1.02, 1.18), (-0.94, q * 1.10, 1.02)], 0.215, [(0, 0, 1), (0, q * 0.15, 1), (-0.2, q * 0.3, 1), (-0.4, q * 0.4, 0.9)], cup=0.65, keel=0.14,
                        profile="broad", thick=0.024, lo=(7, 7), veins=7, puff=0.012, torn=(1, 4 / 6) if q < 0 else None, skin=leafy(team=1.0, rim=0.5)).on(f"fin.{s}").set(name="fin", dens=1.05))
        out.append(leaf([(-0.34, q * 0.36, 1.12), (-0.54, q * 0.50, 1.26), (-0.80, q * 0.60, 1.26), (-1.08, q * 0.58, 1.14)], 0.165, [(0, 0, 1), (0, 0, 1), (-0.3, 0, 1), (-0.5, 0, 0.9)], cup=0.65, keel=0.14,
                        profile="broad", thick=0.022, lo=(5, 7), veins=7, puff=0.010, skin=leafy(team=1.0, rim=0.5)).on(f"fin.{s}").set(name="fin inner"))
        out.append(leaf([(-0.10, q * 0.72, 1.02), (-0.26, q * 0.96, 1.08), (-0.48, q * 1.12, 1.00), (-0.74, q * 1.16, 0.84)], 0.170, [(0, 0, 1), (0, q * 0.4, 1), (0, q * 0.6, 0.9), (-0.2, q * 0.8, 0.7)], cup=0.6, keel=0.12,
                        profile="broad", thick=0.018, lo=(5, 6), veins=7, puff=0.010, skin=leafy()).on(f"fin.{s}").set(name="fin under"))
    return out


def roots():
    out = []
    for i, (x, y, z, long) in enumerate(ROOTS):
        end = V(x - 0.06, y * 1.5, z - long)
        a = V(x, y, z + 0.10)
        out.append(vine([a, a * 0.6 + end * 0.4 + (0.05, 0, 0), a * 0.25 + end * 0.75 + (-0.03, 0.02, 0), end], 0.052, 0.018, lambda c: bark("#6b4529")(_ropes(c)), lo=(6, 7)).on(f"root{i}").set(dens=0.8))
        out.append(ball(0.050, 7, 24, sappy()).scale(0.85, 0.85, 1.35).move(*(end - (0, 0, 0.045))).on(f"root{i}").set(dens=1.2))
    return out


def _ropes(c):
    """What `bark` reads, for a plain tube."""
    c.q = np.column_stack([np.abs(np.sin(c.q[:, 2] * TAU * 2 + c.q[:, 0] * 14)) ** 0.6, c.q[:, 0], np.zeros(c.n)])
    return c


def dew_lens(textures=True, build=True):
    m = Model("dew_lens", "plants", ground=False)
    m.bone("frame", (-0.10, 0, 0.92))
    m.bone("drop", DROP, "frame")
    for i, d in enumerate(((0.46, 0.16, 0.18), (0.30, -0.36, 0.30), (0.56, -0.08, -0.12))):
        m.bone(f"bead{i}", DROP, "drop")
    m.bone("wreath", DROP, "frame")
    m.bone("claw.L", (0.22, 0.86, 0.98), "frame")
    m.bone("fin.L", (-0.22, 0.46, 1.06), "frame")
    m.bone("tail", (-0.62, 0, 0.90), "frame")
    for i, (x, y, z, long) in enumerate(ROOTS):
        m.bone(f"root{i}", (x, y, z + 0.08), "frame")
    m.bone("tip", (1.20, 0, 0.92), "frame")
    m.add(crescent(), spikes(), drop(), wreath(), curl(), fins(), roots())
    import dew_lens_moves
    dew_lens_moves.clips(m)
    if build:
        m.build(textures)
    return m
