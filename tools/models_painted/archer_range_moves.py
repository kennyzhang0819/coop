"""How the Archery Hall lives: it is windy round it; and when somebody is trained, arrows fly out of the yard into the target."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, fly, hang, settle, tear, wave


def clips(m, flag, out):
    """out: the way the target looks."""
    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
        return after

    def sway(p, t, more=1.0):
        for i in range(7):
            p.turn(f"arrow{i}", x=more * 1.6 * wave(t, 1, 0.13 * i), y=more * 1.6 * wave(t, 1, 0.13 * i + 0.25))

    def idle(p, t):
        sway(p, t)
        p.turn("target", x=0.5 * wave(t, 2))

    def work(p, t):
        """Shot after shot: one from the left, one from the right, the old ones having been pulled out meanwhile."""
        sway(p, t, 1.3)
        knock = 0.0
        for k, (b, hit, side) in enumerate((("shot", 0.18, 1), ("shot2", 0.62, -1))):
            u = (t - hit) % 1.0
            far = ease(u, (0, 0), (0.55, 0), (0.60, 1, "line"), (0.945, 1), (1.0, 0, "line"))        # 1 is away from it
            gone = 0.60 < u < 0.945
            p.move(b, *(out * 1.6 * far + Vector((0.9 * side * far, 0, 0.05 * far))))
            p.size(b, 0.001 if gone else 1.0)
            tremble = math.sin(u * 190) * ease(u, (0, 1), (0.16, 0), (1, 0))
            if not gone:
                p.turn(b, x=5 * tremble)
            knock += ease(u, (0, 0), (0.02, 1, "out"), (0.16, 0), (1, 0))
        p.turn("target", x=5.5 * knock)
        for i, at in ((0, 0.08), (1, 0.56)):                       # now one door, now the other
            p.turn(f"door{i}", z=-78 * ease(t, (at, 0), (at + 0.07, 1, "out"), (at + 0.24, 1), (at + 0.33, 0)))
    torn = {}

    def death(p, t):
        """The quiver topples over the roof and spills its arrows; the roof goes down in the middle."""
        s = t * 2.2
        over = ease(s, (0.05, 0), (0.95, 1, "in"))
        j = settle(s, 0.95, 1, 4, 6)
        p.turn("quiver", y=-62 * over - 3 * j, x=14 * over).move("quiver", 0.05 * over, 0, 0.10 * over)
        sink = ease(s, (0.75, 0), (1.25, 1, "in"))
        p.move("roof", 0, 0.04 * sink, -0.50 * sink).turn("roof", y=5 * sink, x=-4 * sink).size("walls", (1, 1, 1 - 0.50 * sink))
        p.move("house", 0, 0, -0.16 * sink).turn("house", x=3 * sink)
        fall = ease(s, (0.5, 0), (0.95, 1, "in"))
        p.turn("target", x=-52 * fall + 4 * settle(s, 0.95, 1, 5, 8))
        for i in range(7):
            slip = ease(s, (0.30 + 0.05 * i, 0), (1.25 + 0.05 * i, 1, "in"))
            p.move(f"arrow{i}", 0, 0, 0.9 * slip).turn(f"arrow{i}", x=(i * 37 % 50 - 25) * slip, y=(i * 53 % 44 - 22) * slip)
        for i in (0, 1):
            p.turn(f"door{i}", z=-60 * sink, y=14 * sink)
    m.clip("idle", 4.0, idle, True, trailing(True))
    m.clip("work", 2.4, work, True, trailing(True))
    m.clip("death", 2.2, death, False, trailing(False))
