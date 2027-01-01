"""What the blighted houses share: walls, timber, thatch, lit windows, the roots they stand on, the stalk up the chimney with its light.
They look at -y. The owner's colour is a sign or an awning, no more."""
from blight_brush import *
from blight_rails import cane


def limewash(c):
    """Once white: grey where the rain ran, bare brick where it has come off, wet from below."""
    n = c.noise(0.42, 2, 5)
    a = mix(tile(c, "#8d877c"), tile(c, "#bcb5a5"), step(0.30, 0.66, n))
    off = step(0.70, 0.74, c.noise(0.30, 2, 13))
    brick = tile(c, "#6e4a3c") * (0.85 + 0.3 * (np.abs(np.sin(np.floor(c.P[:, 2] / 0.085) * 7.3 + np.floor((c.P[:, 0] + c.P[:, 1]) / 0.19) * 3.1)) > 0.5))[:, None]
    a = mix(a, brick, off)
    d = plain(c, a, 0.95, edge="#dad3c2", edgy=0.5)
    d["h"] -= 0.012 * off
    return d


def beam(c):
    n = c.noise(0.3, 2, 6)
    return plain(c, mix(tile(c, "#231d20"), tile(c, "#3d3332"), step(0.3, 0.7, n)), 0.9, edge="#75675c", edgy=0.75)


def rubble(c):
    n = c.noise(0.16, 2, 8)
    return plain(c, mix(tile(c, "#4c4c52"), tile(c, "#75757a"), step(0.25, 0.65, n + 0.2 * c.N[:, 2])), 0.95, edge="#aeb0b2", edgy=0.7)


def thatch(c):
    """Straw in three courses, gone grey; cushions of moss on it."""
    way = np.abs(c.P[:, 1])
    n = c.noise(0.24, 2, 3)
    straw = np.abs(np.sin(c.P[:, 0] * 46 + 5 * n + 2.0 * np.floor(c.P[:, 2] / 0.34)))
    row = (c.P[:, 2] / 0.34 + 0.18 * n) % 1
    a = mix(tile(c, "#554d42"), tile(c, "#857b68"), 0.55 * straw + 0.45 * step(0.05, 0.9, row))
    a = a * (1 - 0.42 * step(0.14, 0.02, row))[:, None]
    m = step(0.58, 0.64, c.noise(0.44, 2, 29) + 0.10 * c.N[:, 2])
    a = mix(a, mix(tile(c, "#3c4034"), tile(c, "#5b6045"), step(0.42, 0.62, n)), m)
    d = plain(c, a, 1.0, edge="#b5a98a", edgy=0.45)
    d["h"] += 0.020 * step(0.0, 0.25, row) + 0.03 * m
    return d


def lit(z0, z1):
    """Panes with the violet light behind them, brightest below."""
    return ember("#fbe8ff", "#7a2fe0", 0.95, by=lambda c: step(z1, z0, c.P[:, 2]))


def window(at, w, h, out, bone_, bars=2):
    """In a wall that looks along `out` (degrees: 0 is +x, -90 is toward the camera)."""
    parts = [box(w * 1.28, 0.10, 0.07, 0.01, beam).move(0, 0, h + 0.03), box(w * 1.28, 0.13, 0.07, 0.01, beam).move(0, -0.01, -0.03), box(0.06, 0.09, h, 0.008, beam).move(-w * 0.55, 0, h / 2), box(0.06, 0.09, h, 0.008, beam).move(w * 0.55, 0, h / 2),
             box(w, 0.05, h, 0.0, lit(at[2], at[2] + h), cut=0).move(0, 0.01, h / 2)]
    parts += [box(0.025, 0.07, h, 0.0, beam, cut=0).move(w * (k - (bars - 1) / 2) * 0.5, 0, h / 2) for k in range(bars)]
    parts.append(box(w, 0.065, 0.025, 0.0, beam, cut=0).move(0, 0, h * 0.55))
    return [p.rot("z", out + 90).move(*at).on(bone_).set(name="window", dens=0.6) for p in parts]


def roots(spots, z0, skin=None):
    """Spots: (angle, how far out, thickness, how far under the house it begins). Bones root0, root1, ..."""
    out = []
    for i, (a, r, w, r0) in enumerate(spots):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        s = V(-d[1], d[0], 0)
        P = [d * r0 + (0, 0, z0 + 0.10), d * (r0 * 0.5 + r * 0.52) + s * 0.05 + (0, 0, z0 + 0.06), d * r * 0.80 + s * 0.02 + (0, 0, z0 * 0.50), d * r * 0.97 - s * 0.05 + (0, 0, 0.08), d * r * 1.02 - s * 0.22 + (0, 0, 0.045)]
        out.append(spur(P, [w, w * 0.95, w * 0.78, w * 0.55, 0.012], skin or cane(1.3), (7, 9), (24, 60)).on(f"root{i}").set(name="root", dens=0.9, reach=0.05))
    return out


def stalk(P, R, light, r, split):
    """Up the chimney and forward; stalk1 below the split (a y), stalk2 after it."""
    def who(Q):
        t = smooth((split + 0.16 - Q[:, 1]) / 0.32)
        return {"stalk1": 1 - t, "stalk2": t}
    out = [limb(P, R, (8, 2 * len(P) + 2), (36, 130), cane(2.4), up=(1, 0, 0)).on(who).set(name="stalk", soft=75, reach=0.05, dens=1.0)]
    out.append(tight(V(*P[-1]) + (0, 0, 0.02), V(*light) + (0, 0, r * 0.75), 0.024, lambda c: plain(c, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.3, ghost=True))
    return out + lamp(light, r, "bud")


def torn_ground(r, wide=1.0):
    """Where the house stood: turf round a hole, loose stones of its footing."""
    c = Clay()
    high = lambda q: np.interp(q, [0, 0.50, 0.66, 0.80, 1.0, 1.04], [0.02, 0.03, 0.09, 0.14, 0.02, -0.06])

    def fn(P):
        a = np.arctan2(P[:, 1], P[:, 0])
        q = np.hypot(P[:, 0] / wide, P[:, 1]) / r / (1 + 0.04 * np.sin(3 * a + 1) + 0.03 * np.sin(5 * a))
        return np.maximum((P[:, 2] - high(q)) * 0.6, -P[:, 2] - 0.02)
    c.field(fn, (-r * wide * 1.1, -r * 1.1, -0.02), (r * wide * 1.1, r * 1.1, 0.25), "ground")
    c.dent = lambda P: -0.03 * (noise(P, 0.24, 2, 9) - 0.5)

    def skin(c_):
        n = c_.noise(0.28, 2, 31)
        q = np.hypot(c_.P[:, 0] / wide, c_.P[:, 1]) / r
        a = mix(tile(c_, "#3a4230"), tile(c_, "#535940"), step(0.48, 0.66, n) * 0.7)
        a = mix(a, tile(c_, "#473832"), step(0.84, 0.78, q + 0.14 * (n - 0.5)))
        a = mix(a, tile(c_, "#241a28"), step(0.60, 0.50, q + 0.10 * (n - 0.5)))
        return plain(c_, a, 1.0, edge="#8c9268", edgy=0.35)
    return [mould(c, 420, 0.024, skin, reach=0.07).on("ground").set(name="earth", dens=0.5)]
