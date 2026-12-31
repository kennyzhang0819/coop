"""The Root Mole: a root that walks and noses out ore. A bent trunk of bark whose tip is its nose, two leaves for ears, a rose at its
foot. The old picture has one clip and ore grown onto it; this is the creature alone. `work`: the nose bores into the ground."""
from animals import *
from fall import *
import plants
from plants import vine, petal, bark, sw, lit, BARK, FERN, AMBER

CELL, FOOT = 53, 34
ROSE = "plant_rose"
SL = 0.42


def draw(view, k=None, d=(0, 0), nose=(0, 0), t=0.0, bits=0, ears=0.0):
    """nose: (ahead, up) from where it hangs at rest."""
    way = Way(FACING[view], SL)
    sc = Scene(way)
    up = way.n > 0
    at = lambda f, s, z: way.at(f + d[0], s, z + d[1])
    # four root legs
    for i, (f, s) in enumerate(((-4.6, 2.8), (-4.6, -2.8), (0.6, 3.0), (0.6, -3.0))):
        u, z = 0.0, 0.0
        if k is not None:
            q = (k + (0.0, 0.5, 0.5, 0.0)[i]) % 1.0
            u, z = (2.2 * (1 - 4 * q), 0.0) if q < 0.5 else (2.2 * (4 * q - 3), 2.0 * math.sin(math.pi * (q - 0.5) * 2))
        dark = 1 if way.far(0, s) > 0.2 else 0
        q = [at(f * 0.7, s * 0.6, 4.4), way.at(f + u * 0.5 + (-0.6 if i < 2 else 0.8), s * 1.4, 2.8 + z), way.at(f + u, s * 1.3, z)]
        sc.add(way.far(f, s) + 0.4, lambda g, q=q, dark=dark: (vine(g, q, 2.4, 1.4, BARK, dark), g.dot("bone", 4 - dark, (round(q[2][0]) + 1, round(q[2][1])))))
    # the trunk: up from the haunch, over, and down to the nose
    w = 0.5 * math.sin(2 * math.pi * t)
    T = [(-4.6, 0, 3.6), (-4.2, 0, 9.0 + w * 0.3), (0.6, 0, 13.0 + w), (5.0 + nose[0] * 0.7, 0, 9.6 + w + nose[1] * 0.6), (6.0 + nose[0], 0, 4.4 + nose[1])]
    pts = [at(*p) for p in T]
    L = [4.8, 4.4, 4.2, 3.4, 1.6]
    n = 4
    for i in range(n):  # in lengths, so that the nose goes behind the haunch when he leaves us
        a, e = pts[i], pts[i + 1]
        m = ((pts[max(0, i - 1)][0] + a[0] * 2 + e[0]) / 4, 0)
        far = way.far((T[i][0] + T[i + 1][0]) / 2)
        sc.add(far * 1.3 - (1 if i in (1, 2) else 0), lambda g, a=a, e=e, i=i: tube(g, [a, e], (L[i] / 2 + 0.2, L[i + 1] / 2 + 0.2), BARK, lambda X, Y: bark(X, Y) * 0.8, 0, i == 0, (0, 0), 4))
    x, y = (round(v) for v in pts[4])
    sc.add(way.far(8) * 1.3 - 1, lambda g: g.dot("bone", 4, (x, y + 1)))
    if not up:  # one drop of sap for an eye, as all plants have one light
        for s in ((1.6,) if view != "down" else (0,)):
            u, v = (round(q) for q in at(4.2 + nose[0] * 0.6, s, 10.8 + w + nose[1] * 0.6))
            sc.add(-30, lambda g, u=u, v=v: (g.dot(AMBER, lit(t), (u, v)), g.dot(AMBER, 3, (u, v + 1))))
    # two leaves for ears
    for s, L_, z in ((2.2, 8.4, 12.0), (-2.2, 8.8, 12.6)):
        o = at(-1.6, s * 0.5, z + w)
        e = at(-4.6 if s > 0 else 0.4, s * (1.9 if view != "side" else 1), z + (5.4 if s > 0 else 9.0) + w + ears * 3)
        dg, l = math.degrees(math.atan2(e[1] - o[1], e[0] - o[0])), max(6.4, math.dist(o, e))
        far = way.far(0, s) > 0.2
        sc.add(way.far(-1, s * 3) * 0.6 - (6 if up else 4), lambda g, o=o, dg=dg, l=l, far=far, s=s: petal(g, o[0], o[1], dg + sw(t, 0.2 if s > 0 else 0, 7), l, 5.0, FERN, rib=True, dark=0.6 if far else -0.2))
    # the rose at the haunch: on his right side, seen from behind and beside, its edge from ahead
    f, s, z = {"side": (-4.4, 3.4, 3.6), "back": (-6.0, 1.0, 4.4), "up": (-6.6, 0, 4.4), "front": (-4.0, 4.4, 4.4), "down": (-3.6, 4.6, 5.0)}[view]
    x0, y0 = at(f, s, z)

    def rose(g):
        small = view in ("front", "down")
        r = 2.8 if small else 4.0
        for j in range(5):
            a = 72 * j - 90 + 5 * math.sin(2 * math.pi * t)
            petal(g, x0, y0, a, r, r * 0.95, ROSE, dark=0.3 if 40 < a % 360 < 140 else -0.5, fat=1.0, rim=j == 0)
        X, Y = round(x0), round(y0)
        g.dot(AMBER, 5, (X, Y)); g.dot(AMBER, 3, (X + 1, Y), (X, Y + 1))
    sc.add(way.far(f, s) - (9 if up else 6 if view != "down" else 1), rose)
    if bits:
        u, v = way.at(6.6 + nose[0], 0, 0.6)

        def earth(g):
            for j in range(8):
                r, l = math.radians(195 + 150 * rnd(j, bits, 1)), 1.6 + 5.4 * rnd(j, bits, 2)
                c = ("copper", 4) if j % 4 == 0 else ("leather", 2 + j % 3)
                g.dot(*c, (round(u + l * math.cos(r)), round(v + l * math.sin(r))))
            for i in range(-3, 4):
                g.dot("leather", 3 if (i + bits) % 2 else 2, (round(u) + i, round(v) + 1))
        sc.add(-60 if not up else way.far(9) * 1.3 - 1.5, earth)
    return sc.fig()


def view(v):
    D = lambda **k: draw(v, **k)
    c = {"idle": [D(t=i / 8, nose=(0.5 * math.sin(math.pi * i / 4), 0.6 * math.sin(math.pi * i / 4 + 1)), ears=0.2 * math.sin(math.pi * i / 4)) for i in range(8)],
         "walk": [D(k=i / 8, d=(0, 0.7 * (i % 4 > 1)), t=i / 8, nose=(0.6, 0.8 + 0.6 * math.sin(math.pi * i / 2)), ears=-0.5) for i in range(8)],
         "wind": [D(d=(-1, 0), nose=(-1.4, 2.4), t=0.1, ears=0.6), D(d=(-1.6, 0.4), nose=(-1.8, 5.6), t=0.2, ears=1.0)],
         "hit": [D(d=(1.4, 0), nose=(3.4, 4.0), t=0.4, ears=-0.8), D(d=(2.2, 0), nose=(4.2, 0.4), t=0.5, ears=-1.2), D(d=(1.6, 0), nose=(3.0, -1.4), t=0.6, ears=-0.6)],
         "rest": [D(d=(0.6, 0), nose=(1, 0), t=0.8), D(t=0.9)],
         "work": [D(d=(0.4, (0, -0.6, -1, -0.6, 0, 0.3)[i]), nose=(0.6, (-1.4, -3.0, -3.8, -3.0, -1.0, 1.0)[i]), t=i / 6, ears=(0, -0.5, -0.8, -0.4, 0.3, 0.5)[i], bits=(0, 1, 2, 3, 4, 0)[i]) for i in range(6)]}
    return {"clips": c, "tip": Way(FACING[v], SL).at(9, 0, 5)}


def views():
    out = {v: view(v) for v in ("side", "back", "front", "up", "down")}
    # it stiffens, topples and dries; the rose sheds
    a = draw("side", nose=(-1, 1.6), ears=0.6).px
    dry = lambda px, k: {q: ((BARK if c[0] == FERN and k > 1 else c[0]), max(min(1, c[1]), c[1] - (1 if k else 0))) if isinstance(c, tuple) else c for q, c in px.items()}
    fall = []
    for i, (deg, k) in enumerate(((0, 0), (-14, 0), (-40, 0), (-74, 1), (-88, 1), (-88, 2), (-88, 2))):
        px = tilt(a, (-4, 0), deg, ((0, 0, 1, 3, 4, 4, 4)[i], 0))
        f = stamp(Fig(), pale(px) if i == 0 else dry(rest_on(px, 1) if i > 1 else px, k))
        for j in range((0, 2, 4, 5, 4, 3, 0)[i]):
            x, y = -9 + round(18 * rnd(j, 2, 1)), min(0, -13 + 3 * i + round(4 * rnd(j, 2, 2)))
            f.dot(ROSE, 4 - j % 2, (x, y), (x + 1, y)); f.dot(ROSE, 2, (x, y + (y < 0)))
        fall.append(f)
    out["side"]["clips"]["death"] = fall
    out["side"]["whole"] = True
    return out
