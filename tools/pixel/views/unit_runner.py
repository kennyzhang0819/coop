"""The Runner: starved, on all fours, all reach. From behind: the bare skull low between the shoulder blades, quills of the
parasite along the spine, a red rag that streams from his hips; from ahead two round eyes over an open mouth."""
from animals import *
from fall import *
import zombies_new as old_one
from zombies_new import SKIN, GROW, RAG, Runner

CELL, FOOT = 61, 37
K = 0.86
SL = 0.42
R = ("rot", BONE, "red")

HEAD = {
    "back": ((4, 6), ["....233...", "..2333444.", ".233344455", ".233344445", "1223344445", "1122333444", ".112233330", ".0112223W0", "...011100."]),
    "up": ((4, 6), ["...2333..", "..233444.", ".23334445", "122334445", "122333444", "112233344", ".11122333", "..011220.", "...0000.."]),
    "front": ((5, 5), ["...2344...", "..2334455.", ".233344455", "1233444455", "1000000000", "130WWg0WWg", "120WWh0WWh", "1230Wh20Wh", ".122333334", "..10000A00", "..1223344.", "...1122..."]),
    "down": ((5, 5), ["...2344...", "..2334455.", ".233344455", "1233444455", "0000000000", "0WWg0gWW04", "0WWh0hWW03", "20Wh2h0W23", ".122333334", "..1000A00.", "..1223334.", "...1122..."]),
}
OPEN = {v: (g, rows[:9] + ["..1hhhh0A0", "..0hhg00..", "..1223344.", "...1122..."] if v in ("front", "down") else rows) for v, (g, rows) in HEAD.items()}


def poses():
    d = Runner.draw
    Runner.draw = lambda self, *a, **k: (a, k)
    try:
        return Runner().anims()
    finally:
        Runner.draw = d


def draw(view, a, kw):
    hip, sho, nf, ff, nh, fh = a
    t, arch, deg, mouth = kw.get("t", 0.0), kw.get("arch", 0.0), kw.get("deg", 0), kw.get("mouth", 0)
    P = lambda q: ((q[0] - 8.5) * K, (16.6 - q[1]) * K)
    way = Way(FACING[view], SL)
    b = Body(way)
    up = way.n > 0
    straight = view in ("up", "down")
    (hf, hz), (sf, sz) = P(hip), P(sho)
    ws, wh = (3.4, 2.8) if straight else (2.8, 2.4)
    tilt_ = lambda f, s: way.far(f, s)
    # limbs: fore right, fore left, hind right, hind left
    for q, s, fore in ((nf, ws, 1), (ff, -ws, 1), (nh, wh, 0), (fh, -wh, 0)):
        f, z = P((q[0], min(q[1], 16.6)))
        dark = 1 if way.far(0, s) > 0.4 else 0
        root = (sf - 0.7, s * 0.8, sz - 0.6) if fore else (hf, s * 0.7, hz - 0.4)
        end = (f, s * (1.15 if fore else 1.1), max(0.6, z))
        l = (5.6, 5.8) if fore else (4.7, 5.4)
        j = ik((root[0], -root[2]), (end[0], -end[2]), l[0], l[1], -1 if fore else 1)
        knee = (j[0], (root[1] + end[1]) / 2 + (0.8 if s > 0 else -0.8), -j[1])
        near = 1.5 if fore != up else -0.5
        b.tube([root, knee, end], (1.5, 1.1, 0.9) if fore else (1.9, 1.2, 0.9), SKIN, None, dark, near=near, moves=False)
        x, y = way.at(*end)

        def tip(g, x=x, y=y, fore=fore, dark=dark, f=f, q=q):
            X, Y = round(x), round(y)
            if fore:
                d = math.degrees(math.atan2(way.at(1, 0, -0.55)[1], way.at(1, 0, -0.55)[0])) if way.n < 0.3 else -40 if view == "back" else -90
                old_one.claw(g, x, y, d if abs(kw.get("claws") or 0) < 90 else -100, L=2.5, dark=dark)
            else:
                g.dot(SKIN, 3 - dark, (X - 1, Y), (X, Y)); g.dot("bone", 4 - dark, (X + 1, Y + (0 if up else 1)), *([] if up else [(X - 1, Y + 1)]))
        b.sc.add(way.far(*end[:2]) - near - 0.3, tip)
    mid = ((hf + sf) / 2 - 0.8, (hz + sz) / 2 + arch * K + 0.3)
    b.mass([(hf, 0, hz, 2.3, 2.3, 2.1), (mid[0], 0, mid[1], 2.2, 1.9, 1.5), (sf - 1.2, 0, sz - 0.6, 3.2, 3.1, 3.0), (sf + 1.0, 0, sz + 0.2, 2.3, 2.4, 2.2)], SKIN)
    # the spine and the quills that stand out of it
    for i, (k, L, w) in enumerate(((0.08, 3.6, 2.0), (0.42, 4.6, 2.2), (0.76, 5.8, 2.5))):
        f, z = hf + (sf - hf) * k, hz + (sz - hz) * k + 1.2 + arch * (1 - abs(2 * k - 1))
        s = (0.8, -0.8, 0.8)[i] if up else 0
        b.spike((f, s, z), (f - L * 0.62 - 0.5 * math.sin(2 * math.pi * (t - i * 0.2)), s * 2.2, z + L * (0.8 if not up else 0.66)), w, GROW, near=4 if up else 1, hi=4)
    # the rag: knotted round the hips, streaming behind
    w = lambda k: 1.2 * k * math.sin(2 * math.pi * t - k * 5)
    q = [(hf - 1, 0, hz + 0.4), (hf - 4, w(0.5), hz - 0.4), (hf - 7, w(1) * 1.6 + 0.6, hz - (2.4 if up else 1.0))]
    b.tube(q, (1.7, 1.7, 0.9), RAG, None, 0, near=3 if up else -1, moves=False)
    x, y = way.at(hf, 0, hz)
    b.sc.add(way.far(hf) - (3.2 if up else 1.6), lambda g: g.g(round(x) - 2, round(y) - 1, [".343.", "22334", "1.2.3"], RAG, rim=True))
    grip, rows = (OPEN if mouth else HEAD)[view]
    hd = kw.get("head", (0, 0))
    b.letters((sf + 3.2 + hd[0] * K, 0, sz + 2.2 - hd[1] * K - deg * 0.06), rows, R, grip, near=-1.5 if up else 6)
    return b.sc.fig()


def view(v):
    return {"clips": {n: [draw(v, *p) for p in ps] for n, ps in poses().items()}, "tip": Way(FACING[v], SL).at(14, 0, 4)}


def side():
    """Shot in the leap: over his own hands, and down in a heap."""
    a, b = was("runner", 0, "hit"), was("runner", 2, "walk")
    out = [stamp(Fig(), pale(a)), stamp(Fig(), tilt(a, (4, -6), 34, (1, -1))), stamp(Fig(), rest_on(tilt(b, (4, -6), 74, (3, 0)), 1)),
           stamp(Fig(), rest_on(squash(tilt(b, (4, -6), 122, (5, 0)), 0.84), 1))]
    for k in (0.62, 0.52, 0.52):
        out.append(stamp(Fig(), rest_on(squash(tilt(b, (4, -6), 170, (7, 0)), k), 1)))
    return {"clips": {"death": out}, "cell": 65, "foot": 42}


def views():
    return {"side": side(), **{v: view(v) for v in ("back", "front", "up", "down")}}
