"""The Pollen Mother: a dandelion clock grown old and kind. Her white hair is the whole ball of seeds on their parachutes, a gown of
green bracts hangs under it, a round face of nut wood dozes in front. She blows, and the seeds go and fight for her. Silver white and
hop green; the hair ribbon with its bow is the owner's."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

C = V(-0.34, 0, 1.78)
CORE, BALL = 0.46, 1.08
K = 1.42                                            # how much larger the face is than it was drawn
WHITE, WHITE_SHADE, SILVER = "#cdd0cb", "#8f9c98", "#e9ebe4"
HOP, HOP_DARK, HOP_PALE = "#55803a", "#28472f", "#9dbb62"
NUT, NUT_DARK, NUT_PALE = "#96765a", "#4f372f", "#c9ab84"
LIGHT, LIGHT_CORE = "#b6ff7a", "#fbffe9"
LOOK = norm(V(0.86, 0, 0.42))                       # where the face turns, a little up: one sees her from above
FACE = V(0.64, 0, 1.66)
BAND, OFF = norm(V(0.72, 0, 0.42)), 0.24            # the ribbon's plane
SECTORS, SEEDS, GOWN = 10, 8, 7
NECK = V(0.30, 0, 1.20)
SHO, ELB, WRI = V(0.42, 0.27, 1.20), V(0.62, 0.68, 0.94), V(1.10, 0.50, 1.00)


def _sphere(n, turn=0.0):
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    a = i * math.pi * (1 + 5 ** 0.5) + turn
    r = np.sqrt(1 - z * z)
    return np.stack([np.cos(a) * r, np.sin(a) * r, z], 1)


def places():
    """Where the seeds stand: everywhere but before the face, under the ribbon and where the gown begins."""
    out = []
    for n in _sphere(128):
        if n @ norm(FACE - C) > 0.735 or abs((n @ BAND) * BALL - OFF) < 0.145 or n[2] < -0.80:
            continue
        out.append(n)
    return out


def sectors():
    return [n for n in _sphere(SECTORS + 2, 0.6) if n[2] > -0.85][:SECTORS]


def shared():
    """Which seeds go to war, and to which lock of the hair the others belong."""
    P, S = places(), sectors()
    war = sorted(range(len(P)), key=lambda i: -(P[i] @ norm(V(0.45, 0, 0.75))))[:4 * SEEDS:4]
    war = war[:SEEDS]
    return P, [f"seed{war.index(i)}" if i in war else f"lock{int(np.argmax([P[i] @ s for s in S]))}" for i in range(len(P))]


def frame_of(n):
    x = norm(np.cross(n, V(0.2, 0.9, 0.3) if abs(n[1]) < 0.8 else V(1, 0, 0.2)))
    return x, np.cross(n, x)


def hair():
    out = []
    P, B = shared()
    for i, (n, bone) in enumerate(zip(P, B)):
        x, y = frame_of(n)
        r = 0.225 * (1 + 0.14 * math.sin(i * 2.3))
        o = C + n * BALL * (1 + 0.035 * math.sin(i * 5.1))

        def star(u, v, o=o, n=n, x=x, y=y, r=r, i=i):
            k = 1 - np.abs(2 * v - 1)                        # middle, rim, middle again below
            ray = np.abs(((u * 11) % 1.0) * 2 - 1)            # 1 at a point, 0 between two
            R = k * r * (0.80 + 0.20 * ray)
            a = TAU * u + i
            h = 0.090 * k ** 2 - 0.022 * (v > 0.5) * (1 - k)
            return o + x * (np.cos(a) * R)[..., None] + y * (np.sin(a) * R)[..., None] + n * h[..., None]

        def down(c, o=o, n=n, r=r):
            d = c.P - o
            h = d @ n
            e = d - h[:, None] * n
            far = np.linalg.norm(e, axis=1) / r
            a = np.arctan2(e @ frame_of(n)[1], e @ frame_of(n)[0])
            s = np.abs(np.sin(a * 16))
            g = mix(tile(c, WHITE_SHADE), tile(c, WHITE), step(0.12, 0.45, far))
            g = mix(g, tile(c, WHITE_SHADE), step(0.45, 0.20, s) * step(0.10, 0.25, far) * step(0.92, 0.70, far) * 0.75)
            g = mix(g, tile(c, SILVER), np.maximum(step(0.70, 0.90, s), step(0.72, 0.86, far)) * step(0.25, 0.5, far))
            g = mix(g, tile(c, "#6f6a5c"), step(0.09, 0.05, far))
            return plain(c, np.where((c.N @ n < 0)[:, None], g * 0.72, g), 0.8, edge=SILVER, edgy=0.3)
        out.append(loft(star, (22, 3), (132, 17), down, caps=(False, False)).on(bone).set(name="down", dens=0.8, alone=True, ghost=True))
        out.append(limb([C + n * (CORE - 0.04), C + n * (CORE + BALL) * 0.5, o], [0.030, 0.014, 0.011], (3, 2), (10, 24), lambda c: plain(c, mix(tile(c, NUT_DARK), tile(c, "#b9c4a4"), step(0.10, 0.20, c.q[:, 0])), 0.8, edgy=0.0)).on(bone).set(name="stalk", dens=0.35, alone=True, ghost=True))
    dots = _sphere(90)

    def pin(c):
        d = (c.P - C) / np.linalg.norm(c.P - C, axis=1)[:, None]
        g = np.arccos(np.clip(d @ dots.T, -1, 1)).min(1)
        a = mix(tile(c, HOP_DARK), tile(c, HOP), step(0.11, 0.15, g))
        return plain(c, a, 0.8, edgy=0.0)
    out.append(ball(CORE, 12, 64, pin).move(*C).on("head").set(name="core", dens=0.7))
    return out


def ribbon():
    """The owner's: round her hair, and a bow on top of it."""
    Y = V(0, 1, 0)
    U = np.cross(Y, BAND)
    U = U if U[2] > 0 else -U
    R = math.sqrt((BALL + 0.0) ** 2 - OFF ** 2)
    a = TAU * np.arange(20) / 20
    O = np.stack([Y * math.cos(t) + U * math.sin(t) for t in a])

    def cloth(c):
        g = 0.56 + 0.10 * hand(c.P, 0.3, 2) - 0.14 * step(0.088, 0.096, np.abs(c.q[:, 1]))
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.9, edgy=0.3, team=np.ones(c.n, np.float32))

    def loop(c, info):
        t, s, w = where_on(c, info)
        g = 0.62 - 0.22 * step(0.25, 0.05, t) + 0.10 * step(-0.1, 0.1, c.q[:, 0])
        g = np.where(c.q[:, 2] < -0.5, g * 0.6, g)
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.9, edgy=0.4, team=np.ones(c.n, np.float32))
    out = [strap(C + BAND * OFF + O * R, O, 0.23, 0.05, cloth, closed=True, lo=20, hi=120).on("ribbon").set(name="ribbon", dens=0.9, alone=True)]
    t = math.radians(66)
    n = norm(Y * math.cos(t) + U * math.sin(t))
    k = C + BAND * OFF + n * (R + 0.05)
    s = np.cross(BAND, n)
    for q in (1, -1):
        p = [k, k + s * 0.20 * q + n * 0.15, k + s * 0.43 * q + n * 0.17, k + s * 0.56 * q + n * 0.03]
        out.append(leaf(p, 0.165, [n, n, n, norm(n + s * q)], cup=0.35, keel=0.0, profile=[0.25, 0.62, 0.92, 1.0, 0.88, 0.5], thick=0.05, lo=(5, 6), puff=0, skin=loop).on(f"bow{0 if q > 0 else 1}").set(name="bow", dens=0.9, alone=True))
    out.append(ball(0.082, 7, 24, cloth).move(*(k + n * 0.03)).on("ribbon").set(name="knot", dens=0.8, alone=True))
    return out


def face():
    F, Y = LOOK, V(0, 1, 0)
    U = np.cross(F, Y)
    U = U if U[2] > 0 else -U
    at = lambda f, y, u: FACE + (F * f + Y * y + U * u) * K

    def nut(c):
        p = (c.P - FACE) / K
        u, y = p @ U, p[:, 1]
        a = mix(tile(c, NUT_DARK), tile(c, NUT), step(-0.55, -0.15, c.N @ F + 0.25 * hand(c.P, 0.15, 3)))
        a = mix(a, tile(c, NUT_PALE), step(0.72, 0.86, c.N @ F + 0.18 * u + 0.1 * hand(c.P, 0.2, 5)) * 0.8)
        for q in (1, -1):       # the lines of somebody who laughed a lot
            r = np.hypot(y - q * 0.155, u + 0.02)
            line = np.minimum.reduce([np.abs(r - 0.155), np.abs(r - 0.185) + 0.004]) + 9 * (y * q < 0.19)
            a = mix(a, tile(c, NUT_DARK), step(0.013, 0.006, line) * 0.7)
        smile = np.abs((u + 0.205) - 2.1 * y ** 2) + 9 * (np.abs(y) > 0.115)
        a = mix(a, tile(c, NUT_DARK), step(0.020, 0.011, smile))
        return plain(c, a, 0.6, edge=NUT_PALE, edgy=0.3)
    l = [Limb([at(-0.06, 0, 0.14), at(0.0, 0, -0.02)], [0.383, 0.426], 0.0, 0, 0.1), Limb([at(0.02, 0, -0.16), at(0.02, 0, -0.24)], [0.284, 0.199], 0.0, 0, 0.1),
         Limb([at(0.14, 0.13, -0.10), at(0.13, 0.17, -0.09)], [0.177, 0.156], 0.0, 0, 0.1), Limb([at(0.14, -0.13, -0.10), at(0.13, -0.17, -0.09)], [0.177, 0.156], 0.0, 0, 0.1),
         Limb([at(0.26, 0, 0.02), at(0.315, 0, -0.06)], [0.071, 0.102], 0.0, 0, 0.05)]
    out = [grown(l, 1100, 0.050, 0.0135, nut).on("face").set(name="face", dens=1.6, reach=0.04)]
    eye = ball(0.072 * K, 9, 30, amber(LIGHT_CORE, LIGHT, by=lambda c: 0.9 - 7 * np.abs((c.P - at(0, 0, 0.055)) @ U) / K)).move(*at(0.225, 0.118, 0.055)).on("face").set(name="eye", dens=1.3)
    lid = ball(0.088 * K, 9, 30, lambda c: plain(c, mix(tile(c, NUT), tile(c, NUT_DARK), step(0.02, -0.01, (c.P - at(0.222, 0.118, 0.055)) @ U)), 0.7, edge=NUT_PALE, edgy=0.4)).scale(1, 1, 1).move(*at(0.215, 0.118, 0.066)).on("lid.L").set(name="lid", dens=1.0)
    # only the upper half of the lid is there
    for m_ in (lid.lo, lid.hi):
        h = (m_.v - at(0.215, 0.118, 0.066)) @ U
        m_.v = m_.v - np.outer(np.minimum(h + 0.017, 0), U)
    out += both(eye, lid)
    for q in (1, -1):           # brows of down, a white chin
        for k in range(3):
            o = at(0.235, q * (0.075 + 0.055 * k), 0.165 - 0.012 * k)
            d = norm(F * 0.5 + Y * q * (0.35 + 0.35 * k) + U * (0.75 - 0.25 * k))
            out.append(leaf([o, o + d * 0.09, o + d * 0.21], 0.054, [F] * 3, cup=0.5, keel=0.1, profile="broad", thick=0.012, lo=(3, 3), puff=0, hi=(16, 24), skin=blade(WHITE, WHITE_SHADE, SILVER, veins=0)).on("brow.L" if q > 0 else "brow.R").set(name="brow", dens=0.9))
    out.append(ball(0.040 * K, 7, 24, lambda c: plain(c, tile(c, "#2a1712"), 0.8, edgy=0.0)).move(*at(0.225, 0, -0.200)).on("mouth").set(name="mouth", dens=0.9))
    return out


def gown():
    out = []
    for k in range(GOWN):
        a = TAU * (k + 0.5) / GOWN
        d = V(math.cos(a), math.sin(a), 0)
        o = NECK + d * 0.20 + V(0, 0, 0.06)
        l = 1.0 + 0.16 * (k % 2)
        p = [o, o + d * 0.25 - (0, 0, 0.16 * l), o + d * 0.42 - (0, 0, 0.50 * l), o + d * 0.66 - (0, 0, 0.84 * l)]
        up = [norm(d + (0, 0, 1)), norm(d + (0, 0, 0.5)), norm(d + (0, 0, 0.1)), norm(d + (0, 0, 0.5))]
        out.append(leaf(p, 0.26, up, cup=0.55, keel=0.12, profile=[0.50, 0.80, 1.0, 1.0, 0.86, 0.60, 0.0], thick=0.026, lo=(5, 8), puff=0, veins=6, tooth=0.10, hi=(56, 90), skin=blade(HOP, HOP_DARK, HOP_PALE, veins=0.5, rim=0.5, lit=1 if k % 2 else -1)).on(chain([f"gown{k}", f"gownb{k}"], [p[0], p[1] * 0.5 + p[2] * 0.5, p[3]])).set(name="gown", dens=0.9))
    s = [C + (0.15, 0, -0.10), NECK - (0, 0, 0.12), NECK - (0, 0, 0.64), V(0.10, 0, 0.04)]
    out.append(limb(s, [0.24, 0.20, 0.10, 0.0], (8, 9), (32, 100), spike("#a9b27c", HOP_DARK, 0.28)).on(chain(["body", "stem", "stemb"], [s[0], s[1], s[2], s[3]])).set(name="stem", dens=0.7))
    return out


def arms():
    out = [limb([SHO - (0, 0.10, 0), SHO * 0.5 + ELB * 0.5 + (0, 0.04, 0.02), ELB, ELB * 0.5 + WRI * 0.5 + (0, 0.02, -0.01), WRI], [0.075, 0.058, 0.050, 0.045, 0.040], (6, 9), (24, 90), spike("#a9b27c", HOP_DARK, 0.15)).on(chain(["arm.L", "fore.L"], [SHO, ELB, WRI])).set(name="arm", dens=0.8)]
    # sleeves: the jagged leaves of the plant
    for bone, a, b, w, l in (("arm.L", SHO + (-0.02, 0.02, 0.05), ELB, 0.155, 0.62), ("fore.L", ELB + (0, 0, 0.03), WRI, 0.130, 0.58)):
        d = norm(b - a)
        p = [a, a + d * l * 0.35 + (0, 0, 0.05), a + d * l * 0.72 + (0, 0.02, 0.03), a + d * l + (0, 0.05, -0.05)]
        out.append(leaf(p, w, [V(-0.1, 0.25, 1)] * 4, cup=0.7, keel=0.14, profile="broad", thick=0.018, lo=(4, 8), puff=0, veins=5, tooth=0.34, hi=(48, 80), skin=blade(HOP, HOP_DARK, HOP_PALE, veins=0.3, rim=0.5)).on(bone).set(name="sleeve", dens=0.9))
    w = norm(WRI - ELB)
    for k, y in enumerate((-0.07, 0.0, 0.07)):
        d = norm(w + V(0, y * 5, 0.05))
        out.append(limb([WRI - w * 0.02, WRI + d * 0.10 + (0, 0, 0.02), WRI + d * 0.20 - (0, 0, 0.02)], [0.036, 0.030, 0.006], (5, 4), (16, 28), spike("#c4c796", HOP_DARK, 0.1)).on("hand.L").set(name="finger", dens=0.9))
    return both(*out)


def pollen_mother(textures=True):
    m = Model("pollen_mother", "plants", ground=False)
    m.hinges = {}
    m.bone("body", NECK)
    m.bone("head", (0.05, 0, 1.50), "body")
    m.bone("face", FACE - LOOK * 0.15, "head")
    U = np.cross(LOOK, V(0, 1, 0))
    U = U if U[2] > 0 else -U
    for q, s in ((1, "L"), (-1, "R")):
        m.bone(f"brow.{s}", FACE + (LOOK * 0.22 + V(0, 0.12 * q, 0) + U * 0.15) * K, "face")
    m.bone("lid.L", FACE + (LOOK * 0.215 + V(0, 0.118, 0) + U * 0.066) * K, "face")
    m.bone("mouth", FACE + (LOOK * 0.225 - U * 0.20) * K, "face")
    for k, n in enumerate(sectors()):
        m.bone(f"lock{k}", C + n * CORE * 0.9, "head")
    P, B = shared()
    m.ways = {f"lock{k}": tuple(n) for k, n in enumerate(sectors())}
    for n, b in zip(P, B):
        if b.startswith("seed"):
            m.bone(b, C + n * CORE * 0.9, "head")
            m.ways[b] = tuple(n)
    Y = V(0, 1, 0)
    W = np.cross(Y, BAND)
    W = W if W[2] > 0 else -W
    t = math.radians(66)
    n = norm(Y * math.cos(t) + W * math.sin(t))
    k = C + BAND * OFF + n * (math.sqrt(BALL ** 2 - OFF ** 2) + 0.05)
    m.bone("ribbon", C, "head")
    for i in (0, 1):
        m.bone(f"bow{i}", k, "ribbon")
    m.hinges["bow"] = tuple(BAND)
    for k in range(GOWN):
        a = TAU * (k + 0.5) / GOWN
        d = V(math.cos(a), math.sin(a), 0)
        l = 1.0 + 0.16 * (k % 2)
        o = NECK + d * 0.20 + V(0, 0, 0.06)
        m.bone(f"gown{k}", o, "body")
        m.bone(f"gownb{k}", o + d * 0.295 - V(0, 0, 0.34 * l), f"gown{k}")
        m.hinges[f"gown{k}"] = (-d[1], d[0], 0)
    m.bone("stem", NECK - (0, 0, 0.12), "body")
    m.bone("stemb", NECK - (0, 0, 0.64), "stem")
    m.bone("arm.L", SHO, "body")
    m.bone("fore.L", ELB, "arm.L")
    m.bone("hand.L", WRI, "fore.L")
    m.bone("tip", FACE + LOOK * 0.5 - U * 0.15, "face")
    m.add(hair(), ribbon(), face(), gown(), arms())
    import pollen_mother_motion
    pollen_mother_motion.clips(m)
    m.build(textures)
    return m
