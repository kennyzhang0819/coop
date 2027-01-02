"""The Long Hunger breathes, and its horns never lie quite still; when it is chosen it opens once, as wide as it can, and something goes in."""
import math

import numpy as np
from mathutils import Matrix, Vector

from model import ease, settle, wave


def fold(m, p, how):
    """Lays the horns: how(i) is 0 folded to 1 open, over 1 a little further."""
    for i, (names, shut, wide) in enumerate(m.fold):
        k = how(i)
        before = None
        for n, a, b in zip(names, shut, wide):
            a, b = Vector(a), Vector(b)
            turn = b.rotation_difference(a)
            # the whole way is turned through, or past the end by as much as k says
            ax, an = turn.to_axis_angle()
            R = Matrix.Rotation(an * (1 - k), 3, ax) if an > 1e-4 else Matrix.Identity(3)
            p.r[n] = R if before is None else before.transposed() @ R
            before = R


def stand(m, p):
    """Feet stay where they are, whatever the body does."""
    for hip, knee, foot, at, q in m.legs:
        p.reach(hip, knee, foot, at, (0.15, 0.55 * q, 1.0))
        p.put(foot, at, Matrix.Identity(3))


def drip(m, p, s, loop, slow=1.0):
    """A thread grows, lets its drop go, and springs back. s: seconds, over a clip of `loop` seconds."""
    for i, (_, long) in enumerate(m.drips):
        turns = (2, 1, 2, 1, 2, 3)[i]
        t = (s / loop * turns + (0.10, 0.55, 0.42, 0.05, 0.77, 0.30)[i]) % 1.0
        z = ease(t, (0, 0.35), (0.62, 1.0, "in"), (0.66, 1.12), (0.72, 0.45, "out"), (0.80, 0.33), (1, 0.35))
        p.size(f"drip{i}", (1, 1, z))
        R, at = p.world(f"drip{i}")
        fall = (t - 0.66) * loop / turns
        end = at - Vector((0, 0, long * (z if fall < 0 else 1.12)))
        if fall > 0:
            end.z -= 2.2 * fall * fall
        on = ease(t, (0.10, 0), (0.55, 1)) if fall < 0 else (1.0 if end.z > 0.01 else 0.001)
        p.put(f"drop{i}", end if on > 0.001 else at)
        p.size(f"drop{i}", max(0.001, on))


def rest(m, p, b, open_=0.0, rise=0.0, tilt=0.0, side=0.0):
    """b: the breath, -1 to 1."""
    p.move("body", -0.010 * b, 0, 0.012 * b + rise)
    p.turn("body", y=5.5 - 0.7 * b + tilt, z=side)
    p.size("lip", 1 + 0.010 * b + 0.045 * open_)
    for k in range(4):
        p.size(f"ring{k}", 1 + 0.012 * b * (k + 1) + 0.05 * open_)
    for i in range(24):
        p.size(f"bit{i}", 0.001)


def clips(m):
    n = len(m.fold)

    def idle(p, t):
        s = t * 8.0
        b = wave(t, 2)
        rest(m, p, b, side=1.2 * wave(t, 1, 0.1))
        loose = ease(s, (4.6, 0), (5.1, 1), (5.6, 1), (7.2, 0))

        def how(i):
            once = ease(s - 0.07 * i, (4.5, 0), (4.85, 1, "out"), (5.15, 1), (5.6, 0, "in"))      # each lifts and lies down again, one after the other
            return 0.045 + 0.030 * b + 0.018 * math.sin(2 * math.pi * (t * 3 + i * 5 / n)) + 0.16 * once + 0.010 * loose
        fold(m, p, how)
        p.size("ember", 1 + 0.10 * b + 0.05 * wave(t, 7) + 0.04 * wave(t, 11, 0.3) + 0.12 * loose)
        stand(m, p)
        drip(m, p, s, 8.0)

    def look(p, t):
        """Turns to one side and to the other, as if it smelled something; the horns stand off a little toward it."""
        s = t * 4.8
        way = ease(s, (0.1, 0), (0.9, 1, "out"), (1.9, 1), (2.7, -0.8), (3.5, -0.8), (4.6, 0))
        off = ease(s, (0.5, 0), (1.0, 1), (3.5, 1), (4.3, 0))
        sniff = math.sin(s * 9) * ease(s, (0.9, 0), (1.1, 1), (1.7, 1), (1.95, 0), (2.7, 0), (2.9, 1), (3.3, 1), (3.5, 0))
        rest(m, p, 0.6 * sniff, side=17 * way, tilt=-3 * off, rise=0.015 * off)
        fold(m, p, lambda i: 0.045 + 0.018 * math.sin(2 * math.pi * i * 5 / n) + off * (0.15 + 0.12 * way * math.sin(2 * math.pi * (i + 0.5) / n)) + 0.022 * sniff)
        p.size("ember", 1 + 0.25 * off + 0.08 * sniff)
        stand(m, p)
        drip(m, p, s, 4.8)

    rnd = np.random.default_rng(5)
    bits = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.62, 1.00), rnd.uniform(0.42, 1.12), rnd.uniform(1.2, 2.4), rnd.uniform(-400, 400, 3)) for _ in range(24)]

    def chosen(p, t):
        s = t * 2.8
        o = ease(s, (0.0, 0), (0.14, -0.06), (0.52, 1.07, "out"), (0.75, 1.0), (1.72, 1.0), (2.10, -0.03, "in"), (2.3, 0.0))
        up = ease(s, (0, 0), (0.14, -0.25), (0.55, 1, "out"), (1.75, 1), (2.15, -0.15), (2.7, 0))
        gulp = ease(s, (1.95, 0), (2.10, 1), (2.45, 0))
        rest(m, p, 0.0, max(0, o), rise=0.125 * up - 0.02 * gulp, tilt=-14 * up + 3 * gulp + 1.2 * math.sin(s * 34) * ease(s, (0.5, 0), (0.7, 1), (1.6, 1), (1.8, 0)) * 0.5)
        for k in range(4):      # it swallows, ring after ring
            run = sum(math.exp(-((s - a - 0.07 * k) / 0.07) ** 2) for a in (0.95, 1.30, 1.65))
            p.size(f"ring{k}", 1 + 0.05 * max(0, o) - 0.10 * run)
        fold(m, p, lambda i: 0.045 + 0.018 * math.sin(2 * math.pi * i * 5 / n) * (1 - abs(min(1, o))) + 0.94 * ease(s - 0.006 * (i * 7 % n), (0.0, 0), (0.14, -0.05), (0.50, 1.08, "out"), (0.75, 1.0), (1.70, 1.0), (2.05, -0.02, "in"), (2.25, 0)) + 0.02 * math.sin(s * 21 + i * 2.4) * max(0, min(1, o)))
        p.size("ember", 1 + 0.9 * max(0, o) + 0.10 * math.sin(s * 27) * max(0, o))
        stand(m, p)
        drip(m, p, s, 2.8)
        R, c = p.world("lip")
        for i, (a, start, when, spin, turn) in enumerate(bits):
            u = (s - when) / 0.62
            if not 0 < u < 1:
                continue
            k = u * u * (1.6 - 0.6 * u)
            rho = (start * (1 - k) ** 0.8 * 1.15 + 0.05)
            ang = a + spin * k * 1.6
            x = 0.62 * (1 - k) + 0.10 - 0.95 * max(0, k - 0.45) / 0.55
            p.put(f"bit{i}", c + R @ Vector((x, rho * math.sin(ang), rho * math.cos(ang))))
            p.turn(f"bit{i}", x=turn[0] * u, y=turn[1] * u, z=turn[2] * u)
            p.size(f"bit{i}", ease(u, (0, 0.001), (0.15, 1), (0.85, 1), (1, 0.2)))

    m.clip("idle", 8.0, idle, True)
    m.clip("look", 4.8, look)
    m.clip("chosen", 2.8, chosen)
