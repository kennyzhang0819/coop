"""How the Bog Hexer moves: on three legs, the staff the third; nothing on him hurries but the frog."""
from blight_moves import *


def clips(m):
    import bog_hexer as H
    rig = Rig(m)
    rest = rig.rest
    stand = {"L": (0.02, 0.27, 0, 0, 14), "R": (-0.10, -0.27, 0, 0, -20)}
    up = Vector((0, 0, 1))

    def hold(p, grip, lean=(0, 0, 0)):
        """His right hand at a place with the staff in it, leaned by degrees."""
        g = Vector(H.GRIP)
        R = turn(*lean)
        off = R @ (rest["hand.R"] - g)
        p.reach("arm.R", "fore.R", "hand.R", Vector(grip) + off, (-0.5, -1.0, -0.2))
        p.to("hand.R", R)
        p.to("staff", R)

    def left(p, at, pole=(-0.5, 1.0, -0.2)):
        rig.arm(p, "L", at, pole)

    def knee(p):
        """The left hand lies on his knee or wherever it hangs."""
        return p.point("chest", rest["arm.L"] + Vector((0.34, 0.20, -0.62)))

    def after(loop, wind=(0, 0, 0), light=12, floor=None):
        def do(poses, seconds):
            hang(poses, seconds, [("beard1", rest["beard2"]), ("beard2", rest["beard2"] + Vector((-0.02, 0, -0.46)))], loop, stiff=22, damp=4.0, weight=8, wind=wind, limit=50, floor=floor)
            hang(poses, seconds, [("cloak", rest["cloak"] + Vector((-0.20, 0, -0.66)))], loop, stiff=44, damp=5, weight=4, wind=wind, limit=34, floor=floor)
            hang(poses, seconds, [("skirt", rest["skirt"] + Vector((0, 0, -0.5)))], loop, stiff=40, damp=5, weight=6, wind=wind, limit=34, floor=floor)
            hang(poses, seconds, [("lantern", rest["tip"])], loop, stiff=light, damp=2.2, weight=14, wind=wind, limit=80, floor=floor)
            for b, k in (("reeds1", 50), ("reeds2", 38)):
                hang(poses, seconds, [(b, rest[b] + Vector((-0.1, 0, 0.9)))], loop, stiff=k, damp=3.0, weight=-1, wind=wind, limit=40, floor=floor)
        return do

    def hop(p, t, a, high=0.16, z=0.0):
        """The frog: gathers itself, jumps, sits."""
        k = ease(t, (a - 0.02, 0), (a, 1))
        j = ease(t, (a, 0), (a + 0.05, 1, "line"))
        if 0 < j < 1:
            p.move("frog", 0, 0, high * math.sin(math.pi * j))
            p.turn("frog", y=-26 * math.cos(math.pi * j))
        elif k < 1 or t < a + 0.08:
            s = k * (t < a) + ease(t, (a + 0.05, 1), (a + 0.08, 0)) * (t >= a + 0.05)
            p.size("frog", (1 + 0.16 * s, 1 + 0.16 * s, 1 - 0.28 * s))
        if z:
            p.turn("frog", z=z * ease(t, (a, 0), (a + 0.05, 1)))

    def idle(p, t):
        """He sags on his staff and nearly falls asleep; the frog croaks, and he looks up at it from under the leaf."""
        b = wave(t, 2)
        nod = ease(t, (0.05, 0), (0.42, 1), (0.46, 0, "out"))
        look = ease(t, (0.48, 0), (0.54, 1, "out"), (0.72, 1), (0.80, 0))
        croak = sum(ease(t, (a, 0), (a + 0.02, 1, "out"), (a + 0.06, 0)) for a in (0.43, 0.52, 0.60))
        p.move("hips", 0, 0.015 * wave(t, 1), -0.03 - 0.07 * nod + 0.008 * b)
        p.turn("hips", y=2)
        p.turn("chest", y=3 + 13 * nod - 2 * b - 5 * look, x=2 * wave(t, 1, 0.2), z=3 * wave(t, 1, 0.3))
        p.turn("head", y=2 + 16 * nod - 16 * look, x=8 * look, z=-10 * look + 3 * wave(t, 1, 0.1))
        p.turn("hat", y=3 * nod)
        p.size("frog", (1 + 0.10 * croak, 1 + 0.20 * croak, 1 + 0.10 * croak))
        hop(p, t, 0.86, 0.14)
        rig.feet(p, stand)
        g = Vector(H.GRIP)
        hold(p, (g.x + 0.02 * nod, g.y, g.z - 0.02 * nod), (1.5 * wave(t, 1, 0.1), 2 * nod, 0))
        left(p, knee(p) + Vector((0.02, 0, 0.02 * b)))
        p.turn("fingers.L", y=8 * noisy(t, 4, (3, 5, 8)))
        p.size("glow", 1 + 0.06 * wave(t, 3) + 0.05 * noisy(t, 9, (7, 11, 13)))

    stride, ground = 1.44, 0.62

    def walk(p, t):
        """Staff, foot, foot: the lantern goes before."""
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        p.move("hips", 0.02 * c(0.1, 2), 0.04 * c(0.29), -0.06 - 0.025 * c(0.11, 2))
        p.turn("hips", x=-6 * c(0.3), y=5, z=-7 * c(0.0))
        p.turn("chest", x=7 * c(0.34), y=7 + 3 * c(0.2, 2), z=8 * c(0.07))
        p.turn("head", x=-3 * c(0.36), y=-5 - 3 * c(0.27, 2), z=-3 * c(0.07))
        p.turn("hat", x=3 * c(0.45), y=2 * c(0.35, 2))
        p.size("frog", (1, 1, 1 - 0.10 * max(0, c(0.18, 2))))
        for s, off in (("L", 0.0), ("R", 0.5)):
            q = 1 if s == "L" else -1
            x, z, a = stride_foot(t + off, stride, ground, 0.58, 0.15, -12, 40)
            rig.feet(p, {s: (x - 0.06, q * 0.24, z, a, q * 10)}, (1, 0.3, 0.1))
        # the staff stands while the left foot does, and swings ahead with the right one
        u = (t + 0.02) % 1
        if u < ground:
            k = u / ground
            x, z = 0.30 - stride * ground * (k - 0.0) + 0.16, 0.0
        else:
            k = (u - ground) / (1 - ground)
            s_ = k * k * (3 - 2 * k)
            x, z = 0.30 - stride * ground + 0.16 + stride * ground * s_, 0.20 * math.sin(math.pi * k)
        foot = Vector((0.56 + x - 0.16, -0.66, z))
        hand = Vector((0.40 + 0.30 * (x - 0.02), -0.66, 1.00 + z * 0.8))
        lean = math.degrees(math.atan2(hand.x - foot.x, max(hand.z - foot.z, 0.2)))
        hold(p, hand, (0, lean * 0.9 + 4, 0))
        sw = c(0.5 - 0.03)
        left(p, p.point("chest", rest["arm.L"] + Vector((0.16 + 0.24 * sw, 0.20, -0.66 + 0.05 * abs(sw)))))
        p.turn("fingers.L", y=10 + 8 * sw)

    def attack(p, t):
        """He swings the lantern at them like a censer: a handful of its light flies off. Then he hauls it back over his shoulder."""
        s = t * 1.5
        H_ = 0.20
        cock = ease(s, (0, 1), (0.05, 1.08), (H_, 0, "in"), (0.92, 0), (1.34, 1))
        hit = ease(s, (0.05, 0), (H_, 1, "in"), (0.42, 0.92), (0.95, 0))
        j = settle(s, H_, 1, 4, 6)
        stp = ease(s, (0, 0.3), (0.18, 1), (0.60, 1), (0.95, 0), (1.34, 0.3))
        p.move("hips", -0.08 * cock + 0.14 * hit, 0, -0.05 - 0.05 * hit)
        p.turn("hips", y=-3 * cock + 7 * hit, z=-10 * cock + 10 * hit)
        p.turn("chest", y=2 - 11 * cock + 17 * hit + 2 * j, z=-20 * cock + 22 * hit, x=4 * cock - 4 * hit)
        p.turn("head", y=6 * cock - 13 * hit, z=20 * cock - 20 * hit)
        p.turn("hat", y=-5 * cock + 8 * hit + 4 * j)
        p.size("frog", (1, 1, 1 - 0.22 * max(hit, 0)))
        rig.feet(p, {"L": (0.02 + 0.24 * stp, 0.27, 0.08 * math.sin(math.pi * min(max((s - 0.60) / 0.35, 0), 1)), 0, 14), "R": (-0.14, -0.27, 0, 16 * hit, -24)}, (1, 0.3, 0.1))
        g = Vector(H.GRIP)
        back = Vector((0.10, -0.70, 1.42))
        out = Vector((0.82, -0.44, 1.26))
        at = g.lerp(back, max(cock, 0)).lerp(out, hit) + Vector((0, 0, 0.14)) * math.sin(math.pi * min(max(hit, 0), 1)) * (s < H_)
        hold(p, at, (-8 * hit, -34 * cock + 44 * hit + 4 * j, 10 * cock - 8 * hit))
        left(p, knee(p).lerp(p.point("chest", rest["arm.L"] + Vector((0.52, 0.10, 0.02))), max(cock, 0)) + Vector((-0.24, 0.12, 0.10)) * hit)
        p.turn("fingers.L", y=6 - 16 * cock)
        p.size("glow", ease(s, (0, 1.25), (H_ - 0.02, 1.35), (H_ + 0.05, 0.45), (1.0, 1.0), (1.5, 1.25)))

    def call(p, t):
        """The call, 4 s and a bit: the staff goes up as high as he is long, he circles the lantern over himself, faster and faster, and
        howls with his head back; at the end he rams the staff into the ground, and they come."""
        s = t * 4.7
        H_ = 4.0
        up_ = ease(s, (0, 0), (0.55, 1, "out"), (H_ - 0.16, 1.06), (H_, 0, "in"))
        slam = ease(s, (H_ - 0.16, 0), (H_, 1, "in"), (4.35, 0.8), (4.7, 0))
        j = settle(s, H_, 1, 4, 6)
        k = ease(s, (0.3, 0), (H_, 1, "line"))
        turns = 2 * math.pi * (0.8 * max(s - 0.4, 0) + 0.34 * max(s - 0.4, 0) ** 2)
        big = ease(s, (0.4, 0), (1.0, 1), (H_ - 0.2, 1), (H_ - 0.05, 0))
        sw, cw = math.sin(turns) * big, math.cos(turns) * big
        howl = max(0.0, math.sin(2 * math.pi * (s - 0.5) / 1.16)) * big
        p.move("hips", 0, 0.03 * sw, -0.04 + 0.07 * up_ - 0.16 * slam)
        p.turn("hips", y=-2 * up_ + 6 * slam, x=3 * sw)
        p.turn("chest", y=3 - 17 * up_ - 5 * howl + 20 * slam + 3 * j, x=-5 * sw, z=5 * cw)
        p.turn("head", y=-16 * up_ - 16 * howl + 8 * slam, z=5 * sw)
        p.turn("hat", y=-4 * howl + 6 * j, x=-4 * sw)
        p.size("frog", (1 + 0.12 * howl, 1 + 0.30 * howl, 1 + 0.10 * howl))
        rig.feet(p, {"L": (0.06, 0.32, 0, 0, 18), "R": (-0.10, -0.32, 0, 0, -24)}, (1, 0.4, 0.1))
        g = Vector(H.GRIP)
        hi = p.point("chest", rest["arm.R"] + Vector((0.34, -0.06, 0.34)))
        hold(p, g.lerp(hi, min(up_, 1.06)) + Vector((0, 0, -0.06 * slam)), (11 * sw, 5 * up_ + 11 * cw, 0))
        lift = p.point("chest", rest["arm.L"] + Vector((0.30, 0.30, 0.48 + 0.08 * howl)))
        left(p, knee(p).lerp(lift, min(up_, 1)).lerp(knee(p) + Vector((0.10, 0.16, 0.06)), slam))
        p.turn("fingers.L", y=-22 * up_ + 12 * noisy(t, 6, (9, 14, 17)) * big + 20 * slam)
        p.size("glow", 1 + 0.50 * k * (s < H_) + 0.10 * math.sin(s * 17) * k + 0.5 * max(j, 0))

    def whirl(poses, seconds):
        """Swung round, the lantern stands out from the staff."""
        after(False, light=5)(poses, seconds)

    def stagger(p, t):
        """Broken off: the light gutters, he reels, loses his hat over his eyes, and hangs on to the staff until he finds himself."""
        s = t * 3.0
        hit = ease(s, (0, 0), (0.12, 1, "out"), (0.50, 0))
        reel = ease(s, (0.10, 0), (0.40, 1), (2.10, 1), (2.70, 0))
        sway = math.sin(s * 4.6) * reel * (1 - 0.25 * s / 3)
        shake = math.sin(s * 30) * ease(s, (2.30, 0), (2.36, 1), (2.62, 1), (2.70, 0))
        p.move("hips", -0.16 * hit - 0.05 * reel, 0.10 * sway, -0.06 - 0.12 * reel)
        p.turn("hips", x=-5 * sway, y=-8 * hit + 4 * reel)
        p.turn("chest", x=-9 * sway, y=-18 * hit + 15 * reel + 4 * math.sin(s * 9.2) * reel, z=10 * math.sin(s * 4.6 + 0.9) * reel)
        p.turn("head", y=-14 * hit + 12 * reel, x=14 * math.sin(s * 4.6 - 0.8) * reel, z=12 * math.sin(s * 9.2 + 0.4) * reel + 14 * shake)
        down = ease(s, (0.10, 0), (0.30, 1, "in"), (2.36, 1), (2.52, 0))
        p.turn("hat", y=17 * down, x=6 * down + 5 * shake)
        p.move("hat", 0.06 * down, 0, -0.05 * down)
        p.size("frog", (1, 1, 1 - 0.25 * hit))
        sl = lambda a: 0.07 * max(0.0, math.sin(s * 4.6 + a)) * reel
        rig.feet(p, {"L": (0.06 - 0.10 * hit, 0.34 + 0.05 * sway, sl(0), 0, 20), "R": (-0.14, -0.34 + 0.05 * sway, sl(math.pi), 0, -26)}, (1, 0.4, 0.1))
        g = Vector(H.GRIP)
        hold(p, (g.x + 0.02, g.y + 0.03 * sway, g.z + 0.06 * reel), (-6 * sway, -6 * hit + 5 * reel, 0))
        head = p.world("head")[1] + Vector((0.16, 0.24, 0.02))
        left(p, knee(p).lerp(head, ease(s, (0.25, 0), (0.60, 1), (2.0, 1), (2.5, 0))) + Vector((0.1, 0.34, 0.3)) * hit)
        p.size("glow", ease(s, (0, 1.0), (0.10, 0.25), (0.30, 0.7), (0.42, 0.2), (1.2, 0.3), (2.3, 0.45), (3.0, 1)))

    def topple(p, t):
        """He sits down, pulls the leaf over himself, and the bog has him again; the frog goes."""
        s = t * 2.8
        a = ease(s, (0.10, 0), (0.80, 1, "in"))
        b = ease(s, (1.05, 0), (1.75, 1, "in"))
        j, k = settle(s, 0.80, 1, 3.4, 6), settle(s, 1.75, 1, 3.2, 6)
        p.move("hips", -0.16 * a + 0.24 * b, 0.10 * b, -0.03 - 0.44 * a - 0.10 * b - 0.02 * j)
        p.turn("hips", y=-6 * a + 30 * b, x=-14 * b)
        p.turn("chest", y=3 + 14 * a + 20 * b + 4 * j + 2 * k, x=-22 * b)
        p.turn("head", y=8 * a + 12 * b + 5 * j, x=-12 * b)
        p.turn("hat", y=8 * a + 10 * b, x=-8 * b)
        for q, side in ((1, "L"), (-1, "R")):
            x0 = stand[side][0]
            at = Vector((x0 + 0.30 * a, q * (0.27 + 0.12 * a), rest[f"foot.{side}"].z + 0.03 * a))
            p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", at, (1, 0.5 * q, 0.8))
            p.to(f"foot.{side}", turn(y=-34 * a, z=q * 24))
        g = Vector(H.GRIP)
        if s < 1.0:
            hold(p, (g.x, g.y, g.z - 0.30 * a), (0, 3 * a, 0))
            topple.keep = p.world("staff")[1].copy(), p.world("staff")[0].copy()
        else:
            hand = p.point("chest", rest["arm.R"] + Vector((0.44, -0.16, -0.50)))
            hand.z = max(hand.z, 0.10)
            p.reach("arm.R", "fore.R", "hand.R", topple.keep[0].lerp(hand, ease(s, (1.0, 0), (1.5, 1))), (-0.5, -1, 0))
            fall = ease(s, (1.0, 0), (1.70, 1, "in"))
            jj = settle(s, 1.70, 1, 3.4, 7)
            p.put("staff", topple.keep[0].lerp(Vector((0.74, -1.02, 0.12)), fall) + Vector((0, 0, 0.04 * max(jj, 0))), topple.keep[1].to_quaternion().slerp(turn(x=84, z=-34).to_quaternion(), fall).to_matrix())
        l = knee(p).lerp(p.point("chest", rest["arm.L"] + Vector((0.46, -0.06, -0.52))), b)
        l.z = max(l.z, 0.10)
        left(p, l)
        u = ease(s, (1.30, 0), (1.85, 1, "line"))
        if u > 0:
            f = p.world("hat")[1]
            p.put("frog", f + Vector((0.20 + 1.0 * u, -0.10 + 0.5 * u, 0.04 + 0.60 * math.sin(math.pi * u) - (f.z - 0.02) * u)), turn(y=-30 * math.cos(math.pi * u), z=26))
            p.size("frog", max(0.02, ease(s, (2.3, 1), (2.6, 0.02))))
        p.size("glow", ease(s, (0, 1), (1.65, 0.8), (1.72, 1.4), (1.80, 0.3), (2.3, 0.15)))

    def burst(p, t):
        """Blown apart: leaf, lantern, arms and a great many reeds, each for itself."""
        s = t * 2.0
        k = ease(s, (0, 0), (0.55, 1))
        over = ease(s, (0, 0), (0.55, 1, "line"))
        j = settle(s, 0.55, 1, 4, 8)
        p.move("hips", -0.55 * k, 0.08 * k, 0.28 * math.sin(math.pi * over) - 0.58 * ease(s, (0.10, 0), (0.55, 1, "in")) + 0.02 * max(j, 0))
        p.turn("hips", y=-78 * over - 2 * j, x=10 * over, z=14 * over)
        p.turn("chest", y=-14 * math.sin(math.pi * over))
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{sd}", x=q * 16 * over, y=-46 * math.sin(math.pi * over) - 8 * q * over)
            p.turn(f"shin.{sd}", y=50 * math.sin(math.pi * over) + 14 * over)
        if s <= 0.034:
            burst.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("head", "hat", "arm.L", "arm.R", "staff", "frog")}
        for b, v, spin, fl, end in (("arm.L", (0.2, 2.0, 2.8), (200, 120, 60), 0.10, turn(x=-60, z=40)), ("arm.R", (0.5, -1.7, 2.6), (-200, 140, -50), 0.10, turn(x=60, z=-40)), ("head", (0.9, 0.4, 3.4), (90, -300, 50), 0.18, turn(x=84, z=30)),
                                    ("hat", (-0.5, 0.9, 4.6), (40, 60, 420), 0.05, turn(z=70)), ("staff", (0.9, -1.1, 3.6), (170, 120, 80), 0.10, turn(x=86, z=-60)), ("frog", (1.7, -0.5, 4.4), (0, -260, 60), 0.04, turn(z=40))):
            at, R = burst.at[b]
            fly(p, b, s, 0.034, at, v, spin, fl, 9.0, R, end)
        p.size("frog", 1 if s < 1.5 else max(0.02, 1 - (s - 1.5) * 2))
        p.size("glow", ease(s, (0, 1), (0.05, 1.5), (0.9, 0.9), (1.5, 0.2)))

    def burn(p, t):
        """Burnt, who was wet for a hundred years: he beats at his reeds, turns about himself, and dries out from the top down."""
        s = t * 2.6
        mad = ease(s, (0, 0), (0.18, 1), (1.05, 1), (1.5, 0))
        a = ease(s, (1.0, 0), (1.55, 1, "in"))
        b = ease(s, (1.55, 0), (2.2, 1))
        j = settle(s, 1.55, 1, 3.4, 6)
        sway = math.sin(s * 8) * mad
        p.move("hips", -0.04 * a, 0.06 * sway, -0.03 - 0.40 * a - 0.03 * j)
        p.turn("hips", x=4 * sway, y=2 + 8 * a, z=26 * math.sin(s * 4.4) * mad)
        p.turn("chest", x=7 * sway, y=3 - 15 * mad + 26 * a + 14 * b + 3 * j, z=18 * math.sin(s * 5.2 + 0.5) * mad)
        p.turn("head", y=-20 * mad + 16 * a + 10 * b, z=24 * math.sin(s * 9) * mad)
        p.turn("hat", y=8 * math.sin(s * 13) * mad + 10 * a)
        p.size("cloak", 1 - 0.45 * ease(s, (0.5, 0), (1.9, 1)))
        for r_ in ("reeds1", "reeds2"):
            p.turn(r_, x=16 * math.sin(s * 15) * mad, y=-30 * a)
            p.size(r_, 1 - 0.4 * a)
        for q, side in ((1, "L"), (-1, "R")):
            x0 = stand[side][0]
            p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", (x0 - 0.20 * a, q * 0.29, rest[f"foot.{side}"].z + 0.03 * a + 0.09 * max(0, math.sin(s * 8 + 1.6 * q)) * mad * (1 - a)), (1, 0.3 * q, 0.1))
            p.to(f"foot.{side}", turn(y=52 * a, z=q * 16))
        g = Vector(H.GRIP)
        hold(p, (g.x + 0.05 * math.sin(s * 11) * mad + 0.06 * a, g.y, g.z + 0.16 * mad - 0.30 * a), (9 * math.sin(s * 7) * mad, -8 * mad + 22 * a, 0))
        beat = 0.5 + 0.5 * math.sin(s * 15)
        l = knee(p).lerp(p.point("chest", rest["arm.L"] + Vector((-0.10 + 0.30 * beat, 0.34, 0.10 - 0.2 * beat))), mad).lerp(p.point("chest", rest["arm.L"] + Vector((0.40, -0.10, -0.46))), a)
        l.z = max(l.z, 0.10)
        left(p, l)
        u = ease(s, (0.25, 0), (0.75, 1, "line"))
        if u > 0:
            f = p.world("hat")[1]
            p.put("frog", f + Vector((0.20 + 1.1 * u, -0.16 - 0.7 * u, 0.04 + 0.70 * math.sin(math.pi * u) - (f.z - 0.02) * u)), turn(y=-30 * math.cos(math.pi * u), z=-36))
            p.size("frog", max(0.02, ease(s, (1.2, 1), (1.5, 0.02))))
        p.size("glow", 1 + 0.3 * mad * math.sin(s * 21) - 0.85 * ease(s, (1.3, 0), (1.9, 1)))

    def rise(p, t):
        """A lily pad lies on the ground with a frog on it. It looks about, and then it turns out whose hat that is."""
        s = t * 2.8
        dz = ease(s, (0, -1.86), (0.35, -1.62, "out"), (0.95, -1.62), (1.25, -1.20, "out"), (1.45, -1.25), (2.10, 0, "out"))
        j = settle(s, 2.10, 1, 3, 6)
        bent = ease(s, (0, 1), (1.3, 1), (2.2, 0))
        p.move("hips", 0, 0, -0.03 + dz - 0.03 * max(j, 0))
        p.turn("hips", x=5 * math.sin(s * 5) * bent)
        p.turn("chest", y=3 + 4 * bent + 3 * j, z=8 * math.sin(s * 4) * ease(s, (1.0, 0), (1.3, 1), (2.1, 0)))
        p.turn("head", y=-6 * ease(s, (0.95, 0), (1.25, 1), (2.3, 0)) + 4 * j)
        p.turn("frog", z=70 * ease(s, (0.45, 0), (0.55, 1), (0.72, 1), (0.84, 0)))
        hop(p, s / 2.8, 0.34, 0.20)
        for side, (x, y, _, _, yaw) in stand.items():
            hip = p.world(f"thigh.{side}")[1]
            k = ease(s, (1.50, 0), (2.10, 1))
            hung = Vector((hip.x - 0.02, hip.y, hip.z - 0.58))
            at = hung.lerp(Vector((x, y, rest[f"foot.{side}"].z)), k)
            rig.feet(p, {side: (at.x, at.y, at.z - rest[f"foot.{side}"].z, 30 * (1 - k), yaw * k)})
        g = Vector(H.GRIP)
        st = ease(s, (0.90, -2.9), (1.35, -0.55, "out"), (1.50, -0.60), (2.05, 0))
        arm = p.point("chest", rest["arm.R"] + Vector((0.30, -0.10, 0.30)))
        want = Vector((g.x, g.y, g.z + st))
        hold(p, want if s > 1.30 else Vector((g.x, g.y, min(arm.z, g.z + st))), (0, 0, 0))
        left(p, knee(p))
        p.size("glow", ease(s, (0, 0.5), (1.2, 0.8), (1.5, 1.4), (2.4, 1)))

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.6}
    m.clip("idle", 7.0, idle, True, after(True, (-0.4, 0.3, 0)))
    m.clip("walk", 0.78, walk, True, after(True, (-2.5, 0, 0)))
    m.clip("attack", 1.5, attack, False, after(False), hit=0.20)
    m.clip("call_pack", 4.7, call, False, whirl, hit=4.0)
    m.clip("stagger", 3.0, stagger, False, after(False))
    m.clip("rise", 2.8, rise, False, after(False))
    m.clip("death", 2.8, topple, False, after(False, floor=0.05))
    m.clip("death2", 2.0, burst, False, after(False, floor=0.05))
    m.clip("death3", 2.6, burn, False, after(False, floor=0.05))
