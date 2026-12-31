"""What the people on two legs share in every view: how they step, their boots and hands, the old side figure to fall over."""
import math
from space import *
import resize, sizes

BOB = (0, 0, 1, 1, 0, 0, 1, 1)


def stride(k, step=2.7, lift=1.9):
    """One foot at `k` of the walk: how far ahead, how high."""
    k %= 1.0
    if k < 0.5:
        return step * (1 - 4 * k), 0.0
    q = (k - 0.5) * 2
    return step * (2 * q - 1), lift * math.sin(math.pi * q)


def boot(sc, f, s, z, ramp="leather", w=3, near=0.0, dark=0):
    """A boot of `w` pixels, its toe where the unit faces; seen end on it is as wide but shorter."""
    x, y = sc.way.at(f, s, 0)
    x, y = math.floor(x - (w - 1) / 2.0 + 0.5), math.floor(y + 0.5) - round(z)
    c, n = sc.way.c, sc.way.n
    cells = {}
    toe = 1 if c > 0.4 else 0
    for i in range(w):
        cells[x + i, y - 1] = (ramp, max(1, (2 if i == 0 else 3 if n > 0.3 else 3 - (i == w - 1)) - dark))
    for i in range(w + toe):
        cells[x + i, y] = (ramp, max(1, (2 if i == 0 else 4 if i == w + toe - 1 and n < 0.9 else 3) - dark))
    if n > 0.3:  # we see the heel
        for i in range(w):
            cells[x + i, y - 2] = (ramp, max(1, (1 if i == 0 else 2) - dark))
    sc.add(sc.way.far(f, s) - near, lambda g: g.paint(cells))


def hand(sc, at, ramp="skin", near=0.0, dark=0):
    x, y = (math.floor(v + 0.5) for v in sc.way.at(*at))
    cells = {(x, y): (ramp, 4 - dark), (x + 1, y): (ramp, 4 - dark), (x, y + 1): (ramp, 2 - dark), (x + 1, y + 1): (ramp, 3 - dark)}
    sc.add(sc.way.far(at[0], at[1]) - near, lambda g: g.paint(cells))


def old(kind, fig, n, foot):
    """A figure of the old rig at the size it has in the game, its ground at (0, 0). n: its canvas there, foot: its ground row."""
    k = sizes.size(kind)
    g = resize.Sizer(k, sizes.PART.get(kind, 1)).fig(fig) if k != 1 else fig
    m = round(n * k)
    row = max(y for _, y in g.px) if foot is None else foot
    out = Fig()
    out.paint({(x - m // 2, y - row): c for (x, y), c in g.px.items()}, False)
    dress = core.HUMAN_DRESS
    out._px = core.Px(out, {q: (dress.get(c[0], c[0]), c[1]) if isinstance(c, tuple) else c for q, c in out.px.items()})
    return out
