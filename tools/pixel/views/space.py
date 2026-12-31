"""Where things are when a unit does not stand sideways. A pose is written once, in the unit's own space: f forward, s to
its right hand, z up, in art pixels. A `Way` turns that to a view and gives a place on the picture; parts are then drawn
there with the old brushes (../rich), far ones first. See docs/art-views.md."""
import math, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rich"))
sys.dont_write_bytecode = True
import core
from core import Fig, Tool, INK, WHITE, RAMPS, keyed, rnd

SLOPE = 0.5  # how far up the picture a thing goes that is one pixel farther away
# degrees a unit faces in each view: 0 right, 90 away from us
FACING = {"side": 0, "back": 45, "up": 90, "front": -45, "down": -90}


class Way:
    def __init__(self, deg, slope=SLOPE):
        self.deg, self.slope = deg, slope
        a = math.radians(deg)
        self.c, self.n = math.cos(a), math.sin(a)

    def at(self, f, s=0.0, z=0.0):
        """Place on the picture, from the middle of the ground under the unit; y goes down."""
        return f * self.c + s * self.n, -z - self.far(f, s) * self.slope

    def far(self, f, s=0.0):
        return f * self.n - s * self.c

    def wide(self, rf, rs):
        """Half the width of an oval on the ground."""
        return math.hypot(rf * self.c, rs * self.n)

    def deep(self, rf, rs):
        return math.hypot(rf * self.n, rs * self.c)


class Scene:
    """Parts with their distance; `fig` draws the farthest first."""

    def __init__(self, way):
        self.way, self.parts = way, []

    def add(self, far, draw):
        self.parts.append((-far, len(self.parts), draw))

    def fig(self, f=None):
        f = f or Fig()
        for _, _, draw in sorted(self.parts, key=lambda p: p[:2]):
            draw(f)
        return f

    # --- parts ---
    def patch(self, at, rows, *ramps, grip=(0, 0), near=0.0, rim=True):
        """Letters with their pixel `grip` on a place (f, s, z)."""
        x, y = self.way.at(*at)
        x, y = math.floor(x + 0.5) - grip[0], math.floor(y + 0.5) - grip[1]
        self.add(self.way.far(at[0], at[1]) - near, lambda f: f.g(x, y, rows, *ramps, rim=rim))

    def limb(self, pts, ramp, w=2, dark=0, near=0.0, rim=True):
        q = [self.way.at(*p) for p in pts]
        far = sum(self.way.far(p[0], p[1]) for p in pts) / len(pts)
        self.add(far - near, lambda f: f.limb(q, ramp, w, dark, rim))

    def dots(self, at, cells, near=0.0, rim=False):
        x, y = (math.floor(v + 0.5) for v in self.way.at(*at))
        self.add(self.way.far(at[0], at[1]) - near, lambda f: f.paint({(x + i, y + j): c for (i, j), c in cells.items()}, rim))


def turned(rows, ramps, grip, deg, hand=(0, 0), eye=()):
    return Tool(rows, list(ramps), grip, eye=eye).at(hand, deg)


def fallen(fig, pivot, deg, d=(0, 0)):
    """A finished figure tipped over about a point."""
    t = Tool.__new__(Tool)
    t.px, t.grip, t.eye = dict(fig.px), pivot, ()
    f = Fig()
    f.paint(t.turned((pivot[0] + d[0], pivot[1] + d[1]), deg), False)
    return f


def lines(a, b):
    n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 0.5))
    return [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]
