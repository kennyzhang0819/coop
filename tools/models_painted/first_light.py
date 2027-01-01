"""First Light: an arum as high as a tower that once opened at dawn and has not let the morning go. It stands in the flower yet, rose at the foot,
peach, and pale at the rim; and the spike in its middle shines. Whatever flies in this land finds home by it, and so do the moths. The
owner's are three of the leaves at its foot."""
from model import Model
from plants_houses_wild import *
import first_light_motion

ROSE, PEACH, PALE = "#b8646e", "#d29a84", "#d9ccae"
OUTER, OUTER_LIT = "#8fa070", "#dcdcb4"
FOOT = V(0, 0.12, 0.12)
THROAT = V(0, 0.14, 1.12)
SPIKE = (V(0, 0.16, 1.22), V(0, 0.19, 1.75), V(0, 0.27, 2.34))


def flower(u, v):
    """u round it with the seam in front, v from the throat up to the rim."""
    th = (u - 0.5) * TAU * 1.05                        # 0 is behind
    b = 0.5 + 0.5 * np.cos(th)                         # 1 behind, 0 in front
    v = np.clip(v, 0, 1)
    r = 0.24 + 0.16 * v + 0.10 * np.sin(v * math.pi) + 0.74 * v ** 3.2
    r = r * (1 + 0.05 * (u - 0.5)) * (1 + 0.14 * (1 - b) * v ** 2)
    tip = np.exp(-(th / 0.42) ** 2) * v ** 5
    x = np.sin(th) * r * (1 - 0.12 * tip)
    y = THROAT[1] + 0.16 * v + np.cos(th) * r * (0.92 + 0.25 * tip)
    wave = 0.045 * np.sin(th * 5 + 0.7) * v ** 4
    z = THROAT[2] + v * (0.78 + 0.62 * b) - 0.28 * v ** 6 * (1 - 0.5 * b) + 0.20 * tip + wave
    return np.stack([x, y, z], -1)


def who(P):
    """Stem, throat, and the lip in three parts: behind, left, right."""
    z = P[:, 2]
    t = smooth((z - 1.05) / 0.30)
    k = smooth((z - 1.60) / 0.35)
    a = np.arctan2(P[:, 0], P[:, 1] - 0.25)
    side = smooth((np.abs(a) - 0.5) / 0.9)
    lft = side * (P[:, 0] > 0)
    return {"stem": 1 - t, "cup": t * (1 - k), "lipB": t * k * (1 - side), "lipL": t * k * lft, "lipR": t * k * (side - lft)}


def lily():
    def skin(c):
        u, v = c.q[:, 0], c.q[:, 1]
        h = hand(c.P, 0.30, 7)
        inside = c.q[:, 2] < 0
        t = np.clip((c.P[:, 2] - 1.15) / 1.35, 0, 1) + 0.08 * h
        far = np.hypot(c.P[:, 0], c.P[:, 1] - 0.24) + 0.05 * h                         # from the light outward: rose, peach, day
        a = mix(tile(c, ROSE), tile(c, PEACH), step(0.30, 0.62, far))
        a = mix(a, tile(c, PALE), step(0.58, 0.98, far))
        th = np.arctan2(c.P[:, 0], c.P[:, 1] - 0.22)
        vein = np.abs(((th / TAU * 26) % 1) - 0.5) * 2
        a = mix(a, a * 0.87, step(0.80, 0.94, vein) * step(1.0, 0.6, far))
        o = mix(tile(c, OUTER), tile(c, OUTER_LIT), step(0.05, 0.55, t + 0.15 * h))
        o = mix(o, tile(c, OUTER) * 0.85, step(0.80, 0.92, vein) * 0.8)
        a = np.where(inside[:, None], a, o)
        d = plain(c, a, 0.7, edge="#fff6dc", edgy=0.4)
        near = np.linalg.norm(c.P - V(0, 0.2, 1.8), axis=1)
        d["emit"] = inside * 0.05 * np.clip(1.25 - near, 0, 1)
        return d
    out = [sheet(lambda u, v: flower(1 - u, v), (26, 10), (150, 90), 0.030, skin).on(who).set(name="flower", dens=1.25, through=0.35)]
    green = lambda c: plain(c, mix(mix(tile(c, "#35513c"), tile(c, "#6f8f56"), step(-0.3, 0.3, np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 4 + 2 * hand(c.P, 0.4, 2)))), tile(c, OUTER_LIT), step(0.86, 1.06, c.P[:, 2] + 0.05 * hand(c.P, 0.15, 3))), 0.7, edge="#a9bd7a", edgy=0.4)
    out.append(limb([FOOT, V(0.05, 0.13, 0.45), V(0.03, 0.13, 0.82), THROAT + V(0, 0, 0.10)], [0.27, 0.20, 0.20, 0.265], (11, 8), (44, 70), green).on(who).set(name="stem", dens=0.9))

    def grain(c):
        """Hundreds of flowers as small as a grain, each a light: pale above, apricot at the foot."""
        t = np.clip((c.P[:, 2] - 1.3) / 1.0, 0, 1)
        d = plain(c, mix(tile(c, "#f2a05a"), tile(c, "#fff8dc"), step(0.0, 0.55, t + 0.10 * hand(c.P, 0.05, 3))), 0.5, edgy=0.0)
        d["emit"][:] = 0.95
        return d
    out.append(limb(SPIKE + (V(0, 0.295, 2.46),), [0.115, 0.145, 0.105, 0.03], (10, 10), (44, 70), grain).on("glow").set(name="spike", dens=1.1, alone=True))
    return out


def leaves():
    out = []
    rows = ((-62, 1.18, 0.42, True), (-122, 1.20, 0.43, True), (172, 1.10, 0.40, False), (112, 1.18, 0.42, True), (52, 1.16, 0.41, False), (-4, 1.12, 0.40, False))
    for i, (a, l, w, mine) in enumerate(rows):
        k = math.radians(a)
        d = V(math.cos(k), math.sin(k), 0)
        o = FOOT + d * 0.20 + V(0, 0, 0.06)
        h = 0.46 + 0.10 * (i % 2)
        p = [o, o + d * 0.30 * l + V(0, 0, h * 0.85), o + d * 0.72 * l + V(0, 0, h * 0.90), o + d * 1.06 * l + V(0, 0, h * 0.28)]
        up = [norm(V(0, 0, 1) - d * 0.9), norm(V(0, 0, 1) - d * 0.5), norm(V(0, 0, 1) + d * 0.25), norm(V(0, 0, 1) + d * 0.9)]
        skin = blade(team=1.0) if mine else blade("#48604a", "#2b3b36", "#7c8f62")
        out.append(leaf(p, w, up, cup=0.30, keel=0.14, profile=[0.10, 0.34, 0.92, 1.0, 0.86, 0.62, 0.34, 0.04], thick=0.026, lo=(7, 9), puff=0.0, hi=(80, 110), veins=7, wave=0.02, skin=skin).on(f"leaf{i}").set(name="leaf", dens=0.9, through=0.3))
    return out, rows


def first_light(textures=True):
    m = Model("first_light", "plants")
    b = m.bone
    b("ground", (0, 0, 0))
    b("stem", FOOT, "ground")
    b("cup", THROAT, "stem")
    b("glow", SPIKE[0], "cup")
    b("lipB", (0, 0.62, 1.75), "cup")
    b("lipL", (0.42, 0.15, 1.62), "cup")
    b("lipR", (-0.42, 0.15, 1.62), "cup")
    green, rows = leaves()
    for i, (a, *_ ) in enumerate(rows):
        k = math.radians(a)
        b(f"leaf{i}", FOOT + V(math.cos(k), math.sin(k), 0) * 0.20 + V(0, 0, 0.06), "ground")
    m.add(rootwork([(a, 0.10, r, w, 0.30, e) for a, r, w, e in ((-90, 1.34, 0.135, 0.12), (-32, 1.44, 0.14, 0.14), (22, 1.42, 0.13, 0.16), (80, 1.30, 0.13, 0.14), (141, 1.44, 0.14, 0.14), (200, 1.44, 0.14, 0.16), (-146, 1.40, 0.125, 0.12))],
                   ([FOOT - V(0, 0, 0.14), FOOT + V(0, 0, 0.26)], [0.42, 0.30])), green, lily())
    m.add([moth(m, f"moth{i}", (0.0, 0.25, 2.5), k) for i, k in enumerate((0.95, 0.75, 0.85))])
    first_light_motion.clips(m, rows)
    m.build(textures)
    return m
