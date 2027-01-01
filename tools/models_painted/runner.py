"""The Runner, painted: a black hound of a corpse with a pale skull, three great blades for a sail, and the light it runs after."""
from blight_brush import *


def charred(old, base="#2c2d33", pale_="#4a4a50"):
    """A dark hide, so that skull, sail, cloth and light are all that is loud on it."""
    def f(c):
        d = old(c)
        g = d["col"].mean(1, keepdims=True)
        red = step(0.06, 0.14, d["col"][:, 0] - d["col"][:, 1]) * (g[:, 0] < 0.45)
        a = mix(tile(c, base), tile(c, pale_), step(0.30, 0.60, g[:, 0]))
        d["col"] = mix(a, d["col"], np.maximum(red, step(0.0, 0.3, np.clip(d["team"], 0, 1))))
        return d
    return f


def brighter(old):
    def f(c):
        d = old(c)
        d["col"] = np.clip(d["col"] * (1 + 0.35 * np.clip(d["team"], 0, 1))[:, None], 0, 1)
        return d
    return f


def skull(old, c0):
    """All of the face is bone, the nape dark: one pale shape from above."""
    dark = charred(old)

    def f(c):
        d = old(c)
        n = dark(c)
        g = d["col"].mean(1, keepdims=True)
        t = step(c0 - 0.07, c0 - 0.045, c.P[:, 0] + 0.02 * np.sin(np.abs(c.P[:, 1]) * 90))
        eyes = step(0.13, 0.08, g[:, 0])
        b = tile(c, "#b3aa97") * (0.9 + 0.2 * c.noise(0.2, 1, 7))[:, None]
        d["col"] = mix(mix(n["col"], b, t), d["col"], eyes)
        d["edge"] = tile(c, "#e6dec9")
        return d
    return f


def runner(textures=True):
    m = take("runner")
    without(m, "sail 0", "sail 1", "sail 5", "side splinter", "elbow spur")
    for p in m.parts:
        if p.name in ("flesh", "jaw"):
            p.skins = [charred(s) for s in p.skins]
        if p.name == "head":
            p.skins = [skull(s, 0.40) for s in p.skins]
        if p.name in ("winding", "tail", "tail 2", "tail 3"):
            p.skins = [brighter(s) for s in p.skins]
        if p.name in ("blade", "toe", "horn", "teeth"):
            p.skins = [fang("#b8b09d") for s in p.skins]
        if p.name == "eye":
            p.skins = [ember("#ffd890", "#ff4a14", 1.0, by=lambda c: step(0.55, 0.98, np.abs(c.N[:, 1]) * 0.8 + c.N[:, 2] * 0.4))]
    grow(m, {"sail 2": (1.3, 1.9, 1.15), "sail 3": (1.3, 1.9, 1.25), "sail 4": (1.1, 1.6, 0.9), "eye": 1.7, "teeth": (1.0, 1.1, 1.4), "horn": (1.05, 1.25, 1.25)})
    swell(m, {"head": 1.20, "jaw": (1.20, "head"), "foot.L": 1.25, "foot.R": 1.25, "tip": (1.20, "head")})
    paws(m, {"hand.L": 1.4, "hand.R": 1.4})
    m.build(textures)
    return m
