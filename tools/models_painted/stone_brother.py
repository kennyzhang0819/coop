"""The Stone Brothers, guards of a camp and nobody's: one standing stone that split down the middle, and both halves got up. Each is
broken on the side where the other belongs: there his arm is only three stones that the light in the break holds in the air, and the
ring cut into the old stone is half a ring. Near each other the light wakes, the runes burn and the loose arm closes; apart it
sinks and they are only stone. This is the one broken on his left; stone_brother_2 is his mirror image."""
from wild_brush import *
from model import *

CUT = 0.40                                            # where the stone split (y)
RING = V(0.0, CUT, 1.92)                              # the middle of the sign that was cut over both
SH, EL, FIST = V(-0.04, -1.02, 2.22), V(0.02, -1.42, 1.34), V(0.50, -1.34, 0.42)
STUBS = ((V(0.04, 0.82, 2.06), 0.27), (V(0.16, 1.06, 1.62), 0.22), (V(0.34, 1.12, 1.22), 0.20))
LEGS = {"A": -0.42, "B": 0.26}
HEAD = V(0.20, -0.20, 2.72)


def boulder(at, r, seed, n=15, skin=None, turn_=0.0, square=0.0, bevel=0.035):
    """A stone with broad faces. square: 0 a pebble, 1 nearly a block."""
    rnd = np.random.default_rng(seed)
    k = np.arange(n) + 0.5
    z = 1 - 2 * k / n
    a = math.pi * (1 + 5 ** 0.5) * k + rnd.uniform(-0.3, 0.3, n)
    P = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
    P *= rnd.uniform(0.90, 1.08, (n, 1))
    if square:
        P = P * (1 - square) + np.sign(P) * np.abs(P) ** 0.35 * square
    P = P * np.broadcast_to(np.asarray(r, float), (3,))
    c, s = math.cos(math.radians(turn_)), math.sin(math.radians(turn_))
    P = np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1) + at
    return block([tuple(p) for p in P], bevel, skin or rock())


def lights(c):
    """Veins of light in the break, as in a split geode."""
    n = np.abs(2 * c.noise(0.30, 3, 12) - 1)
    return step(0.13, 0.05, n)


def trunk():
    def skin(c):
        d = rock(0.42, runes=carved)(c)
        raw = step(0.80, 0.92, c.N[:, 1]) * step(CUT - 0.14, CUT - 0.06, c.P[:, 1])      # the fresh face of the break
        d["col"] = mix(d["col"], tile(c, "#9a948a") * (0.85 + 0.3 * c.noise(0.3, 2, 8))[:, None], raw)
        v = lights(c) * raw
        d["col"] = mix(d["col"], tile(c, "#c98a48"), v * 0.9)
        return d
    o = [(0.44, -0.74, 1.04), (0.46, CUT, 1.00), (-0.40, -0.70, 1.02), (-0.42, CUT, 1.06), (0.52, -0.92, 1.72), (0.54, CUT, 1.66), (-0.52, -0.94, 1.78), (-0.50, CUT, 1.74),
         (0.40, -0.72, 2.42), (0.42, CUT - 0.02, 2.30), (-0.42, -0.76, 2.58), (-0.40, CUT - 0.06, 2.72), (-0.05, CUT - 0.05, 2.86), (-0.10, -0.50, 2.78)]
    out = [block(o, 0.05, skin).on("chest").set(name="trunk", dens=1.1, reach=0.06)]
    for at, r, sd in (((-0.50, -0.30, 1.40), (0.32, 0.42, 0.36), 3), ((-0.44, 0.02, 2.16), (0.32, 0.34, 0.36), 5), ((0.30, -0.66, 1.16), (0.26, 0.28, 0.22), 7)):
        out.append(boulder(V(*at), r, sd, skin=rock(0.6)).on("chest").set(name="stone", dens=0.8))
    out.append(block([(0.36, -0.60, 0.70), (0.38, 0.38, 0.72), (-0.36, -0.58, 0.72), (-0.36, 0.38, 0.70), (0.42, -0.66, 1.06), (0.42, 0.40, 1.06), (-0.42, -0.62, 1.10), (-0.40, 0.42, 1.08)], 0.05, rock(0.2)).on("hips").set(name="hips", dens=0.8))
    # turf on top, where it stood in the rain for so long
    c = Clay()
    c.ball((-0.20, -0.42, 2.72), (0.40, 0.52, 0.17), "chest", 0.05)
    c.ball((-0.14, -0.92, 2.62), (0.42, 0.42, 0.18), "chest", 0.08)
    c.dent = lambda P: -0.06 * (noise(P, 0.24, 2, 9) - 0.5)
    out.append(mould(c, 320, 0.022, lambda c_: plain(c_, moss(c_, tile(c_, "#473f36"), step(0.0, 0.3, c_.N[:, 2])), 1.0, edge="#9aa070", edgy=0.45), reach=0.06).on("chest").set(name="turf", dens=0.8))
    for i, (x, y, l, lx, ly) in enumerate(((-0.28, -0.30, 0.50, -0.14, 0.10), (-0.34, -0.62, 0.58, -0.20, -0.12), (-0.10, -0.96, 0.42, 0.02, -0.16), (-0.24, -0.46, 0.66, -0.22, 0.02), (-0.40, -0.90, 0.40, -0.18, -0.10))):    # heather and grass
        p = V(x, y, 2.78)
        out.append(spur([p, p + (lx * 0.35, ly * 0.35, l * 0.55), p + (lx, ly, l)], [0.045, 0.050, 0.005], reed(l, "#8d9060", "#3e4630"), (4, 4), flat=0.45).on("grass").set(name="grass", dens=0.6))
    return out


def carved(c):
    """How far from the lines of the sign: half a ring, and three rays that run out of it."""
    y, z = c.P[:, 1] - RING[1], c.P[:, 2] - RING[2]
    r, a = np.hypot(y, z), np.degrees(np.arctan2(z, -y))                                     # 0 points away from the break
    e = np.abs(r - 0.40)
    for q in (-50, 0, 50):
        d = np.radians(a - q)
        e = np.minimum(e, np.maximum(np.abs(r * np.sin(d)), np.abs(r * np.cos(d) - 0.62) - 0.12))
    e = np.minimum(e, np.abs(r - 0.16))
    return np.where(c.P[:, 0] > 0.30, e, 9.0)


def front(y, z):
    """Where the front of the trunk is."""
    return 0.455 + 0.075 * np.interp(z, [1.0, 1.70, 2.40], [0, 1, -0.55])


def runes():
    """The same lines as light: small and deep in the stone till they wake."""
    fire = ember(*AMBER, 1.0, by=lambda c: 0.5 + 0.5 * c.N[:, 0])
    out = []
    ang = lambda a, r: (RING[1] - r * math.cos(math.radians(a)), RING[2] + r * math.sin(math.radians(a)))
    lines = [[ang(a, 0.40) for a in np.linspace(-86, 86, 9)], [ang(a, 0.16) for a in np.linspace(-80, 80, 5)]] + [[ang(a, r) for r in (0.50, 0.62, 0.74)] for a in (-50, 0, 50)]
    for l in lines:
        P = [V(front(y, z) + 0.012, y, z) for y, z in l]
        out.append(limb(P, [(0.030, 0.045)] * len(P), (5, 2 * len(P)), (10, 40), fire, up=(1, 0, 0)).on("runes").set(name="rune", dens=0.6, ghost=True))
    for dz in (-0.24, 0.0, 0.24):                                                          # and on the arm
        P = [V(0.0, 0, 0), V(0.0, 0.10, 0.07), V(0.0, 0.20, 0.0)]
        mid = (EL + FIST) / 2
        q = [mid + V(0.300, 0.02, 0.06) + V(-0.10 * dz, p[1] - 0.10, dz + p[2]) for p in P]
        out.append(limb(q, [(0.028, 0.045)] * 3, (5, 5), (10, 20), fire, up=(1, 0, 0)).on("runes2").set(name="rune", dens=0.5, ghost=True))
    core = ember(*AMBER, 1.0, by=lambda c: step(0.55, 0.05, np.hypot(c.P[:, 0], c.P[:, 2] - 1.95)))
    out.append(ball(0.40, 9, 24, core).scale(0.80, 0.30, 1.30).move(0.0, CUT - 0.02, 1.95).on("heart").set(name="heart", dens=0.8, ghost=True))      # what shines out of the break
    return out


def head():
    o = HEAD
    out = [block([(o[0] + x, o[1] + y, o[2] + z) for x, y, z in ((0.26, -0.24, -0.20), (0.26, 0.24, -0.20), (-0.34, -0.28, -0.24), (-0.34, 0.26, -0.24), (0.30, -0.28, 0.06), (0.30, 0.22, 0.06), (-0.36, -0.30, 0.16), (-0.34, 0.20, 0.10), (0.14, -0.24, 0.36), (0.14, 0.02, 0.32), (-0.26, -0.24, 0.44), (-0.24, 0.02, 0.36))], 0.04, rock(0.55)).on("head").set(name="head", dens=1.3)]
    out.append(block([(o[0] + x, o[1] + y, o[2] + z) for x, y, z in ((0.20, -0.33, 0.10), (0.20, 0.27, 0.08), (0.42, -0.26, 0.07), (0.42, 0.22, 0.05), (0.18, -0.32, 0.25), (0.18, 0.24, 0.21), (0.38, -0.24, 0.19), (0.38, 0.18, 0.16))], 0.03, rock(0.75)).on("head").set(name="brow", dens=1.2))
    out.append(block([(o[0] + x, o[1] + y - 0.02, o[2] + z) for x, y, z in ((0.26, -0.07, 0.08), (0.26, 0.07, 0.08), (0.44, -0.08, -0.13), (0.44, 0.08, -0.13), (0.26, -0.08, -0.14), (0.26, 0.08, -0.14))], 0.022, rock(0.0)).on("head").set(name="nose", dens=1.1))
    out.append(block([(o[0] + x, o[1] + y, o[2] + z) for x, y, z in ((0.04, -0.28, -0.20), (0.04, 0.26, -0.20), (0.40, -0.20, -0.20), (0.40, 0.18, -0.20), (0.0, -0.26, -0.40), (0.0, 0.22, -0.38), (0.36, -0.17, -0.38), (0.36, 0.14, -0.36))], 0.035, rock(0.25)).on("jaw").set(name="jaw", dens=1.1))
    for y in (-0.155, 0.115):
        out.append(box(0.10, 0.125, 0.065, 0.014, ember("#ffe9b8", "#ff8a2c", 1.0, by=lambda c: step(0.1, 0.8, c.N[:, 0]))).move(o[0] + 0.275, o[1] + y, o[2] + 0.015).on("head").set(name="eye", dens=1.3))
    for y, l in ((-0.16, 0.34), (-0.04, 0.46), (0.08, 0.30)):                               # a beard of moss
        a = o + V(0.28, y, -0.34)
        out.append(spur([a, a + (0.05, 0, -l * 0.45), a + (0.0, 0, -l)], [0.055, 0.062, 0.006], wet_moss(l), (4, 5)).on("beard").set(name="beard", dens=0.8))
    return out


def limbs():
    out = []
    # the arm that is whole: too long for him, he walks on it
    out.append(boulder(SH + V(0, -0.06, 0.06), (0.46, 0.44, 0.42), 11, 17, rock(0.75)).on("arm").set(name="shoulder", dens=1.0))
    mid = (SH + EL) / 2
    out.append(boulder(mid + V(0.0, -0.02, -0.08), (0.27, 0.27, 0.44), 13, 15, rock(0.25)).on("arm").set(name="upper arm", dens=0.8))
    d = FIST - EL
    f = block([tuple(p) for p in [EL + V(x, y, z) for x, y, z in ((-0.26, -0.24, 0.16), (-0.26, 0.24, 0.16), (0.22, -0.24, 0.20), (0.22, 0.24, 0.20), (-0.30, -0.26, -0.10), (-0.30, 0.26, -0.10))] + [EL + d * 0.80 + V(x, y, z) for x, y, z in ((0.28, -0.32, 0.14), (0.28, 0.32, 0.14), (-0.30, -0.33, 0.02), (-0.30, 0.33, 0.02), (0.20, -0.30, -0.12), (0.20, 0.30, -0.12), (-0.22, -0.30, -0.16), (-0.22, 0.30, -0.16))]], 0.045, rock(0.35))
    out.append(f.on("fore").set(name="forearm", dens=1.0))
    out.append(boulder(FIST + V(0.0, 0, -0.03), (0.37, 0.40, 0.34), 17, 15, rock(0.15), square=0.45).on("fist").set(name="fist", dens=1.0))
    for k in (-1, 0, 1):
        out.append(boulder(FIST + V(0.30, 0.235 * k, -0.11), (0.155, 0.115, 0.20), 20 + k, 12, rock(0.0), square=0.5, bevel=0.025).on("fist").set(name="knuckle", dens=0.8))
    for l, y in LEGS.items():
        out.append(boulder(V(-0.04, y, 0.70), (0.25, 0.23, 0.28), 30 + ord(l), 14, rock(0.3)).on(f"thigh{l}").set(name="thigh", dens=0.7))
        out.append(boulder(V(0.0, y, 0.36), (0.25, 0.24, 0.27), 34 + ord(l), 14, rock(0.3), square=0.3).on(f"shin{l}").set(name="shin", dens=0.8))
        out.append(block([(0.36, y - 0.20, 0.0), (0.36, y + 0.20, 0.0), (-0.26, y - 0.22, 0.0), (-0.26, y + 0.22, 0.0), (0.30, y - 0.16, 0.16), (0.30, y + 0.16, 0.16), (-0.20, y - 0.20, 0.28), (-0.20, y + 0.20, 0.28)], 0.035, rock(0.4)).on(f"foot{l}").set(name="foot", dens=0.8))
    for i, (at, r) in enumerate(STUBS):                                                       # what is left of the other
        out.append(boulder(at, (r, r * 0.92, r * 1.05), 41 + i, 13, rock(0.35), square=0.2, bevel=0.03).on(f"stub{i}").set(name="loose stone", dens=0.9))
    return out


def brother(name, q, textures=True):
    m = Model(name, "wild")

    def b(n, at, up="root"):
        m.bone(n, (at[0], at[1] * q, at[2]), up)
    b("hips", (-0.02, -0.10, 0.90))
    b("chest", (-0.04, -0.14, 1.06), "hips")
    b("head", tuple(HEAD + (-0.20, 0, -0.16)), "chest")
    b("jaw", tuple(HEAD + (0.0, 0, -0.18)), "head")
    b("beard", tuple(HEAD + (0.28, 0, -0.34)), "jaw")
    b("arm", tuple(SH), "chest")
    b("fore", tuple(EL), "arm")
    b("fist", tuple(FIST), "fore")
    b("tip", tuple(FIST + (0.30, 0, 0)), "fist")
    for i, (at, r) in enumerate(STUBS):
        b(f"stub{i}", tuple(at), "chest")
    b("heart", (0.0, CUT - 0.10, 1.95), "chest")
    b("runes", (0.10, 0.0, 1.92), "chest")
    b("runes2", tuple((EL + FIST) / 2), "fore")
    b("grass", (-0.24, -0.6, 2.76), "chest")
    for l, y in LEGS.items():
        b(f"thigh{l}", (-0.04, y, 0.86), "hips")
        b(f"shin{l}", (0.03, y, 0.54), f"thigh{l}")
        b(f"foot{l}", (-0.02, y, 0.18), f"shin{l}")
    parts = trunk() + runes() + head() + limbs()
    if q < 0:
        for p in parts:
            p.scale(1, -1, 1)

            def seen(c, skins=tuple(p.skins)):
                was, n = c.P, c.N
                c.P, c.N = was * (1, -1, 1), n * (1, -1, 1)
                try:
                    return skins[0](c)
                finally:
                    c.P, c.N = was, n
            p.skins = [seen]
    m.add(parts)
    import stone_brother_moves
    stone_brother_moves.clips(m, q)
    m.build(textures)
    return m


def stone_brother(textures=True):
    return brother("stone_brother", 1, textures)
