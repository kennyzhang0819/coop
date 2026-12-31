"""How the Runner moves: a scramble in two beats, hands clawing the ground past its feet, never level, never quiet."""
from blight_moves import *


def clips(m):
    rig = Rig(m)
    rest = rig.rest

    def trail(loop, wind=(0, 0, 0), stiff=26, floor=0.03):
        def after(poses, seconds):
            hang(poses, seconds, [("tail1", rest["tail2"]), ("tail2", rest["tail3"]), ("tail3", rest["tail3"] + Vector((-0.19, 0, -0.05)))], loop, stiff=stiff, damp=4.5, weight=9, wind=wind, limit=70, floor=floor)
        return after

    def paw(p, s, x, y, z, bend=0.0):
        """The wrist over a place: x, y of the blades' points, z how high they are."""
        q = 1 if s == "L" else -1
        p.reach(f"arm.{s}", f"fore.{s}", f"hand.{s}", (x - 0.10, q * y, 0.15 + z), (-0.75, q * 0.7, 0.75))
        p.to(f"hand.{s}", turn(y=bend, z=-q * 6))

    def hind(p, s, x, y, z, pitch=0.0):
        q = 1 if s == "L" else -1
        p.reach(f"thigh.{s}", f"shin.{s}", f"foot.{s}", (x - 0.09, q * y, 0.15 + z), (1, q * 0.8, 0.25))
        p.to(f"foot.{s}", turn(y=pitch, z=q * 6))

    def idle(p, t):
        """It cannot stand still: rocks, sniffs, and starts at nothing."""
        b = wave(t, 3)
        jerk = ease(t, (0.30, 0), (0.33, 1, "out"), (0.42, 0.9), (0.47, -0.7, "out"), (0.60, -0.6), (0.68, 0))
        low = 0.5 + 0.5 * wave(t, 1, 0.1)
        p.move("hips", 0.012 * wave(t, 1), 0.015 * wave(t, 2, 0.2), -0.05 - 0.02 * low)
        p.turn("hips", x=4 * wave(t, 1, 0.3), y=-3 + 3 * low, z=5 * wave(t, 1, 0.6))
        p.turn("chest", x=-5 * wave(t, 1, 0.3), y=9 + 2.5 * b - 6 * abs(jerk), z=8 * jerk)
        p.turn("head", x=22 * jerk, y=-8 - 4 * b - 10 * abs(jerk), z=30 * jerk)
        p.turn("jaw", y=14 + 7 * b + 10 * abs(jerk))
        tap = max(0, math.sin(2 * math.pi * (t * 6))) * (1 if 0.72 < t < 0.89 else 0)
        paw(p, "L", 0.40, 0.25, 0.05 * tap, 12 * tap)
        paw(p, "R", 0.27, 0.27, 0)
        hind(p, "L", -0.30, 0.17, 0)
        hind(p, "R", -0.19, 0.19, 0)

    stride = 1.9

    def limb_at(t, ground, front, high, reach):
        t %= 1.0
        if t < ground:
            s = t / ground
            return front - stride * ground * s, 0.0, ease(s, (0, -14), (0.3, 0), (1, 40))
        s = (t - ground) / (1 - ground)
        back = front - stride * ground
        return ease(s, (0, back), (0.18, back - 0.07), (0.8, front + reach), (1, front)), ease(s, (0, 0), (0.45, high), (0.82, high * 0.55), (1, 0, "in")), ease(s, (0, 40), (0.35, 80), (0.8, -34), (1, -14))

    def walk(p, t):
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        flex = c(0.28)                                  # 1: gathered, hands under and feet in front of them
        p.move("hips", 0.03 * c(0.1), 0.02 * c(0.4), -0.045 + 0.05 * c(0.56) - 0.012 * c(0.1, 2))
        p.turn("hips", x=6 * c(0.45), y=-15 * c(0.40) - 2, z=6 * c(0.2))
        p.turn("chest", x=-9 * c(0.5), y=7 + 24 * c(0.33), z=-9 * c(0.24))
        p.turn("head", x=7 * c(0.55), y=-8 - 13 * c(0.37), z=6 * c(0.3))
        p.turn("jaw", y=20 + 12 * c(0.6))
        x, z, a = limb_at(t, 0.27, 0.62, 0.17, 0.10)
        paw(p, "L", x, 0.20, z, a)
        x, z, a = limb_at(t - 0.13, 0.27, 0.54, 0.15, 0.10)
        paw(p, "R", x, 0.23, z, a)
        x, z, a = limb_at(t - 0.49, 0.25, 0.10, 0.14, 0.05)
        hind(p, "L", x, 0.19, z, a * 0.8)
        x, z, a = limb_at(t - 0.58, 0.25, 0.04, 0.13, 0.05)
        hind(p, "R", x, 0.17, z, a * 0.8)

    def attack(p, t):
        """Rears, and both blades come down across one another."""
        s = t * 0.5
        H = 0.18
        up = ease(s, (0, 0), (0.10, 1, "out"), (H, 0.1, "in"), (0.5, 0))
        hit = ease(s, (0.10, 0), (H, 1, "in"), (0.27, 0.9), (0.46, 0))
        jar = settle(s, H, 1, 8, 14)
        p.move("hips", -0.07 * up + 0.10 * hit, 0, -0.06 - 0.05 * up + 0.02 * hit)
        p.turn("hips", y=-4 - 32 * up + 5 * hit, z=5 * up)
        p.turn("chest", x=8 * up - 8 * hit, y=9 - 20 * up + 16 * hit + 4 * jar, z=12 * up - 14 * hit)
        p.turn("head", y=-8 + 30 * up - 20 * hit + 6 * jar)
        p.turn("jaw", y=14 + 36 * up + 20 * max(0, jar))
        for side, q, late in (("L", 1, 0.0), ("R", -1, 0.045)):
            u = ease(s - late, (0, 0), (0.09, 1, "out"), (H - 0.045, 0, "in"))
            h = ease(s - late * 0.6, (0.09, 0), (H - 0.03, 1, "in"), (0.29, 1), (0.44, 0))
            home = Vector((0.40 if q > 0 else 0.27, 0.25, 0.0))
            top = Vector((0.34, 0.30, 0.66))
            down = Vector((0.68, -0.06, 0.12))
            a = home.lerp(top, u).lerp(down, h)
            paw(p, side, a.x, a.y, a.z, -50 * u + 24 * h)
        hind(p, "L", -0.27, 0.19, 0)
        hind(p, "R", -0.16, 0.21, 0)

    def curl(p, k, spread=0.0):
        """Limbs drawn in like a dead spider's."""
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{s}", x=q * (10 - 30 * spread) * k, y=(46 - 90 * spread) * k)
            p.turn(f"fore.{s}", y=(-20 + 50 * spread) * k)
            p.turn(f"hand.{s}", y=60 * k)
            p.turn(f"thigh.{s}", x=q * (6 - 24 * spread) * k, y=(-34 + 60 * spread) * k)
            p.turn(f"shin.{s}", y=(30 - 20 * spread) * k)
            p.turn(f"foot.{s}", y=30 * k)

    def tumble(p, t):
        """Cut down at a run: the arms give, it goes over its own head and slides."""
        s = t * 1.0
        roll = ease(s, (0.02, 0), (0.46, 1))
        go = ease(s, (0, 0), (0.8, 1, "out"))
        hop = math.sin(math.pi * min(s / 0.46, 1)) if s < 0.46 else 0.25 * max(0, math.sin(math.pi * min((s - 0.46) / 0.16, 1)))
        p.move("hips", 0.62 * go, -0.05 * go, -0.05 + 0.16 * hop - 0.22 * ease(s, (0.1, 0), (0.46, 1)))
        p.turn("hips", y=188 * roll, z=34 * ease(s, (0.2, 0), (0.8, 1, "out")))
        p.turn("chest", y=26 * math.sin(math.pi * roll) - 14 * roll, z=12 * roll)
        p.turn("head", y=36 * math.sin(math.pi * roll) - 24 * roll, z=-24 * roll)
        p.turn("jaw", y=26)
        curl(p, roll, 0.45 * math.sin(math.pi * min(s / 0.6, 1)))

    def burst(p, t):
        """Blown apart: the head one way, the body whirled round and flung flat."""
        s = t * 1.0
        k = ease(s, (0, 0), (0.42, 1))
        over = ease(s, (0, 0), (0.42, 1, "line"))
        p.move("hips", -0.55 * k, 0.12 * k, 0.34 * math.sin(math.pi * over) - 0.33 * ease(s, (0.05, 0), (0.42, 1, "in")) + 0.03 * max(0, settle(s, 0.42, 1, 5, 10)))
        p.turn("hips", x=164 * over, y=-20 * math.sin(math.pi * over), z=70 * over)
        p.turn("chest", x=16 * over, y=-34 * math.sin(math.pi * over) + 10 * over)
        curl(p, over, 0.9)
        if s <= 0.034:
            burst.at = p.world("head")[1].copy(), p.world("head")[0].copy()
        fly(p, "head", s, 0.034, burst.at[0], (0.7, -0.6, 2.7), (120, -420, 90), 0.085, 9.0, burst.at[1], turn(x=96, z=50))

    def burn(p, t):
        """Burnt: spins about itself, rolls over and draws its limbs in."""
        s = t * 1.4
        mad = ease(s, (0, 0), (0.08, 1), (0.5, 1), (0.7, 0))
        over = ease(s, (0.48, 0), (0.82, 1))
        k = ease(s, (0.75, 0), (1.3, 1))
        p.move("hips", 0.06 * math.sin(s * 12) * mad, 0.18 * over, -0.05 + 0.05 * abs(math.sin(s * 19)) * mad + 0.07 * math.sin(math.pi * over) - 0.21 * over)
        p.turn("hips", x=-172 * over, y=10 * math.sin(s * 21) * mad, z=150 * ease(s, (0, 0), (0.6, 1, "line")))
        p.turn("chest", x=12 * math.sin(s * 17) * mad, y=8 + 16 * math.sin(s * 23) * mad + 16 * k, z=18 * math.sin(s * 14) * mad)
        p.turn("head", y=-26 * mad + 24 * k, z=30 * math.sin(s * 19) * mad)
        p.turn("jaw", y=36 * mad + 10)
        tw = math.sin(s * 40) * (1 - k) * over
        for sd, q in (("L", 1), ("R", -1)):
            w = math.sin(s * 26 + 1.6 * q)
            p.turn(f"arm.{sd}", y=34 * w * mad + 12 * tw)
            p.turn(f"thigh.{sd}", y=-30 * w * mad - 10 * tw)
            p.turn(f"shin.{sd}", y=18 * w * mad)
        curl(p, max(0.4 * over, k), 0.35 * (1 - k))

    m.info["stride"] = stride
    m.clip("idle", 3.0, idle, True, trail(True))
    m.clip("walk", 0.4333, walk, True, trail(True, (-26, 0, 1.0), 14))
    m.clip("attack", 0.5, attack, False, trail(False), hit=0.18)
    m.clip("death", 1.0, tumble, False, trail(False))
    m.clip("death2", 1.0, burst, False, trail(False))
    m.clip("death3", 1.4, burn, False, trail(False))
