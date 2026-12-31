"""The Howitzer: a siege tank. From behind: the reactor at the stern with its four stacks and lit grille, the turret's back
over it; from ahead: the glacis with its lamp and the two barrels one over the other. The turret turns on the hull."""
import functools
from solid import *
from fall import *

CELL, FOOT = 78, 52
SLANT = 0.36  # it is long: at half, it would grow by a third when it turns
P, D, L, G = "mech", "mech_dark", "cyan", "gold"
A, B = -20.0, 15.0  # the belts, from stern to bow
TOP = 13.0
WHEELS = [A + 5.2 + i * 6.2 for i in range(5)]
RING = (-5.0, 0.0)  # the turret's axis


def belt(f, z):
    """How far along the belt a place on its rim is."""
    if z > TOP / 2:
        return f
    return -f


def track_skin(t):
    def skin(f, s, z, tone):
        u = belt(f, z) if A + 2 < f < B - 2 else (z if f > 0 else -z)
        k = (u - t * 5.0) % 5.0
        d = min(f - A, B - f, z, TOP - z)
        return (D, (4 if tone > 3.4 else 3 if tone > 2 else 2) if k < 3.5 else 1)
    return skin


def wheels_skin(t):
    def skin(f, s, z, tone):
        d = min(f - A, B - f, z, TOP - z, (f - A + z) * 0.7 - 1.2, (B - f + z) * 0.7 - 1.2, (f - A + TOP - z) * 0.7 - 1.2, (B - f + TOP - z) * 0.7 - 1.2)
        dim = 0 if tone > 2.4 else -1
        if d < 2.2:
            u = belt(f, z) if min(z, TOP - z) < min(f - A, B - f) else (z if f < 0 else -z)
            k = (u - t * 5.0) % 5.0
            return (D, max(1, (3 if d < 1.1 else 2) + dim) if k < 3.6 else 1)
        if d < 3.1:
            return (D, 0)
        for x in WHEELS:
            r = math.hypot(f - x, z - TOP / 2)
            if r < 2.9:
                if r < 0.9:
                    return (P, 4 + dim)
                a = (math.atan2(z - TOP / 2, f - x) - t * 1.6) % (2 * math.pi)
                return (P, (1 if a < 0.7 and r > 1.4 else 4 if z > TOP / 2 + 0.8 else 3 if z > TOP / 2 - 1.2 else 2) + dim)
        return (D, 1)
    return skin


@functools.lru_cache(None)
def track(view, side, t):
    p = Part(Turn(Way(FACING[view], SLANT)))
    prof = [(A + 3, 0), (B - 3, 0), (B, 3), (B, TOP - 3), (B - 3, TOP), (A + 3, TOP), (A, TOP - 3), (A, 3)]
    s0, s1 = (4.5, 12.5) if side > 0 else (-12.5, -4.5)
    p.prism(prof, s0, s1, track_skin(t), wheels_skin(t))
    return p.draw()


@functools.lru_cache(None)
def hull(view):
    p = Part(Turn(Way(FACING[view], SLANT)))

    def skin(f, s, z, tone):
        if z > 18.9:  # the deck: plates, and a grating before the reactor
            if f < -11 and abs(s) < 10:
                return (D, 2 if round(f) % 2 else 1)
            return (P, 2 if abs(abs(s) - 9.2) < 0.5 or f % 8 < 0.8 else 3)
        if f > B - 9.4 and z > 17.2:  # the glacis: two plates and a hatch between them
            return (P, 2 if 3.6 < abs(s) < 4.5 else 3 if abs(s) < 3.6 else 4 if f < B - 4.6 else 3)
        return (P, tone)

    def sides(f, s, z, tone):
        return (P, tone if z > 14.6 else tone - 1.4)
    prof = [(A, 12), (B - 2, 12), (B + 1.5, 14.2), (B - 1, 17.4), (B - 9, 19), (A + 4, 19), (A - 0.8, 16.8)]
    p.prism(prof, -12.6, 12.6, skin, sides)
    p.draw().edges()
    e = 12.6
    for s in (e, -e):
        p.line([(A - 0.6, s, 15.6), (B + 0.5, s, 15.6)], G, 3)
        p.line([(A + 4, s, 15.6), (B - 6, s, 15.6)], G, 4)
        for f in (-14, -7, 0, 7):
            p.line([(f, s, 14.6), (f, s, 12.4)], P, 1)
    p.line([(B + 1.2, -e, 14.6), (B + 1.2, e, 14.6)], G, 3)
    p.line([(A - 0.7, -e, 16.2), (A - 0.7, e, 16.2)], G, 3)
    p.line([(A + 4, -8, 19), (A + 4, 8, 19)], P, 2)
    for s in (-7.5, 7.5):  # hatches and seams of the deck
        p.line([(B - 9, s, 19), (B - 1, s, 17.4)], P, 2)
    p.line([(B - 9, -12, 19), (B - 9, 12, 19)], P, 5)
    for f in (-14, -4, 3):
        for s in (10.6, -10.6):
            p.dots(P, 5, (f, s, 19)); p.dots(P, 2, (f + 1, s, 19))
    for f, s in ((B - 4, 10), (B - 4, -10)):  # lamps on the glacis
        z = 18
        for a, b, c in ((0, 0, 5), (0, 1, 4), (0, -1, 4), (1, 0, 3), (-1, 0, 4)):
            q = p.seen((f, s, z), 3)
            if q and (q[0] + b, q[1] + a) in p.px:
                p.px[q[0] + b, q[1] + a] = (L, c)
    return p


def seals(f, view, t, off):
    """Wax and vows on the flank we see; one hangs at the stern."""
    way = Way(FACING[view], SLANT)
    s = 13.0
    for i, x in enumerate((-9.0, 1.0)):
        q = way.at(x, s, 13.6)
        u, v = math.floor(q[0] + 0.5) + off[0], math.floor(q[1] + 0.5) + off[1]
        w = round(math.sin((t + i * 0.4) * 2 * math.pi) * 0.8)
        f.dot("red", 3, (u, v), (u + 1, v))
        for j in range(1, 5):
            z = w if j > 2 else 0
            f.dot("bone", 4, (u + z, v + j)); f.dot("bone", 3, (u + 1 + z, v + j))


@functools.lru_cache(None)
def reactor(view, lit):
    """At the stern: a box with a grille that glows on three sides, and four stacks."""
    p = Part(Turn(Way(FACING[view], SLANT)))

    def skin(f, s, z, tone):
        if z > 25.3:  # its lid
            return (D, 2 if min(abs(s), 7.8 - abs(s)) < 0.7 else 3)
        back = f < -22.4
        u = s if back else f + 18.1
        half = 6.6 if back else 3.6
        if z > 24.2 or z < 18.8 or abs(u) > half:
            return (D, min(4, tone + (0.8 if z > 24.2 else 0)))
        if 21.3 < z < 22.4:
            return (D, 1)
        if (u + half) % 2.7 < 1.6:
            return (L, (4 if z > 22 else 3) + (1 if lit and z > 22 else 0) - (0 if tone > 1.8 else 1))
        return (L, 1)
    p.block(-22.6, -13.6, -7.8, 7.8, 17.4, 25.4, skin, 1.0)
    return p.draw().edges()


@functools.lru_cache(None)
def stack(view):
    p = Part(Turn(Way(FACING[view], SLANT)))
    p.tube((0, 0, 0), (0, 0, 6.2), [(0, 2.0), (0.68, 2.0), (0.68, 2.5), (1, 2.5)], D, 10)
    p.draw()
    top = p.turn.flat((0, 0, 6.2))
    for x in range(-1, 2):
        p.px[round(top[0]) + x, round(top[1])] = (D, 0)
    return p


@functools.lru_cache(None)
def turret(view, yaw):
    """A flattened dome drawn out forward, a gold foot and a gold collar behind, a window on each side."""
    way = Way(FACING[view], SLANT)
    p = Part(Turn(way, yaw, 0, (RING[0], RING[1], 0)))
    cx = RING[0]

    def ring(k, half, wide):
        out = []
        for i in range(14):
            a = 2 * math.pi * (i + 0.5) / 14
            c, s = math.cos(a), math.sin(a)
            out.append((cx + math.copysign(abs(c) ** 0.8, c) * half * (1.0 if c > 0 else 0.94) + (1 - k) * 0.8, math.copysign(abs(s) ** 0.8, s) * wide))
        return out

    def skin(f, s, z, tone):
        if z < 20.0:
            return (P, 1)
        if z < 22.4:
            return (G, 3.4 if tone > 2 else 2)
        if f < cx - 7.2 + (z - 22) * 0.16 and z < 29.5:
            return (G, 3 + (z > 27) if tone > 2.2 else 2)
        seam = abs(f - cx - 1.5) < 0.55 or abs(z - 30.6) < 0.5
        return (P, tone + (z - 27.5) * 0.16 - (1 if seam else 0))
    p.loft([(19.0, ring(0, 9.2, 8.4)), (20.0, ring(0, 10.8, 10.0)), (22.6, ring(0, 10.6, 9.8)), (27.4, ring(0.4, 9.6, 8.8)), (31.0, ring(0.8, 7.0, 6.4)), (32.6, ring(1.0, 3.8, 3.4))], skin)
    p.draw().edges()
    # windows, as on the side view: a dark frame, a light in it
    for s in (9.2, -9.2):
        for i, row in enumerate(("bccb", "ceed", "cedd", "abbb")):
            for j, ch in enumerate(row):
                q = p.seen((cx + 2.4 - j * 1.35 * (1 if s > 0 else -1) * (-1), s, 27.2 - i * 1.15), 2.4)
                if q:
                    p.px[q] = (L, "Aabcde".index(ch) if ch in "abcde" else 1)
    # a hatch on the roof, rivets round the collar
    for a in range(0, 360, 45):
        r = math.radians(a)
        p.dots(P, 2, (cx + 1 + 2.6 * math.cos(r), 2.6 * math.sin(r), 32.0), slack=3)
    p.dots(P, 5, (cx + 0.4, 0, 32), slack=3)
    for s in (-5, 0, 5):
        p.dots(P, 5, (cx - 8.6, s, 26.6), slack=2)
    return p


@functools.lru_cache(None)
def guns(view, yaw, pitch, back):
    """Two barrels one over the other, with one band of gold and one muzzle block."""
    way = Way(FACING[view], SLANT)
    a = math.radians(pitch)
    p = Part(Turn(way, yaw, 0, (RING[0], RING[1], 0)))
    # pitch about the trunnion, written out so that the yaw stays about the turret's axis
    piv = (3.0, 26.2)
    def at(u, v):
        return piv[0] + (u - back) * math.cos(a) - v * math.sin(a), 0.0, piv[1] + (u - back) * math.sin(a) + v * math.cos(a)

    def skin(f, s, z, tone):
        u = (f - piv[0]) * math.cos(a) + (z - piv[1]) * math.sin(a) + back
        if 10.2 < u < 13.6:
            return (G, tone)
        if 2.5 < u < 9.8 and abs(s) > 1.2 and 1.4 < u % 2.4:
            return (P, tone - 0.7)
        return (P, tone)
    for v in (-2.5, 2.5):
        p.tube(at(0, v), at(20.5, v), [(0, 2.3), (0.50, 2.3), (0.50, 2.8), (0.67, 2.8), (0.67, 2.4), (0.78, 2.4), (0.78, 3.0), (1, 3.0)], skin, 12)
    p.draw()
    for v in (-2.5, 2.5):  # the bores, if we look into them
        q = p.seen(at(20.7, v), 2.0)
        if q and way.n * math.cos(math.radians(yaw)) + way.c * math.sin(math.radians(yaw)) < 0.05:
            for i, j in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1), (-1, 1), (1, -1)):
                if (q[0] + i, q[1] + j) in p.px:
                    p.px[q[0] + i, q[1] + j] = (D, 0) if (i, j) != (0, 1) else (L, 2)
    m = at(21.5, 0)
    return p, p.turn.flat(m), p.turn.point(at(10, 0))[1]


def strut(sc, way, f, s, k):
    """A leg swung out and dug in; `k`: how far."""
    o = 1 if f > 0 else -1
    a, b = way.at(f, s, 11), way.at(f + o * 6 * min(1, k * 1.4), s * (1 + 0.15 * k), 11 - 10 * k)

    def draw(g):
        g.limb([a, b], D, 4, 0)
        x, y = round(b[0]), round(b[1])
        g.g(x - 3, y, [" 34455 ", "2333444", "1222233"], D, rim=True)
    sc.add(way.far(f + o * 5, s) , draw)


def draw(view, turn=None, t=0.0, bob=(0, 0), pitch=0.0, back=0.0, siege=0.0, kick=(0, 0), lit=0):
    way = Way(FACING[view], SLANT)
    yaw = 0.0 if turn is None else turn - way.deg
    sc = Scene(way)
    up = lambda part, d: (lambda f: f.paint({(x + d[0], y + d[1]): c for (x, y), c in part.px.items()}, True))
    b, k = bob, (bob[0] + kick[0], bob[1] + kick[1])
    if siege:
        for f in (A + 1, B - 1):
            for s in (-9, 9):
                strut(sc, way, f, s, siege)
    for side in (-1, 1):
        sc.add(way.far(0, side * 8.5), up(track(view, side, t), (0, 0)))
    base = min(way.far(0, 8.5), way.far(0, -8.5))
    sc.add(base - 1, up(hull(view), b))
    sc.add(base - 1.5, lambda f: seals(f, view, t, b))
    # what stands on the deck, by where it is
    stern = way.far(-18, 0)
    axis = way.far(RING[0], RING[1])
    sc.add(base - 40 + stern * 0.5, up(reactor(view, lit), b))
    for f in (-20.4, -15.8):
        for s in (-3.6, 3.6):
            x, y = way.at(f, s, 25.2)
            x, y = round(x), round(y)
            sc.add(base - 41 + way.far(f, s) * 0.5, up(stack(view), (x + b[0], y + b[1])))
    tur = turret(view, yaw)
    gun, tip, gf = guns(view, yaw, pitch, back)
    sc.add(base - 40 + axis * 0.5, up(tur, k))
    sc.add(base - 40 + axis * 0.5 + (4 if gf > axis else -4), up(gun, k))
    fig = sc.fig()
    fig.tip = (tip[0] + k[0], tip[1] + k[1])
    return fig


TURNS = {"back": (22, 45, 67, 88), "front": (-22, -45, -67, -88)}
HIGH = 28


def view(v):
    T = TURNS[v]
    w = Way(FACING[v], SLANT)
    away = lambda k: (round(-w.c * k), round(w.n * k * SLANT))
    c = {"idle": [draw(v), draw(v, bob=(0, 1), lit=1)],
         "walk": [draw(v, t=i / 4.0, bob=(0, (0, 0, -1, 0)[i])) for i in range(4)]}
    aims = []
    for i, d in enumerate(T):
        c["hit@%d" % i] = [draw(v, d, back=4.2, kick=away(1), lit=1), draw(v, d, back=2.5, kick=away(1), bob=(0, 1)), draw(v, d, back=1.0)]
        c["hold@%d" % i] = [draw(v, d)]
        aims.append(c["hold@%d" % i][0].tip)
    c["set"] = [draw(v, bob=(0, 1)), draw(v, bob=(0, 1), siege=0.35), draw(v, bob=(0, 1), siege=0.75)] + [draw(v, siege=1.0, pitch=HIGH * q, back=b) for q, b in ((0.1, 0), (0.35, 0.5), (0.7, 0.5), (0.95, 0))]
    tips = []
    for i, d in enumerate(T):
        c["s_idle@%d" % i] = [draw(v, d, siege=1.0, pitch=HIGH)]
        c["s_wind@%d" % i] = [draw(v, d, siege=1.0, pitch=HIGH, back=1.0, lit=1)]
        c["s_hit@%d" % i] = [draw(v, d, siege=1.0, pitch=HIGH, back=6.0, bob=(0, 1), lit=1), draw(v, d, siege=1.0, pitch=HIGH, back=4.0, bob=(0, 1)), draw(v, d, siege=1.0, pitch=HIGH, back=2.0)]
        tips.append(c["s_idle@%d" % i][0].tip)
    return {"clips": c, "turns": list(T), "aims": aims, "tip": aims[1], "s_tip": tips[1]}


def side():
    """The shells go off: the turret is thrown up and comes down beside a burnt hull."""
    a = was("howitzer", 0)
    up = lambda x, y: y < -19 or (y < -17 and -13 < x < 9) or (x > 14 and y < -14)
    top, low = part(a, up), part(a, lambda x, y: not up(x, y))
    out = []
    # up, across, turned, how burnt, fire
    for i, (u, x, deg, burnt, hot) in enumerate(((2, 0, 0, 0, 1.0), (12, -2, -14, 1, 1.5), (17, -6, -48, 1, 1.2), (6, -15, -86, 2, 0.9), (-10, -21, -128, 2, 0.6), (-9, -21, -122, 2, 0.4), (-9, -21, -122, 2, 0.15))):
        f = Fig()
        if i < 4:
            stamp(f, char(low, burnt))
            blaze(f, (-4, -17), 9 * hot, 13 * hot, i)
        stamp(f, char(tilt(top, (-4, -22), deg, (x, -u)), min(burnt, 2)))
        if i >= 4:
            stamp(f, char(low, burnt))
            blaze(f, (-5, -17), 7 * hot, 10 * hot, i)
        embers(f, (-4, -20), i, 10 if i < 5 else 3, 7.0)
        out.append(f)
    return {"clips": {"death": out}, "cell": 116, "foot": 76}


def views():
    return {"side": side(), **{v: view(v) for v in ("back", "front")}}
