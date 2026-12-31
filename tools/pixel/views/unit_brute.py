"""The Brute. From behind: the hunch with his spine standing out of a strip of raw muscle, ribs through the flank, a plate and a
board nailed on, the bald skull half sunk between the shoulders; from ahead: the sewn belly, the breastplate, the broad face
with both eyes. His poses are those of the side view (../rich/zombie_brute.py), read there and set in space."""
import zombie_brute as old_one
from zombie_brush import *
from zombie_brute import turned as steps, upper, shoulder, forearm, fist, claw, UPPER, FORE
import beasts
from space import *
from fall import was, part as piece, tilt, char, pale, stamp, embers, shift, rest_on

CELL, FOOT = 151, 98
SL = 0.36
GROUND, MIDDLE = old_one.GROUND, old_one.MIDDLE
WIDE = 14.5  # from the middle to a shoulder


def poses():
    """clip -> the poses its frames were drawn from."""
    was_draw = old_one.draw
    old_one.draw = lambda eye=None, **k: dict(old_one.STAND, **k)
    try:
        return old_one.frames(None)
    finally:
        old_one.draw = was_draw


@part
def trunk_back(c, deg):
    x = Place((0, 0), deg)
    c.flesh(x, [
        ([(-13, 4), (-17, -7), (-16, -18), (-9, -26), (2, -28), (12, -24), (17, -15), (17, -4), (13, 5), (0, 8)], HIDE, 12, 0),
        ([(-16, -12), (-14, -21), (-6, -27), (1, -26), (-1, -18), (-9, -11)], BRUISE, 6, 4.5),
        ([(5, -23), (13, -21), (17, -12), (14, -5), (6, -9), (3, -16)], HIDE, 7, 4),
        ([(2, -2), (10, -4), (15, 0), (12, 6), (4, 7)], PALE, 6, 3),
    ], seed=3, size=2.6, base=2.2)
    # ribs through the flank
    c.ribs(x, [(6, -8), (14, -10), (16, -3), (8, 0)], [[(6, -7), (15.4, -8.4)], [(7, -3.4), (15.6, -4.6)]], 1.8, 5)
    # the strip that is flayed, from the nape to the small of the back
    c.meat(x, [(-3, -27), (4, -26), (3, -18), (0, -9), (-1, 1), (-7, 2), (-7, -8), (-6, -18)], 84, 6, by=0)
    for u, v, l in ((0, -25, 5.4), (-1.6, -18, 6.4), (-3, -11, 6.0), (-4, -4, 4.8)):
        c.spine(x, [(u + 1, v + 1), (u - l * .5, v - l * .2), (u - l * .9, v - l * .75)], 4.2, 1.6, BONE, 2, 5)
    c.stitch(x, [(-14, -6), (-10, -2), (-9, 4)], gap=3, long=1.3)
    c.stitch(x, [(4, -21), (9, -17), (15, -16)], gap=3, long=1.3)
    c.sores(x, (10, -13), (-12, -10))
    c.plate(x, [(6, -28), (13, -25), (16, -18), (11, -15), (5, -19)], 2, ((9, -27), (11, -16)), .45, 4, ((8, -25), (13, -20)))
    c.board(x, (-16, -15), (-7, -17), 4, 2, True, split=1)
    c.shelf(x, (-15, 0), 7, -16)


@part
def trunk_front(c, deg):
    x = Place((0, 0), deg)
    c.flesh(x, [
        ([(-13, 4), (-17, -7), (-15, -18), (-8, -25), (4, -26), (13, -21), (16, -12), (15, 0), (10, 7), (-2, 8)], HIDE, 12, 0),
        ([(-16, -13), (-13, -20), (-5, -24), (-3, -18), (-8, -11)], BRUISE, 6, 4),
        ([(-8, -6), (2, -10), (12, -6), (13, 2), (7, 8), (-4, 7), (-9, 2)], PALE, 8, 5),
    ], seed=3, size=2.6, base=2.3)
    c.ribs(x, [(-14, -9), (-8, -10), (-7, -3), (-13, -2)], [[(-7.4, -8), (-14.4, -6.6)], [(-7.4, -4.6), (-13.8, -3)]], 1.8, 5)
    c.stitch(x, [(4, -8), (3, -2), (5, 3), (3, 7)], gap=3, long=1.4)
    c.stitch(x, [(-7, 1), (-2, 0), (3, 1)], gap=3, long=1.3)
    c.sores(x, (9, 0), (-2, 5), (8, 4))
    c.plate(x, [(-7, -20), (5, -21), (12, -16), (11, -9), (2, -6), (-7, -9)], 2, ((2, -21), (3, -7)), .45, 4, ((-4, -17), (8, -15)))


@part
def legs(c, view, i):
    """From the hip at 0 to the sole at 15, seen from behind or from ahead."""
    x = Place()
    c.flesh(x, [([(-6, -4), (5, -5), (7, 2), (6, 9), (-5, 10), (-7, 3)], HIDE, 5, 0)], seed=81 + i, size=2.4)
    if view == "back":  # calf, heel, the toes beyond it
        for a in (3, 6):
            c.slab(x, [(a, 11), (a + 2, 10.6), (a + 3.4, 12.6), (a, 13)], BONE, 3)
        c.flesh(x, [([(-6, 7), (4, 6), (6, 10), (5.4, 15), (-5, 15), (-7, 12)], HIDE, 4, 2)], seed=84 + i, size=2.2, base=2.2)
        c.slab(x, [(-6, 7.6), (5.6, 6.6), (5.8, 9), (-6, 10)], SHROUD, 2)
        c.plate(x, [(-4, -1), (3, -2), (4, 4), (-3, 5)], 2, None, .5, i, ())
    else:
        c.flesh(x, [([(-6, 7), (5, 6), (8, 11), (8, 16), (-6, 16), (-7, 12)], HIDE, 4, 2)], seed=84 + i, size=2.2)
        c.plate(x, [(-3, 0), (4, -1), (6, 4), (2, 8), (-3, 6)], 3, ((1, -1), (1, 8)), .4, i, ())
        c.slab(x, [(-6, 8.4), (5.6, 7.6), (6, 9.8), (-6, 10.8)], SHROUD, 2)
        for j, a in enumerate((-4.6, -.6, 3.4)):
            c.slab(x, [(a, 14.6), (a + 2.6, 14.4), (a + 3.2, 17.4), (a + .4, 17.6)], BONE, 3 + (j > 0))


@part
def skull_back(c, deg):
    """No face: the crown, a stitched nape, one ear, and at the edge the cheek and the jaw."""
    x = Place((0, 0), deg)
    c.flesh(x, [
        ([(-8, -1), (-10, -8), (-7, -14), (0, -16), (7, -14), (10, -8), (10, -2), (7, 2), (-4, 3)], FRESH, 8, 0),
        ([(8, -6), (11, -5), (12, -1), (9, 3), (6, 1)], FRESH, 2, 1),
        ([(-7, -2), (0, -4), (6, -2), (5, 3), (-5, 3)], HIDE, 3, 1.6),
    ], seed=9, size=2.4, base=2.7)
    c.stroke(x, [(-5, -1), (0, -2.4), (5, -1)], HIDE, 0)
    c.flesh(x, [([(4, -8), (7, -9), (7.4, -5), (5, -4)], FRESH, 2, 2)], seed=5, size=2, base=2.4)
    c.dots(HIDE, 0, x((5.8, -6.6)), x((5.8, -5.6)))
    c.stitch(x, [(-6, -10), (-1, -11), (3, -14)], gap=2.8, long=1.3)
    c.stroke(x, [(-9, -7), (-3, -7.6), (3, -10), (8, -13)], WOOD, 1); c.stroke(x, [(-9, -8), (-3, -8.6), (3, -11), (7, -14)], WOOD, 2)


@part
def face_front(c, deg):
    """The family's face turned to us: the near eye large, the other narrow at the bridge, the jaw broad with one tooth."""
    x = Place((0, 0), deg)
    c.flesh(x, [([(-7, -4), (4, -5), (7, 3), (-2, 7), (-8, 4)], HIDE, 5, 0)], seed=8, size=2, base=1.8)
    c.flesh(x, [
        ([(-8, -2), (-10, -8), (-7, -14), (0, -16), (7, -14.4), (10.6, -9), (10.4, -2), (6, 3), (-4, 3)], FRESH, 8, 0),
        ([(-6, -11.6), (2, -12.4), (9.6, -11.4), (10, -9), (2, -9.6), (-6, -9)], FRESH, 2, 1.7),
        ([(3, -7), (6.4, -6.6), (7.4, -3), (4.6, -1.6), (2.4, -3)], FRESH, 2, 2),
    ], seed=9, size=2.4, base=2.9)
    c.flesh(x, [([(-7, -1), (0, 1), (9, 0), (10, 3), (6, 7), (-1, 7.4), (-7, 4)], FRESH, 3.8, 0)], seed=10, size=2.4, base=2.5)
    c.dots(FRESH, 1, x((3, -2)), x((4, -1.4)), x((5, -1.4)), x((6, -2)))  # the stub of a nose
    c.dots(FRESH, 4, x((4, -4)), x((5, -4)), x((4, -3)))
    c.stroke(x, [(-4, 1), (1, 2.2), (6, 2), (9.4, .8)], FRESH, 0)
    for i, j, s in ((7, 1, 4), (8, 1, 5), (7, 0, 4), (8, 0, 5)):
        c.dots(BONE, s, x((i, j)))
    c.stroke(x, [(-2, -16), (-4, -11), (-8, -6)], WOOD, 1); c.stroke(x, [(-1, -16), (-3, -11), (-7, -6)], WOOD, 2)
    u, v = (round(q) for q in x((-2, -8)))
    core.set_eye(c.px, u, v, "zombie_4")
    u, v = (round(q) for q in x((6.6, -7.6)))
    for i, j, col in ((0, 0, ("white", 4)), (1, 0, ("white", 4)), (0, 1, ("white", 4)), (1, 1, ("red", 3)), (0, 2, ("white", 4)), (1, 2, ("red", 2)), (0, 3, ("white", 3)),
                      (-1, -1, (FRESH, 0)), (0, -1, (FRESH, 0)), (1, -1, (FRESH, 0)), (2, 0, (FRESH, 1)), (2, 1, (FRESH, 1)), (2, 2, (FRESH, 1)), (-1, 1, (FRESH, 2)), (0, 4, (FRESH, 1)), (1, 3, (FRESH, 1))):
        c.px[u + i, v + j] = col
    c.px.update({q: ("white", 4) for q, w in c.px.items() if w == core.WHITE})


@part
def post(c, deg, share):
    """His gatepost, gripped at 0, `share` tenths of its length seen; the end shows its rings when it points at us."""
    k = share / 10.0
    x = Place((0, 0), deg)
    w = 1 + (1 - k) * .15
    c.slab(x, [(-1.6, 6 * k), (-1.6, -4 * k), (-3.2 * w, -10 * k), (-4 * w, -24 * k), (-1.6, -26 * k), (0, -24.6 * k), (3, -26.4 * k), (4 * w, -24 * k), (3.2 * w, -10 * k), (1.6, -4 * k), (1.6, 6 * k)], WOOD, 2, ((-1, 6 * k), (-1, -26 * k)))
    if k > .4:
        c.stroke(x, [(1, -8 * k), (1.6, -23 * k)], WOOD, 1)
    c.slab(x, [(-4.6 * w, -17.6 * k), (4.8 * w, -17.6 * k), (4.8 * w, -22.4 * k), (-4.6 * w, -22.4 * k)], IRON, 2)


def end_on(c, at):
    x = Place(at)
    c.slab(x, [(-4.6, -1.6), (-1.6, -4.6), (2, -4.6), (5, -1.4), (4.6, 2.4), (1.4, 4.8), (-2.4, 4.4), (-4.8, 1.6)], IRON, 2)
    c.slab(x, [(-3, -1), (-1, -3), (1.6, -3), (3.4, -.6), (3, 2), (.8, 3.2), (-1.8, 2.8), (-3.2, .8)], WOOD, 4, None, 9)
    c.dots(WOOD, 2, x((0, 0)), x((1, 0)), x((-1, 1)), x((1, -1)), x((0, 1)))


def flat_angle(a, b):
    return steps(math.degrees(math.atan2(a[0] - b[0], b[1] - a[1])))


def draw(view, p):
    way = Way(FACING[view], SL)
    behind = view == "back"
    c, tl = Zed(), math.radians(p["tilt"])
    lean = lambda f, z: (f * math.cos(tl) + (z - 15) * math.sin(tl) + p["by"][0], 15 + (z - 15) * math.cos(tl) - f * math.sin(tl) - p["by"][1])

    def at(f, s, z):
        q = way.at(f, s, z)
        return q[0], q[1]

    def trunk_at(f, s, z):
        f, z = lean(f, z)
        return at(f, s, z)
    sw = lambda lag: p["sway"] + .5 * wave(p["t"], lag)
    td = steps(p["tilt"] * (.7 if behind else .5))
    hip = trunk_at(-1, 0, 15)
    hip = (hip[0], hip[1] - (0 if behind else 1))
    # --- limbs in space: x of the old pose is ahead, half his width to the side ---
    n, fr = p["near"], p["far"]
    hand = at(n[0] - MIDDLE, WIDE + 2, GROUND - n[1])
    other = at(fr[0] - MIDDLE - 6, -WIDE - 1, GROUND - fr[1])
    sh, sh2 = trunk_at(-1, WIDE, 32), trunk_at(1, -WIDE, 31)
    cl = math.radians(p["club"])
    d = (math.sin(cl), .16, math.cos(cl))
    e = at(d[0], d[1], d[2])
    long = max(2, min(10, round(math.hypot(*e) * 10)))
    deg = steps(math.degrees(math.atan2(e[0], -e[1])))
    grip = Place(hand, 0)((1, 5))
    toward = way.far(d[0], d[1])

    def arm(s, h, bend, far):
        a = Zed()
        el = beasts.ik(s, h, UPPER, FORE, bend)
        a.stamp(upper(flat_angle(s, el)), s)
        a.stamp(forearm(flat_angle(el, h)), h)
        a.stamp(claw(steps(fr[2] * .6)) if far else fist(steps(flat_angle(el, h) * .6)), h)
        return a, el

    def weapon():
        c.stamp(post(deg, long), grip)
        if toward < -.55:
            end_on(c, (grip[0] + e[0] * 25, grip[1] + e[1] * 25))

    feet = []
    for i, (q, s) in enumerate(((p["feet"][0], 7.5), (p["feet"][1], -7.5))):
        f = q[0] - MIDDLE + 7 * (1 if i == 0 else -1) + 1  # one behind the other in the side view, beside each other in truth
        feet.append((way.far(f, s), at(f, s, 15 + q[1]), i))
    left, _ = arm(sh2, other, 1 if behind else -1, True)
    right, el = arm(sh, hand, -1 if behind else 1, False)
    nk = trunk_at(11, 0, 31)
    nk = (round(nk[0]) + round(p["head"][0] * .7), round(nk[1]) + p["head"][1])
    ht = steps(p["head"][2] * .6)
    away = toward > 0 and behind or not p["front"] and not behind
    if behind:
        c.stamp(left.dimmer())
    elif not p["front"]:
        weapon()
    for _, q, i in sorted(feet, reverse=True):
        c.stamp(legs(view, i) if i == 0 else legs(view, i).dimmer(), q)
    if behind:
        if p["front"] and toward > .2:
            weapon()
        c.stamp(skull_back(ht), (nk[0], nk[1] + 1))
        hang(c, old_one.cloth(1), (hip[0] - 6, hip[1] + 4), sw(.3), 9)
        c.stamp(trunk_back(td), hip)
        x = Place(hip, td)
        c.chain([x(q) for q in ((-14, 2), (-6, 6), (5, 6), (15, 2))], RUST, 4, 3.6)
        hang(c, old_one.cloth(0), x((7, 5)), sw(0), 9)
    else:
        c.stamp(left.dimmer())
        c.stamp(trunk_front(td), hip)
        x = Place(hip, td)
        c.chain([x(q) for q in ((-14, 2), (-5, 6), (6, 6), (14, 1))], RUST, 4, 3.6)
        hang(c, old_one.cloth(1), x((-7, 5)), sw(.3), 9)
        hang(c, old_one.cloth(0), x((4, 6)), sw(0), 9)
        top = face_front(ht)
        c.px.update({q: (HIDE, 0) for u, v in top.px for a in (-1, 0, 1) for b in (0, 1) for q in ((u + nk[0] + a, v + nk[1] + b),) if q in c.px})
        c.stamp(top, nk)
    if not (behind and p["front"] and toward > .2) and not (not behind and not p["front"]):
        weapon()
    c.stamp(right)
    c.stamp(shoulder(steps(td + flat_angle(sh, el) * .25)), sh)
    ring = {(u + a, v + b) for u, v in c.px for a, b in ((1, 0), (-1, 0), (0, -1))} - c.px.keys()
    c.px.update({q: (HIDE, 0) for q in ring if q[1] < 0})
    f = Fig()
    f.paint({(round(u), round(v)): s for (u, v), s in c.px.items()}, False)
    return f


def view(v):
    clips = {n: [draw(v, p) for p in ps] for n, ps in poses().items()}
    return {"clips": clips, "tip": Way(FACING[v], SL).at(40, 0, 12)}


def side():
    """The club slips, the knees go, he falls on his face like a wall."""
    P = dict(old_one.STAND)
    st = lambda **k: old_one.draw("zombie_4", **dict(P, **k))
    figs = [st(by=(-2, 0), tilt=-12, head=(-1, 0, -18), near=(24, 34, -20), far=(40, 24, -80), club=160, t=.2, sway=-2),
            st(by=(0, 4), tilt=6, head=(1, 2, 12), near=(28, 40, -10), far=(44, 38, -10), club=172, t=.4, sway=1, feet=((10, 0, 0), (26, 0, 0))),
            st(by=(3, 9), tilt=18, head=(2, 3, 24), near=(36, 44, -20), far=(48, 42, -10), club=100, t=.5, sway=2, feet=((6, 0, 0), (24, 0, 0)))]
    m = old_one.N // 2
    out = [stamp(Fig(), {(x - m, y - old_one.N): c for (x, y), c in f.px.items() if y <= old_one.N}) for f in figs]
    for i, (dy, t, hy) in enumerate(((13, 30, 5), (17, 36, 8), (16, 36, 8), (17, 36, 8))):
        g = st(by=(6, dy), tilt=t, head=(3, hy, 30), near=(44, 47, -80), far=(56, 46, -70), club=96, t=.6, sway=1, feet=((2, 0, 60), (18, 0, 50)))
        f = stamp(Fig(), {(x - m, y - old_one.N): c for (x, y), c in g.px.items() if y <= old_one.N})
        if i in (1, 2):
            for j in range(11):  # the ground jumps
                x = -24 + j * 6 + round(4 * rnd(j, i, 2))
                f.ball(x, -1 - (6 - 2 * i) * rnd(j, i, 4), 3.4 - i * .7, 2.8 - i * .7, "smoke", lo=1, hi=3, rim=False)
        out.append(f)
    return {"clips": {"death": out}, "cell": 151, "foot": 98}


def views():
    return {"side": side(), "back": view("back"), "front": view("front")}
