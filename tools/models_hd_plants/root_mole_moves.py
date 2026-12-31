"""How the Root Mole moves: a quick rolling scurry, all shoulders; and at work he leans into the ground and drills."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop, wind=(0, 0, 0), limp=1.0):
        def after(poses, seconds):
            hang(poses, seconds, [("sprout", rest["sprout"] + Vector((-0.08, 0, 0.22)))], loop, stiff=230 / limp, damp=7, weight=0, wind=wind, limit=34 * limp)
            hang(poses, seconds, [("flower", rest["flower"] + Vector((-0.15, 0, 0.12)))], loop, stiff=420, damp=10, weight=0, wind=wind, limit=20)
        return after

    def idle(p, t):
        b = wave(t, 3)
        sniff = ease(t, (0.2, 0), (0.28, 1), (0.52, 1), (0.6, 0))
        look = ease(t, (0, 0), (0.18, 0), (0.28, 20), (0.42, 20), (0.54, -20), (0.7, -20), (0.82, 0), (1, 0))
        p.move("hull", 0, 0, 0.006 * b - 0.004)
        p.turn("hull", z=look * 0.2)
        p.turn("head", z=look * 0.7, y=-11 * sniff + 2.2 * sniff * wave(t, 20) + 1.5 * b)
        p.turn("nose", x=ease(t, (0.62, 0), (0.80, 360)))
        pat = ease(t, (0.80, 0), (0.84, 1), (0.88, 0), (0.92, 1), (0.96, 0))
        p.turn("arm.R", y=-22 * pat)

    stride, ground = 0.80, 0.52

    def walk(p, t):
        roll = math.sin(2 * math.pi * t)
        p.move("hull", 0, 0.015 * roll, 0.022 * abs(math.cos(2 * math.pi * t)) - 0.006)
        p.turn("hull", x=7 * roll, y=3 * math.cos(4 * math.pi * t), z=8 * math.cos(2 * math.pi * t))
        p.turn("head", x=-5 * roll, y=-2 - 3 * math.cos(4 * math.pi * (t - 0.08)), z=-9 * math.cos(2 * math.pi * t))
        for bone, ph, reach, high in (("arm.L", 0, 48, 0.075), ("arm.R", 0.5, 48, 0.075), ("leg.L", 0.55, 44, 0.05), ("leg.R", 0.05, 44, 0.05)):
            u = (t + ph) % 1.0
            if u < ground:
                k, up = 1 - 2 * u / ground, 0.0
            else:
                w = (u - ground) / (1 - ground)
                k, up = -1 + 2 * (w * w * (3 - 2 * w)), math.sin(math.pi * w)
            p.turn(bone, y=-reach * k)
            p.move(bone, 0.05 * k, 0, high * up)

    def attack(p, t):
        s = t * 0.7
        back, go = ease(s, (0, 0), (0.12, 1, "out"), (0.21, 0, "in")), ease(s, (0.12, 0), (0.22, 1, "in"), (0.34, 0.9), (0.6, 0))
        p.move("hull", -0.09 * back + 0.20 * go, 0, 0.05 * back + 0.035 * go - 0.03 * back)
        p.turn("hull", y=-13 * back + 6 * go)
        p.turn("head", y=-9 * back + 5 * go)
        p.turn("nose", x=ease(s, (0.08, 0), (0.36, 720), (0.6, 900, "out"), (0.7, 900)))
        for q, side in ((1, "L"), (-1, "R")):
            p.turn(f"arm.{side}", y=-50 * back + 38 * go, z=q * 12 * back)
            p.turn(f"leg.{side}", y=16 * back + 34 * go)

    def work(p, t):
        """Nose in the earth: the drill turns, the spades throw aside in turn, the rump shakes."""
        b = wave(t, 4)
        dig = math.sin(2 * math.pi * 2 * t)
        p.move("hull", 0.05, 0.006 * wave(t, 8), 0.055 + 0.008 * b)
        p.turn("hull", y=21 + 2.0 * b, z=4 * dig, x=3 * dig)
        p.turn("head", y=15 + 2.5 * wave(t, 4, 0.2), z=-5 * dig)
        p.turn("nose", x=720 * t)
        for q, side in ((1, "L"), (-1, "R")):
            u = 0.5 + 0.5 * math.sin(2 * math.pi * 2 * t + (0 if q > 0 else math.pi))
            v = math.cos(2 * math.pi * 2 * t + (0 if q > 0 else math.pi))
            p.turn(f"arm.{side}", y=-34 + 62 * u, z=q * 26 * max(-v, 0))
            p.move(f"arm.{side}", 0, 0, 0.02 + 0.05 * max(-v, 0))
            p.turn(f"leg.{side}", y=-20)
            p.move(f"leg.{side}", 0, 0, -0.055)

    def wither(p, t):
        """Rolls over on his back and curls up; the sprout falls flat."""
        s = t * 1.2
        hop = ease(s, (0, 0), (0.18, 1, "out"), (0.42, 0, "in"))
        over = ease(s, (0.05, 0), (0.45, 1))
        jolt = settle(s, 0.45, 1, 5, 9)
        a = ease(s, (0.5, 0), (1.0, 1))
        p.move("hull", 0, 0.16 * over, 0.20 * hop + 0.02 * over)
        p.turn("hull", x=-158 * over + 5 * jolt, z=14 * over)
        p.turn("head", y=-18 * hop + 24 * a)
        for q, side in ((1, "L"), (-1, "R")):
            tw = wave(s, 9) * (1 - a) * over
            p.turn(f"arm.{side}", y=-30 * hop + 44 * a + 12 * tw, x=-q * 22 * a)
            p.turn(f"leg.{side}", y=34 * hop - 40 * a - 12 * tw, x=-q * 18 * a)
        p.turn("sprout", x=66 * over, y=-20 * over)
        k = 1 - 0.18 * a
        p.size("flower", k)

    def shatter(p, t):
        """Thrown and torn: the nose flies one way, spinning, the flower the other."""
        s = t * 1.0
        g = min(s / 0.42, 1)
        far = ease(s, (0, 0), (0.42, 1, "line"), (0.7, 1.15, "out"))
        p.move("hull", -0.36 * far, 0, 0.30 * 4 * g * (1 - g) - 0.06 * g * g)
        p.turn("hull", y=-168 * ease(s, (0, 0), (0.42, 1, "line")) - 10 * settle(s, 0.42, 1, 5, 9), z=26 * far)
        for q, side in ((1, "L"), (-1, "R")):
            p.turn(f"arm.{side}", x=q * 40 * far, y=-40 * far)
            p.turn(f"leg.{side}", x=q * 34 * far, y=36 * far)
        e = 0.55
        u = min(s / e, 1)
        fly = ease(s, (0, 0), (e, 1, "line"), (0.95, 1.25, "out"))
        from dew_lens_moves import turn
        if s > 0.0:
            n, f = rest["nose"], rest["flower"]
            p.put("nose", (n.x + 0.52 * fly, n.y + 0.25 * fly, n.z + 0.45 * 4 * u * (1 - u) - (n.z - 0.10) * u * u), turn(x=0, y=ease(s, (0, 0), (e, 380, "line"), (0.95, 372, "out")), z=130 * fly))
            p.put("flower", (f.x - 0.38 * fly, f.y - 0.42 * fly, f.z + 0.55 * 4 * u * (1 - u) - (f.z - 0.08) * u * u), turn(y=44 * u, z=260 * fly))

    m.info["stride"] = stride
    m.clip("idle", 4.0, idle, True, trail(True))
    m.clip("walk", 0.3, walk, True, trail(True, (-14, 0, 0)))
    m.clip("attack", 0.7, attack, False, trail(False), hit=0.22)
    m.clip("work", 1.0, work, True, trail(True))
    m.clip("death", 1.2, wither, False, trail(False, limp=2.0), fades=[0.4, 1.2])
    m.clip("death2", 1.0, shatter, False)
