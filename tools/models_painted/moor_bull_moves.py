"""What the Moor Bull has beside the Rhino's clips: the slam. One sees it coming, for that is what it is for."""
import math

from mathutils import Vector

from beasts_gait import quadruped
from model import ease, hang, settle


def clips(m):
    legs, rest = quadruped(m, 0.10, 0.10)

    def after(poses, seconds):
        hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["tail2"] + Vector((-0.25, 0, -0.2)))], False, stiff=90, damp=7, weight=3, limit=40)

    def slam(p, t):
        """Lowers the head and scrapes, gathers himself, goes up, hangs there against the sky, and comes down with everything."""
        s = t * 2.1
        scrape = ease(s, (0, 0), (0.10, 1), (0.42, 1), (0.55, 0))
        paw = scrape * math.sin(s * 17)
        up = ease(s, (0.48, 0), (0.86, 1, "out"), (1.24, 1.06), (1.40, 0, "in"))
        squat = ease(s, (0.40, 0), (0.55, 1), (0.80, 0.2), (1.35, 0)) 
        hit = ease(s, (1.36, 0), (1.42, 1, "out"), (1.62, 0.7), (2.05, 0))
        jar = settle(s, 1.40, 1, 5, 6)
        p.move("body", -0.42 * up - 0.05 * squat + 0.06 * hit, 0, 0.40 * up - 0.09 * squat - 0.17 * hit + 0.03 * jar)
        p.turn("body", y=-44 * up - 5 * squat + 5 * hit + 2 * jar)
        p.turn("chest", y=-10 * up + 6 * hit + 7 * scrape, z=5 * paw)
        p.turn("head", y=20 * scrape + 24 * up - 32 * ease(s, (0.9, 0), (1.2, 1), (1.36, 0)) + 20 * hit + 5 * jar, z=-9 * paw)
        p.turn("jaw", y=26 * ease(s, (0.6, 0), (0.9, 1), (1.36, 1), (1.5, 0)))
        for q in "LR":
            p.turn(f"ear.{q}", y=-26 * max(scrape, up))
        for i in range(5):
            p.turn(f"slate{i}", y=-(7 - i) * hit - 5 * jar * (1 if i % 2 else -1))
        for i in range(4):
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"side{i}.{q}", x=-d * (9 * hit + 7 * jar))
        kick = ease(s, (0.95, 0), (1.20, 1), (1.36, 0))
        legs.set(p, "F.R", x=-0.16 * max(0, paw) + 0.16 * max(0, -paw), z=0.10 * max(0, -paw) * scrape) if up < 0.02 else None
        if up < 0.02:
            legs.set(p, "F.L", x=0.07 * hit)
            legs.set(p, "B.L", x=-0.04 * squat)
            legs.set(p, "B.R", x=0.04 * squat)
        else:
            for q, j in (("L", 1.0), ("R", 0.82)):
                p.turn(f"legF.{q}", y=(-34 * j - 22 * kick) * up)
                p.turn(f"foreF.{q}", y=(74 * j - 46 * kick) * up)
                p.turn(f"pawF.{q}", y=30 * up)
            legs.set(p, "B.L", x=-0.03 * up, y=0.06 * up)
            legs.set(p, "B.R", x=0.05 * up, y=-0.06 * up)
    m.clip("slam", 2.1, slam, False, after, hit=1.4)
