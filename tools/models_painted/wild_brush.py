"""What the wild folk of the camps share: they are nobody's, so no owner's colour and no violet; stone, moss, old bone, wet wood, and a
light that is amber in stone and pale green in the bog."""
from blight_brush import *

STONE, STONE_DARK = "#6f7174", "#4a4c50"
MOSS, MOSS_DARK = "#565a42", "#3c4034"
BONE, BONE_DARK = "#a49d90", "#6f6862"
REED, REED_DARK = "#7a6c4a", "#453d30"
AMBER, GREEN = ("#fff0cf", "#ff9a3c"), ("#f4ffdc", "#6fb04e")


def moss(c, a, k):
    """Lays moss over a colour where k says."""
    n = c.noise(0.24, 2, 31)
    return mix(a, mix(tile(c, MOSS_DARK), tile(c, MOSS), step(0.42, 0.62, n)), k)


def rock(mossy=0.5, runes=None, light=AMBER[1], size=0.34):
    """Hewn by weather: broad flat tones, darker below, moss on what looks up. runes(c): how far from a cut line, in cells."""
    def f(c):
        n = c.noise(size, 2, 5)
        a = mix(tile(c, STONE_DARK), tile(c, STONE), step(0.25, 0.60, n + 0.35 * c.N[:, 2]))
        a = moss(c, a, step(0.62 - 0.35 * mossy, 0.74 - 0.35 * mossy, 0.55 * c.N[:, 2] + 0.45 * c.noise(size * 1.3, 2, 9) + 0.10 * (mossy > 0.7)))
        d = plain(c, a, 0.95, edge="#b9babb", edgy=0.7)
        if runes is not None:
            e = runes(c)
            k = step(0.030, 0.012, e)
            d["col"] = mix(d["col"], tile(c, "#2b2420"), k)
            d["h"] -= 0.03 * k
        return d
    return f


def reed(long, col=REED, dark=REED_DARK):
    """Blades and stems: dark and wet at the root, dry at the point. q.x runs along."""
    def f(c):
        t = np.clip(c.q[:, 0] / long, 0, 1)
        return plain(c, mix(tile(c, dark), tile(c, col), step(0.10, 0.75, t + 0.25 * (c.noise(0.4, 2, 3) - 0.5))), 0.9, edge="#b3a678", edgy=0.6)
    return f


def wet_moss(long):
    def f(c):
        t = np.clip(c.q[:, 0] / long, 0, 1)
        return plain(c, mix(tile(c, MOSS), tile(c, "#2f3a30"), step(0.35, 1.0, t)) * (0.9 + 0.25 * c.noise(0.2, 2, 8))[:, None], 0.7, edge="#8b9560", edgy=0.5)
    return f


def old_wood(c):
    n = c.noise(0.3, 2, 6, (1, 1, 0.4))
    return plain(c, mix(tile(c, "#3f362e"), tile(c, "#6b5a47"), step(0.3, 0.65, n)), 0.9, edge="#a08f74", edgy=0.7)
