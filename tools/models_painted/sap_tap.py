"""The Sap Tap: a cask that grew. Staves of bark stand in a ring round a well of sap, hoops of vine hold them, one of them the
owner's; from a spout it drips into a cup of leaves. Who taps it is a woodpecker on the last dead bough, with a crest of the owner's.
It looks along -y, as all houses do."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

MID = V(0, 0.25, 0)
STAVES = 9
TIPS = (1.72, 1.92, 1.80, 2.02, 1.86, 2.08, 1.78, 1.96, 1.84)
CUP = V(0, -1.06, 0.10)
SPOUT = V(0, -0.62, 1.02)
SNAG = [V(0.62, 0.52, 1.20), V(0.88, 0.46, 1.90), V(0.92, 0.36, 2.55), V(0.82, 0.30, 3.05)]
BIRD, BIG, YAW = V(0.33, 0.26, 2.34), 1.25, -14.0
NECK = V(0.02, 0, 0.27)
GREEN, GREEN_DARK, GREEN_PALE = "#4a7a4e", "#22432f", "#93b377"


def ring(a, r, z):
    return MID + V(math.cos(a) * r, math.sin(a) * r, z)


def stave_at(i):
    return -math.pi / 2 + TAU * i / STAVES


def put(v):
    """From the bird's own frame, where it looks along +x, into the model's."""
    y = math.radians(YAW)
    x = np.atleast_2d(np.asarray(v, float)) * BIG
    return np.column_stack([x[:, 0] * math.cos(y) - x[:, 1] * math.sin(y), x[:, 0] * math.sin(y) + x[:, 1] * math.cos(y), x[:, 2]]) + BIRD


def own(P):
    y = math.radians(-YAW)
    x = (P - BIRD) / BIG
    return np.column_stack([x[:, 0] * math.cos(y) - x[:, 1] * math.sin(y), x[:, 0] * math.sin(y) + x[:, 1] * math.cos(y), x[:, 2]])


def sap(at, r):
    """A pool: rings that go out from where it wells up."""
    def skin(c):
        x, y = (c.P[:, 0] - at[0]) / r, (c.P[:, 1] - at[1]) / r
        q, n = np.hypot(x, y), hand(c.P, 0.45 * r, 4)
        k = np.sin(2 * np.arctan2(y, x) - 7.5 * q + 1.2 * n)          # two arms that wind inward
        a = mix(tile(c, "#ee861a"), tile(c, "#ffb640"), step(-0.15, 0.05, k))
        a = mix(a, tile(c, "#ffdc86"), step(0.62, 0.76, k) * step(0.95, 0.7, q))
        a = mix(a, tile(c, "#b9500f"), step(0.84, 0.92, q + 0.06 * n))
        d = plain(c, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.75
        return d
    return skin


def cask():
    out = []
    for i in range(STAVES):
        a = stave_at(i)
        top = TIPS[i]
        d = V(math.cos(a), math.sin(a), 0)
        t = V(-math.sin(a), math.cos(a), 0) * (0.05 if i % 2 else -0.04)
        p = [ring(a, 1.02, 0.02), ring(a, 0.95, 0.45) + t * 0.3, ring(a, 0.91, 1.00) + t * 0.6, ring(a, 0.90, 1.45) + t, ring(a, 1.00, top) + t * 1.5]
        g = ("#6a4a3b", "#5d4137", "#74543f")[i % 3]
        out.append(leaf(p, 0.375, [d, d, d, d - V(0, 0, 0.15), d - V(0, 0, 0.5)], cup=0.55, keel=0.04, profile=[0.98, 0.97, 0.98, 1.0, 1.0, 0.90, 0.58, 0.10], thick=0.085, lo=(6, 8), puff=0, hi=(70, 170), skin=husk(g, "#38272b", "#c9ab82", 0.022, lit=1 if i % 2 else -1)).on(f"stave{i}").set(name="stave", dens=0.85))
    # dark within, and the sap
    out.append(lathe([(0.1, 0.90), (1.30, 0.84), (1.34, 0.80), (1.34, 0.0)], 18, 60, lambda c: plain(c, tile(c, "#2a1a1c"), 0.9, edgy=0.0), axis="z").move(*MID).on("hoops").set(name="lining", dens=0.4))
    out.append(ball(0.84, 14, 60, sap(MID, 0.84)).scale(1, 1, 0.10).move(*(MID + (0, 0, 1.40))).on("pool").set(name="sap", dens=0.9, alone=True))
    for k, (x, y, r) in enumerate(((-0.34, -0.10, 0.15), (0.20, -0.34, 0.11), (0.10, 0.24, 0.13))):
        out.append(ball(r, 8, 28, amber("#fff0b4", "#ffae38")).move(*(MID + (x, y, 1.43))).on(f"bubble{k}").set(name="bubble", ghost=True, alone=True))
    # hoops: two of twisted vine, between them the owner's
    for z, r, team in ((0.42, 1.035, 0), (1.28, 0.985, 0), (0.86, 0.990, 1)):
        if team:
            def band(c):
                a = np.repeat(np.full((c.n, 1), 0.50, np.float32), 3, 1)
                k = np.sin(np.arctan2(c.P[:, 1] - MID[1], c.P[:, 0]) * 27 + 30 * (c.P[:, 2] - 0.86))
                a = a * (0.86 + 0.24 * step(-0.2, 0.2, k))[:, None]
                return plain(c, a, 0.8, edge="#b0b0b0", edgy=0.5, team=np.ones(c.n, np.float32))
            path = [ring(TAU * k / 24, r + 0.012 * math.sin(k * 2.1), z + 0.02 * math.sin(k * 1.7)) for k in range(24)]
            out.append(strap(path, [p - MID - (0, 0, p[2]) for p in path], 0.24, 0.045, band, closed=True, lo=27, hi=170).on("hoops").set(name="hoop", dens=0.9))
            continue
        for q in (0, math.pi):
            path = [ring(a, r + 0.040 * math.cos(6 * a + q), z + 0.050 * math.sin(6 * a + q) + 0.02 * math.sin(2 * a)) for a in np.linspace(0, TAU, 40)]
            out.append(limb(path, [0.050] * 40, (5, 40), (16, 220), spike("#8a9a5c", "#4a5c3c", 0.0), caps=(False, False)).on("hoops").set(name="vine", dens=0.55))
    return out


def roots():
    l = []
    for i, (a, far) in enumerate(((-40, 1.42), (8, 1.46), (52, 1.34), (100, 1.16), (142, 1.40), (182, 1.46), (222, 1.42))):
        a = math.radians(a)
        d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * (-1) ** i
        o = MID
        l.append(Limb([o + d * 0.80 + (0, 0, 0.52), o + d * 1.00 + (0, 0, 0.30), o + d * 1.22 + s * 0.10 + (0, 0, 0.14), o + d * far + s * 0.04 + (0, 0, 0.03)], [0.17, 0.19, 0.14, 0.03], 0.022, 3, 0.09))
    l.append(Limb([MID + (0, 0, 0.0), MID + (0, 0, 0.30)], [0.86, 0.80], 0.02, 0, 0.12))
    out = [grown(l, 1900, 0.04, 0.015, wood(moss=0.3, foot=0.3), cut=lambda x: np.maximum(0.004 - x[:, 2], np.minimum(x[:, 2] - 0.20, 0.72 - np.hypot(x[:, 0], x[:, 1] - MID[1])))).on("root").set(name="roots", dens=0.7, reach=0.07)]
    # the last dead bough, broken off, with one green twig
    l = [Limb(SNAG, [0.24, 0.20, 0.165, 0.115], 0.020, 2, 0.09), Limb([SNAG[2] * 0.6 + SNAG[1] * 0.4, SNAG[2] + (0.22, 0.05, 0.10), SNAG[2] + (0.34, 0.06, 0.36)], [0.10, 0.065, 0.035], 0.010, 2, 0.06)]
    out.append(grown(l, 620, 0.03, 0.011, wood("#8d8070", "#4c4040", "#c0b299")).on("snag").set(name="snag", dens=0.8, reach=0.06))
    e = SNAG[2] + V(0.34, 0.06, 0.34)
    out += fronds([(e, (0.55, -0.35, 0.45), 0.52, 0.17, (-0.2, -0.3, 1), blade(GREEN, GREEN_DARK, GREEN_PALE), "twig", 0.08),
                   (e, (0.15, 0.6, 0.55), 0.44, 0.15, (0, -0.4, 1), blade(GREEN, GREEN_DARK, GREEN_PALE, lit=-1), "twig", 0.06)], "twig")
    return out


def tap():
    o = SPOUT
    out = [limb([o + (0, 0.16, 0.02), o + (0, -0.10, 0.03), o + (0, -0.30, 0.02), o + (0, -0.42, -0.10), o + (0, -0.44, -0.26)], [0.15, 0.125, 0.115, 0.115, 0.135], (10, 9), (44, 90), spike("#a5835c", "#573c32", 0.16)).on("tap").set(name="spout", dens=1.0)]
    out.append(ball(0.105, 9, 30, amber()).scale(1, 1, 0.5).move(*(o + (0, -0.44, -0.27))).on("tap").set(name="mouth", dens=0.7))
    # its handle: a cross of two leaves of the owner's
    h = o + V(0, -0.20, 0.14)
    out.append(lathe([(-0.05, 0.0), (-0.05, 0.055), (0.14, 0.045), (0.14, 0.0)], 7, 24, spike("#a5835c", "#573c32", 0.1), axis="z").move(*h).on("handle").set(name="stem"))
    for q in (1, -1):
        out.append(leaf([h + (0, 0, 0.12), h + (q * 0.14, -0.02, 0.18), h + (q * 0.30, -0.04, 0.17), h + (q * 0.42, -0.05, 0.10)], 0.125, (0, -0.25, 1), cup=0.5, keel=0.1, profile="petal", thick=0.030, lo=(5, 6), puff=0, veins=4, skin=blade(team=1.0, rim=0.7, lit=q)).on("handle").set(name="handle", dens=1.0))
    # the cup of leaves
    for k in range(7):
        a = TAU * k / 7 + 0.45
        d = V(math.cos(a), math.sin(a), 0)
        p = [CUP + d * 0.08 - (0, 0, 0.06), CUP + d * 0.30 + (0, 0, 0.02), CUP + d * 0.43 + (0, 0, 0.18), CUP + d * 0.53 + (0, 0, 0.30)]
        out.append(leaf(p, 0.25, [V(0, 0, 1), norm(V(0, 0, 1) - d * 0.3), norm(V(0, 0, 0.7) - d), norm(V(0, 0, 0.9) - d)], cup=-0.35, keel=-0.05, profile="broad", thick=0.030, lo=(5, 6), puff=0, veins=5, skin=blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.6, lit=1 if k % 2 else -1)).on("cup").set(name="cup", dens=0.8))
    out.append(ball(0.38, 10, 44, sap(CUP, 0.38)).scale(1, 1, 0.16).move(*(CUP + (0, 0, 0.12))).on("cupful").set(name="cupful", dens=0.9, alone=True))
    for k in (0, 1):
        m = o + V(0, -0.44, -0.34)
        out.append(lathe([(-0.10, 0.0), (-0.07, 0.055), (0.0, 0.070), (0.06, 0.045), (0.17, 0.0)], 7, 24, amber(), axis="z").move(*m).on(f"drop{k}").set(name="drop", ghost=True, alone=True))
    return out


def bird():
    def coat(c):
        p = own(c.P)
        n = 0.05 * hand(c.P, 0.12, 3)
        a = mix(tile(c, "#2f2724"), tile(c, "#51443c"), step(0.2, 0.5, c.N[:, 2]))
        belly = step(0.015, 0.045, p[:, 0] - 0.10 * np.abs(p[:, 1]) + n - 0.03 - 0.10 * np.clip(-p[:, 2], 0, 1)) * step(0.27, 0.22, p[:, 2])
        a = mix(a, mix(tile(c, "#cdbf9f"), tile(c, "#8f7d68"), step(0.1, 0.4, np.sin(p[:, 2] * 60 + 20 * np.abs(p[:, 1]))) * step(0.12, 0.05, p[:, 2])), belly)
        cheek = step(0.060, 0.048, np.abs(p[:, 2] - 0.385 + 0.25 * (p[:, 0] - 0.05))) * step(0.055, 0.075, np.abs(p[:, 1]))
        a = mix(a, tile(c, "#e2d8c0"), cheek)
        d = np.hypot(p[:, 0] - 0.115, p[:, 2] - 0.475) * (np.abs(p[:, 1]) > 0.04)
        eye = step(0.050, 0.042, d) * (np.abs(p[:, 1]) > 0.04)
        a = mix(a, tile(c, "#f4e9cf"), eye)
        a = mix(a, tile(c, "#1a1412"), step(0.029, 0.022, d) * (np.abs(p[:, 1]) > 0.04))
        return plain(c, a, 0.8, 0.0, 0.0, edge="#8a7a6a", edgy=0.3)

    def L(path, r):
        return Limb(put(path), [x * BIG for x in r], 0.004, 0, 0.05)
    out = [grown([L([(0.05, 0, -0.26), (0.03, 0, -0.06), (0.01, 0, 0.12), (0.02, 0, 0.28)], [0.085, 0.165, 0.175, 0.115])], 340, 0.02, 0.008, coat).on("bird").set(name="bird", dens=1.3),
           grown([L([(0.02, 0, 0.26), (0.03, 0, 0.36), (0.05, 0, 0.45)], [0.10, 0.125, 0.150])], 360, 0.02, 0.008, coat).on("birdhead").set(name="bird head", dens=1.6)]
    out.append(limb(put([(0.15, 0, 0.44), (0.27, 0, 0.435), (0.38, 0, 0.42)]), [0.070, 0.045, 0.006], (7, 4), (28, 40), spike("#d8c9a6", "#6a5f5a", 0.15)).on("birdhead").set(name="beak", dens=1.3))
    R = lambda v: put([v])[0] - BIRD
    for k, (x, l, w, z) in enumerate(((0.06, 0.30, 0.085, 0.57), (-0.03, 0.34, 0.085, 0.55), (-0.09, 0.28, 0.075, 0.48))):
        p = put([(x, 0, z - 0.05), (x - 0.10, 0, z + 0.08), (x - 0.10 - l * 0.55, 0, z + 0.10), (x - 0.12 - l, 0, z + 0.04)])
        out.append(leaf(p, w * BIG, norm(R((0.1, 0, 1))), cup=1.1, keel=0.1, profile="blade", thick=0.045, lo=(5, 5), puff=0, veins=4, skin=blade(team=1.0, rim=0.5, veins=0.2)).on("birdhead").set(name="crest", dens=1.1))

    def quill(c, info):
        t, s, w = where_on(c, info)
        a = mix(tile(c, "#2f2724"), tile(c, "#54473f"), step(-0.05, 0.05, c.q[:, 0]))
        bar = np.abs((t * 5.0 - 0.5 * s) % 1 - 0.5) * 2
        a = mix(a, tile(c, "#d9cfb8"), step(0.66, 0.74, bar) * step(0.25, 0.35, t) * step(0.96, 0.88, t))
        return plain(c, a, 0.8, 0.0, 0.0, edge="#8a7a6a", edgy=0.3)
    for q, s in ((1, "L"), (-1, "R")):
        o = norm(R((-0.15, q, 0.1)))
        p = put([(0.03, q * 0.13, 0.20), (-0.03, q * 0.19, 0.05), (-0.04, q * 0.17, -0.17), (-0.03, q * 0.09, -0.40)])
        out.append(leaf(p, 0.135 * BIG, [o, o, o, o], cup=0.9, keel=0.05, profile="blade", thick=0.035, lo=(5, 6), puff=0, skin=quill).on(f"wing.{s}").set(name="wing", dens=1.2))
        p = put([(0.03, q * 0.02, -0.24), (0.06, q * 0.045, -0.40), (0.16, q * 0.06, -0.60)])
        out.append(leaf(p, 0.060 * BIG, norm(R((-1, q * 0.5, 0))), cup=0.5, keel=0.1, profile="blade", thick=0.020, lo=(3, 4), puff=0, skin=quill).on("bird").set(name="tail", dens=0.9))
        out.append(limb(put([(0.12, q * 0.09, -0.14), (0.24, q * 0.10, -0.17), (0.35, q * 0.06, -0.08)]), [0.050, 0.036, 0.018], (5, 4), (18, 24), spike("#a08f78", "#5d5048", 0.1)).on("bird").set(name="foot"))
    return [p.set(ghost=True) for p in out]


def sap_tap(textures=True):
    m = Model("sap_tap", "plants", size=1024)
    m.zoom = 0.95
    m.bone("well", (*MID[:2], 0.0))
    for i in range(STAVES):
        m.bone(f"stave{i}", ring(stave_at(i), 1.0, 0.06), "well")
    m.bone("hoops", (*MID[:2], 0.0), "well")
    m.bone("pool", MID + (0, 0, 1.30), "well")
    m.bone("glow", MID + (0, 0, 1.55), "pool")
    for k, (x, y) in enumerate(((-0.34, -0.10), (0.20, -0.34), (0.10, 0.24))):
        m.bone(f"bubble{k}", MID + (x, y, 1.38), "pool")
    m.bone("snag", SNAG[0], "root")
    m.bone("leaf", SNAG[2] + V(0.34, 0.06, 0.34), "snag")
    m.bones["twig"] = (tuple(SNAG[2] + V(0.34, 0.06, 0.34)), "snag")
    m.bone("bird", put([(0.10, 0, -0.14)])[0], "snag")
    m.bone("birdhead", put([NECK])[0], "bird")
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"wing.{s}"] = (tuple(put([(0.03, q * 0.13, 0.20)])[0]), "bird")
    m.bone("tap", SPOUT + (0, 0.1, 0), "root")
    m.bone("handle", SPOUT + (0, -0.20, 0.14), "tap")
    for k in (0, 1):
        m.bone(f"drop{k}", SPOUT + (0, -0.44, -0.17), "root")
    m.bone("cup", CUP)
    m.bone("cupful", CUP + (0, 0, 0.10), "cup")
    m.add(cask(), roots(), tap(), bird())
    import sap_tap_motion
    sap_tap_motion.clips(m)
    m.build(textures)
    return m
