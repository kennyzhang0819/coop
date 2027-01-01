"""The Canopy Ark: a whale that a banyan has grown into, or the other way round. A hull of silvered driftwood with pleats at its throat,
a wood on its back whose every fifth leaf is white, as the handkerchief tree has them, flukes of leaves, lit knots along its flanks, which shoot; the owner's are the two great
leaves it rows with. It carries a wood, hides who is under it, and sings to call the others home."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain, cushion

DRIFT, DRIFT_DARK, DRIFT_PALE = "#6f665c", "#37302f", "#a79c88"
BELLY, BELLY_DARK = "#c6b99e", "#7d6d5d"
EMER, EMER_DARK, EMER_PALE = "#2b6350", "#163533", "#639a72"
CROWNS = [("#2b6350", "#163533", "#5d9a78"), ("#3a7050", "#1b3d34", "#86ab74"), ("#235a56", "#12302f", "#4f938a"), ("#4a7a4e", "#22432f", "#93b377"), ("#37704f", "#1a3c33", "#7fa873")]
BRACT, BRACT_SHADE, BRACT_LIT = "#d2ccb9", "#8f9a82", "#efeadb"      # the handkerchief tree: its white leaves are its flowers
JADE, JADE_CORE = "#8dffc0", "#f6fff6"
X = np.linspace(2.45, -2.35, 11)
WIDE = [0.05, 0.43, 0.64, 0.75, 0.77, 0.71, 0.58, 0.41, 0.26, 0.155, 0.10]
OVER = [0.05, 0.27, 0.41, 0.49, 0.52, 0.50, 0.42, 0.31, 0.21, 0.135, 0.085]
UNDER = [0.05, 0.25, 0.41, 0.53, 0.57, 0.53, 0.43, 0.31, 0.21, 0.13, 0.08]
MID = [1.04, 1.05, 1.06, 1.07, 1.08, 1.10, 1.14, 1.19, 1.24, 1.28, 1.30]
EYE = V(1.36, 0.665, 1.10)
TREES = [("tree0", V(-0.05, 0.05, 2.20), 0.74, 0.46), ("tree1", V(0.62, 0.24, 1.96), 0.50, 0.32), ("tree2", V(-0.78, -0.22, 2.00), 0.56, 0.34),
         ("tree3", V(0.50, -0.40, 1.86), 0.40, 0.26), ("tree4", V(-0.62, 0.42, 1.82), 0.40, 0.26)]
KNOTS = [(0.72, 1.06), (0.10, 1.10), (-0.52, 1.12)]
JAW = V(1.18, 0, 0.84)


def at(v, rows):
    return np.interp(v, np.linspace(0, 1, len(rows)), rows)


def hull_fn(u, v):
    a = TAU * u
    s, c = np.sin(a), np.cos(a)
    w, o, b, z = (spline(np.array(r, float), v)[..., 0] for r in (WIDE, OVER, UNDER, MID))
    x = X[0] + (X[-1] - X[0]) * v
    y = np.sign(s) * np.abs(s) ** 0.90 * w
    h = np.where(c > 0, o, b) * np.sign(c) * np.abs(c) ** 0.90
    return np.stack([x, y, z + h], -1)


def spine():
    return chain(["head", "body", "tail0", "tail1", "tail2"], [V(2.4, 0, 1), V(0.95, 0, 1), V(-0.70, 0, 1), V(-1.30, 0, 1.1), V(-1.85, 0, 1.2), V(-2.4, 0, 1.3)])


def hull():
    def pleat(u, v):
        """Cut deep along the throat, shallow like bark above."""
        c = np.cos(TAU * u)
        a = np.abs(np.sin(TAU * u * 15))
        low = step(0.05, -0.25, c) * step(0.62, 0.45, v)
        top = np.abs(np.sin(TAU * u * 9 + 1.8 * np.sin(v * 9) + 2.2 * v)) ** 0.7
        return 0.030 * (a - 0.6) * low + 0.022 * (top - 0.6) * (1 - low) * step(0.0, 0.06, v)

    def skin(c):
        p = c.P
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        v = (X[0] - x) / (X[0] - X[-1])
        mid = at(v, MID)
        h = (z - mid) / np.where(z > mid, at(v, OVER), at(v, UNDER))
        n = hand(p, 0.45, 3)
        side = np.arctan2(y, z - mid)
        grain = np.sin(side * 9 + 1.8 * np.sin(v * 9) + 2.2 * v * TAU / 2 + 2.5 * n)
        a = mix(tile(c, DRIFT), tile(c, DRIFT_DARK), step(-0.35, -0.75, grain))
        a = mix(a, tile(c, DRIFT_PALE), step(0.62, 0.85, grain) * step(-0.2, 0.3, h + 0.3 * n))
        moss = step(0.62, 0.76, h + 0.55 * n) * step(0.24, 0.34, v) * step(0.80, 0.60, v)
        a = mix(a, mix(tile(c, EMER_DARK), tile(c, "#4c7a55"), step(-0.1, 0.3, n)), moss * 0.9)
        # the pale belly and its pleats
        low = step(-0.10, -0.26, h + 0.16 * n - 0.20 * step(0.60, 0.75, v)) * step(0.86, 0.70, v)
        cut = np.abs(np.sin(side * 15 / 1.0))
        b = mix(tile(c, BELLY_DARK), tile(c, BELLY), step(0.15, 0.45, cut))
        a = mix(a, b, low)
        # under the jaw it is the roof of a mouth, with the light of its song far in
        mouth = step(1.20, 1.27, x) * step(-0.34, -0.42, h)
        a = mix(a, mix(tile(c, "#33201c"), tile(c, "#6b4033"), step(0.3, 0.7, np.abs(np.sin(x * 24)))), mouth)
        # the eye: old, kind, lit from within
        d = np.hypot((x - EYE[0]) / 0.150, (z - EYE[2] - 0.10 * np.abs(x - EYE[0])) / 0.092)
        a = mix(a, tile(c, DRIFT_PALE), step(1.75, 1.45, d) * (np.abs(y) > 0.3))
        a = mix(a, tile(c, "#1d1a1b"), step(1.22, 1.05, d) * (np.abs(y) > 0.3))
        i = np.hypot(x - EYE[0], z - EYE[2] + 0.005) / 0.075
        lid = step(0.030, 0.018, z - EYE[2] - 0.020)
        lit = step(1.0, 0.86, i) * lid * (np.abs(y) > 0.3)
        pupil = step(0.42, 0.32, i) * lid * (np.abs(y) > 0.3)
        out = plain(c, a, 0.8, edge=DRIFT_PALE, edgy=0.45)
        out["col"] = mix(out["col"], mix(tile(c, JADE), tile(c, JADE_CORE), step(0.8, 0.5, i)), lit)
        out["col"] = mix(out["col"], tile(c, "#16211c"), pupil)
        glow = mouth * step(1.75, 1.30, x) * 0.9
        out["emit"] = np.maximum(lit * (1 - pupil), glow)
        out["col"] = mix(out["col"], mix(tile(c, JADE), tile(c, JADE_CORE), step(1.5, 1.3, x)), glow)
        return out
    out = [loft(hull_fn, (18, 17), (230, 210), skin, bump=pleat).on(spine()).set(name="hull", dens=1.0, soft=80, reach=0.08)]

    # the jaw: a scoop of its own, so that it can sing
    def under(c, info):
        t, s, w = where_on(c, info)
        cut = np.abs(np.sin(c.q[:, 0] * 30))
        b = mix(tile(c, BELLY_DARK), tile(c, BELLY), step(0.15, 0.45, cut))
        rim = step(0.055, 0.040, w - s * w)
        b = mix(b, tile(c, DRIFT), rim)
        b = np.where((c.q[:, 2] < -0.5)[:, None], tile(c, "#4e2f27"), b)
        return plain(c, b, 0.8, edge=DRIFT_PALE, edgy=0.4)
    p = [V(1.05, 0, 0.50), V(1.55, 0, 0.55), V(2.05, 0, 0.72), V(2.50, 0, 0.97)]
    out.append(leaf(p, 0.68, [V(0, 0, -1), V(0.1, 0, -1), V(0.4, 0, -1), V(0.7, 0, -0.8)], cup=0.86, keel=0.0, profile=[1.0, 1.0, 0.95, 0.82, 0.60, 0.30], thick=0.055, lo=(8, 7), puff=0, hi=(130, 90), skin=under).on("jaw").set(name="jaw", dens=1.1))
    for q in (1, -1):       # a heavy brow
        R = V(1, q, 1)
        out.append(limb([V(1.62, 0.48, 1.34) * R, V(1.44, 0.615, 1.315) * R, V(1.20, 0.69, 1.235) * R, V(1.00, 0.70, 1.10) * R], [0.030, 0.060, 0.062, 0.020], (6, 7), (22, 50), spike(DRIFT_PALE, DRIFT_DARK, 0.05)).on("head").set(name="brow", dens=1.0))
    return out


def knots():
    out = []
    for i, (x, z) in enumerate(KNOTS):
        v = (X[0] - x) / (X[0] - X[-1])
        y = float(at(v, WIDE)) * 0.985
        o = V(x, y, z)
        for a in range(5):          # a flower of bark round each
            b = TAU * a / 5 + 0.3
            d = V(math.cos(b), 0, math.sin(b))
            p = [o + d * 0.055 - (0, 0.02, 0), o + d * 0.125 + (0, 0.055, 0), o + d * 0.165 + (0, 0.115, 0)]
            out.append(leaf(p, 0.070, [norm(V(0, 1, 0) * 0.4 + d)] * 3, cup=0.5, keel=0.1, profile="broad", thick=0.022, lo=(3, 3), puff=0, hi=(24, 28), skin=husk(DRIFT, DRIFT_DARK, DRIFT_PALE, 0.014)).on(f"knot{i}.L").set(name="knot", dens=0.9))
        out.append(ball(0.088, 8, 28, amber(JADE_CORE, JADE, by=lambda c, o=o: 0.1 + 6 * (np.abs(c.P[:, 1]) - o[1]))).scale(1, 0.8, 1).move(*(o + (0, 0.035, 0))).on(f"lamp{i}.L").set(name="lamp", dens=0.9, alone=True))
    return both(*out)


def forest():
    out = []
    l = []
    for n, c, r, h in TREES:       # many trunks, as a banyan has
        for k in range(4 if r > 0.5 else 3):
            a = TAU * k / (4 if r > 0.5 else 3) + r * 7
            d = V(math.cos(a), math.sin(a), 0)
            foot = V(c[0] * 0.92, c[1] * 0.85, 0) + d * r * 0.36
            v = (X[0] - foot[0]) / (X[0] - X[-1])
            top = float(at(v, MID)) + float(at(v, OVER)) * math.sqrt(max(0.05, 1 - (foot[1] / float(at(v, WIDE))) ** 2))
            foot = V(foot[0], foot[1], top - 0.05)
            l.append(Limb([foot, foot * 0.45 + (c - (0, 0, 0.05)) * 0.55 + d * 0.06, c - (0, 0, 0.02) + d * r * 0.10], [0.085 * (0.6 + r), 0.055 * (0.6 + r), 0.045], 0.014, 2, 0.08))
    hang = chain(["body"], [V(1, 0, 1), V(-1, 0, 1)])
    out.append(grown(l, 1500, 0.040, 0.0135, wood(DRIFT, DRIFT_DARK, DRIFT_PALE, moss=0.4)).on("body").set(name="trunks", dens=0.6, reach=0.06))
    for i, (n, c, r, h) in enumerate(TREES):
        g = CROWNS[i]
        white = blade(BRACT, BRACT_SHADE, BRACT_LIT, veins=0.2, rim=0.5)
        skins = [blade(*g, veins=0.3, rim=0.4), blade(*g, veins=0.3, rim=0.4, lit=-1), white, blade(*g, veins=0.3, rim=0.5), blade(*g, veins=0.3, rim=0.3, lit=-1)]
        ps = cushion(np.asarray(c, float), r, h, int(26 * r / 0.5), rim=int(7 + 7 * r), leaf_=0.34, skins=skins, seed_=i + 3, tilt=(0.10 * c[0], 0.35 * c[1], 1), lo=(14, 6), under=g[1])
        out += [q.on(n).set(dens=0.9) for q in ps]
    return out


def fins():
    out = []
    # the owner's: two great leaves to row with
    for q, lit in ((1, 1), (-1, -1)):
        s = "L" if q > 0 else "R"
        R = V(1, q, 1)
        p = [V(0.86, 0.62, 0.86) * R, V(0.74, 1.10, 0.86) * R, V(0.34, 1.62, 0.82) * R, V(-0.28, 1.98, 0.74) * R]
        out.append(leaf(p, 0.36, [V(0.05, 0, 1), V(0, q * 0.05, 1), V(0, q * 0.08, 1), V(0, q * 0.1, 1)], cup=0.35, keel=0.10, profile=[0.30, 0.66, 0.92, 1.0, 0.92, 0.66, 0.0], thick=0.040, lo=(6, 9), puff=0, veins=8, hi=(80, 130), skin=blade(team=1.0, rim=0.8, lit=lit)).on(chain([f"fin.{s}", f"finb.{s}"], [p[0], p[1] * 0.35 + p[2] * 0.65, p[3]])).set(name="fin", dens=1.0))
        # a small green one behind it
        p = [V(-0.86, 0.50, 1.00) * R, V(-1.00, 0.78, 1.00) * R, V(-1.26, 1.02, 0.96) * R, V(-1.58, 1.14, 0.88) * R]
        out.append(leaf(p, 0.19, [V(0, 0, 1)] * 4, cup=0.35, keel=0.12, profile="broad", thick=0.030, lo=(5, 6), puff=0, veins=6, skin=blade(EMER, EMER_DARK, EMER_PALE, lit=-lit)).on(f"fin2.{s}").set(name="small fin", dens=0.8))
        # flukes
        for k, (a, l, w) in enumerate(((0.0, 1.02, 0.27), (0.34, 0.66, 0.17))):
            d = norm(V(-0.62 - a, q * (0.95 - a * 1.1), 0.05))
            o = V(-2.24, q * 0.05, 1.31)
            p = [o, o + d * l * 0.34 + (0.03, 0, 0.03), o + d * l * 0.72 + (-0.02, 0, 0.02), o + d * l + (-0.14, 0, -0.03)]
            out.append(leaf(p, w, [V(0, 0, 1)] * 4, cup=0.3, keel=0.12, profile="broad", thick=0.032, lo=(5, 7), puff=0, veins=7, skin=blade(EMER, EMER_DARK, EMER_PALE, lit=lit, rim=0.5)).on(f"fluke.{s}").set(name="fluke", dens=0.9))
    # air roots below
    for i, (x, y, long) in enumerate(((0.45, 0.34, 0.62), (0.10, -0.36, 0.74), (-0.42, 0.28, 0.80), (-0.75, -0.20, 0.66))):
        v = (X[0] - x) / (X[0] - X[-1])
        z = float(at(v, MID)) - float(at(v, UNDER)) * math.sqrt(1 - (y / float(at(v, WIDE))) ** 2) + 0.04
        o = V(x, y, z)
        p = [o, o + (-0.06, 0, -long * 0.33), o + (-0.03, y * 0.1, -long * 0.68), o + (-0.12, 0, -long)]
        p = [V(a[0], a[1], max(a[2], 0.02)) for a in p]
        out.append(limb(p, [0.050, 0.036, 0.028, 0.006], (5, 7), (18, 70), spike("#a8977c", DRIFT_DARK, 0.3)).on(chain([f"root{i}", f"rootb{i}"], [p[0], p[1] * 0.5 + p[2] * 0.5, p[3]])).set(name="air root", dens=0.5))
    return out


def canopy_ark(textures=True):
    m = Model("canopy_ark", "plants", ground=False)
    m.bone("body", (0, 0, 1.08))
    m.bone("head", (1.00, 0, 1.06), "body")
    m.bone("jaw", JAW, "head")
    m.bone("tail0", (-0.72, 0, 1.13), "body")
    m.bone("tail1", (-1.34, 0, 1.21), "tail0")
    m.bone("tail2", (-1.88, 0, 1.27), "tail1")
    for q, s in ((1, "L"), (-1, "R")):
        m.bone(f"fluke.{s}", (-2.24, 0.05 * q, 1.31), "tail2")
        m.bone(f"fin.{s}", (0.86, 0.62 * q, 0.86), "body")
        m.bone(f"finb.{s}", (0.48, 1.44 * q, 0.835), f"fin.{s}")
        m.bone(f"fin2.{s}", (-0.86, 0.50 * q, 1.00), "tail0")
    for i, (x, z) in enumerate(KNOTS):
        v = (X[0] - x) / (X[0] - X[-1])
        y = float(at(v, WIDE)) * 0.985
        m.bone(f"knot{i}.L", (x, y, z), "body")
        m.bone(f"lamp{i}.L", (x, y + 0.035, z), f"knot{i}.L")
    for n, c, r, h in TREES:
        m.bone(n, (c[0] * 0.95, c[1] * 0.85, c[2] - h * 0.9), "body")
    for i, (x, y, long) in enumerate(((0.45, 0.34, 0.62), (0.10, -0.36, 0.74), (-0.42, 0.28, 0.80), (-0.75, -0.20, 0.66))):
        v = (X[0] - x) / (X[0] - X[-1])
        z = float(at(v, MID)) - float(at(v, UNDER)) * math.sqrt(1 - (y / float(at(v, WIDE))) ** 2) + 0.04
        m.bone(f"root{i}", (x, y, z), "body")
        m.bone(f"rootb{i}", (x - 0.045, y * 1.05, max(z - long * 0.5, 0.06)), f"root{i}")
    m.bone("tip", (1.7, 0, 1.35), "head")
    m.add(hull(), knots(), forest(), fins())
    import canopy_ark_motion
    canopy_ark_motion.clips(m)
    m.build(textures)
    return m
