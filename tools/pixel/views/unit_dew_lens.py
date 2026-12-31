"""The Dew Lens: a great drop in a ring of bark. From behind: the spine of the ring with its runes and thorns crosses the drop, and
the fern's curled tail comes at us; from ahead: one looks straight into the drop, between the two prongs."""
from solid import *
from animals import Body
from fall import *
import plants_air as old_one
from plants_air import DROP, orb, bolt
from plants import vine, petal, thorn, bark, sw, lit, BARK, FERN, AMBER, HUSK, MOSS

CELL, FOOT = 101, 70
SL = 0.34
K = 1.35
R = 9.6 * K
MIDDLE = 24 * K + 3  # height of the drop's middle


def draw(view, d=(0, 0), t=0.0, spin=0.0, hot=0.0, lean=0.0, reach=0.0, beam=False):
    way = Way(FACING[view], SL)
    sc = Scene(way)
    up = way.n > 0
    ct, st = math.cos(math.radians(lean * 2)), math.sin(math.radians(lean * 2))

    def at(f, s, z):
        """From the middle of the drop, in the old drawing's pixels."""
        u, w = f * ct + z * st, z * ct - f * st
        return way.at((u + d[0]) * K, s * K, MIDDLE + (w - d[1]) * K)
    far = lambda f, s=0.0: way.far(f * K, s * K)
    c = at(0, 0, 0)

    def drop(g):
        x, y = c
        cells = {}
        for Y in range(int(y - R) - 1, int(y + R) + 2):
            for X in range(int(x - R) - 1, int(x + R) + 2):
                nx, ny = (X - x) / R, (Y - y) / R
                q = math.hypot(nx, ny)
                if q > 1:
                    continue
                pool = math.hypot(nx - 0.12, ny - 0.42)
                s = 1.5 + 2.6 * max(0.0, 1 - pool / 0.85) + (0.9 if q > 0.86 and ny > 0.15 else 0) - (0.7 if ny < -0.45 and q < 0.9 else 0)
                s += 0.55 * math.sin(nx * 5 + ny * 7 + t * 2 * math.pi) * (0.6 if ny > 0 else 0.35) + hot * 1.5 * (0.7 if up else 1)
                cells[X, Y] = (DROP, max(1, min(5, round(s))))
        g.paint(cells)
        p = lambda a, b: (round(x + a), round(y + b))
        g.dot(DROP, 5, p(-7, -7), p(-6, -8), p(-5, -9), p(-8, -6), p(-6, -7), p(-7, -6), p(-8, -5), p(-9, -4), p(-4, -10))
        g.dot(DROP, 4, p(-3, -10), p(-4, -9), p(-10, -3)); g.dot(DROP, 5, p(8, 5), p(7, 6), p(6, 7))
        fire = ((0, -4, 3), (0, -3, 4), (1, -3, 4), (0, -2, 5), (1, -2, 5), (-1, -2, 4), (2, -2, 4), (-1, -1, 5), (0, -1, 5), (1, -1, 5), (2, -1, 4), (-2, 0, 4), (-1, 0, 5), (0, 0, 5), (1, 0, 5), (2, 0, 5), (3, 0, 4), (-1, 1, 4), (0, 1, 5), (1, 1, 5), (2, 1, 4), (0, 2, 4), (1, 2, 4), (0, 3, 3))
        for a, b, s in fire:  # the seed, a spark of amber
            g.dot(AMBER, max(2, min(5, s + int(hot > 0.4) - (1 if up else 0))), p(a, b))
    sc.add(0, drop)
    # the ring, in lengths, those before the drop drawn after it
    n = 30
    for i in range(n):
        a = math.radians(24 + (360 - 48) * i / n)
        e = math.radians(24 + (360 - 48) * (i + 1) / n)
        m = (a + e) / 2
        q0, q1 = at(11.6 * math.cos(a), 0, 12 * math.sin(a)), at(11.6 * math.cos(e), 0, 12 * math.sin(e))
        w = (4.6 - (1.5 if abs(math.degrees(math.atan2(math.sin(m), math.cos(m)))) < 40 else 0)) * K
        fm = far(11.6 * math.cos(m))
        knot = i % 4 == 0

        def length(g, q0=q0, q1=q1, w=w, knot=knot, m=m):
            cells = {}
            for j in range(9):
                x, y = q0[0] + (q1[0] - q0[0]) * j / 8, q0[1] + (q1[1] - q0[1]) * j / 8
                r = w / 2
                for Y in range(math.floor(y - r), math.ceil(y + r) + 1):
                    for X in range(math.floor(x - r), math.ceil(x + r) + 1):
                        dx, dy = (X - x) / r, (Y - y) / r
                        if dx * dx + dy * dy <= 1:
                            s = 2.7 + 0.5 * dx - 1.2 * dy + bark(X, Y) * 0.7 + 0.5 * math.sin(m)
                            if knot and j < 3:
                                s = 1.4
                            if (X, Y) not in cells or abs(dx) + abs(dy) < 0.8:
                                cells[X, Y] = (BARK, max(1, min(5, round(s))))
            g.paint(cells, False)
        sc.add(fm * 1.4 if abs(fm) > 3 else (-0.5 if abs(math.sin(m)) > 0.8 else fm), length)
    # runes burn round it in turn
    for i in range(7):
        a = math.radians(45 + 22.5 + i * 45)
        x, y = at(11.6 * math.cos(a), 0, -12 * math.sin(a))
        x, y = round(x), round(y)
        on = (i + spin) % 7 < 2.2 or hot > 0.5
        f_ = far(11.6 * math.cos(a))
        if f_ < 4:
            sc.add(f_ * 1.4 - 1, lambda g, x=x, y=y, on=on: (g.dot(AMBER, 5 if on else 3, (x, y)), g.dot(AMBER, 4 if on else 2, (x, y + 1), (x + 1, y))))
    # the tail: a crozier that coils and breathes behind him
    tail = [(-7, 0, -8), (-13, 0, -9.5)]
    for i in range(13):
        a = math.radians(80 + i * 43 + 6 * math.sin(2 * math.pi * t))
        r = 7.6 - i * 0.55
        tail.append((-20 + r * math.cos(a), (i * 0.3 if up else 0), -0.5 - r * math.sin(a)))
    pts = [at(*p) for p in tail]
    near = -22 if up else 26
    sc.add(near, lambda g: (vine(g, pts, 4.4 * K, 2.2 * K, FERN, 0.0, lambda X, Y: -0.9 if (X + Y) % 4 == 0 else 0), g.dot(AMBER, lit(t), *[(round(pts[-1][0]) + i, round(pts[-1][1])) for i in (0, 1)])))
    for i, (f, z, a, L) in enumerate(((-12, -9, 110, 6), (-15, -9.5, 140, 5.5), (-9, -9, 85, 5.5))):
        x, y = at(f, 0, z)
        sc.add(near + 0.5, lambda g, x=x, y=y, a=a, L=L, i=i: petal(g, x, y, a + sw(t, i * 0.2, 8), L * K, 4.4, MOSS, rib=True, dark=0.4))
    # rootlets
    for i, (f, L, w, s) in enumerate(((-6, 11, 0.3, 2), (-1, 14, 0.1, -2), (4, 10, 0.5, 1))):
        q = [at(f, s, -11), at(f - 1.5 - lean, s * 1.4, -11 - L * 0.5), at(f - 3 + sw(t, i * 0.3, 1.5) - lean * 2, s * 1.6, -11 - L)]
        sc.add(far(f, s) + 3, lambda g, q=q, w=w: vine(g, q, 2.8, 1.3, BARK, w, tip=AMBER))
    # thorns on the crest, two leaves
    for a, L, s in ((-128, 6, 1.5), (-105, 7, 0), (-150, 5, -1.5)):
        q = math.radians(a)
        x, y = at(13 * math.cos(q), s, -13 * math.sin(q))
        ex, ey = at(13 * math.cos(q) + L * math.cos(q - .3), s * 2.4, -13 * math.sin(q) - L * math.sin(q - .3))
        sc.add(far(13 * math.cos(q), s) - (2 if up else 0), lambda g, x=x, y=y, ex=ex, ey=ey: thorn(g, x, y, math.degrees(math.atan2(ey - y, ex - x)), math.dist((x, y), (ex, ey)), 4.0, HUSK, bend=-1.5))
    for s in (-1, 1):
        x, y = at(-5, 0, -12.5 * s)
        ex, ey = at(-13, -3 * s, -12.5 * s - 3.5 * s)
        dg = math.degrees(math.atan2(ey - y, ex - x))
        sc.add((near + 1) if not up else near + 3, lambda g, x=x, y=y, dg=dg, s=s, L=max(7.5, math.dist((x, y), (ex, ey))): petal(g, x, y, dg + sw(t, 0.2, 5), L * 1.2, 6.2, FERN, rib=(AMBER, 3), bend=-1.5 * s, dark=0 if s < 0 else 0.6))
    # the prongs
    for s in (1, -1):
        q = math.radians(-s * 52)
        rx, rz = 11.5 * math.cos(q), -12 * math.sin(q)
        k = 1.0 - reach * 0.35
        P = [at(rx - 1, 0, rz + s * 1.5), at(rx + 4, 0, rz + s * 2.6 * k), at(rx + 9.5, 0, rz + s * 0.4 * k), at(rx + 13, 0, rz - s * (4.4 + reach * 0.8))]
        order = far(rx + 6) * 1.4 - (3 if not up else 0)
        x, y = at(rx + 4, 0, rz + s * 3.6 * k)
        ex, ey = at(rx + 6, 1, rz + s * 8.6 * k)
        sc.add(order + 0.1, lambda g, x=x, y=y, ex=ex, ey=ey: thorn(g, x, y, math.degrees(math.atan2(ey - y, ex - x)), 5.2, 2.6, HUSK, rim=False))
        sc.add(order, lambda g, P=P, s=s: vine(g, P, 4.4 * K, 1.8, BARK, -0.1 if s > 0 else 0.4, lambda X, Y: -1.0 if (X if abs(way.c) > 0.3 else Y) % 4 == 0 else 0, tip="gold"))
        u, v = at(rx + 4, 0, rz + s * 1.5)
        sc.add(order - 0.1, lambda g, u=u, v=v: g.dot(AMBER, 5 if hot else 4, (round(u), round(v)), (round(u) + 1, round(v))))
    # the light it gathers
    e = at(16, 0, 0)
    tip = at(18, 0, 0)

    def light(g):
        px = {}
        if hot > 0:
            for s in (-1, 1):
                a = at(21, 0, 5 * s)
                bolt(px, a, e, int(t * 40) + s, DROP, 0.8, 5, False)
            b0 = at(9, 0, 0)
            m = max(1, round(math.dist(b0, e)))
            for i in range(m + 1):
                x, y = b0[0] + (e[0] - b0[0]) * i / m, b0[1] + (e[1] - b0[1]) * i / m
                r = 1.4 + 1.9 * (1 - i / m)
                for X in range(math.floor(x - r), math.ceil(x + r) + 1):
                    for Y in range(math.floor(y - r), math.ceil(y + r) + 1):
                        if math.dist((x, y), (X, Y)) <= r:
                            px[X, Y] = (DROP, max(px.get((X, Y), (0, 0))[1], 5 if math.dist((x, y), (X, Y)) < r * 0.7 else 4))
            orb(px, e[0], e[1], (1.6 + 2.0 * hot + 0.4 * math.sin(4 * math.pi * t)) * 1.2, DROP, t * 2, 0.2, rays=7 if hot > 0.6 else 4)
        else:
            x, y = round(e[0]), round(e[1])
            px[x, y] = (DROP, 5 if sw(t) > 0 else 4)
            if sw(t, 0.1) > 0.3:
                px.update({(x + a, y + b): (DROP, 4) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))})
        g.paint(px, False)
    sc.add(far(16) * 1.5 if up else -60, light)
    fig = sc.fig()
    fig.tip = tip
    return fig


def view(v):
    N = 12
    D = lambda *a, **k: draw(v, *a, **k)
    bob = [round(1.3 * math.sin(2 * math.pi * i / N)) for i in range(N)]
    c = {"idle": [D((0, bob[i]), i / N, i * 7 / N) for i in range(N)],
         "walk": [D((1, bob[i * N // 8]), i / 8, i * 7 / 8, lean=2.0) for i in range(8)],
         "wind": [D((-1, 0), 0.1, 0, 0.35, reach=0.8), D((-1, 0), 0.3, 3, 0.55, reach=1.4)],
         "hit": [D((-2, 0), 0.3, 0, 1.0, reach=1.6), D((-1, 0), 0.5, 2, 0.6, reach=1), D((0, 0), 0.7, 4, 0.3, reach=0.5)],
         "loop": [D((-(i % 2), 0), i / 6, i * 7 / 6, 0.9, reach=1.6, beam=True) for i in range(6)]}
    return {"clips": c, "tip": c["idle"][0].tip}


def side():
    """The ring breaks, the drop falls out of it and bursts."""
    a = was("dew_lens", 0)
    a = part(a, lambda x, y: y < -4 or abs(x + 8) < 12)  # without the motes under it
    blue = lambda c: isinstance(c, tuple) and core.rgb(RAMPS[c[0]][c[1]])[2] > core.rgb(RAMPS[c[0]][c[1]])[0] + 24 and c[0] not in (FERN, MOSS)
    wet = [q for q, c in a.items() if blue(c) and q[0] < 14]
    x0, y0 = sum(x for x, _ in wet) / len(wet), sum(y for _, y in wet) / len(wet)
    ball = {q: c for q, c in a.items() if math.dist(q, (x0, y0)) < 13.4 and (blue(c) or math.dist(q, (x0, y0)) < 11)}
    a = {q: c for q, c in a.items() if q in ball or not blue(c)}
    ring = {q: c for q, c in a.items() if q not in ball}
    tail = part(ring, lambda x, y: x < -17)
    hoop = {q: c for q, c in ring.items() if q not in tail}
    out = []
    for i in range(7):
        f = Fig()
        g = lambda px, deg, d, k: stamp(f, rest_on(tilt(px, (x0, y0), deg, d), 1) if k else tilt(px, (x0, y0), deg, d))
        fall = (0, 3, 10, 20, 22, 22, 22)[i]
        g(tail, (0, -14, -40, -70, -86, -86, -86)[i], (-(1 + 2 * min(i, 4)), fall), i > 2)
        h = tilt(hoop, (x0, y0), (4, 10, 24, 40, 30, 28, 28)[i], ((0, 1, 2, 3, 4, 4, 4)[i], fall))
        stamp(f, rest_on(squash(h, (0.8, 0.5, 0.44, 0.44)[i - 3]), 1) if i > 2 else h)
        if i < 3:
            stamp(f, {(x + (0, 0, 2)[i], y + (0, 4, 13)[i]): c for (x, y), c in (pale(ball) if i == 0 else ball).items()})
        else:  # it bursts: a crown of water, then a pool
            w = (13, 18, 19, 17)[i - 3]
            for x in range(-w, w + 1):
                h = 1.6 * math.sqrt(1 - (x / (w + 0.5)) ** 2)
                for y in range(-round(h), round(h) + 1):
                    f.put(x, y, DROP, 4 if y < 0 and (x + i) % 5 < 3 else 3 if y <= 0 else 2)
            if i < 5:
                for j in range(13):
                    q = math.radians(200 + 140 * j / 12)
                    l = (15 if i == 3 else 21) * (0.7 + 0.5 * rnd(j, 2, 2))
                    x, y = l * math.cos(q) * 1.1, l * math.sin(q) + (0 if i == 3 else 9)
                    if y < 0:
                        f.ball(x, y, 1.6, 1.8, DROP, lo=2, hi=5)
        out.append(f)
    return {"clips": {"death": out}, "cell": 113, "foot": 74}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
