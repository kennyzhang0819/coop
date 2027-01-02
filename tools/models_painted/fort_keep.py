"""The Keep, the heart of the last stand: a high hall under a slate roof, all its windows lit, four towers, and on the tallest an open lantern
with the beacon in it. As long as that burns somebody is still holding. It breaks in its own order: a spire, half the front and the roof over it,
then the beacon tower goes down across the hall. Nine cells by nine, its door to the camera."""
from fort_kit import *

HALL = (2.75, -1.25, 3.05)                    # half its width, front, back
Z0, EAVE, RIDGE = 0.55, 5.1, 8.0
MID = (HALL[1] + HALL[2]) / 2
TOWERS = {"fl": (-3.25, -2.55, 0.98, 4.5, 2.5), "fr": (3.25, -2.55, 0.98, 4.1, 2.3), "bl": (-3.1, 2.85, 1.15, 6.1, 2.9), "br": (3.0, 2.75, 1.22, 7.7, 1.7)}
JOIN = 2.5                                    # where a tower's shaft is broken through


def terrace(m):
    out = []
    m.bone("yard", (0, 0, 0))

    def ring_(r_, cut, z):
        k = r_ - cut
        return [(a * p, b * q, z) for p, q in ((1, 1), (-1, 1), (-1, -1), (1, -1)) for a, b in ((r_, k), (k, r_))]
    out.append(block(ring_(4.48, 1.0, 0.0) + ring_(4.40, 1.0, Z0), 0.03, masonry(NEW, 0.2)).set(name="terrace", dens=0.6))
    for i in range(3):                        # the stair
        out.append(block([(x, y, z) for x in (-1.45 + 0.1 * i, 1.45 - 0.1 * i) for y in (-4.5 + 0.28 * i, -3.5) for z in (0.0, 0.16 + 0.16 * i)], 0.02, masonry(NEW, 0.2)).set(name="stair", dens=0.6))
    for x0, x1, y in ((-3.3, -1.7, -4.22), (1.7, 3.3, -4.22)):
        w = (x1 - x0) / 2
        for k in range(2):
            a = x0 + w * k
            o = [(a, 0), (a + w, 0), (a + w, 0.30), (a + w * 0.78, 0.30), (a + w * 0.78, 0.66), (a + w * 0.22, 0.66), (a + w * 0.22, 0.30), (a, 0.30)]
            out.append(chunk([(x, Z0 + z - 0.02) for x, z in o], y - 0.18, y + 0.18, masonry(NEW)).set(name="breast", dens=0.7))
    return [p.on("yard") for p in out]


def hall(m):
    out = []
    w, y0, y1 = HALL
    tall = [(-1.72, 2.55, (0, -1), 0.62, 1.75), (1.72, 2.55, (0, -1), 0.62, 1.75), (-1.72, 1.0, (0, -1), 0.42, 0.8), (1.72, 1.0, (0, -1), 0.42, 0.8),
            (0.0, 2.4, (1, 0), 0.6, 1.7), (1.4, 2.4, (1, 0), 0.6, 1.7), (0.0, 2.4, (-1, 0), 0.6, 1.7), (1.4, 2.4, (-1, 0), 0.6, 1.7)]
    skin = masonry(NEW, 1.0, lit=tall)
    cut = jagged(0.55, Z0, EAVE, 31, 0.25, 5)
    m.bone("hallL", (-1.2, MID, Z0))
    m.bone("hallR", (1.5, y0, 1.9))
    m.bone("hallB", (1.2, y1, Z0))
    out.append(chunk([(-w, Z0 - 0.02), (-w, EAVE)] + cut[::-1], y0, y1, skin).on("hallL").set(name="hall", dens=1.0))
    out.append(chunk([(w, Z0 - 0.02), (w, 1.95), (0.7, 1.95), (0.62, Z0 - 0.02)], y0, y1, skin).on("hallB").set(name="hall", dens=1.0))
    top = [p for p in cut if p[1] > 1.9]
    out.append(chunk([(w, 1.93), (w, EAVE)] + top[::-1] + [(0.7, 1.93)], y0, y0 + 1.2, skin).on("hallR").set(name="front", dens=1.0))
    out.append(chunk([(w, 1.93), (w, EAVE)] + top[::-1] + [(0.7, 1.93)], y0 + 1.25, y1, skin).on("hallB").set(name="hall", dens=0.9))
    # what one sees when the front is gone: the fire within
    m.bone("hearth", (1.6, y0 + 1.0, 2.0), "hallB")
    out.append(block([(x, y0 + 1.19, z) for x in (0.95, 2.35) for z in (2.0, 4.3)] + [(x, y0 + 1.25, z) for x in (0.95, 2.35) for z in (2.0, 4.3)], 0.0, light(*EMBER, by=lambda c: step(4.4, 2.0, c.P[:, 2]) * 0.9), cut=0).on("hearth").set(name="fire", dens=0.5, ghost=True))
    # string course of pale stone
    out.append(box(2 * w + 0.16, y1 - y0 + 0.16, 0.16, 0.02, masonry(dict(NEW, col=NEW["trim"], dark=NEW["col"]), 0)).move(0, MID, 2.28).on("hallL").set(name="course", dens=0.5)) if False else None
    return out


def roofs(m):
    """Two halves that part over the crack; gold on the ridge, dormers with a light in each."""
    out = []
    w, y0, y1 = HALL
    half_ = (y1 - y0) / 2 + 0.30
    for b, x0, x1, at in (("roofL", -w - 0.28, 0.35, -1.2), ("roofR", 0.35, w + 0.28, 1.6)):
        m.bone(b, (at, MID, EAVE))
        for s in (1, -1):
            def fn(u, v, s=s, x0=x0, x1=x1):
                a = u if s < 0 else 1 - u
                return np.stack([x0 + (x1 - x0) * a, MID + s * half_ * v, RIDGE - (RIDGE - EAVE + 0.22) * v - 0.16 * np.sin(np.pi * v)], -1)
            out.append(sheet(fn, (4, 5), (90, 100), 0.10, slates()).on(b).set(name="slates", dens=0.9, soft=45.0))
        out.append(limb([(x0, MID, RIDGE + 0.04), (x1, MID, RIDGE + 0.04)], [(0.09, 0.09)] * 2, (5, 2), (24, 50), gold(), power=3).on(b).set(name="ridge", dens=0.7))
        g = x0 + 0.26 if at < 0 else x1 - 0.26
        out.append(block([(g + k, y, z) for k in (-0.14, 0.14) for y, z in ((y0 + 0.02, EAVE - 0.05), (y1 - 0.02, EAVE - 0.05), (MID, RIDGE - 0.25))], 0.02, masonry(NEW, lit=[(MID, 5.7, (-1 if at < 0 else 1, 0), 0.5, 1.1)])).on(b).set(name="gable", dens=0.7))
        # a dormer
        x, y, z = (-1.45 if at < 0 else 1.65), y0 + 0.28, 5.55
        out.append(block([(x + a * 0.36, y + d_, z + h) for a in (-1, 1) for d_ in (-0.02, 1.0) for h in (0.0, 0.78)] + [(x, y + d_, z + 1.16) for d_ in (-0.02, 1.0)], 0.02, lambda c, x=x, z=z: windows(boards("#8d7a63", 0.16)(c), c, [(x, z + 0.12, (0, -1))], 0.40, 0.78)).on(b).set(name="dormer", dens=1.0))
        for s in (1, -1):
            out.append(block([(x + s * k, y + d_, z + h) for d_ in (-0.14, 1.15) for k, h in ((0.0, 1.27), (0.0, 1.18), (0.50, 0.66), (0.50, 0.76))], 0.01, boards(SLATE, 0.18)).on(b).set(name="hood", dens=0.7))
    # the bell, astride of the ridge: it is rung when a ring is lost
    bx, bz = -0.75, RIDGE - 0.1
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(timber((bx + sx * 0.52, MID + sy * 0.52, bz - 0.55), (bx + sx * 0.46, MID + sy * 0.46, bz + 1.32), 0.075).on("roofL"))
    out.append(block([(bx + sx * 0.62, MID + sy * 0.62, bz + z) for sx in (-1, 1) for sy in (-1, 1) for z in (-0.5, 0.18)], 0.02, boards(WOOD, 0.2)).on("roofL").set(name="belfry", dens=0.7))
    out.append(block([(bx + sx * 0.72, MID + sy * 0.72, bz + 1.28) for sx in (-1, 1) for sy in (-1, 1)] + [(bx + sx * 0.72, MID + sy * 0.72, bz + 1.36) for sx in (-1, 1) for sy in (-1, 1)] + [(bx, MID, bz + 2.05)], 0.015, boards(SLATE, 0.2)).on("roofL").set(name="hat", dens=0.7))
    m.bone("bell", (bx, MID, bz + 1.22), "roofL")
    out.append(lathe([(0.0, 0.0), (0.0, 0.09), (-0.10, 0.17), (-0.40, 0.21), (-0.62, 0.34), (-0.70, 0.37), (-0.70, 0.28), (-0.35, 0.0)][::-1], 12, 60, gold(), 0.01, "z").move(bx, MID, bz + 1.24).on("bell").set(name="bell", dens=1.0))
    out.append(ball(0.09, 6, 20, steel(IRON_MID)).move(bx, MID, bz + 0.50).on("bell").set(name="clapper", dens=0.5))
    for x, b in ((-2.1, "roofL"), (2.15, "roofR")):
        m.bone("smoke" + ("" if x < 0 else "1"), (x, MID + 0.9, RIDGE + 0.5), b)
        out.append(box(0.52, 0.52, 2.2, 0.03, masonry(NEW), top=(0.9, 0.9)).move(x, MID + 0.9, RIDGE - 0.65).on(b).set(name="chimney", dens=0.7))
    return out


def porch(m):
    """Before the hall: the door, over it the great banner, teeth on top."""
    out = []
    x, y0, y1, top = 1.22, -2.75, HALL[1] + 0.1, 4.55
    m.bone("porch", (0, -2.0, Z0))
    lit = []

    def skin(c):
        d = masonry(NEW, 1.0, lit=[(-0.78, 2.9, (0, -1), 0.24, 0.8), (0.78, 2.9, (0, -1), 0.24, 0.8)])(c)
        e = arch(c.P[:, 0], c.P[:, 2] - Z0, 1.25, 1.95)
        on = (c.N[:, 1] < -0.7)
        d = lay(d, plain(c, NEW["trim"], 0.9, edge="#efe4d0", edgy=0.6), ((e < 0.16) & on).astype(np.float32))
        o = lay(boards(WOOD, 0.20)(c), steel(IRON_MID)(c), (np.minimum(np.abs(c.P[:, 2] - Z0 - 0.45), np.abs(c.P[:, 2] - Z0 - 1.15)) < 0.07).astype(np.float32))
        o = lay(o, light(*EMBER, by=lambda c: np.clip(1.0 - np.abs(c.P[:, 0]) * 14, 0, 1))(c), (np.abs(c.P[:, 0]) < 0.06).astype(np.float32))      # it stands ajar
        return lay(d, o, ((e < 0) & on).astype(np.float32))
    out.append(block([(a * x, y, z) for a in (-1, 1) for y in (y0, y1) for z in (Z0 - 0.02, top)], 0.03, skin).on("porch").set(name="porch", dens=1.1))
    n = 3
    for i in range(n):
        m.bone(f"crown{i}", (-x + (2 * i + 1) * x / n, y0, top + 0.2), "porch")
        a = -x - 0.10 + i * (2 * x + 0.2) / n
        l = (2 * x + 0.2) / n
        out.append(chunk([(a, top - 0.12), (a + l, top - 0.12), (a + l, top + 0.26), (a + l * 0.8, top + 0.26), (a + l * 0.8, top + 0.72), (a + l * 0.2, top + 0.72), (a + l * 0.2, top + 0.26), (a, top + 0.26)], y0 - 0.14, y0 + 0.26, masonry(NEW)).on(f"crown{i}").set(name="tooth", dens=0.8))
    for s in (1, -1):
        out.append(block([(s * (x - 0.28), y, top - 0.12 + z) for y in (y0 + 0.2, y1) for z in (0, 0.55)] + [(s * (x + 0.10), y, top - 0.12 + z) for y in (y0 + 0.2, y1) for z in (0, 0.55)], 0.03, masonry(NEW)).on("porch").set(name="breast", dens=0.6))
    out.append(plank(-x, x, y0 + 0.2, y1, top + 0.04).on("porch"))
    m.bone("flag", (0, y0 - 0.1, top - 0.2), "porch")
    out.append(timber((-0.72, y0 - 0.15, top - 0.22), (0.72, y0 - 0.15, top - 0.22), 0.05).on("flag"))
    out.append(colours((0, y0 - 0.17, top - 0.23), 1.15, 1.75).on("flag"))
    for s in (-1, 1):                          # two more, on the hall
        b = "flagL" if s < 0 else "flagR"
        m.bone(b, (s * 2.35, HALL[1] - 0.06, EAVE - 0.25), "hallL" if s < 0 else "hallR")
        bx = s * 2.38
        out.append(timber((bx - 0.30, HALL[1] - 0.08, EAVE - 0.30), (bx + 0.30, HALL[1] - 0.08, EAVE - 0.30), 0.03).on(b))
        out.append(colours((bx, HALL[1] - 0.10, EAVE - 0.31), 0.46, 2.2).on(b))
    for s in (-1, 1):                          # lanterns by the door
        out.append(lathe([(0.0, 0.0), (0.02, 0.10), (0.10, 0.14), (0.42, 0.17), (0.46, 0.22), (0.62, 0.05), (0.70, 0.0)], 6, 30, lambda c: lay(steel(IRON_MID)(c), light(*EMBER, by=lambda c: 0.8 + 0 * c.q[:, 0])(c), ((c.q[:, 0] > 0.11) & (c.q[:, 0] < 0.42)).astype(np.float32)), 0.006, "z").move(s * 0.98, y0 - 0.12, 1.55).on("porch").set(name="lantern", dens=0.8))
    return out


def towers(m):
    out = []
    for n, (x, y, r, h, c) in TOWERS.items():
        front = -90
        lit = [(front, 1.5, 0.30, 0.75), (front, JOIN + 1.0, 0.34, 0.95)] + ([(front, h - 1.3, 0.34, 0.9)] if h > 5.5 else []) + [(180 if x < 0 else 0, JOIN + 0.9, 0.34, 0.95)]
        skin = round_masonry((x, y, 0), r, NEW, lit, 1.2)
        m.bone(f"{n}0", (x, y, 0))
        m.bone(f"{n}1", (x, y, JOIN))
        o = [(px, py) for px, py in ring(10, 1.0, 0.0)]
        tip_ = np.random.default_rng(len(n) + int(h * 10))
        cutz = [JOIN + tip_.uniform(-0.22, 0.22) for _ in o]
        out.append(block([(x + px * r * 1.12, y + py * r * 1.12, 0.0) for px, py in o] + [(x + px * r, y + py * r, JOIN + 0.02) for (px, py), z in zip(o, cutz)], 0.03, skin).on(f"{n}0").set(name="foot", dens=0.9))
        out.append(block([(x + px * r, y + py * r, JOIN) for px, py in o] + [(x + px * r * 0.96, y + py * r * 0.96, h) for px, py in o], 0.03, skin).on(f"{n}1").set(name="shaft", dens=1.0))
        trim = masonry(dict(NEW, col=NEW["trim"], dark=NEW["col"]), 0)
        out.append(lathe([(-0.30, 0.0), (-0.30, r * 0.94), (-0.04, r * 1.18), (0.16, r * 1.18), (0.16, 0.0)], 10, 70, trim, 0.02, "z").move(x, y, h).on(f"{n}1").set(name="ledge", dens=0.8))
        if n != "br":
            b = f"{n}2"
            m.bone(b, (x, y, h + 0.1), f"{n}1")
            out += [p.on(b) for p in cone((x, y), r * 1.24, h + 0.12, c)]
            continue
        # the beacon: a great bowl of fire on open teeth, so that one sees it from above
        b = "br2"
        m.bone(b, (x, y, h + 0.1), "br1")
        for i in range(6):
            a = TAU * i / 6 + 0.26
            a0, a1 = a - 0.36, a + 0.36
            out.append(block([(x + q * r * math.cos(k), y + q * r * math.sin(k), h + z) for q in (0.86, 1.18) for k in (a0, a1) for z in (0.08, 0.62)], 0.03, masonry(NEW)).on(b).set(name="tooth", dens=0.7))
        out.append(lathe([(0.0, 0.0), (0.0, 0.34), (0.26, 0.30), (0.52, 0.80), (0.68, 0.88), (0.68, 0.70), (0.54, 0.0)], 12, 60, gold(), 0.012, "z").move(x, y, h + 0.12).on(b).set(name="bowl", dens=0.9))
        m.bone("beacon", (x, y, h + 0.5), b)
        for i, (k, hh, rr) in enumerate(((0.0, 1.9, 0.52), (2.1, 1.25, 0.40), (4.2, 1.05, 0.38), (5.6, 0.85, 0.30))):
            o_ = V(x + 0.34 * math.cos(k) * (i > 0), y + 0.34 * math.sin(k) * (i > 0), h + 0.62)
            out.append(limb([o_, o_ + V(0.02, 0, hh * 0.35), o_ + V(-0.03, 0.02, hh * 0.7), o_ + V(0.05, 0, hh)], [rr * 0.8, rr, rr * 0.55, 0.01], (7, 5), (30, 40), light(*EMBER, by=lambda c, z0=h: step(z0 + 2.3, z0 + 0.7, c.P[:, 2])), up=(1, 0, 0)).on("beacon").set(name="flame", dens=0.9, ghost=True, alone=True, soft=80))
    return out


def clips(m):
    bx, by = TOWERS["br"][:2]
    # (stage, second, how long, where to, turned)
    loose = {
        "fr2": [(1, 0.25, 0.95, (0.85, -0.75, -4.2), (66, 42, 20))], "crown2": [(1, 0.10, 0.75, (0.15, -0.60, -4.3), (95, 8, 20))], "flagR": [(1, 0.55, 0.9, (0.1, -0.30, -2.9), (30, 4, 24))],
        "hallR": [(2, 0.35, 0.85, (0.25, -1.00, -1.55), (52, 10, 10))], "roofR": [(2, 0.55, 0.95, (0.05, -0.20, -2.5), (20, 8, 4)), (3, 1.2, 0.8, (0, 0, -1.7), (-24, 0, 0))],
        "fl1": [(2, 0.15, 1.05, (-0.55, -0.60, -2.15), (26, -30, 14))], "crown0": [(2, 0.2, 0.7, (-0.2, -0.65, -4.3), (88, -6, -14))], "fl2": [(2, 0.45, 0.9, (-0.35, -0.40, -1.1), (28, -34, 20))],
        "br1": [(3, 0.35, 1.25, (-1.35, -1.20, -1.75), (40, -52, 6))], "br2": [(3, 0.75, 0.95, (-0.25, -0.30, -0.5), (16, -24, 20))],
        "roofL": [(3, 1.10, 0.85, (-0.2, -0.15, -3.9), (-7, -9, 3))], "hallL": [(3, 1.30, 0.85, (-0.1, 0, -3.5), (3, -5, 0))], "hallB": [(3, 1.15, 0.9, (0.1, 0.2, -3.3), (-4, 6, 2))],
        "porch": [(3, 1.45, 0.8, (0.05, -0.15, -3.5), (7, 3, 3))], "bl1": [(3, 1.0, 1.0, (-0.45, 0.35, -2.9), (-18, -24, 10))], "bl2": [(3, 1.3, 0.9, (-0.5, 0.4, -2.6), (-30, -30, 0))],
        "fr1": [(3, 0.9, 0.9, (0.35, -0.3, -1.9), (16, 24, 8))],
        "fl0": [(3, 1.6, 0.6, (0, 0, -1.5), (3, -3, 0))], "fr0": [(3, 1.6, 0.6, (0, 0, -1.55), (-3, 4, 0))], "bl0": [(3, 1.7, 0.6, (0, 0, -1.4), (-4, 0, 0))], "br0": [(3, 1.2, 0.6, (0, 0, -1.3), (4, 3, 0))]}
    leans = {"fl1": {1: (-0.03, 0, -0.02, 0, -2.5, 0), 2: (-0.03, 0, -0.02, 0, -2.5, 0)}, "hallR": {1: (0.05, -0.04, -0.04, 1, 1, 0), 2: (0.05, -0.04, -0.04, 1, 1, 0)},
             "roofR": {1: (0.04, 0, -0.05, 0, 1.5, 0), 2: (0.04, 0, -0.05, 0, 1.5, 0)}, "br1": {2: (-0.03, 0, 0, 1, -2, 0), 3: (-0.03, 0, 0, 1, -2, 0)}}

    def burns(p, t, much=1.0):
        k = 1 + 0.10 * math.sin(t * TAU * 11) + 0.06 * math.sin(t * TAU * 23 + 1)
        p.size("beacon", (much * (2 - k), much * (2 - k), max(0.01, much * k))).turn("beacon", x=3 * wave(t, 7), y=4 * wave(t, 5, 0.2), z=30 * t * 12)

    def idle(p, t):
        for i, b in enumerate(("flag", "flagL", "flagR")):
            p.turn(b, x=-1.2 + 1.3 * wave(t, 2, 0.2 * i), z=0.6 * wave(t, 1, 0.3 * i))
        burns(p, t)

    def also(p, stage, s):
        out = ease(s, (0.9, 1), (1.5, 1.5), (1.9, 0.01)) if stage == 3 else 1.0
        p.size("beacon", out)
    m.info["fires"] = [[3.2, -2.5, 4.2], [1.6, -0.6, 2.2]]
    fall = Fall(m, loose, leans, (1.5, 2.0, 3.2), idle, also)

    def tolls(stage):
        def f(p, t):
            idle(p, t) if not stage else fall.at(p, stage, 9.0)
            k = ease(t, (0, 0), (0.12, 1), (0.72, 1), (1, 0))
            p.turn("bell", y=52 * k * math.sin(t * TAU * 5))
        return f
    for i in range(3):
        m.clip("ring" + ("" if i == 0 else str(i)), 6.0, tolls(i), False)


def fort_keep(textures=True):
    m = Model("fort_keep", "humans", size=2048)
    m.add(terrace(m), [p for p in hall(m) if p is not None], roofs(m), porch(m), towers(m))
    clips(m)
    m.build(textures)
    return m
