"""How the Ore Drill lives: three quick knocks, then it leans in and drills, draws back and looks at its work. Idle it sits up, still."""
import math

from mathutils import Matrix, Vector

from model import ease, fly, settle, wave

UP = -34                                               # degrees it leans back when it has nothing to do
OVER = Matrix.Rotation(math.radians(-38.5), 3, "Y")     # from upright to the way the key points


def clips(m, tip, hip):
    def wind(p, turns):
        a = 2 * math.pi * turns
        p.to("key", p.world("body")[0] @ Matrix.Rotation(a, 3, OVER @ Vector((0, 0, 1))))

    def pose(p, lean, nod, spin, turns):
        """lean: of the whole bird, 0 is the blow; nod: of its head against that."""
        p.turn("body", y=lean).turn("head", y=nod).turn("bit", z=360 * spin)
        wind(p, turns)

    def idle(p, t):
        pose(p, UP - 4 + 0.7 * wave(t, 1), 20, 0, 0)
        p.turn("head", z=9 * ease(t, (0, 0), (0.42, 0), (0.47, 1), (0.62, 1), (0.67, -0.8), (0.80, -0.8), (0.86, 0), (1, 0)))
        p.size("sparks", 0.001)

    def work(p, t):
        s = t * 3.2
        k = -24.0
        lean = ease(s, (0.0, k), (0.10, 0, "in"), (0.22, k * 0.62, "out"), (0.32, 0, "in"), (0.44, k * 0.62, "out"), (0.54, 0, "in"), (0.66, k * 0.62, "out"), (0.78, 1, "in"),
                    (1.00, 2), (1.85, 6), (1.95, 6), (2.35, k - 5), (2.75, k), (3.2, k))
        press = ease(s, (0.78, 0), (0.95, 1), (1.85, 1), (1.98, 0), (3.2, 0))
        shake = press * 0.7 * math.sin(s * 2 * math.pi * 10)
        nod = -lean * 0.35 + 9 * ease(s, (1.95, 0), (2.35, 1), (2.90, 1), (3.2, 0)) + shake
        spin = ease(s, (0.0, 0), (0.70, 0.4, "line"), (0.95, 1.0, "line"), (1.85, 7.0, "line"), (2.35, 8.0, "out"), (3.2, 8.0))
        pose(p, lean + shake, nod, spin, t)
        p.turn("head", x=7 * ease(s, (2.2, 0), (2.5, 1), (2.85, 1), (3.1, 0)))
        knock = max(ease(s, (at - 0.01, 0), (at + 0.01, 1), (at + 0.10, 0)) for at in (0.10, 0.32, 0.54))
        burst = max(ease(s, (at - 0.01, 0), (at + 0.10, 1, "out"), (at + 0.19, 1), (at + 0.20, 0)) for at in (0.10, 0.32, 0.54))
        fizz = press * (0.55 + 0.45 * (s * 9 % 1.0))
        p.size("sparks", max(burst, fizz, 0.001)).turn("sparks", z=60 * math.floor(s * 9) * (press > 0))
        p.turn("post", y=0.9 * max(knock, 0) + 0.4 * shake)

    def death(p, t):
        """The post breaks, it falls forward on its beak and stays stuck, the key runs down and flies off."""
        s = t * 2.0
        up = ease(s, (0, 0), (0.25, 1, "out"), (0.45, 1), (0.7, 0))
        down = ease(s, (0.35, 0), (0.95, 1, "in"))
        j = settle(s, 0.95, 1, 5, 7)
        pose(p, -30 * up + 30 * down + 3 * j, 12 * up - 38 * down, 3 * ease(s, (0, 0), (1.0, 1, "out")), -5 * ease(s, (0, 0), (0.9, 1, "line")))
        p.turn("post", y=27 * down + 2 * j, x=6 * down).move("post", 0, 0, -0.10 * down)
        p.turn("bit", x=10 * down)
        if s > 0.62:
            fly(p, "key", s, 0.62, (-0.50, 0.27, 1.95), (-1.3, -0.5, 1.6), (40, -420, 60), 0.10)
        p.size("sparks", 0.001)
    m.clip("idle", 5.0, idle, True)
    m.clip("work", 3.2, work, True)
    m.clip("death", 2.0, death, False)
