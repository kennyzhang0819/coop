"""An experiment (docs/schemes.md): the Dire Wolf painted anew by hand in the colours of the Long Hunger: black hide, red horn, and something that
burns in it. The body, the bones and the clips are the wolf's."""
import numpy as np

import brush
import paint
from beasts_brush import Locks, glare, locked, painted, strands, tile
from brush import mix, norm, rgb, step

NIGHT, HIDE, COLD, RED, DEEP, EMBER = "#0c090e", "#1b161d", "#4b4a55", "#e01b24", "#6d0c14", "#ff8a5c"


def coat(old, hd):
    """Black, but not one black: warm below, cold where the sky lies on it, a red mask that runs from the brow into the throat."""
    def g(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        t = lambda c: tile(c, len(P))
        q = (np.column_stack([x, y, z]) - hd.PIV) / hd.S + hd.PIV
        wob = 0.016 * np.sin(x * 19) + 0.010 * np.sin(x * 43 + y * 30)
        a = mix(t(HIDE), t("#2a2a33"), step(0.50, 0.62, z + wob))
        a = mix(a, t("#331319"), step(0.44, 0.36, z + wob - 0.10 * np.abs(x - 0.1)) * step(0.28, 0.34, z) * 0.9)      # red shines up under the belly
        a = mix(a, t(NIGHT), step(0.20, 0.10, z + wob))
        face = step(0.40, 0.46, q[:, 0]) * step(0.58, 0.62, q[:, 2])
        f = mix(t("#15111a"), t("#30303a"), step(0.72, 0.76, q[:, 2]) * step(0.03, 0.05, q[:, 1]))
        stripe = np.maximum(step(0.020, 0.010, np.abs(q[:, 1] - 0.018 - 0.16 * np.clip(0.60 - q[:, 0], 0, 1))) * step(0.70, 0.72, q[:, 2]),
                            step(0.70, 0.685, q[:, 2] + 0.10 * (q[:, 0] - 0.55)) * step(0.030, 0.045, q[:, 1]))
        f = mix(f, mix(t(DEEP), t(RED), step(0.46, 0.62, q[:, 0])), stripe)
        a = mix(a, f, face)
        a = mix(a, t(NIGHT), step(0.815, 0.85, q[:, 2]) * step(0.05, 0.065, q[:, 1]) * step(0.46, 0.44, q[:, 0]))
        return mix(a, t(NIGHT), step(0.046, 0.030, np.linalg.norm(q - hd.EYE0, axis=1)))
    return g


def fire(a0, a1, a2, at=(0.30, 0.50, 0.80, 0.95), lines=3, team=0.0):
    """Hair that is black at the root, red past the middle and glows at the point; its strands part, each catches fire elsewhere."""
    def skin(c):
        t, x, no = c.q[:, 2], c.q[:, 1], c.q[:, 0]
        ph = no * 6.28
        y = x + 0.16 * np.sin(t * 4 + ph)
        g = np.abs(((y * lines * 0.5 + no * 3.1) % 1.0) - 0.5) * 2
        own = np.floor(y * lines * 0.5 + no * 3.1)
        lag = 0.12 * np.sin(own * 2.4 + ph) - 0.10 * g + 0.10 * (no - 0.5)
        a = mix(tile(a0, c.n), tile(a1, c.n), step(at[0], at[1], t + lag))
        a = mix(a, tile(a2, c.n), step(at[2], at[3], t + lag))
        cold = step(0.10, 0.25, t) * step(0.45, 0.30, t + lag) * step(0.5, 0.2, g)
        a = mix(a, tile(COLD, c.n), cold * 0.55)                                 # the sky on what is still black
        a = a * (1 - 0.45 * step(0.72, 0.98, g) * step(0.05, 0.25, t))[:, None]
        d = paint.plain(c, np.clip(a, 0, 1), 0.9, 0.0, 0.0, edgy=0.25)
        if team:
            k = step(0.55, 0.65, t + lag)
            d["team"][:] = k
            d["col"] = mix(d["col"], tile((0.55, 0.55, 0.55), c.n), k)
        return d
    return skin


def horn(c):
    """Ribs: nearly black where they break out of him, red, and ember at the point; rings on them as years on a horn."""
    s = np.clip(c.q[:, 0] / max(c.q[:, 0].max(), 1e-3), 0, 1)
    a = mix(tile("#2a070c", c.n), tile(DEEP, c.n), step(0.02, 0.16, s))
    a = mix(a, tile(RED, c.n), step(0.20, 0.42, s + 0.05 * np.sin(c.q[:, 1] * 9)))
    a = mix(a, tile(EMBER, c.n), step(0.80, 0.93, s))
    ring = np.abs(((s * 7) % 1) - 0.5) * 2
    a = a * (1 - 0.28 * step(0.75, 0.95, ring) * step(0.9, 0.7, s))[:, None]
    return paint.plain(c, a, 0.5, edge=EMBER, edgy=0.7)


def wolf_hunger(textures=True):
    brush.TONES[:] = [0.045, 0.86]
    m = painted("wolf", coat=coat)
    fang = lambda c: paint.plain(c, mix(tile("#8c1a1c", c.n), tile("#ffd9c4", c.n), step(0.10, 0.45, c.q[:, 0] / max(c.q[:, 0].max(), 1e-3))), 0.5, edgy=0.5)
    how = {"mane": fire(NIGHT, RED, EMBER, (0.46, 0.62, 0.84, 0.97)), "ruff": fire(HIDE, "#3a1016", RED, (0.45, 0.6, 0.80, 0.9)), "cheek": fire(HIDE, DEEP, RED, (0.35, 0.5, 0.72, 0.85)),
           "ham": strands("#26242c", tip=1.9, root=0.5), "brush": fire(NIGHT, "#22202a", RED, (0.3, 0.5, 0.80, 0.9))}
    last = [p for p in m.parts if p.name == "brush"]
    for p in m.parts[1:]:
        if p.name in how:
            p.skins = [how[p.name]] * len(p.skins)
        elif isinstance(p.bone, str) and p.bone.startswith("rib"):
            p.skins = [horn] * len(p.skins)
        elif p.name != "eye" and isinstance(p.bone, str) and p.bone.startswith(("head", "jaw")):
            p.skins = [fang] * len(p.skins)
        elif p.name != "eye" and isinstance(p.bone, str) and p.bone.startswith("paw"):
            p.skins = [lambda c: paint.plain(c, mix(tile(DEEP, c.n), tile(RED, c.n), step(0.0, 0.03, c.P[:, 2])), 0.5, edgy=0.5)] * len(p.skins)
    last[0].skins = [fire(NIGHT, "#22202a", "#808080", (0.3, 0.5, 0.80, 0.9), team=1.0)]
    m.name = "wolf_hunger"
    m.build(textures)
    return m
