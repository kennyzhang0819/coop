"""The Rhino: an old bull roofed in bone. From behind: three courses of scutes over two grey haunches, the spines on the ridge, the
club swinging at us, somebody's spear with its rag; from ahead: the great horn, the brow plate, the ruff round his face."""
import functools
from animals import *
from fall import *
import beast_rhino as old_one
from beast_rhino import HIDE, SCUTE, OCHRE, RUFF, SHAG, Pose
from beast_rhino_relief import scute, horn, fold, trace, spline

CELL, FOOT = 125, 80
SL = 0.34


def poses():
    d = old_one.draw
    old_one.draw = lambda p: p
    try:
        return dict(idle=old_one.idle(), walk=old_one.walk(), run=old_one.run(), **old_one.gore())
    finally:
        old_one.draw = d


# how wide and how high over its axis the roof is, along the back
AXIS = [(-21, 6.5, 6.5, 19), (-14, 11.5, 10.5, 19.5), (-4, 13.4, 13.6, 20), (6, 13.4, 14.4, 20.5), (14, 11.4, 12.6, 21), (20, 9.0, 9.4, 21)]


def section(f):
    for a, b in zip(AXIS, AXIS[1:]):
        if f <= b[0]:
            break
    k = max(0.0, min(1.0, (f - a[0]) / (b[0] - a[0])))
    return [a[i] + (b[i] - a[i]) * k for i in (1, 2, 3)]


def surface(f, deg, up=0.0):
    w, h, z = section(f)
    a = math.radians(deg)
    return f, (w + up) * math.sin(a), z + (h + up) * math.cos(a)


def piece_(b, sc, pts, ramp, ridge, hi=4, lo=2, near=0.0, edge=5):
    q = [b.way.at(*b.at(*p)) for p in pts]
    r = [b.way.at(*b.at(*p)) for p in ridge]
    far = sum(b.far(b.at(*p)) for p in pts) / len(pts)
    sc.add(far - near, lambda g: scute(g, q, ramp, r, hi, lo, edge=edge))


def draw(view, p):
    way = Way(FACING[view], SL)
    up = way.n > 0
    pitch = math.degrees(math.atan2(p.slope, 21))
    b = Body(way, (p.at[0], -p.at[1] + p.bow * 0.4), pitch, (-12, 18))
    sc = b.sc
    toward = lambda nf, ns, nz: -nf * way.n + ns * way.c + nz * SL
    # legs: near hind, near fore, far hind, far fore
    for i, (f0, s0) in enumerate(((-12, 8.4), (10, 8.0), (-12, -8.4), (10, -8.0))):
        fx, lift, turn_ = p.feet[i]
        hind = i % 2 == 0
        f = f0 + fx
        s = s0
        dark = 1 if way.far(0, s) > 0 else 0
        hip = b.at(-11 if hind else 9, s * 0.9, 18 if hind else 19)
        near = 9 if hind == up else 0
        foot_ = (f, s, lift)
        k = ik((hip[0], -hip[2]), (f, -(lift + 4)), 8.6, 8.0, -1 if hind else 1)
        knee = (k[0], s, -k[1])
        b.tube([hip, knee, (f, s, lift + 3)], (7.0, 5.0, 4.6) if hind else (6.0, 4.9, 4.6), HIDE, hide(3 + i), dark, near=near, moves=False)
        x, y = way.at(*foot_)

        def nails(g, x=x, y=y, dark=dark, lift=lift):
            X, Y = round(x), round(y)
            g.ball(X, Y - 2.4, 5.4, 3.2, HIDE, hide(7), 1, 4 - dark, True, lambda u, v: v <= Y)
            fold(g, [(X + u, Y - 5) for u in range(-4, 5)])
            if not up:
                for u, w_ in ((-4, 2), (-1, 2), (2, 2)):
                    g.dot("bone", 4 - dark, (X + u, Y - 1), (X + u + 1, Y)); g.dot("bone", 3 - dark, (X + u, Y)); g.dot("bone", 5 - dark, (X + u + 1, Y - 1))
            else:
                g.dot("bone", 4 - dark, (X + 4, Y - 1)); g.dot("bone", 3 - dark, (X + 4, Y), (X + 5, Y))
        sc.add(way.far(f, s) - near - 0.5, nails)
    # trunk
    b.mass([(-11, 0, 18.4, 10, 11.6, 10), (0, 0, 19, 12, 12.6, 12), (10, 0, 20, 10, 12, 12)], HIDE, hide(1), near=4)
    if up:
        b.mass([(-13, 6.4, 15.6, 7, 6.4, 8.4), (-13, -6.4, 15.6, 7, 6.4, 8.4)], HIDE, hide(5), near=16)
    # the shag under the roof's edge
    side_ = 1 if view != "up" else 0
    for i in range(9):
        f = -17 + i * 4
        w, h, z = section(f)
        q = [(f - 2, w + .4, z - 0), (f + 2, w + .4, z - 0), (f + 1.4, w, z - 5), (f - 1.4, w - .6, z - 9 - 2 * (i % 2))]
        piece_(b, sc, q, SHAG, (q[3], q[1]), 3, 2, near=13, edge=None)
    # the roof: from the rump forward, each scute on the one behind it
    n = 0
    for row, f in enumerate((-15, -8, 0, 8, 16)):
        cols = (-72, -36, 0, 36, 72) if row % 2 == 0 else (-90, -54, -18, 18, 54, 90)
        for j, a in enumerate(cols):
            big = 0.84 + 0.42 * rnd(row, j, 11)
            L, W = 10.4 * big, 20 * big
            a = a + 9 * (rnd(row, j, 5) - 0.5)
            ns, nz = math.sin(math.radians(a)), math.cos(math.radians(a))
            n += 1
            if toward(-0.25 if f < -10 else 0.0, ns, nz) < -0.05:
                continue
            f_ = f + 2.4 * (rnd(row, j, 17) - 0.5)
            P = lambda u, v: surface(max(-23, f_ + 3 - L * u), a + v * W * 1.05, 0.8 + 1.6 * u)
            pts = [P(-0.1, 0.36), P(-0.05, -0.42), P(0.5, -0.54), P(1.0, -0.06), P(0.68, 0.42), P(0.3, 0.52)]
            q = [way.at(*b.at(*v)) for v in pts]
            r = [way.at(*b.at(*v)) for v in (P(-0.1, -0.02), P(1, -0.04))]
            ochre = rnd(row, j, 23) < 0.36
            low = abs(a) > 70
            sc.add(-30 + row * -0.5 * (1 if up else 1) + way.far(f, 10 * ns) * (0.02 if up else 0.02), lambda g, q=q, r=r, ochre=ochre, low=low: scute(g, q, OCHRE if ochre else SCUTE, r, 3 if low else 4, 2))
    # spines on the ridge, the spear
    for f, l in ((-14, 5), (-8, 7), (-1, 9), (7, 10), (13, 8)):
        w, h, z = section(f)
        b.spike((f, 0, z + h + 0.5), (f - l * 0.8, 0, z + h + l * 0.72), 5.2, near=36)
    top = section(1)
    a0, a1 = (1, 3, top[2] + top[1] - 1), (2.4, 3.6, 49)
    s0, s1 = way.at(*b.at(*a0)), way.at(*b.at(*a1))

    def spear(g):
        L = trace([s0, s1])
        g.paint({**{(x + 1, y): ("wood", 2) for x, y in L}, **{q: ("wood", 4) for q in L}})
        x, y = L[-1]
        g.dot("wood", 5, (x, y)); g.dot("wood", 4, (x + 1, y - 1))
        # the rag trails behind him: to us when he leaves
        ex, ey = way.at(-1, 0.0, -0.1)
        for j, (o, l, ramp, st) in enumerate(((5, 9, "red", 2), (3, 13, "red", 3))):
            pts = []
            for k in range(l + 1):
                u = k / l
                wv = 1.4 * u * math.sin(2 * math.pi * p.flap - k * 0.5 + j)
                pts.append((x + ex * k * 0.95 + (wv * 0.5 if up else 0), y + o + ey * k * (1.6 if up else 1) + wv + (k * 0.5 if up else 0.2 * k)))
            cells = {}
            for k, (u, v) in enumerate(pts):
                t = (1.7 if up else 2.0) * (1 - 0.7 * k / l) * (0.7 if k % 4 == 3 else 1)
                for m in range(-round(t), round(t) + 1):
                    for e in (0, 1):
                        cells[round(u) + (m if up else e), round(v) + (e if up else m)] = ("red", max(1, min(4, st + (1 if m < 0 else 0) - (1 if (k + j) % 5 == 4 else 0))))
            g.paint(cells)
    sc.add(-39, spear)
    # tail and club
    sw1, sw2 = (math.radians(v) for v in p.tail)
    chain_ = [(-19, 0, 19), (-22, 5 * math.sin(sw1) * 0.5, 17 + 2 * math.sin(abs(sw1))), (-25, 6 * math.sin(sw1), 14.6 + 6 * math.sin(abs(sw1))), (-27.6, 9 * math.sin(sw2), 11 + 9 * math.sin(abs(sw2)))]
    tn = 24 if up else 0
    b.tube(chain_, (3.4, 2.6, 2.2, 2.0), HIDE, None, near=tn)
    for i, c in enumerate(chain_[1:3]):
        x, y = way.at(*b.at(*c))
        sc.add(b.far(b.at(*c)) - tn - 1, lambda g, x=x, y=y: scute(g, [(x - 2.6, y - 2.4), (x + 2.6, y - 2.4), (x + 2.2, y + 1.6), (x, y + 2.8), (x - 2.4, y + 1.4)], OCHRE, ((x, y - 3), (x, y + 3)), 4, 2))
    x, y = way.at(*b.at(*chain_[3]))

    def club(g):
        for u, v in ((-6, -3), (6, -2), (-4, 6), (5, 5), (0, -6)):
            spike(g, (x + u * 0.4, y + v * 0.4), (x + u, y + v), 3.0, BONE)
        scute(g, [(x - 4, y - 2), (x - 1, y - 4.4), (x + 3, y - 3.4), (x + 4.4, y + 0.6), (x + 1.6, y + 4), (x - 2.6, y + 3.4)], SCUTE, ((x - 3, y + 3), (x + 2, y - 4)), 4, 2)
    sc.add(b.far(b.at(*chain_[3])) - tn - 3, club)
    # the ruff round the neck
    rx, ry = p.ruff
    ring = (-150, -118, -88, -60, -34, -10, 14, 38, 64, 92, 122, 152)
    for i, a in enumerate(ring):
        ns, nz = math.sin(math.radians(a)), math.cos(math.radians(a))
        L = 9.4 if abs(a) > 60 else 7.4
        root, w = (17.0, 8.2 * ns, 20.4 + 8.4 * nz), 3.4
        out = (17.0 - 3.6 + rx * 0.3, (8.2 + L) * ns, 20.4 + (8.4 + L * 0.8) * nz - 2.6 + ry * 0.3)
        tx, tz = math.cos(math.radians(a)) * w, -math.sin(math.radians(a)) * w
        q = [(root[0], root[1] - tx, root[2] - tz), (root[0], root[1] + tx, root[2] + tz), ((root[0] + out[0]) / 2, (root[1] + out[1]) / 2 + tx * 0.8, (root[2] + out[2]) / 2 + tz * 0.8), out, ((root[0] + out[0]) / 2, (root[1] + out[1]) / 2 - tx * 0.8, (root[2] + out[2]) / 2 - tz * 0.8)]
        Q = [way.at(*b.at(*v)) for v in q]
        order = (way.far(0, ns * 5) * 0.1)

        def one(g, Q=Q):
            scute(g, Q, RUFF, (Q[0], Q[3]), 3, 2, edge=4)
            u, v = Q[3]
            g.dot("rhino_rust", 4, (round(u), round(v))); g.dot("rhino_rust", 3, (round(u * 0.75 + (Q[0][0] + Q[1][0]) / 8), round(v * 0.75 + (Q[0][1] + Q[1][1]) / 8)))
        sc.add((8 if up else -40) + order, one)
    # the head, tilted about the neck
    hd = Body(way, (p.at[0] + p.head[0], -p.at[1] - p.head[1] + p.slope * 0.9), pitch - p.head[2] * 0.9, (17, 21.6))
    hd.sc = sc
    far0 = 0 if up else -44
    H = lambda f, s, z: way.at(*hd.at(f, s, z))

    def skull(g):
        oval = lambda f, s, z, rf, rs, rz: (*H(f, s, z), way.wide(rf, rs), math.hypot(rz, way.deep(rf, rs) * SL))
        mass(g, [oval(22, 0, 19, 8, 7.4, 8), oval(28, 0, 17, 7, 6.2, 6.6), oval(34, 0, 14.6, 6, 5, 5.2), oval(39, 0, 13.4, 4.4, 4.2, 4.2)], HIDE, hide(9), 1, 4)
        if not up:
            m = [H(30, 5.6, 11.8), H(38, 4.6, 10.6), H(43, 0, 10.8), H(38, -4.6, 10.6)]
            fold(g, trace(m), -2)
            for s in (2.0, -2.0):
                x, y = (round(v) for v in H(42.6, s, 14.4))
                g.ink(INK, (x, y), (x, y + 1))
        for s in (7.4, -7.4):  # ears
            q = [H(18, s * 0.8, 25), H(19, s * 1.1, 26), H(16, s * 1.5, 32), H(15, s * 1.1, 27)]
            scute(g, q, HIDE, (q[0], q[2]), 3, 2, edge=4)
        # the brow plate
        q = [H(20, -6, 25.6), H(20, 6, 25.6), H(27, 6.4, 22), H(33, 3.6, 19.4), H(33, -3.6, 19.4), H(27, -6.4, 22)]
        scute(g, q, SCUTE, (H(20, 0.5, 26), H(33, 0.5, 19)), 4, 3)
        if not up:
            for s in (6.6, -6.6):
                x, y = (round(v) for v in H(28.4, s, 19.4))
                if s < 0 and view == "front":
                    x -= 1
                g.ink(INK, *[(x + i, y - 1) for i in range(-1, 3)], (x + 2, y), (x - 1, y), (x, y + 1), (x + 1, y + 1))
                g.dot("beast_amber", 4, (x, y)); g.dot("beast_amber", 3, (x + 1, y))
        horn(g, [H(26, 0, 25), H(29.4, 0, 28.4), H(30, 0, 33.6)], (5.5, 3.5, 1), "bone")
        horn(g, [H(33, 0, 19), H(39.4, 0, 23), H(43, 0, 31.6), H(42.4, 0, 41)], (11, 9, 5.8, 1.2), "bone", rings=7)
    sc.add(far0 + (9 if up else 0), skull)
    return sc.fig()


def view(v):
    return {"clips": {n: [draw(v, p) for p in ps] for n, ps in poses().items()}, "tip": Way(FACING[v], SL).at(42, 0, 34)}


def side():
    """The fore legs go, the horn ploughs in, and the roof settles over him."""
    D = old_one.draw
    n = old_one.N
    figs = [D(Pose((-2, 1), 2, 0, ((0, 0, 0), (-3, 4, 14), (0, 0, 0), (1, 5, 0)), (-1, -2, -14), (20, 30), (2, -3), 0.1)),
            D(Pose((1, 5), -6, 0, ((-2, 0, 0), (-4, 0, 0), (0, 0, 0), (-2, 0, 0)), (1, 2, 12), (30, 40), (-2, -3), 0.3)),
            D(Pose((4, 10), -8, 0, ((-5, 0, 0), (-8, 0, 0), (-3, 0, 0), (-6, 0, 0)), (2, 2, 20), (30, 50), (-3, 3), 0.5)),
            D(Pose((6, 14), -4, 0, ((-7, 0, 0), (-10, 0, 0), (-5, 0, 0), (-8, 0, 0)), (2, -2, 20), (10, 20), (-1, 3), 0.7)),
            D(Pose((6, 15), -2, 0, ((-8, 0, 0), (-10, 0, 0), (-6, 0, 0), (-8, 0, 0)), (2, -3, 20), (-10, -14), (0, 1), 0.8)),
            D(Pose((6, 15), -2, 0, ((-8, 0, 0), (-10, 0, 0), (-6, 0, 0), (-8, 0, 0)), (2, -3, 20), (-20, -24), (0, 0), 0.9))]
    out = []
    for i, g in enumerate(figs):
        f = stamp(Fig(), {(x - n // 2, y - n + 1): c for (x, y), c in g.px.items() if y <= n})
        if i in (3, 4):
            for j in range(13):
                f.ball(-24 + j * 6 + 3 * rnd(j, i, 1), -(9 - 2 * i) * rnd(j, i, 2) * 0.7, 3.6 - (i - 3), 3 - (i - 3), "smoke", lo=1, hi=3, rim=False)
        out.append(f)
    return {"clips": {"death": out}, "cell": 121, "foot": 80}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
