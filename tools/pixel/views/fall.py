"""What a death is made of: the old frames taken apart, burnt, tilted and strewn. A figure's (0, 0) is the ground under it."""
import functools, json
from space import *
from PIL import Image
import humans, beasts, machines, plants, zombie_brush  # noqa: their ramps

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
KINDS = json.load(open(os.path.join(ROOT, "art", "kinds.json")))
FIRST = ("mech", "mech_dark", "cloth", "leather", "skin", "gold", "cyan", "bone", "red")


@functools.lru_cache(None)
def _tones():
    out = {core.rgb(INK): INK, core.rgb(WHITE): WHITE}
    for r in FIRST + tuple(RAMPS):
        for i, h in enumerate(RAMPS[r]):
            out.setdefault(core.rgb(h), (r, i))
    return out


@functools.lru_cache(None)
def _was(kind, frame):
    i = KINDS[kind]
    c = i["cell"]
    im = Image.open(f"{ROOT}/art/kinds/{kind}_sheet.png").convert("RGBA")
    a = i["anims"]["idle"][0]
    foot = im.crop((a * c, 0, a * c + c, c)).getbbox()[3] - 2  # the row over its outline
    f = im.crop((frame * c, 0, frame * c + c, c))
    return {(x - c // 2, y - foot): _tones().get(p, "#%02x%02x%02x" % p[:3]) for y in range(c) for x in range(c) for p in (f.getpixel((x, y)),) if p[3] > 127}


def was(kind, frame=0, clip=None):
    """An old frame, its lines and all. `frame` counts from the start of `clip`."""
    return dict(_was(kind, frame + (KINDS[kind]["anims"][clip][0] if clip else 0)))


def part(px, where):
    return {q: c for q, c in px.items() if where(*q)}


def shift(px, dx, dy):
    return {(x + round(dx), y + round(dy)): c for (x, y), c in px.items()}


def tilt(px, about, deg, d=(0, 0)):
    """Turned about a place and moved. The quarters are exact, the rest by coverage."""
    t = Tool.__new__(Tool)
    t.px, t.grip, t.eye = px, about, ()
    return t.turned((about[0] + d[0], about[1] + d[1]), deg)


def rest_on(px, deep=0):
    """Put down: the lowest pixel lies `deep` under the ground line."""
    return shift(px, 0, 1 + deep - max(y for _, y in px))


def squash(px, k, foot=0):
    """Lower by `k`, the rows nearest to each other folded."""
    out = {}
    for (x, y), c in sorted(px.items(), key=lambda q: q[0][1]):
        out[x, round((y - foot) * k) + foot] = c
    return out


def char(px, k, ramp="mech_dark"):
    """Burnt: `k` steps darker, and from the second on all of it soot."""
    def one(c):
        if not isinstance(c, tuple):
            return c
        r, s = c
        if k >= 2 and s:
            return (ramp, max(1, min(3, s - k + 1)))
        return (r, max(min(1, s), s - k))
    return {q: one(c) for q, c in px.items()} if k else px


def pale(px, k=1):
    """Struck: lighter for one frame."""
    return {q: (c[0], min(5, c[1] + k)) if isinstance(c, tuple) and c[1] else c for q, c in px.items()}


def stamp(f, px, rim=False):
    f.paint(dict(px), rim)
    return f


FLAME = ("fire",)


def blaze(f, at, wide, high, seed, ramp="fire"):
    """Flames standing on a place: tongues with a hot heart, never one smooth ball."""
    if wide < 1:
        return
    n = max(2, round(wide / 2.2))
    cells = {}
    for i in range(n):
        u = (i + 0.5) / n * 2 - 1
        h = high * (1 - u * u * 0.8) * (0.55 + 0.6 * rnd(i, seed, 5))
        x0 = at[0] + u * wide
        lean = (rnd(i, seed, 9) - 0.5) * 3
        for j in range(int(h) + 1):
            k = j / max(1, h)
            w = (1.9 if high > 6 else 1.1) * (1 - k) + 0.3
            for x in range(math.floor(x0 + lean * k * k - w + 0.5), math.floor(x0 + lean * k * k + w + 0.5)):
                s = round(5 - 3.2 * k - abs(x - x0) * 0.5)
                q = (x, round(at[1]) - j)
                cells[q] = (ramp, max(cells.get(q, (0, 1))[1], max(1, s)))
    f.paint(cells, False)


def embers(f, at, i, n, speed, ramp="fire", ground=0):
    """Bits thrown out: up, over and down again; `i` is the frame."""
    for j in range(n):
        a = math.radians(200 + 140 * rnd(j, 3, 1))
        v = speed * (0.5 + 0.7 * rnd(j, 4, 2))
        t = i * 0.8 + 0.4
        x, y = at[0] + math.cos(a) * v * t, at[1] + math.sin(a) * v * t + 1.5 * t * t
        if y >= ground:
            x, y = at[0] + math.cos(a) * v * 2.6 + j % 3 - 1, ground
            if i > 5 and j % 2:
                continue
        x, y = round(x), round(y)
        s = max(1, 4 - i // 2)
        f.paint({(x, y): (ramp, s), **({(x + 1, y): (ramp, max(1, s - 1))} if j % 2 else {})}, False)


def smoke(f, at, r, seed, ramp="smoke", tone=2):
    for i in range(4):
        a = 2 * math.pi * (i + rnd(seed, i, 3)) / 4
        f.ball(at[0] + math.cos(a) * r * 0.6, at[1] + math.sin(a) * r * 0.4, r * 0.6, r * 0.5, ramp, lo=1, hi=tone + 1, rim=False)
