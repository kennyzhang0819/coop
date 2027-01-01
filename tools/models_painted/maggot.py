"""The larva that lies round a den and will be anything one likes: for now it is hungry. Somebody tied its bib on back to front, in the
owner's colour, and that is the side the camera sees."""
import math

import maggot_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet
from beasts_houses import dyed, ring_of
from brush import *
from model import Model

RINGS = (0.20, 0.07, -0.06, -0.19, -0.31)
HEAD = np.array((0.325, 0.0, 0.165))


def along(P):
    """Each point belongs to the two rings it lies between."""
    k = np.interp(-P[:, 0], [-x for x in RINGS], range(5))
    return {f"ring{i}": np.clip(1 - np.abs(k - i), 0, 1) for i in range(5)}


def maggot(textures=True):
    from shapes import limb
    m = Model("maggot", "beasts")
    b = m.bone
    for i, x in enumerate(RINGS):
        b(f"ring{i}", (x, 0, 0.12))
    b("head", (0.25, 0, 0.15), "ring0")
    b("bib", (0.17, 0, 0.27), "ring0")
    b("tip", tuple(HEAD + (0.14, 0, 0)), "head")

    def skin(t):
        s = t.P[:, 0]
        k = np.abs(np.sin((s + 0.055) * np.pi / 0.13))
        a = mix(tile("#8f6a50", t.n), tile("#c4a684", t.n), step(0.20, 0.42, k))
        a = mix(a, tile("#dccaae", t.n), step(0.60, 0.74, k) * step(0.15, 0.45, t.N[:, 2]))
        a = mix(a, tile("#a07a5c", t.n), step(-0.25, -0.50, t.N[:, 2]))
        dot = np.hypot(((s + 0.055) % 0.13 - 0.065) / 0.020, (t.P[:, 2] - 0.125) / 0.020)
        a = mix(a, tile("#6a4836", t.n), step(1.0, 0.8, dot))      # it breathes through these
        return paint.plain(t, a, 0.75, 0.0, 0.0, edgy=0.3)
    m.add(limb([(0.27, 0, 0.140), (0.20, 0, 0.135), (0.07, 0, 0.150), (-0.06, 0, 0.152), (-0.19, 0, 0.135), (-0.31, 0, 0.105), (-0.395, 0, 0.085)],
               [0.095, 0.122, 0.146, 0.150, 0.132, 0.098, 0.014], (14, 26), (90, 150), skin, up=(0, 1, 0)).set(ghost=True, dens=1.3))
    m.parts[-1].bone = along
    horn_ = lambda t: paint.plain(t, mix(tile("#4a3028", t.n), tile("#8a5f46", t.n), step(-0.1, 0.4, t.N[:, 2])), 0.8, 0.0, 0.0, edgy=0.4)
    for i, x in enumerate(RINGS[:3]):
        m.add(both(limb([(x, 0.085, 0.070), (x + 0.012, 0.138, 0.040), (x + 0.020, 0.152, 0.012)], [0.036, 0.030, 0.020], (6, 4), (16, 20), horn_, up=(1, 0, 0)).on(f"ring{i}").set(ghost=True)))

    def face(t):
        f = (t.P - HEAD) / (0.130, 0.135, 0.120)
        y = np.abs(f[:, 1])
        a = mix(tile("#6f4632", t.n), tile("#a5714e", t.n), step(-0.15, 0.25, f[:, 2]))
        a = mix(a, tile("#c08c66", t.n), step(0.62, 0.74, f[:, 2] + 0.06 * np.sin(f[:, 1] * 9)))
        a = mix(a, tile("#d09a78", t.n), step(0.26, 0.20, np.hypot(y - 0.60, f[:, 2] + 0.22)) * (f[:, 0] > 0))
        mouth = np.hypot(f[:, 1] / 0.30, (f[:, 2] + 0.36) / 0.13)
        a = mix(a, tile("#2c1614", t.n), step(1.0, 0.86, mouth) * (f[:, 0] > 0))
        a = mix(a, tile("#f0e6d0", t.n), step(0.13, 0.10, y) * step(0.10, 0.07, np.abs(f[:, 2] + 0.29)) * (f[:, 0] > 0))      # its one tooth
        return paint.plain(t, a, 0.6, 0.0, 0.0, edgy=0.0)
    m.add(globe((0.130, 0.135, 0.120), (14, 10), (70, 50), face).move(*HEAD).on("head").set(ghost=True, dens=1.6))
    at = HEAD + (0.072, 0.066, 0.064)

    def eye(t):
        q = (t.P * np.where(t.P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1)) - at) / 0.046
        r = np.hypot(q[:, 1] - 0.10, q[:, 2] - 0.20)
        a = mix(tile("#efe4c8", t.n), tile("#1a1112", t.n), step(0.74, 0.64, r) * (q[:, 0] > -0.2))
        a = mix(a, tile("#fffaf0", t.n), step(0.28, 0.20, np.hypot(q[:, 1] + 0.14, q[:, 2] - 0.50)) * (q[:, 0] > 0))
        return paint.plain(t, a, 0.35, 0.0, 0.0, edgy=0.0)
    m.add(both(globe((0.046, 0.046, 0.050), (9, 7), (34, 26), eye).move(*at).on("head").set(ghost=True, dens=2.0)))
    m.add(both(limb([HEAD + (-0.01, 0.045, 0.100), HEAD + (-0.03, 0.075, 0.180), HEAD + (0.02, 0.115, 0.215)], [0.012, 0.010, 0.019], (5, 5), (14, 24), horn_, up=(1, 0, 0)).on("head").set(ghost=True)))

    # the bib
    m.add(limb(ring_of((0.222, 0, 0.140), 0.122, 15, out=(1, 0, 0)), [(0.018, 0.022)] * 15, (5, 14), (14, 60), dyed(), up=(1, 0, 0)).on("bib").set(ghost=True))

    def bib(u, v):
        w = 1.25 * np.sqrt(np.clip(1 - v ** 3, 0, 1)) + 0.05
        a = (u - 0.5) * w * 0.92
        x = 0.215 - 0.190 * v
        r = np.interp(x, (-0.06, 0.07, 0.20), (0.151, 0.148, 0.126)) + 0.030
        return np.stack([x, r * np.sin(a), 0.148 + r * np.cos(a)], -1)

    def napkin(t):
        u, v = ((t.q[:, i] - t.q[:, i].min()) / np.ptp(t.q[:, i]) for i in (0, 1))
        k = np.maximum(step(0.80, 0.83, v), step(0.36, 0.38, np.abs(u - 0.5)))
        a = mix(tile((0.46, 0.45, 0.47), t.n), tile("#c9b88f", t.n), k)
        d = paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.3)
        d["team"] = (1 - k).astype(np.float32)
        return d
    p = sheet(bib, (8, 6), (60, 60), 0.012, napkin)
    p.bone = along
    m.add(p.set(ghost=True))
    maggot_moves.clips(m)
    m.info["stride"] = maggot_moves.STRIDE
    m.build(textures)
    return m
