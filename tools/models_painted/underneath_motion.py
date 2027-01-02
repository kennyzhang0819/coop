"""How Underneath moves: the cap beats like a jellyfish, the veil comes after, the roots run. Names of the skills as in the sim:
cast_cap (Q), take_root (W), cap_ring (E), fruiting (R); `hit` is when the blow falls (data/heroes.json, `wait`)."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave

N = 8
STEP = 2.1


def clips(m):
    import underneath as B
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    A = [B.angle(i) for i in range(N)]

    def tilt(p, bone, a, deg):
        """Up (+) about the cap's own edge at the angle a."""
        p.r[bone] = Matrix.Rotation(math.radians(deg), 3, Vector((math.sin(a), -math.cos(a), 0))) @ p.r[bone]

    def after(loop, wind=(0, 0, 0), stiff=46, damp=6, limit=34):
        def go(poses, seconds):
            for i in range(N):
                end = rest[f"hem{i}"] + Vector((math.cos(A[i]) * 0.62, math.sin(A[i]) * 0.62, -0.76))
                hang(poses, seconds, [(f"veil{i}", rest[f"hem{i}"]), (f"hem{i}", end)], loop, stiff=stiff, damp=damp, weight=0, wind=wind, limit=limit, floor=0.03)
                hang(poses, seconds, [(f"thread{i}", rest[f"thread{i}"] + Vector((0, 0, -0.5)))], loop, stiff=4, damp=4, weight=26, wind=[0.5 * x for x in wind], limit=88)
        return go

    def cap(p, rim, lip, lean=0.0):
        """rim, lip: numbers, or functions of the sector."""
        for i in range(N):
            r = rim(i) if callable(rim) else rim
            l = lip(i) if callable(lip) else lip
            tilt(p, f"rim{i}", A[i], r)
            tilt(p, f"lip{i}", A[i], l)

    def front(i, x=0.0):
        """1 ahead, -1 behind (x turns what counts as ahead)."""
        return math.cos(A[i] - x)

    def skirt(p, up=0.0, low=0.0):
        for i in range(N):
            tilt(p, f"veil{i}", A[i], up)
            tilt(p, f"hem{i}", A[i], low)

    def asleep(p, k=0.01):
        p.size("inner", k)

    def breathe(p, t, turns, much=1.0):
        b = wave(t, turns)
        cap(p, lambda i: much * (3.0 * b + 2.0 * wave(t, turns, i * 0.21)), lambda i: much * (5.0 * wave(t, turns, -0.12) + 4 * wave(t, turns, i * 0.37)))
        p.move("neck", 0, 0, 0.035 * b * much)
        p.size("cap", (1 + 0.012 * b * much, 1 + 0.012 * b * much, 1 - 0.02 * b * much))

    def idle(p, t):
        asleep(p)
        breathe(p, t, 2)
        p.turn("neck", y=2.5 * wave(t, 1), x=2.5 * wave(t, 1, 0.25))
        for i in range(N):
            k = max(0.0, wave(t, 1, i * 0.375)) ** 3
            p.turn(f"root{i}", z=5 * wave(t, 1, i * 0.3))
            tilt(p, f"tip{i}", A[i] + 0.39, 26 * k)

    def walk(p, t):
        """One beat and two steps: it gathers, and shoots on."""
        asleep(p)
        beat = ease(t, (0, 1), (0.34, 0), (0.50, 0.05), (0.85, 1.05), (1, 1))      # 1 wide, 0 drawn in
        go = wave(t, 1, -0.10)
        cap(p, lambda i: -17 + 27 * beat - 7 * front(i), lambda i: -26 + 44 * ease((t - 0.05) % 1.0, (0, 1), (0.34, 0), (0.50, 0.05), (0.85, 1.05), (1, 1)) - 6 * front(i))
        p.size("cap", (0.95 + 0.07 * beat, 0.95 + 0.07 * beat, 1.10 - 0.13 * beat))
        p.turn("neck", y=9 + 5 * go)
        p.turn("cap", y=-3 - 5 * go)
        p.move("neck", 0.10 + 0.07 * go, 0, 0.13 - 0.16 * beat)
        for i in range(N):
            a = A[i] + math.pi / 8
            u = (2 * t + (i % 2) * 0.5 + 0.08 * math.cos(a)) % 1.0
            far = STEP * 0.5
            if u < 0.5:
                x, z = far * (0.5 - u / 0.5), 0.0
            else:
                s = (u - 0.5) / 0.5
                x, z = far * (-0.5 + ease(s, (0, 0), (1, 1))), 0.30 * math.sin(math.pi * s)
            p.move(f"root{i}", x * 0.95, 0, z * 0.7)
            p.turn(f"root{i}", y=-10 * z * 3)
            tilt(p, f"tip{i}", a, 46 * z * 2 - 6)

    HIT = 0.14

    def attack(p, t):
        """The cap as a whip: back, and its front edge comes down."""
        s = t * 0.62
        asleep(p)
        k = ease(s, (0, 0), (0.07, -0.7, "out"), (HIT, 1.1, "in"), (0.24, 1.0), (0.62, 0))
        shake = settle(s, HIT, 1, 4, 7)
        p.turn("neck", y=24 * k)
        p.turn("cap", y=20 * k)
        p.move("body", 0.30 * max(k, 0), 0, 0)
        cap(p, lambda i: front(i) * -20 * k + 9 * abs(k) + 6 * shake * (-1) ** i, lambda i: front(i) * (46 * ease(s, (0.05, 0), (0.10, 1), (HIT + 0.02, -1.0), (0.38, -0.3), (0.62, 0))) + 9 * shake)

    def cast_cap(p, t):
        """It rears, something swells through it from below, and flies off the front."""
        s = t * 0.65
        asleep(p, 0.01)
        back = ease(s, (0, 0), (0.06, 1, "out"), (0.12, -1.25, "in"), (0.26, -1.0), (0.65, 0))
        p.turn("neck", y=-17 * back)
        p.turn("cap", y=-22 * back)
        p.move("neck", 0, 0, 0.16 * max(back, 0) - 0.10 * max(-back, 0))
        cap(p, lambda i: (10 + 20 * front(i)) * back, lambda i: 26 * back * (0.5 + 0.5 * front(i)) + 9 * settle(s, 0.13, 1, 4, 6))
        bulge = ease(s, (0.0, 0), (0.07, 1), (0.13, 0))
        p.size("cap", (1 + 0.05 * bulge, 1 + 0.05 * bulge, 1 + 0.30 * bulge))
        # the small one is what it throws: there until it is off
        fly = ease(s, (0.09, 0), (0.17, 1, "line"))
        p.size("inner", max(0.01, 0.95 * ease(s, (0.0, 0), (0.06, 1), (0.13, 1), (0.17, 0))))
        p.move("inner", 1.9 * fly, 0, 0.20 * bulge + 0.45 * fly)

    def rooted_pose(p, t, k, live=1.0):
        """k: how far it has planted itself."""
        b = wave(t, 2) * live
        p.move("body", 0, 0, -0.16 * k)
        p.move("neck", 0, 0, -0.34 * k + 0.02 * b)
        cap(p, 8 * k + 2.5 * b, 15 * k + 4 * b)
        skirt(p, 16 * k, 20 * k)
        for i in range(N):
            g = 1 + (0.95 + 0.07 * wave(t, 2, i * 0.3) * live) * k
            c, s_ = abs(math.cos(A[i] + 0.39)), abs(math.sin(A[i] + 0.39))
            p.size(f"root{i}", (1 + (g - 1) * c, 1 + (g - 1) * s_, 1 + 0.25 * k))
            p.move(f"root{i}", 0, 0, 0.10 * k)

    def take_root(p, t):
        """Up, and down with all its weight: what runs out from there is under the ground. The neck alone does it, so that it can walk on."""
        s = t * 0.75
        asleep(p)
        up = ease(s, (0, 0), (0.09, 1, "out"), (0.20, 0, "in"))
        k = ease(s, (0.10, 0), (0.20, 1.16, "in"), (0.30, 1.0), (0.42, 1.0), (0.75, 0))
        rooted_pose(p, 0, k, 0)
        p.move("neck", 0, 0, 0.42 * up)
        cap(p, -26 * up + 7 * settle(s, 0.20, 1, 4, 6), -34 * up + 12 * settle(s, 0.22, 1, 4, 6))

    def cap_ring(p, t):
        """Once round, its edge flung out."""
        s = t * 0.80
        asleep(p)
        turn = 360 * ease(s, (0.05, 0), (0.55, 1, "out"))
        wind = ease(s, (0, 0), (0.06, 1), (0.12, 0))
        k = ease(s, (0.06, 0), (0.16, 1, "out"), (0.42, 0.85), (0.80, 0))
        p.turn("neck", z=-16 * wind + turn)
        p.move("neck", 0, 0, -0.16 * wind + 0.16 * k)
        cap(p, -14 * wind + 17 * k, -20 * wind + 34 * k)
        p.size("cap", (1 + 0.08 * k, 1 + 0.08 * k, 1 - 0.20 * k))
        skirt(p, 15 * k, 24 * k)

    LONG, TOP = 2.4, 0.25

    def fruiting(p, t):
        """It draws itself in; then it turns inside out, and out of the midst stands itself again."""
        s = t * LONG
        low = ease(s, (0, 0), (0.13, 1, "out"), (0.17, 1), (TOP, 0, "in"))
        k = ease(s, (0.15, 0), (TOP + 0.05, 1.10, "in"), (0.5, 1.0), (1.6, 1.0), (2.2, 0))
        p.move("body", 0, 0, -0.16 * low)
        p.move("neck", 0, 0, -0.55 * low + 0.34 * k)
        cap(p, lambda i: -30 * low + (76 + 5 * wave(s, 0.9, i * 0.25)) * k, lambda i: -46 * low + (38 + 9 * wave(s, 0.9, i * 0.25 - 0.1)) * k)
        p.size("cap", (1 + 0.06 * k, 1 + 0.06 * k, 1 + 0.20 * low - 0.30 * k))
        skirt(p, -5 * low + 20 * k, -14 * low + 30 * k)
        for i in range(N):
            g = 1 + 0.6 * k
            c, s_ = abs(math.cos(A[i] + 0.39)), abs(math.sin(A[i] + 0.39))
            p.size(f"root{i}", (1 + (g - 1) * c, 1 + (g - 1) * s_, 1))
        grow = ease(s, (TOP - 0.05, 0), (TOP + 0.28, 1.25, "out"), (TOP + 0.5, 1.10), (1.5, 1.15), (1.9, 0))
        p.size("inner", max(0.01, grow))
        p.turn("inner", z=70 * ease(s, (TOP, 0), (2.0, 1)))

    def hit(p, t):
        s = t * 0.35
        asleep(p)
        k = ease(s, (0, 0), (0.06, 1, "out"), (0.35, 0))
        p.turn("neck", y=-11 * k)
        cap(p, lambda i: -13 * k * (1 + 0.5 * front(i)), lambda i: -24 * k)
        p.size("cap", (1 - 0.05 * k, 1 - 0.05 * k, 1 + 0.08 * k))

    def rise(p, t):
        """First the ground bulges, then the cap stands in it, then all of it."""
        s = t * 1.9
        asleep(p)
        up = ease(s, (0, 0), (0.45, 0.28, "out"), (0.60, 0.25), (1.05, 1.07, "out"), (1.35, 1.0))
        p.move("body", 0, 0, -3.15 * (1 - up))
        shut = ease(s, (0.55, 1), (1.15, -0.25, "out"), (1.5, 0))
        cap(p, -27 * shut, -44 * shut)
        k = 0.55 + 0.45 * ease(s, (0.0, 0), (1.0, 1))
        p.size("cap", (k, k, 1 + 0.15 * shut))
        skirt(p, -10 * shut, -22 * max(shut, 0) + 9 * settle(s, 1.1, 1, 2, 4))
        for i in range(N):
            g = max(0.05, ease(s, (0.85 + 0.03 * i, 0.05), (1.3 + 0.03 * i, 1.15, "out"), (1.6 + 0.03 * i, 1)))
            p.size(f"root{i}", g)

    def death(p, t):
        """As an ink cap goes: the edge runs down, the stem gives, and it lies as a dark round on the ground."""
        s = t * 2.6
        asleep(p)
        jolt = settle(s, 0, 1, 5, 5)
        drop = ease(s, (0.15, 0), (0.9, 0.45), (1.5, 1, "in"))
        fold = ease(s, (0.05, 0), (0.9, 1), (1.45, 0.8), (1.9, 0.06, "out"))
        p.move("neck", 0.25 * drop, 0.10 * drop, -1.72 * drop)
        p.turn("neck", y=26 * ease(s, (0.5, 0), (1.3, 1), (1.7, 0.25)), x=7 * jolt)
        p.move("cap", 0, 0, 0.26 * drop)
        cap(p, lambda i: -40 * fold * (1 + 0.14 * math.sin(i * 2.1)), lambda i: -42 * fold * (1 + 0.2 * math.sin(i * 1.3)))
        flat = ease(s, (1.35, 0), (1.85, 1))
        p.size("cap", (1 + 0.12 * flat, 1 + 0.12 * flat, 1 - 0.62 * flat))
        for i in range(N):
            tilt(p, f"veil{i}", A[i], 74 * drop)
            tilt(p, f"hem{i}", A[i], -34 * drop)
            k = ease(s, (0.3 + 0.07 * i, 0), (1.3 + 0.07 * i, 1))
            p.size(f"root{i}", 1 - 0.45 * k)
            tilt(p, f"tip{i}", A[i] + 0.39, 34 * k * (1 if i % 2 else 0.4))

    m.info["stride"] = 2 * STEP      # a beat
    m.clip("idle", 6.0, idle, True, after(True))
    m.clip("walk", 1.0, walk, True, after(True, (-9, 0, 0)))
    m.clip("attack", 0.62, attack, False, after(False), hit=HIT)
    m.clip("cast_cap", 0.65, cast_cap, False, after(False), hit=0.10, upper="neck")
    m.clip("take_root", 0.75, take_root, False, None, hit=0.20, upper="neck")
    m.clip("cap_ring", 0.80, cap_ring, False, after(False, stiff=60), hit=0.15, upper="neck")
    m.clip("fruiting", LONG, fruiting, False, None, hit=TOP, upper="neck")
    m.clip("hit", 0.35, hit, False, None)
    m.clip("rise", 1.9, rise, False, None)
    m.clip("death", 2.6, death, False, None, fades=[1.9, 2.6])
