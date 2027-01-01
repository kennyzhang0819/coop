"""How the Tall One moves: slowly and with care, as one who digs by the piece. The spade is his stick, his tool and in the end his gravestone."""
from blight_moves import *
from blight_wrecks import toss


def clips(m):
    import tall_one as B
    rig = Rig(m)
    rest = rig.rest
    beam, up0, grip = Vector(B.BEAM), Vector((0, 0, 1)), Vector(B.GRIP)
    X0 = frame(beam, up0).transposed()
    FWD = Vector((1, 0, 0))
    SET = (Vector((0.66, -0.62, 1.60)), Vector((0.05, 0.0, -1.0)))                        # the spade stands in the ground beside him
    stand = {"L": (0.10, 0.27, 0, 0, 12), "R": (-0.16, -0.27, 0, 0, -24)}

    def maul(p, at, d, up=FWD, pole=(-0.5, -0.9, -0.2)):
        R = frame(Vector(d).normalized(), Vector(up)) @ X0
        rig.arm(p, "R", Vector(at) - R @ (grip - rest["hand.R"]), pole, R)

    def left(p, at, pole=(-0.6, 0.9, -0.1)):
        rig.arm(p, "L", at, pole)

    def hangs(p):
        return p.point("chest", rest["arm.L"] + Vector((0.20, 0.18, -1.30)))

    def hand(p, R, k):
        if k > 0:
            p.to("hand.L", p.world("hand.L")[0].to_quaternion().slerp(R.to_quaternion(), k).to_matrix())

    def ride(p, sway=(0, 0, 0), hat=True, spade=True, coffin=True):
        """What he wears and carries goes along with him."""
        for bone, on, go in (("hat", "head", hat), ("maul", "hand.R", spade), ("coffin", "chest", coffin)):
            if go:
                R = p.world(on)[0]
                p.put(bone, p.point(on, rest[bone]), R @ turn(*sway) if bone == "coffin" else R)

    def after(loop, wind=(0, 0, 0), floor=None):
        def do(poses, seconds):
            hang(poses, seconds, [("bud", Vector(B.LAMP))], loop, stiff=16, damp=2.2, weight=13, wind=wind, limit=70, floor=floor)
            for b in ("crapeL", "crapeR"):
                hang(poses, seconds, [(b, rest[b] + Vector((-0.15, 0, -0.8)))], loop, stiff=12, damp=3, weight=8, wind=wind, limit=70, floor=floor)
            for b in ("tailL", "tailR"):
                hang(poses, seconds, [(b, rest[b] + Vector((-0.2, 0, -0.9)))], loop, stiff=26, damp=4, weight=8, wind=wind, limit=55, floor=0.03)
            hang(poses, seconds, [("keys", rest["keys"] + Vector((0, 0.03, -0.35)))], loop, stiff=18, damp=2.5, weight=12, wind=wind, limit=60, floor=0.03)
        return do

    UPTURN = 70                                                                          # the other way round his forearm turns over

    def idle(p, t):
        """He leans on the spade and waits. Then he looks at you, head aside, and beckons with long fingers: there is room."""
        b, s = wave(t, 3), wave(t, 1, 0.1)
        call = ease(t, (0.34, 0), (0.45, 1), (0.70, 1), (0.82, 0))
        curl = (0.5 - 0.5 * math.cos(2 * math.pi * 3 * (t - 0.47) / 0.21)) if 0.47 < t < 0.68 else 0
        p.move("hips", 0.02 * s, -0.05 - 0.02 * s, -0.05 - 0.010 * b)
        p.turn("hips", x=-3, y=3, z=-4)
        p.turn("chest", x=6 + 1.5 * s, y=5 - 1.6 * b + 4 * call, z=-6 + 3 * s + 6 * call)
        p.turn("head", x=-4 * s + 20 * call, y=5 + 2 * b - 2 * call, z=14 * wave(t, 1, 0.6) * (1 - call) + 4 * call)
        p.turn("jaw", y=3 + 2 * b + 9 * curl)
        rig.feet(p, stand)
        maul(p, *SET)
        out = p.point("chest", Vector((1.12, 0.46, 2.50))) + Vector((-0.05 * curl, 0, 0.03 * curl))
        left(p, hangs(p).lerp(out, call), (-0.3, 0.9, -0.6))
        hand(p, turn(y=-78 - 8 * curl, x=-20), call)
        p.turn("fingers.L", y=5 * b * (1 - call) + (62 * curl - 14) * call)
        p.turn("stalk1", x=5 * wave(t, 2, 0.2), y=4 * wave(t, 1, 0.3))
        p.turn("stalk2", x=5 * wave(t, 2, 0.35), y=3 * wave(t, 3, 0.1))
        ride(p, (1.0 * s, -4, 0))

    stride, ground = 2.0, 0.62

    def walk(p, t):
        """Long steps, the knees high, the spade set down like a stick at every second."""
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        p.move("hips", 0.02 * c(0.1, 2), 0.05 * c(0.30), -0.13 - 0.045 * c(0.11, 2))
        p.turn("hips", x=-4 * c(0.30), y=7, z=-9 * c(0.0))
        p.turn("chest", x=5 * c(0.34), y=9 + 2.5 * c(0.20, 2), z=10 * c(0.05))
        p.turn("head", x=-7 * c(0.42), y=-10 - 4 * c(0.27, 2), z=-5 * c(0.07))
        p.turn("jaw", y=5 + 4 * c(0.2, 2))
        for s, off in (("L", 0.0), ("R", 0.5)):
            q = 1 if s == "L" else -1
            x, z, a = stride_foot(t + off, stride, ground, 0.62, 0.30, -18, 36)
            rig.feet(p, {s: (x - 0.04, q * 0.22, z, a, q * 8)}, (1, 0.25, 0.1))
        x, z, _ = stride_foot(t + 0.02, stride, ground, 1.20, 0.30, 0, 0)
        foot = Vector((x, -0.66, max(z, 0) - 0.10 * (1 if t % 1 < ground - 0.06 else 0)))
        d = (foot - p.point("chest", Vector((0.50, -0.62, 1.70)))).normalized()
        maul(p, foot - d * B.END, d)
        sw = c(0.5)
        left(p, p.point("chest", rest["arm.L"] + Vector((0.20 + 0.36 * sw, 0.20, -1.24 + 0.10 * abs(sw)))))
        p.turn("hand.L", y=-16 * sw)
        p.turn("fingers.L", y=8 + 14 * sw)
        p.turn("stalk1", y=5 * c(0.35, 2), x=5 * c(0.45))
        p.turn("stalk2", y=6 * c(0.42, 2), x=5 * c(0.52))
        ride(p, (-3 * c(0.45), -7 + 2.5 * c(0.36, 2), 0))

    def attack(p, t):
        """The spade drawn back like a harpoon, driven in, and then he lifts with it, as one lifts earth."""
        s = t * 1.5
        H = 0.60
        cock = ease(s, (0, 0), (0.34, 1, "out"), (0.45, 1.05), (H, 0, "in"))
        stab = ease(s, (0.45, 0), (H, 1, "in"), (0.74, 1), (1.02, 0.25), (1.35, 0))
        dig = ease(s, (0.70, 0), (0.92, 1, "out"), (1.02, 1), (1.42, 0))
        jar = settle(s, H, 1, 5, 9)
        p.move("hips", -0.16 * cock + 0.34 * stab, 0.02 * cock, -0.06 - 0.10 * cock - 0.20 * stab + 0.05 * dig)
        p.turn("hips", x=2 * cock, y=3 - 3 * cock + 10 * stab, z=-20 * cock + 14 * stab)
        p.turn("chest", x=4 * cock, y=5 - 6 * cock + 20 * stab - 12 * dig + 3 * jar, z=-32 * cock + 26 * stab + 12 * dig)
        p.turn("head", x=5 * jar, y=4 - 18 * stab + 6 * dig, z=40 * cock - 30 * stab - 8 * dig)
        p.turn("jaw", y=4 + 20 * stab)
        fore = ease(s, (0.36, 0), (0.58, 1), (1.05, 1), (1.42, 0))
        hop = 0.14 * max(0, math.sin(math.pi * min(max((s - 0.36) / 0.22, 0), 1))) + 0.12 * max(0, math.sin(math.pi * min(max((s - 1.08) / 0.32, 0), 1)))
        rig.feet(p, {"L": (0.10 + 0.62 * fore, 0.27, hop, 0, 10), "R": (-0.22, -0.28, 0, 30 * stab, -28)}, (1, 0.3, 0.1))
        sh = p.world("arm.R")[1]
        draw, drive, lift = sh + Vector((-0.34, -0.42, -0.30)), sh + Vector((1.02, 0.10, -0.62)), sh + Vector((0.72, 0.10, -0.52))
        back, fwd, high = Vector((0.96, 0.16, -0.12)), Vector((0.88, 0.10, -0.38)), Vector((0.50, 0.30, 0.80))
        keys = ((0.0, SET), (0.34, (draw, back)), (0.45, (draw, back)), (H, (drive, fwd)), (0.72, (drive, fwd)), (0.94, (lift, high)), (1.02, (lift, high)), (1.46, SET), (9, SET))
        for (a, A), (b, C) in zip(keys, keys[1:]):
            if a <= s < b:
                k = ease(s, (a, 0), (b, 1, "in" if b == H else ""))
                at, d = A[0].lerp(C[0], k), A[1].lerp(C[1], k).normalized()
                break
        up = Vector((0, 0, 1)) + d * 0 if abs(d.z) < 0.5 else FWD * (-1 if d.z > 0 else 1)
        sm = min(max((abs(d.z) - 0.25) / 0.6, 0), 1)
        up = Vector((0, 0, 1)).lerp(FWD * (-1 if d.z > 0 else 1), sm)
        maul(p, at, d, up, (-0.5, -0.9, 0.25 * cock))
        k = ease(s, (0.10, 0), (0.34, 1), (1.02, 1), (1.34, 0))
        left(p, hangs(p).lerp(at + d * 0.42 + Vector((-0.06, 0.06, 0.08)), k))
        p.turn("fingers.L", y=50 * k)
        p.turn("stalk1", y=-16 * cock + 14 * stab)
        p.turn("stalk2", y=-10 * cock + 16 * stab)
        ride(p, (0, -5 - 9 * stab + 6 * jar, 0))

    def grave(p, t):
        """He digs it for you, 1.8 seconds of warning: one long finger shows where; then both hands heave the spade up over his head, blade down, and
        he grows as tall as he is; it goes in to the tread, and he turns the handle."""
        s = t * 3.5
        H = 1.80
        show = ease(s, (0, 0), (0.30, 1, "out"), (0.55, 1), (0.86, 0))
        up = ease(s, (0.40, 0), (1.15, 1), (1.62, 1.04), (H, 0, "in"))
        hold = ease(s, (1.0, 0), (1.40, 1), (1.62, 1), (1.72, 0))
        down = ease(s, (1.62, 0), (H, 1, "in"), (2.55, 1), (3.15, 0))
        jar = settle(s, H, 1, 4.5, 7)
        wrench = ease(s, (2.05, 0), (2.25, 1, "out"), (2.40, 0.2), (2.58, 1.1, "out"), (2.9, 0))
        quake = math.sin(s * 64) * hold
        p.move("hips", -0.04 * up + 0.22 * down - 0.06 * wrench, 0.012 * quake, -0.06 + 0.07 * up - 0.34 * down + 0.03 * jar * (s > H))
        p.turn("hips", x=-3 * (1 - up), y=3 - 6 * up + 12 * down, z=-4 + 4 * up)
        p.turn("chest", x=5 - 5 * up + 7 * wrench, y=5 - 12 * up + 26 * down + 4 * jar - 6 * wrench + 0.6 * quake, z=10 * show - 6 * (1 - up) + 9 * wrench)
        p.turn("head", x=14 * show + 1.5 * quake, y=5 + 6 * show - 14 * up - 12 * down + 5 * jar, z=6 * show)
        p.turn("jaw", y=3 + 20 * hold + 24 * down * (s < 2.3))
        knee = ease(s, (0.95, 0), (1.35, 1), (1.62, 1), (H, 0, "in"))
        fore = ease(s, (0.95, 0), (1.35, 1), (2.60, 1), (3.15, 0))
        hop = 0.10 * max(0, math.sin(math.pi * min(max((s - 2.68) / 0.42, 0), 1)))
        rig.feet(p, {"L": (0.10 + 0.46 * fore - 0.10 * knee, 0.28, 0.62 * knee + hop, 22 * knee, 10), "R": (-0.18, -0.25, 0, 20 * down, -24)}, (1, 0.25, 0.3))
        high = p.point("chest", Vector((0.62, -0.10, 3.42)))
        low = Vector((1.16, -0.16, 1.36))
        dz = Vector((0.04, 0.0, -1.0))
        keys = ((0.0, SET), (0.40, SET), (1.15, (high, dz)), (1.62, (high, dz)), (H, (low, dz)), (2.05, (low, dz)), (2.25, (low + Vector((-0.12, 0.08, 0.02)), Vector((0.16, -0.08, -1)))),
                (2.40, (low, dz)), (2.58, (low + Vector((-0.20, -0.06, 0.06)), Vector((0.24, 0.06, -1)))), (3.20, SET), (9, SET))
        for (a, A), (b, C) in zip(keys, keys[1:]):
            if a <= s < b:
                k = ease(s, (a, 0), (b, 1, "in" if b == H else ""))
                at, d = A[0].lerp(C[0], k), A[1].lerp(C[1], k).normalized()
                if b == 1.15:
                    at = at + Vector((0.34, -0.10, 0)) * math.sin(math.pi * k)
                if a == 2.58:
                    at = at + Vector((0, -0.05, 0.42)) * math.sin(math.pi * k)
                break
        a = math.radians(UPTURN * ease(s, (0.50, 0), (1.15, 1), (1.62, 1), (H, 0.5), (2.5, 0)))
        maul(p, at, d, (math.cos(a), math.sin(a), 0), pole=(-0.4, -1, 0.1))
        two = ease(s, (0.70, 0), (1.12, 1), (2.62, 1), (3.10, 0))
        point_ = p.point("chest", Vector((1.20, 0.50, 2.28)))
        left(p, hangs(p).lerp(point_, show).lerp(at - d * 0.62 + Vector((-0.06, 0.07, 0.02)), two), (-0.4, 1, 0.1 - 1.2 * down))
        hand(p, turn(y=-66), show)
        p.turn("fingers.L", y=-6 * show + 60 * two)
        p.turn("stalk1", y=-12 * up + 20 * down + 3 * quake)
        p.turn("stalk2", y=-8 * up + 16 * down + 4 * quake)
        p.size("bud", 1 + 0.55 * hold + 0.5 * max(jar, 0) * (s > H))
        ride(p, (1.2 * quake, 9 * up - 22 * down + 8 * jar, 0))
        p.turn("coffinlid", y=1.5 * quake)

    kept = {}
    DROP = rest["coffin"].z - B.FOOT + 0.05                                                # its middle when it stands on the ground
    MID = Vector((-1.24, 0, 0))

    def death(p, t):
        """He sets his spade, for good. The ropes break; the coffin stands behind him, turns round by itself and opens. He sees it is his. The hat
        falls; he steps back into it, crosses his arms, and it shuts and goes over. By the hat the light burns a little longer."""
        s = t * 5.4
        hit = ease(s, (0, 0), (0.22, 1), (0.45, 0.3), (0.75, 0))
        reel = math.sin(s * 8.5) * ease(s, (0, 0), (0.12, 1), (0.95, 0))
        look = ease(s, (1.15, 0), (1.55, 1), (1.95, 1), (2.25, 0))
        nod = ease(s, (2.00, 0), (2.25, 1), (2.6, 0))
        go = ease(s, (2.30, 0), (3.05, 1))
        fold = ease(s, (2.85, 0), (3.30, 1))
        bob = abs(math.sin(go * math.pi * 2)) * (0 < go < 1)
        p.move("hips", -0.10 * hit - 1.22 * go, 0.05 * reel, -0.07 - 0.10 * hit - 0.05 * look - 0.05 * bob - 0.13 * go)
        p.turn("hips", x=4 * reel, y=3 * (1 - go) - 5 * hit, z=10 * look)
        p.turn("chest", x=5 * reel, y=6 * (1 - go) - 12 * hit - 4 * go + 6 * nod, z=22 * look - 4 * reel)
        p.move("head", -0.16 * go, 0, -0.03 * go)
        p.turn("head", x=8 * reel, y=4 - 14 * hit + 14 * look + 26 * nod + 8 * fold, z=52 * look)
        p.turn("jaw", y=22 * hit + 10 * look * (1 - go))
        for side, q, a, b in (("L", 1, 2.30, 2.66), ("R", -1, 2.58, 2.98)):
            k = ease(s, (a, 0), (b, 1))
            x0 = 0.10 if side == "L" else -0.16
            rig.feet(p, {side: (x0 + (-1.20 - x0) * k, q * (0.27 - 0.06 * k), 0.26 * math.sin(math.pi * k) + 0.06 * k, 10 * math.sin(math.pi * k), q * (16 - 10 * k))})
        # the spade stays where he set it
        deep = ease(s, (0.10, 0), (0.34, 1, "in"))
        at, d = SET[0] + Vector((0.02, 0, -0.22 * deep)), SET[1] + Vector((0.06 * deep, 0.07 * deep, 0))
        limp = p.point("chest", rest["arm.R"] + Vector((0.16, -0.16, -1.30)))
        cross = lambda q: p.point("chest", Vector((0.25, q * 0.17, 2.38)))
        if s < 0.72:
            maul(p, at, d)
            kept["hand"] = p.world("hand.R")[1].copy()
            ride(p, hat=False, coffin=False)
            kept["maul"] = (p.world("maul")[1].copy(), p.world("maul")[0].copy())
        else:
            rig.arm(p, "R", kept["hand"].lerp(limp, ease(s, (0.72, 0), (1.15, 1))).lerp(cross(1), fold), (-0.3, -1, -0.5))
            k = 1 - ease(s, (0.72, 0), (1.15, 1))
            p.to("hand.R", p.world("hand.R")[0].to_quaternion().slerp(kept["maul"][1].to_quaternion(), k).to_matrix())
            p.put("maul", *kept["maul"])
        out = p.point("chest", rest["arm.L"] + Vector((0.5, 0.75, 0.1)))
        left(p, hangs(p).lerp(out, hit).lerp(cross(-1), fold), (-0.3, 1, -0.5))
        p.turn("fingers.L", y=20 * hit + 30 * fold)
        # the coffin
        off = 0.80
        ride(p, (0, -4, 0), spade=False, hat=s < 2.20, coffin=s < off)
        if s < off:
            kept["box"] = (p.world("coffin")[1].copy(), p.world("coffin")[0].copy())
        else:
            fall = ease(s, (off, 0), (1.04, 1, "in"))
            rock = settle(s, 1.04, 1, 4, 5) if s > 1.04 else 0
            spin = 180 * ease(s, (1.20, 0), (1.78, 1))
            over = ease(s, (3.72, 0), (4.30, 1, "in"))
            bump = 3.5 * abs(math.sin((s - 4.30) * 11)) * math.exp(-(s - 4.30) * 6) if s > 4.30 else 0
            R = turn(z=spin)
            box = MID + R @ Vector((B.DEEP / 2, 0, DROP + 0.05 * math.sin(math.pi * spin / 180)))
            lean = turn(y=-(90 * over - bump) + 5 * rock)
            edge = Vector((MID.x - B.DEEP / 2 - 0.03, 0, 0)) if over > 0 else Vector((MID.x, 0, 0))
            box = edge + lean @ (box - edge)
            if over > 0:
                box.z += 0.03 * over
            R = lean @ R
            p0, R_0 = kept["box"]
            p.put("coffin", p0.lerp(box, fall), R_0.to_quaternion().slerp(R.to_quaternion(), fall).to_matrix())
        opens = ease(s, (1.80, 0), (2.15, 1, "out"), (3.36, 1), (3.60, 0, "in"))
        a = math.radians(-118 * opens + 4 * (settle(s, 2.15, 1, 4, 6) if 2.15 < s < 3.3 else 0))
        if opens > 0:
            p.turn("coffinlid", z=math.degrees(a))
            p.move("coffinlid", 0.54 * math.sin(a), 0.54 * (1 - math.cos(a)), 0)
        if s >= 3.60:
            p.size("hips", 0.001)
        # the hat
        if s < 2.20:
            kept["hat"] = (p.world("hat")[1].copy(), p.world("hat")[0].copy())
        else:
            lies = Matrix(((-0.6, 0, 0.8), (0.8, 0, 0.6), (0, 1, 0)))
            toss(p, "hat", s, 2.20, kept["hat"][0], (0.75, 0.55, 0.6), (0, 0, 0), 0.27, kept["hat"][1], lies)
        p.turn("stalk1", y=-14 * hit + 6 * reel)
        p.turn("stalk2", y=-10 * hit)
        flick = 0.25 * math.sin(s * 23) * (s > 4.3)
        p.size("bud", max(0.001, ease(s, (0, 1), (4.30, 1), (4.45, 0.6), (4.7, 0.9), (5.1, 0.35), (5.3, 0.001)) * (1 + flick)))

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 7.0, idle, True, after(True, (-0.3, 0.3, 0)))
    m.clip("walk", 1.9, walk, True, after(True, (-1.6, 0, 0)))
    m.clip("attack", 1.5, attack, False, after(False), hit=0.60)
    m.clip("act0", 3.5, grave, False, after(False), hit=1.80)
    m.clip("death", 5.4, death, False, after(False, floor=0.08), fades=[4.2, 5.3])
