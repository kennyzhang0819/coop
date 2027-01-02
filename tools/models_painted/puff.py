"""The Puffs, what Underneath is when it is small: a cap on a stem of light and four roots that run. Twenty to forty at once, so few bones
and the same colours. Three looks: puff round and low, puff_2 tall and pointed, puff_3 two that have grown together."""
import brush
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V
from underneath import ACID, DEEP, LIGHT, MOSS_, NIGHT

#        at the stem's head, radius, height, droop, phase
LOOKS = {"puff": [((0.0, 0.0, 0.46), 0.36, 0.26, 0.10, 0.3)],
         "puff_2": [((0.0, 0.0, 0.62), 0.265, 0.44, 0.13, 1.4)],
         "puff_3": [((0.03, 0.13, 0.55), 0.28, 0.23, 0.09, 2.2), ((0.02, -0.17, 0.38), 0.215, 0.18, 0.07, 4.0)]}
LEGS = 4


def leg_at(i):
    return TAU * (i + 0.5) / LEGS


def cap(at, R, tall, droop, ph, bone, lo):
    at = V(*at)

    def back(a, r):
        return tall * np.maximum(1 - r ** 2.0, 0) ** 0.8 - droop * smooth((r - 0.55) / 0.5) * (1 + 0.4 * np.sin(2 * a + ph))

    def fn(u, v):
        a = -TAU * np.asarray(u)
        v = np.asarray(v, float) * np.ones_like(a)
        top, t, s = v <= 0.58, v / 0.58, np.clip((v - 0.58) / 0.42, 0, 1)
        r = np.where(top, 0.002 + 0.998 * t ** 0.9, 0.98 - 0.78 * s)
        z = back(a, np.minimum(r, 1)) - np.where(top, 0, (0.03 + 0.38 * tall * np.sin(math.pi * np.clip(r, 0, 1))) * smooth(s / 0.15 + 0.2))
        w = r * R * (1 + (0.07 * np.sin(2 * a + ph) + 0.05 * np.sin(3 * a + 2 * ph)) * r)
        return at + np.stack([w * np.cos(a), w * np.sin(a), z], -1)

    def skin(c):
        p = c.P - at
        a, r = np.arctan2(p[:, 1], p[:, 0]), np.hypot(p[:, 0], p[:, 1])
        r = r / (R * (1 + (0.07 * np.sin(2 * a + ph) + 0.05 * np.sin(3 * a + 2 * ph)) * np.clip(r / R, 0, 1)))
        under = (p[:, 2] < back(a, np.clip(r, 0, 1)) - 0.012).astype(np.float32)
        ray = np.sin(a * 9 + 1.2 * np.sin(a * 2 + ph))
        g = mix(tile(c, NIGHT), tile(c, DEEP), step(0.0, -0.3, ray) * step(0.2, 0.5, r))
        vein = step(0.84, 0.94, ray) * step(0.40, 0.58, r + 0.1 * np.sin(a * 2))
        rim = step(0.84, 0.88, r + 0.05 * ray)
        g = mix(g, tile(c, ACID), np.maximum(vein, rim))
        g = mix(g, tile(c, LIGHT), step(0.92, 0.95, r))
        gill = step(-0.2, 0.1, np.sin(a * 20))
        b = mix(tile(c, "#36561f"), mix(tile(c, ACID), tile(c, LIGHT), step(0.8, 0.5, r)), gill)
        d = plain(c, mix(g, b, under), 0.55, edge=ACID, edgy=0.1)
        d["emit"] = np.where(under > 0.5, 0.35 + 0.6 * gill, np.maximum(0.7 * vein, np.maximum(0.6 * rim, 0.95 * step(0.92, 0.95, r)))).astype(np.float32)
        return d
    return loft(fn, lo, (90, 50), skin).on(bone).set(name="cap", dens=1.3, soft=70, alone=True)


def stem(at, bone, foot=(0, 0, 0.10)):
    at, foot = V(*at), V(*foot)

    def skin(c):
        t = np.clip((c.P[:, 2] - 0.10) / (at[2] - 0.10), 0, 1)
        f = np.sin(np.arctan2(c.P[:, 1] - foot[1], c.P[:, 0] - foot[0]) * 6)
        d = plain(c, mix(mix(tile(c, NIGHT), tile(c, ACID), step(0.10, 0.35, t + 0.1 * f)), tile(c, LIGHT), step(0.0, 0.4, f) * step(0.3, 0.6, t)), 0.6, edgy=0.0)
        d["emit"] = (0.9 * step(0.15, 0.4, t + 0.1 * f)).astype(np.float32)
        return d
    return limb([foot, foot * 0.7 + at * 0.3, foot * 0.3 + at * 0.7, at + V(0, 0, 0.04)], [0.155, 0.095, 0.065, 0.075], (12, 7), (40, 40), skin, up=(1, 0, 0)).on(bone).set(name="stem", dens=0.9, alone=True)


def leg(i):
    a = leg_at(i)
    d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * (1 if i % 2 else -1)

    def skin(c):
        t = np.clip((np.hypot(c.P[:, 0], c.P[:, 1]) - 0.1) / 0.28, 0, 1)
        tip = step(0.78, 0.9, t)
        e = plain(c, mix(mix(tile(c, DEEP), tile(c, MOSS_), step(0.3, 0.6, c.N[:, 2])), tile(c, ACID), tip), 0.7, edge=MOSS_, edgy=0.3)
        e["emit"] = (0.8 * tip).astype(np.float32)
        return e
    return limb([d * 0.06 + V(0, 0, 0.13), d * 0.19 + V(0, 0, 0.14), d * 0.29 + s * 0.03 + V(0, 0, 0.06), d * 0.38 - s * 0.02 + V(0, 0, 0.018)], [0.060, 0.052, 0.036, 0.010], (8, 8), (18, 36), skin).on(f"leg{i}").set(name="leg", dens=0.8)


def make(name, textures=True):
    brush.TONES = (0.05, 0.84)
    m = Model(name, "plants", size=512)
    m.zoom = 1.15
    caps = LOOKS[name]
    m.bone("body", (0, 0, 0.14))
    for k, (at, R, tall, droop, ph) in enumerate(caps):
        b = f"cap{k}"
        m.bone(b, V(*at) * (1, 1, 0.55), "body")
        m.add(cap(at, R, tall, droop, ph, b, (30, 18) if len(caps) == 1 else (22, 14)), stem(at, b if k else "body", (0, at[1] * 0.45, 0.10)))
    for i in range(LEGS):
        a = leg_at(i)
        m.bone(f"leg{i}", (0.06 * math.cos(a), 0.06 * math.sin(a), 0.13), "root")
        m.add(leg(i))
    m.bone("tip", V(*caps[0][0]) + V(0.3, 0, 0), "cap0")
    import puff_motion
    puff_motion.clips(m, len(caps))
    m.build(textures)
    return m


def puff(textures=True):
    return make("puff", textures)
