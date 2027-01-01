"""The Elder Bloom: two old ones who became one, nearly all light. A column of rose light stands in a cage of black wood that ends in
trailing roots; a carved mask with a beard looks out of a mane of magnolia petals; great hands hang by light alone; the owner's
leaves lie over the shoulders like a mantle, and loose petals circle it."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

BARK, BARK_DARK, BARK_PALE = "#30241f", "#150f0f", "#6e5a4a"
PINK, PINK_CORE = "#ff4fa2", "#fff2f8"
HEAD = V(0.30, 0, 1.96)
MANE, ORBIT, ROOTS = 9, 6, 7
SHO, ELB, WRI = V(0.02, 0.66, 1.62), V(-0.02, 0.98, 1.18), V(0.46, 0.92, 0.94)
Rm = V(1, -1, 1)
FINGERS = [(V(0.06, -0.24, 0.05), 0.42), (V(0.18, -0.06, 0.02), 0.50), (V(0.14, 0.16, 0.0), 0.46), (V(-0.10, -0.24, -0.04), 0.32)]


def light(c):
    """Like water one looks into: bands that run upward, white in the middle."""
    a = np.arctan2(c.P[:, 1], c.P[:, 0])
    w = np.sin(3 * a + c.P[:, 2] * 7 + 5 * hand(c.P, 0.35, 12))
    d = plain(c, mix(mix(tile(c, "#c02878"), tile(c, PINK), step(-0.75, -0.55, w)), tile(c, PINK_CORE), step(0.45, 0.65, w)), 0.5, edgy=0.0)
    d["emit"][:] = 1.0
    return d


def cracked():
    """Black bark with rose light in its cracks."""
    skin = wood(BARK, BARK_DARK, BARK_PALE)

    def fn(c):
        d = skin(c)
        g = step(0.30, 0.20, c.q[:, 0] + 0.10 * hand(c.P, 0.3, 17)) * step(-0.28, -0.14, hand(c.P, 0.5, 41))
        d["emit"] = g
        d["col"] = mix(d["col"], mix(tile(c, PINK), tile(c, PINK_CORE), step(0.16, 0.04, c.q[:, 0])), g)
        return d
    return fn


def body():
    core = lathe([(0.10, 0.0), (0.30, 0.055), (0.60, 0.135), (0.95, 0.215), (1.20, 0.295), (1.42, 0.325), (1.62, 0.270), (1.80, 0.150), (1.86, 0.0)], 12, 96, light, bevel=0.0, axis="z").move(-0.03, 0, 0).set(soft=80).on(chain(["body", "chest"], [V(0, 0, 0.7), V(0, 0, 1.2), V(0, 0, 1.7)])).set(name="light", dens=0.9, alone=True)
    l = [Limb([V(-0.02, -0.66, 1.64), V(-0.10, -0.30, 1.76), V(-0.10, 0.30, 1.76), V(-0.02, 0.66, 1.64)], [0.17, 0.155, 0.155, 0.17], 0.018, 1, 0.10),
         *[Limb([V(-0.22, 0.20 * q, 1.74), V(-0.33, 0.24 * q, 1.40), V(-0.25, 0.15 * q, 1.00), V(-0.16, 0.08 * q, 0.70)], [0.115, 0.085, 0.075, 0.075], 0.014, 1, 0.07) for q in (1, -1)],
         Limb([V(-0.10, 0, 1.76), V(0.12, 0, 1.88)], [0.15, 0.12], 0.01, 1, 0.08)]
    for q in (1, -1):
        for z, w, f in ((1.52, 0.42, 0.30), (1.28, 0.38, 0.34), (1.05, 0.29, 0.25)):
            l.append(Limb([V(-0.30, 0.20 * q, z + 0.06), V(-0.14, w * q, z + 0.05), V(0.16, (w - 0.02) * q, z - 0.02), V(f + 0.06, 0.13 * q, z - 0.13)], [0.075, 0.075, 0.062, 0.030], 0.010, 1, 0.055))
    # a knot of wood for a waist
    l += [Limb([V(math.cos(a) * 0.17 - 0.04, math.sin(a) * 0.17, 0.80 + 0.03 * math.sin(3 * a)) for a in np.linspace(0, TAU, 7)], [0.075] * 7, 0.010, 2, 0.05)]
    cage = grown(l, 3600, 0.030, 0.0125, cracked()).on(chain(["body", "chest"], [V(0, 0, 0.7), V(0, 0, 1.0), V(0, 0, 1.7)])).set(name="cage", dens=0.9, reach=0.06)
    return [core, cage]


def roots():
    out = []
    for k in range(ROOTS):
        a = TAU * (k + 0.5) / ROOTS
        d = V(math.cos(a), math.sin(a), 0)
        t = V(-d[1], d[0], 0)
        l = 1 + 0.18 * math.cos(a + math.pi)
        o = V(-0.04, 0, 0.84) + d * 0.15
        p = [o, o + d * 0.17 * l - (0, 0, 0.18) + t * 0.05, o + d * 0.31 * l - (0, 0, 0.45) + t * 0.15, o + d * 0.50 * l - (0, 0, 0.82) + t * 0.20]
        mid = p[1] * 0.4 + p[2] * 0.6
        out.append(limb(p, [0.095, 0.085, 0.060, 0.012], (7, 10), (30, 120), spike("#6b5646", BARK_DARK, 0.62)).on(chain([f"root{k}", f"rootb{k}"], [p[0], mid, p[3]])).set(name="root", dens=0.8))
    return out


def head():
    H = HEAD
    F = norm(V(0.90, 0, 0.44))              # it looks a little up: one sees it from above
    U = norm(V(0, 0, 1) - F * F[2])
    Y = V(0, 1, 0)
    out = []
    for k in range(MANE):
        a = TAU * (k + 0.5) / MANE + math.pi / 2
        d = Y * math.cos(a) + U * math.sin(a)
        top = 0.5 + 0.5 * math.sin(a)
        long = 0.46 + 0.20 * top
        o = H - F * 0.06
        p = [o + d * 0.10, o + d * (0.12 + long * 0.35) - F * 0.03, o + d * (0.12 + long * 0.72) - F * 0.09, o + d * (0.12 + long) - F * 0.02]
        out.append(leaf(p, 0.185 + 0.035 * top, [F - d * 0.2] * 4, cup=-0.45, keel=0.10, profile="broad", thick=0.030, lo=(6, 6), puff=0, veins=5, hi=(56, 76), skin=blade("#cdb4bc", "#b5427e", "#efe6e4", veins=0.35, rim=0.5, root=0.9, lit=1 if k % 2 else -1)).on(f"mane{k}").set(name="mane", dens=1.0))
    # the mask: a shield of pale wood with a brow, a nose and a beard of roots

    def face(c, info):
        d = husk("#9c7c6a", "#54393f", "#dcc4a4", line=0.016)(c, info)
        y = np.abs(c.P[:, 1])
        h = (c.P - H) @ U
        slit = np.maximum(np.abs(h - 0.035 - 0.30 * (y - 0.085)) / 0.030, np.abs(y - 0.092) / 0.058)
        e = step(1.05, 0.85, slit) * (c.q[:, 2] > -0.5)
        shade = step(1.9, 1.2, slit) * (1 - e)
        d["col"] = mix(d["col"], tile(c, "#2a1a24"), shade)
        d["col"] = mix(d["col"], mix(tile(c, PINK), tile(c, PINK_CORE), step(0.75, 0.45, slit)), e)
        d["emit"] = e
        return d
    p = [H + U * 0.24 + F * 0.03, H + U * 0.10 + F * 0.13, H - U * 0.08 + F * 0.15, H - U * 0.27 + F * 0.07]
    out.append(leaf(p, 0.185, [F] * 4, cup=0.55, keel=0.20, profile=[0.55, 0.86, 1.0, 0.94, 0.72, 0.40, 0.12], thick=0.05, lo=(8, 8), puff=0, hi=(90, 110), skin=face).on("head").set(name="mask", dens=2.2))
    for q in (1, -1):
        out.append(limb([H + Y * q * 0.015 + U * 0.085 + F * 0.175, H + Y * q * 0.10 + U * 0.120 + F * 0.155, H + Y * q * 0.20 + U * 0.21 + F * 0.09], [0.030, 0.034, 0.0], (6, 5), (24, 40), spike(BARK_PALE, BARK, 0.15)).on("head").set(name="brow", dens=1.3))
    for k, (y, l) in enumerate(((0.0, 0.46), (0.075, 0.34), (-0.075, 0.36))):
        o = H - U * 0.19 + F * 0.10 + Y * y
        out.append(limb([o, o - V(0, 0, 0.45) * l + F * 0.05 + Y * y * 0.4, o - V(0, 0, 1) * l + Y * y * 0.9], [0.050, 0.038, 0.0], (6, 6), (20, 50), spike("#dccfc4", "#7d6554", 0.35)).on("beard").set(name="beard", dens=0.9))
    return out


def arm():
    """Shoulder, a light where the elbow should be, a forearm like a club, and a hand of roots round another light."""
    lit = amber(PINK_CORE, PINK, by=lambda c: 0.5 + 0.6 * c.N[:, 2])
    out = [grown([Limb([SHO, SHO * 0.55 + ELB * 0.45 + (0, 0.05, 0), ELB + (0, -0.02, 0.10)], [0.16, 0.125, 0.065], 0.014, 1, 0.08)], 420, 0.03, 0.012, cracked()).on("arm.L").set(name="arm", dens=0.8, alone=True)]
    out.append(ball(0.090, 9, 32, lit).move(*ELB).on("fore.L").set(name="elbow", dens=0.9, alone=True))
    w = norm(WRI - ELB)
    l = [Limb([ELB + w * 0.10, ELB * 0.5 + WRI * 0.5 + (0, 0.02, 0.0), WRI], [0.075, 0.155, 0.135], 0.016, 1, 0.08)]
    out.append(grown(l, 480, 0.03, 0.012, cracked()).on("fore.L").set(name="forearm", dens=0.9, alone=True))
    h = [Limb([WRI, WRI + w * 0.14], [0.13, 0.12], 0.014, 1, 0.08)]
    for o, n in FINGERS:
        a = WRI + w * 0.10 + o * 0.7
        d = norm(w + o * 1.2)
        h.append(Limb([a, a + d * n * 0.45 + (0, 0, 0.05), a + d * n * 0.80 - (0, 0, 0.05), a + d * n * 0.95 - (0, 0, 0.20)], [0.074, 0.058, 0.044, 0.010], 0.008, 1, 0.035))
    out.append(grown(h, 820, 0.022, 0.0105, cracked()).on(chain(["hand.L", "claw.L"], [WRI, WRI + w * 0.26, WRI + w * 0.6])).set(name="hand", dens=0.9, alone=True))
    return both(*out)


def orb():
    """The light it gathers and throws; the two who become one begin as it."""
    return [ball(0.17, 10, 40, amber(PINK_CORE, PINK, by=lambda c: 0.62 + 0.5 * np.sin(6 * c.N[:, 0] + 5 * hand(c.P, 0.15, 3)))).move(0.62, 0, 1.25).on("orb").set(name="orb", dens=0.9, alone=True, ghost=True)]


def mantle():
    """The owner's: three great leaves on each shoulder, two long ones down the back, one before."""
    out = []
    rows = []
    for q in (1, -1):
        for i, (way, l, w, x) in enumerate((((0.55, 0.85 * q, 0.16), 0.66, 0.235, 0.10), ((-0.20, 1.0 * q, 0.34), 0.80, 0.27, -0.06), ((-0.85, 0.62 * q, 0.22), 0.78, 0.25, -0.18))):
            rows.append(((x, 0.34 * q, 1.84), way, l, w, V(0, 0, 1) + V(*way) * 0.15, blade(team=1.0, rim=0.8, lit=q if i % 2 else -q), f"cape{i}.{'L' if q > 0 else 'R'}", 0.34))
    out += fronds(rows, "mantle", 1.0, cup=0.5)
    for k, (y, z) in enumerate(((0.27, 1.62), (-0.27, 1.58))):
        o = V(-0.42, y, z)
        p = [o, o + (-0.14, y * 0.3, -0.30), o + (-0.22, y * 0.9, -0.70), o + (-0.40, y * 1.3, -1.08)]
        out.append(leaf(p, 0.21, [V(-1, y * 1.6, 0.25)] * 4, cup=0.5, keel=0.14, profile="broad", thick=0.022, lo=(5, 8), puff=0, veins=7, skin=blade(team=1.0, rim=0.8, lit=1 if k else -1)).on(chain([f"tail{k}", f"tailb{k}"], [p[0], p[2], p[3]])).set(name="train", dens=0.9))
    return out


def loose():
    out = []
    for k in range(ORBIT):
        a = TAU * k / ORBIT
        d, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        o = V(0, 0, 1.0 + 0.16 * (-1) ** k) + d * 0.98
        out.append(leaf([o - t * 0.13, o - t * 0.02 + d * 0.02, o + t * 0.13], 0.075, [norm(d + V(0, 0, 0.9))] * 3, cup=0.6, keel=0.1, profile="petal", thick=0.016, lo=(4, 4), puff=0, hi=(24, 30), skin=blade("#d8a5bb", "#c2487f", "#efe6e4", veins=0, rim=0.6)).on(f"loose{k}").set(name="loose petal", dens=0.7, alone=True, ghost=True))
    return out


def elder_bloom(textures=True):
    m = Model("elder_bloom", "plants")
    m.hinges = {}
    m.bone("body", (-0.04, 0, 0.80))
    m.bone("chest", (-0.05, 0, 1.20), "body")
    m.bone("head", HEAD - (0.14, 0, 0.06), "chest")
    F = norm(V(0.90, 0, 0.44))
    U = norm(V(0, 0, 1) - F * F[2])
    for k in range(MANE):
        a = TAU * (k + 0.5) / MANE + math.pi / 2
        d = V(0, 1, 0) * math.cos(a) + U * math.sin(a)
        m.bone(f"mane{k}", HEAD - F * 0.06 + d * 0.10, "head")
        m.hinges[f"mane{k}"] = np.cross(d, F)       # + folds it over the face
    m.bone("beard", HEAD - U * 0.19 + F * 0.10, "head")
    m.bone("arm.L", SHO, "chest")
    m.bone("fore.L", ELB, "arm.L")
    m.bone("hand.L", WRI, "fore.L")
    w = norm(WRI - ELB)
    m.bone("claw.L", WRI + w * 0.26, "hand.L")
    for q, s in ((1, "L"), (-1, "R")):
        for i, x in enumerate((0.10, -0.06, -0.18)):
            m.bone(f"cape{i}.{s}", (x, 0.34 * q, 1.84), "chest")
    for k, (y, z) in enumerate(((0.27, 1.62), (-0.27, 1.58))):
        m.bone(f"tail{k}", (-0.42, y, z), "chest")
        m.bone(f"tailb{k}", (-0.64, y * 1.9, z - 0.70), f"tail{k}")
    for k in range(ROOTS):
        a = TAU * (k + 0.5) / ROOTS
        d = V(math.cos(a), math.sin(a), 0)
        t = V(-d[1], d[0], 0)
        l = 1 + 0.18 * math.cos(a + math.pi)
        o = V(-0.04, 0, 0.84) + d * 0.15
        p1, p2 = o + d * 0.17 * l - (0, 0, 0.18) + t * 0.05, o + d * 0.31 * l - (0, 0, 0.45) + t * 0.15
        m.bone(f"root{k}", o, "body")
        m.bone(f"rootb{k}", p1 * 0.4 + p2 * 0.6, f"root{k}")
    for k in range(ORBIT):
        a = TAU * k / ORBIT
        m.bone(f"loose{k}", V(0, 0, 1.0 + 0.16 * (-1) ** k) + V(math.cos(a), math.sin(a), 0) * 0.98)
    m.bone("orb", (0.62, 0, 1.25))
    m.bone("tip", (0.95, 0, 1.25), "chest")
    m.add(body(), roots(), head(), arm(), mantle(), loose(), orb())
    import elder_bloom_motion
    elder_bloom_motion.clips(m)
    m.build(textures)
    return m
