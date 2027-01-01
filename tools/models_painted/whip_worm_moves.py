"""The Whip Worm at table: one eye keeps to the door, the other to the fly; he snaps at it, misses, and is left with his own tongue.
When somebody does come he is quick."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def bow(p, a, turn=0.0, roll=0.0):
        """Bends the whole of him forward, a little in each joint."""
        for b, k in (("low", 0.18), ("mid", 0.38), ("neck", 0.44)):
            p.turn(b, y=a * k, z=turn * k, x=roll * k)

    def eyes(p, l, r):
        for q, (z, y) in (("L", l), ("R", r)):
            p.turn(f"eye.{q}", z=z, y=y)

    def buzz(p, s, x, y, z, face):
        p.move("fly", x, y, z)
        p.turn("fly", z=face, y=8 * math.sin(2 * math.pi * s * 4 / 3))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"fwing.{q}", x=d * (20 + 45 * math.sin(2 * math.pi * 12 * s)))

    def idle(p, t):
        s = t * 9.0
        b = wave(t, 3)
        # the fly: round him twice, sits on his nose, and is off in time
        a = ease(s, (0, 0), (4.2, 1), (4.21, 1)) * 720
        ra = math.radians(a)
        near = ease(s, (3.6, 0), (4.3, 1), (5.55, 1), (5.70, 0))
        gone = ease(s, (5.55, 0), (5.85, 1, "out"), (7.6, 1), (9.0, 0))
        x = (-0.55 + 0.62 * math.cos(ra)) * (1 - near) + near * (-0.02) - 0.07 * (1 - near) + 0.10 * gone
        y = 0.62 * math.sin(ra) * (1 - near) - 0.35 * gone * (1 - near)
        z = (0.16 * wave(t, 3) * (1 - gone)) * (1 - near) - 0.265 * near + 0.38 * gone * (1 - near)
        buzz(p, s, x, y, z, (a + 90) * (1 - near) + 180 * near - 60 * gone * (1 - near))
        aim = ease(s, (4.4, 0), (5.2, 1), (5.5, 1), (5.6, 0))
        snap = ease(s, (5.50, 0), (5.58, 1, "in"), (5.72, 1), (6.1, 0))
        chew = ease(s, (6.0, 0), (6.2, 1), (7.1, 1), (7.4, 0))
        sad = ease(s, (6.9, 0), (7.4, 1), (8.2, 1), (9.0, 0))
        look = math.sin(ra) * (1 - near) * (s < 4.3)
        bow(p, 3 * b - 9 * aim + 17 * snap + 7 * sad, 15 * look, 3 * wave(t, 2))
        p.turn("head", y=-7 * aim + 4 * snap + 7 * sad, z=14 * look, x=5 * math.sin(s * 7) * chew)
        p.turn("jaw", y=2 + 40 * ease(s, (5.47, 0), (5.53, 1), (5.60, 1), (5.66, 0, "in")) + 9 * chew * (0.5 + 0.5 * math.sin(s * 14)))
        cross = near * (1 - ease(s, (5.55, 0), (5.7, 1)))
        on = ease(s, (0, 0), (0.5, 1), (3.9, 1), (4.3, 0))
        fl = (40 * math.sin(ra + 0.2) * on, -22 * math.cos(s * 2.1) * on)
        door = (24 * wave(t, 2, 0.2), 10)
        k = 1 - cross - sad
        eyes(p, (fl[0] * k - 46 * cross, fl[1] * k - 6 * cross + 24 * sad), (door[0] * k + 46 * cross, door[1] * k - 6 * cross + 24 * sad))
        p.size("tongue", (1 + 0.12 * chew * math.sin(s * 14), 1, 1))
        for q in ("low", "mid"):
            p.size(q, (1 + 0.008 * b, 1 + 0.008 * b, 1))

    def napkin(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("bib", rest["bib"] + Vector((0.05, 0, -0.5)))], loop, stiff=70, damp=7, weight=2, limit=24)
        return after

    def attack(p, t):
        """Back, and out with it: the tongue itself is the game's, this is where it starts."""
        s = t * 0.9
        back = ease(s, (0, 0), (0.17, 1, "out"), (0.255, 0, "in"))
        out = ease(s, (0.17, 0), (0.27, 1, "in"), (0.40, 0.9), (0.85, 0))
        jar = settle(s, 0.45, 1, 6, 8) * (s > 0.45) * (1 - ease(s, (0.7, 0), (0.9, 1)))
        bow(p, -30 * back + 34 * out + 5 * jar)
        p.turn("head", y=-14 * back - 10 * out)
        p.turn("jaw", y=5 * back + 48 * ease(s, (0.19, 0), (0.25, 1), (0.40, 1), (0.50, 0, "in")))
        n = max(0.02, 1 - ease(s, (0.22, 0), (0.25, 1), (0.42, 1), (0.50, 0)))
        p.size("tongue", (n, n, n))
        eyes(p, (-34 * max(back, out), 4), (34 * max(back, out), 4))
        buzz(p, s, -0.9 * out - 0.1, -0.3 * out, 0.3 * out, 120)
        for q, k in (("low", 0.05), ("mid", 0.05)):
            p.size(q, (1 + k * back - 0.03 * out, 1 + k * back - 0.03 * out, 1))

    def attack_(p, t):
        attack(p, t)
        e = ease(t, (0, 0), (0.06, 1), (0.90, 1), (1, 0))
        buzz(p, t * 0.9, (-0.9 * math.sin(math.pi * t) - 0.1) * e, -0.3 * math.sin(math.pi * t), 0.3 * math.sin(math.pi * t), 120 * e)

    def death(p, t):
        """He goes down into his hole, backwards and offended; the napkin is the last one sees."""
        s = t * 2.2
        up = ease(s, (0, 0), (0.25, 1, "out"), (0.6, 0))
        wr = math.sin(s * 16) * ease(s, (0, 0), (0.15, 1), (0.9, 0))
        k = ease(s, (0.45, 0), (1.25, 1, "in"))
        bow(p, -24 * up + 30 * k, 26 * wr, 16 * wr)
        p.move("low", 0, 0, 0.06 * up - 1.55 * k)
        p.size("low", (1 - 0.12 * k, 1 - 0.12 * k, 1))
        p.turn("head", y=-20 * up + 25 * k, z=18 * wr)
        p.turn("jaw", y=36 * up + 10 * abs(wr))
        eyes(p, (40 * wr, -20 * up), (-40 * wr, -20 * up))
        buzz(p, s, -0.3 + 0.2 * math.sin(s * 3), 0.3 * math.cos(s * 3), 0.7 * ease(s, (0.3, 0), (2.2, 1)), 90 * s)
        p.size("base", (1, 1, 1 - 0.30 * ease(s, (0.9, 0), (1.5, 1))))

    for pre in ("", "s_"):
        m.clip(pre + "idle", 9.0, idle, True, napkin(True))
        m.clip(pre + "attack", 0.9, attack_, False, napkin(False), hit=0.27)
    m.clip("death", 2.2, death)
