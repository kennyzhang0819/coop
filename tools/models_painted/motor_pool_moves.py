"""How the Motor Pool lives: the wheel goes on by a tooth now and then. When a machine is built it turns steadily, the crane swings, the
portcullis goes up."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m, flag, teeth):
    one = 360 / teeth

    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
        return after

    def swing(p, t, yaw, more=1.0):
        p.turn("crane", z=yaw)
        p.turn("hook", y=more * 5 * wave(t, 3), x=more * 4 * wave(t, 3, 0.2))

    def fire(p, smoke, glow, spark=0.0):
        """How much comes out of the chimneys, over the fire and off the anvil: the effects read it off the size of these bones."""
        for b, k in (("smoke", smoke), ("smoke2", smoke * 0.7), ("glow", glow), ("spark", spark)):
            p.size(b, max(k, 0.001))

    def idle(p, t):
        """A notch a second, all the way round, or the spokes would jump as it begins again."""
        u = t * teeth % 1.0
        p.turn("wheel", z=one * (int(t * teeth + 1e-6) + ease(u, (0.5, 0), (0.68, 1.12, "out"), (0.80, 1))))
        swing(p, t, -52 + 2 * wave(t, 2), 0.5)
        fire(p, 0.7, 0.6)
        puff = ease(t * 2 % 1.0, (0.14, 0), (0.17, 1, "out"), (0.30, 0))
        for i in (0, 1):
            p.size(f"stack{i}", (1 + 0.05 * puff, 1 + 0.05 * puff, 1 - 0.03 * puff))

    def work(p, t):
        """One turn; meanwhile the crane fetches twice from the back and brings it over the gate."""
        p.turn("wheel", z=360 * t)
        t = t * 2 % 1.0
        yaw = ease(t, (0.02, 0), (0.30, 1), (0.52, 1), (0.84, 0))
        swing(p, t, -52 - 62 * yaw, 1.3)
        dip = ease(t, (0.32, 0), (0.40, 1), (0.46, 1), (0.52, 0))
        p.move("hook", 0, 0, -0.16 * dip)
        up = ease(t, (0.06, 0), (0.22, 1), (0.74, 1), (0.84, -0.03, "in"), (0.87, 0.04, "out"), (0.90, 0))
        p.size("grate", (1, 1, 1 - 0.70 * up))           # drawn up, for over the gate there is no room for it
        for k, at in enumerate((0.0, 0.25, 0.5, 0.75)):
            b = ease((t - at) % 1.0, (0, 0), (0.05, 1, "out"), (0.22, 0), (1, 0))
            p.size(f"stack{k % 2}", (1 + 0.10 * b, 1 + 0.10 * b, 1 - 0.07 * b))
        q = math.sin(t * 2 * math.pi * 26) * ease(t, (0.40, 0), (0.44, 1), (0.66, 1), (0.72, 0))
        p.move("job", 0, 0, 0.012 * q)
        fire(p, 1.0, 1.0, ease(t, (0.40, 0), (0.43, 1.2), (0.66, 1.2), (0.70, 0)))
        p.turn("job", z=1.2 * q)

    def death(p, t):
        """The wheel tears loose, tilts over the front wall and grinds to a stop against the ground; stacks and crane go after it."""
        s = t * 2.2
        fire(p, 1 - ease(s, (0.6, 0), (1.2, 1)), 1 - ease(s, (1.2, 0), (2.0, 1)))
        spin = ease(s, (0, 0), (1.3, 1, "out"))
        slip = ease(s, (0.25, 0), (1.0, 1, "in"))
        j = settle(s, 1.0, 1, 4, 6)
        p.turn("wheel", z=230 * spin).turn("wheel", x=56 * slip + 3 * j).move("wheel", 0.05 * slip, -1.40 * slip, -0.36 * slip + 0.25 * math.sin(math.pi * slip))
        sink = ease(s, (0.55, 0), (1.05, 1, "in"))
        p.move("house", 0, 0, -0.30 * sink + 0.02 * settle(s, 1.05, 1, 4, 7)).turn("house", x=3 * sink, y=-2 * sink)
        p.turn("crane", z=-52 - 70 * ease(s, (0.1, 0), (1.0, 1))).turn("crane", x=-74 * ease(s, (0.4, 0), (1.1, 1, "in")) + 3 * j).move("crane", 0, -0.30 * slip, -0.12 * slip)
        p.turn("hook", x=-40 * slip)
        p.turn("stack0", y=36 * ease(s, (0.6, 0), (1.25, 1, "in")), x=-22 * sink).turn("stack1", y=-30 * ease(s, (0.5, 0), (1.15, 1, "in")), x=-30 * sink)
        p.move("grate", 0, 0, 0.0).turn("grate", x=-16 * sink)
    m.clip("idle", float(teeth), idle, True, trailing(True))
    m.clip("work", 9.6, work, True, trailing(True))
    m.clip("death", 2.2, death, False, trailing(False))
