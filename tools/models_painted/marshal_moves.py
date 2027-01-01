"""The Marshal breathes, listens, and has seen it all before."""
import math

from model import ease, settle, wave
from people_kit import blink, gaze

TURN, LEAN = 9, 4.5      # the body to his left, his right shoulder up


def clips(m):
    def rest(p, s, t, turns=2, lean=0.0):
        """Half turned away, his weight on the cane, that shoulder up."""
        b = wave(t, turns)
        p.turn("hips", z=TURN)
        p.turn("chest", x=LEAN, y=-1.5 - 0.8 * b + lean, z=4)
        p.size("chest", (1 + 0.010 * b, 1 + 0.006 * b, 1))
        p.move("neck", 0, 0, 0.004 * b)
        for q, d in (("L", 1), ("R", -1)):
            p.move(f"pad.{q}", 0, 0, 0.008 * b)
            p.turn(f"pad.{q}", x=d * 1.2 * b)
        p.turn("gear1", **_spin(360 * 3 * t))
        p.turn("gear2", **_spin(-360 * 4 * t))
        p.turn("plume", x=2 * wave(t, 3, 0.1), y=2 * wave(t, 2))
        p.turn("plume2", x=5 * wave(t, 3, 0.25), y=5 * wave(t, 2, 0.1))
        for k in range(3):
            p.turn(f"medal{k}", x=2 * wave(t, 4, 0.2 * k))

    def _spin(a):
        return dict(x=a)

    def idle(p, t):
        s = t * 8.0
        rest(p, s, t)
        # something to his right does not please him
        side = ease(s, (2.2, 0), (2.7, 1), (4.3, 1), (4.9, 0))
        doubt = ease(s, (2.9, 0), (3.1, 1), (4.2, 1), (4.5, 0))
        twitch = settle(s, 5.3, 1, 3.0, 4.0) * (s > 5.3)
        p.turn("head", z=-19 + 2 * wave(t, 1) + 20 * side, y=-4 + 1.5 * wave(t, 2, 0.1) + 3 * doubt, x=-3 - 3 * doubt)
        p.turn("neck", z=-9 + 5 * side, x=-3)
        gaze(p, 5 + 18 * ease(s, (2.0, 0), (2.2, 1), (4.3, 1), (4.5, 0)), 0)
        blink(p, max(_lid(s, 1.1), _lid(s, 2.1), _lid(s, 4.5), _lid(s, 6.9)), 0.6 * doubt)
        p.turn("brow.R", x=-7 - 6 * doubt)
        p.move("brow.R", 0, 0, 0.016 + 0.014 * doubt)
        p.turn("brow.L", x=-3)
        p.move("brow.L", 0, 0, -0.008 - 0.006 * doubt)
        p.turn("hat", x=-4)
        sip = ease(s, (5.6, 0), (6.1, 1), (6.9, 1), (7.5, 0))      # looks into the mug: still warm
        p.turn("mug", x=3 * wave(t, 2, 0.3), y=-4 * sip)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"stache.{q}", x=d * (1.2 * wave(t, 2, 0.2) + 7 * twitch))
            p.turn(f"curl.{q}", x=d * (2 * wave(t, 2, 0.1) + 12 * twitch))

    def chosen(p, t):
        """Up with the cane, down with it, and everything on him rings."""
        s = t * 1.6
        rest(p, s, t, 1)
        up = ease(s, (0, 0), (0.35, 1), (0.48, 1), (0.60, 0, "in"))
        bang = settle(s, 0.60, 1, 6, 6) * (s > 0.60)
        proud = ease(s, (0.55, 0), (0.75, 1), (1.2, 1), (1.6, 0))
        p.move("cane", 0, 0, 0.16 * up)
        p.turn("arm.R", y=-13 * up)
        p.turn("fore.R", y=-8 * up)
        p.turn("chest", x=LEAN, y=-1.5 - 3 * proud - 1.5 * bang, z=4)
        p.turn("head", z=-19 - 3 * proud, y=-4 - 5 * proud + 4 * bang, x=-3)
        p.turn("neck", z=-9, x=-3)
        gaze(p, 5, 0)
        p.move("hat", 0, 0, 0.02 * max(0, bang))
        p.turn("hat", x=-4)
        p.turn("mug", x=9 * bang)
        for q, d in (("L", 1), ("R", -1)):
            p.move(f"brow.{q}", 0, 0, (0.016 if q == "R" else -0.008) + 0.012 * proud)
            p.turn(f"brow.{q}", x=-7 if q == "R" else -3)
            p.turn(f"stache.{q}", x=d * (7 * bang + 7 * proud))
            p.turn(f"curl.{q}", x=d * (14 * bang + 8 * proud))
            p.move(f"pad.{q}", 0, 0, 0.02 * bang)
        for k in range(3):
            p.turn(f"horn{k}", x=12 * settle(s, 0.6 + 0.04 * k, 1, 3, 4) * (s > 0.6 + 0.04 * k))
            p.turn(f"medal{k}", x=16 * settle(s, 0.6 + 0.03 * k, 1, 4, 4) * (s > 0.6 + 0.03 * k))
        p.turn("plume2", y=14 * bang)
        blink(p, _lid(s, 0.60), 0.5 * proud)

    m.clip("idle", 8.0, idle, True)
    m.clip("chosen", 1.6, chosen)


def _lid(s, at):
    return ease(s, (at, 0), (at + 0.06, 1), (at + 0.10, 1), (at + 0.20, 0))
