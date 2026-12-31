"""How the Dread Hulk moves: nothing in a hurry. Every step is a fall that he catches, and what he carries comes after."""
from blight_moves import *


def clips(m):
    import hulk as H
    rig = Rig(m)
    rest = rig.rest
    grip, bell0 = Vector(H.GRIP), Vector(H.BELL)
    way0 = Vector((1.0, 0.1, -0.30)).normalized()
    up0 = Vector((0, 0, 1))
    first = Vector((0.20, 0.02, -0.07))                  # where the chain leaves the fist
    crown = 0.93

    def fist(p, at, d, pole=(-0.7, -0.8, 0.0), up=(0, 0, 1)):
        R = frame(Vector(d), Vector(up)) @ frame(way0, up0).transposed()
        rig.arm(p, "R", Vector(at) - R @ (grip - rest["hand.R"]), pole, R)

    def mouth(p):
        R, P = p.world("hand.R")
        return P + R @ (grip + first - rest["hand.R"])

    def hang_bell(p, at, lean, sag=0.0):
        """Stands the bell with its crown at `at`, its axis (mouth to crown) along lean, and strings the chain up to the fist."""
        lean = Vector(lean).normalized()
        p.put("bell", at, up0.rotation_difference(lean).to_matrix())
        a, b = mouth(p), Vector(at)
        rest_d = Vector(H.chain_at(0)[1])
        pts = [a.lerp(b, t) + Vector((0, 0, -4 * sag * t * (1 - t))) for t in [i / 10 for i in range(11)]]
        for i in range(5):
            d = pts[2 * i + 2] - pts[2 * i]
            R = rest_d.normalized().rotation_difference(d.normalized()).to_matrix() if d.length > 1e-4 else Matrix.Identity(3)
            p.put(f"link{i + 1}", (pts[2 * i] + pts[2 * i + 2]) / 2, R)

    def drag(p, at, sag=0.12):
        """The bell on its side on the ground, pulled by its chain."""
        a = mouth(p)
        d = a - Vector(at)
        flat = Vector((d.x, d.y, 0)).normalized()
        hang_bell(p, at, flat + Vector((0, 0, 0.06)), sag)

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, seconds):
            for b, dx in (("flap", 0.14), ("tail", -0.12)):
                hang(poses, seconds, [(b, rest[b] + Vector((dx, 0, -0.75)))], loop, stiff=30, damp=5, weight=8, wind=wind, limit=60, floor=0.05)
            hang(poses, seconds, [("stalk1", rest["stalk2"]), ("stalk2", rest["bud"])], loop, stiff=160, damp=9, weight=0, limit=8)
            hang(poses, seconds, [("bud", rest["bud"] + Vector((0.12, 0, -0.42)))], loop, stiff=5, damp=1.8, weight=12, wind=wind, limit=75, floor=0.25)
        return after

    def swell(p, b):
        for k in range(4):
            p.size(f"growth{k + 1}", 1 + 0.018 * b * (1, -1, 0.7, -0.6)[k])

    stand = {"L": (-0.10, 0.68, 0, 0, 12), "R": (-0.48, -0.64, 0, 0, -18)}

    def idle(p, t):
        """Leans on the bell and heaves; once a turn he lifts his head and roars without a sound."""
        b, s = wave(t, 2), wave(t, 1, 0.1)
        roar = ease(t, (0.48, 0), (0.58, 1), (0.74, 1), (0.86, 0))
        look = ease(t, (0, 0), (0.08, 0), (0.18, 18), (0.36, 20), (0.46, -10), (0.86, -8), (1, 0))
        p.move("hips", 0, 0.03 * s, -0.09 - 0.014 * b)
        p.turn("hips", x=1.2 * s, y=3)
        p.turn("chest", x=-1.6 * s, y=5 - 2.6 * b - 9 * roar, z=look * 0.12)
        p.turn("head", x=3 * s, y=2 + 2 * b - 14 * roar, z=look * 0.8 + 6 * roar * wave(t, 3))
        p.turn("jaw", y=5 + 4 * b + 30 * roar + 2 * roar * wave(t, 17))
        rig.feet(p, stand)
        fist(p, (0.60, -1.36, 0.86 + 0.01 * b), (0.95, 0.12, -0.3))
        hang_bell(p, bell0 + Vector((0, 0, crown)), (0, 0, 1), 0.10)
        at = p.point("chest", rest["hand.L"] + Vector((0.10 * roar, 0.10 * roar, -0.06 + 0.02 * b + 0.30 * roar)))
        rig.arm(p, "L", at, (-0.8, 0.8, 0.1))
        p.turn("hand.L", y=6 * b - 26 * roar)
        swell(p, b)

    stride, ground, front = 2.3, 0.64, 0.62

    def walk(p, t):
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        thud = settle(((t - 0.0) % 1.0) * 1.3, 0.0, 1, 3.6, 7) + settle(((t - 0.5) % 1.0) * 1.3, 0.0, 1, 3.6, 7)       # each foot shakes him
        p.move("hips", 0.05 * c(0.12, 2), 0.13 * c(0.30), -0.17 - 0.055 * c(0.10, 2) + 0.02 * thud)
        p.turn("hips", x=-7 * c(0.32), y=6, z=-10 * c(0.0))
        p.turn("chest", x=8 * c(0.36), y=8 + 4 * c(0.14, 2) + 1.2 * thud, z=13 * c(0.06) - 5)
        p.turn("head", x=-5 * c(0.32), y=-8 - 4 * c(0.20, 2) + 2.4 * thud, z=-9 * c(0.08) + 4)
        p.turn("jaw", y=7 + 4 * c(0.2, 2) + 3 * thud)
        x, z, a = stride_foot(t, stride, ground, front - 0.1, 0.34, -12, 30)
        x2, z2, a2 = stride_foot(t + 0.5, stride, ground, front - 0.1, 0.32, -12, 32)
        rig.feet(p, {"L": (x - 0.3, 0.52, z, a, 8), "R": (x2 - 0.3, -0.54, z2, a2, -10)}, (1, 0.35, 0.1))
        pull = c(0.30)
        fist(p, (-0.28 + 0.16 * pull, -1.42, 0.92 + 0.03 * pull), (-0.93, -0.12, -0.36), pole=(-0.35, -1, 0.2))
        # the bell slides after him: held, then jerked
        k = 0.10 * math.sin(2 * math.pi * (t - 0.18)) + 0.045 * math.sin(4 * math.pi * (t - 0.12))
        drag(p, (-1.02 + k, -1.42 + 0.05 * c(0.5), 0.40 + 0.02 * max(0, math.sin(6 * math.pi * t))), 0.05 + 0.05 * c(0.7))
        sw = c(0.55)
        at = p.point("chest", rest["arm.L"] + Vector((0.30 + 0.42 * sw, 0.34, -1.05 + 0.18 * abs(sw))))
        rig.arm(p, "L", at, (-0.9, 0.7, 0.0))
        p.turn("hand.L", y=-16 * sw)
        swell(p, c(0.1, 2))

    def attack(p, t):
        """The bell goes over his head, hangs there, and comes down."""
        s = t * 1.4
        T = 0.62                                         # the blow
        lift = ease(s, (0, 0), (0.34, 1, "out"), (0.47, 1.04), (T, 0, "in"))
        hit = ease(s, (0.47, 0), (T, 1, "in"), (0.86, 1), (1.36, 0))
        jar = settle(s, T, 1, 5, 7)
        p.move("hips", -0.16 * lift + 0.26 * hit, 0.05 * lift, -0.10 + 0.05 * lift - 0.24 * hit + 0.03 * jar)
        p.turn("hips", y=3 - 9 * lift + 14 * hit, z=-9 * lift + 8 * hit)
        p.turn("chest", x=5 * lift, y=5 - 17 * lift + 24 * hit + 3 * jar, z=-16 * lift + 13 * hit)
        p.turn("head", y=2 + 16 * lift - 24 * hit + 6 * jar, z=8 * lift - 8 * hit)
        p.turn("jaw", y=6 + 30 * lift + 20 * hit * (s < 1.0))
        stp = ease(s, (0.30, 0), (0.55, 1), (1.0, 1), (1.34, 0))
        hop = 0.20 * max(0, math.sin(math.pi * min(max((s - 0.30) / 0.25, 0), 1))) + 0.12 * max(0, math.sin(math.pi * min(max((s - 1.02) / 0.3, 0), 1)))
        rig.feet(p, {"L": (-0.10 + 0.40 * stp, 0.68, hop, -8 * hop / 0.2, 10), "R": (-0.48, -0.64, 0, 16 * stp, -22)}, (1, 0.35, 0.1))
        ground_at = Vector((1.78, -0.28, 0))              # where it lands
        a = Vector((0.60, -1.36, 0.86))
        top = Vector((0.02, -0.72, 3.18))
        low = Vector((1.18, -0.52, 1.12))
        at = a.lerp(top, min(lift, 1.04)) if s < 0.47 else top.lerp(low, hit) if s < T else low.lerp(a, 1 - hit)
        if s < 0.47:                                     # out and round, not through his shoulder
            at += Vector((0.30, -0.42, 0)) * math.sin(math.pi * min(lift, 1))
        elif s < T:
            at += Vector((0.55, 0, 0.35)) * math.sin(math.pi * hit)
        d0, d1, d2 = Vector((0.95, 0.12, -0.3)), Vector((-0.45, 0.25, 0.86)), Vector((0.9, 0.18, -0.42))
        d = d0.lerp(d1, min(lift, 1)) if s < 0.47 else d1.lerp(d2, hit) if s < T else d2.lerp(d0, 1 - hit)
        upv = Vector((0, 0, 1)).lerp(Vector((-0.86, 0.1, -0.4)), min(max(lift, 0), 1)) if s < 0.47 else Vector((-0.86, 0.1, -0.4)).lerp(Vector((0, 0, 1)), hit) if s < T else up0
        fist(p, at, d, (-0.5, -0.9, 0.25 + 0.5 * lift), upv)
        hand = mouth(p)
        c0 = bell0 + Vector((0, 0, crown))
        c2 = ground_at + Vector((0, 0, crown))
        if s < 0.47:                                     # it swings up behind the hand, then over him
            u = ease(s, (0.05, 0), (0.40, 1))
            behind = hand + Vector((-0.55 * ease(s, (0.2, 0), (0.47, 1)), 0.10, 0.62 - 1.1 * (1 - u)))
            b = c0.lerp(behind, u)
            lean = (hand - b) if (hand - b).length > 0.1 else up0
            hang_bell(p, b, up0.lerp(lean.normalized(), u), 0.04)
            attack.at, attack.lean = b.copy(), up0.lerp(lean.normalized(), u)
        elif s < T:
            u = ease(s, (0.47, 0), (T, 1, "in"))
            b = attack.at.lerp(c2, u) + Vector((0.7, 0, 0.75)) * math.sin(math.pi * u)
            hang_bell(p, b, attack.lean.lerp(up0, min(1, u * 1.15)) + Vector((0, 0, 0.01)), 0.0)
        else:                                            # stands where it fell, rings, and is hauled back
            u = ease(s, (0.90, 0), (1.34, 1))
            b = c2.lerp(c0, u) + Vector((0, 0, 0.10 * math.sin(math.pi * u)))
            hang_bell(p, b, up0 + Vector((0.09 * settle(s, T, 1, 9, 5) - 0.16 * math.sin(math.pi * u), 0.05 * settle(s, T, 1, 11, 6), 0)), 0.12)
        out = lift * 0.8 - 0.7 * hit
        at = p.point("chest", rest["hand.L"] + Vector((0.20 * out, 0.12 * abs(out), 0.55 * max(out, 0) + 0.10 * max(-out, 0))))
        rig.arm(p, "L", at, (-0.8, 0.8, 0.1))
        swell(p, 3 * jar)

    def leave_bell(p, s, when, sag=0.10):
        """While he falls the bell stays; the chain goes slack and lies down."""
        if s < when:
            hang_bell(p, bell0 + Vector((0, 0, crown)), (0, 0, 1), sag)
            leave_bell.at = {i: (p.world(f"link{i}")[1].copy(), p.world(f"link{i}")[0].copy()) for i in range(1, 6)}
            return
        k = ease(s, (when, 0), (when + 0.35, 1, "in"))
        tip = ease(s, (when + 0.1, 0), (when + 0.75, 1, "in"))
        tip += 0.10 * settle(s, when + 0.75, 1, 3, 6)
        a = math.radians(84 * tip)
        foot = bell0 + Vector((0.44 * math.sin(min(a, 1.5)) * 0.2, 0, 0))
        lean = Vector((math.sin(a) * 0.8, math.sin(a) * -0.6, math.cos(a)))
        p.put("bell", foot + lean * crown + Vector((0, 0, 0.44 * math.sin(a))), up0.rotation_difference(lean).to_matrix())
        for i in range(1, 6):
            at, R = leave_bell.at[i]
            lie = Vector((0.78 + 0.13 * i, -1.36 + 0.10 * math.sin(i * 2.4), 0.05))
            p.put(f"link{i}", at.lerp(lie, k), R)

    def topple(p, t):
        """It takes him a while to notice. One knee, then the other, a last look up, and the hill comes down."""
        s = t * 2.6
        a = ease(s, (0.10, 0), (0.52, 1, "in"))
        a2 = ease(s, (0.42, 0), (0.88, 1, "in"))
        b = ease(s, (1.25, 0), (1.92, 1, "in"))
        j = settle(s, 0.52, 0.7, 3, 6) + settle(s, 0.88, 1, 3, 6)
        jb = settle(s, 1.92, 1, 2.6, 5)
        up = ease(s, (0.92, 0), (1.2, 1), (1.4, 0))
        hit = ease(s, (0, 0), (0.12, 1, "out"), (0.4, 0))
        p.move("hips", -0.06 * hit + 0.05 * a + 0.55 * b, 0.10 * (a - a2) + 0.06 * b, -0.09 - 0.26 * a - 0.22 * a2 - 0.16 * b - 0.03 * j + 0.04 * max(jb, 0))
        p.turn("hips", x=8 * (a - a2) - 6 * b, y=3 + 5 * a2 + 62 * b - 2 * jb, z=5 * a + 7 * b)
        p.turn("chest", x=-7 * (a - a2), y=5 - 10 * hit + 16 * a2 - 26 * up - 4 * b + 5 * j - 2 * jb, z=5 * b)
        p.turn("head", x=6 * a, y=2 + 16 * a2 - 40 * up - 28 * b + 7 * j + 6 * jb, z=16 * b)
        p.turn("jaw", y=8 + 14 * a + 20 * up + 5 * jb)
        for q, side, k in ((1, "L", a), (-1, "R", a2)):
            if b <= 0:
                x0 = stand[side][0]
                foot = Vector((x0 - 0.42 * k, q * 0.66, rest[f"foot.{side}"].z + 0.03 * k))
                p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", foot, (1, 0.35 * q, 0.1))
                p.to(f"foot.{side}", turn(y=60 * k, z=q * 14))
                topple.keep = getattr(topple, "keep", {})
                topple.keep[side] = [p.world(f"{n}.{side}")[0].to_quaternion() for n in ("thigh", "shin", "foot")]
            else:
                for n, r, y in zip(("thigh", "shin", "foot"), topple.keep[side], (74, 92, 112)):
                    p.to(f"{n}.{side}", r.slerp(turn(y=y + 5 * q, z=12 * q).to_quaternion(), b).to_matrix())
        if s < 0.62:
            fist(p, (0.60, -1.36, 0.86 - 0.12 * a), (0.95, 0.12, -0.3))
            topple.r = [p.r[k].copy() for k in ("arm.R", "fore.R", "hand.R")]
        else:
            k = ease(s, (0.62, 0), (1.2, 0.35), (1.9, 1))
            for bone_, r, to in zip(("arm.R", "fore.R", "hand.R"), topple.r, (turn(x=-26, y=-70, z=-16), turn(y=-22), turn(y=18))):
                p.r[bone_] = r.to_quaternion().slerp(to.to_quaternion(), k).to_matrix()
        leave_bell(p, s, 0.62)
        p.turn("arm.L", x=14 * a, y=10 * hit - 8 * a2 - 50 * b, z=12 * b)
        p.turn("fore.L", y=-14 * a2 - 16 * b)

    def burst(p, t):
        """What is inside him gets out: the hill tears open, spires, head and both arms fly, the rest sinks backward."""
        s = t * 2.2
        T = 0.42
        fill = ease(s, (0, 0), (T, 1, "in"))
        k = ease(s, (T, 0), (T + 0.75, 1, "in"))
        jolt = settle(s, T, 1, 4, 6)
        j = settle(s, T + 0.75, 1, 3, 6)
        shake = math.sin(s * 70) * fill * (s < T)
        p.move("hips", -0.10 * fill - 0.50 * k, 0.02 * shake, -0.09 - 0.10 * fill - 0.52 * k + 0.03 * max(j, 0))
        p.turn("hips", x=2 * shake, y=3 - 4 * fill - 66 * k - 2 * j, z=10 * k)
        p.turn("chest", x=3 * shake, y=5 - 22 * fill - 4 * jolt + 14 * k, z=2 * shake)
        p.size("chest", 1 + 0.07 * fill * (s < T) + 0.0 * k)
        p.turn("jaw", y=6 + 34 * fill)
        spread = fill
        p.turn("arm.L", x=44 * spread - 20 * k, y=-34 * spread - 18 * k)
        p.turn("arm.R", x=-44 * spread + 20 * k, y=-34 * spread - 18 * k)
        for q, side in ((1, "L"), (-1, "R")):
            if k <= 0:
                p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", (stand[side][0], q * 0.66, rest[f"foot.{side}"].z), (1, 0.35 * q, 0.1))
                p.to(f"foot.{side}", turn(z=q * 14))
                burst.keep = getattr(burst, "keep", {})
                burst.keep[side] = [p.world(f"{n}.{side}")[0].to_quaternion() for n in ("thigh", "shin", "foot")]
            else:
                for n, r, y in zip(("thigh", "shin", "foot"), burst.keep[side], (-62, -40 + 14 * q, -30)):
                    p.to(f"{n}.{side}", r.slerp(turn(y=y, z=10 * q).to_quaternion(), k).to_matrix())
        if s < 0.05:
            fist_at = p.world("hand.R")
        if s <= T:
            p.turn("head", y=-26 * fill, z=6 * shake)
            burst.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("head", "fore.L", "fore.R", "growth1", "growth2", "growth3", "growth4")}
        lie = lambda way, to: Vector(way).normalized().rotation_difference(Vector(to).normalized()).to_matrix()
        for b, v, spin, fl, end in (("head", (1.1, 0.5, 5.2), (90, -300, 40), 0.30, turn(x=100, z=30)), ("fore.L", (0.8, 1.6, 4.2), (160, 200, 60), 0.26, lie((0.62, 0, -0.5), (0.6, 0.8, 0))), ("fore.R", (0.6, -1.5, 3.8), (-150, 180, 40), 0.30, lie((0.6, 0.1, -0.5), (0.5, -0.85, 0))),
                                    ("growth1", (-1.0, 0.5, 6.0), (60, -160, 0), 0.26, lie((-0.5, 0.05, 1), (-0.9, 0.5, 0.05))), ("growth2", (-0.5, 1.6, 4.8), (200, 120, 0), 0.18, lie((-0.25, 0.6, 1), (0.2, 1, 0.05))),
                                    ("growth3", (-0.6, -1.7, 5.0), (-220, 140, 0), 0.2, lie((-0.35, -0.5, 1), (0.3, -1, 0.05))), ("growth4", (-1.6, -0.9, 4.0), (-100, -260, 0), 0.2, lie((-1, -0.4, 0.8), (-1, -0.6, 0.05)))):
            at, R = burst.at[b]
            if s > T:
                fly(p, b, s, T, at, v, spin, fl, 9.0, R, end)
        leave_bell(p, s, T, 0.1)

    def burn(p, t):
        """Burnt: beats at the fire with his free hand, turns half away, sinks to both knees and folds over them."""
        s = t * 2.6
        mad = ease(s, (0, 0), (0.25, 1), (1.1, 1), (1.5, 0))
        a = ease(s, (0.9, 0), (1.6, 1, "in"))
        b = ease(s, (1.65, 0), (2.25, 1))
        j = settle(s, 1.6, 1, 3, 6)
        sway = math.sin(s * 8.5) * mad
        p.move("hips", -0.10 * a, 0.08 * sway, -0.09 - 0.46 * a - 0.06 * b - 0.03 * j)
        p.turn("hips", x=4 * sway, y=3 + 6 * a + 8 * b, z=9 * math.sin(s * 5) * mad)
        p.turn("chest", x=6 * sway, y=5 - 13 * mad + 18 * a + 26 * b + 4 * j, z=17 * math.sin(s * 6.5 + 0.6) * mad)
        p.turn("head", x=8 * sway, y=-20 * mad + 16 * a + 20 * b + 5 * j, z=18 * math.sin(s * 9) * mad)
        p.turn("jaw", y=8 + 30 * mad + 10 * b)
        for q, side in ((1, "L"), (-1, "R")):
            x0 = stand[side][0]
            p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", (x0 - 0.42 * a, q * 0.66, rest[f"foot.{side}"].z + 0.03 * a + 0.09 * max(0, math.sin(s * 8.5 + 1.6 * q)) * mad * (1 - a)), (1, 0.35 * q, 0.1))
            p.to(f"foot.{side}", turn(y=60 * a, z=q * 14))
        free = ease(s, (0, 0), (0.35, 1))
        for q, side in ((1, "L"), (-1, "R")):
            beat = math.sin(s * 11 + 1.4 * q) * mad
            at = p.point("chest", Vector((0.95 - 0.10 * a, q * (0.62 - 0.2 * a) + 0.18 * beat, 1.95 + 0.3 * beat - 0.45 * a)))
            if s < 0.05 and side == "R":
                fist(p, (0.60, -1.36, 0.86), (0.95, 0.12, -0.3))
                burn.at, burn.R = p.world("hand.R")[1].copy(), p.r["hand.R"].copy()
                continue
            rig.arm(p, side, (rest["hand.L"] if side == "L" else burn.at).lerp(at, free), (-0.6, q, -0.2))
            if side == "R":
                p.r["hand.R"] = p.r["hand.R"].to_quaternion().slerp(burn.R.to_quaternion(), 1 - free).to_matrix()
        leave_bell(p, s, 0.05)

    m.info["stride"] = stride
    m.clip("idle", 6.0, idle, True, trail(True, (-0.3, 0.3, 0)))
    m.clip("walk", 1.3, walk, True, trail(True, (-3, 0, 0)))
    m.clip("attack", 1.4, attack, False, trail(False), hit=0.62)
    m.clip("death", 2.6, topple, False, trail(False))
    m.clip("death2", 2.2, burst, False, trail(False))
    m.clip("death3", 2.6, burn, False, trail(False))
