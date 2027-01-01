"""The sap wells up and drips, and the woodpecker works: a burst of blows, a look round, another burst, a shake of its wings."""
import math

from model import ease, settle, wave


def clips(m):
    import sap_tap as B
    yaw = math.radians(B.YAW)
    fall = B.SPOUT[2] - 0.34 - 0.28

    def pitch(p, bone, a):
        """Nods (+) about the bird's own side."""
        p.turn(bone, x=-math.sin(yaw) * a, y=math.cos(yaw) * a)

    def sap(p, t, big=1.0):
        k = 1 + 0.02 * wave(t, 3)
        p.size("pool", (1, 1, 1 + 0.25 * big * wave(t, 3)))
        for i in range(3):
            u = (t * 3 + i / 3) % 1.0
            p.size(f"bubble{i}", max(0.001, ease(u, (0, 0), (0.72, 1, "out"), (0.78, 1.25), (0.82, 0)) * big))
        for i in (0, 1):
            u = (t * 4 + i * 0.5) % 1.0
            p.size(f"drop{i}", max(0.001, ease(u, (0, 0), (0.45, 1), (0.66, 1), (0.69, 0))))
            p.move(f"drop{i}", 0, 0, -fall * ease(u, (0, 0), (0.45, 0.03), (0.68, 1, "in")))
        hit = sum(settle((t * 4 + i * 0.5 - 0.67) % 1.0 * 2.0, 0, 1, 2.2, 5) for i in (0, 1))
        p.size("cupful", (1 - 0.03 * hit, 1 - 0.03 * hit, 1 + 0.5 * hit))
        return k

    def burst(s, a, b, rate=7.5):
        return 0.0 if s < a or s > b else 0.5 - 0.5 * math.cos(2 * math.pi * rate * (s - a))

    def idle(p, t):
        s = t * 8.0
        sap(p, t)
        blow = burst(s, 0.8, 1.867) + burst(s, 2.4, 3.2) + burst(s, 5.6, 6.933)
        back = ease(s, (0.5, 0), (0.75, 1), (1.9, 1), (2.1, 0.5), (2.35, 1), (3.2, 1), (3.5, 0), (5.3, 0), (5.55, 1), (6.95, 1), (7.3, 0))
        look = ease(s, (3.5, 0), (3.7, 1), (4.3, 1), (4.45, -0.7), (5.0, -0.7), (5.3, 0))
        tilt = ease(s, (3.8, 0), (3.95, 1), (4.2, 1), (4.35, 0))
        pitch(p, "bird", -10 * back + 14 * blow)
        pitch(p, "birdhead", -16 * back + 30 * blow)
        p.turn("birdhead", z=-62 * look, x=16 * tilt)
        ruffle = ease(s, (7.25, 0), (7.4, 1), (7.75, 1), (7.95, 0)) * (0.7 + 0.3 * math.sin(s * 38))
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"wing.{n}", x=q * 24 * ruffle, z=-q * 10 * ruffle)
        p.turn("twig", x=2.5 * wave(t, 2) + 1.2 * blow, y=2.5 * wave(t, 1, 0.2))
        p.turn("snag", y=0.5 * blow)
        p.turn("handle", z=7 * wave(t, 1))

    def death(p, t):
        """The bird goes; the hoops give, the staves fall out like a flower that opens, and the sap is gone."""
        s = t * 2.4
        jolt = settle(s, 0, 1, 8, 5)
        up = ease(s, (0.05, 0), (1.5, 1, "in"))
        flap = math.sin(s * 30) * ease(s, (0, 0), (0.1, 1))
        p.move("bird", -1.0 * up - 0.3 * ease(s, (0, 0), (0.3, 1, "out")), -1.5 * up, 2.6 * up + 0.15 * ease(s, (0, 0), (0.25, 1, "out")))
        pitch(p, "bird", 50 * ease(s, (0.05, 0), (0.4, 1)))
        p.turn("bird", z=-150 * ease(s, (0.05, 0), (0.5, 1)))
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"wing.{n}", x=q * (70 + 45 * flap) * ease(s, (0, 0), (0.12, 1)))
        p.size("bird", ease(s, (1.1, 1), (1.5, 0.001)))
        gone = ease(s, (0.35, 0), (0.6, -0.25), (1.35, 1, "in"))
        p.size("pool", (1 + 0.25 * max(gone, 0), 1 + 0.25 * max(gone, 0), 1))
        p.move("pool", 0, 0, -1.34 * gone)
        for i in range(B.STAVES):
            a = B.stave_at(i)
            start = 0.45 + 0.05 * ((i * 4) % 9)
            k = ease(s, (start, 0), (start + 0.75, 1, "in")) - 0.05 * settle(s, start + 0.75, 1, 3, 5)
            d = (62, 50, 58, 66, 48, 60, 54, 64, 52)[i] * k
            p.turn(f"stave{i}", x=-math.sin(a) * d, y=math.cos(a) * d)
            p.size(f"stave{i}", (1, 1, 1 - 0.28 * k))
        down = ease(s, (0.3, 0), (1.2, 1, "in"))
        p.size("well", (1 + 0.02 * jolt, 1 + 0.02 * jolt, 1))
        p.size("hoops", (1 + 0.06 * down, 1 + 0.06 * down, 1 - 0.72 * down))
        p.turn("hoops", x=4 * down, y=5 * down)
        p.turn("snag", y=64 * down, x=-16 * down)
        p.move("snag", 0.05 * down, 0, -0.75 * down)
        p.turn("tap", x=46 * down)
        p.move("tap", 0, -0.15 * down, -0.72 * down)
        p.size("cupful", (1, 1, max(0.05, 1 - ease(s, (1.0, 0), (1.7, 1)))))
        p.size("cup", (1 + 0.12 * down, 1 + 0.12 * down, 1 - 0.55 * down))
        for i in range(3):
            p.size(f"bubble{i}", ease(s, (0, 1), (0.3, 1.9, "out"), (0.4, 0.001)))
        for i in (0, 1):
            p.size(f"drop{i}", 0.001)

    m.clip("idle", 8.0, idle, True)
    m.clip("death", 2.4, death, False, fades=[0.4, 2.2])
