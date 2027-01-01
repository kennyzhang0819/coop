"""The Shepherd stands like a hill with a pup on it. The pup does not stand at all."""
import math

from model import ease, settle, wave
from people_kit import blink, gaze


def _lid(s, at):
    return ease(s, (at, 0), (at + 0.06, 1), (at + 0.10, 1), (at + 0.22, 0))


def clips(m):
    def rest(p, t, turns=2):
        b = wave(t, turns)
        p.turn("chest", y=-0.9 * b)
        p.size("chest", (1 + 0.012 * b, 1 + 0.008 * b, 1))
        for q, d in (("L", 1), ("R", -1)):
            p.move(f"fur.{q}", 0, 0, 0.010 * b)
            p.turn(f"fur.{q}", x=d * 1.5 * b)
            p.turn(f"plait.{q}", y=1.5 * wave(t, 2, 0.2), x=1.0 * wave(t, 3, 0.1))
            p.turn(f"plait2.{q}", y=1.2 * wave(t, 2, 0.3))
        p.turn("strap", x=4 * wave(t, 2, 0.2), y=2 * wave(t, 3))
        p.turn("knot", y=1.5 * wave(t, 2, 0.1))

    def idle(p, t):
        """The pup finds the plait. She looks down at it, and it has done nothing."""
        s = t * 8.0
        rest(p, t)
        bite = ease(s, (1.6, 0), (2.1, 1), (4.0, 1), (4.25, 0, "in"))
        tug = math.sin(s * 17) * ease(s, (2.1, 0), (2.3, 1), (3.3, 1), (3.5, 0))
        down = ease(s, (3.0, 0), (3.6, 1), (5.4, 1), (6.1, 0))
        good = ease(s, (4.25, 0), (4.5, 1), (5.6, 1), (6.2, 0))
        p.turn("pup head", z=-16 + 2 * wave(t, 2) + 52 * bite * 0 - 26 * bite + 14 * good, y=-4 - 14 * bite - 10 * good + 3 * wave(t, 4), x=12 * bite + 5 * tug - 7 * good)
        p.move("pup head", -0.02 * bite, -0.01 * bite, 0.02 * bite)
        p.turn("pup", x=1.5 * wave(t, 4), z=2 * tug)
        p.turn("tongue", y=-12 * wave(t, 16) * (1 - bite) - 40 * bite)
        p.size("tongue", (1, 1, max(0.05, 1 - bite)))
        p.turn("ear.L", x=-4 * wave(t, 3) + 14 * settle(s, 4.3, 1, 3, 4) * (s > 4.3), y=10 * bite)
        p.turn("ear.R", x=5 * wave(t, 3, 0.2) - 16 * settle(s, 4.3, 1, 3, 4) * (s > 4.3))
        p.turn("plait2.L", y=1.2 * wave(t, 2, 0.3) - 3 * bite, x=3.0 * tug)
        p.turn("neck", z=-4 + 10 * down, y=4 * down)
        p.turn("head", z=-10 + 1.5 * wave(t, 1) + 22 * down, y=1.2 * wave(t, 2, 0.1) + 13 * down, x=5 * down)
        gaze(p, -5 + 14 * ease(s, (2.8, 0), (3.0, 1), (5.4, 1), (5.7, 0)), -16 * ease(s, (2.8, 0), (3.0, 1), (5.4, 1), (5.7, 0)))
        blink(p, max(_lid(s, 0.9), _lid(s, 2.75), _lid(s, 5.45), _lid(s, 7.2)), 0.25 * down)
        for q in "LR":
            p.move(f"brow.{q}", 0, 0, 0.010 * down)

    def chosen(p, t):
        """Lifts the horn; both look up, the pup first."""
        s = t * 1.6
        rest(p, t, 1)
        up = ease(s, (0, 0), (0.45, 1, "out"), (1.05, 1), (1.6, 0))
        p.turn("arm.R", y=-12 * up, x=6 * up)
        p.turn("fore.R", y=-30 * up, z=6 * up)
        p.turn("hand.R", y=14 * up)
        p.turn("chest", y=-3 * up)
        p.turn("neck", z=-4)
        p.turn("head", z=-10 - 2 * up, y=-5 * up)
        howl = ease(s, (0.1, 0), (0.4, 1, "out"), (1.15, 1), (1.5, 0))
        p.turn("pup head", z=-16, y=-4 - 26 * howl + 1.5 * math.sin(s * 30) * howl)
        p.turn("ear.L", y=18 * howl)
        p.turn("ear.R", y=18 * howl)
        p.turn("tongue", y=0)
        p.turn("strap", x=10 * settle(s, 0.3, 1, 2, 2.5) * (s > 0.3) * ease(s, (0, 1), (1.3, 1), (1.6, 0)))
        gaze(p, -5, 0)
        blink(p, _lid(s, 0.05), 0.35 * up)
        for q in "LR":
            p.move(f"brow.{q}", 0, 0, 0.014 * up)

    m.clip("idle", 8.0, idle, True)
    m.clip("chosen", 1.6, chosen)
