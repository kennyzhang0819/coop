"""The Seed Gate: a pod of white birch bark that flies under three maple keys, as they have always flown. Dark eyes are in its bark, and
one of them is awake. Whoever rides with it sits round the light inside. To root it opens its four husks like a lantern and lets
four roots down to the ground. The owner's is a band over each blade."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

BIRCH, BIRCH_SHADE, BIRCH_LIT, INK = "#cfcabc", "#8d8a86", "#ebe7da", "#2b2528"
KEY, KEY_DARK, KEY_PALE = "#9c9482", "#57443a", "#cdc5b0"
AQUA, AQUA_CORE = "#5fe6d2", "#f1fffb"
TOP = V(0, 0, 1.16)
HUB = V(0, 0, 1.36)
HUSKS, BLADES, ROOTS = 4, 3, 4
LONG = 1.22


def bark(eye):
    """White bark with dark dashes across, and the scars of boughs, which look like eyes. eye: this one is awake."""
    def skin(c, info):
        t, s, w = where_on(c, info)
        x, y = c.q[:, 0], c.q[:, 1]
        h = hand(c.P, 0.22, 6)
        a = mix(tile(c, BIRCH_SHADE), tile(c, BIRCH), step(-0.35, -0.05, x / np.maximum(w, 1e-3) + 0.4 * h + 0.25))
        a = mix(a, tile(c, BIRCH_LIT), step(0.35, 0.50, x / np.maximum(w, 1e-3) + 0.4 * h) * 0.9)
        row = np.floor(y / 0.062)
        r1, r2 = np.sin(row * 12.9898) * 43758.5453 % 1.0, np.sin(row * 78.233) * 12543.123 % 1.0
        dash = (np.abs(((x / 0.30 + r1) % 1.0) - 0.5) < 0.10 + 0.16 * r2) * step(0.16, 0.10, np.abs((y / 0.062) % 1.0 - 0.5))
        a = mix(a, tile(c, INK), dash * 0.85 * step(1.0, 0.9, s))
        foot = step(0.86, 0.95, t + 0.05 * np.sin(x * 40))
        a = mix(a, tile(c, KEY_DARK), np.maximum(foot, step(0.10, 0.04, t)))
        lit = np.zeros(c.n)
        for ex, et, r in (((0.0, 0.36, 0.140),) if eye else ((0.03, 0.34, 0.062), (-0.08, 0.63, 0.050))):
            ey = y - et * info["long"]
            d = np.hypot((x - ex) / (r * 1.25), ey / (r * 0.78) + 0.55 * ((x - ex) / r) ** 2 * (0.25 if eye else 0.35))
            a = mix(a, tile(c, BIRCH_LIT), step(1.55, 1.35, d))
            a = mix(a, tile(c, INK), step(1.18, 1.04, d))
            brow = np.abs(ey + r * 1.05 - 0.5 * (x - ex) ** 2 / r) + 9 * (np.abs(x - ex) > r * 1.5)
            a = mix(a, tile(c, INK), step(0.014, 0.008, brow))
            if eye:
                i = np.hypot(x - ex, ey * 1.05) / (r * 0.60)
                lit = step(1.0, 0.90, i) * (c.q[:, 2] > -0.5)
                a = mix(a, mix(tile(c, AQUA), tile(c, AQUA_CORE), step(0.75, 0.5, i)), lit)
                pupil = step(0.31, 0.26, np.hypot(x - ex, ey * 1.05) / r) * step(0.07, 0.10, np.hypot(x - ex + 0.016, ey - 0.016) / r) * (c.q[:, 2] > -0.5)
                a = mix(a, tile(c, INK), pupil)
                lit = lit * (1 - pupil)
        behind = c.q[:, 2] < -0.5
        k = step(0.9, 0.2, np.abs(x) / np.maximum(w, 1e-3)) * 0.6
        a = np.where(behind[:, None], mix(tile(c, KEY_DARK), tile(c, KEY_PALE), k), a)
        d = plain(c, a, 0.75, edge=BIRCH_LIT, edgy=0.4)
        d["emit"] = lit
        return d
    return skin


def key(lit):
    """A maple key: a dark leading edge, veins that fan back from it, and the owner's band."""
    def skin(c, info):
        t, s, w = where_on(c, info)
        x = c.q[:, 0] * lit / np.maximum(w, 1e-3)          # -1 the leading edge
        h = hand(c.P, 0.25, 3)
        a = mix(tile(c, KEY), tile(c, KEY_PALE), step(-0.3, 0.4, x + 0.3 * h))
        v = np.abs(((t * 9 - 1.6 * np.clip(x + 1, 0, None) ** 1.3) % 1.0) - 0.5) * 2
        vein = step(0.80, 0.92, v) * step(-0.85, -0.6, x)
        a = mix(a, tile(c, KEY_DARK), vein * 0.55)
        a = mix(a, tile(c, KEY_DARK), np.maximum(step(-0.70, -0.80, x + 0.05 * np.sin(t * 30)), step(0.16, 0.08, t)))
        band = step(0.560, 0.568, t + 0.02 * x) * step(0.865, 0.857, t + 0.02 * x)
        g = (0.58 + 0.10 * step(-0.3, 0.4, x + 0.3 * h) - 0.10 * vein)
        a = mix(a, np.repeat(g[:, None], 3, 1).astype(np.float32), band)
        hem = np.minimum(np.abs(t + 0.02 * x - 0.564), np.abs(t + 0.02 * x - 0.861))
        a = mix(a, tile(c, KEY_DARK), step(0.014, 0.009, hem))
        behind = c.q[:, 2] < -0.5
        a = np.where(behind[:, None], a * 0.68, a)
        return plain(c, a, 0.7, edge=KEY_PALE, edgy=0.4, team=(band * step(0.009, 0.014, hem)).astype(np.float32))
    return skin


def pod():
    out = []
    for k in range(HUSKS):
        a = TAU * k / HUSKS
        d = V(math.cos(a), math.sin(a), 0)
        p = [TOP + d * 0.085, TOP + d * 0.36 - (0, 0, 0.17), TOP + d * 0.47 - (0, 0, 0.50), TOP + d * 0.32 - (0, 0, 0.84), TOP + d * 0.10 - (0, 0, 1.03)]
        up = [norm(d + (0, 0, 1.6)), norm(d + (0, 0, 0.7)), d, norm(d - (0, 0, 0.5)), norm(d - (0, 0, 0.9))]
        out.append(leaf(p, 0.375, up, cup=0.78, keel=0.04, profile=[0.28, 0.70, 0.95, 1.0, 0.98, 0.84, 0.55, 0.20], thick=0.045, lo=(7, 9), puff=0, hi=(90, 120), skin=bark(k == 0)).on(f"husk{k}").set(name="husk", dens=1.5 if k == 0 else 1.1))

    def swirl(c):
        p = c.P - V(0, 0, 0.66)
        a = np.arctan2(p[:, 1], p[:, 0])
        k = 0.5 + 0.5 * np.sin(3 * a + p[:, 2] * 16)
        d = plain(c, mix(tile(c, AQUA), tile(c, AQUA_CORE), step(0.35, 0.70, k)), 0.4, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    out.append(ball(0.25, 11, 44, swirl).scale(1, 1, 1.35).move(0, 0, 0.66).on("core").set(name="core", dens=0.9, alone=True))
    # the stem the husks hang from, and a stand of seeds round the light
    out.append(lathe([(-0.24, 0.0), (-0.20, 0.05), (0.0, 0.10), (0.08, 0.075), (0.18, 0.055), (0.185, 0.0)], 8, 36, lambda c: plain(c, mix(tile(c, KEY_DARK), tile(c, KEY), step(-0.02, 0.04, c.P[:, 2] - TOP[2])), 0.7, edge=KEY_PALE, edgy=0.4), axis="z").move(*TOP).on("body").set(name="stem", dens=0.7))
    for k in range(ROOTS):
        a = TAU * (k + 0.5) / ROOTS
        d = V(math.cos(a), math.sin(a), 0)
        o = V(0, 0, 0.30) + d * 0.10
        out.append(limb([o, o + d * 0.035 - (0, 0, 0.12), o + d * 0.02 - (0, 0, 0.24), o + d * 0.05 - (0, 0, 0.36)], [0.046, 0.040, 0.030, 0.008], (6, 8), (22, 60), spike("#b99a78", KEY_DARK, 0.25)).on(f"root{k}").set(name="root", dens=0.8, alone=True))
    return out


def rotor():
    out = [lathe([(-0.07, 0.0), (-0.07, 0.10), (0.0, 0.135), (0.07, 0.10), (0.12, 0.035), (0.21, 0.022), (0.215, 0.0)], 10, 44, lambda c: plain(c, mix(tile(c, KEY_DARK), tile(c, KEY), step(0.0, 0.4, c.N[:, 2])), 0.7, edge=KEY_PALE, edgy=0.5), axis="z").move(*HUB).on("rotor").set(name="hub", dens=0.9)]
    for k in range(BLADES):
        a = TAU * k / BLADES
        d, e = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        # the nut, and the wing that grows from it
        out.append(ball(0.105, 9, 36, lambda c: plain(c, mix(tile(c, KEY_DARK), tile(c, KEY), step(-0.1, 0.5, c.N[:, 2] + 0.3 * hand(c.P, 0.1, 2))), 0.6, edge=KEY_PALE, edgy=0.4)).scale(1.5, 0.9, 0.75).rot("z", math.degrees(a)).move(*(HUB + d * 0.19)).on(f"blade{k}").set(name="nut", dens=1.0))
        p = [HUB + d * 0.22 + e * 0.02, HUB + d * 0.52 - e * 0.02 + (0, 0, 0.05), HUB + d * 0.90 - e * 0.05 + (0, 0, 0.075), HUB + d * LONG - e * 0.02 + (0, 0, 0.055)]
        up = norm(V(0, 0, 1) + e * 0.28)
        out.append(leaf(p, 0.285, [up] * 4, cup=0.25, keel=0.06, profile=[0.22, 0.42, 0.66, 0.86, 1.0, 1.0, 0.82, 0.35], thick=0.022, lo=(6, 9), puff=0, hi=(80, 110), skin=key(1)).on(chain([f"blade{k}", f"bladeb{k}"], [p[0], p[2], p[3] + d * 0.3])).set(name="blade", dens=1.1))
    return out


def seed_gate(textures=True):
    m = Model("seed_gate", "plants", ground=False)
    m.hinges = {}
    m.bone("body", (0, 0, 0.90))
    for k in range(HUSKS):
        a = TAU * k / HUSKS
        m.bone(f"husk{k}", TOP + V(math.cos(a), math.sin(a), 0) * 0.085, "body")
        m.hinges[f"husk{k}"] = (-math.sin(a), math.cos(a), 0)
    m.bone("core", (0, 0, 0.66), "body")
    for k in range(ROOTS):
        a = TAU * (k + 0.5) / ROOTS
        m.bone(f"root{k}", V(0, 0, 0.30) + V(math.cos(a), math.sin(a), 0) * 0.10, "body")
        m.hinges[f"root{k}"] = (-math.sin(a), math.cos(a), 0)
    m.bone("rotor", HUB, "body")
    for k in range(BLADES):
        a = TAU * k / BLADES
        d = V(math.cos(a), math.sin(a), 0)
        m.bone(f"blade{k}", HUB + d * 0.10, "rotor")
        m.bone(f"bladeb{k}", HUB + d * 0.80 + V(0, 0, 0.07), f"blade{k}")
        m.hinges[f"blade{k}"] = (-math.sin(a), math.cos(a), 0)
    m.bone("tip", (0, 0, 0.30), "body")
    m.add(pod(), rotor())
    import seed_gate_motion
    seed_gate_motion.clips(m)
    m.build(textures)
    return m
