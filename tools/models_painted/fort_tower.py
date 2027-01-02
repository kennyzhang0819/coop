"""The tower of the last stand, four cells by four: eight sides of squared stone, a gallery of timber round the top, and on it the bombard, a fat
bronze gun behind a shield, which turns (bone `head`). old_tower.py stands in the inner ring: three cells, older, no gun."""
from fort_kit import *

R, TOP = 1.72, 4.0
GUN = V(0, 0, TOP + 0.62)


def tower(m, s, r, top, gun):
    out = []
    lit = [(-90, 1.35, 0.34, 0.85), (0, 1.35, 0.34, 0.85), (180, 1.35, 0.34, 0.85)]
    skin = round_masonry((0, 0, 0), r, s, lit)
    mid = 1.15
    for i in range(4):
        a0, a1 = math.radians(45 + 90 * i) - math.pi, math.radians(135 + 90 * i) - math.pi
        am = (a0 + a1) / 2
        d = V(math.cos(am), math.sin(am), 0)
        m.bone(f"low{i}", tuple(d * r * 0.6))
        m.bone(f"up{i}", tuple(d * r * 0.6 + V(0, 0, mid)))
        out.append(wedge((0, 0), r * 1.13, r * 1.02, 0.0, mid, a0, a1, skin).on(f"low{i}").set(name="foot", dens=0.8))
        out.append(wedge((0, 0), r, r * 0.94, mid - 0.02, top - 0.12, a0, a1, skin).on(f"up{i}").set(name="drum", dens=0.9))
        # its quarter of the gallery
        b = f"deck{i}"
        m.bone(b, tuple(d * r * 0.8 + V(0, 0, top - 0.1)), f"up{i}")
        R1 = r * 1.14
        out.append(wedge((0, 0), R1, R1, top - 0.13, top, a0, a1, boards(WOOD_PALE, 0.24)).on(b).set(name="planks", dens=0.7))
        for k in range(2):
            b0, b1 = a0 + (a1 - a0) * k / 2, a0 + (a1 - a0) * (k + 1) / 2
            p, q = V(math.cos(b0), math.sin(b0), 0) * R1, V(math.cos(b1), math.sin(b1), 0) * R1
            n_ = norm(((p + q) / 2)[None])[0]
            u = (q - p) / np.linalg.norm(q - p)
            l = np.linalg.norm(q - p)
            # breast of stone with a tooth: one outline, so that it stays in the coarser mesh
            o = [(0, -0.10), (l, -0.10), (l, 0.36), (l * 0.74, 0.36), (l * 0.74, 0.80), (l * 0.26, 0.80), (l * 0.26, 0.36), (0, 0.36)]
            v = [p + u * x - n_ * t + V(0, 0, top + z) for t in (0.0, 0.26) for x, z in o]
            e = len(o)
            f = [tuple(range(e)), tuple(range(e, 2 * e))[::-1]] + [(j, e + j, e + (j + 1) % e, (j + 1) % e) for j in range(e)]
            out.append(poly(np.array(v), f, 0.03, round_masonry((0, 0, 0), r, s)).on(b).set(name="tooth", dens=0.8))
            j = n_ * (r * 0.90)
            out.append(timber(j + V(0, 0, top - 0.85), n_ * R1 * 0.94 + V(0, 0, top - 0.12), 0.07).on(b))
    pole = V(-r * 0.72, r * 0.72, top)
    out.append(limb([pole - (0, 0, 0.1), pole + (0, 0, 2.1)], [0.05, 0.035], (6, 2), (20, 50), boards(WOOD, 0.3), up=(1, 0, 0)).on("deck2").set(name="pole", dens=0.6))
    f, _ = pennant(m, tuple(pole + V(0, 0, 2.1)), "deck2", 1.15, 0.42, "pen")
    out += [f, lathe([(-0.02, 0.0), (0.0, 0.07), (0.07, 0.06), (0.24, 0.0)], 7, 28, gold(), 0.004, "z").move(*(pole + V(0, 0, 2.1))).on("deck2").set(name="tip", dens=0.6)]
    if gun:
        out += bombard(m)
        m.bone("flag", (-0.02, -r * 0.97, top - 0.35), "up0")
        out.append(timber((-0.45, -r * 0.99 - 0.06, top - 0.42), (0.45, -r * 0.99 - 0.06, top - 0.42), 0.03).on("flag"))
        out.append(colours((0, -r * 0.99 - 0.07, top - 0.43), 0.66, 0.95).on("flag"))
    return out


def bombard(m):
    g = GUN
    m.bone("turn", (0, 0, TOP))
    m.bone("head", (0, 0, TOP), "turn")
    m.bone("barrel", tuple(g + V(0, 0, 0.10)), "head")
    m.bone("tip", tuple(g + V(1.62, 0, 0.10)), "barrel")
    bronze = lambda c: lay(steel("#7a5a34")(c), gold("#c48c34")(c), (np.minimum.reduce([np.abs(c.q[:, 0] - x) for x in (-0.50, -0.05, 0.62, 1.50)]) < 0.075).astype(np.float32))
    out = [lathe([(0.0, 0.0), (0.0, 0.92), (0.07, 0.96), (0.14, 0.88), (0.14, 0.0)], 16, 70, steel(IRON_MID, trim=0.02), 0.012, "z").move(0, 0, TOP).on("head").set(name="plate", dens=0.7)]
    out.append(lathe([(-0.74, 0.0), (-0.70, 0.12), (-0.58, 0.10), (-0.55, 0.34), (-0.42, 0.40), (0.55, 0.34), (0.62, 0.38), (0.72, 0.31), (1.40, 0.27), (1.46, 0.37), (1.60, 0.37), (1.60, 0.24), (1.25, 0.20), (1.25, 0.0)], 14, 80, bronze, 0.014).move(*(g + V(0, 0, 0.10))).on("barrel").set(name="barrel", dens=1.1))
    for s in (1, -1):
        out.append(chunk([(-0.85, 0.12), (0.62, 0.12), (0.62, 0.34), (0.25, 0.86), (-0.15, 0.86), (-0.85, 0.34)], s * 0.43 - 0.08, s * 0.43 + 0.08, boards(WOOD, 0.3, True)).move(0, 0, TOP).on("head").set(name="cheek", dens=0.8))
        out.append(lathe([(-0.06, 0.0), (-0.06, 0.15), (0.06, 0.15), (0.06, 0.0)], 10, 40, gold(), 0.008, "y").move(0.05, s * 0.53, g[2] + 0.10).on("head").set(name="pin", dens=0.6))
        # the shield before the crew, in two halves, in the owner's colour
        h = plate([(0.20, -0.45), (0.86, -0.40), (0.90, 0.20), (0.62, 0.52), (0.28, 0.56), (0.24, 0.24)], 0.055, corner=0.04, rim=0.025, lo=0.14, hi=0.02, skin=steel("#8b8792", trim=0.045, team=1.0))
        if s < 0:
            h.rot("y", 180)
        out.append(h.face((1, 0, 0) if s > 0 else (-1, 0, 0), (0, 0, 1), (0.66, 0, g[2] + 0.12)).on("head").set(name="shield", dens=0.9))
    return out


def clips(m, r, top, gun):
    d = -(top + 0.25)
    # quarter 0 looks to -y, 1 to +x, 2 to +y, 3 to -x
    loose = {"deck1": [(1, 0.10, 0.75, (0.75, -0.1, d + 0.30), (20, 65, 25)), ],
             "up1": [(2, 0.15, 0.75, (0.55, -0.10, -2.55), (8, 36, 14))], "deck0": [(2, 0.45, 0.80, (0.1, -0.70, d + 0.35), (62, 8, -20))],
             "up0": [(3, 0.20, 0.80, (0.0, -0.35, -3.3), (24, 4, 8))], "up2": [(3, 0.05, 0.85, (0.0, 0.35, -3.4), (-22, -5, -6))], "up3": [(3, 0.30, 0.80, (-0.4, 0.0, -3.35), (4, -24, 8))],
             "deck2": [(3, 0.05, 0.9, (0, 0.2, 0.2), (-14, 0, 0))], "deck3": [(3, 0.3, 0.8, (-0.2, 0, 0.1), (0, -16, 0))]}
    for i in range(4):
        loose[f"low{i}"] = [(3, 0.55 + 0.05 * i, 0.6, (0, 0, -1.0 - 0.05 * i), ((4, 0, 0), (0, 5, 0), (-4, 0, 0), (0, -5, 0))[i])]
    leans = {"up1": {1: (0.05, 0, -0.03, 0, 2.5, 0), 2: (0.05, 0, -0.03, 0, 2.5, 0)}, "up0": {2: (0, -0.04, -0.02, 2.5, 0, 0), 3: (0, -0.04, -0.02, 2.5, 0, 0)}}

    def also(p, stage, s):
        if not gun:
            return
        k = 1.0 if stage > 2 else (ease(s, (0.5, 0), (0.9, 1, "in")) if stage == 2 else 0.0)
        p.turn("turn", x=5 * k, y=6 * k).move("turn", 0.05 * k, -0.05 * k, -0.10 * k)
        if stage == 3:
            topple(p, "turn", after(s, 0.25, 0.95), (0.55, -0.75, -4.2), (38, 52, 30), 1.2)

    def idle(p, t):
        p.turn("pen0", z=7 * wave(t, 3), y=4 * wave(t, 2, 0.1)).turn("pen1", z=14 * wave(t, 3, 0.8), y=5 * wave(t, 4, 0.3))
        if gun:
            p.turn("barrel", y=-6 + 2 * wave(t, 1))
            p.turn("flag", x=-1.5 + 1.5 * wave(t, 2), z=wave(t, 1))
    m.info["fires"] = [[r * 0.6, -0.2, 1.3], [0.3, -0.3, top]]
    fall = Fall(m, loose, leans, (1.2, 1.7, 2.2), idle, also)
    if gun:
        def shot(stage):
            def f(p, t):
                s = t * 0.9
                if stage:
                    fall.at(p, stage, 9.0)
                k = ease(s, (0, 0), (0.05, 1, "out"), (0.15, 0.9), (0.75, 0))
                a = math.radians(6)
                p.turn("barrel", y=-6 - 5 * k).move("barrel", -0.34 * k * math.cos(a), 0, -0.34 * k * math.sin(a))
            return f
        for i in range(3):
            m.clip("attack" + ("" if i == 0 else "_%d" % i), 0.9, shot(i), False, hit=0.03)


def make(name, s, r, top, gun, textures, size=768):
    m = Model(name, "humans", size=size)
    m.add(tower(m, s, r, top, gun))
    clips(m, r, top, gun)
    m.build(textures)
    return m


def fort_tower(textures=True):
    return make("fort_tower", NEW, R, TOP, True, textures, 1024)
