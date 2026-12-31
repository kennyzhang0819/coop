"""Machines and stones: parts of flat plates and turned bodies, drawn at the size they have in the game. A plate is one tone of
its material by the way it faces, `skin` paints what is on it in the part's own pixels, and `Part.line` puts lines and lights
one pixel wide on top. No smooth shading: six tones, like everything else."""
import math
import numpy as np
from space import *

LIGHT = np.array([0.42, 0.40, 0.82])  # right on the picture, toward us, up
LIGHT /= np.linalg.norm(LIGHT)
SUB = [(-0.3, -0.3), (0.3, -0.3), (0.0, 0.0), (-0.3, 0.3), (0.3, 0.3)]


class Turn:
    """Unit space to the picture's (right, far, up), with a part's own turn before: `yaw` left about the upright through
    `about`, `pitch` up about the level axis through it."""

    def __init__(self, way, yaw=0.0, pitch=0.0, about=(0, 0, 0), move=(0, 0, 0)):
        self.way, self.o, self.m = way, np.array(about, float), np.array(move, float)
        a, b = math.radians(yaw), math.radians(pitch)
        ry = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])  # f, s (s to the right hand)
        rp = np.array([[math.cos(b), 0, -math.sin(b)], [0, 1, 0], [math.sin(b), 0, math.cos(b)]])
        self.r = ry @ rp
        w = np.array([[way.c, way.n, 0], [way.n, -way.c, 0], [0, 0, 1]])
        self.w = w

    def point(self, p):
        q = self.w @ (self.r @ (np.array(p, float) - self.o) + self.o + self.m)
        return q  # right, far, up

    def flat(self, p):
        q = self.point(p)
        return q[0], -q[2] - q[1] * self.way.slope

    def way_of(self, n):
        return self.w @ (self.r @ np.array(n, float))


def shade(n, lo=1, hi=5):
    """The tone of a plate by where it faces (right, far, up)."""
    d = float(np.dot(np.array([n[0], -n[1], n[2]]), LIGHT))
    return max(lo, min(hi, lo + (hi - lo) * (0.20 + 0.68 * d)))


class Part:
    """Plates that hide one another. `turn`: where they are."""

    def __init__(self, turn):
        self.turn, self.plates = turn, []
        self.px, self.near, self.at = {}, {}, {}

    def plate(self, pts, skin, normal=None, both=False):
        """`pts`: corners in order. `skin`: a ramp's name, (ramp, tone to add) or a function (f, s, z, tone) -> (ramp, step) or None."""
        P = [np.array(p, float) for p in pts]
        n = np.zeros(3)
        for a, b in zip(P, P[1:] + P[:1]):
            n += np.cross(a, b)
        # corners may run either way round: the outside is away from the part's own middle
        self.plates.append([P, n / (np.linalg.norm(n) or 1), skin, normal, both])
        return self

    def prism(self, prof, s0, s1, skin, caps=None, inset=0.0):
        """A side outline [(f, z)] pulled from s0 to s1. `caps`: the skin of the two flat ends."""
        n = len(prof)
        mid = np.array([sum(p[0] for p in prof) / n, (s0 + s1) / 2, sum(p[1] for p in prof) / n])
        for i in range(n):
            (a, b), (c, d) = prof[i], prof[(i + 1) % n]
            self._out([(a, s0, b), (c, s0, d), (c, s1, d), (a, s1, b)], skin, mid)
        for s in (s0, s1):
            self._out([(f, s, z) for f, z in prof], caps or skin, mid)
        return self

    def block(self, f0, f1, s0, s1, z0, z1, skin, cut=0.0, cap=None):
        """A box, its upright corners cut off by `cut`; `cap` is the skin of its top."""
        c = cut
        ring = [(f0 + c, s0), (f1 - c, s0), (f1, s0 + c), (f1, s1 - c), (f1 - c, s1), (f0 + c, s1), (f0, s1 - c), (f0, s0 + c)] if c else [(f0, s0), (f1, s0), (f1, s1), (f0, s1)]
        return self.loft([(z0, ring), (z1, ring)], skin, cap)

    def loft(self, rings, skin, cap=None):
        """Outlines [(z, [(f, s)])] with as many corners each, joined upward."""
        al = [(f, s, z) for z, r in rings for f, s in r]
        mid = np.mean(np.array(al, float), axis=0)
        for (z, r), (y, q) in zip(rings, rings[1:]):
            for i in range(len(r)):
                j = (i + 1) % len(r)
                self._out([(*r[i], z), (*r[j], z), (*q[j], y), (*q[i], y)], skin, mid)
        self._out([(*p, rings[-1][0]) for p in rings[-1][1]], cap or skin, mid)
        self._out([(*p, rings[0][0]) for p in rings[0][1]], skin, mid)
        return self

    def tube(self, a, b, radii, skin, sides=12, ends=True):
        """A turned body from a to b: [(share of the way, radius)]."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        u = np.cross(d, [0, 0, 1.0])
        u = u / np.linalg.norm(u) if np.linalg.norm(u) > 0.01 else np.array([1.0, 0, 0])
        v = np.cross(u, d)
        v /= np.linalg.norm(v)
        ring = lambda k, r: [a + d * k + r * (math.cos(t) * u + math.sin(t) * v) for t in (2 * math.pi * (i + 0.5) / sides for i in range(sides))]
        for (k, r), (m, q) in zip(radii, radii[1:]):
            A, B = ring(k, r), ring(m, q)
            mid = a + d * (k + m) / 2
            for i in range(sides):
                j = (i + 1) % sides
                self._out([A[i], A[j], B[j], B[i]], skin, mid)
        if ends:
            k, r = radii[0]
            self._out(ring(k, r), skin, a + d * (k + 0.1))
            k, r = radii[-1]
            self._out(ring(k, r), skin, a + d * (k - 0.1))
        return self

    def hull(self, stations, skin, corners=8, square=0.8):
        """A body along f: [(f, middle z, half width, half height)], its sections boxes with rounded corners."""
        def ring(f, z, w, h):
            out = []
            for i in range(corners):
                a = 2 * math.pi * (i + 0.5) / corners
                c, s = math.cos(a), math.sin(a)
                out.append((f, math.copysign(abs(c) ** square, c) * w, z + math.copysign(abs(s) ** square, s) * h))
            return out
        for a, b in zip(stations, stations[1:]):
            A, B = ring(*a), ring(*b)
            mid = np.array([(a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2])
            for i in range(corners):
                j = (i + 1) % corners
                self._out([A[i], A[j], B[j], B[i]], skin, mid)
        self._out(ring(*stations[0]), skin, np.array([stations[0][0] + 0.1, 0, stations[0][1]]))
        self._out(ring(*stations[-1]), skin, np.array([stations[-1][0] - 0.1, 0, stations[-1][1]]))
        return self

    def sheet(self, pts, thick, skin):
        """A flat piece (corners in space) as thick as `thick`, both faces and its edge."""
        P = [np.array(p, float) for p in pts]
        n = np.cross(P[1] - P[0], P[2] - P[0])
        n = n / np.linalg.norm(n) * thick / 2
        mid = sum(P) / len(P)
        self._out([p + n for p in P], skin, mid)
        self._out([p - n for p in P], skin, mid)
        for a, b in zip(P, P[1:] + P[:1]):
            self._out([a + n, b + n, b - n, a - n], skin, mid)
        return self

    def _out(self, pts, skin, mid):
        self.plate(pts, skin)
        P, n, *_ = self.plates[-1]
        if np.dot(n, np.mean(P, axis=0) - mid) < 0:
            self.plates[-1][1] = -n
            self.plates[-1][0] = P[::-1]

    def draw(self):
        """Works out the pixels: every plate that faces us, the nearest wins, each pixel by the vote of its corners."""
        votes = {}
        k = self.turn.way.slope
        inv = np.linalg.inv(self.turn.r)
        winv = np.linalg.inv(self.turn.w)
        best = {}
        for i, (P, n, skin, _, both) in enumerate(self.plates):
            q = [self.turn.point(p) for p in P]
            m = self.turn.way_of(n)
            face = m[1] * -1.0 + m[2] * k
            if face <= 0.001 and not both:
                continue
            X = np.array([v[0] for v in q])
            Y = np.array([-v[2] - v[1] * k for v in q])
            x0, x1, y0, y1 = math.floor(X.min() - 1), math.ceil(X.max() + 1), math.floor(Y.min() - 1), math.ceil(Y.max() + 1)
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            c = np.dot(m, q[0])
            tone = shade(m if face > 0 else -m)
            for s, (dx, dy) in enumerate(SUB):
                px, py = gx + dx, gy + dy
                inside = np.ones(px.shape, bool)
                area = 0.0
                for j in range(len(q)):
                    area += X[j] * Y[(j + 1) % len(q)] - X[(j + 1) % len(q)] * Y[j]
                for j in range(len(q)):
                    ax, ay, bx, by = X[j], Y[j], X[(j + 1) % len(q)], Y[(j + 1) % len(q)]
                    inside &= ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) * (1 if area > 0 else -1) >= -1e-6
                if not inside.any():
                    continue
                # on the plate: m0 x + m1 far + m2 up = c, and up = -y - far k
                den = m[1] - m[2] * k
                if abs(den) < 1e-6:
                    continue
                far = (c - m[0] * px + m[2] * py) / den
                for yy, xx in zip(*np.nonzero(inside)):
                    key = (int(gx[yy, xx]), int(gy[yy, xx]), s)
                    nr = -far[yy, xx]
                    if key not in best or nr > best[key][0] + 1e-6:
                        best[key] = (nr, i, px[yy, xx], py[yy, xx], tone)
        for (x, y, s), (nr, i, u, v, tone) in best.items():
            skin = self.plates[i][2]
            up = -v + nr * k
            p = inv @ (winv @ np.array([u, -nr, up]) - self.turn.o - self.turn.m) + self.turn.o
            if callable(skin):
                c = skin(p[0], p[1], p[2], tone)
            elif isinstance(skin, tuple):
                c = (skin[0], tone + skin[1])
            else:
                c = (skin, tone)
            votes.setdefault((x, y), []).append((c, nr, i))
        for q, vs in votes.items():
            if len(vs) < 3:
                continue
            count = {}
            for c, nr, i in vs:
                c = (c[0], max(0, min(5, round(c[1])))) if isinstance(c, tuple) else c
                count[c] = count.get(c, 0) + 1
            top = max(count, key=lambda c: (count[c], str(c)))
            if top is None:
                continue
            self.px[q] = top
            self.near[q] = max(nr for _, nr, _ in vs)
            self.at[q] = max(vs, key=lambda w: w[1])[2]
        return self

    # --- on top, pixel by pixel ---
    def seen(self, p, slack=1.3):
        q = self.turn.point(p)
        x, y = math.floor(q[0] + 0.5), math.floor(-q[2] - q[1] * self.turn.way.slope + 0.5)
        return (x, y) if (x, y) in self.px and -q[1] > self.near[x, y] - slack else None

    def line(self, pts, ramp, step, slack=1.3):
        """A line one pixel wide through places of the part, where they are not hidden. `step` may be 'up' or 'down' the tone there."""
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a, float), np.array(b, float)
            n = int(np.linalg.norm(b - a) * 1.6) + 1
            for i in range(n + 1):
                q = self.seen(a + (b - a) * i / n, slack)
                if q:
                    self._mark(q, ramp, step, (a, b))
        return self

    def _mark(self, q, ramp, step, key=None):
        if isinstance(step, str):
            c = self.px[q]
            if isinstance(c, tuple) and self.done.get(q) != id(self):
                self.px[q] = (ramp or c[0], max(1, min(5, c[1] + (1 if step == "up" else -1))))
                self.done[q] = id(self)
        else:
            self.px[q] = (ramp, step)

    done = {}

    def dots(self, ramp, step, *pts, slack=1.3):
        self.done = {}
        for p in pts:
            q = self.seen(p, slack)
            if q:
                self._mark(q, ramp, step)
        return self

    def edges(self, down=True):
        """Where a plate ends over a darker one, light catches its edge."""
        was = dict(self.px)
        for (x, y), c in was.items():
            if not isinstance(c, tuple) or not 1 < c[1] < 5:
                continue
            d = was.get((x, y + 1))
            if d and self.at[x, y] != self.at[x, y + 1] and isinstance(d, tuple) and d[1] < c[1]:
                self.px[x, y] = (c[0], c[1] + 1)
        return self

    def lay(self, f, rim=True):
        f.paint(self.px, rim)
