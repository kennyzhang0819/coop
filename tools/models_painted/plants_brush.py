"""What the painted Plants share, beside tools/models_hd_plants/plants_kit.py for their shapes: wood, husks and leaves in two or
three clean tones, as a brush would lay them. Warm bark, pale broken wood, leaves of the owner's colour that are lit on one side."""
import math

import numpy as np

from brush import _hand as hand
from paint import mix, noise, plain, rgb, step
from plants_kit import V, _where, cushion, leaf, grown, Limb, limb, follow
from shapes import TAU, around, ball, both, lathe, loft, norm, sheet, smooth, spline, strap

WOOD, WOOD_DARK, WOOD_PALE = "#4b3833", "#241a22", "#83695a"      # a step greyer than it should look: saturation is raised twice
DEAD, DEAD_DARK = "#b9ad97", "#6d5f58"                            # boughs without bark, thorns, claws
HUSK, HUSK_DARK, HUSK_RIM = "#7d5740", "#4a3236", "#c9ab82"
AMBER, AMBER_CORE = "#ff9320", "#fff0b4"
PINE, PINE_DARK, PINE_TIP = "#27493f", "#17282f", "#5d7a4c"


def where_on(c, info):
    """How far along a leaf (0 to 1), how far from its middle (0 to 1), and how wide it is there. By its true length: teeth and waves
    make a leaf longer than its path, and what lies beyond the end would be all midrib."""
    return _where(c, dict(info, long=max(info["long"], float(np.percentile(c.q[:, 1], 99.8)))))


def tile(c, h):
    return np.tile(rgb(h) if isinstance(h, str) else np.asarray(h, np.float32), (c.n, 1))


def wood(col=WOOD, dark=WOOD_DARK, pale=WOOD_PALE, moss=0.0, sap=None, foot=0.0):
    """For `grown`: cracks, bark and the ridges that catch the light, three clean tones. moss: how much of what looks up; sap: where
    (a function of the points, 0 to 1) light stands in the cracks; foot: below this height everything is a tone darker."""
    def skin(c):
        r = c.q[:, 0] + 0.16 * hand(c.P, 0.22, 3)
        a = mix(tile(c, dark), tile(c, col), step(0.24, 0.34, r))
        a = mix(a, tile(c, pale), step(0.74, 0.84, r + 0.10 * c.N[:, 2]) * 0.72)
        a = a * (1 + 0.22 * hand(c.P, 0.5, 9))[:, None]
        if moss:
            m = step(0.70, 0.78, c.N[:, 2] * 0.62 + 0.5 * (hand(c.P, 0.30, 21) + 0.5)) * moss
            a = mix(a, mix(tile(c, "#3f5f49"), tile(c, "#76945a"), step(0.4, 0.6, r)), m)
        if foot:
            a = a * (0.72 + 0.28 * step(0.0, foot, c.P[:, 2]))[:, None]
        d = plain(c, a, 0.9, 0.0, 0.0, edge=pale, edgy=0.35)
        if sap is not None:
            g = step(0.30, 0.16, c.q[:, 0]) * sap(c.P)
            d["emit"] = g
            d["col"] = mix(d["col"], mix(tile(c, AMBER), tile(c, AMBER_CORE), step(0.14, 0.02, c.q[:, 0])), step(0.1, 0.5, g))
        return d
    return skin


def husk(col=HUSK, dark=HUSK_DARK, rim=HUSK_RIM, line=0.024, sap=0.0, lit=1.0):
    """A plate of old wood shaped like a leaf: one half in the light, a few long strokes of grain, a broad pale rim. lit: which side is the light one."""
    def skin(c, info):
        t, s, w = where_on(c, info)
        side = np.sign(c.q[:, 0]) * lit
        g = np.sin(c.q[:, 0] / 0.030 + 2.2 * np.sin(c.q[:, 1] * 5) + 5 * hand(c.P, 0.25, 4))
        a = mix(tile(c, dark), tile(c, col), 0.55 + 0.45 * step(-0.2, 0.2, side * s * 4))
        a = a * (1 + 0.16 * step(0.55, 0.75, g) - 0.20 * step(-0.6, -0.8, g))[:, None]
        a = mix(a, a * 0.72, step(0.34, 0.0, t) * 0.8)
        x = w - s * w
        edge = step(line, line - 0.005, x)
        a = mix(a, tile(c, rim) * (0.94 + 0.16 * step(-0.2, 0.2, side))[:, None], edge)
        cut = step(line + 0.016, line + 0.011, x) * (1 - edge)
        a = mix(a, tile(c, dark) * 0.7, cut)
        behind = c.q[:, 2] < -0.5
        a = np.where(behind[:, None], a * 0.55, a)
        d = plain(c, a, 0.8, 0.0, 0.0, edge=rim, edgy=0.5)
        d["h"] = 0.006 * edge - 0.006 * cut
        if sap:
            q = cut * step(0.06, 0.2, t) * step(0.98, 0.85, t) * ~behind
            d["emit"] = q * sap
            d["col"] = mix(d["col"], tile(c, AMBER), step(0.1, 0.5, q))
        return d
    return skin


def blade(base=PINE, dark=PINE_DARK, tip=PINE_TIP, team=0.0, lit=1.0, veins=0.5, rim=0.35, root=0.62):
    """A leaf or petal: darker at its root, one half a tone lighter than the other, a clear midrib and a few broad veins."""
    def skin(c, info):
        t, s, w = where_on(c, info)
        x = s * w
        side = step(-0.06, 0.06, c.q[:, 0] / np.maximum(w, 1e-3) * lit)
        h = hand(c.P, 0.28, 31)
        k = step(0.10, 0.42, t + 0.14 * s + 0.2 * h)
        far = step(0.60, 0.74, t + 0.20 * s + 0.2 * h)
        if team:        # grey, which the owner's colour multiplies
            g = (0.40 + 0.14 * k + 0.09 * far) * (0.84 + 0.22 * side)
            a = np.repeat(g[:, None], 3, 1).astype(np.float32)
        else:
            a = mix(mix(tile(c, dark), tile(c, base), k), tile(c, tip), far * 0.75) * (0.86 + 0.24 * side)[:, None]
        a = a * (root + (1 - root) * step(0.0, 0.16, t))[:, None]
        v = np.abs(((t * info["veins"] - s * 0.9) % 1.0) - 0.5) * 2
        line = step(0.90, 0.97, v) * step(1.0, 0.75, s) * veins
        mid = step(0.016 * (1.15 - t) + 0.006, 0.016 * (1.15 - t), x)
        team_ = np.full(c.n, team, np.float32)
        a = mix(a, a * 1.28, line * 0.8)
        a = mix(a, tile(c, "#d9cdaa" if team else tip), mid * (0.55 if team else 0.7))
        team_ = team_ * (1 - 0.55 * mid)
        edge = step(w - 0.016, w - 0.009, x) * step(0.025, 0.055, w)      # not over a whole tip
        a = mix(a, np.clip(a * 1.5 + 0.05, 0, 1), edge * rim)
        behind = c.q[:, 2] < -0.5
        a = np.where(behind[:, None], a * 0.62, a)
        d = plain(c, a, 0.85, 0.0, 0.0, edge=np.clip(a * 1.3 + 0.04, 0, 1), edgy=0.35, team=team_)
        d["h"] = 0.006 * mid + 0.003 * line
        return d
    return skin


def spike(col=DEAD, dark=DEAD_DARK, base=0.30):
    """Thorns, claws and boughs without bark, for `limb`: dark where they come out, one clean step to pale."""
    def skin(c):
        t = c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6)
        a = mix(tile(c, dark), tile(c, col), step(base - 0.07, base + 0.07, t + 0.25 * hand(c.P, 0.2, 6)))
        a = mix(a, a * 0.80, step(0.1, -0.4, c.N[:, 2]))
        return plain(c, a, 0.8, 0.0, 0.0, edge="#d8d0bd", edgy=0.45)
    return skin


def amber(core=AMBER_CORE, rim=AMBER, by=None):
    """Light in sap: pale where one looks straight in."""
    def skin(c):
        k = by(c) if by is not None else np.clip(c.N[:, 0] * 0.6 + c.N[:, 2] * 0.5, 0, 1)
        d = plain(c, mix(tile(c, rim), tile(c, core), step(0.35, 0.75, k)), 0.5, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    return skin


def fronds(rows, name, dens=1.0, **how):
    """Few broad leaves: (root, way, length, half width, where it looks, skin, bone[, droop])."""
    out = []
    for root, way, l, w, o, skin, bone, *rest in rows:
        root, way, o = V(*root), norm(V(*way)), norm(V(*o))
        drop = rest[0] if rest else 0.0
        p = [root, root + way * l * 0.35 + o * l * 0.06, root + way * l * 0.72 + o * l * 0.03 - V(0, 0, drop * 0.45), root + way * l - V(0, 0, drop)]
        q = leaf(p, w, [o, o, norm(o + way * drop * 0.6), norm(o + way * drop * 1.2)], skin=skin, **{"cup": 0.55, "keel": 0.16, "profile": "broad", "thick": 0.02, "lo": (5, 6), "puff": 0.0, "veins": 5, **how})
        out.append(q.on(bone).set(name=name, dens=dens))
    return out
