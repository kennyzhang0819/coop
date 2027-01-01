"""How the Snapper moves: never in haste but for the neck, which is the fastest thing on him."""
import math

from mathutils import Vector

from beasts_gait import LIMBS, lay, quadruped, stepping, turn
from model import ease, hang, settle, tear, wave


def clips(m):
    legs, rest = quadruped(m, 0.07, 0.10)

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["tail2"] + Vector((-0.18, 0, -0.09)))], loop, stiff=110, damp=8, weight=2, limit=35, floor=0.06)
        return after

    def hide(p, k=1.0):
        """No earth but when he is under it."""
        p.size("dirt", 0.001 + k)
        p.move("dirt", 0, 0, -0.3 * max(0.0, 1 - k) ** 3)

    def draw(p, k, side=0.0):
        """Head and neck into the shell, k how far; under 0 they shoot out."""
        p.move("neck", -0.17 * k, 0, -0.045 * max(0, k))
        p.move("head", -0.06 * k, 0, 0)
        p.turn("neck", z=side)

    def feet(p, k):
        """Legs drawn in under the rim."""
        for (a, b, c), d in zip(LIMBS, (1, -1, 1, -1)):
            f = 1 if "F" in a else -1
            p.move(a, 0, -0.07 * d * k, 0.0)
            p.turn(a, z=-d * f * 34 * k, x=-d * 10 * k)
            p.turn(b, z=-d * f * 30 * k, x=d * 16 * k)

    def idle(p, t):
        hide(p, 0)
        b = wave(t, 2)
        look = ease(t, (0, 0), (0.08, 0), (0.18, 26), (0.34, 30), (0.46, -18), (0.58, -22), (0.68, 0), (1, 0))
        gape = ease(t, (0.70, 0), (0.76, 1), (0.85, 1), (0.89, -0.1), (0.93, 0))      # yawns, and snaps shut on nothing
        draw(p, 0.10 - 0.14 * b - 0.30 * gape * (gape > 0), look * 0.45)
        p.move("body", 0, 0, -0.012 + 0.007 * b)
        p.turn("body", x=0.8 * wave(t, 1), y=0.8 * b)
        p.turn("head", z=look * 0.6, y=-16 * max(0, gape) + 3 * b)
        p.turn("jaw", y=3 + 34 * max(0, gape))
        p.turn("tail", z=12 * wave(t, 1))
        legs.stand(p, FL=dict(x=0.02), FR=dict(x=-0.03), BL=dict(x=-0.02), BR=dict(x=0.02))

    STANCE, STRIDE = 0.56, 0.92

    def walk(p, t):
        hide(p, 0)
        r = wave(t, 1, 0.05)
        p.move("body", 0, 0.022 * r, 0.006 + 0.016 * wave(t, 2, 0.1))
        p.turn("body", x=5.5 * r, z=7 * wave(t, 1, 0.27), y=1.8 * wave(t, 2, 0.3))
        p.turn("shell", x=-1.5 * r)
        draw(p, -0.12 + 0.10 * wave(t, 2, 0.35), -7 * wave(t, 1, 0.27))
        p.turn("head", y=3 + 4 * wave(t, 2, 0.45), x=-5 * r, z=-4 * wave(t, 1, 0.27))
        p.turn("jaw", y=5 + 3 * wave(t, 2, 0.5))
        p.turn("tail", z=-20 * wave(t, 1, 0.20))
        kw = dict(travel=STRIDE * STANCE, stance=STANCE, fold=40, push=26)
        for leg, ph, y in (("F.L", 0.02, 0.02), ("B.R", 0.0, -0.02), ("F.R", 0.52, -0.02), ("B.L", 0.5, 0.02)):
            f = stepping(t, ph, lift=0.10, **kw)
            legs.set(p, leg, y=y * (f["z"] > 0.01), **f)

    def spit(p, s, side):
        """Draws in, and the neck shoots out; what he has in his cheeks flies as it stops."""
        load = ease(s, (0, 0), (0.12, 1, "out"), (0.19, 0, "in"))
        out = ease(s, (0.12, 0), (0.20, 1, "in"), (0.34, 0.75), (0.75, 0))
        jar = settle(s, 0.20, 1, 6, 8)
        hide(p, 0)
        draw(p, 0.9 * load - 1.15 * out, side * (10 * load - 12 * out))
        p.move("body", -0.035 * load + 0.055 * out - 0.02 * abs(jar), 0, -0.03 * load)
        p.turn("body", y=4 * load - 6 * out + 1.5 * jar, x=side * (4 * load - 5 * out))
        p.turn("neck", y=6 * load - 10 * out)
        p.turn("head", y=12 * load - 12 * out + 3 * jar, z=side * (-8 * load + 14 * out), x=side * 10 * out)
        p.turn("jaw", y=4 * load + 40 * ease(s, (0.10, 0), (0.18, 1), (0.34, 0.9), (0.46, 0, "in")))
        p.turn("tail", z=side * 16 * load - side * 22 * out, y=-6 * out)
        legs.stand(p, FL=dict(x=0.02, pitch=6 * out), FR=dict(x=-0.02, pitch=6 * out), BL=dict(x=-0.03), BR=dict(x=0.02))

    def attack(p, t):
        spit(p, t * 0.85, 0.35)

    def attack2(p, t):
        spit(p, t * 0.85, -1.0)

    def under(p, k, t=0.0):
        p.move("body", 0, 0, -0.335 * k)
        draw(p, 1.25 * k)
        feet(p, k)
        p.turn("neck", y=10 * k)
        p.turn("tail", y=-16 * k)
        p.move("tail", 0.16 * k, 0, 0)

    def dig(p, t):
        """Shovels with all four, rocks himself in, draws the head last."""
        s = t * 1.0
        k = ease(s, (0.10, 0), (0.82, 1), (1.0, 1))
        busy = ease(s, (0, 0), (0.10, 1), (0.72, 1), (0.88, 0))
        last = ease(s, (0.55, 0), (0.86, 1))
        p.move("body", 0, 0, -0.335 * k)
        p.turn("body", x=8 * busy * math.sin(s * 26), z=7 * busy * math.sin(s * 13), y=7 * busy * (1 - k))
        draw(p, 1.25 * last)
        p.turn("neck", y=16 * busy * (1 - last) + 10 * last)
        p.turn("head", y=10 * busy * math.sin(s * 26 + 1) * (1 - last))
        p.turn("tail", y=-16 * k, z=18 * busy * math.sin(s * 20))
        p.move("tail", 0.16 * k, 0, 0)
        feet(p, ease(s, (0.5, 0), (0.88, 1)))
        for i, (a, b, c) in enumerate(LIMBS):
            d = 1 if a[-1] == "L" else -1
            u = math.sin(s * 26 + i * math.pi * 0.5 + (i > 1) * 0.6) * busy
            p.turn(a, z=d * 30 * u, y=14 * u)
            p.turn(b, z=d * 20 * u)
        g = ease(s, (0.06, 0), (0.70, 1.06), (0.88, 1))
        hide(p, g)
        p.turn("dirt", z=3 * busy * math.sin(s * 26))

    def s_idle(p, t):
        b = wave(t, 1)
        under(p, 1)
        hide(p, 1)
        p.move("body", 0, 0, 0.010 * b)
        p.size("dirt", (1, 1, 1 + 0.05 * b))

    def born(p, t):
        """A shell lies there. Then a beak looks out, a foot, another, and he stands up."""
        s = t * 1.9
        hide(p, 0)
        up = ease(s, (0.95, 0), (1.35, 1, "out"))
        peep = ease(s, (0.20, 1), (0.42, 0.45), (0.62, 0.55), (0.75, 1.0), (0.95, 0.9), (1.25, -0.25), (1.6, 0))
        out = 1 - ease(s, (0.55, 0), (1.0, 1))
        sh = ease(s, (1.35, 0), (1.45, 1), (1.8, 0)) * math.sin(s * 42)
        p.move("body", 0, 0, -0.135 * (1 - up))
        draw(p, peep)
        p.turn("neck", z=14 * math.sin(s * 7) * (1 - up))
        p.turn("head", x=14 * sh, z=10 * math.sin(s * 7) * (1 - up), y=-4)
        p.turn("jaw", y=10 * ease(s, (1.2, 0), (1.3, 1), (1.5, 0)))
        p.turn("body", x=5 * sh)
        p.turn("tail", z=24 * sh)
        for leg, a in (("F.L", 0.55), ("F.R", 0.72), ("B.L", 0.85), ("B.R", 0.92)):
            g = ease(s, (a, 0), (a + 0.22, 1))
            d = 1 if leg[-1] == "L" else -1
            legs.set(p, leg, x=(-0.16 if leg[0] == "F" else 0.14) * (1 - g), y=-0.20 * d * (1 - g), z=0.05 * (1 - g) + 0.05 * math.sin(math.pi * g))

    def flail(p, s, k, tw):
        for i, (a, b, c) in enumerate(LIMBS):
            d = 1 if a[-1] == "L" else -1
            u = math.sin(s * 15 + i * 2.0)
            p.turn(a, x=d * (18 * k + 16 * u * tw), z=d * 14 * u * tw)
            p.turn(b, x=-d * (26 * k - 18 * u * tw))
            p.turn(c, y=26 * k)

    def death(p, t):
        """The worst that can befall him: on his back. He rocks, paddles, and stops."""
        s = t * 2.0
        hide(p, 0)
        over = ease(s, (0.06, 0), (0.46, 1, "in"), (1.0, 1))
        hop = math.sin(math.pi * min(max((s - 0.04) / 0.44, 0), 1))
        rock = settle(s, 0.48, 1, 1.7, 2.2)
        alive = ease(s, (0.5, 1), (1.5, 0))
        a = 180 * over
        r = math.radians(a)
        p.turn("root", x=a + 15 * rock, z=24 * over)
        p.move("root", 0, 0.30 * math.sin(r), 0.35 + 0.16 * hop - 0.35 * math.cos(r) + 0.09 * over)
        draw(p, -0.5 * over + 0.3 * alive * math.sin(s * 8))
        p.turn("neck", y=-24 * over * alive + 16 * over, z=16 * math.sin(s * 9) * alive * over)
        p.turn("head", y=-14 * alive * over + 20 * over, z=10 * over)
        p.turn("jaw", y=26 * ease(s, (0, 0), (0.2, 1), (1.2, 0.5), (1.7, 0.8)))
        flail(p, s, over * (1 - 0.3 * alive), alive * over)
        p.turn("tail", y=18 * over, z=16 * math.sin(s * 10) * alive)

    torn = {}

    def death2(p, t):
        """Blown open: the shell goes up like a lid and comes down beside him."""
        s = t * 1.7
        hide(p, 0)
        flat = ease(s, (0, 0), (0.10, -0.4, "out"), (0.34, 1, "in"))
        thud = settle(s, 0.34, 1, 6, 7)
        tear(p, s, torn, [("shell", (-1.3, 1.5, 5.2), (300, 160, 120), 0.36, turn(x=176, z=50))])
        p.move("body", 0, 0, -0.16 * max(0, flat) + 0.06 * max(0, -flat) + 0.006 * thud)
        draw(p, -0.55 * max(0, flat))
        p.turn("neck", y=10 * flat, z=20 * flat)
        p.turn("head", y=12 * flat + 3 * thud, x=24 * flat, z=14 * flat)
        p.turn("jaw", y=30 * ease(s, (0, 0), (0.1, 1), (1.0, 0.6)))
        for (a, b, c), j in zip(LIMBS, (1, 0.8, 0.9, 1.1)):
            d = 1 if a[-1] == "L" else -1
            p.turn(a, x=d * 20 * flat * j, z=d * (20 if "F" in a else -20) * flat * j)
            p.turn(b, x=d * 18 * flat * j)
        p.turn("tail", y=-4 * flat, z=-20 * flat)

    def death3(p, t):
        """Burnt: he does what he always did, draws everything in, and the oven shuts."""
        s = t * 1.9
        hide(p, 0)
        mad = ease(s, (0, 0), (0.08, 1), (0.55, 1), (0.75, 0))
        k = ease(s, (0.45, 0), (0.85, 1), (1.45, 1), (1.9, 0.72))
        down = ease(s, (0.50, 0), (0.82, 1, "in"))
        thud = settle(s, 0.82, 1, 6, 7)
        sh = math.sin(s * 40) * ease(s, (0.85, 0), (1.0, 1), (1.4, 0))
        draw(p, 1.1 * k - 0.6 * mad * abs(math.sin(s * 9)))
        p.turn("neck", z=26 * math.sin(s * 12) * mad)
        p.turn("head", y=-14 * mad + 16 * ease(s, (1.45, 0), (1.9, 1)), z=16 * math.sin(s * 12 + 1) * mad)
        p.turn("jaw", y=26 * mad * abs(math.sin(s * 16)) + 18 * ease(s, (1.4, 0), (1.9, 1)))
        p.move("body", 0, 0, -0.145 * down + 0.006 * thud)
        p.turn("body", x=8 * math.sin(s * 18) * mad + 1.6 * sh, z=12 * math.sin(s * 8) * mad)
        feet(p, k * down)
        for i, (a, b, c) in enumerate(LIMBS):
            d = 1 if a[-1] == "L" else -1
            p.turn(a, z=d * 20 * math.sin(s * 22 + i * 1.6) * mad, y=10 * math.sin(s * 22 + i) * mad)
        p.turn("tail", z=24 * math.sin(s * 14) * mad, y=-10 * down)

    def s_death(p, t):
        """Found in his hole: the heap bursts, he comes half out of it and stays so."""
        s = t * 1.3
        up = ease(s, (0, 0), (0.16, 1, "out"), (0.50, 0.55, "in"))
        under(p, 1 - 0.55 * up)
        hide(p, 1 - 0.35 * up)
        p.turn("body", y=-20 * up, x=16 * ease(s, (0.1, 0), (0.55, 1)))
        draw(p, -1.3 * up)
        p.turn("neck", y=-16 * up + 34 * ease(s, (0.3, 0), (0.62, 1, "in")), z=18 * up)
        p.turn("jaw", y=32 * up)

    m.info["stride"] = STRIDE
    m.info["dug"] = True
    m.info["look"] = {"neck": 0.35, "head": 0.45}
    m.clip("idle", 5.5, idle, True, trail(True))
    m.clip("walk", STRIDE / 3.15, walk, True, trail(True))
    m.clip("attack", 0.85, attack, False, trail(False), hit=0.2)
    m.clip("attack2", 0.85, attack2, False, trail(False), hit=0.2)
    m.clip("born", 1.9, born, False, trail(False))
    m.clip("set", 1.0, dig, False)
    m.clip("s_idle", 3.0, s_idle, True)
    m.clip("s_death", 1.3, s_death, False)
    m.clip("death", 2.0, death, False)
    m.clip("death2", 1.7, death2, False)
    m.clip("death3", 1.9, death3, False)
