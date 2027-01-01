"""How the Cruiser moves: slowly, and everything on it a little later than the hull. The oars go in a wave from bow to stern."""
import math

from mathutils import Vector

from men import turn
from model import ease, hang, settle, tear, wave


def clips(m, flag, n):
    def trailing(loop, wind):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=3.0, wind=wind, limit=70)
        return after

    def row(p, t, beats=1, reach=20, dip=13, lift=4.0, lag=0.07):
        """Forward through the air, back through the light: the stroke takes its time, the return is quick."""
        for i in range(n):
            for s, q in (("L", 1), ("R", -1)):
                u = (beats * t - lag * i) % 1.0
                if u < 0.58:
                    k = ease(u / 0.58, (0, 1), (1, -1))
                    d = ease(u / 0.58, (0, 0), (0.18, 1), (0.82, 1), (1, 0))
                else:
                    k = ease((u - 0.58) / 0.42, (0, -1), (1, 1))
                    d = -0.7 * math.sin(math.pi * (u - 0.58) / 0.42)
                p.turn(f"oar{i}.{s}", x=-q * (dip * d - lift), z=-q * reach * k)

    def sail(p, t, heave=0.05, roll=2.0, pitch=1.2):
        p.move("ship", 0, 0, heave * wave(t, 1))
        p.turn("ship", x=roll * wave(t, 1, 0.2), y=pitch * wave(t, 1, 0.35))

    def face(p, open_=0.0, out=0.0, nod=0.0, turn_=0.0, wag=0.0):
        p.turn("head", y=nod, z=turn_)
        p.turn("jaw", y=34 * open_ + wag)
        p.move("cannon", 0.56 * out, 0, 0.16 * out)
        p.turn("moustache", y=-9 * open_ - 0.5 * wag)

    def idle(p, t):
        """The king looks over his land; he grumbles into his beard."""
        sail(p, t)
        row(p, t, 2, 9, 7, 2.0, 0.05)
        yaw = ease(t, (0.05, 0), (0.18, 8), (0.36, 8), (0.52, -8), (0.74, -8), (0.9, 0))
        mumble = math.sin(t * 2 * math.pi * 14) * ease(t, (0.38, 0), (0.42, 1), (0.50, 0.4), (0.54, 1), (0.60, 0))
        face(p, 0.05 * max(0, mumble), 0, 1.5 * wave(t, 1, 0.4), yaw, 4 * mumble)

    def walk(p, t):
        """Each stroke pulls the hull on and lifts the bow."""
        p.move("ship", 0.05 * wave(t, 1, -0.10), 0, 0.03 * wave(t, 1, 0.1))
        p.turn("ship", y=2.0 + 1.6 * wave(t, 1, 0.05), x=0.8 * wave(t, 1, 0.3))
        row(p, t, 1, 27, 17, 5.0, 0.06)
        face(p, 0, 0, -2 + 1.2 * wave(t, 1, 0.2), 0, 2.5 * wave(t, 1, 0.3))

    def attack(p, t):
        """While his eyes burn he leans into it and shakes."""
        sail(p, t, 0.02, 0.8, 0.5)
        row(p, t, 1, 6, 5, 2.0, 0.05)
        q = math.sin(t * 2 * math.pi * 9)
        face(p, 0.06, 0, 4 + 0.7 * q, 0, 1.6 * math.sin(t * 2 * math.pi * 7))

    def yamato(p, t):
        """All oars out and still. The king throws back his head, opens his mouth, and the cannon comes out of it; the shot drives the
        whole ship astern, and he shuts it with a clap."""
        s = t * 3.3
        hit = 2.1
        back = ease(s, (0, 0), (0.45, 1), (1.2, 1), (1.55, 0))
        gape = ease(s, (0.25, 0), (0.75, 1.12, "out"), (0.95, 1), (2.75, 1), (2.90, -0.08, "in"), (3.0, 0.12, "out"), (3.1, 0))
        out = ease(s, (0.75, 0), (1.15, 0.5, "out"), (1.25, 0.5), (1.65, 1, "out"), (hit, 1), (hit + 0.05, 0.25, "out"), (2.45, 0.45), (2.75, 0))
        charge = ease(s, (1.3, 0), (2.05, 1), (hit, 0))
        kick = ease(s, (hit, 0), (hit + 0.10, 1, "out"), (3.3, 0))
        j = settle(s, hit + 0.10, 1, 2.2, 3)
        q = math.sin(s * 70) * charge
        p.move("ship", -0.34 * kick + 0.05 * charge, 0, 0.012 * q + 0.05 * kick)
        p.turn("ship", y=-3 * back - 8 * kick - 2 * j, x=0.5 * q)
        for i in range(n):
            for side, k in (("L", 1), ("R", -1)):
                a = ease(s, (0.05 * i, 0), (0.5 + 0.05 * i, 1), (hit, 1), (hit + 0.12, 2.2, "out"), (3.2, 0))
                p.turn(f"oar{i}.{side}", x=k * (12 * a + 1.5 * q), z=-k * (16 - 7 * i) * a)
        face(p, gape, out, -17 * back + 3 * charge + 0.8 * q - 7 * kick, 0, 0)

    def jump(p, t):
        """The oars are drawn in one pair after another and laid along the hull; it trembles, rears, and is gone at the last beat."""
        s = t * 3.3
        for i in range(n):
            a = ease(s, (0.10 + 0.16 * i, 0), (0.55 + 0.16 * i, 1), (3.02, 1), (3.25, 0))
            for side, q in (("L", 1), ("R", -1)):
                p.turn(f"oar{i}.{side}", x=q * 20 * a, z=q * 62 * a)
        hum = ease(s, (0.9, 0), (2.9, 1), (3.05, 0))
        q = math.sin(s * (30 + 14 * s)) * hum
        rear = ease(s, (1.6, 0), (2.8, 1), (2.95, -0.8, "in"), (3.3, 0))
        dash = ease(s, (2.82, 0), (2.97, 1, "in"), (3.05, -0.35, "out"), (3.3, 0))
        p.move("ship", -0.16 * max(rear, 0) + 0.55 * dash, 0, 0.10 * hum + 0.012 * q)
        p.turn("ship", y=-9 * rear, x=1.2 * q)
        p.size("ship", (1 + 0.16 * max(dash, 0), 1 - 0.10 * max(dash, 0), 1 - 0.10 * max(dash, 0)))
        face(p, 0.10 * hum, 0, -8 * hum, 0, 2 * q)

    def death(p, t):
        """It goes down by the head, slowly, rowing to the last; then it strikes, and the king's crown goes under."""
        s = t * 3.0
        fall = ease(s, (0.1, 0), (1.72, 1, "in"))
        j = settle(s, 1.72, 1, 3, 5)
        roll = ease(s, (0.4, 0), (1.9, 1))
        p.move("ship", 0.45 * fall, 0, -0.43 * fall + 0.05 * abs(j))
        p.turn("ship", y=15 * ease(s, (0.1, 0), (1.3, 1), (1.72, 0.9), (2.3, 0.18, "in")) + 2 * j, x=17 * roll + 3 * j, z=16 * fall)
        for i in range(n):
            for side, q in (("L", 1), ("R", -1)):
                wild = math.sin(s * 9 + i * 1.3 + q) * (1 - fall)
                up = ease(s, (1.68, 0), (1.85, 1, "out"))
                p.turn(f"oar{i}.{side}", x=q * (18 * wild + (30 if side == "R" else 5) * up + 3 * j), z=-q * (24 * math.cos(s * 9 + i * 1.3) * (1 - fall) + (i * 11 - 24) * up))
        groan = ease(s, (0.2, 0), (0.6, 1), (1.6, 0.8), (1.8, 0.1))
        face(p, 0.8 * groan, 0.15 * groan, -14 * groan + 22 * ease(s, (1.75, 0), (2.5, 1)), 9 * roll, 0)
    torn = {}

    def burst(p, t):
        """The powder amidships: she breaks in two, and the king's head flies on alone."""
        s = t * 2.2
        bits = [("fore", (0.7, 0.25, 2.2), (20, 60, 30), 0.44, turn(x=24, y=12, z=20)), ("aft", (-0.9, -0.3, 2.5), (-30, -70, -25), 0.46, turn(x=-28, y=-10, z=-16)), ("head", (2.6, 0.4, 4.2), (80, 330, 90), 0.34, turn(x=78, z=30)),
                ("flag0", (-1.8, 0.6, 4.6), (90, 200, 100), 0.04, turn(x=88))]
        for i, side, v in ((0, "L", (1.2, 2.6, 4.0)), (1, "R", (0.5, -2.9, 4.4)), (2, "L", (-0.4, 2.8, 4.8)), (3, "R", (-1.3, -2.4, 4.0)), (4, "L", (-1.7, 2.1, 3.8))):
            bits.append((f"oar{i}.{side}", v, (300, 260, 340), 0.04, turn(z=40 * i)))
        tear(p, s, torn, bits)

    def burnt(p, t):
        """Fire from stem to stern: pair after pair the oars go out and drop, she settles level, and the keep caves in on the hull."""
        s = t * 3.0
        fall = ease(s, (0.35, 0), (1.72, 1, "in"))
        j = settle(s, 1.72, 1, 3, 5)
        q = math.sin(s * 31) * ease(s, (0, 0), (0.2, 1), (1.6, 0.5), (1.7, 0))
        p.move("ship", 0, 0, -0.44 * fall + 0.04 * abs(j))
        p.turn("ship", x=1.2 * q + 7 * math.sin(s * 3.1) * (1 - fall) - 8 * ease(s, (1.7, 0), (2.3, 1)), y=-5 * math.sin(math.pi * min(s / 1.72, 1)) + 1.5 * j, z=-10 * fall)
        for i in range(n):
            g = ease(s, (0.25 * i, 0), (0.25 * i + 0.35, 1, "in"))
            for side, k in (("L", 1), ("R", -1)):
                p.turn(f"oar{i}.{side}", x=-k * (46 * g * (1 - ease(s, (1.6, 0), (1.8, 0.75)))), z=-k * 18 * math.sin(s * 7 + i) * (1 - g))
        cave = ease(s, (1.9, 0), (2.5, 1, "in"))
        p.turn("aft", y=-7 * cave, x=5 * cave).move("aft", 0, 0, -0.05 * cave)
        roar = ease(s, (0.1, 0), (0.35, 1), (1.3, 1), (1.9, 0.25))
        face(p, roar, 0.3 * roar, -20 * roar + 16 * cave + 1.5 * q, 0, 0)
    wind = (-3.0, 0.4, 0.5)
    m.clip("idle", 6.0, idle, True, trailing(True, wind))
    m.clip("walk", 1.9, walk, True, trailing(True, (-10, 0, 1)))
    m.clip("attack", 2.0, attack, True, trailing(True, wind), hit=0.0, upper="head")
    m.clip("yamato", 3.3, yamato, False, trailing(False, wind), hit=2.1)
    m.clip("yamato_free", 3.3, yamato, False, trailing(False, wind), hit=2.1)
    m.clip("jump", 3.3, jump, False, trailing(False, wind), hit=3.0)
    m.clip("death", 3.0, death, False, trailing(False, (0, 0, 3)))
    m.clip("death2", 2.2, burst, False)
    m.clip("death3", 3.0, burnt, False, trailing(False, (0, 0, 4)))
