"""The Ore Beetle: three red plates with the fire showing between them, six iron legs, jaws of steel. The old picture has one clip and
a heap of ore grown onto it; this is the animal alone, from every side. `work`: it chews at the ore before it."""
from animals import *
from fall import *

core.RAMPS.update({  # from ../screep, tools/pixel/rich/army_stoker.py
    "ferrum": ["#0c0e13", "#1e222b", "#353b47", "#555d6b", "#868f9c", "#ccd3d8"],
    "enamel": ["#35110b", "#742612", "#b8471a", "#e8772a", "#ffae5a", "#ffe6b8"],
    "melt": ["#5c1a07", "#bd440b", "#f78d1b", "#ffcb3c", "#fff290", "#ffffee"],
    "edge": ["#1b1f27", "#4a5260", "#7d8794", "#adb6bf", "#dde3e6", "#ffffff"],
})
CELL, FOOT = 39, 26
RED, IRON, MELT, STEEL = "enamel", "ferrum", "melt", "edge"
SL = 0.42


def draw(view, k=None, d=(0, 0), pitch=0.0, gape=0.0, t=0.0, bits=0):
    way = Way(FACING[view], SL)
    b = Body(way, d, pitch, (0, 4))
    sc = b.sc
    up = way.n > 0
    for side_ in (1, -1):
        for i, f in enumerate((3.2, 0.2, -3.0)):
            u, z = 0.0, 0.0
            if k is not None:
                q = (k + (0.5 if (i + (side_ > 0)) % 2 else 0)) % 1.0
                u, z = (1.9 * (1 - 4 * q), 0.0) if q < 0.5 else (1.9 * (4 * q - 3), 1.6 * math.sin(math.pi * (q - 0.5) * 2))
            h, n, e = b.at(f, 2.2 * side_, 4.2), (f * 1.5 + u * 0.5, 5.2 * side_, 5.0 + z), (f * 1.9 + u, 6.0 * side_, z)
            q = [way.at(*p) for p in (h, n, e)]
            dark = 1 if way.far(0, side_) > 0.2 else 0
            sc.add(way.far(f, 5 * side_) + 0.5, lambda g, q=q, dark=dark: (g.limb(q[:2], IRON, 2, dark), g.limb(q[1:], IRON, 2, dark), g.limb(q[1:], STEEL, 1, 1 + dark), g.dot(STEEL, 4 - dark, (round(q[2][0]), round(q[2][1])))))
    # the head and its jaws
    hf = way.far(6, 0)
    for s in (1, -1):
        o = 1.0 + gape
        q = [way.at(*b.at(*p)) for p in ((5.4, 1.8 * s, 4.4), (8.6, 3.2 * s * o, 4.0), (11.2, 0.9 * s * o + 0.4 * s, 3.4))]
        sc.add(hf + way.far(3, 2 * s) * 0.5 - (0 if up else 6), lambda g, q=q, s=s: (tube(g, q, (1.5, 1.4, 0.7), STEEL, None, 1 if way.far(0, s) > 0.2 else 0, hi=5)))
    b.mass([(5.0, 0, 5.0, 2.6, 2.8, 2.5)], IRON, None, near=-0.5 if up else 5)
    if not up:
        for s in ((1, -1) if view != "side" else (1,)):
            x, y = (round(v) for v in way.at(*b.at(6.6, 1.9 * s, 5.8)))
            sc.add(-40, lambda g, x=x, y=y: g.dot(MELT, 5, (x, y), *(((x + 1, y),) if view != "down" else ())))
    # three plates, each over the next behind it, a line of fire where they part
    glow_ = 5 if math.sin(2 * math.pi * t) > -0.2 else 4
    for i, (f, z, rf, rs, rz) in enumerate(((-4.0, 5.2, 3.2, 3.9, 3.3), (-0.6, 6.0, 3.6, 4.6, 3.9), (3.0, 5.8, 3.2, 4.1, 3.6))):
        x, y = way.at(*b.at(f, 0, z))
        rx, ry = way.wide(rf, rs), math.hypot(rz, way.deep(rf, rs) * SL)
        low = y + ry * 0.36

        def plate(g, x=x, y=y, rx=rx, ry=ry, low=low, i=i):
            c = mass(g, [(x, y, rx, ry)], RED, None, 1, 4, True, -0.12, (0, 0), 0.16, lambda X, Y: Y <= low)
            if i < 2 or up:
                rim = [q for q in c if (q[0], q[1] + 1) not in c]
                for q in rim:
                    if abs(q[0] - x) < rx * 0.55:
                        g.dot(MELT, glow_ - (1 if (q[0] + i) % 3 else 0), q)
        sc.add((i if up else -i) * 0.6 - (3 if not up else 4), plate)
    # a seam down the middle and a spot of fire at the tail
    if up:
        p = [way.at(*b.at(f, 0, z)) for f, z in ((3, 9.2), (-0.6, 9.8), (-4, 8.4), (-6.6, 6))]
        sc.add(-9, lambda g: [g.dot(RED, 1, q) for a, e in zip(p, p[1:]) for q in lines(a, e)[1:]])
        x, y = (round(v) for v in p[3])
        sc.add(-9.5, lambda g: g.dot(MELT, glow_ - 1, (x, y), (x + 1, y)))
    if bits:
        x, y = way.at(12.4, 0, 1.6)

        def crumbs(g):
            for j in range(6):
                r, l = math.radians(200 + 140 * rnd(j, bits, 1)), 1.5 + 4.4 * rnd(j, bits, 2)
                g.dot("copper" if j % 3 else MELT, 4 if j % 2 else 5, (round(x + l * math.cos(r)), round(y + l * math.sin(r))))
        sc.add(-50 if not up else 9, crumbs)
    return sc.fig()


def view(v):
    D = lambda **k: draw(v, **k)
    c = {"idle": [D(d=(0, (0, 0, 0, 0.5, 0.6, 0.6, 0.5, 0)[i]), gape=0.12 * math.sin(math.pi * i / 4), t=i / 8) for i in range(8)],
         "walk": [D(k=i / 8, d=(0, 0.5 * (i % 4 > 1)), t=i / 8) for i in range(8)],
         "wind": [D(d=(-1.4, 0.4), pitch=8, gape=0.7, t=0.1), D(d=(-2, 0.8), pitch=14, gape=1.0, t=0.2)],
         "hit": [D(d=(2.4, 0), pitch=-6, gape=0.3, t=0.4), D(d=(3, 0), pitch=-8, gape=-0.5, t=0.5), D(d=(1.8, 0), pitch=-4, gape=-0.4, t=0.6)],
         "rest": [D(d=(0.8, 0), t=0.8), D(t=0.9)],
         "work": [D(d=((0, 1.2, 1.8, 1.2, 0, -0.6)[i], 0), pitch=(-2, -8, -12, -8, -2, 4)[i], gape=(0.7, 0.2, -0.5, 0.1, 0.6, 0.9)[i], t=i / 6, bits=(0, 0, 1, 2, 3, 0)[i]) for i in range(6)]}
    return {"clips": c, "tip": Way(FACING[v], SL).at(11, 0, 4)}


def views():
    out = {v: view(v) for v in ("side", "back", "front", "up", "down")}
    # thrown on its back: the fire goes out between the plates
    a, w = draw("side"), draw("side", pitch=20, gape=0.8, k=0.3)
    cold = lambda px, k: {q: (("ferrum", 2) if c[0] == MELT and k else c) if isinstance(c, tuple) else c for q, c in px.items()}
    fall = [stamp(Fig(), pale(w.px)), stamp(Fig(), tilt(w.px, (0, -5), -50, (-2, -3))), stamp(Fig(), tilt(w.px, (0, -5), -120, (-4, -2)))]
    for i, deg in enumerate((-176, -186, -180, -180)):
        fall.append(stamp(Fig(), rest_on(cold(tilt((w if i % 2 else a).px, (0, -5), deg, (-5, 0)), i > 0), 1)))
    out["side"]["clips"]["death"] = fall
    out["side"]["whole"] = True
    return out
