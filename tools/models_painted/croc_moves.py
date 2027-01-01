"""How the Burrower moves: low, in curves, a belly that hardly leaves the ground; and under it, where he is at home, nothing stirs but the
tusks, until they all close at once."""
import math

from mathutils import Vector

from beasts_gait import LIMBS, quadruped, stepping, turn
from model import ease, hang, settle, tear, wave

DEEP = 0.46


def clips(m):
    legs, rest = quadruped(m, 0.17, 0.10)

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["tail3"]), ("tail3", rest["tail3"] + Vector((-0.35, 0, -0.04)))], loop, stiff=120, damp=8, weight=2, limit=32, floor=0.07)
        return after

    def hide(p, k=0.0):
        """No earth but when he is under it."""
        p.size("dirt", 0.001 + k)
        p.move("dirt", 0, 0, -0.3 * max(0.0, 1 - k) ** 3)

    def ribs(p, k, lag=0.0, back=0.0):
        """Opened like fingers (k over 0) or closed over the spine; lag: a wave that runs from neck to tail."""
        for i in range(5):
            j = k(i) if callable(k) else k
            for s, d in (("L", 1), ("R", -1)):
                p.turn(f"rib{i}.{s}", x=-d * 34 * j, y=-back)

    def curve(p, a, t=None):
        """The spine: one bend from the head to the end of the tail."""
        p.turn("chest", z=a)
        p.turn("neck", z=a * 0.5)
        p.turn("tail", z=-a * 1.1)
        p.turn("tail2", z=-a * 1.3)
        p.turn("tail3", z=-a * 1.3)

    def idle(p, t):
        """Lies in wait standing up. A slow look, then the mouth opens to cool and stays open."""
        hide(p)
        b = wave(t, 2)
        look = ease(t, (0, 0), (0.06, 0), (0.15, 20), (0.34, 22), (0.44, -14), (0.50, -14), (0.58, 0), (1, 0))
        gape = ease(t, (0.58, 0), (0.66, 1), (0.88, 0.9), (0.90, -0.1, "in"), (0.94, 0))
        p.move("body", 0, 0, -0.020 + 0.008 * b)
        curve(p, 3 * wave(t, 1))
        p.turn("neck", z=look * 0.4, y=-4 * max(0, gape))
        p.turn("head", z=look * 0.6, y=-15 * max(0, gape) + 2 * b)
        p.turn("jaw", y=2 + 24 * max(0, gape))
        p.turn("tail2", z=8 * wave(t, 1, 0.2))
        p.turn("tail3", z=12 * wave(t, 1, 0.1))
        ribs(p, lambda i: 0.10 * wave(t, 2, -0.07 * i))
        legs.stand(p, FL=dict(x=0.03), FR=dict(x=-0.05), BL=dict(x=-0.04), BR=dict(x=0.03))

    STANCE, STRIDE = 0.52, 1.25

    def walk(p, t):
        hide(p)
        r = wave(t, 1, 0.05)
        p.move("body", 0, 0.030 * r, 0.010 + 0.018 * wave(t, 2, 0.1))
        p.turn("body", x=3.5 * r, z=-9 * wave(t, 1, 0.27), y=1.5 * wave(t, 2, 0.3))
        p.turn("chest", z=17 * wave(t, 1, 0.27))
        p.turn("neck", z=-4 * wave(t, 1, 0.27), y=2 * wave(t, 2, 0.3))
        p.turn("head", z=-6 * wave(t, 1, 0.24), y=2 + 3 * wave(t, 2, 0.42))
        p.turn("jaw", y=5 + 4 * wave(t, 2, 0.5))
        for bn, a, ph in (("tail", 14, 0.14), ("tail2", 18, 0.02), ("tail3", 20, -0.10)):
            p.turn(bn, z=a * wave(t, 1, ph))
        ribs(p, lambda i: 0.05 + 0.10 * wave(t, 2, 0.1 - 0.08 * i))
        kw = dict(travel=STRIDE * STANCE, stance=STANCE, fold=36, push=24)
        for leg, ph, y in (("F.L", 0.02, 0.05), ("B.R", 0.0, -0.03), ("F.R", 0.52, -0.05), ("B.L", 0.5, 0.03)):
            f = stepping(t, ph, lift=0.13 if leg[0] == "F" else 0.10, **kw)
            legs.set(p, leg, y=y * (f["z"] > 0.01), **f)

    def attack(p, t):
        """Above ground he can only snap."""
        s = t * 0.7
        load = ease(s, (0, 0), (0.12, 1, "out"), (0.18, 0, "in"))
        out = ease(s, (0.10, 0), (0.18, 1, "in"), (0.30, 0.7), (0.66, 0))
        hide(p)
        p.move("body", -0.06 * load + 0.14 * out, 0, -0.03 * load)
        p.turn("neck", y=-6 * load + 6 * out)
        p.turn("head", y=-14 * load + 4 * out, x=14 * settle(s, 0.18, 1, 6, 7))
        p.turn("jaw", y=32 * ease(s, (0, 0), (0.12, 1), (0.16, 1), (0.19, -0.05, "in"), (0.4, 0)))
        ribs(p, 0.25 * load - 0.15 * out)
        legs.stand(p)

    def under(p, k=1.0):
        p.move("body", 0, 0, -DEEP * k)
        p.turn("neck", y=6 * k)
        p.turn("tail", y=-9 * k)
        for (a, b, c) in LIMBS:
            d = 1 if a[-1] == "L" else -1
            p.turn(a, x=d * 22 * k, z=d * (-20 if "F" in a else 20) * k)
            p.turn(b, x=-d * 10 * k)

    def dig(p, t):
        """The spades throw it out on both sides, the tusks lie back out of the way; then he sinks, and they rise again as he lies still."""
        s = t * 2.0
        k = ease(s, (0.30, 0), (0.90, 0.45), (1.55, 1), (2.0, 1))
        busy = ease(s, (0, 0), (0.18, 1), (1.35, 1), (1.65, 0))
        nose = ease(s, (0, 0), (0.25, 1), (1.2, 0.6), (1.7, 0))
        flat = ease(s, (0.10, 0), (0.50, 1), (1.45, 1), (1.62, -0.35, "out"), (1.95, 0))
        under(p, k)
        p.turn("body", y=12 * nose * (1 - 0.6 * k), x=4 * busy * math.sin(s * 17))
        p.turn("chest", z=7 * busy * math.sin(s * 8.5))
        p.turn("head", y=12 * nose, z=8 * busy * math.sin(s * 17))
        p.turn("tail", z=14 * busy * math.sin(s * 8.5 + 1))
        p.turn("tail2", z=20 * busy * math.sin(s * 8.5))
        ribs(p, 0.0, back=44 * flat)
        for i, (a, b, c) in enumerate(LIMBS):
            d = 1 if a[-1] == "L" else -1
            u = math.sin(s * 17 + (0 if d > 0 else math.pi) + (i > 1) * 1.6) * busy
            p.turn(a, z=d * (34 if "F" in a else 20) * u, y=(20 if "F" in a else 12) * u)
            p.turn(b, z=d * 16 * u)
            p.turn(c, y=-24 * u * ("F" in a))
        hide(p, ease(s, (0.25, 0), (1.45, 1.06), (1.75, 1)))
        p.turn("dirt", z=2.5 * busy * math.sin(s * 17))

    def s_idle(p, t):
        """Only the tusks, and through them a breath from the first to the last."""
        under(p)
        hide(p, 1)
        p.move("body", 0, 0, 0.012 * wave(t, 1))
        ribs(p, lambda i: 0.06 + 0.17 * wave(t, 1, -0.10 * i), back=2 * wave(t, 1))
        p.size("dirt", (1, 1, 1 + 0.05 * wave(t, 1)))

    def s_attack(p, t):
        """They open, and strike shut into the ground one after the other; what goes in here comes out over there."""
        s = t * 1.2
        under(p)
        hide(p, 1)

        def blow(i):
            a = 0.018 * (4 - i)
            return ease(s, (0, 0), (0.045 + a * 0.6, 1.0, "out"), (0.10 + a, -1.35, "in"), (0.42 + a, -1.2), (0.95 + 0.02 * i, 0))
        ribs(p, blow, back=10 * ease(s, (0, 0), (0.1, -1), (0.16, 1, "in"), (1.0, 0)))
        jar = settle(s, 0.15, 1, 6, 7)
        slam = ease(s, (0.06, 0), (0.14, 1, "in"), (0.9, 0))
        p.move("body", 0.05 * slam, 0, 0.035 * ease(s, (0, 0), (0.05, 1), (0.11, -0.6, "in"), (0.8, 0)))
        p.size("dirt", (1 + 0.04 * slam, 1 + 0.06 * slam, 1 + 0.25 * max(0, jar) - 0.12 * slam))

    def born(p, t):
        """Comes up under his own heap: the tusks first, one pair and then another, then the rest of him, and shakes it off."""
        s = t * 2.1
        k = 1 - ease(s, (0.55, 0), (1.15, 1, "out"))
        sh = ease(s, (1.15, 0), (1.28, 1), (1.70, 0)) * math.sin(s * 34)
        under(p, k)
        ribs(p, lambda i: -1.7 * (1 - ease(s, (0.05 + 0.09 * i, 0), (0.30 + 0.09 * i, 1.15), (0.50 + 0.09 * i, 1))) + 0.1 * sh)
        p.turn("body", x=10 * sh, y=-9 * math.sin(math.pi * min(max((s - 0.55) / 0.7, 0), 1)))
        p.turn("chest", z=8 * sh)
        p.turn("head", x=-14 * sh, y=-16 * ease(s, (0.6, 0), (1.0, 1), (1.3, 0)))
        p.turn("jaw", y=26 * ease(s, (0.75, 0), (1.0, 1), (1.18, 0, "in")))
        for bn, a in (("tail", 9), ("tail2", 15), ("tail3", 20)):
            p.turn(bn, z=a * sh)
        hide(p, ease(s, (0, 0.85), (0.5, 1.0), (1.1, 0.5), (1.45, 0)))
        if k < 0.02:
            legs.stand(p)

    def sink(p, k, tw=0.0):
        for (a, b, c), j in zip(LIMBS, (1, 0.8, 0.9, 1.1)):
            d = 1 if a[-1] == "L" else -1
            f = 1 if "F" in a else -1
            p.turn(a, x=d * 20 * k * j, z=d * f * 16 * k * j + 10 * tw)
            p.turn(b, x=d * 16 * k * j)
            p.turn(c, y=14 * k, x=d * 6 * k)

    def death(p, t):
        """Rolls, as his kind does with what it has caught; the tusks stop him half way, and he lies in them as in a cradle."""
        s = t * 1.9
        hide(p)
        rear = ease(s, (0, 0), (0.18, 1, "out"), (0.50, 0))
        roll = ease(s, (0.20, 0), (0.72, 1.06, "in"), (0.95, 0.94), (1.15, 1))
        thud = settle(s, 0.70, 1, 5, 6)
        soft = ease(s, (0.9, 0), (1.7, 1))
        a = 96 * roll
        r = math.radians(a)
        p.turn("root", x=a, z=10 * roll)
        p.move("root", 0, 0.30 * math.sin(r), (0.40 + 0.03 * thud) - 0.40 * math.cos(r) + 0.10 * math.sin(math.pi * min(roll, 1)) - 0.06 * roll)
        p.turn("chest", z=-16 * rear + 10 * soft, y=-10 * rear)
        p.turn("neck", z=8 * roll)
        p.turn("head", y=-20 * rear + 8 * soft, z=-16 * roll)
        p.turn("jaw", y=30 * ease(s, (0, 0), (0.15, 1), (0.9, 0.4), (1.7, 0.75)))
        for bn, q in (("tail", 20), ("tail2", 28), ("tail3", 30)):
            p.turn(bn, z=-q * rear + q * 0.8 * soft + q * 0.5 * thud)
        ribs(p, lambda i: 0.5 * rear - 0.45 * roll * (1 - 0.1 * i))
        sink(p, 0.3 * roll + 0.9 * soft, 1.5 * math.sin(s * 20) * (1 - soft) * roll)

    torn = {}

    def death2(p, t):
        """Blown apart: the basket bursts outward, pair after pair, and he drops flat where he stood."""
        s = t * 1.8
        hide(p)
        up = math.sin(math.pi * min(s / 0.5, 1))
        flat = ease(s, (0.18, 0), (0.50, 1, "in"))
        thud = settle(s, 0.50, 1, 5, 7)
        p.move("body", 0, 0, 0.22 * up - 0.235 * flat + 0.015 * thud)
        p.turn("body", x=14 * up, z=24 * flat)
        p.turn("chest", z=20 * flat, y=-12 * up)
        p.turn("neck", z=14 * flat)
        p.turn("head", x=22 * flat, z=10 * flat, y=-16 * up + 5 * thud)
        p.turn("jaw", y=30 * ease(s, (0, 0), (0.1, 1), (1.2, 0.5)))
        for bn, q in (("tail", 16), ("tail2", 24), ("tail3", 28)):
            p.turn(bn, z=q * flat + q * thud * 0.6)
        ribs(p, 0.6 * flat)
        sink(p, flat, thud)
        tear(p, s, torn, [("rib0.L", (1.3, 1.9, 3.0), (300, 60, 120), 0.08, turn(x=90, z=20)), ("rib1.R", (0.5, -2.4, 3.4), (-340, 40, 90), 0.08, turn(x=-90, z=35)), ("rib2.L", (-0.2, 2.5, 3.9), (380, 60, -90), 0.08, turn(x=90, z=-30)),
                          ("rib3.R", (-1.0, -1.9, 3.2), (-300, 80, -140), 0.08, turn(x=-90, z=-10)), ("rib4.L", (-1.7, 1.2, 2.7), (280, 90, 200), 0.08, turn(x=90, z=60))])

    def death3(p, t):
        """Burnt: he tries to dig. The ground is hard; he gets as far as his nose."""
        s = t * 2.0
        hide(p, 0.25 * ease(s, (0.2, 0), (0.9, 1)))
        mad = ease(s, (0, 0), (0.06, 1), (0.95, 1), (1.20, 0))
        nose = ease(s, (0.05, 0), (0.35, 1))
        flat = ease(s, (1.0, 0), (1.35, 1, "in"))
        thud = settle(s, 1.35, 1, 5, 7)
        sw = math.sin(s * 21)
        p.move("body", 0, 0, -0.06 * nose - 0.165 * flat + 0.01 * thud)
        p.turn("body", y=13 * nose - 9 * flat, x=5 * sw * mad - 6 * flat)
        p.turn("chest", z=10 * math.sin(s * 10) * mad)
        p.turn("neck", y=9 * nose)
        p.turn("head", y=8 * nose - 6 * flat, z=14 * sw * mad)
        p.turn("jaw", y=14 * flat)
        for bn, q in (("tail", 22), ("tail2", 30), ("tail3", 34)):
            p.turn(bn, z=q * math.sin(s * 12) * mad)
        ribs(p, lambda i: 0.3 * mad * math.sin(s * 24 + i) - 0.55 * flat, back=12 * flat)
        for i, (a, b, c) in enumerate(LIMBS):
            d = 1 if a[-1] == "L" else -1
            u = math.sin(s * 21 + (0 if d > 0 else math.pi)) * mad * (1 if "F" in a else 0.4)
            p.turn(a, z=d * 32 * u, y=18 * u)
            p.turn(b, z=d * 14 * u)
        sink(p, flat)

    def s_death(p, t):
        """Found under his heap: it bursts, he comes up as far as the shoulders, and the tusks fall shut."""
        s = t * 1.4
        up = ease(s, (0, 0), (0.20, 1, "out"), (0.60, 0.45, "in"))
        under(p, 1 - 0.55 * up)
        hide(p, 1 - 0.3 * up)
        p.turn("body", y=-16 * up, x=14 * ease(s, (0.1, 0), (0.6, 1)))
        p.turn("neck", y=-14 * up + 20 * ease(s, (0.35, 0), (0.7, 1, "in")), z=14 * up)
        p.turn("jaw", y=32 * up)
        ribs(p, lambda i: 0.9 * ease(s, (0, 0), (0.15, 1), (0.5 + 0.06 * i, 0.4), (0.75 + 0.06 * i, -1.1, "in")))

    m.info["stride"] = STRIDE
    m.info["dug"] = True
    m.info["look"] = {"neck": 0.35, "head": 0.45}
    m.clip("idle", 7.0, idle, True, trail(True))
    m.clip("walk", STRIDE / 4.13, walk, True)
    m.clip("attack", 0.7, attack, False, trail(False), hit=0.18)
    m.clip("born", 2.1, born, False)
    m.clip("set", 2.0, dig, False)
    m.clip("s_idle", 3.6, s_idle, True)
    m.clip("s_attack", 1.2, s_attack, False, hit=0.1)
    m.clip("s_death", 1.4, s_death, False)
    m.clip("death", 1.9, death, False)
    m.clip("death2", 1.8, death2, False)
    m.clip("death3", 2.0, death3, False)
