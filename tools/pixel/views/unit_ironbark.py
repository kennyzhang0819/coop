"""The Ironbark: a walking oak whose arm is a hollowed log that fires. From behind: a mantle of great ribbed leaves down the bark
and a rune in the flank; from ahead: the cleft with the sap burning in it and, when it aims at us, the mouth of the log."""
import functools
from solid import *
from fall import *
from animals import Body
import plants
from plants import vine, petal, crown, trunk, bark, sw, lit, BARK, FERN, AMBER, IRON as BAND

CELL, FOOT = 113, 72
SL = 0.36
CLEFT = {
    "front": [
        "......3444......",
        "...22334455.....",
        "..2234hh4445....",
        ".1223#hii#445...",
        ".122#hijji#44...",
        ".12#hijjjj#445..",
        "112#hijWji##44..",
        "112#hijjji#344..",
        ".12##hijh##34...",
        ".112#hiih#334...",
        "..112#hh#334....",
        "...1122#233.....",
        ".....1122.......",
    ],
}


@functools.lru_cache(None)
def log(view, yaw, back, hot):
    way = Way(FACING[view], SL)
    p = Part(Turn(way, yaw, 0, (-2, 0, 0)))
    f0, f1, s, z = -5 - back, 29 - back, 10.0, 17.0

    def skin(f, ss, zz, tone):
        u = f - f0
        r = math.hypot(ss - s, zz - z)
        if u > 33.7:  # into the mouth
            return (AMBER, 5 if r < 3.4 else 4 if r < 4.8 else 2) if r < 5.6 else (BARK, 4)
        if 14 < u < 17 or 22 < u < 25:
            return (BAND, tone * 0.9 + 0.3)
        a = math.atan2(ss - s, zz - z)
        return (BARK, tone * 0.86 + bark(round(a * 7) * 2, round(u)) * 0.75)
    p.tube((f0, s, z), (f1, s, z), [(0, 4.4), (0.12, 5.0), (0.78, 5.0), (0.9, 5.6), (1, 6.8)], skin, 14)
    p.draw()
    return p, p.turn.flat((f1, s, z))


def draw(view, turn=None, back=0.0, d=(0, 0), k=None, t=0.0, hot=0):
    way = Way(FACING[view], SL)
    b = Body(way)
    sc = b.sc
    up = way.n > 0
    df, dz = d
    at = lambda f, s, z: way.at(f + df, s, z + dz)
    lag = sw(t, -0.12, 0.8)
    # legs of root
    for s, ph in ((7.5, 0.0), (-7.5, 0.5)):
        fx, lift = plants.stride(k, 0.0, ph, 5.4, 5.4)
        f = fx + (2.5 if (s > 0) == up else -2.5) * (0 if k is not None else 1)
        dark = 1 if way.far(0, s) > 0 else 0
        hip, knee, end = at(-1, s * 0.8, 15), way.at(f * 0.6 + 2, s * 1.05, 8 + lift * 0.6), way.at(f, s, 3 + lift)

        def leg(g, hip=hip, knee=knee, end=end, dark=dark, lift=lift, f=f, s=s):
            vine(g, [hip, knee, end], 9.6, 7.0, BARK, dark, tex=bark)
            for a in ((-150, -60, 10, 80) if up else (-170, -100, -40, 30)):  # toes, on the ground round the ankle
                r = math.radians(a)
                u = way.at(f + 6.2 * math.cos(r), s - 6.2 * math.sin(r), lift * 0.7)
                m = way.at(f + 3.6 * math.cos(r), s - 3.6 * math.sin(r), 2.6 + lift)
                vine(g, [end, m, u], 4.2, 1.8, BARK, dark + (0.5 if way.far(math.cos(r), -math.sin(r)) > 0.2 else 0), tip="bone")
        sc.add(way.far(f, s) - (2 if up else 0), leg)
    # the arm without a gun
    a0, a1, a2 = at(-1, -10.5, 27), at(4, -15, 22), at(6, -14.5 + lag, 14)
    sc.add(way.far(2, -14) + 0.5, lambda g: vine(g, [a0, a1, a2], 6.4, 4.6, BARK, 1 if way.far(0, -1) > 0 else 0, tex=bark, tip="bone"))
    # trunk
    x, y = (round(v) for v in at(-1.5, 0, 0))

    def body(g):
        q = Fig()
        trunk(q, -35, -11, lambda v: -11.4 - 0.10 * (v + 35) + (1.6 if v < -33 else 0), lambda v: 11.6 + 0.04 * (v + 35) - (1.6 if v < -33 else 0), BARK)
        g.paint({(x + u, y + v): c for (u, v), c in q.px.items()}, True)
        lt = lit(t)
        if up:
            for u, v in ((7, -27), (7, -26), (8, -25), (7, -24), (6, -23), (7, -22), (8, -21), (6, -26), (8, -23)):
                g.dot(AMBER, 4 if lit(t, 0.4) == 5 else 3, (x + u, y + v))
        else:
            r = CLEFT["front"]
            g.g(x - 5, y - 32, r, BARK, FERN, AMBER, rim=False)
    sc.add(-2 if up else -1, body)
    # the boughs and what grows on them
    tops = (((-17, 3, 36), 9.4, 2), ((-3, -12, 39), 9.4, 4), ((9, 2, 40), 9.6, 3), ((-4, 1, 43), 11, 1))
    if not up:  # higher, off the light in the cleft
        tops = (((-19, -3, 37), 9.4, 2), ((-8, 11, 42), 8.6, 4), ((-1, -13, 43), 9, 3), ((-2, -1, 48), 10.4, 1))
    for (f, s, z), r, seed in tops:
        p, q = at(f * 0.4, s * 0.5, 31), at(f, s, z)
        far = way.far(f, s)
        order = far * 0.3 - 6 if up else far * 0.3 - (2 if f > -10 else -14)
        sc.add(order if up else 3, lambda g, p=p, q=q: vine(g, [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 1), q], 4.6, 2.2, BARK, 0.6))
        sc.add(order - 0.01, lambda g, q=q, r=r, seed=seed: crown(g, q[0] + round(lag), q[1], r, FERN, t, 9, seed))
    # the mantle
    if up:
        X, Y = at(-9, 0, 35)
        for i, (o, dg, L, W, dk) in enumerate(((-7, 122, 17, 8, 0.5), (7.5, 62, 15, 8, 0.4), (-3.4, 104, 20, 9, 0.1), (3.6, 78, 19, 9, 0.0), (0, 92, 22, 9.5, -0.4))):
            sc.add(-20 - i * 0.1, lambda g, o=o, dg=dg, L=L, W=W, dk=dk, i=i: petal(g, X + o, Y, dg + sw(t, i * 0.2, 3), L, W, FERN, rib=True, dark=dk))
    else:
        X, Y = at(-5, 10, 35)
        for i, (dg, L) in enumerate(((168, 11), (140, 13), (112, 12))):
            sc.add(-9 - i * 0.1, lambda g, dg=dg, L=L, i=i: petal(g, X + i * 1.6, Y, dg + sw(t, i * 0.2, 4), L, 8, FERN, rib=True, dark=0.2 - i * 0.2))
    # the log
    yaw = 0.0 if turn is None else turn - way.deg
    g_, tip = log(view, yaw, round(back, 1), hot)
    ox, oy = way.at(df, 0, dz)
    o = (round(ox), round(oy))
    aim = Way(way.deg + yaw, SL)
    over = -14 if not up else (-24 if aim.n < 0.9 else -15)
    sc.add(over, lambda g: g.paint({(u + o[0], v + o[1]): c for (u, v), c in g_.px.items()}))
    X1, Y1 = at(-3, 11, 19.5)

    def shoulder(g):
        g.ball(X1, Y1, 6.6, 6.4, BARK, bark)
        petal(g, X1 + 1, Y1 - 5, 160 if X1 < 0 else 20, 9, 6.6, FERN, rib=True)
        petal(g, X1, Y1 - 5, 110 if X1 < 0 else 70, 8, 6, FERN, rib=True, dark=0.2)
    sc.add(over - 0.5, shoulder)
    fig = sc.fig()
    fig.tip = (tip[0] + o[0], tip[1] + o[1])
    return fig


TURNS = {"back": (22, 45, 67, 88), "front": (-22, -45, -67, -88)}


def view(v):
    c = {"idle": [draw(v, d=(0, -1 if i in (1, 2) else 0), t=i / 4) for i in range(4)],
         "walk": [draw(v, d=(0, (0, -1, 0, 1)[i % 4]), k=i / 8, t=i / 8) for i in range(8)]}
    aims = []
    for i, a in enumerate(TURNS[v]):
        hold = draw(v, a)
        aims.append(hold.tip)
        c["wind@%d" % i] = [draw(v, a, back=1.4, d=(0, -1), t=0.25)]
        c["hit@%d" % i] = [draw(v, a, back=5.6, d=(-1.4, -1), t=0.5, hot=1), draw(v, a, back=3.4, d=(-1.4, 0), t=0.6, hot=1), draw(v, a, back=1.2, t=0.75)]
        c["hold@%d" % i] = [hold, draw(v, a, d=(0, -1), t=0.5)]
    return {"clips": c, "turns": list(TURNS[v]), "aims": aims, "tip": aims[1]}


def side():
    """The sap goes out, the roots let go, and he comes down like timber."""
    a = was("ironbark", 0)
    dead = {q: ("leather", {5: 2, 4: 2, 3: 1, 2: 1}.get(c[1], c[1])) if isinstance(c, tuple) and c[0] == AMBER else c for q, c in a.items()}
    dry = {q: (BARK, max(min(1, c[1]), c[1] - 1)) if isinstance(c, tuple) and c[0] == FERN and rnd(q[0] // 3, q[1] // 3, 7) < 0.45 else c for q, c in dead.items()}
    out = []
    for i, (deg, px) in enumerate(((3, a), (-10, dead), (-30, dead), (-62, dead), (-84, dry), (-80, dry), (-80, dry))):
        f = Fig()
        b = tilt(px, (-14, 0) if deg < 0 else (0, 0), deg)
        b = rest_on(b, 1) if deg < -20 else b
        if i >= 4:
            b = rest_on(squash(b, (0.92, 0.84, 0.84)[i - 4]), 1)
        stamp(f, {(x + (0, 0, 2, 6, 10, 10, 10)[i], y): c for (x, y), c in b.items()})
        for j in range((0, 5, 9, 12, 14, 8, 0)[i]):  # leaves in the air, dust where he strikes
            x, y = -34 + round(56 * rnd(j, i, 1)), -8 - round((44 - 5 * i) * rnd(j, i, 2))
            petal(f, x, y, 360 * rnd(j, i, 3), 4, 2.6, FERN)
        if i in (4, 5):
            for j in range(9):
                f.ball(-46 + j * 8 + 3 * rnd(j, 1, 1), -1 - (7 - 5 * (i - 4)) * rnd(j, i, 5), 3.4 - (i - 4), 2.8 - (i - 4), "smoke", lo=1, hi=3, rim=False)
        out.append(f)
    return {"clips": {"death": out}, "cell": 143, "foot": 88}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
