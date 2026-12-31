"""What beasts share in every view: bodies of melted ovals, legs that find their knees, paws, tails, spines of bone."""
from space import *
from beasts import mass, along, spike, ik, furry, hide, scaly, banded, tube, BONE


class Body:
    """A beast's frame: `at(f, s, z)` moves and pitches with the trunk; feet stay where they are put."""

    def __init__(self, way, d=(0, 0), pitch=0.0, about=(0, 0), roll=0.0):
        self.way, self.sc = way, Scene(way)
        self.d, self.about = d, about
        a = math.radians(pitch)
        self.c, self.s = math.cos(a), math.sin(a)

    def at(self, f, s=0.0, z=0.0):
        """d: (forward, up); pitch up lifts what is ahead of `about`."""
        u, w = f - self.about[0], z - self.about[1]
        return self.about[0] + u * self.c - w * self.s + self.d[0], s, self.about[1] + u * self.s + w * self.c + self.d[1]

    def far(self, p):
        return self.way.far(p[0], p[1])

    def mass(self, blobs, ramp, tex=None, near=0.0, rim=True, bias=0.0, hi=4, lo=1, side=0.16, org=None):
        """Ovals (f, s, z, rf, rs, rz) melted into one."""
        out, far = [], 0.0
        for f, s, z, rf, rs, rz in blobs:
            p = self.at(f, s, z)
            x, y = self.way.at(*p)
            out.append((x, y, self.way.wide(rf, rs), math.hypot(rz, self.way.deep(rf, rs) * self.way.slope * 0.9)))
            far += self.far(p) / len(blobs)
        o = self.way.at(*self.at(0, 0, 0))
        o = org or (round(o[0]), round(o[1]))
        self.sc.add(far - near, lambda g: mass(g, out, ramp, tex, lo, hi, rim, bias, o, side))

    def tube(self, pts, radii, ramp, tex=None, dark=0, near=0.0, hi=4, moves=True):
        q = [self.at(*p) if moves else p for p in pts]
        xy = [self.way.at(*p) for p in q]
        far = sum(self.far(p) for p in q) / len(q)
        o = (round(xy[0][0]), round(xy[0][1]))
        self.sc.add(far - near, lambda g: tube(g, xy, radii, ramp, tex, dark, True, o, hi))

    def spike(self, base, tip, w, ramp=BONE, near=0.0, hi=5):
        a, b = self.at(*base), self.at(*tip)
        p, q = self.way.at(*a), self.way.at(*b)
        self.sc.add(self.far(a) - near, lambda g: spike(g, p, q, w, ramp, True, hi))

    def letters(self, p, rows, ramps, grip, near=0.0, eyes=(), turn=0):
        x, y = self.way.at(*self.at(*p))
        x, y = math.floor(x + 0.5), math.floor(y + 0.5)

        def draw(g):
            g.paint(turned(rows, ramps, grip, turn, (x, y), eyes) if turn else {(x + i - grip[0], y + j - grip[1]): c for (i, j), c in keyed(rows, ramps).items()})
            if not turn:
                for i, j, name in eyes:
                    core.set_eye(g._px, x + i - grip[0], y + j - grip[1], name)
        self.sc.add(self.far(self.at(*p)) - near, draw)


def leg(b, hip, foot, l1, l2, bend, radii, ramp, tex=None, dark=0, near=0.0, claw=BONE, paw=2):
    """`hip` moves with the trunk, `foot` (f, s, z) stands on the ground. The knee is found in the plane of its stride."""
    h = b.at(*hip)
    k = ik((h[0], -h[2]), (foot[0], -foot[2] - 1.0), l1, l2, bend)
    knee = (k[0], (h[1] + foot[1]) / 2, -k[1])
    pts = [b.way.at(*p) for p in (h, knee, (foot[0], foot[1], foot[2] + 1.0))]
    far = (b.far(h) + b.far(foot)) / 2
    o = (round(pts[0][0]), round(pts[0][1]))
    x, y = b.way.at(*foot)
    x, y = math.floor(x + 0.5), math.floor(y + 0.5)

    def draw(g):
        tube(g, pts, radii, ramp, tex, dark, True, o)
        w, n = b.way.c, b.way.n
        if paw == 2:
            if n > 0.3:  # the heel is what we see
                g.paint({(x - 1, y): (ramp, 2 - (dark > 0)), (x, y): (ramp, 3 - dark)})
                if w > 0.4:
                    g.dot(claw, 3 - dark, (x + 1, y))
            elif n < -0.3:
                g.paint({(x - 1, y): (ramp, 3 - dark), (x, y): (ramp, 4 - dark)})
                g.dot(claw, 4 - dark, *(((x - 1, y + 1), (x, y + 1)) if w < 0.4 else ((x, y + 1), (x + 1, y))))
    b.sc.add(far - near, draw)
