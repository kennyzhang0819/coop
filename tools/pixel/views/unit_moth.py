"""The Brood Moth: a leviathan in plate. From behind: the ringed belly with its bone spines and hooked tip coming at us, the lit
sacs under it, both wings open with their staring eyes; from ahead: two lamps of eyes, sickle jaws, feathered feelers."""
import functools
from animals import *
from fall import *
import beasts_air as old_one
from beasts_air import Moth, moth_wing, EYE
from beasts import curve

CELL, FOOT = 175, 104
SL = 0.36
K = 1.1
SHELL, WING = "moth_shell", "moth_wing"
FLAT = (moth_wing(), moth_wing(True))


def poses():
    d = Moth.draw
    Moth.draw = lambda self, k, **kw: (k, kw)
    try:
        return old_one.loom(Moth())
    finally:
        Moth.draw = d


def draw(view, k, kw):
    way = Way(FACING[view], SL)
    up = way.n > 0
    d, lean = kw.get("d", (0, 0)), kw.get("lean", 0.0)
    pods, swing, heave, gape = kw.get("pods", (1, 1, 1)), kw.get("swing", 0.0), kw.get("heave", 0.0), kw.get("mouth", "shut") != "shut"
    w = lambda ph, a=1.0: a * math.sin(2 * math.pi * (k - ph))
    th, lag = kw.get("wing") or (34 + 44 * math.cos(2 * math.pi * k), 26 * math.sin(2 * math.pi * k))
    b = Body(way, (d[0] * K, (-d[1] + w(0.05, 1.5)) * K), -lean * 2.2, (0, 24))
    sc = b.sc
    P = lambda x, y, s=0.0: ((x - 22) * K, s, (40 - y) * K)
    # wings: painted flat, folded through the beat in space
    for side in (1, -1):
        far = way.far(0, side) > 0
        for hind in (1, 0):
            root = P(24 if hind else 28, 19 if hind else 16, 5.5 * side)
            L = (28.0 if hind else 42.0) * K
            t0 = th * 0.62 - 6 if hind else th
            sweep = -0.42 if hind else 0.06

            def bone(q, L=L, t0=t0, sweep=sweep, side=side, root=root, hind=hind):
                a = math.radians(t0 + (lag * 0.7 if hind else lag) * q * q)
                p = b.at(root[0] + L * q * sweep, root[1] + side * L * q * math.cos(a), root[2] + L * q * math.sin(a))
                u, v = way.at(*p)
                o = way.at(*b.at(*root))
                return u - o[0], v - o[1]
            o = way.at(*b.at(*root))
            e = way.at(*b.at(root[0] - 10, root[1] + side * 0.6, root[2] - 0.6))
            chord = ((e[0] - o[0]) / 10 * K, (e[1] - o[1]) / 10 * K)
            order = way.far(0, side * 12) * 0.6 + (2 if hind else 0) + (-2 if up else 1.5)
            sc.add(order, lambda g, o=o, bone=bone, chord=chord, hind=hind, far=far: FLAT[hind].lay(g, o, bone, chord, int(far)))
    # the belly, ring on ring
    curl = w(0.3, 1.2)
    line_ = [P(24, 22), P(14, 26 + heave), P(4, 26 + curl * 0.5 + heave), P(-5, 21 + curl)]
    rad = [r * K for r in (8.6, 8.2, 6.0, 2.6)]
    beads = []
    for (p, r0), (q, r1) in zip(zip(line_, rad), list(zip(line_, rad))[1:]):
        for i in range(9):
            u = i / 9
            beads.append((*(p[j] + (q[j] - p[j]) * u for j in range(3)), r0 + (r1 - r0) * u))
    belly_far = way.far(-14, 0)

    def belly(g):
        pts = [(*way.at(*b.at(*q[:3])), q[3]) for q in beads]
        order = sorted(range(len(pts)), key=lambda i: -way.far(beads[i][0]))
        cells = {}
        for i in order:  # each ring lies on the one beyond it
            x, y, r = pts[i]
            u = i % 7
            for Y in range(math.floor(y - r), math.ceil(y + r) + 1):
                for X in range(math.floor(x - r), math.ceil(x + r) + 1):
                    nx, ny = (X - x) / r, (Y - y) / r
                    q = nx * nx + ny * ny
                    if q > 1:
                        continue
                    s = 0.42 + 0.16 * nx - 0.5 * ny + 0.22 * math.sqrt(1 - q)
                    if ny > 0.42:
                        c = ("larva", max(1, min(5, round(s * 4 + 1.2) - (u == 0))))
                    elif u == 0:
                        c = (SHELL, 1)
                    elif u == 1 and ny < 0.1:
                        c = ("bone", 4 if ny < -0.35 else 3)
                    else:
                        c = (SHELL, max(1, min(5, round(s * 4 + 1))))
                    cells[X, Y] = c
        g.paint(cells)
        for i in order:
            if i % 5 == 3 and i > 3:
                x, y, r = pts[i]
                e = way.at(*b.at(beads[i][0] - 4.4, 0, beads[i][2] + r + 5.5))
                spike(g, (x, y - r + 1), e, 4.0)
    sc.add(belly_far + (-14 if up else 6), belly)
    for (p0, p1, wd) in ((P(-4, 21 + curl), P(-14, 13 + curl, 0), 4.6), (P(-3, 22 + curl), P(-13, 23 + curl), 3.6)):
        a, e = way.at(*b.at(*p0)), way.at(*b.at(*p1))
        sc.add(belly_far + (-15 if up else 7), lambda g, a=a, e=e, wd=wd: curve(g, [a, ((a[0] + e[0]) / 2 - (2 if not up else 1), (a[1] + e[1]) / 2 + 2), e], wd))
    # what it carries
    for i, (x, y, r) in enumerate(((3, 33, 3.0), (11, 35, 3.8), (20, 34, 4.2))):
        s = w(0.15 + 0.1 * i, 1.0) + swing
        a = P(x, y - 6 + heave)
        c = (a[0] + s * K, 1.5 * (-1) ** i, a[2] - (8 + heave * 0.5) * K)
        r *= K
        A, C = way.at(*b.at(*a)), way.at(*b.at(*c))

        def sac(g, A=A, C=C, r=r, full=pods[i]):
            tube(g, [A, (C[0], C[1] - r)], (1.7, 1.1), "gristle", None)
            X, Y = round(C[0]), round(C[1])
            if not full:
                g.g(X - 2, round(Y - r), [" 23 ", "2 33", "2  2", "   1"], "gristle")
                return
            g.ball(C[0], C[1], r, r * 1.28, EYE, lo=2, hi=4)
            g.dot(EYE, 1, (X - 1, Y - 2), (X, Y - 2), (X + 1, Y - 1), (X + 1, Y), (X + 1, Y + 1), (X, Y + 2))
            g.dot(EYE, 5, (X - round(r) + 1, Y - 1), (X - round(r) + 1, Y), (X - 1, Y))
            g.dot("gristle", 3, (X, Y + round(r * 1.28)))
        sc.add(way.far(c[0], 0) + (-1 if up else 3), sac)
    # legs, hooks out
    for i, (x, y) in enumerate(((24, 26), (29, 26), (33, 24))):
        for side in (1, -1):
            s = w(0.2 * i, 0.8)
            q = [way.at(*b.at(*P(x, y, 4 * side))), way.at(*b.at(*P(x + 4, y + 5, 7 * side))), way.at(*b.at(*P(x + 2 + s, y + 10, 5.5 * side)))]
            dark = 1 if way.far(0, side) > 0 else 0
            sc.add(way.far(8, 5 * side) + 1, lambda g, q=q, dark=dark: (tube(g, q, (1.7, 1.3, 0.9), SHELL, None, dark), spike(g, q[2], (q[2][0] + (2.6 if not up else 1), q[2][1] + 2.6), 1.9)))
    # the ruff, and plates over it
    b.mass([(*P(28, 19), 10.4, 9.6, 9.6), (*P(33, 20), 6.4, 7.6, 7.4)], WING, furry(5), near=8 if up else -4)
    for x, y, r in ((23, 17, 6.4), (30, 15, 6.6)):
        for side in (1, -1):
            p = b.at(*P(x, y, 4.4 * side))
            u, v = way.at(*p)
            sc.add(way.far(*p[:2]) - (11 if up else -3.4), lambda g, u=u, v=v, r=r: mass(g, [(u, v, r * 1.05, r * 0.95)], SHELL, None, hi=5, clip=lambda X, Y: Y < v + 2.4))
    for side in (1, -1):  # over the roots of the wings, scarred, with a rim of bone
        u, v = (round(q) for q in way.at(*b.at(*P(28, 15, 8 * side))))
        far = way.far(0, side) > 0
        rows = ["   44455   ", " 334444555 ", "23344444455", "22333444444", "12bb333bbcd", " 1abccbba  ", "   abb     "]
        if far:
            rows = [r.replace("3", "2").replace("4", "3").replace("5", "4") for r in rows]
        sc.add(way.far(0, side * 12) * 0.6 - (13 if up else 1.2) + (0.6 if far else 0), lambda g, u=u, v=v, rows=rows: g.g(u - 5, v - 3, rows, SHELL, "bone", rim=True))
    # the head
    H = lambda f, s, z: way.at(*b.at(P(37, 17)[0] + f, s, P(37, 17)[2] + z))

    def skull(g):
        g_ = 3.4 if gape else 0.0
        if up:
            q = [H(3, 0, 1), H(7, 0, 0)]
            mass(g, [(*q[0], way.wide(7, 6.4), 7.0), (*q[1], way.wide(5, 5), 5.4)], SHELL, None, hi=5)
            curve(g, [H(4, 0, 7), H(-2, 0, 10), H(-9, 0, 9)], 4.8)
            for side in (1, -1):
                x, y = H(9, 5.8 * side, 1)
                if abs(x - q[0][0]) > 5:
                    g.ball(x, y, 1.8, 2.4, EYE, lo=2, hi=4)
            return
        for side in (1, -1):  # sickle jaws, the far one first
            s = -side
            curve(g, [H(9, 3.4 * s, -3), H(14, (6 + g_) * s, -7), H(13, (1.6 + g_) * s, -13)], 4.8)
        q = [H(3, 0, 1), H(7, 0, -0.6)]
        g.ball(*H(10, 0, -4), 3.2, 2.6, "red", lo=0, hi=3)
        mass(g, [(*q[0], way.wide(7, 7), 7.2), (*q[1], way.wide(5, 5.6), 5.4)], SHELL, None, hi=5)
        curve(g, [H(6, 0, 7), H(0, 0, 11), H(-7, 0, 11)], 4.8)
        x, y = (round(v) for v in H(8.6, 0, 4.6))
        g.g(x - 3, y - 2, [" cdddc ", "bccdcdd", " b b c "], SHELL, "bone", rim=True)
        for side in (1, -1):
            x, y = H(8.4, 4.9 * side, 1.4)
            far = view == "front" and side == -1
            g.ball(x, y, 2.4 if far else 3.2, 3.0, EYE, lo=2, hi=4)
            X, Y = round(x), round(y)
            g.dot(EYE, 5, (X, Y - 1), (X - 1, Y - 1), (X + (not far), Y)); g.dot(EYE, 1, (X - 1, Y + 2), (X, Y + 2))
    sc.add(-60 if not up else 6, skull)
    # feathered feelers swept back over the head
    for side in (1, -1):
        s = 1.6 * math.sin(2 * math.pi * (k - 0.35))
        far = way.far(0, side) > 0
        q0, q1, q2 = H(4, 3 * side, 6), H(3, 6 * side, 13), H(9 + s, 12 * side, 21 + s * 0.4)
        pts = [tuple(q0[j] * (1 - u) ** 2 + 2 * q1[j] * u * (1 - u) + q2[j] * u * u for j in (0, 1)) for u in (i / 17 for i in range(18))]

        def feeler(g, pts=pts, far=far):
            c = {}
            sx = 1 if pts[-1][0] >= pts[0][0] else -1
            for i, (x, y) in enumerate(pts):
                if i > 3 and i % 2 == 0:
                    l = 3.0 * math.sin(math.pi * min(1.0, (i - 1) / 17.0)) + 1
                    for e, st in (((x + sx * l, y + l * 0.1), 3), ((x - sx * l * 0.8, y - l * 0.6), 2)):
                        c.update({q: ("beast_ochre", max(1, st - far)) for q in lines((x, y), e)})
            for x, y in pts:
                c[round(x), round(y)] = ("beast_ochre", 5 - far * 2)
            g.paint(c)
        sc.add((-61 if not up else 5) + (0.5 if far else -0.5) * (1 if not up else 1), feeler)
    return sc.fig()


def view(v):
    return {"clips": {n: [draw(v, k, kw) for k, kw in ps] for n, ps in poses().items()}, "tip": Way(FACING[v], SL).at(0, 0, 3)}


def side():
    """The wings tear, it sinks turning, the sacs burst on the ground."""
    a, c = was("moth", 6), was("moth", 1, "hit")
    b0 = was("moth", 0)
    out = [stamp(Fig(), pale(b0))]
    for i, (px, deg, d) in enumerate(((c, 10, (1, 3)), (c, 24, (3, 6)), (a, 20, (3, 9)))):
        cells = {q: v for q, v in tilt(px, (0, -20), deg, d).items() if not (q[1] < -26 + i * 4 and rnd(q[0] // 3, q[1] // 3, 5) < 0.18 * (i + 1))}
        out.append(stamp(Fig(), rest_on(cells, 1) if i == 2 else cells))
    for i, k in enumerate((0.72, 0.6, 0.58, 0.58)):
        cells = {q: v for q, v in tilt(a, (0, -20), 12, (3, 9)).items() if not (q[1] < -14 and rnd(q[0] // 3, q[1] // 3, 5) < 0.5)}
        cells = {q: (("gristle", max(1, v[1] - 1)) if v[0] == EYE and q[1] > -12 and i > 0 else v) if isinstance(v, tuple) else v for q, v in cells.items()}
        f = stamp(Fig(), rest_on(squash(cells, k), 1))
        if i < 3:
            for j in range(12 - 4 * i):  # what was in them
                x = -20 + round(34 * rnd(j, i, 1))
                f.ball(x, -1 - round((8 - 2 * i) * rnd(j, i, 2)), 1.6, 1.4, EYE, lo=2, hi=5)
        for j in range(8):  # scales of the wings in the air
            if i < 3:
                f.dot(WING, 4 - j % 2, (-40 + round(70 * rnd(j, i, 7)), -20 - round(16 * rnd(j, i, 8)) + i * 4))
        out.append(f)
    return {"clips": {"death": out}, "cell": 151, "foot": 96}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
