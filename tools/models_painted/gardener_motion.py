"""The Gardener breathes like somebody with time. `look`: she lifts her eyes from the seedling to you. `chosen`: she bends to it, breathes
on it, it opens and shines, and she looks up, pleased."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    def after(loop):
        def go(poses, seconds):
            for a, b, stiff in (("braid", "braid2", 70), ("hair", None, 0)):
                if b:
                    hang(poses, seconds, [(f"{a}.{s}", rest[f"{b}.{s}"]) for s in "LR"], loop, stiff=stiff, damp=7, weight=0, limit=14)
                    hang(poses, seconds, [(f"{b}.{s}", rest[f"{b}.{s}"] + Vector((0.10, 0, -0.5))) for s in "LR"], loop, stiff=stiff * 0.7, damp=5, weight=0, limit=16)
            hang(poses, seconds, [(f"hair2.{s}", rest[f"hair2.{s}"] + Vector((0.05, 0, -0.3))) for s in "LR"], loop, stiff=60, damp=5, weight=0, limit=20)
            hang(poses, seconds, [("ribbon", rest["ribbon"] + Vector((0, 0, -0.5)))], loop, stiff=30, damp=3, weight=0, wind=(0, 0.25, 0), limit=30)
            hang(poses, seconds, [(f"bag{j}", rest[f"bag{j}"] + Vector((0.05, 0, -0.2))) for j in range(3)], loop, stiff=50, damp=4, weight=0, limit=20)
            hang(poses, seconds, [("sprout", rest["sprout"] + Vector((0, 0, 0.3)))], loop, stiff=160, damp=6, weight=0, limit=20)
        return go

    def sleep(p, k):
        """The guest on the brim; it sits turned by 70 degrees."""
        a = math.radians(70 - 90)
        for b_, d in (("guest", 12), ("guesthead", 38)):
            p.turn(b_, x=math.cos(a + math.pi / 2) * 0 + d * k * math.cos(math.radians(70)), y=d * k * math.sin(math.radians(70)))
        p.size("guesteye", max(0.01, min(1, 1 - k)))

    def base(p, t, turns, eyes=(0.0, 0.0), lid=0.0, smile=0.0):
        """eyes: degrees to his left, and down. lid: 0 as she carries them, 1 shut."""
        b = wave(t, turns)
        p.size("chest", (1 + 0.016 * b, 1 + 0.010 * b, 1 + 0.006 * b))
        p.turn("chest", y=0.8 * b)
        p.turn("head", y=-0.9 * b)
        # she stands on one leg, her shoulders turned away, and her head comes back to who looks at her, and a little past him
        p.turn("hips", z=7, x=-2.5)
        p.turn("chest", z=12, x=6.5, y=-2)
        p.turn("head", z=-33, x=-7.5, y=2)
        p.turn("hand.L", x=-5)
        p.turn("hand.R", x=13, y=4)
        for q, s in ((1, "L"), (-1, "R")):
            p.turn(f"arm.{s}", x=q * 1.2 * b)
            p.turn(f"eye.{s}", z=eyes[0] - 7, y=eyes[1])
            p.turn(f"lid.{s}", y=-24 + 0.5 * eyes[1] + 36 * lid - 2 * smile)
            p.turn(f"brow.{s}", x=q * (-3 - 5 * smile), y=-3 * smile)
            p.move(f"brow.{s}", 0, 0, (0.016 if s == "L" else -0.003) + 0.010 * smile - 0.006 * lid)
        p.size("guest", (1, 1, 1 + 0.035 * wave(t, 2 * turns)))
        sleep(p, 1.0)
        for s in "LR":
            p.turn(f"sprig.{s}", x=(1 if s == "L" else -1) * 4 * wave(t, 2 * turns, 0.2))
        p.size("bead", 1 + 0.08 * wave(t, 2 * turns))

    def blink(s, at):
        return ease(s, (at - 0.08, 0), (at, 1), (at + 0.05, 1), (at + 0.17, 0))

    def idle(p, t):
        """To the seedling, to you."""
        s = t * 8.0
        down = ease(s, (0.0, 0), (1.9, 0), (2.5, 1), (5.2, 1), (5.9, 0))
        shut = max(blink(s, 1.2), blink(s, 2.2), blink(s, 4.3), blink(s, 5.6), blink(s, 7.3))
        base(p, t, 2, (26 * down, 20 * down), shut, 0.5 + 0.5 * down)
        p.turn("head", z=30 * down, y=9 * down, x=-3 * down)
        p.turn("guesttail", x=8 * wave(t, 2, 0.1))

    def look(p, t):
        s = t * 3.0
        down = ease(s, (0, 1), (0.5, 1), (1.1, 0))
        base(p, t, 1, (26 * down, 20 * down), max(blink(s, 0.7), blink(s, 2.3)), 1.0)
        p.turn("head", z=30 * down, y=9 * down - 4 * ease(s, (1.0, 0), (1.5, 1), (2.6, 1), (3.0, 0)), x=-3 * down)

    def chosen(p, t):
        s = t * 2.4      # told at leisure, played in 1.6
        bend = ease(s, (0, 0), (0.45, 1), (0.95, 1), (1.45, 0))
        blow = ease(s, (0.45, 0), (0.62, 1, "out"), (0.95, 0))
        up = ease(s, (0, 0), (0.45, 0.4), (0.95, 0.6), (1.40, 1.1, "out"), (1.75, 1), (2.4, 0))
        bright = ease(s, (0.55, 0), (1.05, 1.25, "out"), (1.4, 1), (2.4, 0))
        base(p, t, 1, (26 * bend, 22 * bend), max(blink(s, 0.25), 0.25 * blow, blink(s, 1.25)), 0.6 + 0.9 * ease(s, (1.0, 0), (1.5, 1), (2.4, 0)))
        p.turn("chest", y=5 * bend, z=5 * bend)
        p.turn("head", z=34 * bend, y=13 * bend - 6 * ease(s, (1.2, 0), (1.6, 1), (2.3, 0)), x=-4 * bend)
        p.turn("fore.R", y=-4 * up)
        p.turn("arm.L", y=-7 * up, x=3 * up)
        p.turn("fore.L", y=-12 * up)
        p.turn("hand.L", y=16 * up)
        p.size("bead", 1 + 1.1 * bright)
        for s_, q in (("L", 1), ("R", -1)):
            p.turn(f"sprig.{s_}", x=q * (22 * bright + 8 * settle(s, 1.05, 1, 3, 4)))
            p.size(f"sprig.{s_}", 1 + 0.22 * bright)
        sleep(p, -0.95 * ease(s, (0.9, 0), (1.2, 1), (1.9, 1), (2.3, 0)))

    m.info["person"] = True
    m.clip("idle", 8.0, idle, True, after(True))
    m.clip("look", 3.0, look, False, after(False))
    m.clip("chosen", 1.6, chosen, False, after(False))
