"""The Archer: a grey hood with one slit of light, a short cloak, a bow of light. From behind: the hood's seam and its hanging
point, the cloak with its two folds, and the quiver across it."""
from people import *
import humans, rig

CELL, FOOT = 31, 23
RAMPS_ = ("mech_dark", "cloth", "cyan", "gold", "skin", "leather")

HEAD = {
    "back": ((3, 7), [
        "...cdd..",
        ".bccddd.",
        "abccddde",
        "abcccddd",
        "abbAddc0",
        "abAcdAc0",
        ".bAccAb.",
        "..AbbA..",
    ]),
    "up": ((3, 7), [
        "...cd...",
        ".bccddd.",
        ".bccddde",
        "abcccddd",
        "abbcAddc",
        "abbAdAcc",
        ".abAcAb.",
        "...AbA..",
    ]),
    "front": ((3, 7), [
        "...cdd..",
        ".bccdde.",
        ".bccddde",
        "abc00000",
        "abb0iij0",
        "abb00000",
        ".ab12340",
        "...1234.",
    ]),
    "down": ((3, 7), [
        "...cd...",
        "..ccdde.",
        ".bccddde",
        ".bc0000d",
        ".b0ijj0d",
        ".b00000c",
        ".ab1234.",
        "...123..",
    ]),
}
# the cloak from behind; coat, straps and belt from the front
BODY = {
    "back": [(4, 6), [
        "..bbccd.",
        ".abbccdd",
        ".abbcccd",
        ".abbccAd",
        "abbAccAc",
        "aabAbcbb",
        "a.ab.ab.",
    ]],
    "up": [(4, 6), [
        "..bbccd.",
        ".abbbccd",
        ".abbcccd",
        ".abAccAd",
        "abbAccAc",
        "aabbbccb",
        "a.ab.ab.",
    ]],
    "front": [(3, 6), [
        ".bcdde.",
        "abmdde.",
        "abcmdc.",
        "abccmc.",
        "bklmnn.",
        "babbcb.",
    ]],
    "down": [(3, 6), [
        ".bcdde.",
        "abmddec",
        "abcmddc",
        "abccmdb",
        "bklmnmb",
        "babbccb",
    ]],
}


def bow(sc, at, deg, roll, pull, arrow, size=5, near=0.0):
    """The bow of light: held at `at`, pointing `deg` in the world, leaning `roll`."""
    way = Way(deg)
    ox, oy = sc.way.at(*at)
    a = math.radians(roll)

    def put(u, v):
        x, y = way.at(u, v * math.sin(a), v * math.cos(a))
        return math.floor(ox + x + 0.5), math.floor(oy + y + 0.5)
    bend = 1.0 + max(0.0, pull) * 1.5
    cells, ends = {}, []
    for i in range(-size * 4, size * 4 + 1):
        v = i / 4.0
        u = 1.4 - bend * (v / size) ** 2 * 2.0
        grip = abs(v) < size * 0.36
        cells[put(u, v)] = ("mech", 4 if v > 0 else 3) if grip else ("cyan", 5 if abs(v) > size * 0.8 else 4)
        if abs(v) < size * 0.66:
            cells.setdefault(put(u + 0.9, v), ("mech", 5 if v > 0 else 2) if grip else ("cyan", 3))
        if abs(i) == size * 4:
            ends.append(put(u, v))
    nock = put(-0.6 - 4.2 * pull, 0)
    for e in ends:
        for q in lines(nock, e):
            cells.setdefault(q, ("cyan", 4))
    if arrow:
        for i in range(17):
            cells[put(-0.6 - 4.2 * pull + i / 2.0, 0)] = ("cyan", 5)
        for v in (-1, 1):
            cells[put(6.6 - 4.2 * pull, v)] = ("cyan", 4)
    sc.add(sc.way.far(at[0], at[1]) - near, lambda f: f.paint(cells, False))


def quiver(sc, x, y):
    """Over the left shoulder, two bolts of light in it."""
    rows = [
        "j.j..",
        ".mn..",
        ".vwl.",
        ".Uvw.",
        "..vw.",
        "..Uv.",
    ]
    sc.add(-9, lambda f: f.g(x - 5, y - 1, rows, *RAMPS_, rim=True))


def draw(view, feet=((-0.4, 0), (0.6, 0)), bob=0, lean=0.0, head=(0, 0), right=None, left=None, shot=None, t=0.0):
    """shot: (degrees in the world, pull, arrow, kick) or None to carry the bow low."""
    way = Way(FACING[view])
    sc = Scene(way)
    behind = way.n > 0
    if view == "back":  # apart on the picture, so that both are seen
        feet = [(f * 0.8 + u, z) for (f, z), u in zip(feet, (1.0, -1.3))]
    for s, (f, z) in ((1.6, feet[0]), (-1.6, feet[1])):
        boot(sc, f, s, z, near=4 if behind else 0, dark=0 if sc.way.far(0, s) <= 0 else 1)
    # hem of the cloak, or what shows of it behind the legs
    sw = math.sin(2 * math.pi * t)
    b = lambda f, s, z: (f + lean, s, z + bob)
    if behind:
        x = round(sw * 0.8)
    else:
        ox, oy = way.at(-2.4 + lean, 0, 3 + bob)
        q = (math.floor(ox + 0.5) - 3 + round(sw * 0.8), math.floor(oy + 0.5) - 2)
        sc.add(9, lambda f: f.g(q[0], q[1], ["abbb", "abbbb", "a.abab"], *RAMPS_))
    grip, rows = BODY[view]
    if behind:  # the hem swings
        rows = rows[:-1] + [".ab.abb." if sw > 0.5 else "ab.ab.b." if sw < -0.5 else rows[-1]]
    px, py = way.at(lean, 0, 2 + bob)
    corner = (math.floor(px + 0.5) - grip[0], math.floor(py + 0.5) - grip[1])
    sc.add(-8 if behind else 0, lambda f: f.g(*corner, rows, *RAMPS_, rim=True))
    if behind:
        quiver(sc, corner[0] + 4, corner[1])
    (gx, gy), hrows = HEAD[view]
    hx, hy = way.at(lean + 0.3, 0, 9 + bob)
    hq = (math.floor(hx + 0.5) - gx + head[0], math.floor(hy + 0.5) - gy + head[1])
    sc.add(-9.5 if behind else -3, lambda f: f.g(*hq, hrows, *RAMPS_, rim=True))
    if shot:
        deg, pull, arrow, kick = shot
        aim = Way(deg)
        a = math.radians(deg - way.deg)
        u = (math.cos(a), -math.sin(a))  # the aim in the unit's own space
        side = {"up": 4.2, "down": -1.8, "back": 0.6 + (deg - 20) * 0.05, "front": -0.6}[view]
        reach = (5.6 if behind else 4.6) - kick
        high = (8.6 if behind else 7.4) + bob
        if behind:  # clear of the body, or nobody sees him shoot
            side = (7.4 - 0.01 * (deg - 20) - 0.8 * kick - u[0] * reach * way.c) / way.n - u[1] * reach
        hold = (u[0] * reach + lean, u[1] * reach + side, high)
        pulled = (hold[0] - u[0] * (0.6 + 4.2 * pull), hold[1] - u[1] * (0.6 + 4.2 * pull), high)
        bow(sc, hold, deg, {"back": 30, "up": 52, "front": 28, "down": 34}[view], pull, arrow, near=20 if behind else 6)
        sc.limb([b(0, 2.6 if behind else -2.6, 7.6), hold], "cloth", 2, 1 if behind else 0, near=0 if behind else 5)
        hand(sc, hold, near=21 if behind else 7, dark=1 if behind else 0)
        el = b(-1.0 + 0.4 * pull * u[0], 3.8, 6.0)
        sc.limb([b(0, 2.7, 7.6), el, pulled], "cloth", 2, near=9 if behind else 7)
        hand(sc, pulled, near=10 if behind and abs(pulled[0]) < 2 else 0 if behind else 8)
        sc.tip = tuple(p + q for p, q in zip(way.at(*hold), aim.at(2.0)))
    else:
        k = 1.2 * math.sin(2 * math.pi * t)
        r, l = b(1.2 - k, 3.4 if behind else 3.0, 4.2), b(2.8 + k * 0.6, -2.0, 5.0)
        bow(sc, b(4.2 + k * 0.6, {"up": 5.4, "back": 4.2}.get(view, -0.4), 5.0 if not behind else 5.6), way.deg, 24 if not behind else 30, 0.0, False, near=20 if behind else 6)
        if not behind:
            sc.limb([b(0, -2.6, 7.4), l], "cloth", 2, 1, near=5)
            hand(sc, l, near=6.5, dark=1)
        if behind:  # the bow hangs in his right hand
            r = b(4.2 + k * 0.6, {"up": 5.4, "back": 4.2}[view], 5.2)
        sc.limb([b(0, 2.8, 7.4), b(-0.4 if not behind else 1.4, 3.6, 5.6), r], "cloth", 2, near=9 if behind else 6)
        hand(sc, r, near=21 if behind else 7)
    fig = sc.fig()
    fig.tip = getattr(sc, "tip", None)
    return fig


AIMS = {"back": (20, 45, 70), "up": (90,), "front": (-20, -45, -70), "down": (-90,)}
WIDE = ((-1.6, 0), (1.8, 0))
AWAY = ((1.2, 0), (-1.4, 0))


def view(v):
    c = {"idle": [draw(v), draw(v, bob=-1, t=0.25)]}
    c["walk"] = [draw(v, feet=(stride(i / 8), stride(i / 8 + 0.5)), bob=BOB[i], t=i / 8) for i in range(8)]
    tips = []
    for i, deg in enumerate(AIMS[v]):
        s = lambda pull, arrow, kick=0.0, lean=0.0, **k: draw(v, AWAY if v == "back" else WIDE, lean=lean, shot=(deg, pull, arrow, kick), **k)
        c["wind@%d" % i] = [s(1.0, True, 0.6, -0.6)]
        c["hit@%d" % i] = [s(-0.15, False, 0.0, 0.4), s(0.1, False, 0.6, 0.6), s(0.0, False, 0.3)]
        c["rest@%d" % i] = [s(0.15, True), s(0.55, True)]
        c["hold@%d" % i] = [s(0.85, True)]
        tips.append(c["hold@%d" % i][0].tip)
    return {"clips": c, "tip": tips[len(tips) // 2], "aims": tips, "turns": list(AIMS[v])}


# lying on its back, the hood to the left; the bow beside it goes out
LYING = [
    ".AA..............",
    "AcddA....AA......",
    "bccd0AAAAccA.UU..",
    "bcc0i0dccbbdUvwU.",
    "abb000mdccmbUvwxU",
    "aaabbbbbaabbUUvwU",
]


def side():
    him = humans.soldier("cloth", "gold", humans.patches((0, -1, humans.HOOD, "iron", "cloth", "cyan")), leg="leather",
                         front=humans.lightbow("cyan"), back=humans.cape("cloth", 7, 8, 5, 9))

    def stand(d, head, feet, h, h2, at, deg, t):
        p = rig.Pose(d=d, head=head, feet=feet, hand=h, hand2=h2, t=t)
        p.kw["bow"] = (at[0], at[1], math.radians(deg), 0.0, False, 6)
        return old("archer", him.draw(p), 20, None)
    a = stand((-1, 0), (-1, 0), ((5, 0), (10, 0)), (5, 11), (14, 8), (15, 8), -35, 0.1)
    b = stand((-2, 1), (-1, 1), ((6, 0), (12, 0)), (3, 10), (14, 6), (17, 6), -70, 0.3)
    c = fallen(b, (0, 0), -32, (0, 0))
    d = fallen(b, (1, 0), -62, (1, 0))
    drop = lambda f: f
    out = [a, b, drop(c), drop(d)]
    for i in range(3):
        f = Fig()
        f.g(-9, -5, LYING, *RAMPS_)
        if i == 0:
            f.shift(0, -1)
        glow = (4, 3, 1)[i]
        for j, x in enumerate(range(3, 12)):  # the bow on the ground
            f.dot("cyan", max(1, glow - (j in (0, 8))), (x, 1 - (2 <= j <= 6) * 0))
        if i == 2:
            f.px = {q: (("cyan", 1) if c_[0] == "cyan" else c_) if isinstance(c_, tuple) else c_ for q, c_ in f.px.items()}
        out.append(f)
    return {"clips": {"death": out}, "cell": 41, "foot": 28}


def views():
    return {"side": side(), **{v: view(v) for v in ("back", "front", "up", "down")}}
