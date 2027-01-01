"""How the Safehouse lives: the guns go to and fro in the slit, now and then the visor is pushed up for a look, and the plume is in the wind."""
import math

from model import ease, hang, settle, wave


def clips(m, flag, feathers):
    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
            hang(poses, s, feathers, loop, stiff=60, damp=4.0, weight=2.0, wind=(5, 2.0, 0), limit=35)
        return after

    def guns(p, t, out=1.0):
        for i in range(4):
            u = ease((t + 0.27 * i) % 1.0, (0, 1), (0.10, 1), (0.14, -0.2, "out"), (0.30, -0.2), (0.38, 1), (1, 1))
            p.turn(f"gun{i}", z=9 * wave(t, 2, 0.21 * i))
            p.move(f"gun{i}", 0, -0.10 * u * out + 0.20 * (1 - out), 0)

    def idle(p, t):
        guns(p, t)
        up = ease(t, (0.55, 0), (0.60, 1, "out"), (0.74, 0.92), (0.775, 0, "in"))
        j = settle((t - 0.775) * 8, 0, 1, 3.4, 5) if t > 0.775 else 0
        p.turn("visor", x=-17 * up + 1.6 * j)
        p.turn("helm", x=-0.5 * up + 0.35 * j)
        for i in range(3):
            p.turn(f"plume{i}a", y=3.5 * wave(t, 4, 0.2 * i), x=3 * wave(t, 3, 0.3 * i))

    def death(p, t):
        """A blow from the front: the visor flies up, the helmet rocks back, comes forward again and goes over on its ear."""
        s = t * 2.2
        rock = ease(s, (0.0, 0), (0.22, 1, "out"), (0.55, 0, "in"))
        over = ease(s, (0.55, 0), (1.20, 1, "in"))
        j = settle(s, 1.20, 1, 3.4, 5)
        p.turn("helm", x=-9 * rock + 7 * over, y=38 * over + 3 * j)
        p.move("helm", 0.10 * over, -0.04 * over, 0.05 * rock - 0.02 * over)
        p.turn("visor", x=-44 * ease(s, (0.02, 0), (0.20, 1, "out"), (0.60, 0.8), (1.20, 1.0), (1.5, 0.7)) + 4 * j)
        guns(p, t, 1 - ease(s, (0.0, 0), (0.25, 1)))
        for i in range(3):
            p.turn(f"plume{i}a", y=16 * over + 8 * j)
        sink = ease(s, (1.20, 0), (1.70, 1))
        p.move("house", 0, 0, -0.05 * sink)

    m.clip("idle", 8.0, idle, True, trailing(True))
    m.clip("death", 2.2, death, False, trailing(False))
