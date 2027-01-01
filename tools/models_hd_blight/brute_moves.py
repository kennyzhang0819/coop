"""How the Brute moves: the stone is heavier than he is. He drags it, swings it with his whole back, and leans on it."""
from blight_moves import *


def clips(m):
    import brute as B
    rig = Rig(m)
    rest = rig.rest
    beam = Vector(B.BEAM)
    up0 = Vector((0, 0, 1))
    grip = Vector(B.GRIP)

    def stone(p, at, d, up=(0, 0, 1), pole=(-0.7, -0.8, 0.0)):
        """Puts the right fist's middle at `at` with the beam along d."""
        R = frame(Vector(d), Vector(up)) @ frame(beam, up0).transposed()
        rig.arm(p, "R", Vector(at) - R @ (grip - rest["hand.R"]), pole, R)

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, seconds):
            for b, dx in (("flap", 0.1), ("tail", -0.1)):
                hang(poses, seconds, [(b, rest[b] + Vector((dx, 0, -0.45)))], loop, stiff=60, damp=6, weight=8, wind=wind, limit=60, floor=0.04)
            hang(poses, seconds, [("chain", rest["chain"] + Vector((0, 0, -0.3)))], loop, stiff=4, damp=3, weight=16, limit=170, floor=0.03)
        return after

    def swell(p, b):
        for k, g in enumerate(("growth1", "growth2", "growth3")):
            p.size(g, 1 + 0.025 * b * (1, -1, 0.6)[k])

    stand = {"L": (0.12, 0.42, 0, 0, 12), "R": (-0.16, -0.4, 0, 0, -20)}

    def idle(p, t):
        b = wave(t, 2)
        s = wave(t, 1, 0.15)
        look = ease(t, (0, 0), (0.1, 0), (0.2, 26), (0.42, 30), (0.5, -18), (0.7, -22), (0.8, 0), (1, 0))
        snarl = ease(t, (0.42, 0), (0.5, 1), (0.66, 0.8), (0.76, 0), (1, 0))
        p.move("hips", 0.0, 0.02 * s - 0.01, -0.07 - 0.008 * b)
        p.turn("hips", x=1.5 * s, y=3, z=-6)
        p.turn("chest", x=-2 * s, y=5 - 2.6 * b + 2 * snarl, z=2 + look * 0.12)
        p.turn("head", x=4 * s, y=-2 + 2 * b - 5 * snarl, z=look * 0.8)
        p.turn("jaw", y=5 + 4 * b + 16 * snarl + 2 * snarl * wave(t, 14))
        rig.feet(p, stand)
        stone(p, (0.42, -0.97, 0.46 + 0.006 * b), (0.92, -0.12, -0.36))
        at = p.point("chest", rest["hand.L"] + Vector((0.0, 0.02, -0.04 + 0.014 * b)))
        rig.arm(p, "L", at, (-0.8, 0.8, 0.1))
        p.turn("hand.L", y=8 * wave(t, 3, 0.2) + 6 * snarl)
        swell(p, b)

    stride, ground, front = 1.5, 0.6, 0.42

    def walk(p, t):
        # the left leg is the good one: he falls onto it and hauls the other after
        fall = math.cos(2 * math.pi * (t - 0.16))
        bob = math.cos(4 * math.pi * (t - 0.14))
        p.move("hips", 0.02 * bob, 0.05 * math.cos(2 * math.pi * (t - 0.28)), -0.115 - 0.035 * bob - 0.022 * fall)
        p.turn("hips", x=-6 * math.cos(2 * math.pi * (t - 0.3)), y=8, z=-11 * math.cos(2 * math.pi * t))
        p.turn("chest", x=7 * math.cos(2 * math.pi * (t - 0.34)), y=11 + 5 * math.cos(2 * math.pi * (t - 0.2)) + 2 * bob, z=15 * math.cos(2 * math.pi * (t - 0.06)) - 8)
        p.turn("head", x=-5 * math.cos(2 * math.pi * (t - 0.3)), y=-10 - 4 * math.cos(2 * math.pi * (t - 0.3)), z=-9 * math.cos(2 * math.pi * (t - 0.06)) + 6)
        p.turn("jaw", y=8 + 6 * math.cos(2 * math.pi * (t - 0.26)))
        x, z, a = stride_foot(t, stride, ground, front, 0.2)
        x2, z2, a2 = stride_foot(t + 0.47, stride, ground, front - 0.06, 0.11, -4, 46, 0.6)
        rig.feet(p, {"L": (x, 0.34, z, a, 6), "R": (x2, -0.36, z2, a2, -16)})
        pull = math.cos(2 * math.pi * (t - 0.22))
        hop = 0.02 * max(0, math.sin(2 * math.pi * (t * 3 + 0.2))) * max(0, pull)
        gz = 0.60 - 0.02 * pull
        reach = 1.02
        dz = -(gz - 0.12 - hop) / reach
        stone(p, (-0.36 + 0.1 * pull, -0.93 - 0.02 * pull, gz), (-math.sqrt(1 - dz * dz) * 0.985, -0.17 - 0.03 * pull, dz), pole=(-0.35, -1, 0.25))
        sw = math.cos(2 * math.pi * (t - 0.55))
        at = p.point("chest", rest["arm.L"] + Vector((0.18 + 0.26 * sw, 0.2, -0.62 + 0.10 * abs(sw))))
        rig.arm(p, "L", at, (-0.9, 0.7, 0.0))
        p.turn("hand.L", y=-14 * sw)
        swell(p, bob)

    def attack(p, t):
        s = t * 0.95
        H = 0.43
        yaw = ease(s, (0, -30), (0.24, -132, "out"), (0.31, -138), (H, 4, "in"), (0.56, 98, "out"), (0.66, 104), (0.95, -30))
        lift = ease(s, (0, -0.35), (0.24, 0.42, "out"), (0.31, 0.38), (H, -0.16), (0.58, -0.02), (0.95, -0.35))
        wind = ease(s, (0, 0), (0.24, 1, "out"), (0.31, 1.06), (H, 0, "in"), (1, 0))
        thru = ease(s, (0.30, 0), (H, 0.6, "in"), (0.56, 1, "out"), (0.68, 1), (0.95, 0))
        jar = settle(s, H, 1, 7, 12)
        p.move("hips", -0.09 * wind + 0.2 * thru, -0.05 * wind + 0.03 * thru, -0.10 - 0.03 * wind - 0.07 * thru + 0.012 * jar)
        p.turn("hips", x=4 * wind, y=2 - 4 * wind + 9 * thru, z=-24 * wind + 26 * thru)
        p.turn("chest", x=9 * wind - 7 * thru, y=2 - 9 * wind + 14 * thru + 3 * jar, z=-34 * wind + 42 * thru)
        p.to("head", turn(x=3 * jar, y=6 - 8 * wind + 10 * thru, z=-12 * wind + 14 * thru))
        p.turn("jaw", y=6 + 22 * wind + 18 * thru * (s < 0.7))
        step = ease(s, (0.2, 0), (0.38, 1), (0.7, 1), (0.95, 0))
        hop = max(0, math.sin(math.pi * min(max((s - 0.2) / 0.18, 0), 1))) * 0.12 + max(0, math.sin(math.pi * min(max((s - 0.72) / 0.2, 0), 1))) * 0.07
        rig.feet(p, {"L": (0.12 + 0.26 * step, 0.42, hop, -10 * hop / 0.12, 12), "R": (-0.2, -0.42, 0, 14 * step, -34)})
        a = math.radians(yaw)
        c = math.sqrt(1 - lift * lift)
        d = Vector((math.cos(a) * c, math.sin(a) * c, lift))
        sh = p.world("arm.R")[1]
        far = ease(s, (0, 0.62), (0.24, 0.62), (H, 0.78), (0.6, 0.62), (0.95, 0.62))
        b = math.radians(yaw * 0.62 + 8)
        drop = ease(s, (0, -0.85), (0.24, -0.1), (0.31, -0.12), (H, -0.62), (0.6, -0.6), (0.95, -0.85))
        at = sh + Vector((math.cos(b) * far, math.sin(b) * far, drop))
        rest_at = Vector((0.42, -0.97, 0.46))
        home = ease(s, (0, 1), (0.14, 0), (0.7, 0), (0.95, 1))
        at = at.lerp(rest_at, home)
        d = d.lerp(Vector((0.92, -0.12, -0.36)), home).normalized()
        stone(p, at, d, pole=(-0.6, -0.8, 0.3 + 0.3 * wind))
        out = ease(s, (0, 0), (0.24, 1), (H, -0.4), (0.6, -0.9), (0.95, 0))
        at = p.point("chest", rest["hand.L"] + Vector((0.14 * out, 0.08 + 0.05 * abs(out), 0.16 * max(out, 0) + 0.12 * max(-out, 0))))
        rig.arm(p, "L", at, (-0.8, 0.8, 0.1))
        swell(p, 2 * jar)

    def flat(d):
        return frame(Vector(d), up0) @ frame(beam, up0).transposed()

    def lying(way, to):
        """Turns what stood along `way` down to the ground."""
        return Vector(way).normalized().rotation_difference(Vector(to).normalized()).to_matrix()
    ends = {"head": turn(x=100, z=40), "fore.R": lying((0.37, 0.03, -0.36), (0.8, -0.6, 0)), "maul": flat((0.5, -0.85, 0)), "growth1": lying((-0.4, 0.4, 1), (-0.6, 0.8, 0.1)),
            "growth2": lying((-1, 0.6, 0.85), (-1, -0.3, 0.1)), "growth3": lying((-1, -0.4, 0.75), (-0.2, -1, 0.1))}

    def let_go(p, s, start, vel, spin, floor=0.1, g=9.0):
        """The maul leaves the fist where the fist then is."""
        if s <= start:
            let_go.at, let_go.R = p.world("maul")[1].copy(), p.world("maul")[0].copy()
            return
        fly(p, "maul", s, start, let_go.at, vel, spin, floor, g, let_go.R, flat((0.95, -0.3, 0)))

    def topple(p, t):
        """The strings are cut: knees, then the whole weight forward onto his face."""
        s = t * 1.7
        a = ease(s, (0, 0), (0.42, 1, "in"))
        b = ease(s, (0.62, 0), (1.12, 1, "in"))
        j1, j2 = settle(s, 0.42, 1, 3.5, 7), settle(s, 1.12, 1, 3.5, 7)
        hit = ease(s, (0, 0), (0.1, 1, "out"), (0.4, 0))
        p.move("hips", -0.05 * hit + 0.03 * a + 0.42 * b, 0.05 * b, -0.07 - 0.27 * a - 0.10 * b - 0.02 * j1 + 0.03 * max(j2, 0))
        p.turn("hips", x=5 * a - 8 * b, y=3 + 2 * a + 72 * b - 2 * j2, z=-6 + 12 * b)
        p.turn("chest", x=-7 * a, y=5 - 14 * hit + 22 * a - 12 * b + 6 * j1 - 3 * j2, z=6 * a + 10 * b)
        p.turn("head", x=10 * a, y=-10 * hit + 24 * a - 48 * b + 9 * j1 + 5 * j2, z=20 * a + 26 * b)
        p.turn("jaw", y=6 + 18 * a + 8 * b)
        kx = 0.02
        for q, side in ((1, "L"), (-1, "R")):
            if b <= 0:
                foot = Vector((-0.02 - 0.42 * a, q * 0.42, rest[f"foot.{side}"].z + 0.02 * a))
                p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", foot, (1, 0.35 * q, 0.1))
                p.to(f"foot.{side}", turn(y=62 * a, z=q * 14))
                topple.keep = getattr(topple, "keep", {})
                topple.keep[side] = (p.world(f"thigh.{side}")[0], p.world(f"shin.{side}")[0], p.world(f"foot.{side}")[0])
            else:
                T, S, F = (r.to_quaternion() for r in topple.keep[side])
                p.to(f"thigh.{side}", T.slerp(turn(y=78 + 4 * q, z=9 * q).to_quaternion(), b).to_matrix())
                p.to(f"shin.{side}", S.slerp(turn(y=96, z=14 * q).to_quaternion(), b).to_matrix())
                p.to(f"foot.{side}", F.slerp(turn(y=118, z=22 * q).to_quaternion(), b).to_matrix())
        if s < 0.5:
            stone(p, (0.42, -0.97, 0.46 - 0.1 * a), (0.94, -0.12, -0.33 + 0.12 * a))
            topple.r = [p.r[k].copy() for k in ("arm.R", "fore.R", "hand.R")]
        else:
            k = ease(s, (0.5, 0), (1.1, 1))
            for bone, r, to in zip(("arm.R", "fore.R", "hand.R"), topple.r, (turn(x=-24, y=-82, z=-14), turn(y=-26), turn(y=20))):
                p.r[bone] = r.to_quaternion().slerp(to.to_quaternion(), k).to_matrix()
        let_go(p, s, 0.46, (0.05, -0.15, 0.0), (0, 14, -20), 0.09)
        p.turn("arm.L", x=16 * a, y=16 * hit - 4 * a - 66 * b, z=10 * b)
        p.turn("fore.L", y=-16 * a - 12 * b)

    def burst(p, t):
        """Blown apart: he comes undone at the seams. Head, forearm, stone and splinters go their own ways."""
        s = t * 1.6
        k = ease(s, (0, 0), (0.62, 1))
        up = 0.32 * math.sin(math.pi * min(s / 0.62, 1)) if s < 0.62 else 0
        over = ease(s, (0.0, 0), (0.62, 1, "line"))
        j = settle(s, 0.62, 1, 4, 8)
        p.move("hips", -0.85 * k - 0.05 * ease(s, (0.62, 0), (0.95, 1, "out")), 0.12 * k, -0.07 + up - 0.36 * ease(s, (0.12, 0), (0.62, 1, "in")) + 0.03 * max(j, 0))
        p.turn("hips", x=14 * over, y=-78 * over - 3 * j, z=24 * over)
        p.turn("chest", x=6 * over, y=-22 * math.sin(math.pi * over) - 4 * j, z=12 * over)
        fling = ease(s, (0, 0), (0.18, 1, "out"))
        p.turn("arm.L", x=62 * fling - 6 * over, y=-70 * fling + 30 * over)
        p.turn("fore.L", y=-38 * fling + 22 * over)
        p.turn("arm.R", x=-64 * fling + 4 * over, y=-48 * fling + 20 * over)
        flail = ease(s, (0.05, 0), (0.3, 1), (0.66, 0, "in"))
        p.turn("thigh.L", x=16 * over, y=-46 * flail - 10 * over)
        p.turn("shin.L", y=50 * flail + 24 * over)
        p.turn("thigh.R", x=-20 * over, y=-20 * flail + 4 * over)
        p.turn("shin.R", y=36 * flail + 8 * over)
        p.turn("jaw", y=30 * fling)
        if s <= 0.034:
            burst.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("head", "fore.R", "maul", "growth1", "growth2", "growth3")}
        for b, v, spin, fl in (("head", (-0.55, 0.75, 3.7), (150, -330, 90), 0.17), ("fore.R", (0.35, -1.0, 2.9), (-210, 260, 60), 0.16), ("maul", (1.0, -0.7, 2.3), (20, 160, -210), 0.1),
                               ("growth1", (-1.0, 0.9, 3.4), (300, 240, 0), 0.13), ("growth2", (-1.3, 1.0, 2.2), (-200, 320, 80), 0.14), ("growth3", (-1.1, -0.9, 2.6), (260, -300, 0), 0.13)):
            at, R = burst.at[b]
            fly(p, b, s, 0.034, at, v, spin, fl, 9.0, R, ends[b])

    def burn(p, t):
        """Burnt: beats at himself, shrinks together and goes down where he stands."""
        s = t * 2.0
        mad = ease(s, (0, 0), (0.12, 1), (0.75, 1), (1.05, 0))
        a = ease(s, (0.55, 0), (1.15, 1))
        b = ease(s, (1.2, 0), (1.65, 1, "in"))
        j = settle(s, 1.65, 1, 4, 9)
        sh = math.sin(s * 23) * mad
        p.move("hips", 0.06 * math.sin(s * 9) * mad - 0.06 * a, 0.05 * math.sin(s * 7) * mad + 0.36 * b, -0.08 - 0.28 * a - 0.07 * b + 0.02 * max(j, 0))
        p.turn("hips", x=5 * sh * 0.5 - 70 * b, y=4 + 6 * a, z=14 * math.sin(s * 8) * mad)
        p.turn("chest", x=4 * sh, y=-16 * mad + 42 * a, z=26 * math.sin(s * 10 + 0.6) * mad)
        p.turn("head", x=10 * sh, y=-22 * mad + 26 * a, z=22 * math.sin(s * 13) * mad)
        p.turn("jaw", y=30 * mad + 14 * a)
        for q, side in ((1, "L"), (-1, "R")):
            if b <= 0:
                x = 0.1 * q + 0.10 * math.sin(s * 9 + q) * mad * (1 - a) - 0.25 * a
                z = 0.10 * max(0, math.sin(s * 14 + 1.6 * q)) * mad * (1 - a)
                p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", (x, q * 0.42, rest[f"foot.{side}"].z + z), (1, 0.3 * q, 0.1))
                p.to(f"foot.{side}", turn(y=44 * a, z=q * 12))
                burn.keep = getattr(burn, "keep", {})
                burn.keep[side] = [p.r[f"{n}.{side}"].copy() for n in ("thigh", "shin", "foot")]
            else:
                for n, r, y in zip(("thigh", "shin", "foot"), burn.keep[side], (-12, 16, 10)):
                    p.r[f"{n}.{side}"] = turn(y=y * b) @ r
        for q, side in ((1, "L"), (-1, "R")):
            w = math.sin(s * 15 + 2 * q) * mad
            at = p.point("chest", Vector((0.5 - 0.02 * a, q * (0.42 - 0.12 * a) + 0.1 * w, 1.35 + 0.16 * w * mad - 0.12 * a)))
            free = ease(s, (0.0, 0), (0.18, 1))
            if side == "L":
                rig.arm(p, side, rest["hand.L"].lerp(at, free), (-0.5, 1, -0.2))
            elif s > 0.034:
                rig.arm(p, side, burn.hand.lerp(at, free), (-0.5, -1, -0.2))
                k = 1 - free
                p.r["hand.R"] = p.r["hand.R"].to_quaternion().slerp(burn.R.to_quaternion(), k).to_matrix()
            else:
                stone(p, (0.42, -0.97, 0.46), (0.92, -0.12, -0.36))
                burn.hand, burn.R = p.world("hand.R")[1].copy(), p.r["hand.R"].copy()
        let_go(p, s, 0.034, (0.1, -0.5, 0.2), (0, 10, -30), 0.09)

    def rise(p, t):
        """A headstone comes up out of the ground and stands there as on any grave; then it falls over, and he who holds it from
        below hauls himself out by it."""
        s = t * 2.3
        dz = ease(s, (0, -2.75), (0.60, -2.35), (1.02, -1.62), (1.18, -1.58), (1.62, -0.34), (1.84, 0.05), (1.98, 0))
        climb = ease(s, (0.5, 0), (0.85, 1), (1.45, 1), (1.95, 0))
        slam = settle(s, 0.96, 1, 5, 8)
        jar = settle(s, 1.90, 1, 4.5, 7)
        heave = math.sin((s - 1.0) * 8) * climb
        p.move("hips", -0.28 * climb, 0.05 * heave, -0.07 + dz - 0.03 * jar)
        p.turn("hips", x=4 * heave, y=3 + 24 * climb, z=-6)
        p.turn("chest", x=-7 * heave, y=5 + 9 * climb + 3 * jar, z=2 + 10 * heave)
        p.turn("head", y=-2 - 34 * climb + 5 * jar, z=-8 * heave)
        p.turn("jaw", y=5 + 26 * climb + 4 * jar)
        zl = ease(s, (0, dz), (1.20, dz), (1.52, 0.24), (1.66, 0, "in"))
        zr = ease(s, (0, dz), (1.50, dz), (1.78, 0.16), (1.92, 0, "in"))
        rig.feet(p, {"L": (0.12, 0.42, zl, 20 * (zl > 0), 12), "R": (-0.16, -0.40, zr, 20 * (zr > 0), -20)}, (1, 0.3, 0.1))
        up = ease(s, (0, 0), (0.34, 1, "out"))
        fall = min(max((s - 0.66) / 0.30, 0), 1) ** 2
        end = ease(s, (1.62, 0), (1.95, 1))
        a = math.radians(90 - 97 * fall + 5 * max(slam, 0))
        d = Vector((math.cos(a) * 0.92, math.cos(a) * -0.39, math.sin(a)))
        at = Vector((0.55, -0.72, -1.75)).lerp(Vector((0.55, -0.72, -0.22)), up).lerp(Vector((0.50, -0.74, 0.24)), fall)
        stone(p, at.lerp(Vector((0.42, -0.97, 0.46)), end), d.lerp(Vector((0.92, -0.12, -0.36)), end).normalized(), pole=(-0.7, -0.8, 0.4 * (1 - end)))
        k, off = ease(s, (0.86, 0), (1.10, 1)), ease(s, (1.55, 0), (1.92, 1))
        under = p.point("chest", rest["hand.L"] + Vector((0.3, 0.1, 0.5)))
        edge = Vector((0.62, 0.66, 0.16 + 0.34 * math.sin(math.pi * min(max((s - 0.86) / 0.3, 0), 1))))
        rig.arm(p, "L", under.lerp(edge, k).lerp(p.point("chest", rest["hand.L"] + Vector((0, 0.02, -0.04))), off), (-0.6, 0.9, 0.5 * (1 - off) + 0.1))
        p.turn("hand.L", y=-18 * k * (1 - off))
        swell(p, 2 * jar)

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.8}
    m.clip("idle", 4.0, idle, True, trail(True, (-0.4, 0.3, 0)))
    m.clip("walk", 0.8, walk, True, trail(True, (-4, 0, 0)))
    m.clip("attack", 0.95, attack, False, trail(False), hit=0.43)
    m.clip("rise", 2.3, rise, False, trail(False))
    m.clip("death", 1.7, topple, False, trail(False))
    m.clip("death2", 1.6, burst, False, trail(False))
    m.clip("death3", 2.0, burn, False, trail(False))
