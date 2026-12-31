"""The Quillback: an ochre bear of a hedgehog. From behind he is all quills, a fan of three rows with rust at the points, over
two broad haunches; from ahead the fan stands behind the face like a sun."""
from animals import *
from fall import *

CELL, FOOT = 61, 38
OCHRE, UMBER, RUST = "beast_ochre", "beast_umber", "beast_rust"
R = (OCHRE, BONE, UMBER, "red")
FUR = furry(3)
SL = 0.38

HEAD = {
    "back": ((3, 5), [["..344....", ".234441..", "123344abc", "g12334bcd", "fg1233bc#", ".fg112ab.", "..f11...."],
                      ["..344..cd", ".234441cc", "123344bml", "g12334mm.", "fg1233bcd", ".fg112bb.", "..f11...."]]),
    "up": ((4, 5), [["..344....", ".1234421.", "122344421", "g12334421", "fg1233321", ".fg11221.", "...fgg..."]] * 2),
    "front": ((4, 4), [["...344...", "..234444.", ".23344445", "g2m#44m#5", "g22344445", "fg1bccd55", ".f1bbcddW", "..fabbccd", "...aa#b.."],
                       ["...344...", "..234444.", ".23344445", "g2m#44m#5", "g22344445", "fg1bccddd", ".f1bcdd#W", "...nllnn.", "...bllcd.", "....bcd.."]]),
    "down": ((4, 4), [["...344...", "..23444..", ".2334445.", "g2m#4m#45", "g22344441", "fg1bccd2g", ".f1bccdg.", "...abcb..", "....##..."],
                      ["...344...", "..23444..", ".2334445.", "g2m#4m#45", "g22344441", "fg1bccd2g", ".f1bccdg.", "...b##c..", "...nlln..", "...bccb.."]]),
}


def stride(k, step=3.0, lift=2.2):
    k %= 1.0
    if k < 0.5:
        return step * (1 - 4 * k), 0.0
    q = (k - 0.5) * 2
    return step * (2 * q - 1), lift * math.sin(math.pi * q)


def quills(b, view, t, q):
    """Three rows over the back. A quill points up, back and out; `q` 1 bristles, below 0 is thrown back by the shot."""
    way = b.way
    out = []
    for row, (f0, n, l0, tilt0) in enumerate(((-6.4, 7, 8.6, 58), (-2.6, 9, 9.8, 30), (1.6, 9, 9.2, 6))):
        for i in range(n):
            u = (i + 0.5) / n * 2 - 1  # from left to right over the back
            a = math.radians(u * 84)
            s, z = 5.0 * math.sin(a), 6.4 + 3.6 * math.cos(a)
            back = math.radians(tilt0 + (12 if q < 0 else 0) * -q * 2 - (14 * q if q > 0 else 0))
            l = l0 * (0.86 + 0.28 * rnd(i, row, 4)) * (1 + 0.12 * max(0, q)) + 0.4 * math.sin(2 * math.pi * t + i + row)
            d = (-math.sin(back), math.sin(a) * math.cos(back) * 0.95, max(0.12, math.cos(a)) * math.cos(back) + 0.1)
            p = b.at(f0, s, z)
            e = (p[0] + d[0] * l, p[1] + d[1] * l, p[2] + d[2] * l)
            out.append((way.far(f0, s) + 0.02 * i, way.at(*p), way.at(*e), i, row))

    def draw(g):
        for far, p, e, i, row in sorted(out, reverse=True):
            deep = (i + row) % 2
            if math.dist(p, e) < 2.5:
                x, y = round(e[0]), round(e[1])
                g.paint({(x, y): (RUST, 4), (x, y + 1): (BONE, 3)})
                continue
            spike(g, p, e, 2.1, BONE, True, 3 if deep else 5)
            L = math.dist(p, e)
            x, y, u, v = round(e[0]), round(e[1]), (e[0] - p[0]) / L, (e[1] - p[1]) / L
            g.dot(RUST, 3 if deep else 4, (x, y)); g.dot(RUST, 2 if deep else 3, (round(e[0] - u), round(e[1] - v)))
    return draw


def draw(view, feet=((0, 0),) * 4, d=(0, 0), pitch=0.0, head=(0, 0), mouth=0, q=0.0, t=0.0):
    way = Way(FACING[view], SL)
    b = Body(way, d, pitch, (-5, 5))
    up = way.n > 0
    w = 4.4 if view in ("up", "down") else 3.8
    rest = ((-6.4, w), (-6.4, -w), (3.6, w - 0.4), (3.6, 0.4 - w))
    for i, ((f, s), (u, z)) in enumerate(zip(rest, feet)):
        hind = i < 2
        dark = 1 if way.far(f * 0.1, s) > 0.4 else 0
        nearer = hind == up
        foot(b, (f, s * 0.95, 5.4), (f + u, s, z), hind, dark, 7 if nearer else 1)
    b.mass([(-6, 0, 6.2, 4.4, 4.8, 4.6), (-0.6, 0, 6.4, 5.0, 4.8, 4.8), (3.6, 0, 6.2, 4.0, 4.4, 4.4)], OCHRE, FUR, near=2)
    b.sc.add(-6.5 if up else 5.5 if view == "down" else 1.0, quills(b, view, t, q))
    if up:  # what the quills leave free: the haunches and a stub of a tail
        b.mass([(-7.4, 2.6, 4.6, 2.6, 2.6, 3.0), (-7.4, -2.6, 4.6, 2.6, 2.6, 3.0)], OCHRE, FUR, near=9)
        b.spike((-9.4, 0, 6.0), (-13.4, 0, 6.4), 2.4, near=11)
    b.tube([(4, 0, 6.6), (7.4 + head[0] * 0.6, 0, 6.2 + head[1] * 0.6)], (4.0, 3.2), UMBER, FUR, near=-1 if up else 3)
    grip, rows = HEAD[view]
    b.letters((9.4 + head[0], 0, 7.0 + head[1]), rows[mouth], R, grip, near=-2 if up else 10)
    return b.sc.fig()


def foot(b, hip, at, hind, dark, near):
    way = b.way
    leg(b, hip, at, 3.4, 3.2, -1 if hind else 1, (2.9, 1.9, 1.4) if hind else (2.4, 1.7, 1.4), OCHRE, FUR, dark, near, paw=0)
    x, y = (math.floor(v + 0.5) for v in way.at(*at))

    def draw(g):
        g.paint({(x + i, y): (OCHRE, max(1, c - dark)) for i, c in ((-2, 2), (-1, 3), (0, 3), (1, 4))} | {(x + i, y - 1): (OCHRE, max(1, c - dark)) for i, c in ((-1, 3), (0, 3), (1, 3))})
        if way.n < 0:
            g.dot(BONE, 4 - dark, (x - 2, y + 1), (x, y + 1), (x + 2, y)); g.dot(BONE, 3 - dark, (x + 1, y + 1))
        else:
            g.dot(BONE, 3 - dark, (x + 2, y))
    b.sc.add(way.far(*at[:2]) - near - 0.2, draw)


def view(v):
    st = lambda **k: draw(v, **k)
    F = ((-0.6, 0), (0.6, 0), (0.8, 0), (0.8, 0))
    c = {"idle": [st(d=(0, (0, 0, -0.8, -0.8)[i]), head=(0, (0, 0.6, 0, -0.6)[i]), t=i / 4) for i in range(4)],
         "walk": [st(feet=[stride(i / 8 + p) for p in (0, 0.5, 0.75, 0.25)], d=(0, (0, 0.6, 1, 0.4)[i % 4]), head=(0.5 * math.sin(math.pi * i / 2), 0), t=i / 4) for i in range(8)],
         "wind": [st(d=(-1, -0.8), pitch=-3, head=(-0.8, -0.8), mouth=1, q=0.6, t=0.1, feet=F), st(d=(-1.8, -1.2), pitch=-6, head=(-1.2, -1.4), mouth=1, q=1.2, t=0.2, feet=F)],
         "hit": [st(d=(1.6, 0), pitch=3, head=(1.4, 0.8), mouth=1, q=-1.0, t=0.5, feet=F), st(d=(1, 0), pitch=1, head=(1, 0.4), mouth=1, q=-0.7, t=0.6, feet=F), st(d=(0.4, 0), head=(0.4, 0), q=-0.3, t=0.8, feet=F)],
         "hold": [st(q=0.4, t=0.2, feet=F), st(q=0.5, t=0.7, d=(0, -0.6), feet=F)]}
    return {"clips": c, "tip": Way(FACING[v], SL).at(-2, 0, 17)}


def side():
    """The quills go limp, he rolls on his side, belly out."""
    a, b, i0 = was("quillback", 0, "hit"), was("quillback", 1, "wind"), was("quillback", 0)
    out = [stamp(Fig(), pale(shift(b, -1, 0))), stamp(Fig(), shift(tilt(a, (0, 0), 6), -1, 1)), stamp(Fig(), rest_on(squash(tilt(a, (0, 0), 10), 0.86), 1))]
    q = part(i0, lambda x, y: y < -11 or x < -9)
    body = {k: v for k, v in i0.items() if k not in q}
    for i, (k, w) in enumerate(((0.74, 6), (0.62, 10), (0.58, 11), (0.58, 11))):
        f = Fig()
        stamp(f, rest_on(squash(tilt(q, (0, -10), -w), k * 0.92), 0))
        low = rest_on({(x, y): c for (x, y), c in squash(body, k + 0.1).items()}, 1)
        stamp(f, low)
        for j in range(3 if i < 3 else 0):  # loose quills
            x = -16 + j * 13 + i
            f.dot(BONE, 4, (x, -13 - 3 * j % 5 + i * 3), (x + 1, -14 - 3 * j % 5 + i * 3)); f.dot(RUST, 4, (x + 2, -15 - 3 * j % 5 + i * 3))
        out.append(f)
    return {"clips": {"death": out}, "cell": 53, "foot": 36}


def views():
    return {"side": side(), **{v: view(v) for v in ("back", "front", "up", "down")}}
