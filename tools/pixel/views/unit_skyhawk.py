"""The Skyhawk: a red fighter with a steel beak that folds up into a walker. From behind: the lit nozzle, two fins, a box of
missiles at each wing; on its legs the wings stand folded behind it like a cloak of blades. From ahead: beak, visor, tubes."""
import functools
from solid import *
from fall import *

CELL, FOOT = 113, 72
SL = 0.36
P, D, H, G, L = "mech", "mech_dark", "red", "gold", "cyan"
MID = 15.0  # height of the hull over the lowest thing under it, as in the side view


def part_(view, yaw, about=(0, 0, 0)):
    return Part(Turn(Way(FACING[view], SL), yaw, 0, about))


@functools.lru_cache(None)
def body(view, yaw, z0):
    """Hull, beak, visor, nozzle."""
    p = part_(view, yaw)

    def hull(f, s, z, tone):
        if z < z0 - 3.4:
            return (H, tone - 1)
        if abs(f + 6) < 0.6 or abs(f - 5) < 0.6:
            return (H, tone - 1)
        return (H, tone)

    def beak(f, s, z, tone):
        if abs(z - (z0 - 0.6 - (f - 9) * 0.12)) < 0.9 and f > 10:
            return (D, 0)  # the dark mouth
        return (P if z > z0 - 0.6 - (f - 9) * 0.12 else D, tone)

    def back(f, s, z, tone):
        return (P, tone + (0 if abs(s) > 1.2 else 0.6))
    p.hull([(-17, z0, 4.4, 4.6), (-9, z0, 5.8, 6.2), (3, z0, 6.2, 6.6), (10, z0 - 0.4, 4.6, 5.2)], hull)
    p.hull([(10, z0 - 0.4, 4.8, 5.4), (17, z0 - 1.2, 3.6, 4.2), (24, z0 - 2.2, 1.8, 2.2), (27.5, z0 - 2.8, 0.5, 0.6)], beak)
    # the crested back, a shell over the hull
    p.hull([(-13, z0 + 5.2, 2.4, 1.6), (-6, z0 + 6.2, 3.8, 2.6), (3, z0 + 6.2, 4.0, 2.8), (13, z0 + 3.4, 2.6, 2.0)], back)
    p.tube((-17, 0, z0), (-21, 0, z0), [(0, 4.2), (0.3, 4.8), (1, 4.4)], (D, 0.4), 12)
    p.draw().edges()
    for s in (6.1, -6.1):  # the gold line along the flank
        p.line([(-15, s * 0.86, z0 + 0.4), (-8, s, z0 + 0.2), (4, s, z0), (10, s * 0.76, z0 - 0.4)], G, 3, 2.0)
    for s in (2.6, -2.6):
        p.line([(12, s * 1.3, z0 + 3.4), (19, s * 0.9, z0 + 1.8), (25, s * 0.4, z0 - 0.6)], G, 3, 2.2)
    # the visor: a slit of light round the brow
    for i, (f, s, z) in enumerate(((3, 4.0, 5.4), (4.4, 4.0, 5.0), (5.8, 3.9, 4.6), (7.2, 3.6, 4.4), (8.6, 3.2, 4.2), (10, 2.8, 3.9), (11.4, 2.3, 3.6), (12.6, 1.6, 3.5), (13.2, 0.8, 3.4), (13.4, 0, 3.4))):
        for side in (1, -1):
            for up, c in ((0, 4), (-1, 3)):
                q = p.seen((f, s * side, z0 + z + 0.6), 3.4)
                if q:
                    q = (q[0], q[1] - up)
                    if q in p.px:
                        p.px[q] = (L, 5 if i in (5, 6) and up == 0 else c)
            q = p.seen((f, s * side, z0 + z + 0.6), 3.4)
            if q and (q[0], q[1] - 1) in p.px:
                p.px[q[0], q[1] - 1] = (D, 0)
    # the fire in the nozzle
    if p.turn.way_of((-1, 0, 0))[1] < -0.1:
        x, y = p.turn.flat((-21, 0, z0))
        for u in range(-3, 4):
            for v in range(-3, 4):
                r = math.hypot(u / max(0.4, abs(p.turn.way_of((-1, 0, 0))[1])), v)
                q = (round(x) + u, round(y) + v)
                if r < 3.4 and q in p.px:
                    p.px[q] = ("fire", 5 if r < 1.4 else 4 if r < 2.4 else 2)
    return p


@functools.lru_cache(None)
def fins(view, yaw, z0, side):
    p = part_(view, yaw)
    s = 3.6 * side
    p.sheet([(-16, s, z0 + 3), (-7, s, z0 + 5), (-13.5, s * 1.9, z0 + 15), (-20, s * 2.1, z0 + 16.4), (-19, s * 1.8, z0 + 12)], 1.7, P)
    p.draw().edges()
    p.line([(-20, s * 2.1, z0 + 16), (-14, s * 1.9, z0 + 14.6)], G, 4, 2)
    return p


@functools.lru_cache(None)
def wing(view, yaw, z0, side, flex):
    p = part_(view, yaw)
    a, b = 5 * side, 16.5 * side
    zt = z0 - 1.5 + flex
    p.sheet([(7, a, z0 - 0.5), (-8, a, z0 - 0.5), (-13, b, zt), (-3, b, zt)], 2.0, P)
    p.draw().edges()
    p.line([(7, a, z0 + 0.6), (-3, b, zt + 1)], G, 4, 2)
    p.line([(-1, a, z0 + 0.6), (-8.4, b, zt + 1)], P, 2, 2)
    p.dots("bone", 5, *[(-3.6 + u, 10.5 * side + v, z0 + 0.4 + flex * 0.5) for u, v in ((0, 0), (1.6, 1.6), (1.6, -1.6), (-1.6, 1.6), (-1.6, -1.6))], slack=2.4)
    return p


@functools.lru_cache(None)
def pod(view, yaw, z0, s, out, lit):
    """A box of missiles; `out`: how far the warheads stand out, None: spent."""
    p = part_(view, yaw)
    z = z0

    def skin(f, ss, zz, tone):
        if abs(f + 3.4) < 1.1:
            return (G, tone)
        if f > 9.6:
            return (D, 0) if abs(abs(ss - s) - 1.9) < 1.25 and abs(abs(zz - z) - 1.9) < 1.25 else (P, 3)
        if f < -9.8 and abs(ss - s) < 2.4 and abs(zz - z) < 2.4:
            return ("fire", 4 if out is None or lit else 2) if abs(ss - s) + abs(zz - z) < 2.6 else (D, 1)
        return (P if zz > z else D, tone)
    p.block(-10.4, 9.8, s - 4.2, s + 4.2, z - 4, z + 4, skin, 1.4)
    p.draw().edges()
    if out is not None and p.turn.way_of((1, 0, 0))[1] < 0.6:
        for ds in (1.9, -1.9):
            for dz in (1.9, -1.9):
                for k in range(3 + out):
                    q = p.turn.flat((9.4 + k, s + ds, z + dz))
                    q = (round(q[0]), round(q[1]))
                    near = p.turn.way_of((1, 0, 0))[1] < 0.02 or k > 1
                    if near:
                        tipp = k >= 1 + out
                        p.px[q] = (("fire" if lit else "red"), 5 if lit else 4) if tipp else ("bone", 4)
                        p.px[q[0], q[1] + 1] = (("fire" if lit else "red"), 4 if lit else 3) if tipp else ("bone", 2)
    return p


def flame(f, a, b, w, k, hot=5):
    """Fire from a to b on the picture, in tongues."""
    L = math.dist(a, b)
    if L < 1.5:
        for u in range(-1, 2):
            f.dot("fire", 5, (round(a[0]) + u, round(a[1])))
        return
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    cells = {}
    n = max(2, round(w))
    for j in range(-n, n + 1):
        v = j * 0.5 * w / n * 1.0
        l = L * (1 - abs(v) / (w / 2 + 0.8)) * (0.86 + 0.14 * ((k * 2 + j * 3) % 4) / 3)
        for i in range(int(l * 2) + 1):
            u = i / 2
            q = (round(a[0] + ux * u - uy * v), round(a[1] + uy * u + ux * v))
            t = u / L + abs(v) / w * 0.5
            cells[q] = ("fire", max(cells.get(q, (0, 1))[1], 5 if t < 0.32 else 4 if t < 0.55 else 3 if t < 0.8 else 2))
    f.paint(cells, False)


def burst(f, at, size):
    for r, s in ((size * 1.7, 3), (size * 1.1, 4), (size * 0.6, 5)):
        for i in range(16):
            a = 2 * math.pi * i / 16
            l = r * (1.0 if i % 2 == 0 else 0.55)
            for q in lines(at, (at[0] + math.cos(a) * l, at[1] + math.sin(a) * l * 0.8)):
                f.dot("fire", s, q)


def put(sc, p, far, d=(0, 0)):
    sc.add(far, lambda f: f.paint({(x + d[0], y + d[1]): c for (x, y), c in p.px.items()}))


def fly(view, k, burn=7, out=(1, 1), lit=(False, False), blast=None, back=0, flex=0, dz=0):
    """out, lit, blast: right box, left box."""
    way = Way(FACING[view], SL)
    sc = Scene(way)
    up = way.n > 0
    o = way.at(-back, 0, dz)
    o = (round(o[0]), round(o[1]))
    put(sc, body(view, 0, MID), 0, o)
    for i, side in enumerate((1, -1)):
        s = 16.5 * side
        far = way.far(-4, s)
        wz = MID - 6.4 if side == 1 else MID - 4.4
        if up and side == -1:  # the far wing stands higher, as in the side view, or the hull would hide it
            wz, flex_ = MID + 10, flex + 13
        else:
            flex_ = flex
        put(sc, wing(view, 0, MID, side, flex_), far * 0.5 + (-1 if far < 0 else 1), o)
        q = pod(view, 0, wz + flex, s, out[i], lit[i])
        put(sc, q, far * 0.6 + (-2 if far < 0 else 2) + (0.4 if far < 0 else 0), o)
        if blast and blast[i]:
            a = way.at(12, s, wz + flex)
            sc.add(far - (30 if not up or side == 1 else 0), lambda f, a=a, n=blast[i]: burst(f, (a[0] + o[0], a[1] + o[1]), n * 1.7))
            e, g = way.at(-11, s, wz + flex), way.at(-11 - 4 * blast[i], s, wz + flex)
            sc.add(far - (31 if up else -20), lambda f, e=e, g=g: flame(f, (e[0] + o[0], e[1] + o[1]), (g[0] + o[0], g[1] + o[1]), 4, k))
        put(sc, fins(view, 0, MID, side), way.far(-14, 5 * side) * 0.5 - (12 if up else -8), o)
    a, b = way.at(-20.5, 0, MID), way.at(-21 - burn * 1.7, 0, MID)
    sc.add(-60 if up else 60, lambda f: flame(f, (a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1]), 6.4, k))
    return sc.fig()


# --- on its legs ---
@functools.lru_cache(None)
def cloak(view, yaw, z0, side):
    """The wings folded up behind."""
    p = part_(view, yaw)
    s = 4.6 * side
    p.sheet([(-14, s, z0 - 3), (-5, s * 0.9, z0 + 2), (-9.5, s * 1.7, z0 + 13), (-17.6, s * 2.2, z0 + 20), (-18.6, s * 2.0, z0 + 12)], 2.0, P)
    p.draw().edges()
    p.line([(-17, s * 2.15, z0 + 18.4), (-6, s * 1.05, z0 + 3.4)], G, 4, 2)
    p.line([(-17.4, s * 2.0, z0 + 11), (-10, s * 1.2, z0 + 2)], P, 2, 2)
    return p


@functools.lru_cache(None)
def gun(view, yaw, z0, back, spin, hot):
    p = part_(view, yaw)
    s, z = 5.4, z0

    def skin(f, ss, zz, tone):
        if f > 18.4 - back:
            a = math.atan2(zz - z, ss - s) + spin * 0.7
            return ("fire", 3 + hot) if hot and math.hypot(ss - s, zz - z) < 2.6 else (D, 0 if math.cos(a * 3) > 0 else 2)
        if f > 16.2 - back or 1.8 < f + back < 3.6:
            return (G, tone)
        a = math.atan2(zz - z, ss - s)
        return (P if math.sin(a * 6 + spin * 2.1) > 0 else D, tone if math.sin(a * 6 + spin * 2.1) > 0 else max(0, tone - 1.4))
    p.tube((2 - back, s, z), (19 - back, s, z), [(0, 3.2), (0.14, 3.2), (0.14, 2.8), (0.84, 2.8), (0.84, 3.2), (1, 3.2)], skin, 12)
    p.block(-4 - back, 3 - back, s - 3.4, s + 3.4, z - 3.6, z + 4, P, 1.2)
    p.draw().edges()
    return p, p.turn.flat((20 - back, s, z))


def leg(sc, way, s, foot, lift, dz, near):
    """A bird's leg: thigh forward, shank back, three claws."""
    dark = 1 if way.far(0, s) > 0 else 0
    hip, knee, ank = (-3, s * 0.8, 17 + dz), (foot * 0.5 - 6 + (1 if lift else 0), s, 12 + dz * 0.6 + lift * 0.6), (foot, s, 3 + lift)
    h, k, a = way.at(*hip), way.at(*knee), way.at(*ank)

    def draw(f):
        f.limb([k, a], P, 3, dark)
        f.limb([(k[0] + 1, k[1] + 2), (a[0] - 1, a[1] - 1)], D, 1, 1)
        f.limb([h, k], H, 5, dark)
        x, y = round(k[0]), round(k[1])
        f.dot(G, 4 - dark, (x - 1, y), (x, y), (x, y + 1), (x + 1, y))
        r = H if not dark else D
        b = way.at(foot, s, lift)
        for c in (-135, -45, 45) if way.n < 0 else (-160, 60, 0):  # claws, on the ground
            t = math.radians(c)
            e = way.at(foot + 5.4 * math.cos(t), s - 5.4 * math.sin(t), lift)
            f.limb([(a[0], a[1] + 1), e], r, 2, dark)
            f.dot(G, 4 - dark, (round(e[0]), round(e[1]))); f.dot(G, 3 - dark, (round(e[0]) + 1, round(e[1])))
        f.limb([(a[0] - 1, a[1]), (a[0] + 1, a[1])], r, 3, dark)
    sc.add(way.far(foot, s) - near, draw)


def stand(view, turn=None, feet=((-7.5, 0), (5.5, 0)), d=(0, 0), spin=0, kick=0, hot=0, shot=0, walks=False):
    way = Way(FACING[view], SL)
    yaw = 0.0 if turn is None else turn - way.deg
    sc = Scene(way)
    up = way.n > 0
    o = way.at(d[0], 0, d[1])
    o = (round(o[0]), round(o[1]))
    z0 = 27
    if up:  # the right leg ahead, so that both are seen
        feet = [(feet[1][0] * 0.7, feet[0][1]), (feet[0][0] * 0.7, feet[1][1])] if feet[0][0] < feet[1][0] and spin >= 0 and not walks else [(f + (2 if j == 0 else -2), z) for j, (f, z) in enumerate(feet)]
    for i, s in enumerate((6.4, -6.4)):
        leg(sc, way, s, feet[i][0], feet[i][1], d[1], 0)
    aim = Way(way.deg + yaw, SL)
    pel = Part(Turn(way))
    pel.block(-8, 5, -5.4, 5.4, 15, 21, D, 1.0).draw().edges()
    put(sc, pel, -9, o)
    put(sc, body(view, yaw, z0), -14, o)
    for side in (1, -1):
        put(sc, cloak(view, yaw, z0, side), (-16 if aim.n > 0 else 12) + aim.far(-12, 7 * side) * 0.05, o)
    g, tip = gun(view, yaw, 17, kick, spin, hot)
    near = aim.far(0, 5.4) < 0
    put(sc, g, -13 if aim.n > 0.3 and not near else -15 if aim.n <= 0.3 else -13.5, o)
    if shot:
        sc.add(-40, lambda f: burst(f, (tip[0] + o[0], tip[1] + o[1]), shot * 1.5))
    fig = sc.fig()
    fig.tip = (tip[0] + o[0], tip[1] + o[1])
    return fig


TURNS = {"back": (22, 45, 67, 88), "front": (-22, -45, -67, -88)}


def steps(i, n=8):
    out = []
    for ph in (0.0, 0.5):
        q = (i / n + ph) % 1.0
        out.append((6 * (1 - 4 * q) - 1, 0) if q < 0.5 else (6 * (4 * (q - 0.5) - 1) - 1, 4.6 * math.sin(math.pi * (q - 0.5) * 2)))
    return out


def view(v):
    F = lambda *a, **k: fly(v, *a, **k)
    bob = (-1, 0, 1, 0, -1, 0, 1, 0)
    W = ((-8, 0), (6.5, 0))
    c = {"idle": [F(k, burn=(6, 7, 6, 5)[k]) for k in range(4)],
         "walk": [F(k, 10, flex=(0, -1, 0, 1)[k]) for k in range(4)],
         "wind": [F(0, 5, (2, 1), (True, False), back=1), F(1, 4, (3, 3), (True, True), back=2)],
         "hit": [F(1, 9, (None, 3), (False, True), (3, 0), 1), F(2, 9, (None, None), blast=(1, 3), back=3), F(3, 8, (None, None), blast=(0, 1), back=2)],
         "rest": [F(0, 7, (None, None), back=1), F(1, 7, (0, 0))],
         "set": [F(0, 10, flex=-2), F(1, 11, flex=-4)] + [stand(v, feet=((-8, a), (6.5, a)), d=(0, z)) for a, z in ((6, -2), (3, -3), (0, -4), (0, -2))],
         "s_idle": [stand(v), stand(v, d=(0, -1))],
         "s_walk": [stand(v, feet=steps(i), d=(0, bob[i]), walks=True) for i in range(8)]}
    tips = []
    for i, t in enumerate(TURNS[v]):
        S = lambda **k: stand(v, t, W, **k)
        c["s_wind@%d" % i] = [S(d=(0, -1), spin=1, hot=1), S(d=(-1, -1), spin=2, hot=2)]
        c["s_hit@%d" % i] = [S(d=(-1, -1), spin=j, kick=(2, 1, 2)[j], hot=2, shot=(3, 2, 3)[j]) for j in range(3)]
        c["s_rest@%d" % i] = [S(d=(0, -1), spin=1, hot=1), S()]
        tips.append(c["s_rest@%d" % i][1].tip)
    w = Way(FACING[v], SL)
    return {"clips": c, "turns": list(TURNS[v]), "tip": w.at(12, 16.5, MID - 6), "aims": [w.at(12, 16.5, MID - 6)] * 4, "s_tip": tips[1]}


def side():
    """Hit in the air: a wing gone, it rolls over, burns and strikes."""
    a = was("skyhawk", 0)
    top = part(a, lambda x, y: y < -22)
    low = {q: c for q, c in a.items() if q not in top}
    out = []
    for i, (deg, d, fly_, hot) in enumerate(((-6, (0, -1), (-3, -5, -20), 1.0), (10, (1, 0), (-9, -9, -80), 1.3), (26, (3, 3), (-15, -4, -150), 1.4), (34, (5, 8), (-19, 6, -200), 1.6), (18, (5, 11), (-20, 14, -240), 1.2), (14, (5, 12), (-20, 15, -250), 0.6), (14, (5, 12), (-20, 15, -250), 0.25))):
        f = Fig()
        k = 0 if i < 1 else 1 if i < 3 else 2
        b = tilt(low, (0, -14), deg, d)
        b = rest_on(b, 1) if i > 2 else b
        u = tilt(top, (0, -26), fly_[2], fly_[:2])
        if i > 3:
            u = rest_on(u, 1)
        stamp(f, char(u, min(2, k + 1)))
        stamp(f, char(b, k))
        blaze(f, (-3 + d[0], -16 + d[1] if i < 3 else -9), 9 * hot, 13 * hot, i)
        embers(f, (0, -18), i, 10 if i < 5 else 3, 7.0)
        out.append(f)
    return {"clips": {"death": out}, "cell": 101, "foot": 64}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
