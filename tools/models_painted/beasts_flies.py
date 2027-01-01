"""What the flying beasts share: wings of horn and vein, a banded bag that bears them up, legs that hang."""
import math

import numpy as np

import paint
from beasts_brush import tile
from brush import mix, rgb, step
from shapes import both, loft, sheet, spline


def wing(root, tip, lead, trail, skin, bones, lo=(6, 10), thick=0.012, bow=0.05, veins=5, at=0.5):
    """A wing from root to tip. lead, trail: how far it reaches before and behind that line, at five places along it.
    bones: (inner, outer); it bends at `at`."""
    root, tip = np.asarray(root, float), np.asarray(tip, float)
    along = tip - root
    fore = np.cross((0, 0, 1.0), along / np.linalg.norm(along))
    fore = -fore if fore[0] < 0 else fore
    k = np.linspace(0, 1, 5)

    def fn(u, v):
        a, b = np.interp(v, k, lead), -np.interp(v, k, trail)
        s = a + (b - a) * u
        p = root + along * v[..., None] + fore * s[..., None]
        p[..., 2] += bow * np.sin(np.pi * np.clip(u, 0, 1)) * np.sin(np.pi * np.clip(v * 0.9 + 0.1, 0, 1)) + 0.006 * np.sin(u * math.pi * veins * 2)
        return p
    w = sheet(fn, lo, (70, 110), thick, skin)
    length = np.linalg.norm(along)

    def weights(P):
        t = np.clip(((P * (1, np.where(root[1] < 0, -1, 1), 1) - root) @ along) / length ** 2, 0, 1)
        o = step(at - 0.14, at + 0.14, t)
        return {bones[0]: 1 - o, bones[1]: o}
    w.bone = weights
    return w


def membrane(col, dark, rim, veins=5, team=0.0, cells=3.0, tip=None):
    """Clear wing with dark veins that fork toward the hem. q = (across, along); team: from where outward the owner's colour lies."""
    def skin(c):
        u = (c.q[:, 0] - c.q[:, 0].min()) / max(np.ptp(c.q[:, 0]), 1e-6)
        v = (c.q[:, 1] - c.q[:, 1].min()) / max(np.ptp(c.q[:, 1]), 1e-6)
        a = mix(tile(col, c.n), tile(dark, c.n), step(0.30, 0.0, v) * 0.8)
        t = np.zeros(c.n, np.float32)
        if team:
            t = step(team - 0.012, team + 0.012, v + 0.05 * np.sin(u * 21)) * step(0.985, 0.965, v)
            a = mix(a, tile((0.45, 0.44, 0.46), c.n), t)
        line = step(0.040, 0.018, np.abs(((u * veins) % 1) - 0.5) / veins * 2.2)
        cross = step(0.012, 0.005, np.abs(((v * cells + 0.35 * np.floor(u * veins) * 0.7) % 1) - 0.5) / cells)
        ink = np.maximum(line, cross * step(0.15, 0.2, v))
        a = mix(a, tile(rim, c.n), ink * 0.9)
        t = t * (1 - ink)
        hem = np.maximum(step(0.955, 0.975, v), np.maximum(step(0.08, 0.055, u), step(0.955, 0.975, u)))
        a = mix(a, tile(rim, c.n), hem)
        t = t * (1 - hem)
        d = paint.plain(c, a, 0.85, 0.0, 0.0, edgy=0.3)
        d["team"] = t.astype(np.float32)
        d["h"] += 0.002 * ink
        return d
    return skin


def globe(r, lo=(18, 12), hi=(90, 60), skin=None):
    """A ball of three half sizes, round where an egg of beasts_kit shows its six rings."""
    def fn(u, v):
        a = np.pi * (0.004 + 0.992 * v)
        return np.stack([-np.cos(a) * r[0], np.sin(a) * np.cos(2 * np.pi * u) * r[1], np.sin(a) * np.sin(2 * np.pi * u) * r[2]], -1)
    return loft(fn, lo, hi, skin).set(soft=80)


__all__ = ["wing", "membrane", "globe", "both", "spline", "rgb"]
