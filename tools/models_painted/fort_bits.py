"""What the Blight's strongholds are made of: long bones, skulls, earth. Few triangles, for there are many of them. Turns and throws for clips."""
import copy

from blight_houses import *
from blight_moves import *
from blight_rails import brass
from model import *

PALE, SHADE = "#a2988a", "#635a58"


def old_bone(col=PALE, shade=SHADE):
    def f(c):
        n = c.noise(0.22, 2, 7)
        return plain(c, mix(tile(c, shade), tile(c, col), step(0.15, 0.55, n * 0.6 + 0.45 * c.N[:, 2] + 0.15)), 0.75, edge="#e8dfca", edgy=0.7)
    return f


def femur(a, b, r, skin=None, n=6):
    """A long bone with a knob at either end."""
    a, b = V(*a), V(*b)
    at = lambda t: a + (b - a) * t
    p = [at(0.0), at(0.05), at(0.17), at(0.5), at(0.83), at(0.95), at(1.0)]
    return limb(p, [(r * 1.1, r * 0.8), (r * 1.75, r * 1.25), (r * 0.95, r * 0.9), (r * 0.80, r * 0.80), (r * 0.95, r * 0.9), (r * 1.8, r * 1.25), (r * 1.1, r * 0.8)], (n, 6), (30, 70), skin or old_bone(), up=(0.1, 0.2, 1)).set(name="femur", soft=70, reach=0.04, dens=0.8)


def rib(pts, r, skin=None, n=(5, 5)):
    return spur(pts, [r * 0.9, r] + [r * (1 - 0.75 * (k + 1) / (len(pts) - 2)) for k in range(len(pts) - 2)], skin or old_bone(), n, (20, 50), flat=0.75).set(name="rib", dens=0.8)


_skull = None


def skull(at, size, yaw=0.0, pitch=0.0, roll=0.0, lit_=False):
    """One without a jaw; looks along +x before it is turned. size: half its length."""
    global _skull
    if _skull is None:
        c = Clay()
        c.ball((-0.12, 0, 0.12), (1.0, 0.82, 0.80), "s", 0.2)
        c.ball((0.48, 0, -0.44), (0.52, 0.50, 0.42), "s", 0.2)
        c.tube([(0.50, -0.55, 0.14), (0.83, 0, 0.20), (0.50, 0.55, 0.14)], [0.17, 0.19, 0.17], "s", 0.12)
        c.both("ball", (0.80, 0.34, -0.10), (0.30, 0.25, 0.23), None, 0.06, cut=True)
        c.ball((1.00, 0, -0.42), (0.16, 0.10, 0.16), None, 0.04, cut=True)

        def skin(c_):
            n = c_.noise(0.9, 2, 7)
            d = plain(c_, mix(tile(c_, SHADE), tile(c_, "#b4a996"), step(0.15, 0.6, n * 0.6 + 0.45 * c_.N[:, 2] + 0.15)), 0.75, edge="#ece4d0", edgy=0.7)
            q = np.linalg.norm((np.column_stack([c_.q[:, 0], np.abs(c_.q[:, 1]), c_.q[:, 2]]) - V(0.80, 0.34, -0.10)) / (0.40, 0.29, 0.27), axis=1)
            q = np.minimum(q, np.linalg.norm((c_.q - V(1.0, 0, -0.42)) / (0.24, 0.13, 0.19), axis=1))
            d["col"] = mix(d["col"], tile(c_, "#1c131e"), step(1.1, 0.9, q))
            teeth = step(-0.62, -0.68, c_.q[:, 2]) * (c_.q[:, 0] > 0.45) * (np.abs(np.sin(c_.q[:, 1] * 15)) > 0.93)
            d["col"] = mix(d["col"], tile(c_, "#3a2f33"), teeth)
            return d
        _skull = mould(c, 130, 0.034, skin, reach=0.15, q=lambda P: P)
    p = copy.deepcopy(_skull)
    return p.rot("x", roll).rot("y", pitch).rot("z", yaw).scale(size).move(*at).set(name="skull", dens=0.9)


def mound(r, bone_="ground", high=0.14, hollow=None, tris=260):
    """Torn earth with turf round it. hollow: how wide the hole in it is."""
    c = Clay()
    top = (lambda q: np.interp(q, [0, 0.45, 0.72, 1.0, 1.05], [high, high, high * 0.75, 0.015, -0.06])) if hollow is None else \
        (lambda q: np.interp(q, [0, hollow - 0.06, hollow + 0.02, (1 + hollow) / 2, 1.0, 1.05], [0.02, 0.02, high, high * 0.9, 0.015, -0.06]))

    def fn(P):
        a = np.arctan2(P[:, 1], P[:, 0])
        q = np.hypot(P[:, 0], P[:, 1]) / r / (1 + 0.035 * np.sin(3 * a + 1) + 0.03 * np.sin(5 * a))
        return np.maximum((P[:, 2] - top(q)) * 0.6, -P[:, 2] - 0.02)
    c.field(fn, (-r * 1.08, -r * 1.08, -0.02), (r * 1.08, r * 1.08, high + 0.12), bone_)
    c.dent = lambda P: -0.03 * (noise(P, 0.24, 2, 9) - 0.5)

    def skin(c_):
        n = c_.noise(0.28, 2, 31)
        q = np.hypot(c_.P[:, 0], c_.P[:, 1]) / r
        a = mix(tile(c_, "#3a4230"), tile(c_, "#535940"), step(0.48, 0.66, n) * 0.7)
        a = mix(a, tile(c_, "#473832"), step(0.84, 0.76, q + 0.14 * (n - 0.5)))
        if hollow is not None:
            a = mix(a, tile(c_, "#1c1422"), step(hollow + 0.03, hollow - 0.04, q))
        return plain(c_, a, 1.0, edge="#8c9268", edgy=0.35)
    return mould(c, tris, 0.024, skin, reach=0.07).on(bone_).set(name="earth", dens=0.5)


def climbs(p, t, bone_, high, seed=0, start=0.25):
    """Out of the ground, in jerks."""
    k = ease(t, (start, 0), (start + (1 - start) * 0.35, 0.42, "out"), (start + (1 - start) * 0.5, 0.45), (start + (1 - start) * 0.9, 1.03, "out"), (1, 1))
    p.move(bone_, 0, 0, -high * (1 - k))
    p.turn(bone_, x=5 * (1 - k) * math.sin(t * 40 + seed), y=5 * (1 - k) * math.sin(t * 33 + seed * 2), z=40 * (1 - k))


def breaks(p, t, bone_):
    k = ease(t, (0, 0.05), (0.35, 1.06, "out"), (0.5, 1))
    p.size(bone_, (k, k, max(0.05, k)))
