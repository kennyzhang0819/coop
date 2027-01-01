"""The Dew Lens, painted: an eye that flies. In a drop of dew floats an amber seed that looks about; two arms of old wood hold it
without touching, four broad leaves of the owner's are its wings, a fern's curl its tail. It lies in a lily of pale petals, its lids."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V

DROP = V(0.30, 0, 0.94)
SIZE = 0.50
LOOK = norm(V(0.60, 0, 0.80))             # where the seed looks at rest: up to the player as much as ahead
TILT = norm(V(0.40, 0, 1.0))              # what the iris turns about
RING = 0.42
PETALS = 7
ROOTS = [(-0.36, 0.14, 0.66, 0.44), (-0.44, -0.16, 0.66, 0.52), (-0.10, 0.02, 0.50, 0.34)]
WINGS = {"fore": V(-0.26, 0.40, 0.92), "hind": V(-0.52, 0.22, 0.94)}


def cradle():
    """Two arms that sweep round the drop from behind, a hump over the nape, a keel below."""
    l = []
    for q in (1, -1):
        l.append(Limb([(-0.52, 0, 0.84), (-0.36, q * 0.42, 0.74), (0.10, q * 0.62, 0.70), (0.66, q * 0.60, 0.76), (1.02, q * 0.42, 0.86)], [0.20, 0.155, 0.130, 0.110, 0.075], 0.030, 1.0 * q, 0.12))
    l.append(Limb([(-0.50, 0, 0.84), (-0.24, 0, 0.56), (0.16, 0, 0.42), (0.46, 0, 0.46)], [0.18, 0.15, 0.115, 0.045], 0.024, 2, 0.11))
    l.append(Limb([(-0.30, 0, 0.86), (-0.66, 0, 0.94), (-0.92, 0, 0.92)], [0.20, 0.20, 0.11], 0.028, 2, 0.12))

    def bone(v):
        w = smooth((v[:, 0] - 0.12) / 0.4) * (np.abs(v[:, 1]) > 0.2)
        return {"frame": 1 - w, "claw.L": w * (v[:, 1] > 0), "claw.R": w * (v[:, 1] <= 0)}
    out = [grown(l, 2200, 0.032, 0.0105, wood("#3a2b2b", "#1c141c", "#6b554c", moss=0.15)).on(bone).set(name="cradle", dens=0.75, reach=0.07)]
    horn = lambda p, r, b: limb(p, r, (6, 4), (28, 40), spike(base=0.18)).on(b).set(name="horn")
    for q, s in ((1, "L"), (-1, "R")):
        out.append(horn([(0.95, q * 0.47, 0.84), (1.20, q * 0.34, 0.90), (1.48, q * 0.30, 1.08)], [0.088, 0.068, 0.0], f"claw.{s}"))
        out.append(horn([(0.52, q * 0.64, 0.74), (0.62, q * 0.82, 0.78), (0.80, q * 0.96, 0.92)], [0.070, 0.050, 0.0], f"claw.{s}"))
    return out


def dew(c):
    """Deep and dark at the rim, a pool of light in it, and the seed that looks out. Painted all round, so that it may turn."""
    n = norm(c.P - DROP)
    d = np.arccos(np.clip(n @ LOOK, -1, 1))
    side, up = n[:, 1], n @ np.cross(LOOK, V(0, 1, 0)) * -1
    wob = 0.10 * hand(c.P, 0.35, 12)
    col = mix(tile(c, "#0c5a48"), tile(c, "#1f9468"), step(1.75, 1.45, d + 3 * wob))
    col = mix(col, tile(c, "#4cc98a"), step(1.24, 1.10, d + 2 * wob))
    col = mix(col, tile(c, "#b4f0c0"), step(0.84, 0.74, d + wob))
    # light gathers low and behind, as it does in a glass ball
    low = np.exp(-((n[:, 2] + 0.46 + 0.14 * np.sin(2 * np.arctan2(n[:, 1], n[:, 0]))) / 0.10) ** 2)
    col = mix(col, tile(c, "#c0f7cc"), step(0.45, 0.65, low) * 0.75)
    # threads of amber that run from the seed into the deep
    a = np.arctan2(side, up)
    vein = np.abs(np.sin(3.5 * a + 1.3 * np.sin(4 * d) + 3 * hand(c.P, 0.3, 8))) * np.sin(np.clip(d, 0, 2))
    col = mix(col, tile(c, "#f0a83c"), step(0.075, 0.035, vein) * step(0.60, 0.85, d) * step(2.1, 1.5, d) * 0.85)
    # the seed: a dark coat, amber flesh, a cleft of light
    lean = np.abs(side) / 0.30 + (np.abs(up) / 0.66) ** 2
    front = d < 1.2
    col = mix(col, tile(c, "#5a2c12"), step(1.10, 1.03, lean) * front)
    col = mix(col, tile(c, "#ff9a1e"), step(0.90, 0.80, lean) * front)
    col = mix(col, tile(c, "#fff2b8"), step(0.36, 0.26, np.abs(side) / 0.28 + (np.abs(up) / 0.88) ** 2) * front)
    # two touches of the sky on its skin
    for way, r in ((V(0.02, 0.50, 0.86), 0.17), (V(0.26, 0.66, 0.70), 0.08)):
        col = mix(col, tile(c, "#f2fffb"), step(r, r - 0.05, np.arccos(np.clip(n @ norm(way), -1, 1)) * (1 + 0.5 * np.abs(n[:, 0] - way[0]))))
    s = plain(c, col, 0.2, edgy=0.0)
    s["emit"][:] = 0.62 + 0.38 * step(0.95, 0.85, lean) * front
    return s


def drop():
    """Round in front, drawn out to a point behind, where it came off the leaf."""
    prof = [(-SIZE * math.cos(a), SIZE * math.sin(a)) for a in np.linspace(0, math.pi, 15)]
    back = norm(V(-0.80, 0, 0.50))

    def drawn(v):
        k = np.maximum((v - DROP) @ back / SIZE, 0)
        mid = DROP + back * ((v - DROP) @ back)[:, None]
        return mid + (v - mid) * (1 - 0.34 * k ** 2)[:, None] + back * (0.20 * SIZE * k ** 3)[:, None]
    p = lathe(prof, 22, 72, dew, bevel=0, axis="z").move(*DROP).warp(drawn).on("drop").set(name="drop", dens=1.5, soft=80, alone=True)
    beads = [ball(r, 7, 24, amber("#e6fbe0", "#5ccf8e", by=lambda c: c.N[:, 2])).move(*(DROP + V(*d))).on(f"bead{i}").set(name="bead", alone=True, ghost=True) for i, (d, r) in enumerate((((-0.30, 0.44, 0.40), 0.075), ((0.30, -0.52, 0.30), 0.055)))]
    return [p] + beads


def iris():
    """The lily: petals that rise from under the drop."""
    X = norm(np.cross(V(0, 1, 0), TILT))
    Y = np.cross(TILT, X)
    out = []

    def petal(c, info):
        d = blade("#cdbfa6", "#b5673f", "#ddd3c0", veins=0.0, rim=0.3, root=0.9)(c, info)
        t = np.clip(c.q[:, 1] / info["long"], 0, 1)
        d["col"] = mix(d["col"], tile(c, "#bf5636"), step(0.56, 0.24, t) * 0.9)
        return d
    for k in range(PETALS):
        a = TAU * (k + 0.5) / PETALS
        o = X * math.cos(a) + Y * math.sin(a)
        p = [DROP + o * RING - TILT * 0.30, DROP + o * 0.64 - TILT * 0.15, DROP + o * 0.84 + TILT * 0.02, DROP + o * 1.00 + TILT * 0.10]
        up = [norm(TILT - o * 0.7), norm(TILT - o * 0.5), norm(TILT - o * 0.2), TILT]
        out.append(leaf(p, 0.275, up, cup=-0.55, keel=0.10, profile=[0.50, 0.84, 1.0, 0.98, 0.72, 0.0], thick=0.030, lo=(6, 6), puff=0, skin=petal).on(f"petal{k}").set(name="petal", dens=1.1, alone=True))
    return out


def wings():
    out = []
    for q, lit in ((1, 1), (-1, -1)):
        s = "L" if q > 0 else "R"
        out += fronds([((*(WINGS["fore"] * (1, q, 1)),), (-0.36, q * 0.93, 0.34), 1.02, 0.335, (-0.1, 0, 1), blade(team=1.0, lit=lit), f"fore.{s}", 0.16),
                       ((*(WINGS["hind"] * (1, q, 1)),), (-0.90, q * 0.46, 0.34), 1.10, 0.300, (-0.2, q * 0.1, 1), blade(team=1.0, lit=lit), f"hind.{s}", 0.16)], "wing", lo=(6, 7), cup=0.45, keel=0.14)
        out += fronds([((*(WINGS["fore"] * (1, q, 1) + (-0.04, 0, -0.05)),), (-0.72, q * 0.72, 0.16), 1.00, 0.20, (-0.1, 0, 1), blade(lit=lit), f"fore.{s}", 0.16)], "under leaf")
    return out


def tail():
    """A fern's crozier, half over, so that one sees the curl from above."""
    t = np.linspace(0, 1, 26)
    a = -0.55 * math.pi + t * TAU * 1.45
    r = 0.31 * (1 - t) ** 0.8 + 0.045
    lean = V(0, 0.84, 0.54)
    c = V(-1.20, 0, 1.00)
    path = [V(-0.80, 0, 0.92), V(-0.98, 0, 0.78)] + [c + V(math.cos(x), 0, 0) * q + lean * math.sin(x) * q for x, q in zip(a, r)]
    rad = [0.11, 0.115] + list(0.108 * (1 - t) ** 0.6 + 0.034)

    def rings(k):
        s = k.q[:, 0]
        u = (s / 0.15) % 1.0
        d = mix(tile(k, PINE), tile(k, "#4f7a58"), step(0.35, 0.55, u))
        d = mix(d, tile(k, PINE_DARK), step(0.10, 0.02, np.minimum(u, 1 - u)))
        d = mix(d, tile(k, "#a9b67e"), step(0.55, 0.85, s / s.max()) * 0.7)
        return plain(k, d, 0.85, edgy=0.35)
    return [limb(path, rad, (7, 30), (36, 240), rings, up=(0, -0.54, 0.84)).on("tail").set(name="curl", soft=80)]


def roots():
    out = []
    for i, (x, y, z, long) in enumerate(ROOTS):
        end = V(x - 0.10, y * 1.6, z - long)
        a = V(x, y, z + 0.12)
        out.append(limb([a, a * 0.55 + end * 0.45 + (0.05, 0, 0), end], [0.070, 0.048, 0.022], (6, 5), (28, 60), spike("#6a5044", "#33262a", 0.5)).on(f"root{i}").set(name="root"))
        out.append(ball(0.066, 7, 24, amber(by=lambda c: c.N[:, 2] * 0.5 + 0.5)).scale(0.85, 0.85, 1.35).move(*(end - (0, 0, 0.05))).on(f"root{i}").set(name="sap"))
    return out


def dew_lens(textures=True):
    m = Model("dew_lens", "plants", ground=False)
    m.bone("frame", (-0.10, 0, 0.94))
    m.bone("drop", DROP, "frame")
    for i in range(2):
        m.bone(f"bead{i}", DROP, "frame")
    m.bone("iris", DROP, "frame")
    X = norm(np.cross(V(0, 1, 0), TILT))
    Y = np.cross(TILT, X)
    for k in range(PETALS):
        a = TAU * (k + 0.5) / PETALS
        m.bone(f"petal{k}", DROP + (X * math.cos(a) + Y * math.sin(a)) * RING - TILT * 0.30, "iris")
    m.bone("claw.L", (0.14, 0.62, 0.72), "frame")
    m.bone("fore.L", WINGS["fore"], "frame")
    m.bone("hind.L", WINGS["hind"], "frame")
    m.bone("tail", (-0.80, 0, 0.92), "frame")
    for i, (x, y, z, long) in enumerate(ROOTS):
        m.bone(f"root{i}", (x, y, z + 0.08), "frame")
    m.bone("tip", (1.12, 0, 0.98), "frame")
    m.add(cradle(), drop(), iris(), wings(), tail(), roots())
    import dew_lens_motion
    dew_lens_motion.clips(m)
    m.build(textures)
    return m
