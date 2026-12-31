"""The hall breathes: its hearth beats twice like a heart, the crowns sway one after the other, and petals fall."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    import bloomwood as B
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    loose = [(f"lamp.{s}", rest[f"lamp.{s}"] + Vector((0, 0, -0.5))) for s in "LR"]
    banners = [(f"banner.{s}", rest[f"banner.{s}"] + Vector((0, -0.3, -1.0))) for s in "LR"]

    def after(loop, wind):
        def go(poses, seconds):
            hang(poses, seconds, loose, loop, stiff=0, damp=1.2, weight=10, wind=wind, limit=70)
            hang(poses, seconds, banners, loop, stiff=60, damp=4, weight=0, wind=wind, limit=25)
        return go

    def idle(p, t):
        beat = lambda x: max(0.0, math.sin(math.pi * min(max((x % 0.25) / 0.055, 0), 1))) + 0.6 * max(0.0, math.sin(math.pi * min(max(((x % 0.25) - 0.07) / 0.055, 0), 1)))
        p.size("heart", 1 + 0.030 * beat(t))
        for i in range(5):
            k = 1.0 if i == 0 else 2.0
            p.turn(f"crown{i}", x=1.0 * k * wave(t, 1, 0.17 * i), y=1.1 * k * wave(t, 1, 0.25 + 0.17 * i))
            b = 1 + 0.010 * wave(t, 2, 0.2 * i)
            p.size(f"crown{i}", (b, b, 1 + 0.018 * wave(t, 2, 0.2 * i)))
        for s, ph in (("L", 0.0), ("R", 0.4)):
            p.turn(f"lamp.{s}", x=5 * wave(t, 2, ph), y=4 * wave(t, 1, ph + 0.2))
            p.turn(f"banner.{s}", x=2.5 * wave(t, 2, ph), y=1.5 * wave(t, 1, ph))
        for i, at in enumerate(B.FALL):
            u = (t + i * 0.37) % 1.0
            down = at[2] - 0.10
            p.move(f"fall{i}", 0.26 * math.sin(2 * math.pi * (2 * u + 0.1 * i)) + 0.10 * u * (1 if at[0] > 0 else -1), -0.34 * u + 0.10 * math.sin(2 * math.pi * 3 * u), -down * min(u / 0.86, 1))
            p.turn(f"fall{i}", x=38 * math.sin(2 * math.pi * 3 * u) * (u < 0.86), y=34 * math.sin(2 * math.pi * (2 * u + 0.3)) * (u < 0.86), z=300 * min(u, 0.86))
            p.size(f"fall{i}", max(0.001, min(1, u / 0.05, (1 - u) / 0.08)))

    def death(p, t):
        """The hearth flares and goes out; the trunk sinks between its roots and the crowns come down round it."""
        s = t * 2.6
        a = ease(s, (0.25, 0), (1.45, 1, "in"))
        jolt = settle(s, 1.45, 1, 3, 5)
        p.size("heart", ease(s, (0, 1), (0.22, 1.16, "out"), (0.8, 0.02, "in")))
        p.turn("trunk", x=5 * a + 0.8 * jolt, y=-4 * a)
        p.move("trunk", 0, 0, -1.72 * a + 0.03 * jolt)
        low = (1.28, 0.42, 0.40, 0.36, 0.36)
        far = ((0.10, -0.42), (-0.42, -0.30), (0.40, -0.34), (-0.30, 0.42), (0.34, 0.40))
        for i, (n, at, *_, base) in enumerate(B.CROWNS):
            start = 0.35 + 0.16 * ((i * 2) % 5)
            u = ease(s, (start, 0), (start + 0.85, 1, "in"))
            j = settle(s, start + 0.85, 1, 4, 7)
            drop = at[2] - low[i]
            p.move(n, far[i][0] * u, far[i][1] * u, -(drop - 1.72 * a) * u + 0.05 * max(j, 0))
            p.turn(n, x=(16, 8, 10, -14, -12)[i] * u + 3 * j, y=(5, -20, 22, -14, 15)[i] * u, z=(12, -25, 30, 20, -20)[i] * u)
            k = 1 + 0.05 * math.sin(math.pi * u) - 0.05 * u
            p.size(n, (k * (1 + 0.05 * u), k * (1 + 0.05 * u), k * (1 - 0.22 * u)))
        for i, at in enumerate(B.FALL):       # the last petals, all at once
            u = ease(s, (0.3 + 0.07 * i, 0), (2.3, 1, "line"))
            p.move(f"fall{i}", 0.4 * math.sin(5 * u + i), -0.5 * u, -(at[2] - 0.08) * u + 1.72 * a)
            p.turn(f"fall{i}", x=50 * math.sin(14 * u) * (1 - u), y=40 * math.sin(11 * u + 1) * (1 - u))
            p.size(f"fall{i}", 0.001 if s < 0.3 else 1.4)

    m.clip("idle", 5.0, idle, True, after(True, (0.8, 0.3, 0)))
    m.clip("death", 2.6, death, False, after(False, (0, 0, 0)), fades=[0.3, 2.2])
