"""How the Citadel lives: the helm looks about. As it works its visor goes up and the fire shines out, and the gate stands open; to look at
a far place it turns up its face with the visor open."""
from model import ease, hang, settle, wave


def clips(m, flag, plume):
    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
            hang(poses, s, plume, loop, stiff=40, damp=5.0, weight=0.5, wind=(0.6, 1.2, 0.4), limit=26)
        return after

    def lift(p):
        """The helm leans back, so that its face is seen from above, and is bigger than it was built."""
        p.turn("helm", x=-17).move("helm", 0, 0.05, -0.04).size("helm", 1.13)

    def signs(p, smoke, glow):
        p.size("smoke", max(smoke, 0.001)).size("glow", max(glow, 0.001))

    def idle(p, t):
        """To the left, to the right, a moment's nod before it looks ahead again."""
        lift(p)
        yaw = ease(t, (0.06, 0), (0.18, 1), (0.36, 1), (0.52, -0.9), (0.72, -0.9), (0.84, 0))
        p.turn("helm", z=24 * yaw, x=1.5 * wave(t, 2) + 4 * ease(t, (0.84, 0), (0.88, 1), (0.95, 0)))
        p.turn("visor", x=-4 * ease(t, (0.18, 0), (0.20, 1, "out"), (0.25, 0), (0.52, 0), (0.54, 1, "out"), (0.59, 0)))
        signs(p, 0.7, 0.3)

    def work(p, t):
        lift(p)
        up = ease(t, (0.04, 0), (0.14, 1.08, "out"), (0.18, 1), (0.80, 1), (0.90, -0.02, "in"), (0.93, 0.04, "out"), (0.96, 0))
        p.turn("visor", x=-58 * up)
        p.turn("helm", z=9 * wave(t, 1), x=2 * wave(t, 2))
        for i, s in enumerate((1, -1)):
            p.turn(f"door{i}", z=-s * 82 * ease(t, (0.14, 0), (0.26, 1, "out"), (0.72, 1), (0.84, 0)))
        signs(p, 1.0, 0.3 + 0.7 * up)

    def scan(p, t):
        """It throws the visor open and looks as far as it can."""
        lift(p)
        up = ease(t, (0, 0), (0.12, 1.10, "out"), (0.18, 1), (0.78, 1), (0.94, 0, "in"))
        p.turn("visor", x=-62 * up)
        p.turn("helm", x=-13 * ease(t, (0.04, 0), (0.22, 1), (0.70, 1), (0.95, 0)), z=16 * ease(t, (0.25, 0), (0.42, 1), (0.60, -1), (0.78, 0)))
        signs(p, 0.7, 1.0 * up)

    def death(p, t):
        """The keep gives way under the helm; it tips forward, its visor falls open, and it comes to rest over the gate."""
        lift(p)
        s = t * 2.8
        down = ease(s, (0.35, 0), (1.25, 1, "in"))
        j = settle(s, 1.25, 1, 3.2, 6)
        p.move("helm", 0.10 * down, -1.10 * down, -0.95 * down + 0.03 * j).turn("helm", x=38 * down + 4 * j, z=-16 * down, y=9 * down)
        p.turn("visor", x=-50 * ease(s, (1.15, 0), (1.45, 1, "out")) + 16 * ease(s, (1.45, 0), (1.8, 1)))
        sink = ease(s, (0.9, 0), (1.4, 1, "in"))
        p.move("house", 0, 0, -0.34 * sink + 0.02 * settle(s, 1.4, 1, 4, 8)).turn("house", x=2 * sink)
        for i, (x, y, a) in enumerate(((16, -20, 0.5), (14, 24, 0.7), (-18, 20, 0.95), (-20, -16, 0.8))):
            k = ease(s, (a, 0), (a + 0.7, 1, "in"))
            p.turn(f"tower{i}", x=x * k, y=y * k).move(f"tower{i}", 0, 0, -0.20 * k)
        for i, q in enumerate((1, -1)):
            p.turn(f"door{i}", z=-q * 95 * sink, x=10 * sink)
        signs(p, 1 - sink, 1.0)
    m.clip("idle", 8.0, idle, True, trailing(True))
    m.clip("work", 5.0, work, True, trailing(True))
    m.clip("scan", 2.6, scan, False, trailing(False))
    m.clip("death", 2.8, death, False, trailing(False))
