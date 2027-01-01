"""The Watchpod: a paper lantern of a husk, smoke-grey with dark veins and moonlight in it, and under it seven berries of the plant
that people call doll's eyes: white, with a black pupil, each on a coral stalk and each looking somewhere else. The crown of leaves
on top is the owner's."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

SMOKE, SMOKE_DARK, SMOKE_PALE = "#8f918c", "#3f4142", "#c9cac2"
CORALINE, CORALINE_DARK = "#d9808a", "#8a3f4d"
MOON, MOON_CORE = "#d6ecff", "#ffffff"
WHITE, IRIS = "#e6e2d8", "#e08a66"
TOP, LOW = V(0, 0, 1.24), V(0, 0, 0.60)
SEGS, EYES = 5, 7


def eye_at(k):
    """Six in a ring, and the largest in the middle below."""
    if k == 6:
        return V(0.05, 0, 0.27), 0.150
    a = TAU * k / 6 + 0.26
    return V(math.cos(a) * 0.50, math.sin(a) * 0.50, 0.50 + 0.05 * (k % 2)), (0.108, 0.094)[k % 2]


def way(k):
    """Where it looks at rest."""
    if k == 6:
        return norm(V(1, 0, 0.15))
    p, _ = eye_at(k)
    return norm(V(p[0], p[1], 0.34))


def lantern():
    out = []
    for k in range(SEGS):
        a = TAU * (k + 0.5) / SEGS
        d = V(math.cos(a), math.sin(a), 0)
        p = [TOP + d * 0.055, TOP + d * 0.245 - (0, 0, 0.10), TOP + d * 0.325 - (0, 0, 0.30), TOP + d * 0.225 - (0, 0, 0.52), TOP + d * 0.045 - (0, 0, 0.70)]
        up = [norm(d + (0, 0, 1.6)), norm(d + (0, 0, 0.7)), norm(d + (0, 0, 0.05)), norm(d - (0, 0, 0.5)), norm(d - (0, 0, 0.8))]

        def skin(c, info):
            t, s, w = where_on(c, info)
            x = c.q[:, 0]
            lit = step(-0.1, 0.1, x + 0.1 * hand(c.P, 0.2, 2))
            b = mix(tile(c, SMOKE) * 0.86, tile(c, SMOKE), lit)
            b = mix(b, tile(c, SMOKE_PALE), step(0.45, 0.62, t + 0.25 * hand(c.P, 0.25, 5)) * 0.55)
            v = np.abs(((t * 6 - s * 1.1) % 1.0) - 0.5) * 2
            net = np.maximum(step(0.87, 0.95, v), step(0.016, 0.010, np.abs(x)))
            net = np.maximum(net, step(0.90, 0.96, np.abs(np.sin(c.q[:, 1] * 34 + 9 * s))) * step(0.3, 0.5, s) * 0.6)
            rim = step(0.030, 0.022, w - s * w)
            b = mix(b, tile(c, SMOKE_DARK), np.maximum(net, rim))
            # where the light behind shines through
            g = (1 - np.maximum(net, rim)) * step(0.30, 0.55, t) * step(1.0, 0.80, t) * step(0.75, 0.35, s)
            b = mix(b, tile(c, MOON), g * 0.55)
            behind = c.q[:, 2] < -0.5
            b = np.where(behind[:, None], mix(b, tile(c, MOON), 0.35), b)
            d = plain(c, b, 0.7, edge=SMOKE_PALE, edgy=0.4)
            d["emit"] = np.where(behind, 0.25, 0.42 * g)
            return d
        out.append(leaf(p, 0.235, up, cup=0.75, keel=0.14, profile=[0.20, 0.62, 0.92, 1.0, 0.94, 0.70, 0.36, 0.06], thick=0.016, lo=(5, 8), puff=0, hi=(70, 110), skin=skin).on(f"seg{k}").set(name="husk", dens=1.3))

    def glow(c):
        d = plain(c, mix(tile(c, MOON), tile(c, MOON_CORE), step(-0.2, 0.5, c.N[:, 2])), 0.4, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    out.append(ball(0.145, 9, 36, glow).scale(1, 1, 1.25).move(0, 0, 0.90).on("light").set(name="light", dens=0.7, alone=True))
    out.append(lathe([(-0.10, 0.0), (-0.06, 0.055), (0.0, 0.085), (0.05, 0.05), (0.15, 0.030), (0.24, 0.036), (0.25, 0.0)], 7, 30, lambda c: plain(c, mix(tile(c, CORALINE_DARK), tile(c, CORALINE), step(-0.01, 0.04, c.P[:, 2] - TOP[2])), 0.7, edge="#f0b9b4", edgy=0.4), axis="z").move(*TOP).on("body").set(name="stem", dens=0.7))
    # the axis of it all, which one sees when the husk is gone
    out.append(lathe([(0.0, 0.0), (0.0, 0.055), (0.10, 0.034), (0.30, 0.022), (0.62, 0.032), (0.63, 0.0)], 6, 24, lambda c: plain(c, tile(c, CORALINE_DARK), 0.8, edge=CORALINE, edgy=0.4), axis="z").move(*(LOW + (0, 0, 0.02))).on("body").set(name="axis", dens=0.4, alone=True))
    # the crown: the owner's
    for k in range(5):
        a = TAU * k / 5 + 0.1
        d = V(math.cos(a), math.sin(a), 0)
        o = TOP + V(0, 0, 0.055) + d * 0.03
        p = [o, o + d * 0.11 + (0, 0, 0.045), o + d * 0.22 + (0, 0, 0.010), o + d * 0.315 - (0, 0, 0.060)]
        out.append(leaf(p, 0.088, [norm(V(0, 0, 1) + d * 0.1), V(0, 0, 1), norm(V(0, 0, 1) + d * 0.4), norm(V(0, 0, 1) + d * 0.8)], cup=0.45, keel=0.14, profile="broad", thick=0.018, lo=(4, 5), puff=0, veins=4, skin=blade(team=1.0, rim=0.8, lit=1 if k % 2 else -1)).on(f"leaf{k}").set(name="crown", dens=1.0))
    return out


def eyes():
    out = []
    for k in range(EYES):
        e, r = eye_at(k)
        w = way(k)
        o = LOW + norm(V(e[0], e[1], 0) + (1e-4, 0, 0)) * (0.05 if k < 6 else 0.0) + (0, 0, 0.05)
        back = e - w * r * 0.85
        mid = o * 0.5 + back * 0.5 + (V(0, 0, -0.085) if k < 6 else V(-0.05, 0, 0.02))
        out.append(limb([o, o * 0.72 + mid * 0.28 - (0, 0, 0.04), mid, back * 0.7 + mid * 0.3, back], [0.030, 0.027, 0.023, 0.028, 0.044], (5, 8), (16, 60), spike(CORALINE, CORALINE_DARK, 0.25)).on(chain([f"stalk{k}", f"stalkb{k}"], [o, mid, back])).set(name="stalk", dens=0.8))

        def skin(c, e=e, r=r, w=w):
            n = (c.P - e) / r
            n = n / np.linalg.norm(n, axis=1)[:, None]
            a = np.degrees(np.arccos(np.clip(n @ w, -1, 1)))
            b = mix(tile(c, "#b9b2ab"), tile(c, WHITE), step(-0.5, -0.1, c.N[:, 2] + 0.2 * hand(c.P, 0.1, 2)))
            b = mix(b, tile(c, CORALINE), step(128, 150, a + 8 * np.sin(np.arctan2(n[:, 1], n[:, 2]) * 7)))
            b = mix(b, tile(c, IRIS), step(41, 38, a))
            b = mix(b, tile(c, "#17120f"), step(29, 26, a))
            u = norm(np.cross(np.cross(w, V(0, 0, 1)), w))
            s = norm(np.cross(u, w))
            glint = step(12.5, 9.5, np.degrees(np.arccos(np.clip(n @ norm(w + u * 0.30 + s * 0.16), -1, 1))))
            b = mix(b, tile(c, MOON_CORE), glint)
            d = plain(c, b, 0.35, edgy=0.0)
            d["emit"] = glint
            return d
        out.append(ball(r, 13, 48, skin).move(*e).on(f"eye{k}").set(name="eye", dens=1.9, alone=True))
    return out


def watchpod(textures=True):
    m = Model("watchpod", "plants", ground=False)
    m.hinges = {}
    m.ways = {}
    m.bone("body", (0, 0, 0.92))
    m.bone("light", (0, 0, 0.90), "body")
    for k in range(SEGS):
        a = TAU * (k + 0.5) / SEGS
        m.bone(f"seg{k}", TOP + V(math.cos(a), math.sin(a), 0) * 0.055, "body")
        m.hinges[f"seg{k}"] = (-math.sin(a), math.cos(a), 0)
    for k in range(5):
        a = TAU * k / 5 + 0.1
        m.bone(f"leaf{k}", TOP + V(0, 0, 0.055) + V(math.cos(a), math.sin(a), 0) * 0.03, "body")
        m.hinges[f"leaf{k}"] = (-math.sin(a), math.cos(a), 0)
    for k in range(EYES):
        e, r = eye_at(k)
        w = way(k)
        out_ = norm(V(e[0], e[1], 0) + (1e-4, 0, 0))
        o = LOW + out_ * (0.05 if k < 6 else 0.0) + (0, 0, 0.05)
        back = e - w * r * 0.85
        mid = o * 0.5 + back * 0.5 + (V(0, 0, -0.085) if k < 6 else V(-0.05, 0, 0.02))
        m.bone(f"stalk{k}", o, "body")
        m.bone(f"stalkb{k}", mid, f"stalk{k}")
        m.bone(f"eye{k}", e, f"stalkb{k}")
        m.hinges[f"stalk{k}"] = (-out_[1], out_[0], 0)
        m.ways[f"eye{k}"] = tuple(w)
    m.bone("tip", eye_at(6)[0] + V(0.16, 0, 0), "body")
    m.add(lantern(), eyes())
    import watchpod_motion
    watchpod_motion.clips(m)
    m.build(textures)
    return m
