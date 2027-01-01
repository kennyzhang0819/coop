"""A drop swells in a bell, falls into the first leaf, which bends under it and lets it go to the next, and so down into the bowl."""
import math

from mathutils import Vector

from model import ease, settle, wave

LAND = (0.13, 0.31, 0.49, 0.67)                     # when the drop is in which leaf; each keeps it for HOLD
HOLD = 0.115
END = 0.845                                         # and when it is in the bowl


def clips(m):
    import dew_still as D
    bell = Vector(D.BELLS[2]) + Vector((0, 0, 0.02))
    bowl = Vector(D.BOWL) + Vector((0, 0, 0.08))

    def falling(a, b, k):
        """Sideways evenly, down ever faster."""
        return Vector((a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k, a.z + (b.z - a.z) * k * k))

    def path(u):
        """Where a drop is at a time of its way, how large, and how much it is drawn out."""
        if u < 0.07:
            return bell, ease(u, (0, 0.001), (0.07, 1)), 1.0 + 0.3 * u / 0.07
        here, t0 = bell, 0.07
        for (a, b, c), t in zip(D.CUPS, LAND):
            hollow, lip = Vector(b) + Vector((0, 0, 0.09)), Vector(c) + Vector((0, 0, 0.02))
            if u < t:
                return falling(here, hollow, (u - t0) / (t - t0)), 1.0, 1.25
            if u < t + HOLD:
                k = (u - t) / HOLD
                s = ease(k, (0.45, 0), (1, 1, "in"))
                squash = 1 - 0.45 * settle(k, 0, 1, 5, 3)
                return hollow.lerp(lip, s), 1.0, squash
            here, t0 = lip, t + HOLD
        if u < END:
            return falling(here, bowl, (u - t0) / (END - t0)), 1.0, 1.25
        return bowl, 0.001, 1.0

    def drops(p, t, n=2):
        """n drops on their way at the same distance from each other; the leaves and the bowl feel them."""
        bent = [0.0] * 4
        ring = 0.0
        for k in range(2):
            u = (t + k / 2) % 1.0
            at, big, long = path(u)
            p.move(f"drop{k}", *at).size(f"drop{k}", (big / math.sqrt(long), big / math.sqrt(long), big * long))
            for i, b in enumerate(LAND):
                x = (u - b) % 1.0
                bent[i] += ease(x, (0, 0), (0.03, 0.7, "out"), (0.05, 0.5), (HOLD, 1.0), (HOLD + 0.025, -0.45, "out"), (HOLD + 0.06, 0.15), (HOLD + 0.10, 0), (1, 0))
            ring += ease((u - END) % 1.0, (0, 0), (0.015, 1, "out"), (0.10, 0), (1, 0))
        for i, b in enumerate(bent):
            q = 1 if D.CUPS[i][1][0] > 0 else -1
            p.turn(f"cup{i}", y=q * 13 * b, x=6 * b)
        p.size("pool", (1 + 0.05 * ring, 1 + 0.05 * ring, 1 + 0.8 * ring))
        p.size("glow", 0.5 + 0.9 * ring)
        return ring

    def sway(p, t):
        for i, a in enumerate((0.8, 1.0, 1.4)):
            p.turn(f"stalk{i}", x=a * wave(t, 1, -0.1 * i), y=a * wave(t, 2, 0.2 - 0.1 * i))
        for i in range(3):
            p.turn(f"bell{i}", x=7 * wave(t, 2, 0.13 * i - 0.2), y=8 * wave(t, 2, 0.17 * i))
        for q, n in ((1, "flagL"), (-1, "flagR")):
            p.turn(n, y=q * 6 * wave(t, 2, 0.3), x=3 * wave(t, 1, 0.2))

    def idle(p, t):
        """The ladybird drinks, starts back when a drop falls, and now and then lifts its wing cases to shake the spray off."""
        sway(p, t)
        drops(p, t)
        sip = ease(t, (0.02, 0), (0.10, 1), (0.30, 1), (0.345, 0, "out"), (0.52, 0), (0.60, 1), (0.80, 1), (0.845, 0, "out"), (1, 0))
        start = ease((t - 0.345) % 0.5, (0, 0), (0.02, 1, "out"), (0.10, 0), (0.5, 0))
        p.turn("beetlehead", y=-20 * sip + 4 * wave(t, 8) * sip, z=14 * ease(t, (0.37, 0), (0.40, 1), (0.46, 1), (0.49, 0)))
        p.move("beetle", 0.035 * start, 0, 0).turn("beetle", y=-7 * sip + 5 * start)
        shake = ease(t, (0.39, 0), (0.42, 1, "out"), (0.47, 1), (0.50, 0))
        b = math.sin(2 * math.pi * 40 * t)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"horn.{s}", x=10 * wave(t, 3, 0.25 * (q > 0)), y=12 * wave(t, 5, 0.3 * (q > 0)) - 25 * start)
            p.turn(f"case.{s}", z=q * 38 * shake, y=-22 * shake)
            p.turn(f"wing.{s}", z=q * (24 + 10 * b) * shake).size(f"wing.{s}", 0.35 + 0.65 * shake)

    def death(p, t):
        """All it holds comes down at once; the stalk sinks winding, leaves hang, and the ladybird opens its wings and is gone."""
        s = t * 2.2
        jolt = settle(s, 0, 1, 5, 4)
        down = ease(s, (0.25, 0), (1.35, 1, "in"))
        j = settle(s, 1.35, 1, 3.5, 6)
        p.turn("stalk0", x=-12 * down + 2 * jolt, y=16 * down)
        p.turn("stalk1", x=-22 * down + 3 * jolt, y=-46 * down - 2 * j)
        p.turn("stalk2", x=34 * down, y=-52 * down - 4 * j)
        p.size("stalk0", (1, 1, 1 - 0.35 * down))
        for i in range(4):
            q = 1 if D.CUPS[i][1][0] > 0 else -1
            k = ease(s, (0.02 + 0.06 * i, 0), (0.20 + 0.06 * i, 1, "out"), (0.45 + 0.06 * i, 0.5), (1.2, 1.25))
            p.turn(f"cup{i}", y=q * 50 * k)
        for i in range(3):
            p.turn(f"bell{i}", x=30 * down, y=(-20 + 20 * i) * down)
        for q, n in ((1, "flagL"), (-1, "flagR")):
            p.turn(n, y=-q * 30 * down)
        for k in range(2):
            a = Vector(D.CUPS[k][2])
            f = ease(s, (0.10 + 0.1 * k, 0), (0.50 + 0.1 * k, 1, "line"))
            at = falling(a, Vector((a.x, a.y - 0.1, 0.08)), f)
            b = ease(s, (0.50 + 0.1 * k, 1), (0.62 + 0.1 * k, 0.001))
            p.move(f"drop{k}", *at).size(f"drop{k}", (b * 1.1, b * 1.1, b))
        flood = ease(s, (0.30, 0), (0.60, 1, "out"), (1.0, 0.3), (1.8, -1))
        p.size("pool", (1 + 0.15 * max(flood, 0), 1 + 0.15 * max(flood, 0), max(0.05, 1 + 1.4 * flood)))
        p.size("bowl", (1 + 0.14 * down, 1 + 0.14 * down, 1 - 0.55 * down))
        p.size("glow", max(1 - down, 0.001))
        wide = ease(s, (0.10, 0), (0.30, 1, "out"))
        up = ease(s, (0.30, 0), (1.9, 1, "in"))
        b = math.sin(s * 44)
        for n, q in (("L", 1), ("R", -1)):
            p.turn(f"case.{n}", z=q * 62 * wide, y=-34 * wide)
            p.turn(f"wing.{n}", z=q * 62 * wide, x=q * 34 * b * wide).size(f"wing.{n}", 0.35 + 1.15 * wide)
        p.move("beetle", 1.3 * up + 0.10 * math.sin(s * 7) * up, -0.9 * up, 2.3 * up + 0.10 * wide).turn("beetle", y=-26 * wide, z=150 * ease(s, (0.25, 0), (0.9, 1)))
        p.size("beetle", ease(s, (1.6, 1), (2.0, 0.001)))
    m.clip("idle", 7.0, idle, True)
    m.clip("death", 2.2, death, False, fades=[0.4, 2.0])
