"""The Tooth Row: a giant took them out for the night and was buried without them. They lie on their doily on his night table, two rows on
brass springs, and chatter; whoever comes by on foot is bitten from afar. All above the table turns (bone `head`). The owner's is the doily."""
from fort_bits import *

Z = 0.46                                      # where the lower row lies
HINGE = V(-0.40, 0, Z + 0.34)
N = 11


def gum(c):
    n = c.noise(0.20, 2, 5)
    return plain(c, mix(tile(c, "#4c2a3c"), tile(c, "#744558"), step(0.25, 0.65, n * 0.6 + 0.35 * c.N[:, 2] + 0.2)), 0.35, edge="#c98d9e", edgy=0.7)


def enamel(c):
    n = c.noise(0.16, 2, 9)
    z = np.abs(c.P[:, 2] - c.P[:, 2].mean()) / max(np.ptp(c.P[:, 2]), 1e-6)
    return plain(c, mix(tile(c, "#b09a72"), tile(c, "#e6dcc2"), step(0.15, 0.55, n * 0.5 + 0.45)) * (1.0 - 0.12 * z)[:, None], 0.35, edge="#fffaf0", edgy=0.9)


def arch(a, k=1.0):
    """The bow they stand on, degrees from the front."""
    q = math.radians(a)
    return V(0.02 + 0.70 * k * math.cos(q) * (1.0 if abs(a) < 90 else 0.75), 0.74 * k * math.sin(q), 0)


def row(up):
    """One set. up: the upper one, which hangs over the lower and looks down."""
    s = -1 if up else 1
    b = "upper" if up else "lower"
    z = Z + (0.58 if up else 0.0)
    out = []
    path = [arch(a) + (0, 0, z) for a in np.linspace(-140, 140, 15)]
    out.append(limb(path, [(0.135, 0.125)] * 15, (7, 14), (32, 160), gum, up=(0, 0, 1)).on(b).set(name="gum", soft=75, reach=0.05, dens=1.0))

    def plate_(u, v):                         # the vault that lay on his palate, or under his tongue
        a = np.radians(-136 + 272 * u)
        r = 1 - v
        x = 0.02 + 0.70 * r * np.cos(a) * np.where(np.abs(a) < math.pi / 2, 1.0, 0.75)
        return np.stack([x, 0.74 * r * np.sin(a), z - s * (0.06 + 0.17 * np.sin(v * math.pi / 2)) if up else z - 0.05 + 0 * v], -1)
    out.append(sheet(plate_ if up else (lambda u, v: plate_(1 - u, v)), (14, 4), (90, 30), 0.03, gum).on(b).set(name="plate", dens=0.7))
    for i in range(N):
        a = -106 + 212 * i / (N - 1)
        if (up and i == 8) or (not up and i == 2):
            continue                          # one each is missing
        o = arch(a, 1.02)
        d = norm(V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        t = V(-d[1], d[0], 0)
        far = abs(i - (N - 1) / 2)
        long = (0.37, 0.35, 0.47, 0.30, 0.25, 0.22)[int(far)] * (1.0 if up else 0.90)
        w = (0.088, 0.082, 0.075, 0.088, 0.095, 0.100)[int(far)]
        deep = 0.060 if far < 3 else 0.085
        tip = 0.35 if int(far) == 2 else 0.86
        root = o + (0, 0, z + s * 0.07)
        pts = [root + t * p * w * 0.86 + d * q * deep for p in (-1, 1) for q in (-1, 1)]
        pts += [root + t * p * w + d * q * deep + V(0, 0, s * long * 0.55) for p in (-1, 1) for q in (-1, 1)]
        pts += [root + t * p * w * tip + d * q * deep * 0.5 + V(0, 0, s * long) for p in (-1, 1) for q in (-1, 1)]
        gold = (up and i == 4)
        out.append(block(pts, 0.022, bronze([], col="#a8782c", light="#e2b452") if gold else enamel).on(b).set(name="tooth", dens=1.2, soft=40))
    return out


def table():
    out = [mound(0.98, "ground", 0.13, tris=220)]
    out.append(lathe([(0.0, 0.0), (0.0, 0.66), (0.10, 0.70), (0.20, 0.64), (0.24, 0.80), (0.31, 0.82), (0.33, 0.78), (0.33, 0.0)], 14, 70, rubble, 0.016, "z").on("ground").set(name="table", dens=0.7))

    def doily(u, v):
        a = TAU * u
        r = (0.98 + 0.035 * np.sign(np.sin(a * 9)) * np.abs(np.sin(a * 9)) ** 0.5) * (0.05 + 0.95 * v)
        over = np.maximum(r - 0.80, 0)
        return np.stack([(r - over * 0.55) * np.cos(a), (r - over * 0.55) * np.sin(a), 0.350 - over * 0.95], -1)

    def lace(c, d):
        r = np.hypot(c.P[:, 0], c.P[:, 1]) + np.maximum(0.34 - c.P[:, 2], 0) * 0.6
        a = np.arctan2(c.P[:, 1], c.P[:, 0])
        hole = step(0.030, 0.022, np.hypot((((a / TAU * 24) % 1) - 0.5) * TAU / 24 * r, r - 0.87))
        d["col"] = mix(d["col"], tile(c, "#2d2833"), hole)
        d["team"] = d["team"] * (1 - hole)
        return d
    out.append(sheet(lambda u, v: doily(1 - u, v), (20, 4), (140, 50), 0.016, dyed(more=lace)).on("ground").set(name="doily", dens=0.8))
    # his glass stands beside it, and has been dry for long
    return out


def springs():
    out = []
    for s in (1, -1):
        pts = []
        for i in range(25):                   # brass, three turns, at the back corners
            t = i / 24
            a = TAU * 3 * t
            pts.append((HINGE[0] + 0.055 * math.cos(a), s * 0.47 + 0.055 * math.sin(a), Z + 0.06 + 0.46 * t))
        out.append(limb(pts, [0.020] * 25, (4, 24), (12, 150), brass(), up=(0, 0, 1)).on("spring").set(name="spring", dens=0.7))
    light_ = lambda c: ember("#fdeaff", "#8a35ee", 1.0, by=lambda c_: step(0.42, 0.05, np.hypot(c_.P[:, 0] - 0.05, c_.P[:, 1])))(c)
    out.append(lathe([(0.0, 0.0), (0.0, 0.40), (0.06, 0.36), (0.09, 0.0)], 12, 50, light_, 0.01, "z").move(0.02, 0, Z - 0.03).on("throat").set(name="throat", dens=0.8, ghost=True))
    return out


def tooth_row(textures=True):
    m = Model("tooth_row", "blight", size=512)
    b = m.bone
    b("ground", (0, 0, 0))
    b("head", (0, 0, 0.35))
    b("jaw", (0, 0, 0.35), "head")
    b("lower", (0, 0, Z), "jaw")
    b("upper", tuple(HINGE), "jaw")
    b("spring", tuple(HINGE + (0, 0, -0.30)), "jaw")
    b("throat", (0.02, 0, Z), "lower")
    b("tip", (0.80, 0, Z + 0.3), "jaw")
    m.add(table(), row(False), row(True), springs())
    clips(m)
    m.build(textures)
    return m


def clips(m):
    OPEN = -37.0                              # of the upper row, so that one sees them from above

    def pose(p, a):
        """a: how far it stands open, 1 as it waits, 0 shut."""
        p.turn("upper", y=OPEN * a + 3)
        p.size("throat", (1, 1, 0.3 + 0.7 * min(max(a, 0), 1)))
        p.size("spring", (1, 1, 1 + 0.25 * a)).turn("spring", y=OPEN * 0.4 * a)

    def idle(p, t):
        """It waits with its mouth open, and now and then it is cold."""
        chat = ease(t, (0.44, 0), (0.48, 1), (0.66, 1), (0.70, 0))
        q = abs(math.sin(math.pi * t * 6.0 * 9))
        pose(p, (1 + 0.05 * wave(t, 2)) * (1 - chat) + chat * (0.10 + 0.30 * q))
        p.move("jaw", 0.0, 0.0, 0.02 * chat * q)
        p.turn("jaw", z=5 * wave(t, 1) + 7 * ease(t, (0.48, 0), (0.66, 1), (0.9, 0)) * 1.0, y=1.5 * wave(t, 2, 0.2))

    def attack(p, t):
        """0.5 s: a leap, shut at 0.10, open again. It runs on into itself."""
        s = t * 0.5
        a = ease(s, (0, 1), (0.04, 1.35), (0.10, 0.0, "in"), (0.20, 0.0), (0.38, 1.05, "out"), (0.5, 1))
        pose(p, a)
        out = ease(s, (0, 0), (0.10, 1, "in"), (0.16, 0.9), (0.40, 0))
        p.move("jaw", 0.24 * out, 0, 0.13 * math.sin(math.pi * min(s / 0.20, 1)))
        p.turn("jaw", y=-10 * ease(s, (0, 0), (0.05, 1, "out"), (0.10, -0.9, "in"), (0.34, 0)))
        j = settle(s, 0.10, 1, 9, 12) if s > 0.10 else 0
        p.turn("upper", y=-2 * j)

    def death(p, t):
        """It bites once more, on nothing, and the springs let go: the upper row flies, comes down and laughs on alone for a moment."""
        s = t * 2.2
        pose(p, ease(s, (0, 1), (0.16, 1.4, "out"), (0.26, 0, "in"), (0.34, 0.3)))
        p.move("jaw", 0, 0, 0.10 * ease(s, (0.1, 0), (0.2, 1), (0.3, 0)) - 0.10 * ease(s, (0.5, 0), (1.0, 1, "in")))
        p.turn("jaw", x=12 * ease(s, (0.5, 0), (1.0, 1, "in")), y=5 * ease(s, (0.5, 0), (1.0, 1)))
        if s > 0.34:
            fly(p, "upper", s, 0.34, tuple(HINGE), (1.3, -1.5, 3.2), (30, 330, 40), 0.36)
        p.size("spring", (1, 1, ease(s, (0.34, 1.1), (0.40, 1.7, "out"), (0.50, 0.5), (0.58, 1.0), (0.66, 0.7), (0.74, 0.8))))
        lie = ease(s, (1.35, 0), (1.45, 1), (1.85, 1), (1.95, 0))
        p.turn("lower", y=-5 * lie * abs(math.sin(s * 26)))

    def rise(p, t):
        k = ease(t, (0, 0.05), (0.3, 1.0, "out"))
        p.size("ground", (k, k, max(0.05, ease(t, (0, 0.05), (0.5, 1.05, "out"), (0.6, 1)))))
        climbs(p, t, "head", 1.5, 2, 0.45)
        pose(p, ease(t, (0.5, 0.0), (0.92, 0.0), (0.97, 1.3, "out"), (1, 1)))
    m.clip("idle", 6.0, idle, True)
    m.clip("attack", 0.5, attack, False, hit=0.1)
    m.clip("rise", 2.0, rise, False)
    m.clip("death", 2.2, death, False)
