"""How the Ring Dock lives: the trumpets turn in the wind; the dragonfly sits, takes off, goes through the ring and lands again. While something
is made a bud full of light swells in the ring."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave


def clips(m):
    import ring_dock as T
    N, X, U, C = (Vector(v) for v in (T.N, T.X, T.U, T.C))
    home = Vector(T.PERCH) + Vector((0, 0, 0.10))

    def spline(pts, t):
        """Through all of them, t from 0 to 1."""
        n = len(pts) - 1
        k = min(int(t * n), n - 1)
        f = t * n - k
        a, b, c, d = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, n)]
        return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - 3 * c + d - a) * f ** 3)

    # up, out in front, through the ring to the back, over it, home
    WAY = [home, home + Vector((0.25, -0.15, 0.45)), C + N * 1.05 + X * 0.55 + U * 0.35, C + N * 0.95 - X * 0.10 - U * 0.10, C - N * 0.05, C - N * 0.75 - U * 0.05 + X * 0.15, C - N * 0.85 + X * 0.75 + U * 0.75,
           home + Vector((0.55, 0.45, 0.45)), home + Vector((0.10, 0.30, 0.35)), home]

    def wings(p, t, beats, up=0.0, fan=0.0):
        """Four of them, the hind pair half a beat behind; up: how far they stand over its back."""
        for s, n in ((1, "L"), (-1, "R")):
            for j in (0, 1):
                k = up + fan * math.sin(2 * math.pi * beats * t + j * math.pi)
                p.turn(f"wing{n}{j}", y=-s * k)

    def wind(p, t, much=1.0):
        p.turn("ring", x=0.8 * much * wave(t, 2, 0.1), y=0.8 * much * wave(t, 1, 0.3))
        for i in range(7):
            p.turn(f"leaf{i}", x=4 * much * wave(t, 4, 0.17 * i), y=5 * much * wave(t, 3, 0.29 * i))
        for i in range(5):
            p.turn(f"horn{i}", x=3.5 * much * wave(t, 2, 0.21 * i), z=5 * much * wave(t, 3, 0.13 * i))

    def idle(p, t):
        s = t * 12
        p.size("bud", 0.001)
        wind(p, t)
        a, b = 5.0, 9.4
        if a < s < b:
            k = (s - a) / (b - a)
            k = k * k * (3 - 2 * k) * 0.55 + k * 0.45
            at = spline(WAY, k)
            ahead = spline(WAY, min(1.0, k + 0.02)) - spline(WAY, max(0.0, k - 0.02))
            yaw = math.atan2(ahead.x, -ahead.y) if ahead.length > 1e-5 else 0.0
            calm = ease(k, (0, 0), (0.14, 1), (0.80, 1), (1, 0))
            pitch = max(-50, min(50, math.degrees(math.atan2(ahead.z, math.hypot(ahead.x, ahead.y) + 1e-5)))) * calm
            turn = math.degrees(yaw)
            # it does not spin round to land: it lets itself down backward
            turn *= ease(k, (0, 0), (0.12, 1), (0.74, 1), (0.90, 0), (1, 0))
            R = Matrix.Rotation(math.radians(turn), 3, "Z") @ Matrix.Rotation(math.radians(-pitch), 3, "X")
            p.put("fly", at, R)
            wings(p, t, 150, 6, 34 * ease(s, (a, 0.4), (a + 0.2, 1), (b - 0.2, 1), (b, 0.4)))
            near = ease(k, (0.38, 0), (0.45, 1), (0.60, 0))
            for i in range(5):
                p.turn(f"horn{i}", x=-10 * near)
        else:
            rest = ease(s, (0, 1), (4.3, 1), (5.0, 0), (9.4, 0), (10.0, 1), (12, 1))
            shiver = ease(s, (4.3, 0), (4.6, 1), (5.0, 1)) if s < a else 0.0
            look = ease(s, (1.0, 0), (1.3, 22), (2.2, 22), (2.5, -18), (3.3, -18), (3.6, 0))
            p.turn("fly", z=look, x=2.5 * wave(t, 6) * rest)
            wings(p, t, 150, 8 * wave(t, 6) * rest, 14 * shiver)
            if s > b:
                p.move("fly", 0, 0, -0.03 * settle(s, b, 1, 4, 6))

    def work(p, t):
        """It grows: round and round, larger with each breath; the trumpets sound and the dragonfly stands over it in the air."""
        s = t * 4
        wind(p, t, 1.4)
        beat = 0.5 - 0.5 * math.cos(2 * math.pi * 2 * t)
        p.r["bud"] = Matrix.Rotation(0.30 * math.sin(2 * math.pi * t), 3, N) @ p.r["bud"]
        p.size("bud", 0.88 + 0.22 * beat)
        p.move("bud", 0, 0, 0.05 * math.sin(2 * math.pi * 2 * t))
        for i in range(5):
            q = max(0.0, math.cos(2 * math.pi * (2 * t - i / 5))) ** 2
            p.size(f"horn{i}", 1 + 0.16 * q)
        a = 2 * math.pi * t
        p.put("fly", home + Vector((0.30 * math.sin(a), 0.10 * math.cos(a), 0.22 + 0.06 * math.sin(2 * a))), Matrix.Rotation(0.35 * math.sin(a), 3, "Z"))
        wings(p, t, 52, 6, 34)

    def death(p, t):
        """The trumpets shut; the dragonfly is off; the hoop unwinds, falls forward and lies."""
        s = t * 3.0
        p.size("bud", 0.001)
        away = ease(s, (0.30, 0), (1.9, 1, "in"))
        if s < 0.3:
            wings(p, t, 60, 4, 30 * ease(s, (0.05, 0), (0.25, 1)))
        else:
            p.put("fly", home + Vector((-1.9 * away, -0.6 * away, 0.25 * ease(s, (0.3, 0), (0.6, 1)) + 1.9 * away)), Matrix.Rotation(-0.9 * ease(s, (0.3, 0), (0.8, 1)), 3, "Z") @ Matrix.Rotation(math.radians(-14 * away), 3, "X"))
            wings(p, t, 60, 6, 34)
            p.size("fly", max(0.02, 1 - ease(s, (1.7, 0), (2.2, 1))))
        for i in range(5):
            w = ease(s, (0.15 + 0.10 * i, 0), (0.55 + 0.10 * i, 1))
            p.size(f"horn{i}", 1 - 0.52 * w)
            p.turn(f"horn{i}", x=18 * w)
        crack = ease(s, (0.75, 0), (0.90, 1, "out"))
        fall = ease(s, (1.05, 0), (1.80, 1, "in"))
        j = settle(s, 1.80, 1, 3.5, 5)
        p.turn("ring", y=5 * crack - 3 * fall, x=-5 * crack + 42 * fall + 4 * j)
        p.move("ring", 0.05 * crack, -0.16 * fall, -1.32 * fall)
        p.size("ring", (1 + 0.05 * fall, 1 + 0.05 * fall, 1 - 0.12 * fall))
        sink = ease(s, (1.15, 0), (1.95, 1, "in"))
        p.size("arms", (1 + 0.10 * sink, 1 + 0.10 * sink, 1 - 0.60 * sink))
        for i in range(7):
            w = ease(s, (1.0 + 0.1 * i, 0), (1.9 + 0.1 * i, 1))
            p.size(f"leaf{i}", 1 - 0.35 * w)
            p.turn(f"leaf{i}", x=30 * w)

    m.clip("idle", 12.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 3.0, death, False)
