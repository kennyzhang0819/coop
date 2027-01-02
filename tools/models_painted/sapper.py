"""The Sapper, painted: a tower on legs. His cannon ends in battlements, his furnace is a brass drum one sees the fire in from
above, and under the belt hangs a surcoat. What he is proud of: the cannon; what is mended: a shoulder and a chimney."""
import math

from humans_kit import *
from paint import cloth, emblem, ink, raw
from shapes import TAU, both, sheet, smooth
import sapper as hd
import sapper_moves


def helm():
    """A bucket of pale iron: brow, one slit of light that runs round to the temples, a dark jaw with breathing holes."""
    y = lambda *p: list(p)
    dome = block(y((-0.15, 0.06, 1.13), (-0.155, 0.095, 1.24), (-0.115, 0.085, 1.37), (-0.01, 0.07, 1.435), (0.07, 0.06, 1.41), (0.095, 0.125, 1.29), (0.02, 0.145, 1.29), (0.02, 0.13, 1.13), (0.135, 0.06, 1.335)), 0.02, steel("#8a837a"), both=True)
    jaw = block(y((0.06, 0.128, 1.235), (-0.02, 0.135, 1.22), (0.05, 0.115, 1.09), (0.155, 0.075, 1.225), (0.20, 0.0, 1.215), (0.145, 0.055, 1.085), (0.17, 0.0, 1.075)), 0.012,
                steel(IRON_MID, more=lambda c, d: lay(d, ink("#0c0b10")(c), ((np.abs(np.abs(c.q[:, 1]) - 0.045) < 0.011) & (c.q[:, 2] < 1.195) & (c.q[:, 2] > 1.115)).astype(np.float32))), both=True)
    dark = block(y((0.05, 0.137, 1.225), (0.045, 0.135, 1.295), (0.155, 0.071, 1.225), (0.132, 0.068, 1.310), (0.192, 0.0, 1.225), (0.155, 0.0, 1.315), (-0.03, 0.10, 1.225), (-0.03, 0.10, 1.295)), 0.0, ink("#100f18"), both=True, cut=0)
    out_ = lambda a, z, k: (0.196 - 0.62 * a + k, a * (1 + 0.5 * k), z)
    slit = block([out_(0.020, 1.238, 0.006), out_(0.108, 1.262, 0.010), out_(0.106, 1.296, 0.000), out_(0.022, 1.272, -0.002), out_(0.020, 1.238, -0.04), out_(0.108, 1.262, -0.04), out_(0.106, 1.296, -0.04), out_(0.022, 1.272, -0.04)], 0.0,
                 light("#e2fdff", "#1fb4ea", by=lambda c: smooth((0.085 - c.q[:, 1]) / 0.05)), cut=0)
    brow = block(y((0.035, 0.150, 1.295), (0.03, 0.150, 1.33), (0.150, 0.080, 1.305), (0.115, 0.082, 1.345), (0.196, 0.0, 1.312), (0.135, 0.0, 1.365), (-0.03, 0.12, 1.30), (-0.03, 0.12, 1.33)), 0.008, gold(), both=True)
    keel = block(y((0.190, 0.014, 1.235), (0.208, 0.0, 1.235), (0.160, 0.014, 1.315), (0.185, 0.0, 1.315)), 0.004, steel("#8a837a"), both=True)
    crest = block(y((-0.185, 0.030, 1.20), (-0.245, 0.018, 1.27), (-0.17, 0.040, 1.43), (-0.04, 0.042, 1.515), (0.075, 0.034, 1.49), (0.145, 0.018, 1.40), (0.10, 0.03, 1.37), (-0.05, 0.040, 1.38)), 0.012, steel(IRON_PALE, team=1.0), both=True)
    out = [dome.set(name="helm", dens=1.3), jaw.set(name="jaw", dens=1.3), dark.set(name="sockets"), *both(slit.set(name="slit", dens=1.8)), brow.set(name="brow"), keel.set(name="keel"), crest.set(name="crest", dens=1.2)]
    return [p.on("head").move(0, 0, -1.10).scale(0.97).move(0.015, 0, 1.075) for p in out]


def muzzle():
    """The cannon's mouth: a tower's head, its teeth gilt at their roots."""
    x, y, z = hd.AXIS
    at = 0.12 + x
    bell = lathe([(0.56, 0.118), (0.60, 0.150), (0.64, 0.165), (0.80, 0.172), (0.80, 0.118), (0.64, 0.100), (0.63, 0.0)], 16, 96,
                 lambda c: lay(lay(steel("#68666c")(c), gold()(c), ((c.q[:, 0] < 0.645) & (c.q[:, 2] > 0.11)).astype(np.float32)), ink("#0a0908")(c), ((c.q[:, 2] < 0.119) & (c.q[:, 0] > 0.60)).astype(np.float32)), 0.008).move(at, y, z)
    out = [bell.set(name="muzzle", dens=1.2)]
    first = None
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        t = block([(s, w * k, r * 1.0) for s, k in ((0.785, 1.0), (0.865, 0.82)) for w in (-0.042, 0.042) for r in (0.122, 0.176)], 0.008, steel("#7d7a7c"))
        if first is None:
            first, plain_ = t, t.copy()
        else:
            t = plain_.copy().set(twin=first)
        out.append(t.rot("x", math.degrees(a)).move(at, y, z).set(name="tooth"))
    return [p.on("gun") for p in out]


def furnace():
    """A brass drum across his back, open to the sky: fire between three ribs. Two chimneys, one of them sleeved."""
    out = [block([(-0.20, 0.19, 0.74), (-0.20, 0.19, 1.06), (-0.32, 0.17, 0.76), (-0.32, 0.17, 1.05)], 0.02, steel(IRON_MID), both=True).set(name="pack", dens=0.7)]
    at = (-0.385, 0, 0.93)
    drum = lathe([(-0.255, 0.0), (-0.255, 0.10), (-0.235, 0.145), (-0.15, 0.160), (0.15, 0.160), (0.235, 0.145), (0.255, 0.10), (0.255, 0.0)], 16, 96, _brass, 0.010, "y").move(*at)
    out.append(drum.set(name="drum of fire", dens=1.15))
    rib = lathe([(-0.022, 0.15), (-0.022, 0.172), (-0.012, 0.184), (0.012, 0.184), (0.022, 0.172), (0.022, 0.15)], 16, 72, steel(IRON_MID), 0.003, "y")
    plain_ = rib.copy()
    for i, y in enumerate((-0.16, 0.0, 0.16)):
        out.append((rib if i == 0 else plain_.copy().set(twin=rib)).move(at[0], y, at[2]).set(name="rib"))
    for q in (1, -1):
        long = 0.30 if q > 0 else 0.25
        pipe = lathe([(0.0, 0.060), (0.03, 0.052), (long - 0.05, 0.052), (long - 0.04, 0.074), (long + 0.02, 0.078), (long + 0.02, 0.056), (long - 0.05, 0.045), (long - 0.06, 0.0)], 10, 48,
                     lambda c, long=long: lay(lay(steel(IRON_MID)(c), gold()(c), ((c.q[:, 0] > long - 0.045) & (c.q[:, 2] > 0.06)).astype(np.float32)), light(*EMBER)(c), ((c.q[:, 0] > long - 0.07) & (c.q[:, 2] < 0.050)).astype(np.float32)), 0.005, "z")
        if q < 0:      # mended with a sleeve of copper
            pipe.add(lathe([(0.06, 0.052), (0.06, 0.066), (0.145, 0.066), (0.145, 0.052)], 10, 40, steel(BRASS), 0.004, "z").rot("y", 5))
        out.append(pipe.rot("y", -16).rot("x", -9 * q).move(-0.285, 0.15 * q, 1.03).set(name="stack"))
    return [p.on("pack") for p in out]


def _brass(c):
    d = steel(IRON_MID)(c)
    d = lay(d, gold()(c), ((np.abs(c.q[:, 0]) > 0.212) & (c.q[:, 2] > 0.085)).astype(np.float32))
    around_ = np.arctan2(c.P[:, 2] - 0.93, -(c.P[:, 0] + 0.385))       # 90 degrees is up, 0 is behind
    open_ = (np.abs(c.q[:, 0]) < 0.125) & (around_ > 0.12) & (around_ < 2.1) & (c.q[:, 2] > 0.14)
    d = lay(d, light("#ffc864", "#e8420c", by=lambda c: smooth((0.075 - np.abs(np.abs(c.q[:, 0]) - 0.08)) / 0.07) * smooth(1.9 * c.noise(0.10, 2, 80) - 0.25))(c), open_.astype(np.float32))
    return d


def surcoat():
    """Before and behind, from under the belt to the shin: heavy cloth in the owner's colour, hemmed with gold."""
    def hem(half, long):
        def f(c, d):
            e = np.minimum(half * (1 + 0.28 * c.q[:, 1] / long) - np.abs(c.q[:, 0]), long - c.q[:, 1])
            return lay(d, gold()(c), ((e < 0.030) & (e > 0.012) & (c.q[:, 2] > -0.5)).astype(np.float32))
        return f
    front = lambda u, v: np.stack([0.245 + 0.05 * v * v + 0.016 * np.cos((u - 0.5) * 15) * v, (0.5 - u) * 0.25 * (1 + 0.28 * v), 0.60 - 0.33 * v - 0.035 * np.maximum(0, 1 - np.abs(u - 0.5) * 2.4) * smooth(v * 3 - 2)], -1)
    back = lambda u, v: np.stack([-0.215 - 0.10 * v - 0.020 * np.cos((u - 0.5) * 19 + 0.6) * v, (u - 0.5) * 0.36 * (1 + 0.28 * v), 0.605 - 0.40 * v - 0.02 * np.cos(u * 21) * smooth(v * 4 - 3)], -1)
    def more(c, d):
        return emblem(hem(0.125, 0.345)(c, d), c, (0, 0.16), 0.075, -1)
    a = sheet(front, (7, 5), (60, 60), 0.016, cloth(team=1.0, more=more)).on(lambda v: {"tab": smooth((0.60 - v[:, 2]) / 0.08), "hips": 1 - smooth((0.60 - v[:, 2]) / 0.08)}).set(name="surcoat")
    b = sheet(back, (8, 6), (72, 60), 0.016, cloth(team=1.0, more=hem(0.18, 0.415)))
    far = lambda v: smooth((0.42 - v[:, 2]) / 0.16)
    b.on(lambda v: {"hips": 1 - smooth((0.60 - v[:, 2]) / 0.07), "skirt": smooth((0.60 - v[:, 2]) / 0.07) * (1 - far(v)), "skirt2": far(v)}).set(name="surcoat", ghost=True)
    return [a, b]


def sapper(textures=True):
    m = take("sapper")
    without(m, "helm", "beak", "slit", "brow", "crest", "pack", "fire", "rib", "stack", "shin ridge", "tabard", "bracket", "belly 1")
    for p in m.parts:
        if p.name == "suit":
            p.skins = [_quilt(s) for s in p.skins]
    m.bone("skirt", (-0.21, 0, 0.60), "hips")
    m.bone("vent", (-0.37, 0.19, 1.32), "pack")
    m.bone("vent2", (-0.36, -0.19, 1.27), "pack")
    m.bone("skirt2", (-0.25, 0, 0.42), "skirt")
    m.add(helm(), muzzle(), furnace(), surcoat())
    pad = next(p for p in m.parts if p.name == "pauldron" and p.twin is not None)
    at, out = spot(pad, (0.62, -0.10, 0.55))
    m.add(bolted([(-0.085, -0.06), (0.075, -0.07), (0.085, 0.06), (-0.07, 0.07)], at, out, (-0.3, 0.2, 1), onto=pad, turn=14).on("pad.R"))
    dye(m, {"barrel": 0.45, "top strap": 0.8, "stock": 0.7, "drum": 1.25, "cuisse": 0.72, "greave": 0.78, "sabaton": 0.75, "knee": 1.05, "breastplate": 1.15, "vambrace": 1.05, "gauntlet": 0.8, "back": 0.7,
            "fauld 0": 0.8, "fauld 1": 0.8, "fauld 2": 0.8, "lame 0": 0.95, "lame 1": 0.8})
    sapper_moves.more(m)
    import wall_clips
    wall_clips.people(m, "L", gun=True)
    swell(m, {"head": 1.16, "hand.L": 1.16, "hand.R": 1.16, "foot.L": 1.14, "foot.R": 1.14, "pad.L": 1.10, "pad.R": 1.10, "gun": 1.08, "drum": (1.08, "gun"), "tip": (1.08, "gun")})
    trailing(m, lambda n, loop: [([("skirt", end(m, "skirt", -0.05, 0, -0.18)), ("skirt2", end(m, "skirt2", -0.06, 0, -0.2))],
                                  dict(stiff=62, damp=7, weight=6, wind=(-7, 0, 0) if n == "walk" else (0, 0, 0), limit=50, floor=0.02))])
    m.info["look"] = {"head": 0.8}
    m.build(textures)
    return m


def _quilt(skin):
    """His coat, calm and dark; the torn places show only where they are torn."""
    def f(c):
        d = skin(c)
        red = step(1.6, 2.2, d["col"][:, 0] / np.maximum(d["col"][:, 1], 0.02))
        p = c.P
        out = np.hypot(p[:, 0], p[:, 1]) > 0.12
        d["col"] = mix(d["col"], np.tile(rgb("#26242d"), (c.n, 1)), np.maximum(1 - red, 0.9 * (red * out)))
        d["h"] *= 0.5
        return d
    return f
