"""How First Light lives: the flower breathes with its light, three moths go round it, and now and then one sits down on the rim."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave

MID = Vector((0, 0.22, 2.12))


def clips(m, rows):
    hinge = [Vector((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0)) for a, *_ in rows]

    def lift(p, i, k):
        """A leaf by degrees about its foot, up when above 0."""
        p.r[f"leaf{i}"] = Matrix.Rotation(math.radians(-k), 3, hinge[i]) @ p.r[f"leaf{i}"]

    def opened(p, k):
        """The lip by degrees, outward."""
        p.turn("lipB", x=-k)
        p.turn("lipL", y=k)
        p.turn("lipR", y=-k)

    def circle(p, i, t, turns, r, high, flap=14, still=0.0):
        a = 2 * math.pi * (turns * t + i / 3)
        s = 1 if turns > 0 else -1
        rr = r * (1 + 0.07 * math.sin(3 * a + i))
        at = MID + Vector((rr * math.cos(a), rr * math.sin(a) * 0.9, high + 0.10 * math.sin(2 * a + 2 * i) + 0.30 * math.sin(a)))            # low in front: seen from above nothing may stand before the spike
        p.put(f"moth{i}", at, (Matrix.Rotation(a + s * math.pi / 2, 3, "Z") @ Matrix.Rotation(math.radians(-s * 22), 3, "X")))
        k = 20 + 42 * math.sin(2 * math.pi * flap * t + i)
        p.turn(f"moth{i}l", x=k)
        p.turn(f"moth{i}r", x=-k)

    def idle(p, t):
        b = wave(t, 3)
        p.turn("stem", x=0.8 * wave(t, 1, 0.1), y=1.0 * wave(t, 1, 0.35))
        p.turn("cup", x=1.2 * wave(t, 1, 0.2), y=1.4 * wave(t, 1, 0.45))
        opened(p, 2.2 * b)
        p.size("glow", (1 + 0.05 * b, 1 + 0.05 * b, 1 + 0.03 * b))
        for i in range(len(rows)):
            lift(p, i, 2.0 * wave(t, 2, 0.17 * i))
        circle(p, 0, t, 3, 1.22, 0.12, 75)
        circle(p, 1, t, -2, 1.38, -0.10, 84)
        circle(p, 2, t, 2, 1.30, 0.30, 78)

    def death(p, t):
        """It gives the light back: one last bright breath, and the flower wilts from the lip down; the moths do not know where to go."""
        s = t * 3.0
        last = ease(s, (0, 0), (0.40, 1, "out"), (0.62, 0, "in"))
        out = ease(s, (0.40, 1), (0.66, 0.02))
        p.size("glow", (max(0.02, out * (1 + 0.35 * last)),) * 3)
        limp = ease(s, (0.55, 0), (1.45, 1))
        fall = ease(s, (0.90, 0), (1.85, 1, "in"))
        j = settle(s, 1.85, 1, 2.6, 5)
        opened(p, 12 * last - 30 * limp)
        p.size("lipB", (1 - 0.25 * limp, 1, 1 - 0.20 * limp))
        p.turn("cup", x=-5 * last + 58 * fall + 3 * j, y=8 * fall)
        p.size("cup", (1 - 0.22 * fall, 1 - 0.22 * fall, 1 - 0.10 * fall))
        p.turn("stem", x=-3 * last + 46 * fall + 3 * j, y=7 * fall)
        p.size("stem", (1 - 0.12 * fall, 1 - 0.12 * fall, 1 - 0.28 * fall))
        for i in range(len(rows)):
            lift(p, i, 9 * last - 24 * ease(s, (0.7 + 0.08 * i, 0), (1.7 + 0.06 * i, 1)))
        far = ease(s, (0.6, 0), (2.9, 1, "in"))
        for i, (turns, r, high) in enumerate(((1.1, 1.22, 0.12), (-0.8, 1.38, -0.10), (0.9, 1.30, 0.30))):
            circle(p, i, t, turns, r * (1 + 1.0 * far), high + 1.3 * far, 28)
            p.size(f"moth{i}", max(0.02, 1 - ease(s, (2.2 + 0.15 * i, 0), (2.8, 1))))

    m.clip("idle", 12.0, idle, True)
    m.clip("death", 3.0, death, False)
