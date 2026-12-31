"""The Sun Reed: a strider as tall as the trees with a burning sunflower for a head. From behind: the bark shell with its thorns, the
fern tail, and the back of the flower, green sepals on a stalk; from ahead: the full disc, looking down at us."""
from solid import *
from animals import Body
from fall import *
import plants_new as old_one
from plants_new import step, reed, REED
from plants import vine, petal, thorn, bark, sw, lit, BARK, FERN, AMBER, MOSS

CELL, FOOT = 143, 116
SL = 0.32
K = 1.55
P = lambda x, y, s=0.0: ((x - 22) * K, s, (42 - y) * K)


def sun(sc, way, o, aim, t, flare, glow, near):
    """The head at `o`, facing `aim` = (degrees in the world, degrees up)."""
    a, e = math.radians(aim[0]), math.radians(aim[1])
    nx, nf, nz = math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)  # right, far, up
    # two axes of the disc, seen on the picture (a circle becomes an oval as it turns away)
    e1 = (-math.sin(a), math.cos(a), 0.0)
    e2 = (-nz * math.cos(a), -nz * math.sin(a), math.cos(e))
    see = lambda v: (v[0], -v[2] - v[1] * SL)
    A1, A2, N = see(e1), see(e2), see((nx, nf, nz))
    behind = nf > 0.05
    put = lambda q, l, u=0.0: (o[0] + A1[0] * math.cos(q) * l + A2[0] * math.sin(q) * l + N[0] * u, o[1] + A1[1] * math.cos(q) * l + A2[1] * math.sin(q) * l + N[1] * u)

    def rays(g, n, L, W, ramp, dk, turn, seed):
        for i in sorted(range(n), key=lambda i: math.sin(math.radians(i * 360.0 / n + turn))):
            q = math.radians(i * 360.0 / n + turn + 16 * (flare - 0.55) + sw(t, i * 0.21 + seed * 0.3, 4))
            l = L * 1.0 * (1.0 + 0.04 * math.sin(2 * math.pi * (t * 2 + i * 0.37)))
            x, y = put(q, l, -2.4 + 4.6 * (1 - flare))
            petal(g, o[0], o[1], math.degrees(math.atan2(y - o[1], x - o[0])), max(4.0, math.dist((x, y), o)), W * (0.72 + 0.28 * min(1, math.dist((x, y), o) / L)), ramp, dark=dk, fat=0.8)

    def disc(g, r, u, fn):
        c = (o[0] + N[0] * u, o[1] + N[1] * u)
        det = A1[0] * A2[1] - A1[1] * A2[0]
        if abs(det) < 0.12:
            return c
        cells = {}
        for Y in range(math.floor(c[1] - r) - 1, math.ceil(c[1] + r) + 2):
            for X in range(math.floor(c[0] - r) - 1, math.ceil(c[0] + r) + 2):
                dx, dy = X - c[0], Y - c[1]
                p, q = (dx * A2[1] - dy * A2[0]) / det, (A1[0] * dy - A1[1] * dx) / det
                d = math.hypot(p, q)
                if d <= r:
                    cells[X, Y] = fn(d, p, q, X, Y)
        g.paint(cells)
        return c

    def head(g):
        if behind:  # the green cup on its stalk, the petals beyond it
            rays(g, 9, 17.0, 10.2, "gold", 0.5, 20, 1)
            rays(g, 10, 21.0, 9.6, "fire", 0.9, 4, 0)
            rays(g, 9, 15.4, 9.6, "gold", 0.9, 6, 2)
            rays(g, 7, 12.0, 6.4, FERN, 0.0, 12, 3)
            disc(g, 6.4, -2.0, lambda d, p, q, X, Y: (FERN, max(1, min(5, round(3.4 + 0.24 * q + 0.1 * p - (0.8 if d > 5 else 0))))))
            return
        rays(g, 10, 21.0, 9.8, "fire", 0.9, 4, 0)
        rays(g, 9, 17.0, 10.4, "gold", -0.1, 20, 1)
        disc(g, 8.6, 0.6, lambda d, p, q, X, Y: (BARK, 1 if (X + Y) % 2 else 3 if q > 0 else 2) if d > 5.6 else (AMBER, 1))
        r = (3.3 + 0.6 * glow) * K
        c = disc(g, r, 3.0, lambda d, p, q, X, Y: (AMBER, 5 if d / r < 0.35 + 0.35 * glow else 4 if d / r < 0.72 + 0.2 * glow else 3))
        if glow < 0.5:
            g.dot(AMBER, 5, (round(c[0] - 2), round(c[1] - 2)), (round(c[0] - 1), round(c[1] - 2)))
    sc.add(near, head)
    return (o[0] + N[0] * 6, o[1] + N[1] * 6), N, behind


def draw(view, turn=None, tilt_=-14.0, back=0.0, d=(0, 0), k=None, t=0.0, flare=0.55, glow=0.0, neck=0.0, spit=0):
    way = Way(FACING[view], SL)
    sc = Scene(way)
    up = way.n > 0
    x, y = d
    lag = sw(t, -0.15, 0.8)
    at = lambda px, py, s=0.0: way.at(*P(px + x, py + y, s))
    # four legs of reed: hind left, fore left, hind right, fore right
    for hx, base, out_, ph, s in ((13, 5, -1, 0.5, -11), (25, 33, 1, 0.0, -11), (10, 1.5, -1, 0.0, 11), (28, 38, 1, 0.5, 11)):
        fx, lift = step(k, base, ph, 5.5, 11.0)
        fy = 42 - lift
        dark = 1.6 if way.far(0, s) > 0 else 0
        kx, ky = hx + x + out_ * 5.5 + (fx - base) * 0.35, 9 + y - 2.5 - lift * 0.55
        ax, ay = fx - out_ * 0.8 + (1.5 if lift else 0) * -out_, fy - 9 + lift * 0.15
        g3 = lambda px, py, w: way.at(*P(px, py, s * w))
        h, kn, an, ft = way.at(*P(hx + x, 9 + y, s * 0.7)), g3(kx, ky, 1.35), g3(ax, ay, 1.5), g3(fx, fy, 1.5)
        order = way.far(P(kx, 0)[0], s * 1.3) * 0.9 - (3 if (way.far(P(kx, 0)[0], s * 1.3) < 0) else -3)

        def leg(g, h=h, kn=kn, an=an, ft=ft, dark=dark, lift=lift, fx=fx, fy=fy, s=s):
            reed(g, h, kn, 5.2, dark, 1)
            reed(g, kn, an, 4.4, dark, 5, bow=0)
            reed(g, an, (ft[0], ft[1] - 1.5), 3.4, dark, 1)
            for q in (-150, -30, 90) if way.n < 0 else (-170, 0, 80):
                r = math.radians(q)
                e = way.at(P(fx, 0)[0] + 5.4 * math.cos(r) * (0.6 if lift else 1), s * 1.5 - 5.4 * math.sin(r) * (0.6 if lift else 1), (42 - fy) * K - (1.4 if lift else 0))
                vine(g, [(ft[0], ft[1] - 3.6), ((ft[0] + e[0]) / 2, (ft[1] + e[1]) / 2 - 2.0), e], 2.8, 1.5, REED, dark + 0.3, tip="bone")
            sd = 1 if kn[0] >= h[0] else -1
            petal(g, kn[0], kn[1] + 0.8, 90 + sd * 24, 12, 5.6, FERN, rib=True, dark=dark + 0.1)
            thorn(g, kn[0], kn[1], -90 + sd * 26, 7, 3.4, BARK, dark=dark - 0.6)
            thorn(g, an[0], an[1], 90 + sd * 120, 4.6, 2.4, "bone", dark=dark)
        sc.add(order, leg)
    # roots and seed lanterns under the belly
    for i, (px, L, s) in enumerate(((12, 7, 3), (15, 11, -3), (19, 8, 1), (22, 10, 4), (17, 9, -6))):
        q = [at(px, 11, s), at(px + lag * 0.4, 11 + L * 0.6, s), at(px + lag * (1 + i % 2), 11 + L, s)]

        def root(g, q=q, i=i):
            vine(g, q, 2.5, 1.5, BARK, 0.7)
            if i % 2:
                X, Y = round(q[2][0]), round(q[2][1])
                g.g(X - 2, Y, ["  h  ", " hji ", "hjjih", " ghh ", "  g  "], BARK, FERN, AMBER, rim=True)
        sc.add(way.far(P(px, 0)[0], s) * 0.3 + 1, root)
    # the tail, two ferns
    bx, by = at(10, 5.5)
    ex, ey = at(-3, 7)
    dg = math.degrees(math.atan2(ey - by, ex - bx))
    for i, (o, L, dk) in enumerate(((18, 18, 0.7), (-16, 17, 0.2), (2, 19, 0.0))):
        sc.add((-9 if up else 9) - i * 0.1, lambda g, o=o, L=L, dk=dk, i=i: petal(g, bx, by, dg + o + sw(t, i * 0.2, 4), L, 9, FERN, rib=True, dark=dk, bend=2.5))

    # the shell: a ball of bark, three plates over it
    def body(g):
        c = at(18, 7)
        g.ball(c[0], c[1], way.wide(17, 13), math.hypot(8.4, way.deep(17, 13) * SL), BARK, bark)
        for f, w, z, L, W, ramp_ in ((26, 0, 8, 7.0, 8.0, 0), (18, 0, 10.6, 8.6, 10.0, 1), (10, 0, 7.8, 7.4, 8.8, 2)) if not up else ((26, 0, 8, 7.0, 8.0, 0), (18, 0, 10.6, 8.6, 10.0, 1), (9, 0, 7.4, 7.6, 9.4, 2)):
            q = way.at((f - 22 + x) * K, 0, (35 - y) * K + z - 5)
            rx, ry = way.wide(L, W), math.hypot(5.6, way.deep(L, W) * SL)
            g.ball(q[0], q[1], rx, ry, BARK, lambda X, Y, q=q, rx=rx: -1.2 if abs(X - q[0] - rx * 0.36) < 0.6 else 0.9 if abs(X - q[0] - rx * 0.36 - 1) < 0.6 else 0, lo=2, hi=5)
            X, Y = round(q[0] + rx * 0.36), round(q[1])
            g.dot(AMBER, lit(t, ramp_ * 0.3) - (0 if ramp_ == 1 else 1), (X, Y), (X, Y + 1), (X, Y - 1)); g.dot(AMBER, 3, (X, Y + 2), (X, Y - 2))
        for i in range(9):  # moss on the ridge
            u, v = at(9 + i * 1.7, -0.5 + abs(i - 4) * 0.4, (i % 3 - 1) * 3)
            g.dot(MOSS, 4 - i % 3, (round(u), round(v)), (round(u) + 1, round(v)))
        for px, s, L in ((9, 0, 8), (14, 3, 9.4), (15, -3, 8.6), (20, 0, 8)):
            b0, b1 = at(px, 2.4 if px < 12 else 0.8, s), at(px - 2.6, -4 if px < 12 else -6, s * 1.9)
            thorn(g, b0[0], b0[1], math.degrees(math.atan2(b1[1] - b0[1], b1[0] - b0[0])), max(L * 0.8, math.dist(b0, b1)), 4.0, "bone")
    sc.add(0, body)
    # the neck and the head it carries
    world = way.deg if turn is None else turn
    yaw = math.radians(world - way.deg)
    r = (13.0 + neck - back * 1.2)
    hf, hs = 22 + r * math.cos(yaw) * 0.75 + r * 0.25, -r * math.sin(yaw) * 0.7
    o = at(hf, -8.5 + abs(neck) * 0.2, hs * K)
    n = [at(24, 6), at(29.5 + neck * 0.3, 5.0, hs * 0.5), at(28.5 + neck * 0.5, -2, hs * 0.9), o]
    nearer = -12 if not up else 12
    a = Way(world, SL)
    behind = a.n > 0.05
    neck_ = lambda g: vine(g, n, 6.8, 4.8, FERN, 0.1)
    sc.add(nearer + (0.5 if not behind else -1.2), neck_)
    q = at(29 + neck * 0.4, 1, hs * 0.6)
    sc.add(nearer + 0.2 - (2 if behind else 0), lambda g: petal(g, q[0], q[1], 165 + sw(t, 0.4, 5), 11, 5.6, FERN, rib=True))
    tip, N, beh = sun(sc, way, o, (world, tilt_), t, flare, glow, nearer)
    if spit:
        e = Way(world, SL).at(1, 0, math.tan(math.radians(tilt_)))

        def beam(g):
            for j in range(round(spit * K)):
                w = max(0, round((2.4 - j * 0.22) * K * 0.8))
                X, Y = tip[0] + e[0] * j, tip[1] + e[1] * j
                for u in range(-w, w + 1):
                    for v in range(-w, w + 1):
                        if u * u + v * v <= w * w + 0.5:
                            g.put(round(X + u), round(Y + v), AMBER, 5 if abs(u) + abs(v) < w + 1 else 4)
        sc.add(nearer + (0.3 if beh else -0.5), beam)
    fig = sc.fig()
    fig.tip = tip
    return fig


TURNS = {"back": (22, 45, 67, 88), "front": (-22, -45, -67, -88)}


def view(v):
    D = lambda *a, **k: draw(v, *a, **k)
    c = {"idle": [D(d=(0, (0, 0, 1, 1, 1, 0)[i]), t=i / 6, neck=sw(i / 6, 0, 0.7), tilt_=-14 - sw(i / 6, 0.1, 3)) for i in range(6)],
         "walk": [D(d=(0, (1, 0, -1, 0)[i % 4]), k=i / 8, t=i / 8, neck=1 + sw(i / 8 * 2, 0, 1.0), tilt_=-14 - sw(i / 8 * 2, 0.2, 4)) for i in range(8)]}
    tips = []
    for i, a in enumerate(TURNS[v]):
        c["wind@%d" % i] = [D(a, -8, back=1.5, t=0.1, flare=0.15, glow=0.3, neck=-2), D(a, -10, back=3.0, d=(0, 1), t=0.2, flare=0.0, glow=0.9, neck=-3)]
        c["hit@%d" % i] = [D(a, -12, back=-1.5, d=(1, 0), t=0.4, flare=1.35, glow=1.0, neck=2, spit=7), D(a, -12, back=0.5, t=0.5, flare=1.2, glow=1.0, neck=1, spit=4), D(a, -12, back=0.5, t=0.65, flare=0.95, glow=0.5)]
        c["rest@%d" % i] = [D(a, -20, t=0.8, flare=0.7, glow=0.2), D(a, -16, t=0.95, flare=0.6)]
        c["hold@%d" % i] = [D(a, -6, t=0.0, flare=0.7, glow=0.3), D(a, -6, d=(0, 1), t=0.5, flare=0.75, glow=0.4)]
        tips.append(c["hit@%d" % i][2].tip)
    return {"clips": c, "turns": list(TURNS[v]), "aims": tips, "tip": tips[1]}


def side():
    """The light goes out, the long legs fold one after another, the head falls last."""
    a = was("sun_reed", 0)
    legs = part(a, lambda x, y: y > -46)
    ray = [q for q, c in a.items() if isinstance(c, tuple) and c[0] in ("gold", "fire") and q[1] < -52]
    mid = sum(x for x, _ in ray) / len(ray), sum(y for _, y in ray) / len(ray)
    body = {q: c for q, c in a.items() if q not in legs and not (math.dist(q, mid) < 23 and (isinstance(c, tuple) and c[0] in ("gold", "fire", AMBER) or math.dist(q, mid) < 17))}
    head = {q: c for q, c in a.items() if q not in legs and q not in body}
    dim = lambda px, k: {q: ((c[0] if c[0] not in ("gold", "fire", AMBER) or k < 2 else "leather" if c[0] != "fire" else BARK), max(min(1, c[1]), c[1] - k)) if isinstance(c, tuple) else c for q, c in px.items()}
    out = []
    for i, (kl, hd, hx, hy) in enumerate(((0.97, 8, 1, 4), (0.8, 24, 4, 16), (0.52, 44, 10, 38), (0.26, 74, 16, 58), (0.16, 96, 20, 66), (0.16, 100, 21, 68), (0.16, 100, 21, 68))):
        f = Fig()
        drop = (1 - kl) * 46
        lean = {(round(x * (1 + (1 - kl) * 0.25)), y): c for (x, y), c in squash(legs, kl).items()}
        stamp(f, dim(lean, min(1, i // 2)))
        stamp(f, dim(rest_on(tilt(body, (-10, -50), -4 * i, (0, drop)), 1) if i > 3 else tilt(body, (-10, -50), -4 * i, (0, drop)), min(1, i // 3)))
        h = tilt(head, (18, -62), hd, (hx, hy))
        stamp(f, dim(rest_on(h, 1) if i > 3 else h, min(2, i // 2)))
        for j in range((0, 3, 6, 9, 8, 4, 0)[i]):
            petal(f, -20 + round(64 * rnd(j, i, 1)), -6 - round((60 - 11 * i) * rnd(j, i, 2)), 360 * rnd(j, i, 3), 5, 3, ("gold", "fire", FERN)[j % 3])
        if i in (4, 5):
            for j in range(10):
                f.ball(-34 + j * 8 + 3 * rnd(j, 1, 1), -1 - (6 - 4 * (i - 4)) * rnd(j, i, 5), 3.2 - (i - 4), 2.6 - (i - 4), "smoke", lo=1, hi=3, rim=False)
        out.append(f)
    return {"clips": {"death": out}, "cell": 177, "foot": 126}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
