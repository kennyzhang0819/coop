"""How the Ghoul flies: the sheet does the work, the corpse is dragged along under it, always a little late."""
from blight_moves import *


def clips(m):
    rig = Rig(m)
    rest = rig.rest

    def wings(p, up, tip=0.0, sweep=0.0, hem=0.0):
        """up, tip: degrees the arm and the outer half rise; sweep: tips drawn back."""
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=q * up, z=q * sweep)
            p.turn(f"tipw.{s}", x=q * tip, z=q * sweep * 0.8)
            p.turn(f"hem.{s}", x=q * hem)

    def after(loop, wind=(0, 0, 0), soft=1.0, most=50):
        def do(poses, seconds):
            n = [("hips", rest["hips"] + Vector((-0.10, 0, -0.14)))]
            hang(poses, seconds, n, loop, stiff=34 * soft, damp=5, weight=3, wind=wind, limit=min(40, most * 0.5))
            for s in "LR":
                hang(poses, seconds, [(f"arm.{s}", rest[f"fore.{s}"]), (f"fore.{s}", rest[f"hand.{s}"]), (f"hand.{s}", rest[f"hand.{s}"] + Vector((0.1, 0, -0.16)))], loop, stiff=52 * soft, damp=6, weight=5, wind=wind, limit=most)
                hang(poses, seconds, [(f"thigh.{s}", rest[f"shin.{s}"]), (f"shin.{s}", rest[f"foot.{s}"]), (f"foot.{s}", rest[f"foot.{s}"] + Vector((-0.07, 0, -0.16)))], loop, stiff=34 * soft, damp=4.5, weight=5, wind=wind, limit=most)
            hang(poses, seconds, [("tail", rest["tail"] + Vector((-0.34, 0, -0.1)))], loop, stiff=22, damp=4, weight=7, wind=wind, limit=70)
            hang(poses, seconds, [("stalk", rest["bud"])], loop, stiff=170, damp=8, weight=0, limit=16)
            hang(poses, seconds, [("bud", rest["bud"] + Vector((0.05, 0, -0.17)))], loop, stiff=10, damp=2.2, weight=14, wind=wind, limit=80)
        return do

    def flap(t, n, big):
        """Down fast, up slow; the outer half follows."""
        a = (t * n) % 1.0
        w = math.cos(2 * math.pi * (a + 0.06 * math.sin(2 * math.pi * a)))
        tip = math.cos(2 * math.pi * (a - 0.17))
        return big * w, big * 0.85 * tip, math.sin(2 * math.pi * (a - 0.02))         # the last: how it lifts him

    def idle(p, t):
        """Hangs on the wind; the corpse turns below on its strings. Its lamp searches left and right, and once the head, which had
        sunk, is jerked up to look."""
        w, tip, lift = flap(t, 3, 17)
        s = wave(t, 1)
        seek = ease(t, (0, 0), (0.12, 1), (0.30, 1), (0.42, -1), (0.62, -1), (0.76, 0))
        sunk = ease(t, (0.62, 0), (0.84, 1), (0.88, 1), (0.91, -0.35, "out"), (1, 0))
        p.move("sail", 0.03 * s, 0.03 * wave(t, 1, 0.25), 0.045 * lift + 0.02 * wave(t, 2))
        p.turn("sail", x=4 * wave(t, 1, 0.1), y=-4 + 2 * lift)
        p.turn("chest", x=-5 * wave(t, 1, 0.0), y=6 - 3 * lift, z=10 * seek)
        p.turn("head", x=5 * s, y=4 + 26 * sunk - 3 * lift, z=16 * seek)
        p.turn("jaw", y=10 + 6 * wave(t, 2) + 12 * sunk)
        p.turn("stalk", z=14 * seek)
        wings(p, 7 + w, -4 + tip, 0, 5 * lift)

    stride = 2.4

    def walk(p, t):
        """Leans into it; every beat throws him forward and his legs fly out behind."""
        w, tip, lift = flap(t, 1, 30)
        p.move("sail", 0.045 * lift, 0, 0.065 * lift + 0.02)
        p.turn("sail", x=2 * wave(t, 1, 0.2), y=13 + 4 * lift)
        p.turn("chest", y=14 - 5 * lift)
        p.turn("head", y=-26 + 5 * lift)
        p.turn("jaw", y=14 + 7 * lift)
        wings(p, 4 + w, -5 + tip, -9 + 6 * lift, 8 * lift)
        for s in "LR":
            p.turn(f"thigh.{s}", y=30)
            p.turn(f"shin.{s}", y=14)
            p.turn(f"arm.{s}", y=16)

    def attack(p, t):
        """Backs up with both wings high, is thrown forward by the beat, and spits at the end of it."""
        s = t * 0.85                                                  # what he strikes is two cells off, so the spit comes at once,
        H = 0.13                                                      # and he backs up for the next one behind it
        up = ease(s, (0, 1), (H, 0, "in"), (0.48, 0), (0.74, 1, "out"))
        go = ease(s, (0.02, 0), (H, 1, "in"), (0.24, 0.9), (0.56, 0))
        jar = settle(s, H, 1, 4, 7)
        p.move("sail", -0.16 * up + 0.14 * go, 0, 0.13 * up - 0.06 * go)
        p.turn("sail", y=-4 - 20 * up + 13 * go + 3 * jar)
        p.turn("chest", y=6 - 22 * up + 19 * go)
        p.turn("head", y=4 + 20 * up - 30 * go + 7 * jar)
        p.turn("jaw", y=10 + 10 * up + 40 * go * ease(s, (0, 1), (0.24, 1), (0.45, 0.2)))
        wings(p, 7 + 40 * up - 34 * go, 8 * up - 26 * go * ease(s, (0, 1), (0.2, 1), (0.4, -0.4), (0.55, 0)), 10 * up - 6 * go, -16 * up + 14 * go)
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{sd}", x=q * (10 * up + 26 * go), y=20 * up - 46 * go)
            p.turn(f"thigh.{sd}", y=-12 * up + 4 * go)
        p.size("bud", 1 + 0.3 * go * (s < 0.4))

    def fold(p, k, flat=0.0):
        """The sheet falls in on itself."""
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=q * (-26 - 10 * flat) * k, z=q * -34 * k)
            p.turn(f"tipw.{s}", x=q * (-30 + 10 * flat) * k, z=q * -48 * k)
            p.turn(f"hem.{s}", x=q * 12 * k)

    down = 0.62

    def drop(p, t):
        """The light goes out, the sheet goes slack, and both come down, the corpse first and its shroud over it."""
        s = t * 1.7
        a = ease(s, (0, 0), (0.5, 1))
        hit = ease(s, (down - 0.06, 0), (down + 0.14, 1, "out"))
        lie = ease(s, (down, 0), (down + 0.5, 1))
        j = settle(s, down, 1, 4, 7)
        p.size("bud", ease(s, (0, 1), (0.05, 0.4), (0.09, 1.1), (0.16, 0.3), (0.4, 0.22)))
        p.move("sail", 0.05 * a + 0.05 * hit, 0, -0.60 * hit - 0.20 * lie + 0.02 * max(j, 0))
        p.turn("sail", x=14 * a * (1 - hit) + 6 * lie, y=-4 + 20 * a - 12 * hit, z=18 * lie)
        p.turn("chest", x=-10 * a + 8 * hit, y=6 - 24 * a + 62 * hit + 4 * j)
        p.turn("hips", y=-20 * hit)
        p.turn("head", y=4 + 30 * a - 62 * hit + 9 * j, z=26 * hit)
        p.turn("jaw", y=10 + 18 * a)
        for q, sd in ((1, "L"), (-1, "R")):
            p.turn(f"thigh.{sd}", y=30 * a + 2 * hit, x=q * 8 * hit)
            p.turn(f"shin.{sd}", y=20 * a + 4 * hit)
            p.turn(f"arm.{sd}", y=-24 * a - 44 * hit, x=q * 26 * hit)
            p.turn(f"fore.{sd}", y=10 * hit)
        up_ = 46 * math.sin(math.pi * min(s / (down + 0.25), 1))                       # air under it on the way
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"wing.{sd}", x=q * (up_ + (-4 * lie)), z=q * -12 * lie)
            p.turn(f"tipw.{sd}", x=q * (up_ * 0.9 + 4 * j - 2 * lie), z=q * -18 * lie)
            p.turn(f"hem.{sd}", x=q * (-up_ * 0.3))

    def burst(p, t):
        """Blown apart: the corpse is torn from the sheet and tumbles; the sheet, caught by the blast, turns over and follows."""
        s = t * 1.6
        k = ease(s, (0, 0), (down, 1))
        over = ease(s, (0, 0), (down, 1, "line"))
        hit = ease(s, (down - 0.08, 0), (down + 0.1, 1, "in"))
        p.size("bud", ease(s, (0, 1), (0.1, 1.3), (0.2, 0.3)))
        p.move("sail", -0.35 * k, 0.12 * k, 0.30 * math.sin(math.pi * over) - 0.88 * hit)
        p.turn("sail", x=196 * over, y=20 * math.sin(math.pi * over), z=50 * over)
        fold(p, 0.5 * math.sin(math.pi * over) + 0.06, 1)
        if s <= 0.034:
            burst.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("chest", "head")}
            return
        for b, v, spin, fl, end in (("chest", (0.5, -0.5, 1.5), (40, 330, 60), 0.13, turn(y=86, z=-30)), ("head", (1.0, 0.7, 2.6), (160, -400, 80), 0.10, turn(x=96, z=40))):
            at, R = burst.at[b]
            fly(p, b, s, 0.034, at, v, spin, fl, 9.0, R, end)
        for q, sd in ((1, "L"), (-1, "R")):
            w = math.sin(s * 17 + q) * (1 - hit)
            p.turn(f"arm.{sd}", x=q * 46 * k, y=-40 * k + 24 * w)
            p.turn(f"thigh.{sd}", x=q * 16 * k, y=26 * k - 22 * w)
            p.turn(f"shin.{sd}", y=20 * k)

    def burn(p, t):
        """Burnt: beats wildly with a burning sheet, spins, and comes down in it like a screw."""
        s = t * 1.7
        mad = ease(s, (0, 0), (0.06, 1), (down, 1), (down + 0.3, 0))
        hit = ease(s, (down - 0.06, 0), (down + 0.16, 1, "out"))
        k = ease(s, (down + 0.1, 0), (1.3, 1))
        beat = math.sin(s * 40) * mad * (1 - hit)
        p.move("sail", 0.08 * math.sin(s * 11) * mad, 0.08 * math.cos(s * 11) * mad - 0.08, -0.74 * hit)
        p.turn("sail", x=10 * math.sin(s * 15) * mad * (1 - hit), y=-10 * mad * (1 - hit) + 6 * hit, z=-420 * ease(s, (0, 0), (down + 0.2, 1, "line")))
        p.turn("chest", x=14 * math.sin(s * 19) * mad * (1 - hit), y=-10 * mad + 58 * hit + 18 * k)
        p.turn("head", y=-30 * mad * (1 - hit) + 24 * k, z=26 * math.sin(s * 23) * mad * (1 - hit))
        p.turn("jaw", y=36 * mad + 8)
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"wing.{sd}", x=q * (20 * mad * (1 - hit) + 34 * beat), z=q * -30 * k)
            p.turn(f"tipw.{sd}", x=q * (26 * beat - 6 * hit), z=q * -52 * k)
            p.turn(f"arm.{sd}", x=q * 30 * mad * (1 - hit), y=(-70 + 30 * math.sin(s * 27 + q)) * mad * (1 - hit) - 20 * k)
            p.turn(f"fore.{sd}", y=-40 * k)
            p.turn(f"thigh.{sd}", y=34 * math.sin(s * 25 + 1.6 * q) * mad * (1 - hit) + 26 * hit - 50 * k)
            p.turn(f"shin.{sd}", y=60 * k)

    def rise(p, t):
        """The sheet is pulled out of the ground first, folded to a point like a cloth drawn through a ring; it opens, catches the
        air, and snatches the corpse up after it."""
        s = t * 1.8
        G = -3.0                                                                      # the ground, under who flies
        z = ease(s, (0, G - 1.3), (0.40, G - 0.52, "out"), (0.62, G - 0.60), (1.18, 0.16, "out"), (1.45, 0))
        open_ = ease(s, (0.50, 0), (0.78, 1, "out"))
        beat = ease(s, (0.62, 0), (0.80, 1), (0.98, 0)) * 1.0 + ease(s, (1.0, 0), (1.14, 0.6), (1.3, 0))
        limp = ease(s, (0.4, 1), (1.2, 1), (1.6, 0))
        p.move("sail", 0, 0, z)
        p.turn("sail", x=6 * math.sin(s * 16) * (s < 0.62), y=-4 - 16 * (1 - open_) + 8 * beat)
        p.turn("chest", y=6 + 10 * limp)
        p.turn("head", y=4 + 32 * limp)
        p.turn("jaw", y=10 + 10 * limp)
        for sd, q in (("L", 1), ("R", -1)):
            c = 1 - open_
            p.turn(f"wing.{sd}", x=q * (78 * c + 7 - 44 * beat + 34 * open_ * ease(s, (0.5, 1), (0.9, 0))), z=q * -8 * c)
            p.turn(f"tipw.{sd}", x=q * (10 * c - 26 * beat), z=q * -20 * c)
            p.turn(f"thigh.{sd}", y=22 * limp)
        p.size("bud", 1 + 0.25 * limp)

    m.info["stride"] = stride
    m.info["look"] = {"chest": 0.45, "head": 0.5}
    m.info["down"] = down
    m.clip("idle", 4.2, idle, True, after(True, (-0.3, 0.2, 0)))
    m.clip("walk", 0.5333, walk, True, after(True, (-5, 0, 0)))
    m.clip("attack", 0.85, attack, False, after(False, (0, 0, 0), 2.2, 26), hit=0.13)
    m.clip("rise", 1.8, rise, False, after(False))
    m.clip("death", 1.7, drop, False, None)
    m.clip("death2", 1.6, burst, False, None)
    m.clip("death3", 1.7, burn, False, None)
