"""The Bile Pump: two blows and a rest, and each time the vein carries a swelling over to the stomach, which takes it and settles."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave

BEAT = 1.6


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def beat(p, s, k=1.0):
        """s: seconds since the blow."""
        lub = ease(s, (0, 0), (0.09, 1, "out"), (0.30, 0))
        dub = ease(s, (0.26, 0), (0.36, 1, "out"), (0.66, 0))
        fill = ease(s, (0.55, 0), (1.35, 1), (BEAT, 0))
        q = k * (0.055 * fill - 0.085 * lub)
        p.size("heart", (1 + q, 1 + q, 1 + 0.5 * q + 0.03 * lub * k))
        p.turn("heart", y=3.0 * lub * k, z=5 * lub * k - 3 * dub * k)
        for d in "LR":
            p.size(f"lobe.{d}", (1 + 0.15 * dub * k - 0.05 * lub * k,) * 3)
        for i in range(4):
            g = ease(s, (0.05 + 0.15 * i, 0), (0.19 + 0.15 * i, 1), (0.42 + 0.15 * i, 0))
            p.size(f"vein{i}", (1 + 0.20 * g * k,) * 3)
        got = ease(s, (0.58, 0), (0.78, 1, "out"), (BEAT, 0))
        jig = settle(s, 0.72, 1, 3.5, 5) * (1 - ease(s, (1.3, 0), (BEAT, 1)))
        p.size("bag", (1 + 0.045 * got * k + 0.02 * jig * k, 1 + 0.045 * got * k + 0.02 * jig * k, 1 + 0.05 * got * k - 0.03 * jig * k))

    def idle(p, t):
        s = t * BEAT * 4
        beat(p, s % BEAT)
        for i, (at, n) in enumerate(((0.0, 3), (0.35, 4), (0.7, 2))):      # rise, swell, are gone
            u = (t * n + at) % 1.0
            k = ease(u, (0, 0.05), (0.75, 1, "out"), (0.84, 1.2), (0.86, 0.05, "line"), (1, 0.05))
            p.size(f"bubble{i}", (k, k, k))
        p.move("pool", 0, 0, 0.008 * wave(t, 4))
        p.turn("flag", z=7 * wave(t, 2) + 4 * wave(t, 5, 0.2), x=3 * wave(t, 3, 0.1))
        p.turn("apron", y=-2.0 + 2.0 * wave(t, 4, 0.55))

    def death(p, t):
        """It races, stops, and the cage closes over it; the stomach runs out."""
        s = t * 2.2
        fast = math.sin(s * 26) * ease(s, (0, 0), (0.1, 1), (0.55, 1), (0.62, 0))
        k = ease(s, (0.60, 0), (1.30, 1, "in"), (1.42, 0.95), (1.55, 1))
        run = ease(s, (0.35, 0), (0.48, -0.12), (1.5, 1))
        jar = settle(s, 1.30, 1, 7, 6)
        p.size("heart", (1 + 0.14 * fast - 0.20 * k, 1 + 0.14 * fast - 0.20 * k, 1 - 0.34 * k))
        p.move("heart", 0, 0, -0.35 * k)
        p.turn("heart", y=-16 * k, x=14 * k)
        p.move("cage", 0, 0, -0.10 * k + 0.02 * jar)
        p.size("cage", (1 + 0.12 * k, 1 + 0.12 * k, 1 - 0.42 * k))
        p.turn("cage", x=7 * k + 2 * jar, y=-5 * k)
        for i in range(4):
            p.size(f"vein{i}", (1 - 0.32 * k,) * 3)
        p.size("bag", (1 + 0.16 * max(run, 0) - 0.4 * min(run, 0), 1 + 0.16 * max(run, 0) - 0.4 * min(run, 0), max(0.20, 1 - 0.78 * run)))
        p.move("pool", 0, 0, 0.07 * run)
        p.turn("flag", y=50 * k)
        for i in range(3):
            p.size(f"bubble{i}", (max(0.05, 1 - k),) * 3)

    m.clip("idle", BEAT * 4, idle, True)
    m.clip("death", 2.2, death)
