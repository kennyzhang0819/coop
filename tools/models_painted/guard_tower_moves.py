"""How the Guard Tower lives: the telescope goes over the sky, stops, focuses, goes on; when it shoots the bell rings."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m, flag):
    bell = Vector(m.bones["bell"][0])

    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
            hang(poses, s, [("bell", bell + Vector((0, 0, -0.2)))], loop, stiff=20, damp=1.6, weight=14, limit=45)
        return after

    def focus(p, k):
        p.move("draw", -0.11 * k, 0, 0)

    def idle(p, t):
        """Ten seconds: three places in the sky. At each it stops, and the eyepiece is drawn out until it is sharp."""
        z = ease(t, (0, 0), (0.08, 0), (0.20, 48), (0.40, 48), (0.56, -40), (0.78, -40), (0.92, 0), (1, 0))
        up = ease(t, (0, 24), (0.08, 24), (0.20, 40), (0.40, 40), (0.56, 14), (0.66, 14), (0.72, 30), (0.78, 30), (0.92, 24), (1, 24))
        p.turn("head", z=z)
        j = settle((t - 0.20) * 10, 0, 1, 2.2, 3) * (t > 0.20) + settle((t - 0.56) * 10, 0, 1, 2.2, 3) * (t > 0.56) + settle((t - 0.92) * 10, 0, 1, 2.2, 3) * (t > 0.92)
        p.turn("scope", y=-up + 1.2 * j)
        focus(p, ease(t, (0.21, 0), (0.25, 1), (0.28, 0.35), (0.31, 0.6), (0.40, 0.6), (0.46, 0), (0.57, 0), (0.61, 0.9), (0.66, 0.4), (0.78, 0.4), (0.84, 0)))

    def attack(p, t):
        """0.6 s, both racks at once."""
        s = t * 0.6
        kick = ease(s, (0, 0), (0.05, 1, "out"), (0.34, 0))
        p.turn("scope", y=-32 - 7 * kick)
        p.move("scope", -0.045 * kick, 0, 0)
        p.turn("head", x=0.8 * math.sin(s * 40) * kick)
        focus(p, 0.5 - 0.5 * kick)
        load = ease(s, (0.0, 0.001), (0.24, 0.001), (0.25, 1))
        slide = ease(s, (0.24, 1), (0.50, 0, "out"))                                    # the next ones are pushed in from behind
        for n in ("L", "R"):
            p.size(f"rocket{n}", load)
            p.move(f"rocket{n}", -0.42 * slide, 0, 0)

    def death(p, t):
        """The pin breaks; the tube goes down nose first over the railing and takes the gallery with it, and the tower sinks into itself."""
        s = t * 2.0
        nod = ease(s, (0.05, 0), (0.55, 1, "in"))
        j = settle(s, 0.55, 1, 4, 6)
        slip = ease(s, (0.55, 0), (1.10, 1, "in"))
        k = settle(s, 1.10, 1, 4, 6)
        p.turn("scope", y=-24 + 62 * nod - 4 * j + 14 * slip - 3 * k, x=10 * slip)
        p.move("scope", 0.10 * nod + 0.62 * slip, 0, 0.10 * nod - 0.50 * slip)
        focus(p, -0.9 * nod + 1.6 * slip)
        p.turn("head", x=9 * nod - 6 * slip, y=10 * slip)
        sink = ease(s, (0.75, 0), (1.40, 1, "in"))
        p.size("house", (1 + 0.06 * sink, 1 + 0.06 * sink, 1 - 0.50 * sink))
        p.size("head", (1, 1, 1 / (1 - 0.50 * sink)))
        p.turn("house", y=5 * sink, x=-3 * sink)
        for n, q in (("L", 1), ("R", -1)):
            out = ease(s, (0.60, 0), (1.25, 1, "in"))
            p.move(f"rocket{n}", 0.5 * out, q * 0.20 * out, -0.1 * out)
            p.turn(f"rocket{n}", z=q * 40 * out)

    m.clip("idle", 10.0, idle, True, trailing(True))
    m.clip("attack", 0.6, attack, False, trailing(False), hit=0.0)
    m.clip("death", 2.0, death, False, trailing(False))
