"""The Wolf: ash hide, a coal mane, bone spines swept back along it. From behind: the tail over the haunches, the spines and two
ears; from ahead: the mask of the face, both eyes, the snout."""
from animals import *
from fall import *

CELL, FOOT = 45, 28
R = ("beast_ash", "bone", "beast_coal", "beast_amber", "red")
FUR = furry()

HEAD = {  # shut and open; grip: where it sits on the neck
    "back": ((2, 5), [
        "..4...4..",
        ".23..34..",
        ".g23334..",
        "gh2233345",
        "gh122234#",
        ".gg122355",
        "...gg22..",
    ], [
        "..4...4..",
        ".23..34.5",
        ".g233345#",
        "gh2233344",
        "gh1222q..",
        ".gg12234W",
        "...gg22..",
    ]),
    "up": ((4, 6), [
        "....#....",
        ".4..5..4.",
        ".34.5.45.",
        ".23344345",
        "..233444.",
        ".g123344h",
        "..gg23hh.",
    ], [
        "....#....",
        ".4..5..4.",
        ".34.5.45.",
        ".23344345",
        "..233444.",
        ".g123344h",
        "..gg23hh.",
    ]),
    "front": ((3, 3), [
        ".4...4...",
        ".34.34...",
        "g233444..",
        "23n#34n#.",
        "g2333344.",
        ".g1234555",
        "...12355#",
        "....1W2..",
    ], [
        ".4...4...",
        ".34.34...",
        "g233444..",
        "23n#34n#.",
        "g233334555",
        ".g12355#W",
        "...1rqrs.",
        "....2333W",
        ".....122.",
    ]),
    "down": ((4, 3), [
        ".4.....4.",
        ".34...34.",
        ".2334443.",
        "g23344433",
        "g2n#4#n3h",
        ".g234443h",
        "..124553.",
        "...2##4..",
        "...W12W..",
    ], [
        ".4.....4.",
        ".34...34.",
        ".2334443.",
        "g23344433",
        "g2n#4#n3h",
        ".g234443h",
        "..125553.",
        "..W2##4W.",
        "...qrrq..",
        "...W34W..",
        "....33...",
    ]),
}


RUMP = [
    "...23443...",
    "..2334454..",
    ".123344454.",
    ".1223445443",
    "11223344332",
    "1122.12.233",
]


def stride(k, step=3.2, lift=2.2):
    k %= 1.0
    if k < 0.45:
        return step * (1 - 2 * k / 0.45), 0.0
    q = (k - 0.45) / 0.55
    return step * (2 * q - 1), lift * math.sin(math.pi * q)


def draw(view, feet=None, d=(0, 0), pitch=0.0, head=(0, 0), mouth=0, tail=0.0, wag=0.0):
    """feet: hind right, hind left, fore right, fore left, each (ahead of its rest, lifted). head: (forward, up)."""
    way = Way(FACING[view], 0.36 if view != "up" else 0.24)  # shorter from behind, or he is a post
    b = Body(way, d, pitch, (-3, 5))
    behind = way.n > 0
    feet = feet or ((0, 0), (0.6, 0), (0, 0), (0.8, 0))
    w = 3.0 if view in ("up", "down") else 2.0
    rest = ((-5.0, w), (-5.0, -w), (3.4, w - 0.2), (3.4, 0.2 - w))
    for i, ((f, s), (u, z)) in enumerate(zip(rest, feet)):
        hind = i < 2
        dark = 1 if way.far(f * 0.2, s) > 0.2 else 0
        leg(b, ((-4.2 if hind else 3.0), s * 0.95, 6.0 if hind else 6.0), (f + u, s, z), 3.4, 3.4 if hind else 3.0, -1 if hind else 1,
            (1.9, 1.2, 0.8) if hind else (1.5, 1.0, 0.8), "beast_ash", FUR, dark, near=(-1.5 if (hind != behind) else 0.5))
    b.mass([(-4, 0, 6.4 if view == "up" else 6.6, 2.9, 3.6 if view == "up" else 3.0, 3.0 if view == "up" else 2.6), (-0.6, 0, 6.6, 3.0, 2.2, 2.0), (2.6, 0, 6.8, 2.8, 2.6, 3.1)], "beast_ash", FUR)
    b.mass([(2.6, 0, 8.8, 2.6, 3.4 if view == "up" else 2.4, 1.9), (-0.6, 0, 8.6, 2.2, 1.6, 1.0)], "beast_coal", FUR, near=0.6 if behind else 1.2, rim=False)
    for f, h in ((-2.2, 2.6), (0.6, 3.4), (3.0, 3.6)):
        if view == "up" and f == 0.6:
            continue
        b.spike((f + 0.6, 0, 8.8), (f - 1.8, 0, (8.4 if view == "up" else 9.0) + h), 1.9 if view != "up" else 1.5, near=3.0 if behind else 1.4)
    b.tube([(4.4, 0, 8.2), (6.0 + head[0] * 0.6, 0, 8.8 + head[1] * 0.6)], (2.4, 1.9), "beast_coal", FUR, near=0.4 if behind else 2.0)
    if behind:  # carried over the haunch, or it would hide them
        t = [(-5.6, 0, 7.6), (-7.6, wag * 0.8, 7.4 + tail), (-9.0, wag * 1.8 + 0.6, 6.6 + tail * 1.6), (-10.4, wag * 2.6 + 1.4, 7.6 + tail * 2)]
    else:
        t = [(-5.6, 0, 7.8), (-8, wag * 0.8, 7.8 + tail), (-10, wag * 1.8, 7.2 + tail * 1.4), (-12, wag * 2.6, 8.4 + tail * 2)]
    if view == "up":  # carried aside, clear of the haunches
        t = [(-6.2, 0, 7.4), (-7.6, wag * 0.8 + 3.2, 7.4 + tail), (-8.4, wag * 1.8 + 6.2, 8.6 + tail * 1.6), (-8.8, wag * 2.6 + 7.4, 12.0 + tail * 2)]
        b.tube(t[:3], (1.0, 1.3, 1.5), "beast_ash", FUR, near=4, hi=5)
        b.tube(t[2:], (1.5, 0.6), "beast_ash", None, near=4.2, hi=5)
        b.letters((-5.0, 0, 7.4), RUMP, R, (5, 2), near=3)
    else:
        b.tube(t, (0.9, 1.2, 1.2, 0.6), "beast_ash", FUR, near=2 if behind else 0)
    grip, shut, open_ = HEAD[view]
    b.letters((6.6 + head[0], 0, (8.0 if view == "up" else 9.6) + head[1]), open_ if mouth else shut, R, grip, near=-1 if behind else 9)
    return b.sc.fig()


def view(v):
    F = lambda *q: q
    st = lambda **k: draw(v, **k)
    c = {"idle": [st(d=(0, (0, 0, -0.6, -0.6)[i]), head=(0, (0, 0.4, 0, -0.6)[i]), wag=(0, 0.6, 0, -0.6)[i]) for i in range(4)], "walk": []}
    for i in range(8):
        k = i / 8
        c["walk"].append(st(feet=[stride(k + p) for p in (0.0, 0.52, 0.12, 0.62)], d=(0, (0, 0.8, 1.2, 0.4, 0, 0.8, 1.2, 0.4)[i]), pitch=5 * math.sin(2 * math.pi * (k + 0.1)),
                            head=(0.6 * math.sin(2 * math.pi * k), 0), tail=0.7 * math.sin(2 * math.pi * (k - 0.2)), wag=0.5 * math.sin(2 * math.pi * k)))
    c["wind"] = [st(d=(-1.4, -0.8), head=(-0.8, -0.8), mouth=1, tail=-0.6), st(d=(-2.8, -1.4), pitch=-5, head=(-1.4, -1.0), mouth=1, tail=-1.0, feet=F((-0.8, 0), (0.8, 0), (-0.8, 0), (0.8, 0)))]
    c["hit"] = [st(d=(3.4, 2.4), pitch=12, head=(0.8, 0.4), mouth=1, tail=1.0, feet=F((-0.8, 0), (1.2, 0), (6.4, 3.6), (5.8, 3.0))),
                st(d=(4.6, 0.8), pitch=-3, head=(2.0, -1.0), tail=0.4, feet=F((1.0, 0.8), (5, 0), (5.6, 0), (5, 0))),
                st(d=(4.6, 0), pitch=-4, head=(1.4, -1.8), tail=-0.4, feet=F((1.6, 0), (4.6, 0), (5, 0), (4.6, 0)))]
    c["rest"] = [st(d=(2.8, -0.8), head=(0, -0.8), mouth=1, tail=-0.6, feet=F((0.8, 0), (2.8, 0), (3, 0.6), (2.6, 0))), st(d=(1, 0))]
    return {"clips": c, "tip": Way(FACING[v], 0.36).at(12, 0, 8)}


def side():
    """Struck in the leap, over on its flank, still."""
    a, b = was("wolf", 0, "hit"), was("wolf", 1, "wind")
    idle = was("wolf", 0)
    out = []
    for px in (pale(tilt(a, (0, -5), -14, (-2, 1))), tilt(a, (0, -6), 24, (-3, 1)), tilt(b, (0, -4), 12, (-4, 1))):
        out.append(stamp(Fig(), px))
    lying = [
        "...............g.g.....",
        "..............l.lm.....",
        "....12333h2hhlmhm2.4.4.",
        ".1223344333hhhhm2334343",
        "2232.1233332hh233223433",
        ".2....112222g11222a#155",
        "......4551..4551.1122W.",
    ]
    for i, dy in enumerate((-1, 0, 0)):
        f = Fig()
        f.g(-14, -6 + dy, lying, *("beast_ash", "bone", "beast_coal", "bone", "red"))
        if i == 0:
            f = stamp(Fig(), tilt(f.px, (-12, 0), -5))
        out.append(f)
    return {"clips": {"death": out}, "cell": 47, "foot": 32}


def views():
    return {"side": side(), **{v: view(v) for v in ("back", "front", "up", "down")}}
