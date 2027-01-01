"""How the Snap Mine moves: a clockwork crab. It scuttles on three legs at a time while its key runs down; it screws itself into the
ground and lies there with open jaws."""
import math

from mathutils import Vector

from men import turn
from model import ease, settle, tear, wave

STRIDE = 1.1
DEEP = 0.215                     # how far down it sits when dug in
OPEN = 98                        # how wide its jaws then are


def clips(m, legs):
    def jaws(p, left, right=None):
        p.turn("jaw.L", x=-left).turn("jaw.R", x=left if right is None else right)

    def feet(p, at):
        for i, (_, _, c) in enumerate(legs):
            for s, q in (("L", 1), ("R", -1)):
                dx, dy, dz = at(i, q)
                p.reach(f"up{i}.{s}", f"low{i}.{s}", f"toe{i}.{s}", Vector((c[0] + dx, q * (c[1] + dy), c[2] + dz)), (0, 0.25 * q, 1))

    def still(i, q):
        return 0, 0, 0

    def look(p, yaw=0, up=0, blink=0):
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"eye.{s}", z=yaw + q * 4, y=-up)
            p.size(f"eye.{s}", (1, 1, 1 - 0.75 * blink))

    def up(p):
        """Above the ground: no heap."""
        p.size("dirt", 0.001).move("dirt", 0, 0, -0.3)

    def idle(p, t):
        """It ticks. The key goes round in clicks; the shells part a little as if to taste the air, and clack."""
        up(p)
        tick = (t * 12) % 1
        n = math.floor(t * 12) + ease(tick, (0, 0), (0.35, 1, "out"), (1, 1))
        p.turn("key", x=30 * n)
        p.move("body", 0, 0, 0.012 * wave(t, 2) + 0.006 * ease(tick, (0, 1), (0.4, 0)))
        part = ease(t, (0.52, 0), (0.60, 1), (0.66, 1), (0.685, 0, "in"), (0.72, 0.35, "out"), (0.745, 0, "in"))
        jaws(p, 20 * part)
        yaw = ease(t, (0.05, 0), (0.09, 30, "out"), (0.24, 30), (0.28, -28, "out"), (0.45, -28), (0.50, 0))
        look(p, yaw, 8 * part, ease(t, (0.34, 0), (0.355, 1), (0.37, 0)) + ease(t, (0.80, 0), (0.815, 1), (0.83, 0)))
        tap = max(0.0, math.sin(2 * math.pi * 6 * t)) * ease(t, (0.82, 0), (0.84, 1), (0.96, 1), (0.98, 0))
        feet(p, lambda i, q: (0, 0, 0.05 * tap) if (i, q) == (0, 1) else (0, 0, 0))

    def walk(p, t):
        up(p)
        stand = 0.48

        def step_(i, q):
            u = (t + (0.5 if (i % 2 == 0) == (q > 0) else 0.0)) % 1
            far = STRIDE * stand
            if u < stand:
                return far * (0.5 - u / stand), 0, 0
            k = (u - stand) / (1 - stand)
            return far * (-0.5 + ease(k, (0, 0), (1, 1))), 0.03 * math.sin(math.pi * k), 0.15 * math.sin(math.pi * k)
        p.move("body", 0, 0.018 * wave(t, 1), 0.015 + 0.020 * abs(wave(t, 1, 0.1)))
        p.turn("body", x=5 * wave(t, 1, 0.05), z=5 * wave(t, 1, 0.15), y=-3)
        jaws(p, 6 + 5 * wave(t, 2), 6 + 5 * wave(t, 2, 0.25))
        p.turn("key", x=360 * t)
        look(p, -3 * wave(t, 1), 6 + 5 * wave(t, 2, 0.2))
        feet(p, step_)

    def buried(p, breath=0.0, open_=1.0, heap=1.0, load=1.0):
        """As it lies in wait."""
        p.move("body", 0, 0, -DEEP)
        jaws(p, OPEN * open_ + 2 * breath)
        p.size("dirt", (1, 1, max(heap, 0.001)))
        p.move("rocket", 0, 0, 0.055 * load - 0.25 * (1 - load)).size("rocket", max(load, 0.001))
        for s in "LR":
            p.size(f"eye.{s}", 0.9)
        feet(p, lambda i, q: (-legs[i][2][0] * 0.35, -0.16, -0.10))

    def set_(p, t):
        """Two turns on the spot as a screw, legs throwing earth; then the spring is drawn: click, click, open."""
        s = t * 2.1
        down = ease(s, (0.12, 0), (1.15, 1))
        spin = ease(s, (0.10, 0), (1.25, 1))
        busy = ease(s, (0.05, 0), (0.25, 1), (1.05, 1), (1.25, 0))
        n = ease(s, (1.25, 0), (1.36, 0.38, "out"), (1.50, 0.38), (1.60, 0.74, "out"), (1.72, 0.74), (1.86, 1.08, "out"), (2.1, 1))
        p.move("body", 0, 0, -DEEP * down + 0.03 * math.sin(s * 40) * busy)
        p.turn("body", z=360 * spin, x=4 * math.sin(s * 31) * busy)
        jaws(p, OPEN * n)
        h = ease(s, (0.30, 0), (1.20, 1))
        p.size("dirt", (max(h, 0.001) ** 0.5, max(h, 0.001) ** 0.5, max(h, 0.001))).move("dirt", 0, 0, -0.3 * (1 - min(1.0, h * 8)))
        p.turn("key", x=-720 * ease(s, (1.2, 0), (2.0, 1)))
        p.move("rocket", 0, 0, 0.055 * ease(s, (1.6, 0), (2.05, 1)))
        look(p, 0, 0, 0)
        for e in "LR":
            p.size(f"eye.{e}", 1 - 0.1 * down)
        R = turn(z=360 * spin)

        def dig(i, q):
            k = math.sin(s * 34 + i * 2.1 + q) * busy
            c = legs[i][2]
            w = Vector((c[0] * (1 - 0.35 * down), q * (c[1] - 0.16 * down), 0))
            v = R @ w
            return v.x - c[0] + 0.05 * k, v.y * q - c[1], -0.10 * down + 0.08 * max(k, 0)
        feet(p, dig)

    def s_idle(p, t):
        """Nothing stirs but the light in its throat, and a tooth that twitches."""
        buried(p, wave(t, 1))
        k = 1 + 0.10 * max(0.0, wave(t, 2))
        p.size("rocket", (k, k, k))
        tick = (t * 8) % 1
        p.turn("key", x=45 * (math.floor(t * 8) + ease(tick, (0, 0), (0.3, 1, "out"), (1, 1))))
        yaw = ease(t, (0.2, 0), (0.26, 24, "out"), (0.45, 24), (0.52, -24, "out"), (0.72, -24), (0.8, 0))
        for s in "LR":
            p.turn(f"eye.{s}", z=yaw)
        p.turn("jaw.L", x=5 * ease(t, (0.60, 0), (0.62, 1, "out"), (0.66, 0)))

    def s_attack(p, t):
        """The rocket leaps out and the jaws snap to behind it, so hard that the whole thing hops in its hole. Then it is drawn anew."""
        s = t * 1.6
        hit = 0.05
        snap = ease(s, (0, 1), (hit + 0.01, 1.05), (hit + 0.07, 0.0, "in"), (hit + 0.13, 0.16, "out"), (hit + 0.19, 0.0, "in"), (0.75, 0.0), (0.86, 0.38, "out"), (1.0, 0.38), (1.10, 0.74, "out"), (1.24, 0.74), (1.36, 1.06, "out"), (1.6, 1))
        load = ease(s, (0, 1), (hit, 1), (hit + 0.02, 0.0), (1.25, 0.0), (1.55, 1))
        buried(p, 0, snap, 1.0, load)
        hop = ease(s, (hit + 0.05, 0), (hit + 0.12, 1, "out"), (hit + 0.24, 0, "in"), (hit + 0.28, 0.15), (hit + 0.34, 0))
        p.move("body", 0, 0, 0.10 * hop)
        p.turn("body", y=4 * settle(s, hit + 0.07, 1, 7, 9))
        p.size("dirt", (1 + 0.08 * hop, 1 + 0.08 * hop, 1 + 0.5 * hop))
        p.turn("key", x=-720 * ease(s, (0.75, 0), (1.4, 1)))

    def death(p, t):
        """The spring breaks: it is thrown over by its own jaws, lies on its back and draws in its legs."""
        up(p)
        s = t * 1.5
        over = ease(s, (0.05, 0), (0.50, 1))
        air = math.sin(math.pi * min(max(s - 0.05, 0) / 0.45, 1))
        j = settle(s, 0.50, 1, 5, 8)
        p.move("body", -0.25 * over, 0, 0.42 * air - 0.02 * over + 0.03 * abs(j))
        p.turn("body", y=-176 * over + 4 * j, z=30 * over)
        jaws(p, ease(s, (0, 0), (0.10, 120, "out"), (0.45, 90), (0.55, 62, "in")) + 8 * j, ease(s, (0, 0), (0.10, 120, "out"), (0.45, 90), (0.55, 78, "in")) - 8 * j)
        p.turn("key", x=-1400 * ease(s, (0, 0), (1.0, 1, "out")))
        curl = ease(s, (0.55, 0), (1.15, 1))
        for i in range(3):
            for e, q in (("L", 1), ("R", -1)):
                kick = math.sin(s * 22 + i * 2 + q) * (1 - curl) * ease(s, (0, 0), (0.1, 1))
                p.turn(f"up{i}.{e}", x=q * (30 * curl + 20 * kick)).turn(f"low{i}.{e}", x=-q * (62 * curl + 15 * kick))
        look(p, 0, -30 * curl, 0.8 * curl)
    torn = {}

    def burst(p, t):
        up(p)
        s = t * 1.4
        pieces = [("body", (-0.3, 0.2, 2.0), (200, 90, 120), 0.13, turn(x=170, z=40)), ("jaw.L", (0.5, 1.9, 3.3), (420, 120, 90), 0.06, turn(x=150, z=30)), ("jaw.R", (-0.2, -2.0, 3.6), (-460, 100, 60), 0.10, turn(x=10, z=-50)),
                  ("key", (-2.0, 0.3, 3.8), (200, 500, 100), 0.03, turn(x=0, z=60))]
        for i, e, v in ((0, "L", (1.7, 1.2, 2.7)), (2, "L", (-1.4, 1.5, 3.0)), (1, "R", (0.9, -1.8, 2.4)), (2, "R", (-1.8, -1.0, 2.8))):
            pieces.append((f"up{i}.{e}", v, (300, 360, 200), 0.04, turn(x=60, z=40 * i)))
        tear(p, s, torn, pieces)

    def burnt(p, t):
        """The oil in its works burns: it runs three steps on the spot and sits down, jaws chattering slower and slower."""
        up(p)
        s = t * 1.7
        sink = ease(s, (0.5, 0), (1.0, 1, "in"))
        run = ease(s, (0, 0), (0.06, 1), (0.6, 1), (0.95, 0))
        p.move("body", 0, 0, 0.05 * run * abs(math.sin(s * 26)) - 0.125 * sink + 0.012 * settle(s, 1.0, 1, 6, 9))
        p.turn("body", z=40 * ease(s, (0, 0), (0.9, 1)), x=7 * math.sin(s * 26) * run + 9 * sink)
        c = abs(math.sin(2 * math.pi * 4.2 * s * (1 - 0.22 * s))) * ease(s, (0, 1), (1.3, 0.5), (1.55, 0))
        jaws(p, 30 * c + 9 * sink)
        p.turn("key", x=1100 * ease(s, (0, 0), (1.3, 1, "out")))
        look(p, 20 * math.sin(s * 17) * run, 10 - 50 * sink, 0.7 * sink)
        feet(p, lambda i, q: (0.16 * math.sin(s * 26 + i * 2 + q) * run, 0.14 * sink, 0.12 * max(0.0, math.sin(s * 26 + i * 2 + q)) * run))

    def s_death(p, t):
        """It snaps at nothing and stays shut, askew in its hole."""
        s = t * 1.3
        buried(p, 0, ease(s, (0, 1), (0.07, 0, "in"), (0.14, 0.3, "out"), (0.24, 0, "in"), (0.45, 0), (0.8, 0.22)), 1.0, ease(s, (0, 1), (0.1, 0.4)))
        p.turn("body", x=14 * ease(s, (0.05, 0), (0.25, 1, "out")) + 4 * settle(s, 0.24, 1, 6, 8), y=-10 * ease(s, (0.05, 0), (0.25, 1, "out")))
        p.turn("key", x=-900 * ease(s, (0, 0), (0.9, 1, "out")))
        p.turn("jaw.L", x=-34 * ease(s, (0.5, 0), (0.85, 1)))
    torn2 = {}

    def s_burst(p, t):
        buried(p)
        s = t * 1.4
        k = ease(s, (0, 1), (0.10, 1.7, "out"), (0.5, 0.45))
        p.size("dirt", (1.25 - 0.1 * k, 1.25 - 0.1 * k, k))
        tear(p, s, torn2, [("jaw.L", (0.6, 1.7, 3.6), (420, 120, 90), 0.06, turn(x=150, z=30)), ("jaw.R", (-0.4, -1.8, 3.9), (-460, 100, 60), 0.10, turn(x=10, z=-50)), ("key", (-1.8, 0.4, 4.0), (200, 500, 100), 0.03, turn(z=60)),
                           ("up0.L", (1.8, 0.9, 3.0), (300, 360, 200), 0.04, turn(x=60)), ("up2.R", (-1.4, -1.3, 3.2), (300, -360, 200), 0.04, turn(x=60, z=80))])
        p.size("rocket", 0.001)
    m.clip("idle", 4.0, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("set", 2.1, set_, False)
    m.clip("s_idle", 3.6, s_idle, True)
    m.clip("s_attack", 1.6, s_attack, False, hit=0.05)
    m.clip("death", 1.5, death, False)
    m.clip("death2", 1.4, burst, False)
    m.clip("death3", 1.7, burnt, False)
    m.clip("s_death", 1.3, s_death, False)
    m.clip("s_death2", 1.4, s_burst, False)
