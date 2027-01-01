"""How the Oil Pump lives: the wheel goes round, and wheel, rod, beam and horse hang together in every picture."""
import math

from model import ease, hang, settle, wave


def clips(m, flag, pivot, crank, throw, tail, bit):
    arm = tail[0] - pivot[0]
    long = tail[2] - crank[2]

    def at(x, z, tilt):
        """Where a point of the beam is when its front is `tilt` degrees lower."""
        a = math.radians(tilt)
        dx, dz = x - pivot[0], z - pivot[2]
        return pivot[0] + dx * math.cos(a) + dz * math.sin(a), pivot[2] - dx * math.sin(a) + dz * math.cos(a)

    def tilt_for(px, pz):
        lo, hi = -40.0, 40.0                                        # the tail rises as the head goes down
        for _ in range(40):
            mid = (lo + hi) / 2
            x, z = at(tail[0], tail[2], mid)
            if math.hypot(x - px, z - pz) < long:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def pose(p, turns):
        a = 2 * math.pi * turns
        px, pz = crank[0] + throw * math.cos(a), crank[2] + throw * math.sin(a)
        tilt = tilt_for(px, pz)
        p.turn("wheel", y=-360 * turns)
        p.turn("beam", y=tilt)
        x, z = at(tail[0], tail[2], tilt)
        p.move("pitman", px - crank[0] - throw, 0, pz - crank[2]).turn("pitman", y=math.degrees(math.atan2(x - px, z - pz)))
        x, z = at(bit[0], bit[2], tilt)
        p.move("rod", x - bit[0], 0, z - bit[2])
        return tilt

    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
        return after

    def idle(p, t):
        """A gulp runs along the pipe each time the head comes up, and the barrel takes it."""
        pose(p, t)
        u = (t - 0.35) % 1.0
        go = ease(u, (0, 0), (0.42, 1, "line"))
        alive = ease(u, (0, 0), (0.04, 1), (0.38, 1), (0.42, 0), (1, 0))
        p.move("gulp", 0, -0.62 * go, 0).size("gulp", max(alive, 0.001))
        b = ease((u - 0.44) % 1.0, (0, 0), (0.06, 1, "out"), (0.30, 0), (1, 0))
        p.size("drum", (1 + 0.02 * b, 1 + 0.05 * b, 1 + 0.05 * b))
        p.size("steam", max(1.3 * b, 0.001))
        puff = ease(t, (0.0, 0), (0.06, 1, "out"), (0.30, 0), (1, 0))
        p.size("stack", (1 + 0.06 * puff, 1 + 0.06 * puff, 1 - 0.03 * puff)).size("smoke", 0.6 + 0.6 * puff).size("glow", 0.5)

    def death(p, t):
        """The rod breaks, the wheel runs wild, the horse throws up its head and comes down with its nose in the well."""
        s = t * 2.2
        p.turn("wheel", y=-900 * ease(s, (0, 0), (1.6, 1, "out")))
        down = ease(s, (0.40, 0), (0.95, 1, "in"))
        j = settle(s, 0.95, 1, 4, 6)
        up = ease(s, (0, 0), (0.28, 1, "out"), (0.45, 1), (0.60, 0))
        tilt = -22 * up + 40 * down - 3 * j
        p.turn("beam", y=tilt, x=7 * down).move("beam", 0.05 * down, 0, -0.34 * down)
        p.turn("pitman", y=-64 * ease(s, (0.05, 0), (0.7, 1, "in")) + 5 * settle(s, 0.7, 1, 5, 9), x=20 * down)
        x, z = at(bit[0], bit[2], tilt)
        p.move("rod", x - bit[0] + 0.05 * down, 0, max(z - bit[2] - 0.34 * down, -0.9)).turn("rod", y=12 * down)
        sink = ease(s, (0.8, 0), (1.3, 1, "in"))
        p.move("drum", 0.05 * sink, -0.10 * sink, -0.10 * sink).turn("drum", z=-9 * sink, x=14 * sink)
        p.turn("stack", y=-58 * ease(s, (0.5, 0), (1.15, 1, "in")), x=12 * sink)
        p.size("gulp", 0.001).size("smoke", 1 - 0.99 * sink).size("steam", max(1.5 * (1 - sink), 0.001)).size("glow", 1.0)
        p.move("house", 0, 0, -0.05 * sink).turn("house", x=1.5 * sink)
    m.clip("idle", 3.2, idle, True, trailing(True))
    m.clip("death", 2.2, death, False, trailing(False))
