"""The Blight's tower against what walks: an angler. He drowned at his own pond and fishes on; the growth is his rod, its light the bait, and he
casts for whoever comes by on the road. In the basket is what he has caught: a helmet, a boot, a sword. He and the rod turn to whom he
strikes (bone `head`), pond and jetty stay. The owner's colour is his sou'wester."""
from blight_houses import *
from blight_rails import brass
from model import *
from stone_brother import boulder

DECK = 0.34
SEAT = V(-0.26, 0, DECK + 0.36)
HIP = SEAT + V(0, 0, 0.06)
CHEST = SEAT + V(0.0, 0, 0.46)
SKULL = SEAT + V(0.07, 0, 0.74)
ROD = [V(-0.02, 0, 0.84), V(0.16, 0, 1.28), V(0.34, 0, 1.78), V(0.53, 0, 2.22), V(0.73, 0, 2.42), V(0.85, 0, 2.40)]
LINE2 = ROD[-1] + V(0, 0, -0.52)
LAMP = ROD[-1] + V(0, 0, -1.06)
SH = CHEST + V(0.02, 0.19, 0.03)
EL = CHEST + V(0.16, 0.27, -0.20)
GRIPS = (V(0.11, 0.035, 1.17), V(0.025, -0.035, 0.95))  # his left hand higher, his right at the butt


def planks(c):
    n = noise(c.P * (0.35, 1, 1), 0.14, 2, 3)
    return plain(c, mix(tile(c, "#4b443f"), tile(c, "#837769"), step(0.3, 0.68, n)), 0.95, edge="#bbae9a", edgy=0.7)


def pond():
    c = Clay()

    def fn(P):
        a = np.arctan2(P[:, 1], P[:, 0])
        r = np.hypot(P[:, 0], P[:, 1]) / 0.98 / (1 + 0.03 * np.sin(3 * a + 1) + 0.02 * np.sin(5 * a))
        top = np.interp(r, [0, 0.74, 0.80, 0.87, 1.0, 1.04], [-0.01, -0.01, 0.09, 0.13, 0.01, -0.06])
        return np.maximum((P[:, 2] - top) * 0.6, -P[:, 2] - 0.05)
    c.field(fn, (-1.06, -1.06, -0.05), (1.06, 1.06, 0.25), "ground")
    c.dent = lambda P: -0.025 * (noise(P, 0.2, 2, 9) - 0.5)
    bank = lambda c_: plain(c_, mix(tile(c_, "#3f342f"), mix(tile(c_, "#424a33"), tile(c_, "#5d6443"), step(0.4, 0.6, c_.noise(0.2, 2, 4))), step(0.82, 0.87, np.hypot(c_.P[:, 0], c_.P[:, 1]) / 0.98 + 0.08 * (c_.noise(0.2, 2, 8) - 0.5))), 1.0, edge="#949a6c", edgy=0.35)
    out = [mould(c, 420, 0.020, bank, reach=0.06).on("ground").set(name="bank", dens=0.6)]

    def water(c_):
        r = np.hypot(c_.P[:, 0] - 0.2, c_.P[:, 1] + 0.1)
        ring = step(0.012, 0.004, np.abs((r / 0.17) % 1 - 0.5) * 0.17 - 0.0) * step(0.62, 0.30, r)
        d = plain(c_, mix(mix(tile(c_, "#1d2b33"), tile(c_, "#34505a"), step(0.35, 0.65, c_.noise(0.4, 2, 5))), tile(c_, "#86a9a6"), 0.6 * ring), 0.12, edgy=0.1)
        return d
    out.append(lathe([(0.0, 0.0), (0.0, 0.82), (0.055, 0.82), (0.055, 0.0)], 20, 60, water, 0.0, "z").on("ground").set(name="water", dens=0.7))
    for a, r in ((70, 0.10), (150, 0.12), (-118, 0.10), (-20, 0.13)):
        q = math.radians(a)
        out.append(boulder(V(0.84 * math.cos(q), 0.84 * math.sin(q), 0.11), (r, r * 0.85, r * 0.75), int(a) + 300, 11, rubble, square=0.3, bevel=0.016).on("ground").set(name="stone", dens=0.5))
    leaf = lambda c_: plain(c_, mix(tile(c_, "#4c5a38"), tile(c_, "#7d8750"), step(0.0, 0.6, c_.q[:, 0])), 0.9, edge="#b2b67c", edgy=0.5)
    rnd = np.random.default_rng(3)
    for a in (28, 36, 44, 118, 126, 205, 212, 220, -60, -52):                           # reeds
        q = math.radians(a)
        p = V(0.80 * math.cos(q), 0.80 * math.sin(q), 0.06)
        h, l = rnd.uniform(0.34, 0.60), rnd.uniform(-0.12, 0.12)
        out.append(spur([p, p + (l * 0.3, 0.02, h * 0.55), p + (l, 0.05, h)], [0.026, 0.024, 0.003], leaf, (4, 4), (12, 20), flat=0.5).on("reeds").set(name="reed", dens=0.6))
    return out


def jetty():
    out = []
    for i in range(6):
        x = -0.83 + 0.225 * i
        w = (0.50, 0.44, 0.52, 0.47, 0.50, 0.42)[i]
        out.append(box(0.205, 2 * w, 0.07, 0.014, lambda c: planks(c)).rot("y", (1, -2, 0, 1.5, -1, 3)[i]).rot("z", (1, -1, 0, 2, -1, -3)[i]).move(x, (0.02, -0.03, 0, 0.03, -0.02, 0)[i], DECK - 0.035).on("ground").set(name="plank", dens=0.7))
    for y in (-0.34, 0.34):
        out.append(box(1.30, 0.09, 0.09, 0.012, beam).move(-0.26, y, DECK - 0.11).on("ground").set(name="bearer", dens=0.5))
    for x, y, h in ((-0.80, -0.46, 0.50), (-0.80, 0.46, 0.42), (0.24, -0.46, 0.60), (0.24, 0.46, 0.46)):
        out.append(lathe([(0, 0), (0, 0.062), (h - 0.02, 0.055), (h, 0.040), (h, 0)], 7, 24, beam, 0.008, "z").move(x, y, 0.0).on("ground").set(name="pile", dens=0.5))
    # the basket, and what has bitten so far
    o = V(-0.66, -0.20, DECK)

    def wicker(c):
        a = np.arctan2(c.P[:, 1] - o[1], c.P[:, 0] - o[0]) / TAU * 14
        z = (c.P[:, 2] - o[2]) / 0.045
        k = np.abs(((a + 0.5 * (np.floor(z) % 2)) % 1) - 0.5)
        return plain(c, mix(tile(c, "#8d7449"), tile(c, "#4f3f2a"), np.maximum(step(0.36, 0.48, k), step(0.36, 0.47, np.abs(z % 1 - 0.5)))), 0.95, edge="#cbb27a", edgy=0.5)
    out.append(lathe([(0.0, 0.0), (0.0, 0.135), (0.20, 0.175), (0.225, 0.185), (0.225, 0.155), (0.12, 0.14), (0.10, 0.0)], 12, 40, wicker, 0.006, "z").move(*o).on("ground").set(name="basket", dens=0.9))
    out.append(lathe([(0.0, 0.105), (0.03, 0.115), (0.05, 0.085), (0.10, 0.060), (0.13, 0.0)], 10, 34, iron(rusty=0.4), 0.006, "z").rot("y", -24).rot("x", 14).move(*(o + (0.045, -0.035, 0.17))).on("ground").set(name="helmet", dens=0.8))
    out.append(limb([o + (-0.07, 0.06, 0.12), o + (-0.085, 0.07, 0.30), o + (-0.03, 0.08, 0.36), o + (0.05, 0.085, 0.37)], [0.045, 0.048, 0.050, 0.034], (7, 6), (22, 36), lambda c: plain(c, mix(tile(c, "#553a2b"), tile(c, "#7d5840"), step(0.3, 0.7, c.noise(0.1, 2, 3))), 0.7, edge="#b58e6c", edgy=0.6), up=(0, 1, 0)).on("ground").set(name="boot", dens=0.7))
    out.append(slab([(-0.022, 0.0), (0.022, 0.0), (0.020, 0.36), (0.0, 0.42), (-0.020, 0.36)], 0.016, 0.004, iron(col="#70737e", rusty=0.2)).rot("x", 12).rot("y", -16).move(*(o + (-0.02, -0.11, 0.10))).on("ground").set(name="blade", dens=0.7))
    return out


def angler():
    out = []
    oil = lambda c: plain(c, mix(tile(c, "#34423c"), tile(c, "#566a5f"), step(0.28, 0.66, c.noise(0.22, 2, 3) + 0.15 * c.N[:, 2])), 0.45, edge="#b6c6b4", edgy=0.7)
    dark = lambda c: plain(c, mix(tile(c, "#2c2826"), tile(c, "#4b433d"), step(0.3, 0.7, c.noise(0.2, 2, 3))), 0.5, edge="#94867a", edgy=0.7)
    bone_ = bone_face(None, col="#a8a194", shade="#736c66")
    from tavern_bits import barrel
    out += [p.move(SEAT[0], 0, DECK - 0.005).scale(1, 1, 1).on("head") for p in barrel(0.145)]
    c = Clay()
    c.tube([HIP + (-0.02, 0, -0.03), HIP + (-0.02, 0, 0.16), CHEST + (-0.02, 0, -0.06)], [0.200, 0.180, 0.175], "man", 0.05)
    c.tube([CHEST + (-0.01, -0.15, 0.03), CHEST + (-0.02, 0, 0.07), CHEST + (-0.01, 0.15, 0.03)], [0.095, 0.120, 0.095], "man", 0.05)
    c.both("tube", [HIP + (0.0, 0.09, 0.0), HIP + (0.20, 0.13, 0.01), HIP + (0.33, 0.145, -0.03)], [0.125, 0.115, 0.105], "legs", 0.05)
    c.dent = lambda P: -0.016 * (noise(P, 0.16, 2, 50) - 0.5)
    out.append(mould(c, 560, 0.013, oil, reach=0.04).on(lambda P: (lambda t: {"man": t, "legs": 1 - t})(smooth((P[:, 2] - HIP[2] - 0.03) / 0.10))).set(name="oilskin", dens=1.1))
    for q in (1, -1):                                                                  # waders, turned down at the knee
        k = V(HIP[0] + 0.32, 0.145 * q, HIP[2] - 0.05)
        f = V(HIP[0] + 0.36, 0.155 * q, DECK + 0.09)
        out.append(limb([k, (k + f) / 2, f], [0.098, 0.078, 0.075], (8, 5), (26, 30), dark).on("legs").set(name="boot", dens=0.8))
        out.append(strap(*around(k[2] - 0.03, 0.100, 0.100, 12, k[0], k[1]), 0.06, 0.028, dark, closed=True, lo=10, hi=40).on("legs").set(name="cuff", dens=0.6))
        out.append(limb([f + (-0.05, 0, -0.03), f + (0.05, 0, -0.035), f + (0.14, 0, -0.045)], [(0.075, 0.06), (0.078, 0.058), (0.05, 0.042)], (8, 5), (26, 30), dark).on("legs").set(name="boot", dens=0.8))
    for i, x in enumerate((0.03, 0.15, 0.27)):                                         # brass buttons down the front
        out.append(ball(0.021, 5, 14, brass()).scale(0.5, 1, 1).move(HIP[0] + 0.170 - 0.02 * i, 0.0, HIP[2] + 0.10 + x).on("man").set(name="button", dens=0.5))
    # arms: two sleeves, two hands of bone at the rod
    for s, n, g in ((1, "L", GRIPS[0]), (-1, "R", GRIPS[1])):
        sh, el = SH * (1, s, 1), EL * (1, s, 1) + (0, 0, -0.06 if s < 0 else 0.0)
        out.append(limb([sh, (sh + el) / 2, el], [0.085, 0.080, 0.078], (8, 5), (26, 28), oil).on(f"arm{n}").set(name="sleeve", dens=0.8))
        m_ = el + (g - el) * 0.62
        out.append(limb([el, (el + m_) / 2, m_], [0.078, 0.078, 0.092], (8, 5), (26, 28), oil).on(f"fore{n}").set(name="sleeve", dens=0.8))
        out.append(spur([m_ - (g - el) * 0.1, g - (g - el) * 0.12], [0.036, 0.032], bone_, (6, 3)).on(f"fore{n}").set(name="wrist", dens=0.7))
        u = norm(ROD[2] - ROD[0])
        side = norm(np.cross(u, V(0, 1, 0)))
        for k in range(4):
            p = g + u * (0.030 * (k - 1.5))
            out.append(spur([p + V(0, 0.055 * s, 0) - side * 0.02, p + side * 0.065 + V(0, 0.030 * s, 0), p + side * 0.065 - V(0, 0.030 * s, 0), p - V(0, 0.055 * s, 0)], [0.018, 0.019, 0.017, 0.010], bone_, (5, 5)).on(f"hand{n}").set(name="finger", dens=0.8))
    return out + face()


def face():
    o = SKULL
    bone_ = bone_face(o + (0.095, 0.046, 0.005), (0.055, 0.036, 0.032), col="#aaa294", shade="#77706a")
    c = Clay()
    c.ball(o + (0, 0, 0.02), (0.130, 0.112, 0.115), "skull", 0.03)
    c.ball(o + (0.055, 0, -0.085), (0.075, 0.070, 0.058), "skull", 0.03)
    c.tube([o + (0.07, -0.070, 0.040), o + (0.115, 0, 0.045), o + (0.07, 0.070, 0.040)], [0.024, 0.026, 0.024], "skull", 0.016)
    c.both("ball", o + (0.110, 0.046, 0.005), (0.042, 0.032, 0.028), None, 0.010, cut=True)
    c.ball(o + (0.140, 0, -0.045), (0.022, 0.014, 0.022), None, 0.006, cut=True)
    out = [mould(c, 380, 0.0085, bone_, reach=0.02).on("skull").set(name="skull", dens=1.3)]
    out += both(ball(0.018, 6, 16, ember("#f4dcff", "#8a35ee", 1.0, by=lambda c_: 0.8)).move(*(o + (0.096, 0.046, 0.005))).on("skull").set(name="eye", dens=1.3))
    weed = lambda c_: plain(c_, mix(tile(c_, "#37443a"), tile(c_, "#6b7a58"), step(0.0, 0.25, c_.q[:, 0])), 0.7, edge="#a3b084", edgy=0.5)
    for y, l in ((-0.058, 0.17), (-0.022, 0.24), (0.018, 0.27), (0.056, 0.19)):           # a beard of pondweed
        out.append(spur([o + (0.10, y, -0.10), o + (0.135, y * 1.3, -0.10 - l * 0.5), o + (0.10, y * 1.5, -0.10 - l)], [0.030, 0.028, 0.004], weed, (5, 4), flat=0.6).on("skull").set(name="beard", dens=0.7))
    # a pipe that still draws
    out.append(limb([o + (0.115, -0.03, -0.085), o + (0.20, -0.075, -0.105), o + (0.245, -0.095, -0.085)], [0.013, 0.013, 0.016], (5, 5), (16, 30), beam, up=(0, 0, 1)).on("skull").set(name="pipe", dens=0.6))
    out.append(lathe([(0.0, 0.0), (0.0, 0.026), (0.06, 0.034), (0.07, 0.024), (0.055, 0.0)], 9, 24, beam, 0.004, "z").move(*(o + (0.25, -0.098, -0.10))).on("skull").set(name="pipe", dens=0.7))
    out.append(ball(0.022, 5, 14, ember("#f4dcff", "#8a35ee", 1.0, by=lambda c_: 0.9)).scale(1, 1, 0.6).move(*(o + (0.25, -0.098, -0.038))).on("skull").set(name="glow", dens=0.7))

    def brim(u, v):                                                                     # the sou'wester: short before, long behind
        a = TAU * u
        r = 0.135 + (0.085 + 0.095 * (0.5 - 0.5 * np.cos(a))) * v
        return np.stack([o[0] - 0.01 + r * np.cos(a) * 1.05, r * np.sin(a), o[2] + 0.085 - 0.02 * v - 0.11 * v * (0.5 - 0.5 * np.cos(a))], -1)
    out.append(sheet(brim, (20, 4), (90, 24), 0.022, dyed()).on("hat").set(name="hat", dens=0.9, through=0.3))
    seam = lambda c_, d: d["col"].__imul__((1 - 0.4 * step(0.012, 0.005, np.abs(np.sin(np.arctan2(c_.P[:, 1] - o[1], c_.P[:, 0] - o[0]) * 3)) * 0.06))[:, None])
    h = Clay()
    h.ball(o + (-0.012, 0, 0.095), (0.158, 0.148, 0.135), "hat", 0.02)
    h.ball(o + (-0.012, 0, -0.06), (0.30, 0.30, 0.130), None, 0.004, cut=True)
    out.append(mould(h, 200, 0.011, dyed(more=lambda c_, d: (seam(c_, d), d)[1]), reach=0.03).on("hat").set(name="hat", dens=1.0))
    return out


def rod():
    pts = np.array(ROD)

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 41)) - p, axis=1)) / 40 for p in P])
        a, b_ = smooth((t - 0.34) / 0.16), smooth((t - 0.62) / 0.16)
        return {"rod1": 1 - a, "rod2": a * (1 - b_), "rod3": a * b_}
    out = [limb(pts, [0.046, 0.056, 0.048, 0.038, 0.028, 0.018], (7, 18), (28, 150), cane(2.2), up=(0, 1, 0)).on(who).set(name="rod", soft=75, dens=0.9, reach=0.03)]
    for q, l in ((0.30, 0.17), (0.47, 0.14)):                                          # it still has shoots
        p = spline(pts, np.array([q]))[0]
        out.append(spur([p, p + (-0.05, 0.02, 0.04), p + (-0.06, 0.03, l)], [0.034, 0.028, 0.003], growth(glow=0.5), (5, 4)).on("rod1" if q < 0.4 else "rod2").set(name="shoot", dens=0.7))
    out.append(lathe([(-0.045, 0.0), (-0.045, 0.085), (-0.030, 0.085), (-0.028, 0.050), (0.028, 0.050), (0.030, 0.085), (0.045, 0.085), (0.045, 0.0)], 12, 40, brass(), 0.005, "y").move(0.125, 0, 1.02).on("reel").set(name="reel", dens=0.9))
    out.append(spur([(0.125, -0.05, 1.02), (0.185, -0.055, 1.02), (0.185, -0.10, 1.02)], [0.011, 0.011, 0.016], brass(), (5, 4)).on("reel").set(name="crank", dens=0.6))
    line = lambda c: plain(c, mix(tile(c, "#8a5ad8"), tile(c, "#4a2490"), step(0.32, 0.48, np.abs((c.P[:, 2] / 0.07) % 1 - 0.5))), 0.5, edge="#cdb0ff", edgy=0.5)
    out.append(limb([ROD[-1], ROD[-1] + (0.004, 0, -0.26), LINE2, LAMP + (0, 0, 0.11)], [0.020, 0.019, 0.019, 0.020], (4, 8), (12, 60), line, up=(0, 1, 0)).on(lambda P: (lambda t: {"line1": 1 - t, "line2": t})(smooth((LINE2[2] + 0.08 - P[:, 2]) / 0.16))).set(name="line", dens=0.5, ghost=True))
    out += lamp(LAMP, 0.135, "bait")
    k = LAMP + V(0, 0, -0.16)                                                          # and the hook under it
    out.append(limb([k + (0, 0, 0.06), k + (0, 0, -0.10), k + (0.045, 0, -0.185), k + (0.125, 0, -0.18), k + (0.155, 0, -0.09)], [0.020, 0.022, 0.023, 0.020, 0.005], (6, 8), (20, 60), iron(col="#5a5d68", rusty=0.3), up=(0, 1, 0)).on("bait").set(name="hook", dens=0.9))
    return out


def blight_spine(textures=True):
    m = Model("blight_spine", "blight")
    b = m.bone
    b("ground", (0, 0, 0))
    b("reeds", (0, 0, 0.06), "ground")
    b("head", (0, 0, DECK))
    b("legs", tuple(HIP), "head")
    b("man", tuple(HIP), "head")
    b("skull", tuple(CHEST + (0.0, 0, 0.13)), "man")
    b("hat", tuple(SKULL + (-0.01, 0, 0.08)), "skull")
    for s, n, g in ((1, "L", GRIPS[0]), (-1, "R", GRIPS[1])):
        b(f"arm{n}", tuple(SH * (1, s, 1)), "man")
        b(f"fore{n}", tuple(EL * (1, s, 1) + (0, 0, -0.06 if s < 0 else 0.0)), f"arm{n}")
        b(f"hand{n}", tuple(g), f"fore{n}")
    b("rod1", tuple(GRIPS[1] * (1, 0, 1)), "man")
    b("reel", (0.125, 0, 1.02), "rod1")
    b("rod2", tuple(spline(np.array(ROD), np.array([0.42]))[0]), "rod1")
    b("rod3", tuple(spline(np.array(ROD), np.array([0.70]))[0]), "rod2")
    b("line1", tuple(ROD[-1]), "rod3")
    b("line2", tuple(LINE2), "line1")
    b("bait", tuple(LAMP + (0, 0, 0.11)), "line2")
    b("tip", tuple(LAMP), "bait")
    m.add(pond(), jetty(), angler(), rod())
    import blight_spine_moves
    blight_spine_moves.clips(m)
    m.build(textures)
    return m
