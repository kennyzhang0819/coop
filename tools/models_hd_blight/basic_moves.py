"""How Shamblers move: each of the three looks limps on another leg and beats at another moment, so that no crowd is in step."""
from blight_moves import *


def clips(m, k, look):
    rig = Rig(m)
    rest = rig.rest
    bad = look["limp"]
    good = "L" if bad == "R" else "R"
    q = 1 if bad == "L" else -1
    lean = look["lean"]
    ph = (0.0, 0.37, 0.71)[k]

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, seconds):
            hang(poses, seconds, [("stalk1", rest["stalk2"]), ("stalk2", rest["bud"])], loop, stiff=300, damp=11, weight=0, limit=9)
            hang(poses, seconds, [("bud", rest["bud"] + Vector((0.05, 0, -0.17)))], loop, stiff=8, damp=2.2, weight=14, wind=wind, limit=80, floor=0.05)
            if k == 1:
                hang(poses, seconds, [("rope", rest["rope"] + Vector((0.02, 0, -0.27)))], loop, stiff=8, damp=3, weight=12, wind=wind, limit=80, floor=0.03)
        return after

    def reach_out(p, t, much, w=1.0):
        """Both hands before it, one higher, never still."""
        for s, sg in (("L", 1), ("R", -1)):
            hi = (0.10 if (s == "L") == (k != 1) else -0.06) * w
            at = p.point("chest", rest[f"arm.{s}"] + Vector((0.20 + 0.10 * much + 0.02 * noisy(t, 3 + k + sg), sg * (0.045 + 0.02 * noisy(t, 9 + sg)), -0.13 + hi + 0.03 * noisy(t, 5 + 2 * sg + k))))
            rig.arm(p, s, at, (-0.5, sg, -0.5))
            p.turn(f"hand.{s}", x=sg * 14, y=-10 - 16 * hi / 0.1 + 14 * noisy(t, 21 + sg), z=-sg * 10)

    def batted(poses, seconds):
        trail(True)(poses, seconds)
        if k == 0:                                                     # the light he struck swings out and comes back to him
            for i, p in enumerate(poses):
                t = (i / (len(poses) - 1) - 0.425) * seconds
                a = math.sin(t * 5.2) * math.exp(-t * 1.5) if t > 0 else 0.0
                p.turn("bud", y=-78 * a, z=0)
                p.turn("stalk2", y=-9 * a)

    stand = {"L": (0.05, 0.115, 0, 0, 10), "R": (-0.05, -0.115, 0, 0, -16)}

    def idle(p, t):
        """Each has a habit. The drowned one looks at his light and bats it away; the hanged one is hitched up by his strings and let
        down again; the split one's head falls to the side, and he shoves it back with his stump."""
        b, s = wave(t, 2, ph), wave(t, 1, ph)
        tw = ease(t, (0.78, 0), (0.80, 1, "out"), (0.835, -0.5), (0.87, 0.7), (0.94, 0))
        p.move("hips", 0.0, 0.016 * s, -0.03 - 0.004 * b)
        p.turn("hips", x=3 * s, y=4)
        p.turn("chest", x=-5 * s + 3 * tw, y=10 * lean + 2 * b, z=6 * wave(t, 1, ph + 0.3))
        if k == 0:
            gaze = ease(t, (0.14, 0), (0.24, 1), (0.50, 1), (0.62, 0))
            bat = ease(t, (0.34, 0), (0.40, -0.45), (0.43, 1, "in"), (0.48, 0.8), (0.58, 0))
            p.turn("head", x=5 * s + 10 * tw - 6 * gaze, y=4 - 3 * b - 4 * gaze, z=12 * wave(t, 1, 0.5) * (1 - gaze) + 14 * tw + 10 * gaze)
            p.turn("jaw", y=10 + 5 * b + 8 * tw + 8 * gaze)
            rig.feet(p, stand)
            reach_out(p, t, 0.0, 0.8)
            at = p.world("hand.L")[1].lerp(p.point("chest", rest["arm.L"] + Vector((0.30 + 0.06 * bat, -0.06 - 0.10 * bat, 0.08))), max(0, ease(t, (0.26, 0), (0.38, 1), (0.48, 1), (0.60, 0))))
            rig.arm(p, "L", at, (-0.5, 1, -0.5))
            p.turn("hand.L", x=14, y=-10 - 26 * bat, z=-10 - 30 * bat)
        elif k == 1:
            up = ease(t, (0.24, 0), (0.29, 1, "out"), (0.50, 0.9), (0.535, 0, "in"))
            j = settle((t - 0.535) * 4, 0, 1, 2.6, 5) if t > 0.535 else 0
            sway = math.sin((t - 0.29) * 34) * up
            p.move("hips", -0.01 * up, 0, 0.062 * up - 0.03 * j)
            p.turn("chest", x=5 * sway, y=-8 * up + 7 * j)
            p.turn("head", x=q * 12 * (1 - up) + 5 * s + 8 * tw, y=4 - 3 * b + 26 * up - 10 * j, z=12 * wave(t, 1, ph + 0.5) * (1 - up) + 9 * sway)
            p.turn("jaw", y=10)
            rig.feet(p, {sd: (x + 0.02 * up, y, 0.030 * up, 42 * up, yaw) for sd, (x, y, _, _, yaw) in stand.items()})
            reach_out(p, t, 0.0, 0.8)
            for sd, sg in (("L", 1), ("R", -1)):                     # his arms hang while he does
                at = p.world(f"hand.{sd}")[1].lerp(p.point("chest", rest[f"arm.{sd}"] + Vector((0.05 + 0.03 * sway, sg * 0.05, -0.29))), up)
                rig.arm(p, sd, at, (-0.5, sg, -0.3))
        else:
            fall = ease(t, (0.18, 0), (0.22, 0.25), (0.27, 1, "in"), (0.46, 1), (0.505, -0.1, "in"), (0.54, 0))
            j = settle((t - 0.27) * 4, 0, 1, 3, 6) * (0.27 < t < 0.46)
            p.turn("head", x=-(46 * fall + 7 * j) + 5 * s + 10 * tw * (1 - abs(fall)), y=4 - 3 * b + 6 * fall, z=12 * wave(t, 1, ph + 0.5) * (1 - abs(fall)) - 8 * fall)
            p.turn("jaw", y=10 + 5 * b + 8 * tw + 14 * fall)
            rig.feet(p, stand)
            reach_out(p, t, 0.0, 0.8)
            at = p.world("hand.L")[1].lerp(p.point("chest", rest["arm.L"] + Vector((0.13, -0.10 + 0.05 * fall, 0.13))), ease(t, (0.36, 0), (0.45, 1), (0.51, 1), (0.62, 0)))
            rig.arm(p, "L", at, (-0.4, 1, -0.3))

    stride = 0.8

    def walk(p, t):
        """A step with the good leg, then the other is dragged after it."""
        u = (t + ph) % 1.0
        c = lambda a: math.cos(2 * math.pi * (u - a))
        fall = c(0.12)                                          # he falls onto the good leg
        p.move("hips", 0.03 * c(0.95), -q * 0.032 * c(0.2), -0.042 - 0.018 * fall - 0.008 * math.cos(4 * math.pi * (u - 0.1)))
        p.turn("hips", x=q * 9 * c(0.2), y=7 + 3 * c(0.05), z=q * 13 * c(0.0))
        p.turn("chest", x=-q * 13 * c(0.26), y=11 * lean + 8 * c(0.18), z=-q * 12 * c(0.1))
        p.turn("head", x=q * (9 + 11 * c(0.38)), y=-4 + 9 * c(0.34), z=q * 7 * c(0.2))
        p.turn("jaw", y=12 + 8 * c(0.3))
        x, z, a = stride_foot(u, stride, 0.56, 0.21, 0.085, -10, 30)
        x2, z2, a2 = stride_foot(u + 0.45, stride, 0.62, 0.13, 0.028, 8, 52, 0.9)
        rig.feet(p, {good: (x, -q * 0.10, z, a, -q * 4), bad: (x2, q * 0.125, z2, a2, q * 34)})
        reach_out(p, u, 0.5 * c(0.2))

    def attack(p, t):
        s = t * 0.7
        H = 0.2
        up = ease(s, (0, 0), (0.11, 1, "out"), (H, 0, "in"), (0.7, 0))
        hit = max(0, min((s - 0.08) / (H - 0.08), 1)) ** 2 if s < H else ease(s, (H, 1), (0.34, 0.9), (0.62, 0))
        jar = settle(s, H, 1, 7, 12)
        p.move("hips", -0.03 * up + 0.09 * hit, 0, -0.03 - 0.03 * hit)
        p.turn("hips", y=2 - 6 * up + 10 * hit)
        p.turn("chest", x=-q * 6 * up, y=8 * lean - 18 * up + 22 * hit + 3 * jar, z=q * (18 * up - 14 * hit))
        p.turn("head", x=q * 10, y=-6 * up - 16 * hit + 5 * jar)
        p.turn("jaw", y=12 + 30 * up + 14 * max(jar, 0))
        st = ease(s, (0.05, 0), (0.18, 1), (0.42, 1), (0.66, 0))
        rig.feet(p, {good: (0.0 + 0.16 * st, -q * 0.115, 0.04 * math.sin(math.pi * st), 0, -q * 10), bad: (-0.07, q * 0.12, 0, 16 * st, q * 24)})
        for side, sg in (("L", 1), ("R", -1)):
            first = 1.0 if side == good else 0.75
            lo = Vector((0.24, sg * 0.05, -0.12 + (0.10 if side == good else -0.02)))
            hi = Vector((0.06, sg * 0.11, 0.24 * first))
            dn = Vector((0.31, -sg * 0.05, -0.20))
            at = p.point("chest", rest[f"arm.{side}"] + lo.lerp(hi, up).lerp(dn, hit))
            rig.arm(p, side, at, (-0.4, sg, -0.2))
            p.turn(f"hand.{side}", y=-40 * up + 26 * hit)

    def rise(p, t):
        """The growth comes out first and hauls him after it by his back, limp, his feet off the ground; then it lets go and he wakes."""
        s = t * 1.9
        dz = ease(s, (0, -1.50), (0.42, -0.78, "out"), (0.55, -0.80), (1.02, 0.115), (1.20, 0.09), (1.32, -0.085, "in"), (1.52, -0.03))
        limp_ = ease(s, (0, 1), (1.22, 1), (1.34, 0.5), (1.55, 0))
        j = settle(s, 1.32, 1, 3.4, 6)
        sway = math.sin((s - 0.5) * 9) * ease(s, (0.5, 0), (0.8, 1), (1.25, 0.6), (1.35, 0))
        p.move("hips", -0.05 * limp_, 0.03 * sway, dz)
        p.turn("hips", x=7 * sway, y=4 + 10 * limp_, z=12 * sway)
        p.turn("chest", x=-4 * sway, y=10 * lean + 13 * limp_ + 7 * j, z=5 * sway)
        p.turn("head", x=q * 12 + 12 * sway, y=4 + 36 * limp_ - 12 * j, z=10 * sway)
        p.turn("jaw", y=10 + 14 * limp_)
        for sd, (x, y, _, _, yaw) in stand.items():
            sg = 1 if sd == "L" else -1
            hip = p.world(f"thigh.{sd}")[1]
            hung = Vector((hip.x - 0.07 - 0.03 * sway * sg, hip.y + 0.012 * sg, hip.z - 0.35))
            down = Vector((x, y, rest[f"foot.{sd}"].z))
            k_ = ease(s, (1.16, 0), (1.32, 1, "in"))
            at = hung.lerp(down, k_)
            rig.feet(p, {sd: (at.x, at.y, at.z - rest[f"foot.{sd}"].z, 48 * (1 - k_), yaw)})
        reach_out(p, t, 0.0, 0.8)
        for sd, sg in (("L", 1), ("R", -1)):
            hang_ = p.point("chest", rest[f"arm.{sd}"]) + Vector((0.07 - 0.05 * sway * sg, sg * 0.035, -0.30))
            rig.arm(p, sd, p.world(f"hand.{sd}")[1].lerp(hang_, min(limp_ * 1.3, 1)), (-0.5, sg, -0.3))

    def limp_arms(p, a, spread=0.0):
        for side, sg in (("L", 1), ("R", -1)):
            p.turn(f"arm.{side}", x=sg * 24 * spread * a, y=(12 - 60 * spread) * a)
            p.turn(f"fore.{side}", y=(28 - 30 * spread) * a)

    def drop(p, t):
        """The strings are cut: he folds on the spot and tips over."""
        s = t * 1.2
        a = ease(s, (0, 0), (0.30, 1, "in"))
        b = ease(s, (0.34, 0), (0.72, 1, "in"))
        j = settle(s, 0.30, 1, 4, 9) + settle(s, 0.72, 1, 5, 10)
        side = 34 * q
        p.move("hips", 0.02 * a + 0.16 * b, q * 0.05 * b, -0.03 - 0.17 * a - 0.17 * b + 0.012 * max(j, 0))
        p.turn("hips", x=side * 0.4 * b, y=4 + 78 * b, z=side * b)
        p.turn("chest", x=q * 8 * a, y=10 * lean + 22 * a - 22 * b + 5 * j, z=q * 8 * a)
        p.turn("head", x=q * 24 * a, y=22 * a - 36 * b + 8 * j, z=q * 30 * b)
        p.turn("jaw", y=12 + 16 * a)
        p.size("bud", ease(s, (0, 1), (0.05, 0.4), (0.09, 1.1), (0.16, 0.3), (0.4, 0.22)))
        for sd, sg in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{sd}", x=sg * 10 * a, y=-26 * a + 22 * b)
            p.turn(f"shin.{sd}", y=102 * a - (74 - 14 * sg) * b)
            p.turn(f"foot.{sd}", y=20 * a + 20 * b)
        limp_arms(p, a)
        p.turn("arm.L", y=-88 * b)
        p.turn("arm.R", y=-52 * b)

    def burst(p, t):
        """Blown apart: head, lamp and arms part from him in the air."""
        s = t * 1.2
        fl = ease(s, (0, 0), (0.46, 1))
        up = 0.30 * math.sin(math.pi * min(s / 0.46, 1))
        over = ease(s, (0, 0), (0.46, 1, "line"))
        j = settle(s, 0.46, 1, 5, 10)
        p.move("hips", -0.75 * fl - 0.06 * ease(s, (0.46, 0), (0.7, 1, "out")), 0.16 * q * fl, up - 0.375 * ease(s, (0.05, 0), (0.46, 1, "in")) + 0.02 * max(j, 0))
        p.turn("hips", x=60 * q * over * (1 - over) * 2, y=-86 * over, z=40 * q * over)
        p.turn("chest", y=-30 * math.sin(math.pi * over) - 3 * j)
        limp_arms(p, math.sin(math.pi * min(over, 0.8)), 1.0)
        fk = math.sin(math.pi * over)
        for sd, sg in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{sd}", x=sg * 16 * over, y=(-50 - 20 * sg) * fk)
            p.turn(f"shin.{sd}", y=(50 + 20 * sg) * fk + 12 * over)
        if s <= 0.034:
            burst.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("head", "bud")}
        for b, v, spin, floor in (("head", (0.3, -0.5 * q, 3.0), (200, -420, 60), 0.085), ("bud", (-0.7, 0.8 * q, 3.1), (0, 300, 200), 0.09)):
            at, R = burst.at[b]
            end = turn(x=95, z=30) if b == "head" else turn(y=95, z=60)
            fly(p, b, s, 0.034, at, v, spin, floor, 9.0, R, end)

    def burn(p, t):
        """Burnt: runs a few blind steps, arms up, and curls together."""
        s = t * 1.6
        mad = ease(s, (0, 0), (0.1, 1), (0.6, 1), (0.85, 0))
        a = ease(s, (0.55, 0), (0.95, 1, "in"))
        b = ease(s, (0.98, 0), (1.3, 1, "in"))
        go = ease(s, (0, 0), (0.7, 1, "line"))
        p.move("hips", 0.34 * go, 0.05 * math.sin(s * 11) * mad + 0.13 * q * b, -0.04 - 0.19 * a - 0.10 * b)
        p.turn("hips", x=8 * math.sin(s * 13) * mad - 68 * q * b, y=8 + 8 * a, z=16 * math.sin(s * 9) * mad)
        p.turn("chest", x=10 * math.sin(s * 17) * mad, y=-14 * mad + 50 * a, z=24 * math.sin(s * 12) * mad)
        p.turn("head", x=12 * math.sin(s * 21) * mad, y=-26 * mad + 34 * a)
        p.turn("jaw", y=34 * mad + 12)
        for sd, sg in (("L", 1), ("R", -1)):
            w = math.sin(s * 17 + (0 if sg > 0 else math.pi)) * mad * (1 - a)
            p.turn(f"thigh.{sd}", x=sg * 5, y=-34 * w - 82 * a)
            p.turn(f"shin.{sd}", y=24 * mad * (1 - a) + 20 * max(w, 0) + 128 * a)
            p.turn(f"foot.{sd}", y=-30 * a)
            at = p.point("chest", Vector((0.24 - 0.02 * a, sg * (0.15 - 0.05 * a), 0.98 - 0.14 * a + 0.07 * math.sin(s * 19 + 2 * sg) * mad)))
            free = ease(s, (0, 0), (0.14, 1))
            rig.arm(p, sd, rest[f"hand.{sd}"].lerp(at, free), (-0.3, sg, -0.4))

    m.info["stride"] = stride
    m.info["look"] = {"chest": 0.3, "head": 0.6}
    m.clip("idle", 4.0, idle, True, batted)
    m.clip("walk", 0.9, walk, True, trail(True, (-1.5, 0, 0)))
    m.clip("attack", 0.7, attack, False, trail(False), hit=0.2)
    m.clip("rise", 1.9, rise, False, trail(False))
    m.clip("death", 1.2, drop, False, trail(False))
    m.clip("death2", 1.2, burst, False)
    m.clip("death3", 1.6, burn, False, trail(False))
