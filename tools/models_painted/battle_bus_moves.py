"""How Night Freight moves: like a beast on a lead. The lamp goes first, the skull snaps at it with every turn of the wheels."""
from blight_moves import *


def clips(m):
    import battle_bus as B
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    LONG = (Vector(B.LIGHT) - Vector(B.TOP)).length

    def dangles(loop, wind=(0, 0, 0), stiff=9, floor=None):
        return lambda poses, seconds: hang(poses, seconds, [("bud", rest["bud"] + Vector((0, 0, -LONG)))], loop, stiff=stiff, damp=2.4, weight=12, wind=wind, limit=80, floor=floor)

    def idle(p, t):
        """Under steam: the boiler breathes, the jaw works on nothing; twice it starts toward the lamp, and the lamp draws back."""
        b = wave(t, 2)
        snap = ease(t, (0.52, 0), (0.56, 1, "in"), (0.60, 0.2), (0.64, 1, "in"), (0.72, 0))
        lunge = ease(t, (0.48, 0), (0.56, 1), (0.66, 0.9), (0.80, 0))
        p.move("body", 0.06 * lunge, 0, 0.010 * wave(t, 12))
        p.turn("body", y=0.8 * lunge)
        p.size("boiler", (1, 1 + 0.018 * b, 1 + 0.018 * b))
        p.turn("head", y=-5 * lunge + 1.5 * b, z=7 * wave(t, 1, 0.1) * (1 - lunge))
        p.turn("jaw", y=6 + 4 * b + 26 * lunge * (1 - snap))
        p.turn("stalk1", x=4 * wave(t, 1, 0.3), y=2 * b - 9 * lunge)
        p.turn("stalk2", y=3 * wave(t, 2, 0.15) - 12 * lunge, z=5 * wave(t, 1, 0.2))
        p.turn("cab", x=0.5 * wave(t, 3))
        p.turn("bell", y=5 * wave(t, 2, 0.2))

    def wheels(p, a, lift=0.0):
        for n, k in (("A", 1), ("B", 1), ("C", 2)):
            p.turn(f"wheel{n}", y=a * k)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.move("rod", 0.25 * s, 0, 0.25 * c - 0.25)

    def walk(p, t):
        """One turn of the great wheels: two strokes of the rod, two bites."""
        wheels(p, 360 * t)
        b = wave(t, 2)
        p.move("body", 0.02 * wave(t, 2, 0.1), 0, 0.020 * wave(t, 4))
        p.turn("body", x=1.3 * wave(t, 1), y=0.6 * wave(t, 2, 0.2))
        p.size("boiler", (1, 1 + 0.02 * b, 1 + 0.02 * b))
        bite = ease((2 * t) % 1, (0, 0), (0.42, 1), (0.58, -0.06, "in"), (0.70, 0.08), (0.80, 0), (1, 0))
        p.turn("head", y=-7 * bite + 2, x=-1.2 * wave(t, 1))
        p.turn("jaw", y=3 + 26 * bite)
        p.turn("stalk1", y=4 + 3 * wave(t, 2, 0.1), x=3 * wave(t, 1, 0.1))
        p.turn("stalk2", y=5 + 5 * wave(t, 2, 0.2), z=3 * wave(t, 1, 0.2))
        p.turn("cab", x=-1.8 * wave(t, 1, 0.08), y=0.6 * wave(t, 2, 0.35))
        p.turn("bell", y=26 * wave(t, 2, 0.1))

    def derail(p, t):
        """The lamp goes out; blind, it bites into the track, rears over its own jaw and lies down on its side."""
        s = t * 2.8
        dig = ease(s, (0.12, 0), (0.42, 1, "in"))
        buck = ease(s, (0.42, 0), (0.80, 1, "out"), (1.25, 0, "in"))
        fall = ease(s, (0.72, 0), (1.45, 1, "in"))
        j = settle(s, 1.45, 1, 3.0, 5)
        turn_ = ease(s, (0.0, 0), (1.45, 300, "out"), (2.4, 420, "out"))
        p.move("body", 0.35 * ease(s, (0, 0), (0.42, 1)) + 0.15 * fall, -0.72 * fall, -0.10 * dig + 0.34 * buck + 0.10 * fall + 0.05 * max(j, 0))
        p.turn("body", y=5 * dig + 8 * buck - 3 * fall, x=78 * fall - 4 * j, z=-9 * fall)
        p.turn("head", y=12 * dig - 14 * fall + 4 * j, z=10 * fall)
        p.turn("jaw", y=34 * ease(s, (0, 0), (0.2, 1), (0.42, 0.1, "in"), (0.9, 0.9), (1.5, 0.6)))
        p.turn("stalk1", y=16 * dig + 34 * ease(s, (0.3, 0), (1.5, 1)), x=12 * fall)
        p.turn("stalk2", y=18 * dig + 30 * ease(s, (0.3, 0), (1.6, 1)))
        p.turn("cab", x=7 * fall + 4 * j, y=-4 * buck)
        p.turn("bell", y=60 * math.sin(s * 11) * ease(s, (0, 1), (1.4, 1), (2.6, 0)))
        p.size("bud", ease(s, (0.0, 1), (0.10, 1.4), (0.18, 0.7)))
        up = p.world("body")
        for n, k in (("A", 1), ("B", 1), ("C", 2)):                          # axles stay with the frame
            at = up[1] + up[0] @ (rest[f"wheel{n}"] - rest["body"])
            p.put(f"wheel{n}", at, up[0] @ Matrix.Rotation(math.radians(turn_ * k), 3, "Y"))
        p.put("rod", up[1] + up[0] @ (rest["rod"] - rest["body"] + Vector((0.25 * math.sin(math.radians(turn_)), 0, 0.25 * math.cos(math.radians(turn_)) - 0.25))), up[0])

    kept = {}

    def burst(p, t):
        """The boiler goes up: skull, chapel and wheels each their own way; the frame stays on the track."""
        s = t * 2.2
        if s <= 0.14:
            p.size("boiler", 1 + 0.16 * ease(s, (0, 0), (0.14, 1, "in")))
            p.turn("jaw", y=40 * ease(s, (0, 0), (0.14, 1)))
            kept.clear()
            kept.update({b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("head", "cab", "boiler", "wheelA", "wheelB", "wheelC", "rod", "stalk1")})
            return
        up = math.sin(math.pi * ease(s, (0.14, 0), (0.60, 1, "line")))
        p.move("body", -0.10, 0, 0.22 * up - 0.24 * ease(s, (0.14, 0), (0.7, 1)))
        p.turn("body", y=-5 * up, x=3 * ease(s, (0.14, 0), (0.7, 1)))
        for b, v, spin, fl, end in (("head", (1.5, 1.0, 4.0), (60, 170, 40), 0.62, turn(x=64, y=14, z=28)), ("cab", (-1.5, -1.1, 3.4), (-90, -50, 30), 0.72, turn(x=-98, z=16)),
                                    ("boiler", (0.1, 1.3, 2.6), (150, 20, 20), 0.30, turn(x=104, y=-5, z=14)), ("stalk1", (1.5, -1.4, 5.0), (160, 200, 90), 0.20, turn(x=80, y=40, z=-50)),
                                    ("wheelA", (-1.2, 1.9, 3.0), (210, 60, 30), 0.72, turn(x=86)), ("wheelB", (0.6, -2.3, 3.3), (-230, 40, 20), 0.72, turn(x=-88)), ("wheelC", (2.0, -1.4, 3.6), (200, 90, 60), 0.72, turn(x=90)), ("rod", (0.4, 1.6, 2.4), (180, 20, 90), 0.1, turn(x=90, z=35))):
            at, R = kept[b]
            fly(p, b, s, 0.14, at, v, spin, fl, 9.0, R, end)
        p.turn("jaw", y=30)
        p.size("bud", ease(s, (0.14, 1.5), (0.9, 0.6)))

    def burn(p, t):
        """Burnt: it runs hot and shakes, the chimney's growth whips and shrivels, then the back breaks in the middle and the chapel
        sinks into the fire."""
        s = t * 2.8
        mad = ease(s, (0, 0), (0.25, 1), (1.15, 1), (1.55, 0))
        a = ease(s, (1.15, 0), (1.65, 1, "in"))
        b = ease(s, (1.55, 0), (2.10, 1, "in"))
        j, k = settle(s, 1.65, 1, 3.4, 6), settle(s, 2.10, 1, 3.4, 6)
        p.move("body", 0, 0.03 * math.sin(s * 23) * mad, 0.02 * math.sin(s * 31) * mad - 0.20 * a - 0.03 * j)
        p.turn("body", x=1.6 * math.sin(s * 19) * mad)
        p.size("boiler", (1, 1 + 0.06 * mad, 1 + 0.06 * mad))
        p.turn("boiler", y=9 * a + 1.5 * j, x=4 * a)
        p.turn("head", y=-16 * mad + 9 * a + 4 * j, z=16 * math.sin(s * 8.5) * mad + 8 * a)
        p.turn("jaw", y=8 + 24 * mad + 14 * a)
        p.turn("stalk1", x=22 * math.sin(s * 10) * mad, y=-10 * mad + 34 * a)
        p.turn("stalk2", y=14 * math.sin(s * 12.5) * mad + 48 * a, z=20 * math.sin(s * 9 + 1) * mad)
        p.move("cab", -0.05 * b, 0, -0.30 * b - 0.02 * k)
        p.turn("cab", y=-13 * b - 2 * k, x=6 * b)
        p.turn("bell", y=50 * math.sin(s * 12) * max(mad, 0))
        p.size("bud", 1 + 0.35 * mad * math.sin(s * 19) - 0.4 * a)
        for n, q in (("A", 1), ("B", -1), ("C", 1)):
            p.move(f"wheel{n}", 0.06 * q * a, 0, 0)
            p.turn(f"wheel{n}", x=7 * q * a)

    m.info["stride"] = round(2 * math.pi * B.R1, 2)
    m.info["long"] = 5.6
    m.clip("idle", 6.0, idle, True, dangles(True))
    m.clip("walk", 2.0, walk, True, dangles(True, (-3.0, 0, 0)))
    m.clip("death", 2.8, derail, False, dangles(False, floor=0.1))
    m.clip("death2", 2.2, burst, False, dangles(False, floor=0.1))
    m.clip("death3", 2.8, burn, False, dangles(False, floor=0.1))
