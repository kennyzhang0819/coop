"""The Dire Wolf, painted: lean and all shoulder, a coat of big painted locks, the mane ash with embers in its depth, and the
bare ribs that stand out of his back a size up, for they are what one knows him by."""
from beasts_brush import Locks, flames, furrows, glare, locked, strands, tile
from brush import *

MANE = []
for x, z, l, w, bone in ((0.47, 0.885, 0.20, 0.11, "neck"), (0.39, 0.90, 0.32, 0.15, "mane"), (0.28, 0.875, 0.40, 0.18, "mane"), (0.17, 0.83, 0.40, 0.19, "mane2"), (0.06, 0.765, 0.32, 0.17, "mane2")):
    MANE += [((x - 0.03, 0.125, z - 0.105), (-1, 0.50, -0.30), l * 0.92, w, (0.1, 1, 0.45), bone), ((x - 0.01, 0.070, z - 0.045), (-1, 0.42, 0.26), l * 1.04, w, (0.3, 0.75, 1), bone),
             ((x, 0, z - 0.03), (-1, 0, 0.66), l * 1.15, w, (0.5, 0, 1), bone)]
CHEEK = [((0.475, 0.122, 0.735), (-1, 0.50, -0.05), 0.19, 0.085, (0.2, 1, 0.2), "head"), ((0.485, 0.118, 0.680), (-1, 0.42, -0.45), 0.19, 0.085, (0.1, 1, 0), "head"), ((0.50, 0.090, 0.630), (-0.9, 0.25, -0.8), 0.15, 0.07, (0, 1, -0.2), "head")]
RUFF = [((0.41, 0.115, 0.70), (-0.75, 0.42, -0.60), 0.27, 0.13, (0, 1, 0.1), "neck"), ((0.38, 0.115, 0.61), (-0.7, 0.32, -0.9), 0.27, 0.13, (0, 1, 0), "neck"), ((0.28, 0.185, 0.55), (-0.8, 0.20, -0.75), 0.24, 0.14, (0, 1, 0), "chest"),
        ((0.39, 0.045, 0.54), (-0.45, 0.16, -1), 0.26, 0.13, (1, 0.5, -0.4), "chest")]
HAM = [((-0.25, 0.175, 0.50), (-0.9, 0.14, -0.55), 0.22, 0.13, (0, 1, 0.1), "legB.L"), ((-0.22, 0.165, 0.37), (-0.9, 0.08, -0.35), 0.17, 0.10, (0, 1, 0), "legB.L"), ((0.10, 0.190, 0.38), (-0.95, 0.08, -0.25), 0.15, 0.09, (0, 1, 0), "legF.L"),
       ((0.04, 0.05, 0.37), (-0.9, 0.05, -0.50), 0.20, 0.13, (0, 0.4, -1), "chest"), ((-0.10, 0.085, 0.43), (-0.9, 0.05, -0.40), 0.16, 0.11, (0, 1, -0.5), "body")]
TAIL = [((-0.36, 0, 0.535), (-1, 0, 0.10), 0.27, 0.12, (0.1, 0, 1), "tail"), ((-0.46, 0, 0.525), (-1, 0, 0.24), 0.30, 0.15, (0.2, 0, 1), "tail2"), ((-0.44, 0.022, 0.50), (-1, 0.20, 0.0), 0.30, 0.14, (0, 1, 0.2), "tail2"),
        ((-0.46, 0, 0.475), (-1, 0, -0.14), 0.28, 0.14, (0, 0, -1), "tail3")]


def form(hd):
    """His own clay: a keel of a chest over a tucked belly, planes of muscle at shoulder and haunch, dry legs, a long wedge of a head."""
    from beasts_kit import Clay
    c = Clay(0.006)
    f = (-1, 0, -0.35)
    c.tube([(0.32, 0, 0.55), (0.18, 0, 0.545), (0.02, 0, 0.535)], [(0.110, 0.15), (0.165, 0.215), (0.130, 0.160)], bone="chest", flow=f, tag="trunk")
    c.tube([(0.06, 0, 0.545), (-0.09, 0, 0.555), (-0.25, 0, 0.520), (-0.36, 0, 0.49)], [(0.115, 0.135), (0.085, 0.092), (0.105, 0.115), (0.05, 0.07)], bone="body", flow=f, tag="trunk")
    c.tube([(0.10, 0, 0.66), (0.22, 0, 0.72), (0.38, 0, 0.75)], [(0.10, 0.09), (0.115, 0.12), (0.095, 0.11)], k=0.07, bone="neck", flow=(-1, 0, -0.5), tag="trunk")
    side = dict(sides=True, tag="trunk")
    c.muscle((0.11, 0.075, 0.77), (0.28, 0.165, 0.48), 0.100, 0.62, k=0.018, bone="legF.L", flow=(-0.6, 0, -1), **side)
    c.muscle((0.33, 0.035, 0.49), (0.24, 0.12, 0.34), 0.075, 0.85, k=0.018, bone="chest", flow=(-0.5, 0, -1), **side)
    c.muscle((-0.19, 0.055, 0.620), (-0.31, 0.145, 0.40), 0.112, 0.66, k=0.018, bone="legB.L", flow=(-0.6, 0, -1), **side)
    for i, x in enumerate((0.055, -0.005, -0.060)):      # his last ribs still lie under the hide
        c.tube([(x + 0.03, 0.095 - 0.012 * i, 0.635), (x, 0.140 - 0.018 * i, 0.545), (x + 0.01, 0.110 - 0.016 * i, 0.455)], [0.012, 0.018, 0.011], k=0.022, bone="chest" if i < 2 else "body", flow=f, **side)
    fl = dict(sides=True, tag="limbF")
    c.muscle((0.26, 0.155, 0.53), (0.105, 0.175, 0.335), 0.085, 0.80, k=0.018, bone="legF.L", flow=(-0.6, 0, -1), **fl)
    c.ball((0.098, 0.172, 0.350), (0.032, 0.026, 0.032), k=0.02, bone="foreF.L", flow=(-0.6, 0, -1), **fl)
    c.tube([(0.120, 0.170, 0.350), (0.160, 0.177, 0.27), (0.182, 0.176, 0.19), (0.195, 0.175, 0.13)], [(0.046, 0.058), (0.052, 0.062), (0.034, 0.040), (0.034, 0.036)], k=0.02, bone="foreF.L", flow=(-0.35, 0, -1), **fl)
    c.tube([(0.195, 0.175, 0.135), (0.225, 0.175, 0.055)], [(0.038, 0.040), (0.052, 0.042)], k=0.018, bone="pawF.L", flow=(0.2, 0, -1), **fl)
    bl = dict(sides=True, tag="limbB")
    c.muscle((-0.28, 0.120, 0.50), (-0.185, 0.155, 0.29), 0.098, 0.72, k=0.018, bone="legB.L", flow=(-0.4, 0, -1), **bl)
    c.tube([(-0.195, 0.150, 0.31), (-0.27, 0.155, 0.255), (-0.365, 0.155, 0.190)], [(0.048, 0.060), (0.044, 0.056), (0.024, 0.030)], k=0.02, bone="shinB.L", flow=(-0.7, 0, -1), **bl)
    c.ball((-0.392, 0.155, 0.200), (0.030, 0.020, 0.022), k=0.018, bone="pawB.L", d=(-1, 0, 0.5), flow=(0.1, 0, -1), **bl)
    c.tube([(-0.37, 0.155, 0.19), (-0.345, 0.155, 0.11), (-0.31, 0.155, 0.055)], [(0.027, 0.034), (0.029, 0.032), (0.044, 0.038)], k=0.018, bone="pawB.L", flow=(0.1, 0, -1), **bl)
    for b, x, y in (("pawF.L", 0.225, 0.175), ("pawB.L", -0.31, 0.155)):
        for dy, dx in hd.TOES:
            c.tube([(x, y + dy * 0.5, 0.055), (x + dx * 0.75, y + dy, 0.052), (x + dx, y + dy * 1.1, 0.030)], [(0.022, 0.028), (0.025, 0.033), (0.021, 0.024)], k=0.008, bone=b, flow=(1, 0, -0.6), sides=True, tag="limbF" if b == "pawF.L" else "limbB", n=4)
    c.tube([(-0.33, 0, 0.53), (-0.44, 0, 0.50)], [(0.05, 0.05), (0.035, 0.04)], k=0.04, bone="tail", flow=(-1, 0, 0), tag="trunk")
    first = len(c.lumps)
    h = dict(bone="head", tag="head")
    c.ball((0.440, 0, 0.745), (0.115, 0.090, 0.085), k=0.05, flow=(-1, 0, 0.1), **h)
    c.tube([(0.49, 0, 0.722), (0.58, 0, 0.703), (0.655, 0, 0.690), (0.722, 0, 0.680)], [(0.058, 0.056), (0.036, 0.042), (0.027, 0.034), (0.022, 0.026)], k=0.022, flow=(-1, 0, 0), up=(0, 0, 1), **h)
    c.ball((0.445, 0.074, 0.700), (0.085, 0.040, 0.052), k=0.016, d=(1, -0.35, 0.1), flow=(-1, 0.35, -0.35), sides=True, **h)
    # brows: one hard ridge that falls steeply to the nose, the eye in its shadow
    c.tube([(0.440, 0.078, 0.822), (0.505, 0.064, 0.806), (0.572, 0.030, 0.760)], [(0.013, 0.015), (0.015, 0.016), (0.009, 0.010)], k=0.012, flow=(-1, 0.4, 0.5), sides=True, **h)
    c.tube([(0.530, 0.083, 0.722), (0.475, 0.100, 0.722)], [0.014, 0.016], k=0.012, flow=(-1, 0.4, 0), sides=True, **h)      # cheekbone
    c.tube([(0.590, 0, 0.742), (0.700, 0, 0.707)], [(0.014, 0.012), (0.012, 0.010)], k=0.014, flow=(-1, 0, 0), **h)
    c.tube([(0.600, 0.040, 0.668), (0.66, 0.036, 0.676), (0.712, 0.022, 0.662)], [(0.014, 0.020), (0.015, 0.022), (0.011, 0.016)], k=0.010, flow=(-1, 0, 0.2), sides=True, **h)      # lips
    c.ball((0.728, 0, 0.697), (0.017, 0.019, 0.015), k=0.005, **h)
    c.ball((0.741, 0.011, 0.695), 0.006, k=0.005, cut=True, sides=True, **h)
    c.ball(hd.EYE0 + norm(hd.LOOK[None])[0] * 0.012, 0.022, k=0.008, cut=True, sides=True, **h)
    c.tube([(0.5, 0, 0.615), (0.70, 0, 0.625)], [(0.036, 0.022), (0.022, 0.018)], k=0.01, cut=True, **h)
    c.tube([(0.405, 0.064, 0.795), (0.375, 0.096, 0.865), (0.325, 0.128, 0.945)], [(0.043, 0.020), (0.037, 0.015), (0.004, 0.004)], k=0.016, bone="ear.L", flow=(-0.3, 0.2, 1), up=(0.9, 0.35, 0.35), sides=True, tag="limbear")
    c.tube([(0.432, 0.078, 0.812), (0.397, 0.108, 0.868), (0.352, 0.130, 0.922)], [(0.029, 0.012), (0.025, 0.010), (0.003, 0.004)], k=0.005, bone="ear.L", up=(0.9, 0.35, 0.35), cut=True, sides=True)
    hd.enlarge(c, first)
    return c.fire()


def embers():
    """His mane: ash, black where it has burnt longest, pale at the points; and deep between the locks it still glows."""
    hair = strands("#1c1a1a", tip=1.7, root=0.55, vary=0.30)

    def skin(c):
        d = hair(c)
        t, no = c.q[:, 2], c.q[:, 0]
        hot = step(0.40, 0.20, t + 0.10 * np.sin(c.q[:, 1] * 5 + no * 17))
        a = mix(tile("#a8300c", c.n), tile("#f08a24", c.n), step(0.5, 0.9, hot))
        d["col"] = mix(d["col"], a, hot).astype(np.float32)
        d["col"] = mix(d["col"], tile("#8a7f74", c.n), step(0.80, 0.90, t + 0.05 * np.sin(c.q[:, 1] * 9 + no * 30)) * 0.8).astype(np.float32)
        d["emit"] = (0.75 * hot).astype(np.float32)
        return d
    return skin


def war(P):
    """1 where somebody laid paint on him: with a whole hand down the spine, with three fingers over each haunch."""
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    wob = 0.010 * np.sin(x * 40) + 0.006 * np.sin(x * 95 + 1)
    spine = step(0.100, 0.086, y + wob) * step(0.12, 0.10, x) * step(-0.37, -0.35, x) * step(0.50, 0.53, z)
    s = x + 0.55 * (z - 0.45)
    k = (s + 0.335) / 0.062
    i = np.floor(k)
    bars = step(0.37, 0.31, np.abs(k - i - 0.5) + 2.0 * np.clip(0.385 - z, 0, 1)) * (i >= 0) * (i <= 2) * step(0.055, 0.070, y) * step(0.31, 0.34, z + 0.02 * i) * step(0.03, 0.0, x)
    return np.maximum(spine, bars)


def brow(P):
    """The same paint, one thumb wide at the nose and three at the brow."""
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    wide = 0.020 + 0.030 * step(0.60, 0.44, x) + 0.005 * np.sin(x * 90)
    return step(wide + 0.005, wide - 0.003, y) * step(0.0, 0.02, z - (0.60 - 0.55 * np.clip(x - 0.44, 0, 1))) * step(0.66, 0.64, x)


def coat(hd):
    """Four clean zones: a dark saddle, a slate flank, ash on belly, cheeks and the insides, dark socks."""
    def g(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        t = lambda c: tile(c, len(P))
        q = (np.column_stack([x, y, z]) - hd.PIV) / hd.S + hd.PIV
        wob = 0.016 * np.sin(x * 19) + 0.010 * np.sin(x * 43 + y * 30)
        face = step(0.40, 0.46, q[:, 0]) * step(0.58, 0.62, q[:, 2])
        a = t("#55514f")
        a = mix(a, t("#877d72"), step(0.455, 0.41, z + wob - 0.10 * np.abs(x - 0.1)) * step(0.30, 0.36, z) * 0.9)
        a = mix(a, t("#232025"), step(0.545, 0.60, z + wob - 0.10 * np.clip(x, 0, 1)) * step(0.36, 0.26, x))
        a = mix(a, t("#2b272a"), step(0.23, 0.15, z + wob))
        # the face: dark bridge and brow, pale cheek and lip
        f = mix(t("#857b72"), t("#b5a794"), step(0.738, 0.712, q[:, 2] + 0.10 * (q[:, 0] - 0.55)) * step(0.018, 0.040, q[:, 1]))
        f = mix(f, t("#1f1b20"), np.maximum(step(0.016, 0.006, q[:, 1]) * step(0.68, 0.70, q[:, 2]) * step(0.66, 0.60, q[:, 0]) * 0.8, step(0.045, 0.060, q[:, 1]) * step(0.775, 0.796, q[:, 2]) * step(0.58, 0.54, q[:, 0])))
        a = mix(a, f, face)
        a = mix(a, t("#232025"), step(0.815, 0.85, q[:, 2]) * step(0.05, 0.065, q[:, 1]) * step(0.46, 0.44, q[:, 0]) * 0.9)      # ears
        return mix(a, t("#17131a"), step(0.046, 0.030, np.linalg.norm(q - hd.EYE0, axis=1)))
    return g


def wolf(textures=True):
    import wolf as hd
    hd.EYE0 = hd.v3(0.533, 0.063, 0.752)
    hd.LOOK = hd.v3(0.72, 0.62, 0.30)
    hd.EYE = hd.H(*hd.EYE0)
    hd.coat = col = coat(hd)
    clay = form(hd)
    hd.body = lambda: clay
    hd.iris = lambda at, look, r: glare(at, look, r, up=(0.45, -0.35, 1), high=0.74, wide=1.0)
    m = take("wolf")
    without(m, "lock")
    q0 = lambda P: (P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1)) - hd.PIV) / hd.S + hd.PIV
    head = lambda P: step(0.38, 0.44, q0(P)[:, 0]) * step(0.56, 0.60, q0(P)[:, 2])
    leg = lambda P: step(0.38, 0.26, P[:, 2])
    bare = lambda P, N: (1 - step(0.54, 0.62, q0(P)[:, 0]) * head(P)) * (1 - head(P) * step(0.80, 0.83, q0(P)[:, 2])) * (1 - step(0.048, 0.030, np.linalg.norm(q0(P) - hd.EYE0, axis=1))) * (1 - 0.9 * step(0.09, 0.05, P[:, 2]))
    size = lambda P: 0.20 - 0.105 * head(P) - 0.075 * leg(P)
    locks = Locks(clay, 620, size, lambda P: size(P) * 0.40, lambda P, N: 0.35 + 0.65 * np.maximum(head(P), leg(P)), 3)
    line = furrows(clay, 0.010, ("trunk", "limbF", "limbB"))
    nose = lambda P: step(0.712, 0.717, q0(P)[:, 0]) * step(0.682, 0.686, q0(P)[:, 2])

    def skin(c):
        q = q0(c.P)
        a = col(c.P)
        a = mix(a, tile("#7a3a38", c.n), step(0.655, 0.640, q[:, 2]) * step(0.50, 0.53, q[:, 0]) * step(0.58, 0.60, q[:, 2]))
        a = mix(a, tile("#0a080a", c.n), nose(c.P))
        a = a * (1 - 0.40 * line(c.P) * (1 - head(c.P)))[:, None]
        k = np.maximum(war(c.P) * (1 - head(c.P)), brow(c.P) * head(c.P))
        a = mix(a, tile((0.46, 0.45, 0.47), c.n), k)
        d = paint.plain(c, a, 0.9, 0.0, 0.0, edgy=0.55)
        d["team"] = k.astype(np.float32)
        return d
    trunk = m.parts[0]
    trunk.skins[0] = locked(skin, locks, lambda P, N: bare(P, N) * (1 - 0.25 * head(P)))
    stump = [p for p in m.parts if p.bone == "rib1.R"]
    assert len(stump) == 1
    stump[0].skins = [hd.bone("#dccba4", "#a08868", "#b89a78", 0.17, 0.5)]
    m.add(flames(MANE, embers(), "mane", hook=0.16), flames(RUFF, strands("#7d736b"), "ruff"), flames(CHEEK, strands("#a39585"), "cheek"), flames(HAM, strands("#444043"), "ham"), flames(TAIL, strands("#3c383c", tip=2.1), "brush"))
    ribs = {f"rib{i}.{s}": 1.25 for i in range(4) for s in "LR"}
    swell(m, {"head": 1.14, "jaw": (1.14, "head"), "ear.L": (1.14, "head"), "ear.R": (1.14, "head"), "pawF.L": 1.22, "pawF.R": 1.22, "pawB.L": 1.18, "pawB.R": 1.18, "tip": (1.14, "head"), **ribs})
    for p in m.parts:
        if p.ghost and p.bone in ("head",):
            p.name = "eye"
    grow(m, {"eye": 1.18})
    m.zoom = 0.975      # no longer than his place allows
    m.build(textures)
    return m
