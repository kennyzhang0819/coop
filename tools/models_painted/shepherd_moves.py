"""The Shepherd stands like a hill with a pup on it. The pup does not stand at all."""
import math

from model import ease, settle, wave
from people_kit import blink, gaze

TURN, LEAN = -16, -4.0      # half turned to the pup, that shoulder up


def _lid(s, at):
    return ease(s, (at, 0), (at + 0.06, 1), (at + 0.10, 1), (at + 0.22, 0))


def clips(m):
    def rest(p, t, turns=2):
        b = wave(t, turns)
        p.turn("hips", z=TURN)
        p.turn("chest", x=LEAN, y=-0.9 * b, z=-3)
        p.turn("mane", y=0.8 * b, x=0.8 * wave(t, 2, 0.15))
        p.turn("cloak", y=1.2 * wave(t, 2, 0.3), x=0.8 * wave(t, 3))
        p.turn("bell", x=5 * wave(t, 3, 0.1), y=3 * wave(t, 2))
        p.move("corner.R", 0, 0, 0.013)      # the smile begins on this side
        p.move("corner.L", 0, 0, -0.004)
        p.size("chest", (1 + 0.012 * b, 1 + 0.008 * b, 1))
        for q, d in (("L", 1), ("R", -1)):
            p.move(f"fur.{q}", 0, 0, 0.010 * b)
            p.turn(f"fur.{q}", x=d * 1.5 * b)
        p.turn("knot", y=1.5 * wave(t, 2, 0.1))

    def idle(p, t):
        """The pup finds the collar. They look down at it, and it has done nothing."""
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
        p.turn("neck", z=3 + 10 * down, y=4 * down, x=3)
        p.turn("head", z=2 + 1.5 * wave(t, 1) + 24 * down, y=-2 + 1.2 * wave(t, 2, 0.1) + 15 * down, x=6 - 2 * down)
        gaze(p, -6 + 16 * ease(s, (2.8, 0), (3.0, 1), (5.4, 1), (5.7, 0)), -16 * ease(s, (2.8, 0), (3.0, 1), (5.4, 1), (5.7, 0)))
        blink(p, max(_lid(s, 0.9), _lid(s, 2.75), _lid(s, 5.45), _lid(s, 7.2)), 0.25 * down)
        for q in "LR":
            p.move(f"brow.{q}", 0, 0, 0.010 * down + (0.010 if q == "R" else -0.004))
            p.turn(f"brow.{q}", x=-4)

    def chosen(p, t):
        """Shakes the crook: the bell rings, and somebody answers."""
        s = t * 1.6
        rest(p, t, 1)
        up = ease(s, (0, 0), (0.45, 1, "out"), (1.05, 1), (1.6, 0))
        p.turn("bell", x=34 * settle(s, 0.25, 1, 2.6, 2.2) * (s > 0.25) * ease(s, (0, 1), (1.3, 1), (1.6, 0)), y=3 * wave(t, 2))
        p.turn("crook", x=-3 * math.sin(s * 16) * ease(s, (0.1, 0), (0.25, 1), (0.6, 0)))
        p.turn("chest", x=LEAN, y=-3 * up, z=-3)
        p.turn("neck", z=3, x=3)
        p.turn("head", z=2 - 2 * up, y=-2 - 5 * up, x=6)
        howl = ease(s, (0.1, 0), (0.4, 1, "out"), (1.15, 1), (1.5, 0))
        p.turn("pup head", z=-16, y=-4 - 26 * howl + 1.5 * math.sin(s * 30) * howl)
        p.turn("ear.L", y=18 * howl)
        p.turn("ear.R", y=18 * howl)
        p.turn("tongue", y=0)
        gaze(p, -6, 0)
        blink(p, _lid(s, 0.05), 0.35 * up)
        for q in "LR":
            p.move(f"brow.{q}", 0, 0, 0.014 * up)

    m.clip("idle", 8.0, idle, True)
    m.clip("chosen", 1.6, chosen)
