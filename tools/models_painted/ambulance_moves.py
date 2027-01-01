"""How the hospital balloon moves: the bag leads, the boat swings after it like a bell."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, fly, hang, settle, tear, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def float_(p, t, lean=0.0, pull=0.0, screws=2, burn=0.35):
        """The bag breathes, the boat lags behind it by a quarter of a swing."""
        b = wave(t)
        k = 0.012 * wave(t, 2, 0.1)
        p.move("ship", 0, 0.014 * wave(t, 1, 0.25), 0.035 * b)
        p.turn("bag", x=1.8 * wave(t, 1, 0.1), y=-1.2 * wave(t, 1, 0.3) + lean, z=1.5 * wave(t, 1, 0.45))
        p.size("bag", (1 - k, 1 + k, 1 + k))
        p.turn("boat", x=2.6 * wave(t, 1, -0.15), y=1.5 * wave(t, 1, 0.05) + pull)
        p.turn("fin", z=6 * wave(t, 1, 0.2))
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"fins.{s}", x=q * 4 * wave(t, 1, 0.3))
            p.turn(f"screw.{s}", x=q * 360 * screws * t)
        p.size("flame", (1, 1, max(0.02, burn * (1 + 0.25 * wave(t, 9) + 0.15 * wave(t, 23)))))

    def lower(p, k, sway=0.0):
        """The basket so many cells down: the cords are drawn out with it."""
        p.move("basket", 0.05 * sway * k, 0, -k)
        p.turn("basket", y=6 * sway)
        p.size("cord", (1, 1, (0.09 + k) / 0.09))

    def swing(loop):
        def after(poses, s):
            hang(poses, s, [("lamp", rest["lamp"] + Vector((0, 0, -0.34)))], loop, stiff=22, damp=2.4, weight=11, limit=50)
        return after

    def idle(p, t):
        puff = ease(t, (0.58, 0), (0.62, 1, "out"), (0.72, 1), (0.80, 0))             # now and then the stove is fed, and it rises a little
        float_(p, t, burn=0.30 + 1.0 * puff)
        p.move("ship", 0, 0, 0.05 * ease(t, (0.60, 0), (0.80, 1), (1.0, 0)))
        lower(p, 0.012 + 0.010 * wave(t, 1, 0.4), 0.5 * wave(t, 1, 0.3))

    def walk(p, t):
        float_(p, t, lean=5, pull=-9, screws=5, burn=0.55)
        lower(p, 0.02, 1.0)

    def heal(p, t):
        """The boom reaches out and down, the light swells as it gives."""
        float_(p, t, lean=2, pull=3, screws=2, burn=0.3)
        p.turn("boom", y=17 + 2 * wave(t, 1, 0.2))
        k = 1.13 + 0.09 * wave(t, 2)
        p.size("lamp", k)
        lower(p, 0.015)

    def over(fn):
        """What is done while it goes on floating."""
        def f(p, t):
            float_(p, 0.0, burn=0.35)
            fn(p, t)
        return f

    def load(p, t):
        """Down goes the basket, takes its man and comes up heavy."""
        down = ease(t, (0.0, 0), (0.20, 1, "out"), (0.34, 1), (0.84, 0), (1, 0))
        j = settle(t * 1.1, 0.92, 1, 4, 7)
        lower(p, 0.012 + 2.0 * down, wave(t, 2) * (1 - down * 0.5))
        p.move("ship", 0, 0, -0.06 * ease(t, (0.05, 0), (0.30, 1), (0.50, 1.5), (0.9, 0)) - 0.02 * j)
        p.turn("boat", x=3 * math.sin(t * 14) * down)

    def unload(p, t):
        """The basket drops at once, tips them out and swings up light."""
        down = ease(t, (0.0, 0), (0.18, 1, "in"), (0.46, 1), (0.74, 0), (1, 0))
        tip = ease(t, (0.16, 0), (0.28, 1, "out"), (0.44, 1), (0.60, 0))
        lower(p, 0.012 + 2.0 * down, 0)
        p.turn("basket", y=34 * tip + 4 * math.sin(t * 30) * tip)
        p.move("ship", 0, 0, 0.09 * ease(t, (0.16, 0), (0.45, 1), (0.95, 0)))
        p.turn("boat", y=4 * tip)

    def boost(p, t):
        """Everything into the stove: the bag is pressed flat by its own haste."""
        k = ease(t, (0, 0), (0.12, 1, "out"), (0.60, 0.8), (1, 0))
        j = math.sin(t * 90) * k
        p.size("flame", (1 + 0.5 * k, 1 + 0.5 * k, 0.35 + 2.1 * k + 0.2 * j))
        p.size("bag", (1 + 0.10 * k, 1 - 0.07 * k, 1 - 0.08 * k))
        p.turn("bag", y=10 * k).turn("boat", y=-16 * ease(t, (0, 0), (0.22, 1, "out"), (0.55, 0.6), (0.8, -0.2), (1, 0)))
        p.move("ship", 0.10 * k, 0, 0.03 * k)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"screw.{s}", x=q * 360 * 7 * t)

    def flat(p, k, wobble=0.0):
        """The bag without its gas: k from 0 to 1."""
        p.size("bag", (1 + 0.10 * k, 1 + 0.16 * k + 0.05 * wobble, max(0.14, 1 - 0.86 * k)))

    def death(p, t):
        """A hole: it whistles round in a circle, and the cloth comes down over the boat."""
        s = t * 1.6
        a, b = ease(s, (0, 0), (0.15, 1, "out")), ease(s, (0.1, 0), (1.0, 1, "in"))
        out = ease(s, (0.05, 0), (1.35, 1))
        j = settle(s, 1.0, 1, 4, 8)
        p.turn("ship", z=-250 * ease(s, (0, 0), (1.0, 1)), x=22 * a * (1 - b))
        p.move("ship", 0.25 * math.sin(s * 5) * (1 - b), 0, 0.10 * a * (1 - b) - 0.10 * b - 0.03 * j)
        flat(p, out * 0.95, math.sin(s * 40) * (1 - b))
        over = ease(s, (0.5, 0), (1.35, 1))
        p.move("bag", -0.05 * b, 0.50 * over, -0.66 * over)
        p.turn("bag", x=14 * a - 46 * over, y=-16 * a + 10 * b)
        p.turn("boat", x=-20 * a * (1 - b) + 24 * ease(s, (0.95, 0), (1.15, 1, "out")) + 4 * j, y=8 * b)
        p.turn("boom", y=30 * b)
        p.size("flame", 0.01)
        for q in "LR":
            p.turn(f"screw.{q}", x=200 * ease(s, (0, 0), (1, 1, "out")))
    torn = {}
    lie = lambda x=0, y=0, z=0: turn(x, y, z)

    def burst(p, t):
        """The gas goes up in one bang; boat, boom, screws and basket rain down."""
        s = t * 1.6
        pop = ease(s, (0, 1), (0.05, 1.22, "out"), (0.11, 0.01, "line"))
        p.size("bag", pop)
        p.size("flame", 0.01)
        tear(p, s, torn, [("boat", (0.3, 0.4, 1.6), (70, -50, 90), 0.62, lie(x=38, y=6, z=50)), ("boom", (1.8, -0.7, 3.2), (100, 420, 80), 0.10, lie(x=80, z=-30)), ("screw.L", (-0.9, 2.1, 3.0), (300, 200, 360), 0.05, lie(y=86)),
                          ("screw.R", (-1.3, -1.8, 3.6), (-260, 260, 300), 0.05, lie(y=-84)), ("basket", (0.6, 1.0, 2.0), (200, 260, 0), 0.08, lie(x=176, z=20)), ("fin", (-2.0, 0.3, 3.3), (90, 300, 200), 0.03, lie(x=88, z=40)),
                          ("fins.L", (-1.2, 1.6, 2.6), (300, 90, 160), 0.03, lie(x=4, z=70)), ("fins.R", (-1.0, -1.7, 3.0), (-300, 90, 160), 0.03, lie(x=-5, z=-60))])
        p.size("cord", (1, 1, 0.01))
        if s > 0.11:                              # the ropes' upper ends fall with the boat
            p.put("bag", p.point("boat", (-0.2, 0.05, 0.60)))

    def burnt(p, t):
        """The cloth burns away from behind while it still carries; then the ropes let go."""
        s = t * 1.8
        k = ease(s, (0, 0), (1.25, 1, "in"))
        b = ease(s, (0.35, 0), (1.0, 1, "in"))
        j = settle(s, 1.0, 1, 4, 8)
        p.move("ship", 0.35 * ease(s, (0, 0), (1.0, 1)), 0, -0.10 * b - 0.02 * j)
        p.turn("ship", y=-10 * ease(s, (0, 0), (0.5, 1), (1.0, 0)), z=24 * b)
        p.size("bag", (1 - 0.55 * k, 1 - 0.30 * k, max(0.10, 1 - 0.88 * k)))
        p.move("bag", 0.15 * k, 0, 0.10 * math.sin(math.pi * k) - 0.52 * ease(s, (0.7, 0), (1.35, 1)))
        p.turn("bag", y=14 * k + 3 * math.sin(s * 30) * (1 - k))
        p.turn("boat", y=12 * ease(s, (0.2, 0), (0.9, 1)) * (1 - 0.7 * b), x=-26 * ease(s, (0.95, 0), (1.2, 1, "out")) + 4 * j)
        p.turn("boom", y=34 * b)
        p.size("flame", 0.01)
    m.clip("idle", 4.8, idle, True, swing(True))
    m.clip("walk", 1.6, walk, True, swing(True))
    m.clip("heal", 1.6, heal, True, swing(True))
    m.clip("load", 1.1, over(load), False, swing(False), hit=0.45, upper="ship")
    m.clip("unload", 1.0, over(unload), False, swing(False), hit=0.2, upper="ship")
    m.clip("boost", 1.0, over(boost), False, swing(False), hit=0.1, upper="ship")
    m.clip("death", 1.6, death, False, swing(False))
    m.clip("death2", 1.6, burst, False)
    m.clip("death3", 1.8, burnt, False, swing(False))
