"""The Hulk. From behind: the hunch, a hill of three men's hides sewn together, flayed along the spine with the bones standing out,
flaps that hang, ribs in the flank, chains; from ahead: the belly over its belt, the nailed plate, the broad face under its bald
bone. The bell swings from his right fist. His poses are those of the side view (../rich/zombie_hulk.py), set in space."""
import zombie_hulk as old_one
from zombie_brush import *
from zombie_hulk import turned as steps, upper, forearm, fist, claw, far_fore, far_upper, leg_top, leg_low, shroud, flap, neck, bell, UPPER, FORE, SKULL
import beasts
from space import *
from fall import was, tilt, stamp, shift

CELL, FOOT = 261, 176
SL = 0.34
GROUND, MIDDLE = old_one.GROUND, old_one.MIDDLE
WIDE = 27.0


def poses():
    d = old_one.draw
    old_one.draw = lambda **k: dict(old_one.STAND, **k)
    try:
        return old_one.frames()
    finally:
        old_one.draw = d


@part
def trunk_back(c, deg):
    x = Place((0, 0), deg)
    c.flesh(x, [
        ([(-24, 8), (-32, -10), (-31, -32), (-20, -50), (0, -57), (20, -50), (31, -32), (32, -10), (25, 8), (0, 15)], HIDE, 22, 0),
        ([(-30, -14), (-31, -34), (-19, -50), (-1, -56), (17, -49), (24, -34), (10, -24), (-10, -20)], HIDE, 14, 8),   # the hunch
        ([(-26, 4), (-20, -10), (-6, -12), (0, 0), (-4, 13), (-18, 13)], HIDE, 9, 5),
        ([(2, 2), (8, -11), (22, -11), (28, 2), (20, 13), (6, 14)], PALE, 9, 5),
    ], seed=3)
    # a stranger's skin over one shoulder
    c.patch(x, [(4, -50), (16, -47), (25, -36), (22, -24), (10, -26), (3, -36)], BRUISE, 0, 1, 2)
    c.stitch(x, [(3, -51), (2, -37), (10, -25), (23, -23)])
    # flayed along the spine, the bones standing out of it
    c.meat(x, [(-8, -56), (3, -55), (2, -40), (-3, -24), (-4, -6), (-8, 8), (-15, 6), (-14, -10), (-13, -28), (-12, -44)], 84, 7)
    for i, (u, v, l) in enumerate(((-3, -53, 8), (-4.4, -44, 10), (-6, -35, 11), (-7.4, -26, 10.4), (-8.6, -17, 9.4), (-9.4, -8, 8), (-10, 0, 6))):
        c.spine(x, [(u + 2, v + 1), (u - l * .5, v - l * .12), (u - l * .95, v - l * .7)], 5.6, 1.8, BONE, 2, 5)
    c.meat(x, [(-30, -22), (-24, -26), (-19, -20), (-21, -10), (-28, -8)], -60, 5)
    c.ribs(x, [(12, -20), (26, -22), (30, -10), (24, 0), (12, -4)], [[(12, -17), (21, -19), (30, -16)], [(12, -12), (21, -13.6), (30.6, -11)], [(12, -7), (20, -8), (28, -5.4)]], 2.8, 5)
    c.stitch(x, [(-31, -30), (-24, -33), (-17, -31)]); c.stitch(x, [(-27, -4), (-20, -6), (-14, -2)]); c.stitch(x, [(4, 4), (12, 1), (22, 3)])
    c.veins(x, [(-24, -42), (-20, -36), (-22, -30)], [(-20, -36), (-15, -34)])
    c.sores(x, (-22, -44), (8, -30), (16, 6), (-18, 8), (26, -28))
    c.board(x, (6, -40), (21, -36), 5, 2, True, split=1)
    c.plate(x, [(-27, -36), (-18, -41), (-14, -32), (-20, -26), (-27, -28)], 2, ((-22, -40), (-20, -27)), .5, 6, ((-24, -35), (-18, -31)))
    c.shelf(x, (-28, 0), 10, -14); c.shelf(x, (-25, 6), 8, -8, step=2)


@part
def trunk_front(c, deg):
    x = Place((0, 0), deg)
    c.flesh(x, [
        ([(-24, 8), (-32, -10), (-30, -32), (-19, -48), (2, -53), (20, -47), (30, -30), (31, -10), (24, 9), (0, 15)], HIDE, 22, 0),
        ([(-30, -20), (-28, -38), (-14, -50), (4, -53), (14, -46), (4, -36), (-14, -28)], HIDE, 12, 5),   # what one sees of the hunch
        ([(-20, -26), (-6, -32), (3, -26), (2, -14), (-10, -10), (-21, -14)], HIDE, 9, 9),               # two breasts
        ([(4, -26), (16, -30), (26, -22), (24, -12), (12, -10), (4, -14)], HIDE, 9, 8),
        ([(-22, -6), (-8, -13), (10, -13), (24, -6), (27, 5), (16, 16), (-6, 17), (-22, 8)], PALE, 14, 7),  # the belly hangs over the belt
    ], seed=3)
    c.meat(x, [(-18, -24), (-8, -28), (-2, -22), (-6, -14), (-16, -14)], 30, 6)
    c.meat(x, [(10, 2), (20, 0), (22, 8), (12, 12)], 20, 8)
    c.stitch(x, [(4, -13), (2, -5), (5, 4), (3, 14)]); c.stitch(x, [(-19, 2), (-10, -1), (0, 0)]); c.stitch(x, [(5, -28), (14, -31), (24, -26)])
    c.veins(x, [(-14, 3), (-9, 7), (-10, 13), (-5, 16)], [(-9, 7), (-3, 5)])
    c.ribs(x, [(18, -14), (28, -16), (30, -6), (22, -3)], [[(18, -12), (30, -12.4)], [(19, -7.6), (29.6, -7.6)]], 2.6, 5)
    c.sores(x, (14, -20), (-16, 10), (6, 9), (-24, -20))
    c.plate(x, [(-13, 2), (0, 0), (3, 9), (-2, 15), (-11, 15), (-15, 9)], 3, ((-6, 0), (-6, 16)), .35, 7, ((-10, 4), (0, 3), (-9, 12)))
    c.crack(x, (-12, 14), (-2, 16), (10, 14))


@part
def skull_back(c, deg):
    """The nape: scalp gone to the bone, sewn up below, one ear, the cheek and the strap at the edge."""
    x = scaled(Place((0, 0), deg), SKULL)
    c.flesh(x, [
        ([(-8, -1), (-10, -8), (-7, -14), (0, -16.4), (7, -14.6), (10.4, -8), (10, -2), (7, 2.4), (-4, 3.4)], FRESH, 11, 0),
        ([(8, -6), (11.4, -5), (12.4, -1), (9.4, 3), (6, 1)], FRESH, 3, 1.4),
        ([(-7, -2), (0, -4.4), (6, -2), (5.6, 3.4), (-5, 3.6)], HIDE, 4, 2.2),
    ], seed=9, size=2.4, base=2.7)
    c.patch(x, [(-6, -11), (-1, -15.6), (5, -14.6), (4, -10), (-2, -8.6)], BONE, -1, .6, 3)
    c.crack(x, (0, -15), (1, -12), (-1, -10))
    c.stitch(x, [(-8, -6), (-2, -7), (4, -8.6), (8, -12)], gap=3.2, long=1.4)
    c.stroke(x, [(-5, -1), (0, -2.6), (5, -1)], HIDE, 0)
    c.flesh(x, [([(4.6, -7.4), (8, -8.4), (8.4, -4), (5.4, -3)], FRESH, 3, 2.4)], seed=5, size=2, base=2.4)
    c.dots(HIDE, 0, x((6.4, -6)), x((6.4, -5)), x((6.8, -5.4)))
    c.plate(x, [(7.6, -2.4), (9.8, -2.6), (9.6, 3), (7.4, 3)], 2, None, .5, 2, ((8.6, -.6),))


@part
def face_front(c, deg):
    p = Place((0, 0), deg)
    x = scaled(p, SKULL)
    c.flesh(x, [([(-8, -3), (6, -4), (9, 4), (0, 8), (-9, 5)], HIDE, 7, 0)], seed=8, base=1.9)
    c.flesh(x, [
        ([(-8.4, -2), (-10.4, -8), (-7, -14.4), (0, -16.6), (7, -15), (10.8, -9), (10.6, -2), (6, 3), (-4, 3)], FRESH, 11, 0),
        ([(-6.6, -12), (2, -12.8), (9.8, -11.6), (10.2, -9.4), (2, -9.8), (-6.4, -9.4)], FRESH, 2.6, 2.4),
        ([(2.8, -7), (6.4, -6.6), (7.4, -3), (4.6, -1.4), (2, -3)], FRESH, 3, 2.8),
    ], seed=9, size=2.4, base=2.9)
    c.flesh(x, [([(-7.4, -1), (0, 1), (9.4, 0), (10.4, 3), (6, 7.4), (-1, 7.8), (-7.6, 4)], FRESH, 5, 0)], seed=10, size=2.4, base=2.5)
    c.stroke(x, [(-4.4, 1), (1, 2.4), (6, 2.2), (9.8, .8)], FRESH, 0)
    c.dots(FRESH, 1, x((3, -1.8)), x((4, -1.2)), x((5, -1.2)), x((6, -1.8)))
    for u, v, s in ((7, 1.4, 4), (7.7, 1.4, 5), (7, .6, 4), (7.7, .6, 5), (-1.6, 1.4, 4), (-1.6, .8, 5)):
        c.dots(BONE, s, x((u, v)))
    c.patch(x, [(-5, -12), (-1, -16), (4.6, -15.4), (4, -12.6), (0, -11.4)], BONE, -1, .6, 3)
    c.crack(x, (0, -15.6), (1, -13.4), (-.6, -12))
    c.stitch(x, [(-8.6, -8), (-5, -11), (-4, -15)], gap=3.2, long=1.4)
    c.plate(x, [(-8.6, -.6), (-5.6, 0), (-5, 5.6), (-8, 5)], 2, None, .5, 2, ((-7, 1.4),))
    u, v = (round(q) for q in x((-3, -8.4)))
    core.set_eye(c.px, u, v, "zombie_5")
    u, v = (round(q) for q in x((6.4, -8)))
    for j in range(5):
        for i in range(3):
            if (i, j) not in ((0, 4), (2, 0)):
                c.px[u + i, v + j] = ("red", 3 if j < 3 else 2) if i > 0 and 0 < j < 4 else ("white", 4 if j < 4 else 3)
    for i in range(-1, 4):
        c.px[u + i, v - 1] = (FRESH, 0)
    for q in ((-1, 0), (-1, 4), (3, 0), (3, 1), (3, 2), (3, 3), (0, 5), (1, 5), (2, 4)):
        c.px[u + q[0], v + q[1]] = (FRESH, 1)
    c.px.update({q: ("white", 4) for q, w in c.px.items() if w == core.WHITE})
    c.tuft(x, (0, 6.4), 95, 5, 3, MOSS, 2); c.tuft(x, (4, 6), 88, 6, 3, MOSS, 3, .1)


@part
def sole(c, view, i, toe):
    """A foot from behind or from ahead, the ankle at 0."""
    x = Place()
    if view == "back":
        for a in (4, 9):
            c.slab(x, [(a, 3), (a + 4, 2.4), (a + 6, 6.4), (a, 7)], HIDE, 2, dark=2); c.slab(x, [(a + 3, 4.4), (a + 5.6, 4.4), (a + 6.4, 6.6), (a + 3, 6.8)], BONE, 3)
        c.flesh(x, [([(-9, -3), (4, -4), (9, 2), (8, 8.6), (-9, 8.6), (-11, 4)], HIDE, 6, 0)], seed=88 + i, base=2.2)
        return
    c.flesh(x, [([(-9, -2), (5, -4), (12, 2), (13, 10), (-10, 10), (-11, 4)], HIDE, 6, 0)], seed=88 + i, base=2.4)
    for k, a in enumerate((-7, -1, 5)):
        c.slab(x, [(a - .6, 6), (a + 4.4, 5.4), (a + 5.4, 12), (a, 12.6)], HIDE, 3 + (k == 2), dark=2)
        c.slab(x, [(a + 1, 9), (a + 4.4, 8.8), (a + 4.8, 12.6), (a + 1.2, 13)], BONE, 3 + (k == 2), dark=9)


def ang(a, b):
    return steps(math.degrees(math.atan2(a[0] - b[0], b[1] - a[1])))


def draw(view, p):
    way = Way(FACING[view], SL)
    behind = view == "back"
    c, tl = Zed(), math.radians(p["tilt"])
    hz = GROUND - old_one.HIP[1]
    lean = lambda f, z: ((f + 6) * math.cos(tl) + (z - hz) * math.sin(tl) - 6 + p["by"][0], hz + (z - hz) * math.cos(tl) - (f + 6) * math.sin(tl) - p["by"][1])
    at = lambda f, s, z: tuple(way.at(f, s, z))

    def trunk_at(f, s, z):
        return at(*(lambda q: (q[0], s, q[1]))(lean(f, z)))
    F, Z = (lambda x: x - MIDDLE), (lambda y: GROUND - y)
    sw = lambda lag: p["sway"] + .8 * wave(p["t"], lag)
    td = steps(p["tilt"] * (.6 if behind else .4))
    hip = trunk_at(-4, 0, hz + 1)
    n, fr, bl = p["near"], p["far"], p["bell"]
    hand = at(F(n[0]) - 2, WIDE + 3, Z(n[1]))
    other = at(F(fr[0]) - 10, -WIDE + 1, Z(fr[1]))
    sh = trunk_at(-6, WIDE, 62)
    sh2 = trunk_at(4, -WIDE + 3, 60)
    bq = at(F(bl[0]) - 2, WIDE + 1, Z(bl[1]))
    toward = way.far(F(bl[0]) - F(n[0]) + 14, 0)  # the bell lies beyond him if above 0
    fist_at = Place(hand, 0)((3, 13))

    def arm():
        out = Zed()
        s = -1 if behind else 1
        bend = p["bend"][0] * (1 if behind else -1)
        el = beasts.ik(sh, hand, UPPER, FORE, bend)
        out.stamp(forearm(ang(el, hand)), hand)
        out.stamp(fist(steps(n[2] * .5)), hand)
        out.stamp(upper(ang(sh, el), td), sh)
        c.stamp(out)

    def ring():
        dg = bl[2]
        c.stamp(bell(steps(dg * (.7 if abs(dg) < 90 else 1))), bq)
        mid = ((fist_at[0] + bq[0]) / 2, (fist_at[1] + bq[1]) / 2 + p["slack"])
        c.chain([fist_at, mid, bq])

    def thin():
        far = Zed()
        el = beasts.ik(sh2, other, 18, 20, 1 if behind else -1)
        far.stamp(claw(steps(fr[2] * .6), p["spread"]), other)
        far.stamp(far_fore(ang(el, other)), el)
        far.stamp(far_upper(ang(sh2, el)), sh2)
        c.stamp(far.dimmer())
    legs_ = []
    for i, (q, s) in enumerate(((p["feet"][0], 14), (p["feet"][1], -14))):
        f = F(q[0]) + (14.5 if i == 0 else -12) * .9
        a = at(f, s, Z(q[1]))
        legs_.append((way.far(f, s), a, trunk_at(-3, s * .82, hz - 2), i, q[2]))
    nk = trunk_at(17 if not behind else 15, 0, 68 if not behind else 67)
    nk = (round(nk[0]) + round(p["head"][0] * .7), round(nk[1]) + p["head"][1])
    ht = steps(p["head"][2] * .6)
    raised = bl[1] < 20
    if behind:
        thin()
        if toward > 4 and not raised:
            ring()
    elif raised and bl[0] < 60:
        ring()
    for _, a, h, i, toe in sorted(legs_, reverse=True):
        out = Zed()
        kn = beasts.ik(h, a, 12.5, 13, 1 if behind else -1)
        out.stamp(sole(view, i, 0), a)
        out.stamp(leg_low(ang(kn, a), i), a)
        out.stamp(leg_top(ang(h, kn), i), h)
        c.stamp(out if i == 0 else out.dimmer())
    if behind:
        c.stamp(skull_back(ht), nk)
        c.stamp(trunk_back(td), hip)
        x = Place(hip, td)
        hang(c, flap(1), x((-22, -20)), sw(.15), 20); hang(c, flap(0), x((14, -30)), sw(0), 20)
        c.chain([x(q) for q in ((-28, 2), (-14, 10), (2, 13), (18, 11), (29, 3))], RUST, 4)
        c.chain([x(q) for q in ((22, -42), (12, -28), (4, -14), (-2, 2))])
        for i, q in ((1, (-14, 11)), (0, (3, 14)), (2, (17, 11))):
            hang(c, shroud(i), x(q), sw(i * .1))
    else:
        thin()
        c.stamp(trunk_front(td), hip)
        x = Place(hip, td)
        c.chain([x(q) for q in ((-28, 3), (-14, 13), (2, 17), (18, 14), (28, 4))], RUST, 4)
        c.chain([x(q) for q in ((-18, -44), (-8, -32), (6, -20), (20, -4))])
        for i, q in ((1, (-14, 13)), (0, (3, 17)), (2, (17, 14))):
            hang(c, shroud(i), x(q), sw(i * .1))
        top = face_front(ht)
        c.px.update({q: (HIDE, 0) for u, v in top.px for a in (-1, 0, 1) for b in (0, 1) for q in ((u + nk[0] + a, v + nk[1] + b),) if q in c.px})
        c.stamp(top, nk)
    late = not behind and not (raised and bl[0] < 60) or behind and (toward <= 4 or raised)
    if late and not (not behind and raised):
        ring()
    arm()
    if late and not behind and raised:
        ring()
    out = {(round(u), round(v)): s for (u, v), s in c.px.items()}
    f = Fig()
    f.paint(out, False)
    return f


def view(v):
    return {"clips": {n: [draw(v, p) for p in ps] for n, ps in poses().items()}, "tip": Way(FACING[v], SL).at(66, 10, 6)}


def side():
    """He stops, the bell drops, the knees go; then the whole hill comes down."""
    n, w = old_one.N, old_one.N // 2
    D = old_one.draw
    figs = [D(by=(-3, 0), tilt=-6, near=(50, 66, 10), far=(84, 40, -130), bell=(82, 71, 6), slack=2, head=(0, -1, -12), t=.1, sway=-2),
            D(by=(0, 6), tilt=6, near=(54, 78, 0), far=(86, 62, -90), bell=(84, 72, 40), slack=0, head=(1, 3, 12), t=.3, sway=2, feet=((22, 91, 0), (54, 89, 0))),
            D(by=(3, 14), tilt=12, near=(62, 88, -20), far=(88, 80, -60), bell=(92, 86, 84), slack=2, head=(2, 5, 18), t=.5, sway=3, feet=((16, 92, 10), (52, 90, 0))),
            D(by=(7, 24), tilt=24, near=(78, 94, -60), far=(96, 90, -40), bell=(104, 88, 96), slack=2, head=(3, 6, 24), t=.6, sway=3, feet=((8, 93, 40), (46, 91, 10))),
            D(by=(10, 34), tilt=30, near=(88, 97, -80), far=(104, 95, -40), bell=(112, 89, 96), slack=2, head=(4, 5, 30), t=.7, sway=1, feet=((2, 93, 60), (40, 92, 30))),
            D(by=(10, 32), tilt=30, near=(88, 97, -80), far=(104, 95, -40), bell=(113, 89, 90), slack=2, head=(4, 5, 30), t=.8, sway=0, feet=((2, 93, 60), (40, 92, 30))),
            D(by=(10, 34), tilt=30, near=(88, 97, -80), far=(104, 95, -40), bell=(113, 89, 90), slack=2, head=(4, 5, 30), t=.8, sway=0, feet=((2, 93, 60), (40, 92, 30)))]
    out = []
    for i, g in enumerate(figs):
        f = stamp(Fig(), {(x - w, y - n): c for (x, y), c in g.px.items() if y <= n + 1})
        if i in (4, 5):
            for j in range(18):
                f.ball(-52 + j * 7 + 4 * rnd(j, i, 1), -(14 - 7 * (i - 4)) * rnd(j, i, 2), 5.0 - 1.6 * (i - 4), 4.2 - 1.4 * (i - 4), "smoke", lo=1, hi=3, rim=False)
        out.append(f)
    return {"clips": {"death": out}, "cell": 201, "foot": 140}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
