"""The Great Den breathes. What lives in it looks about, and shuts its eyes now and then."""
import math

from model import ease, settle, wave


def clips(m):
    def idle(p, t):
        b = wave(t, 2)
        for n, k in (("rocks2", 0.006), ("cap", 0.010)):
            p.size(n, (1 + k * b, 1 + k * b, 1 + k * b))
        look = ease(t, (0, 0), (0.12, 0), (0.18, -1), (0.40, -1), (0.47, 0.9), (0.70, 0.9), (0.78, 0), (1, 0))
        near = ease(t, (0.44, 0), (0.52, 1), (0.68, 1), (0.80, 0))
        p.move("eyes", 0.10 * near, 0.14 * look, 0.015 * b + 0.02 * near)
        p.turn("eyes", x=5 * look)
        shut = 1.0
        for q in (0.155, 0.43, 0.46, 0.76):
            shut = min(shut, ease(t, (q - 0.012, 1), (q, 0.06), (q + 0.016, 1)))
        p.size("lid", (1, 1, shut))
        p.turn("fringe", y=2.5 * wave(t, 2, -0.12) + 1.2 * wave(t, 5))
        g = 1 + 0.03 * wave(t, 4)
        p.size("brood", 1)
        for i in range(3):
            for s, k in (("L", 1), ("R", -1)):
                w = wave(t, 3, 0.13 * i + (0.4 if k < 0 else 0)) + 0.5 * wave(t, 7, 0.21 * i)
                p.move(f"flap{i}.{s}", 0, 0, 0.022 * w + 0.01)
                p.turn(f"flap{i}.{s}", x=k * 3.0 * w * math.sin(0.2 + i), y=-3.0 * w * math.cos(0.2 + i))
        p.move("flapB", 0, 0, 0.022 * wave(t, 3, 0.7))
        p.turn("flapB", y=4 * wave(t, 3, 0.7))

    def death(p, t):
        """The roof goes in, the tusks fall outward, the eyes go out."""
        s = t * 2.2
        crack = settle(s, 0.0, 1, 11, 5)
        fall = ease(s, (0.28, 0), (1.0, 1, "in"), (1.08, 0.96), (1.18, 1))
        late = ease(s, (0.42, 0), (1.35, 1, "in"), (1.45, 0.96), (1.55, 1))
        p.size("lid", (1, 1, ease(s, (0, 1.25), (0.25, 1.25), (0.40, 0.02), (2.2, 0.02))))
        p.move("rocks", 0.03 * crack, 0.02 * crack, 0)
        p.size("rocks", (1 + 0.08 * late, 1 + 0.08 * late, 1 - 0.30 * late))
        p.move("rocks2", 0, 0, -0.55 * fall)
        p.turn("rocks2", y=5 * fall, x=-6 * fall + 1.5 * crack)
        p.move("cap", 0.05 * fall, 0, -0.42 * late)
        p.turn("cap", x=9 * late, y=-6 * late)
        for q, k in (("L", 1), ("R", -1)):
            p.turn(f"tusk.{q}", x=-k * (52 if k > 0 else 38) * late, y=10 * late * k)
            p.turn(f"post.{q}", x=-k * 34 * fall, y=8 * fall)
        p.turn("ribs", y=-26 * late)
        p.move("ribs", 0, 0, -0.25 * late)
        p.turn("fringe", y=-20 * fall)
        for i in range(3):
            for q in "LR":
                p.move(f"flap{i}.{q}", 0, 0, 0.16 * math.sin(math.pi * min(s / 1.2, 1)) - 0.10 * late)
        p.size("brood", 1 - 0.5 * late)

    m.clip("idle", 8.0, idle, True)
    m.clip("work", 4.8, idle, True)
    m.clip("death", 2.2, death)
