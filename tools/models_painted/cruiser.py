"""The Cruiser: a galley that rows through the sky on oars of light. Its figurehead is an old king of steel: his gaze burns what it
rests on, and when he opens his mouth there is a cannon in it. What they are proud of: the king; what is mended: the hull, and one oar."""
import math

from humans_men import *
from model import Model
import cruiser_moves

WALNUT, LEAD = "#5d3a26", "#b9ab92"            # its own colours: dark wood, white lead paint gone to ivory
OARS = [0.80, 0.42, 0.04, -0.34, -0.72]
LOCK = V(0, 0.47, 1.04)
KING = V(1.50, 0, 1.06)


def planks(c, top=1.10):
    d = leather(WALNUT)(c)
    z = c.P[:, 2] - 0.05 * (c.P[:, 0] / 1.4) ** 2
    d["col"] = d["col"] * np.where(np.abs((z / 0.085) % 1 - 0.5) > 0.44, 0.58, 1.0)[:, None]
    d = lay(d, steel(LEAD)(c), ((z > 0.86) & (z < 1.00)).astype(np.float32))                                    # a white strake with the gun ports in it
    d = lay(d, gold()(c), ((np.abs(z - 0.855) < 0.014) | (np.abs(z - 1.005) < 0.014)).astype(np.float32))
    port = (np.abs((c.P[:, 0] / 0.38 + 0.395) % 1 - 0.5) < 0.13) & (np.abs(z - 0.93) < 0.042) & (np.abs(c.N[:, 1]) > 0.5) & (c.P[:, 0] < 1.0)
    d = lay(d, light(*EMBER, by=lambda c: 0.35 + 0 * c.q[:, 0])(c), port.astype(np.float32))
    return lay(d, steel(IRON_MID)(c), (z < 0.56).astype(np.float32))


def hull(m):
    m.bone("ship", (0, 0, 0.95), "root")
    m.bone("fore", (0.3, 0, 0.9), "ship")
    m.bone("aft", (-0.5, 0, 0.9), "ship")
    fore = block([(1.42, 0.0, 1.16), (1.36, 0.16, 1.14), (1.36, 0.10, 0.74), (1.05, 0.34, 1.10), (1.05, 0.22, 0.60), (0.60, 0.46, 1.06), (0.60, 0.34, 0.54), (-0.28, 0.48, 1.04), (-0.28, 0.38, 0.50), (0.60, 0.10, 0.42), (-0.28, 0.12, 0.38), (1.20, 0.0, 0.56)], 0.022, planks, both=True)
    aft = block([(-0.22, 0.48, 1.04), (-0.22, 0.38, 0.50), (-0.22, 0.12, 0.38), (-1.00, 0.45, 1.08), (-1.00, 0.34, 0.54), (-1.00, 0.10, 0.44), (-1.62, 0.36, 1.18), (-1.62, 0.22, 0.74), (-1.55, 0.05, 0.62)], 0.022, planks, both=True)
    decks = [block([(x, y, z) for x, w, z0 in ((a, wa, za), (b, wb, zb)) for y in (-w, w) for z in (z0 - 0.02, z0 + 0.022)], 0.006, lambda c: (lambda d: dict(d, col=d["col"] * np.where(np.abs((c.P[:, 1] / 0.095) % 1 - 0.5) > 0.44, 0.62, 1.0)[:, None]))(leather("#96714a")(c))) for a, wa, za, b, wb, zb in ((1.02, 0.28, 1.10, -0.26, 0.42, 1.05), (-0.24, 0.42, 1.05, -1.0, 0.40, 1.08))]
    rail = lambda pts: both(limb(pts, [0.030] * len(pts), (6, 4 * len(pts)), (30, 90), gold(), power=3))
    r1 = rail([(1.40, 0.05, 1.185), (1.33, 0.18, 1.165), (1.05, 0.350, 1.125), (0.60, 0.470, 1.085), (-0.24, 0.490, 1.065)])
    r2 = rail([(-0.24, 0.490, 1.065), (-0.62, 0.478, 1.075), (-1.00, 0.460, 1.100)])
    patch = bolted([(-0.13, -0.085), (0.12, -0.095), (0.14, 0.07), (-0.11, 0.09)], (0.44, 0.415, 0.72), (0, 1, -0.30), (0, 0.3, 1), col="#8a5a38", turn=8, thick=0.018)
    out = [fore.on("fore").set(name="fore", dens=0.95), aft.on("aft").set(name="aft", dens=0.95), decks[0].on("fore").set(name="deck", dens=0.8), decks[1].on("aft").set(name="deck2", dens=0.8), patch.on("fore")]
    return out + [p.on("fore").set(name="rail") for p in r1] + [p.on("aft").set(name="rail2") for p in r2]


def castle(m):
    """A keep for a stern: battlements, two towers, a lantern as tall as a man."""
    def wall(c):
        d = steel(LEAD)(c)
        x, y, z = c.P[:, 0], c.P[:, 1], c.P[:, 2]
        side = np.abs(c.N[:, 1]) > 0.6
        along = np.where(side, x + 1.33, y)
        gap = np.where(side, 0.215, 0.24)
        k = np.abs((along / gap) % 1 - 0.5) * gap
        win = (k < 0.050) & (z > 1.26) & (z < 1.44 - 1.1 * k) & (np.abs(c.N[:, 2]) < 0.5)
        rim = (k < 0.070) & (z > 1.24) & (z < 1.475 - 1.0 * k) & (np.abs(c.N[:, 2]) < 0.5)
        beam = ((np.abs(z - 1.20) < 0.022) | (np.abs(z - 1.50) < 0.022) | (k > gap * 0.46)) & (np.abs(c.N[:, 2]) < 0.5)
        d = lay(d, leather(WALNUT)(c), beam.astype(np.float32))
        d = lay(d, gold()(c), rim.astype(np.float32))
        d = lay(d, light(*EMBER, by=lambda c: 0.45 + 0 * x)(c), win.astype(np.float32))
        return lay(d, leather("#96714a")(c), (c.N[:, 2] > 0.7).astype(np.float32))
    keep = block([(-0.98, 0.36, 1.05), (-0.98, 0.37, 1.52), (-1.66, 0.34, 1.10), (-1.72, 0.37, 1.56), (-0.98, 0.0, 1.05)], 0.016, wall, both=True)
    crown = block([(-0.94, 0.41, 1.53), (-0.94, 0.41, 1.60), (-1.76, 0.41, 1.57), (-1.76, 0.41, 1.64)], 0.012, steel(IRON_MID, more=lambda c, d: lay(d, leather("#96714a")(c), (c.N[:, 2] > 0.7) * ((np.abs(c.P[:, 1]) < 0.33) & (c.P[:, 0] < -1.02) & (c.P[:, 0] > -1.68)).astype(np.float32))), both=True)
    teeth = []
    first = None
    spots = [(x, 0.375) for x in (-1.00, -1.20, -1.40, -1.60)] + [(-0.97, 0.13)]
    for x, y in spots:
        z = 1.60 + 0.05 * (-0.94 - x)
        t = block([(x + a, y + b, z + h) for a in (-0.055, 0.055) for b in (-0.035, 0.035) for h in (-0.02, 0.10)], 0.010, lambda c: lay(steel(IRON_MID)(c), gold()(c), (c.N[:, 2] > 0.6).astype(np.float32)))
        teeth += both(t.set(name="tooth", dens=0.7))
    towers = []
    for x, h in ((-1.68, 0.60),):
        t = lathe([(-0.42, 0.0), (-0.30, 0.085), (-0.16, 0.115), (h - 0.24, 0.115), (h - 0.20, 0.150), (h - 0.08, 0.150), (h - 0.05, 0.165), (h + 0.02, 0.120), (h + 0.24, 0.035), (h + 0.33, 0.0)], 10, 60,
                  lambda c, h=h: lay(lay(lay(steel(LEAD)(c), steel("#4b4652")(c), (c.q[:, 0] > h - 0.06).astype(np.float32)), gold()(c), ((np.abs(c.q[:, 0] - h + 0.055) < 0.020) | (c.q[:, 0] > h + 0.22) | (np.abs(c.q[:, 0] + 0.16) < 0.018)).astype(np.float32)),
                                 light(*EMBER, by=lambda c: 0.45 + 0 * c.q[:, 0])(c), ((np.abs(c.q[:, 0] - h + 0.14) < 0.035) & (np.abs((np.arctan2(c.P[:, 1] - 0.40, c.P[:, 0] - x) / TAU * 5) % 1 - 0.5) < 0.17)).astype(np.float32)), 0.006, "z").move(x, 0.40, 1.44)
        towers += both(t.set(name="tower"))
    lamp = lathe([(0.0, 0.0), (0.0, 0.055), (0.05, 0.085), (0.22, 0.095), (0.25, 0.060), (0.34, 0.0)], 8, 44, lambda c: lay(gold()(c), light("#fff2c0", "#ffb03a", by=lambda c: smooth(np.abs(np.sin(c.q[:, 1] / 0.09 * 3)) * 1.5))(c), ((c.q[:, 0] > 0.055) & (c.q[:, 0] < 0.215) & (np.abs(np.sin(c.q[:, 1] / 0.09 * 2)) > 0.25)).astype(np.float32)), 0.005, "z").move(-1.70, 0, 1.64)
    # mortars that stand in the keep: the Daybreak fires them too
    tubes = both(lathe([(0.0, 0.0), (0.0, 0.090), (0.20, 0.080), (0.24, 0.105), (0.28, 0.105), (0.28, 0.070), (0.14, 0.062), (0.14, 0.0)], 10, 48, lambda c: lay(lay(steel("#7d5228")(c), gold()(c), (c.q[:, 0] > 0.225).astype(np.float32)), plain(c, "#17141b", 0.9), ((c.q[:, 2] < 0.066) & (c.q[:, 0] > 0.10)).astype(np.float32)), 0.005, "z").rot("y", 24).move(-1.24, 0.17, 1.60))
    m.bone("pipe", (-1.12, 0.17, 1.86), "aft")
    m.bone("pipe2", (-1.12, -0.17, 1.86), "aft")
    return [p.on("aft") for p in [keep.set(name="keep"), crown.set(name="crown"), *teeth, *towers, lamp.set(name="lamp"), *[t.set(name="mortar") for t in tubes]]]


def awning(m):
    """Over the rowers: sailcloth and the owner's colour in broad stripes, on bows of walnut."""
    def fn(u, v):
        y = (0.5 - u) * 0.94
        x = 0.62 - 1.50 * v
        sag = 0.030 * np.cos(v * TAU * 3) * (1 - 0.3 * np.abs(y))
        return np.stack([x, y, 1.50 - 0.95 * y * y + sag - 0.02], -1)

    def skin(c):
        d = cloth("#c2b596")(c)
        stripe = np.abs((c.q[:, 1] / 0.50) % 1 - 0.5) < 0.25
        d = lay(d, cloth(team=1.0)(c), stripe.astype(np.float32))
        return lay(d, leather("#4a3020")(c), (np.abs(c.q[:, 0]) > 0.485).astype(np.float32))
    top = sheet(fn, (7, 10), (70, 110), 0.018, skin)
    out = [top.on(lambda q: {"fore": smooth((q[:, 0] + 0.32) / 0.12), "aft": 1 - smooth((q[:, 0] + 0.32) / 0.12)}).set(name="awning", dens=1.0, ghost=True)]
    for x in (0.60, 0.11, -0.39, -0.87):
        b = limb([(x, 0.455, 1.06), (x, 0.435, 1.26), (x, 0.26, 1.365), (x, 0.0, 1.415), (x, -0.26, 1.365), (x, -0.435, 1.26), (x, -0.455, 1.06)], [0.022] * 7, (5, 12), (20, 80), leather(WALNUT), up=(1, 0, 0))
        out.append(b.on("fore" if x > -0.3 else "aft").set(name="bow", dens=0.6))
    return out


def oars(m):
    """A shaft of ash, and for a blade a frame of steel with light in it."""
    out = []

    def oar(short=False):
        l = 0.90 if short else 1.0
        shaft = limb([(0, -0.14, 0.02), (0, 0.18, 0.0), (0, 0.52 * l, -0.01)], [0.026, 0.026, 0.020], (6, 3), (24, 50), lambda c: lay(leather("#9a7448")(c), gold()(c), (np.abs(c.P[:, 1] - LOCK[1] * 0) > 9).astype(np.float32)))
        o = [(-0.045, 0.0), (-0.085, 0.10), (-0.100, 0.36), (-0.055, 0.46), (0.055, 0.46), (0.100, 0.36), (0.085, 0.10), (0.045, 0.0)]
        if short:
            o = [(x, y * 0.82) for x, y in o]
        blade = plate(o, 0.026, corner=0.02, rim=0.008, lo=0.12, hi=0.012, skin=steel("#8a5a38", trim=0.020) if short else lambda c: lay(steel(IRON_PALE, trim=0.02)(c), light(*BLUE, by=lambda c: 0.45 - 0.35 * smooth((c.rim - 0.03) / 0.05))(c), (c.rim > 0.026).astype(np.float32)))
        blade.face((0.35, 0, 1), (0, 1, 0), (0, 0.48 * l, 0.005))
        pin = lathe([(-0.05, 0.0), (-0.05, 0.042), (0.05, 0.042), (0.05, 0.0)], 8, 28, gold(), 0.008, "z")
        return shaft, blade, pin
    for i, x in enumerate(OARS):
        at = V(x, LOCK[1], LOCK[2])
        bone = "fore" if x > -0.3 else "aft"
        m.bone(f"oar{i}.L", at, bone)
        parts = oar()
        for p, n in zip(parts, ("shaft", "blade", "lock")):
            q = p.copy().rot("x", -12).move(*at).on(f"oar{i}.L").set(name=n, ghost=True, dens=0.85)
            out.append(q)
            if i != 3:
                out.append(q.mirror())
        if i == 3:             # the one that was lost
            for p, n in zip(oar(True), ("shaft", "blade", "lock")):
                r = p.rot("x", -12).move(*at).on(f"oar{i}.L").set(name=n + "2", ghost=True, dens=0.85).mirror()
                out.append(r.set(twin=None))
    return out


def king(m):
    """He is the whole prow: a crown, a brow like a lintel, eyes of fire, and a beard of plates that is his jaw."""
    x, _, z = KING
    m.bone("head", (1.34, 0, 1.00), "fore")
    m.bone("jaw", (1.46, 0, 0.98), "head")
    m.bone("cannon", (1.45, 0, 0.93), "head")
    m.bone("tip", (1.93, 0, 1.16), "head")
    m.bone("mouth", (1.84, 0, 0.92), "cannon")
    pale = "#8f8b94"
    face = block([(1.36, 0.27, 1.38), (1.36, 0.30, 0.94), (1.42, 0.0, 1.42), (1.70, 0.24, 1.36), (1.72, 0.27, 1.12), (1.68, 0.25, 0.985), (1.80, 0.13, 1.36), (1.84, 0.13, 1.10), (1.80, 0.12, 0.985), (1.40, 0.24, 0.90)], 0.022, steel(pale, more=lambda c, d: lay(d, plain(c, "#17131a", 0.9), ((c.P[:, 2] < 1.0) & (c.N[:, 2] < -0.3)).astype(np.float32))), both=True)
    nose = block([(1.80, 0.030, 1.27), (1.82, 0.0, 1.285), (1.84, 0.055, 1.07), (1.965, 0.030, 1.075), (1.975, 0.0, 1.09), (1.85, 0.0, 1.045), (1.93, 0.020, 1.05)], 0.010, steel(pale), both=True)
    brow = block([(1.72, 0.27, 1.235), (1.70, 0.275, 1.325), (1.88, 0.02, 1.205), (1.92, 0.0, 1.235), (1.87, 0.0, 1.335), (1.86, 0.14, 1.245), (1.83, 0.14, 1.33), (1.70, 0.20, 1.22)], 0.012, steel("#c9c2b4"), both=True)
    socket = block([(1.74, 0.245, 1.115), (1.73, 0.245, 1.235), (1.865, 0.050, 1.115), (1.865, 0.050, 1.215), (1.70, 0.10, 1.12), (1.70, 0.10, 1.22)], 0.0, plain_ink)
    eye = block([(1.765, 0.225, 1.155), (1.765, 0.225, 1.205), (1.875, 0.070, 1.135), (1.875, 0.070, 1.175), (1.72, 0.12, 1.15), (1.72, 0.12, 1.20)], 0.0, light("#fff0b0", "#ff6a1c", by=lambda c: 0.6 + 0 * c.q[:, 0]), cut=0)
    m.bone("moustache", (1.84, 0, 1.03), "head")
    tash = limb([(1.90, 0.01, 1.030), (1.90, 0.12, 1.020), (1.82, 0.235, 0.965), (1.72, 0.315, 0.985), (1.70, 0.345, 1.06)], [(0.040, 0.045), (0.052, 0.055), (0.044, 0.046), (0.028, 0.030), 0.008], (7, 9), (40, 90), steel("#c9c2b4"))
    # the beard: three rows of plates that hang like tiles, over one wedge of iron
    wedge = block([(1.44, 0.24, 0.96), (1.72, 0.23, 0.96), (1.82, 0.10, 0.96), (1.44, 0.18, 0.66), (1.74, 0.13, 0.62), (1.66, 0.0, 0.40), (1.80, 0.0, 0.56)], 0.016, steel(IRON_MID, more=lambda c, d: lay(d, plain(c, "#17131a", 0.9), (c.N[:, 2] > 0.5).astype(np.float32))), both=True)
    beard = []
    for row, (zz, n, r, l) in enumerate(((0.66, 3, 0.13, 0.24), (0.79, 4, 0.21, 0.24), (0.92, 5, 0.265, 0.24))):
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * (132 / n))
            d = V(math.cos(a), math.sin(a), 0)
            w = r * 1.02 * math.radians(132 / n)
            p = plate([(-w * 0.62, 0.02), (-w * 0.66, -l * 0.45), (0, -l), (w * 0.66, -l * 0.45), (w * 0.62, 0.02)], 0.026, keel=0.22, corner=0.012, rim=0.007, lo=0.10, hi=0.012, skin=steel("#c9c2b4" if row != 1 else "#a8a29a", trim=0.012))
            beard.append(p.face(tuple(d * 1.0 + V(0, 0, -0.38)), (0, 0, 1), (1.585 + 0.03 * row + d[0] * r * 0.92, d[1] * r, zz + 0.02)))
    crown = lathe([(0.0, 0.325), (0.0, 0.350), (0.11, 0.365), (0.11, 0.335), (0.0, 0.325)], 18, 90, lambda c: lay(gold()(c), light(*EMBER, by=lambda c: 0.3 + 0 * c.q[:, 0])(c), ((np.abs((np.arctan2(c.P[:, 1], c.P[:, 0] - 1.56) / TAU * 9) % 1 - 0.5) < 0.09) & (np.abs(c.q[:, 0] - 0.055) < 0.026) & (c.q[:, 2] > 0.34)).astype(np.float32)), 0.005, "z")
    from rover import ring
    crown = ring(crown).scale(0.92, 0.84, 1).move(1.56, 0, 1.345)
    spikes = []
    for i in range(9):
        a = TAU * i / 9
        t = block([(-0.02, -0.075, 0.0), (0.016, -0.075, 0.0), (-0.02, 0.075, 0.0), (0.016, 0.075, 0.0), (0.0, 0.0, 0.20 if i % 9 == 0 else 0.15), (0.012, 0, 0.19 if i % 9 == 0 else 0.14)], 0.006, gold())
        spikes.append(t.rot("z", math.degrees(a)).move(1.56 + 0.345 * 0.92 * math.cos(a), 0.345 * 0.84 * math.sin(a), 1.45))
    cap = lathe([(0.0, 0.0), (0.0, 0.30), (0.08, 0.27), (0.17, 0.17), (0.20, 0.0)], 12, 56, steel("#5a2f28", more=lambda c, d: lay(d, gold()(c), (np.abs((c.q[:, 1] / 0.235) % 1 - 0.5) < 0.05).astype(np.float32))), 0.01, "z").scale(0.95, 0.86, 1).move(1.56, 0, 1.40)
    gun = lathe([(-0.30, 0.0), (-0.30, 0.13), (0.36, 0.13), (0.38, 0.170), (0.47, 0.175), (0.47, 0.125), (0.36, 0.105), (0.34, 0.0)], 14, 72, lambda c: lay(lay(steel("#7d5228")(c), gold()(c), ((c.q[:, 0] > 0.37) | (np.abs(c.q[:, 0] - 0.10) < 0.02)).astype(np.float32)), light(*EMBER, by=lambda c: smooth(1.2 - c.q[:, 2] / 0.10))(c), ((c.q[:, 2] < 0.110) & (c.q[:, 0] > 0.3)).astype(np.float32)), 0.007).move(1.27, 0, 0.93)
    out = [(face.set(dens=1.2), "face"), (nose, "nose"), (brow, "brow"), (crown, "kingscrown"), (cap, "cap"), *[(s, "spike") for s in spikes]]
    out = [p.on("head").set(name=n) for p, n in out] + [p.on("head").set(name=n, dens=1.3) for a, n in ((socket, "socket"), (eye, "eye")) for p in both(a)]
    out += [p.on("moustache").set(name="moustache") for p in both(tash)] + [p.on("jaw").set(name=n, ghost=True) for p, n in [(wedge, "wedge"), *[(b, "beard") for b in beard]]]
    out.append(gun.on("cannon").set(name="cannon", ghost=True, alone=True))
    # larger than life, and his chin up: he is seen from above
    at, back, big = np.array((1.34, 0, 0.98)), math.radians(-17), 1.24
    R = np.array([[math.cos(back), 0, math.sin(back)], [0, 1, 0], [-math.sin(back), 0, math.cos(back)]])
    up = lambda v: (np.asarray(v, float) - at) @ R.T * big + at
    for b in ("jaw", "cannon", "tip", "mouth", "moustache"):
        m.bones[b] = (tuple(up(m.bones[b][0])), m.bones[b][1])
    return [p.warp(up) for p in out]


def plain_ink(c):
    return plain(c, "#141018", 0.9)


def ensign(m):
    top = V(-1.80, 0, 2.30)
    m.bone("flag0", top + (-0.02, 0, -0.17), "aft")
    m.bone("flag1", top + (-0.36, 0, -0.22), "flag0")
    pole = limb([(-1.74, 0, 1.62), (-1.77, 0, 1.95), top], [0.020, 0.017, 0.014], (5, 3), (16, 40), leather(WALNUT), up=(1, 0, 0))

    def fn(u, v):
        cut = 0.20 * np.maximum(v - 0.65, 0) / 0.35 * (1 - np.abs(u - 0.5) * 2)
        return np.stack([top[0] - 0.02 - 0.74 * v + cut, 0.06 * np.sin(v * 7) * v + (u - 0.5) * 0.26, top[2] - 0.17 - 0.10 * v + (u - 0.5) * 0.32], -1)
    t = lambda q: np.clip((top[0] - q[:, 0]) / 0.74, 0, 1)
    flag = sheet(fn, (5, 7), (40, 70), 0.014, cloth(team=1.0, more=lambda c, d: emblem(d, c, (0, 0.20), 0.13, -1)))
    flag.on(lambda q: {"flag0": 1 - smooth((t(q) - 0.36) / 0.3), "flag1": smooth((t(q) - 0.36) / 0.3)})
    return [pole.on("aft").set(name="pole"), flag.set(name="ensign", ghost=True)], [("flag0", Vector(top + (-0.36, 0, -0.22))), ("flag1", Vector(top + (-0.74, 0, -0.27)))]


def cruiser(textures=True):
    return build("cruiser", textures)


def build(name, textures, more=None, **facts):
    m = Model(name, "humans", ground=False)
    m.zoom = 1.0
    m.add(hull(m), castle(m), awning(m), oars(m), king(m))
    if more:                                       # a sister ship
        m.add(more(m))
    flag, chain = ensign(m)
    m.add(flag)
    cruiser_moves.clips(m, chain, len(OARS))
    m.info["air"] = True
    m.info.update(facts)
    m.info["down"] = 1.7
    m.info["look"] = {"head": 0.35}
    m.build(textures)
    return m
