"""How the Impostor moves: on tiptoe. The mask is calm, whatever he does behind it."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave

STRIDE, STANCE = 0.62, 0.50


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(p, L=(0, 0, 0), R=(0, 0, 0), toe=(0, 0)):
        for s, d, q, a in (("L", 1, L, toe[0]), ("R", -1, R, toe[1])):
            at = rest[f"paw.{s}"] + Vector((q[0], q[1] * d, q[2]))
            p.reach(f"leg.{s}", f"shin.{s}", f"paw.{s}", at, (1, 0.1 * d, 0.2))
            p.turn(f"paw.{s}", y=a)

    def hands(p, hold=1.0, L=None):
        """The right one on the stick; the left one with it, or where it is told."""
        R, at = p.world("mask")
        grip = at + R @ Vector((0.012, 0, -0.085))
        under = at + R @ Vector((0.010, 0, -0.140))
        right = grip * hold + (rest["hand.R"] + Vector((0, 0, -0.1))) * (1 - hold)
        p.reach("arm.R", "fore.R", "hand.R", right + Vector((-0.02, -0.018, 0)), (-0.3, -1, -0.5))
        left = under + Vector((-0.02, 0.018, 0)) if L is None else Vector(L)
        p.reach("arm.L", "fore.L", "hand.L", left, (-0.3, 1, -0.5))

    def mask(p, off=0.0, side=0.0, tilt=0.0):
        """0 before the face, 1 lowered to the breast."""
        p.move("mask", -0.015 - 0.02 * off, 0, 0.135 - 0.245 * off)
        p.turn("mask", y=-30 + 44 * off + tilt, z=side)

    def trail(loop, tail=True):
        def after(poses, seconds):
            if tail:
                hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["tail2"] + Vector((-0.20, 0, 0.16)))], loop, stiff=90, damp=8, weight=0, limit=36)
            hang(poses, seconds, [("hem", rest["hem"] + Vector((-0.08, 0, -0.25)))], loop, stiff=90, damp=8, weight=1, limit=30)
            for s, d in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"side.{s}", rest[f"side.{s}"] + Vector((0, 0.07 * d, -0.25)))], loop, stiff=90, damp=8, weight=1, limit=26)
                hang(poses, seconds, [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.04, 0.04 * d, 0.16)))], loop, stiff=420, damp=13, weight=0, limit=22)
        return after

    def idle(p, t):
        """Stands there like anybody. Then down with the mask: who is looking? And up again."""
        s = t * 6.0
        b = wave(t, 2)
        off = ease(s, (2.2, 0), (2.45, 1), (4.4, 1), (4.6, 0))
        look = ease(s, (2.5, 0), (2.62, 38), (3.25, 38), (3.38, -40), (4.1, -40), (4.3, 0))
        sway = (1 - off) * 9 * wave(t, 2)
        twitch = ease(s, (0.9, 0), (0.96, 1), (1.06, 0)) + ease(s, (2.9, 0), (2.96, 1), (3.06, 0))
        p.move("hips", 0, 0.008 * wave(t, 1), -0.012 + 0.004 * b - 0.030 * off)
        p.turn("hips", x=2 * wave(t, 1))
        p.turn("chest", y=3 + 7 * off, z=look * 0.25)
        p.turn("head", z=look * 0.75 + sway * 0.4, x=sway * 0.5, y=-4 + 6 * off)
        p.turn("ear.L", z=-26 * twitch, y=-18 * twitch)
        mask(p, off, sway, 0)
        p.turn("tail", z=16 * wave(t, 1, 0.1) + (1 - off) * 7 * wave(t, 4), y=4 * b)
        p.turn("tail2", z=18 * wave(t, 1, -0.05) + (1 - off) * 10 * wave(t, 4, -0.1))
        feet(p, (0.02, 0.01, 0), (-0.03, 0.01, 0))
        hands(p)

    def walk(p, t):
        """Long quick steps on the toes, bent over, the tail straight out."""
        def foot(u):
            u %= 1.0
            if u < STANCE:
                return (STRIDE * STANCE * (0.5 - u / STANCE), 0, 0), 26 * (u / STANCE) ** 2
            k = (u - STANCE) / (1 - STANCE)
            return (STRIDE * STANCE * (-0.5 + ease(k, (0, 0), (0.85, 1.1), (1, 1))), 0, 0.125 * math.sin(math.pi * min(k * 1.05, 1))), 34 * (1 - k) - 14 * math.sin(math.pi * k)
        L, a = foot(t)
        R, c = foot(t + 0.5)
        p.move("hips", 0, 0.012 * wave(t, 1), -0.045 + 0.022 * wave(t, 2, 0.1))
        p.turn("hips", z=6 * wave(t, 1, 0.25), x=3 * wave(t, 1))
        p.turn("chest", y=20 + 2 * wave(t, 2, 0.2), z=-9 * wave(t, 1, 0.25))
        p.turn("head", y=-17 - 2 * wave(t, 2, 0.35), z=3 * wave(t, 1, 0.25))
        mask(p, 0.06 + 0.03 * wave(t, 2, 0.3), 0, -12)
        for q in "LR":
            p.turn(f"ear.{q}", y=-20)
        p.turn("cloak", y=8 + 3 * wave(t, 2))
        p.turn("hem", y=18 + 7 * wave(t, 2, -0.1))
        p.turn("tail", y=10 + 6 * wave(t, 2, 0.1), z=10 * wave(t, 1, 0.1))
        p.turn("tail2", y=16 + 8 * wave(t, 2, -0.1), z=14 * wave(t, 1))
        feet(p, L, R, (a, c))
        hands(p)

    def attack(p, t):
        """A bow. It is all he can do to anybody."""
        s = t * 1.0
        k = ease(s, (0, 0), (0.25, 1, "out"), (0.55, 1), (0.95, 0))
        p.move("hips", -0.03 * k, 0, -0.03 * k)
        p.turn("chest", y=34 * k)
        p.turn("head", y=-6 * k)
        mask(p, 0.7 * k, 0, 0)
        p.turn("tail", y=-20 * k)
        feet(p, (0.03 * k, 0, 0), (-0.06 * k, 0, 0))
        hands(p)

    def born(p, t):
        """Dropped out of the Gazer, rolled up in the cloak. A tail; an ear; he pats himself, finds the mask, and is somebody else."""
        s = t * 2.0
        up = ease(s, (0.45, 0), (0.85, 1, "out"))
        sh = ease(s, (0.85, 0), (0.95, 1), (1.3, 0)) * math.sin(s * 34)
        off = ease(s, (0, 1), (1.45, 1), (1.65, 0))
        land = settle(s, 0.06, 1, 4, 7)
        p.move("hips", 0, 0, -0.150 * (1 - up) + 0.02 * land * (1 - up))
        p.turn("hips", x=7 * sh)
        p.turn("chest", y=58 * (1 - up), x=5 * sh)
        p.turn("head", y=26 * (1 - up) + 16 * ease(s, (1.2, 0), (1.3, 1), (1.45, 0)), x=-16 * sh, z=20 * ease(s, (0.9, 0), (1.0, 1), (1.15, -1), (1.3, 0)))
        for q in "LR":
            p.turn(f"ear.{q}", y=-44 * (1 - ease(s, (0.35, 0), (0.5, 1))))
        mask(p, off, 0, 0)
        p.turn("tail", y=-14 * (1 - up), z=30 * sh + 20 * (1 - up) * math.sin(s * 9))
        p.turn("tail2", z=36 * sh)
        feet(p, (0.05 * (1 - up), 0.03, 0), (-0.05 * (1 - up), 0.03, 0))
        hands(p)


    def death(p, t):
        """Found out. The mask slips from his hand, he clutches his breast like an actor, turns once, and lies down well."""
        s = t * 2.1
        drop = ease(s, (0.10, 0), (0.45, 1, "in"))
        spin = ease(s, (0.25, 0), (0.95, 1))
        down = ease(s, (0.85, 0), (1.25, 1, "in"))
        thud = settle(s, 1.25, 1, 5, 7)
        leg = ease(s, (1.35, 0), (1.5, 1), (1.62, 0))
        p.turn("root", z=250 * spin)
        p.turn("hips", y=-88 * down, x=6 * math.sin(s * 7) * (1 - down))
        p.move("hips", -0.10 * down, 0, 0.03 * math.sin(math.pi * spin) - 0.245 * down + 0.008 * thud)
        p.turn("chest", y=-16 * ease(s, (0.1, 0), (0.4, 1)) * (1 - down) + 4 * down)
        p.turn("head", y=-26 * ease(s, (0.1, 0), (0.4, 1)) * (1 - down) + 10 * down, z=34 * down)
        R, c = p.world("chest")
        p.reach("arm.R", "fore.R", "hand.R", c + R @ Vector((0.12, -0.02, 0.10)), (-0.3, -1, -0.5))
        out = ease(s, (0.3, 0), (0.6, 1), (0.9, 1))
        p.reach("arm.L", "fore.L", "hand.L", c + R @ Vector((0.13 + 0.05 * out, 0.03 + 0.12 * out, 0.06 + 0.24 * out * (1 - down))), (-0.3, 1, -0.5))
        p.move("mask", 0.10 * drop, 0.12 * drop, 0)
        R0 = turn(y=-88 * drop)
        p.put("mask", Vector((0.34 + 0.12 * drop, -0.16 * drop, 0.68 - 0.655 * drop)), R0)
        if down < 0.03:
            a = math.radians(0)
            feet(p, (0.03, 0, 0), (-0.03, 0, 0))
        else:
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"leg.{q}", y=-20 * down - 30 * leg * (d > 0), x=d * 8 * down)
                p.turn(f"shin.{q}", y=26 * down + 40 * leg * (d > 0))
        p.turn("tail", y=60 * down, z=20 * math.sin(s * 8) * (1 - down) + 26 * down)
        p.turn("tail2", y=-30 * down, z=30 * down)
        p.turn("hem", y=26 * down)
        for q in "LR":
            p.turn(f"ear.{q}", y=-30 * down)

    torn = {}

    def death2(p, t):
        """Blown out of his cloak."""
        s = t * 1.6
        up = math.sin(math.pi * min(s / 0.6, 1))
        k = ease(s, (0, 0), (0.60, 1))
        thud = settle(s, 0.60, 1, 5, 7)
        p.move("root", -0.55 * k, 0, 0)
        p.turn("hips", y=-90 * ease(s, (0, 0), (0.60, 1, "in")) - 360 * k + 360 * (s > 0.6) * 1.0)
        p.move("hips", 0, 0, 0.50 * up - 0.245 * ease(s, (0.25, 0), (0.60, 1)) + 0.01 * thud)
        p.turn("head", y=-20 * k, z=-28 * k)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"arm.{q}", x=d * 100 * k, y=-30 * k)
            p.turn(f"leg.{q}", x=d * 24 * k, y=-20 * k)
            p.turn(f"shin.{q}", y=34 * k)
            p.turn(f"ear.{q}", y=-30 * k)
        p.turn("tail", y=50 * k, z=-30 * k)
        tear(p, s, torn, [("cloak", (0.5, 0.7, 4.0), (140, 200, 260), 0.05, turn(y=-88, z=30)), ("mask", (1.9, -0.9, 3.2), (300, 260, 120), 0.03, turn(y=-88, z=-40))])

    def death3(p, t):
        """Burnt: round in a circle after his own tail, for that is what burns; sits; smokes; falls over."""
        s = t * 2.2
        mad = ease(s, (0, 0), (0.06, 1), (1.00, 1), (1.15, 0))
        sit = ease(s, (1.00, 0), (1.25, 1, "in"))
        over = ease(s, (1.55, 0), (1.85, 1, "in"))
        a = -620 * ease(s, (0, 0), (1.05, 1))
        r = 0.24 * mad
        p.turn("root", z=a)
        p.move("root", r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), 0)
        q = s * 4.2
        p.move("hips", 0, 0, -0.03 * mad - 0.20 * sit - 0.05 * over + 0.03 * abs(math.sin(q * math.pi)) * mad)
        p.turn("hips", x=86 * over)
        p.turn("chest", y=24 * mad + 12 * sit, z=-26 * mad)
        p.turn("head", y=-10 * mad + 22 * sit, z=-50 * mad)
        p.turn("tail", y=30 * mad - 10 * sit, z=46 * mad)
        p.turn("tail2", y=20 * mad, z=40 * mad)
        drop = ease(s, (0.05, 0), (0.45, 1, "in"))
        p.put("mask", Vector((0.34 + 0.25 * drop, 0.10 * drop, 0.68 - 0.655 * drop)), turn(y=-88 * drop))
        for w, d in (("L", 1), ("R", -1)):
            p.turn(f"arm.{w}", x=d * (70 + 26 * math.sin(s * 26 + d)) * mad)
            p.turn(f"fore.{w}", z=-d * 40 * mad)
            p.turn(f"ear.{w}", y=-40 * mad - 20 * sit)
            u = max(0, math.sin(q * 2 * math.pi + (0 if d > 0 else math.pi))) * mad
            p.turn(f"leg.{w}", y=-46 * u - 60 * sit, x=d * 12 * sit)
            p.turn(f"shin.{w}", y=60 * u + 90 * sit)
            p.turn(f"paw.{w}", y=-30 * sit)

    m.info["stride"] = STRIDE
    m.info["look"] = {"chest": 0.15, "head": 0.35}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 0.42, walk, True, trail(True, False))
    m.clip("attack", 1.0, attack, False, trail(False), hit=0.25)
    m.clip("born", 2.0, born, False, trail(False, False))
    m.clip("death", 2.1, death, False)
    m.clip("death2", 1.6, death2, False)
    m.clip("death3", 2.2, death3, False)
