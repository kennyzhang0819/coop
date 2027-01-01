"""How the Bellbreaker moves: everything about him is late, and then comes down at once. The bell on his head swings after each step, and he hates it."""
from blight_bosses import put_out
from blight_moves import *
from blight_wrecks import toss


def clips(m):
    import bellbreaker as B
    put_out(m, "rock0", "rock1", "rock2")
    rig = Rig(m)
    rest = rig.rest
    beam, up0, grip = Vector(B.BEAM), Vector((0, 0, 1)), Vector(B.GRIP)
    X0 = frame(beam, up0).transposed()
    LOW = (Vector((0.52, -1.08, 0.88)), Vector((0.94, 0.06, -0.33)))                       # where the maul rests: fist, and where it points
    stand = {"L": (0.16, 0.54, 0, 0, 14), "R": (-0.20, -0.52, 0, 0, -22)}

    def maul(p, at, d, up=(0, 0, 1), pole=(-0.7, -0.8, 0.0)):
        R = frame(Vector(d).normalized(), Vector(up)) @ X0
        rig.arm(p, "R", Vector(at) - R @ (grip - rest["hand.R"]), pole, R)

    def left(p, at, pole=(-0.7, 0.9, 0.0)):
        rig.arm(p, "L", at, pole)

    def hangs(p, b=0.0):
        return p.point("chest", rest["arm.L"] + Vector((0.34, 0.24, -1.02 + b)))

    def after(loop, wind=(0, 0, 0), clap=11, floor=None):
        def do(poses, seconds):
            hang(poses, seconds, [("clap", Vector(B.LAMP))], loop, stiff=clap, damp=2.0, weight=15, wind=wind, limit=75, floor=floor)
            hang(poses, seconds, [("cord", rest["cord"] + Vector((-0.30, -0.06, -0.60)))], loop, stiff=26, damp=3, weight=9, wind=wind, limit=70, floor=floor)
            for b in ("rope1", "rope2", "rope3"):
                hang(poses, seconds, [(b, rest[b] + Vector((0.05 if b != "rope3" else -0.05, 0, -0.7)))], loop, stiff=16, damp=3, weight=11, wind=wind, limit=70, floor=0.05)
            for b, dx in (("flap", 0.12), ("tail", -0.14)):
                hang(poses, seconds, [(b, rest[b] + Vector((dx, 0, -0.85)))], loop, stiff=30, damp=4.5, weight=8, wind=wind, limit=60, floor=0.05)
        return do

    def swell(p, k):
        p.size("growth1", 1 + 0.10 * k)
        p.size("growth2", 1 + 0.08 * k)

    def idle(p, t):
        """He breathes. It hums in the bell. He gives it a slap with his flat hand, holds it till it is quiet, and lets go."""
        b = wave(t, 3)
        s = wave(t, 1, 0.1)
        lift = ease(t, (0.40, 0), (0.50, 1), (0.53, 1.0), (0.76, 1), (0.88, 0))
        away = ease(t, (0.46, 0), (0.515, 1, "out"), (0.535, 0, "in"), (1, 0))
        ring = settle((t - 0.535) * 7.2, 0, 1, 4.2, 2.2) if 0.535 < t < 0.95 else 0
        p.move("hips", 0, 0.03 * s, -0.07 - 0.012 * b)
        p.turn("hips", x=1.2 * s, y=2, z=-5)
        p.turn("chest", x=-1.6 * s + 2 * lift, y=5 - 2.0 * b, z=3 * s + 7 * lift)
        p.turn("head", x=-7 * ring - 3 * s + 4 * lift, y=2 + 1.5 * b + 3 * lift, z=10 * wave(t, 1, 0.55) * (1 - lift) - 4 * lift)
        rig.feet(p, stand)
        maul(p, LOW[0] + Vector((0, 0, 0.008 * b)), LOW[1])
        cheek = p.point("head", Vector(B.bell_at((0.02, 0.72 + 0.34 * away, 0.34))))
        left(p, hangs(p, 0.015 * b).lerp(cheek, lift), (-0.5, 1, -0.3 * lift))
        p.turn("hand.L", y=-10 * lift, x=34 * lift)
        p.turn("fingers.L", y=6 * b * (1 - lift) - 24 * lift)
        swell(p, 0.4 * b)

    stride, ground = 1.75, 0.62

    def walk(p, t):
        """The maul over his shoulder. Each step shakes the ground, and the bell after it."""
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        p.move("hips", 0.03 * c(0.1, 2), 0.085 * c(0.28), -0.16 - 0.055 * c(0.11, 2))
        p.turn("hips", x=-5.5 * c(0.30), y=8, z=-10 * c(0.0))
        p.turn("chest", x=6.5 * c(0.34), y=8 + 3.0 * c(0.20, 2), z=12 * c(0.05))
        p.turn("head", x=-9 * c(0.42), y=-7 - 4.5 * c(0.27, 2), z=-7 * c(0.07))
        for s, off in (("L", 0.0), ("R", 0.5)):
            q = 1 if s == "L" else -1
            x, z, a = stride_foot(t + off, stride, ground, 0.58, 0.24, -12, 32)
            rig.feet(p, {s: (x - 0.06, q * 0.46, z, a, q * 9)}, (1, 0.3, 0.1))
        bob = c(0.18, 2)
        at = p.point("chest", Vector((0.52, -0.94, 1.86 + 0.025 * bob)))
        maul(p, at, (-0.80, 0.06 + 0.05 * c(0.34), 0.56 + 0.05 * bob), pole=(-0.2, -1, -0.7))
        sw = c(0.47)
        left(p, p.point("chest", rest["arm.L"] + Vector((0.22 + 0.34 * sw, 0.28, -0.98 + 0.12 * abs(sw)))))
        p.turn("hand.L", y=-14 * sw)
        p.turn("fingers.L", y=10 + 10 * sw)
        swell(p, 0.5 * bob)

    def attack(p, t):
        """A sweep along the ground, from his right to his left: who stands before him does not."""
        s = t * 1.55
        H = 0.62
        yaw = ease(s, (0, -18), (0.34, -126, "out"), (0.45, -134), (H, 0, "in"), (0.76, 92, "out"), (0.90, 100), (1.50, -18), (1.55, -18))
        lift = ease(s, (0, -0.33), (0.34, 0.34, "out"), (0.45, 0.30), (H, -0.20), (0.80, 0.06), (1.50, -0.33))
        wind = ease(s, (0, 0), (0.34, 1, "out"), (0.45, 1.06), (H, 0, "in"))
        thru = ease(s, (0.44, 0), (H, 0.6, "in"), (0.76, 1, "out"), (0.95, 1), (1.45, 0))
        jar = settle(s, H, 1, 5, 9)
        p.move("hips", -0.13 * wind + 0.24 * thru, -0.06 * wind + 0.05 * thru, -0.10 - 0.06 * wind - 0.10 * thru + 0.014 * jar)
        p.turn("hips", x=4 * wind, y=2 - 4 * wind + 9 * thru, z=-22 * wind + 24 * thru)
        p.turn("chest", x=8 * wind - 7 * thru, y=5 - 10 * wind + 13 * thru + 3 * jar, z=-34 * wind + 42 * thru)
        p.turn("head", x=6 * jar, y=2 - 2 * wind + 4 * thru, z=40 * wind - 34 * thru)
        step_ = ease(s, (0.28, 0), (0.56, 1), (1.05, 1), (1.45, 0))
        hop = 0.16 * max(0, math.sin(math.pi * min(max((s - 0.28) / 0.28, 0), 1))) + 0.10 * max(0, math.sin(math.pi * min(max((s - 1.08) / 0.34, 0), 1)))
        rig.feet(p, {"L": (0.16 + 0.34 * step_, 0.54, hop, -8 * hop / 0.16, 14), "R": (-0.22, -0.54, 0, 15 * step_, -36)})
        a = math.radians(yaw)
        k = math.sqrt(1 - lift * lift)
        d = Vector((math.cos(a) * k, math.sin(a) * k, lift))
        far = ease(s, (0, 0.72), (0.34, 0.78), (H, 0.98), (0.76, 0.80), (1.5, 0.72))
        b = math.radians(yaw * 0.60 + 8)
        drop = ease(s, (0, -1.0), (0.34, -0.10), (0.45, -0.12), (H, -0.78), (0.78, -0.72), (1.5, -1.0))
        at = p.world("arm.R")[1] + Vector((math.cos(b) * far, math.sin(b) * far, drop))
        home = ease(s, (0, 1), (0.18, 0), (1.0, 0), (1.5, 1))
        maul(p, at.lerp(LOW[0], home), d.lerp(LOW[1], home), pole=(-0.6, -0.8, 0.3 + 0.3 * wind))
        out = ease(s, (0, 0), (0.34, 1), (H, -0.5), (0.80, -0.9), (1.45, 0))
        left(p, hangs(p) + Vector((0.24 * out, 0.10 * abs(out), 0.34 * max(out, 0) + 0.20 * max(-out, 0))))
        p.turn("fingers.L", y=14 * out)
        swell(p, 1.5 * jar)

    def attack_air(p, t):
        """He strikes his own bell, and what flies is the sound."""
        s = t * 1.35
        H = 0.34
        cock = ease(s, (0, 0), (0.20, 1, "out"), (H, 0, "in"))
        hit = ease(s, (0.20, 0), (H, 1, "in"), (0.50, 0.9), (1.05, 0))
        ring = settle(s, H, 1, 5.5, 3.2)
        p.move("hips", -0.05 * cock, 0, -0.08 - 0.03 * hit)
        p.turn("hips", y=-3, z=8 * cock - 4 * hit)
        p.turn("chest", x=5 * cock - 6 * hit, y=-6 - 6 * cock + 3 * hit, z=20 * cock - 12 * hit)
        p.turn("head", x=-13 * ring - 4 * hit, y=-20 * ease(s, (0, 0), (0.2, 1), (0.8, 1), (1.3, 0)), z=-10 * cock)
        rig.feet(p, stand)
        maul(p, *LOW)
        cheek = p.point("head", Vector(B.bell_at((0.16, 0.74, 0.30))))
        back = p.point("chest", rest["arm.L"] + Vector((0.20, 0.72, 0.30)))
        k = ease(s, (0, 0), (0.16, 1), (0.66, 1), (1.25, 0))
        left(p, hangs(p).lerp(back.lerp(cheek, hit), k), (-0.6, 1, -0.2))
        p.turn("fingers.L", y=60 * k)
        p.size("clap", 1 + 0.55 * max(0, ring) * (s > H))

    def slam(p, t):
        """The great one, two seconds of warning: he hauls the maul up over his head, leans back until the bell points at the sky, hangs there, and
        everything comes down. The ball stays in the ground; he has to pull."""
        s = t * 3.0
        H = 1.60
        up = ease(s, (0, 0), (0.62, 0.86, "out"), (1.34, 1.0), (H, 0, "in"))
        hold = ease(s, (0.55, 0), (1.30, 1), (1.42, 1), (1.52, 0))
        down = ease(s, (1.38, 0), (H, 1, "in"), (2.16, 1), (2.90, 0))
        jar = settle(s, H, 1, 4.5, 6)
        quake = math.sin(s * 62) * hold
        pull = ease(s, (1.95, 0), (2.20, 1), (2.40, 0.1), (2.50, 0))
        p.move("hips", -0.20 * up + 0.34 * down - 0.10 * pull, 0.02 * quake, -0.10 + 0.07 * up - 0.36 * down + 0.03 * max(jar, 0))
        p.turn("hips", x=2 * up, y=2 - 9 * up + 17 * down - 6 * pull, z=-10 * up + 6 * down)
        p.turn("chest", x=3 * up, y=5 - 24 * up + 36 * down + 4 * jar - 8 * pull + 0.6 * quake, z=-16 * up + 12 * down)
        p.turn("head", x=2 * quake + 7 * jar, y=2 - 22 * up - 18 * down + 7 * jar, z=14 * up - 4 * down)
        fore = ease(s, (0.10, 0), (0.55, 1), (2.30, 1), (2.85, 0))
        hop = 0.16 * max(0, math.sin(math.pi * min(max((s - 0.12) / 0.42, 0), 1))) + 0.12 * max(0, math.sin(math.pi * min(max((s - 2.36) / 0.44, 0), 1)))
        rig.feet(p, {"L": (0.16 + 0.42 * fore, 0.56, hop + 0.10 * hold, -14 * hold, 14), "R": (-0.20 - 0.12 * fore, -0.54, 0, 26 * up + 20 * down, -28)}, (1, 0.35, 0.1))
        a = math.radians(ease(s, (0, -19), (0.62, 112, "out"), (1.34, 142), (1.40, 143), (H, -24, "in"), (2.05, -24), (2.16, -17), (2.9, -19)))
        d = Vector((math.cos(a), 0.05, math.sin(a)))
        sh = p.world("arm.R")[1]
        high = sh + Vector((-0.02, -0.04, 1.10))
        fwd = sh + Vector((0.86, 0.20, -0.62))
        mid = sh + Vector((0.95, -0.05, 0.25))
        if s < 0.62:
            k = ease(s, (0, 0), (0.62, 1))
            at = LOW[0].lerp(mid, min(k * 2, 1)).lerp(mid.lerp(high, max(0, 2 * k - 1)), k)
        elif s < 1.38:
            at = high
        elif s < 2.2:
            k = ease(s, (1.38, 0), (H, 1, "in"))
            at = high.lerp(mid, min(2 * k, 1)).lerp(mid.lerp(fwd, max(0, 2 * k - 1)), k)
            at.z = max(at.z, 0.92) if k >= 1 else at.z
        else:
            at = fwd.lerp(LOW[0], ease(s, (2.2, 0), (2.9, 1)))
        maul(p, at, d, up=(-math.sin(a), 0, math.cos(a)), pole=(-0.5, -1, -0.1))
        wide = p.point("chest", rest["arm.L"] + Vector((0.50, 0.66, 0.46)))
        ground_ = Vector((0.80, 0.72, 0.30)) + Vector((0.3 * down, 0, 0))
        out = ease(s, (0, 0), (0.60, 1), (1.40, 1), (H, 0))
        left(p, hangs(p).lerp(wide, out).lerp(ground_, down), (-0.6, 1, 0.1))
        p.turn("fingers.L", y=-22 * out + 10 * down + 3 * quake)
        swell(p, 1.2 * hold + 0.3 * quake + 1.5 * max(jar, 0))
        p.size("clap", 1 + 0.35 * hold + 0.4 * max(jar, 0))

    def hurl(p, t):
        """Three stones, 1.3 seconds: the left hand goes into the ground, comes up with a piece of it and throws it high."""
        s = t * 2.1
        R = 0.74
        dig = ease(s, (0, 0), (0.26, 1, "out"), (0.36, 1), (0.56, 0))
        cock = ease(s, (0.34, 0), (0.54, 1, "out"), (R, 0, "in"))
        thrown = ease(s, (0.54, 0), (R, 1, "in"), (1.00, 0.9), (1.80, 0))
        jar = settle(s, 0.24, 1, 5, 9)
        p.move("hips", -0.10 * cock + 0.20 * thrown, 0.05 * dig, -0.10 - 0.36 * dig + 0.05 * thrown)
        p.turn("hips", x=-4 * dig, y=2 + 13 * dig - 6 * cock + 8 * thrown, z=-10 * dig + 22 * cock - 20 * thrown)
        p.turn("chest", x=-16 * dig + 8 * cock, y=5 + 30 * dig - 20 * cock + 20 * thrown + 2 * jar, z=-18 * dig + 38 * cock - 30 * thrown)
        p.turn("head", y=2 - 22 * dig + 3 * cock - 8 * thrown, z=12 * dig - 34 * cock + 26 * thrown, x=4 * jar)
        rig.feet(p, {"L": (0.16 + 0.24 * ease(s, (0.5, 0), (0.72, 1), (1.4, 1), (1.9, 0)), 0.56, 0.12 * max(0, math.sin(math.pi * min(max((s - 0.5) / 0.22, 0), 1))), 0, 14), "R": (-0.22, -0.54, 0, 18 * thrown, -30)}, (1, 0.4, 0.1))
        maul(p, LOW[0] + Vector((-0.10 * dig, 0, -0.06 * dig)), LOW[1] + Vector((0, 0, 0.06 * dig)))
        down = Vector((0.92, 0.62, 0.20))
        back = p.point("chest", rest["arm.L"] + Vector((-0.30, 0.52, 0.62)))
        over = p.point("chest", rest["arm.L"] + Vector((0.96, -0.10, 0.50)))
        low = p.point("chest", rest["arm.L"] + Vector((0.52, -0.16, -0.72)))
        if s < 0.36:
            at = hangs(p).lerp(down, ease(s, (0, 0), (0.24, 1, "in")))
        elif s < 0.54:
            at = down.lerp(back, ease(s, (0.36, 0), (0.54, 1))) + Vector((0.25, 0.25, 0)) * math.sin(math.pi * min((s - 0.36) / 0.18, 1))
        elif s < R:
            k = ease(s, (0.54, 0), (R, 1))
            at = back.lerp(over, k) + Vector((0, 0, 0.26)) * math.sin(math.pi * k)
        else:
            at = over.lerp(low, ease(s, (R, 0), (0.98, 1, "out"))).lerp(hangs(p), ease(s, (1.1, 0), (1.85, 1)))
        left(p, at, (-0.6, 1, 0.1 + 0.3 * cock))
        p.turn("hand.L", y=24 * dig - 40 * cock + 30 * thrown)
        p.turn("fingers.L", y=46 * dig + 34 * cock - 34 * thrown)
        have = ease(s, (0.30, 0.001), (0.40, 1), (R - 0.01, 1), (R, 0.001))
        for i in range(3):
            p.size(f"rock{i}", max(0.001, have))
        swell(p, jar + cock)
        p.size("clap", 1 + 0.3 * cock)

    kept = {}

    def death(p, t):
        """The crack runs on, and the bell drops off him, tolls once and rolls. What was under it is small. It puts both hands to its ears, hears that
        it is quiet, and lies down."""
        s = t * 4.6
        hit = ease(s, (0, 0), (0.10, 1, "out"), (0.50, 0.2), (0.70, 0))
        knee = ease(s, (0.55, 0), (1.05, 1, "in"))
        j1 = settle(s, 1.05, 1, 3.6, 6)
        ears = ease(s, (1.35, 0), (1.95, 1), (2.62, 1), (3.0, 0))
        calm = ease(s, (2.20, 0), (2.60, 1))
        lie = ease(s, (2.85, 0), (3.65, 1, "in"))
        j2 = settle(s, 3.65, 1, 3, 5)
        reel = math.sin(s * 9) * ease(s, (0, 0), (0.15, 1), (0.9, 0))
        p.move("hips", -0.16 * hit + 0.10 * knee + 0.55 * lie, 0.06 * reel - 0.22 * lie, -0.10 - 0.40 * knee - 0.24 * lie - 0.03 * j1 + 0.03 * max(j2, 0))
        p.turn("hips", x=4 * reel - 10 * lie, y=2 - 8 * hit + 4 * knee + 70 * lie - 2 * j2, z=5 * reel - 12 * lie)
        p.turn("chest", x=6 * reel, y=5 - 18 * hit + 18 * knee - 4 * ears + 8 * calm * (1 - lie) - 6 * lie + 5 * j1, z=-6 * reel)
        for q, side in ((1, "L"), (-1, "R")):
            if lie <= 0:
                foot = Vector((-0.04 + 0.20 * (side == "L") * (1 - knee) - 0.52 * knee, q * 0.54, rest[f"foot.{side}"].z + 0.03 * knee))
                p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", foot, (1, 0.35 * q, 0.1))
                p.to(f"foot.{side}", turn(y=62 * knee, z=q * 14))
                kept[side] = (p.world(f"thigh.{side}")[0], p.world(f"shin.{side}")[0], p.world(f"foot.{side}")[0])
            else:
                T, S, F = (r.to_quaternion() for r in kept[side])
                p.to(f"thigh.{side}", T.slerp(turn(y=80 + 4 * q, z=9 * q).to_quaternion(), lie).to_matrix())
                p.to(f"shin.{side}", S.slerp(turn(y=96, z=14 * q).to_quaternion(), lie).to_matrix())
                p.to(f"foot.{side}", F.slerp(turn(y=118, z=22 * q).to_quaternion(), lie).to_matrix())
        # the little head
        p.turn("skull", x=10 * reel + 7 * math.sin(s * 5) * ears * (1 - calm), y=12 * knee - 30 * calm * (1 - lie) - 34 * lie, z=24 * calm * (1 - lie) + 30 * lie)
        # the maul slips out of his fist
        if s < 0.50:
            maul(p, LOW[0] + Vector((-0.12 * hit, 0, 0.10 * hit)), LOW[1])
            kept["maul"] = (p.world("maul")[1].copy(), p.world("maul")[0].copy())
            kept["arm"] = p.world("hand.R")[1].copy()
        for q, side in ((1, "L"), (-1, "R")):
            limp = p.point("chest", rest[f"arm.{side}"] + Vector((0.42, q * 0.16, -0.98)))
            ear = p.point("skull", Vector((0.36, q * 0.34, 2.36)))
            flat = p.point("chest", rest[f"arm.{side}"] + Vector((0.30, q * 0.72, 0.62)))
            at = limp.lerp(ear, ears).lerp(flat, lie)
            if side == "R":
                if s >= 0.50:
                    rig.arm(p, "R", kept["arm"].lerp(at, ease(s, (0.50, 0), (0.95, 1))), (-0.5, -1, -0.2 * ears))
            else:
                flail = p.point("chest", rest["arm.L"] + Vector((0.5, 0.6, 0.4)))
                left(p, hangs(p).lerp(flail, hit).lerp(at, ease(s, (0.45, 0), (0.95, 1))), (-0.5, 1, -0.2 * ears))
        p.turn("fingers.L", y=20 * hit - 20 * ears)
        toss(p, "maul", s, 0.50, kept["maul"][0], (0.25, -0.55, 0.9), (0, 0, 0), 0.13, kept["maul"][1], frame(Vector((0.96, -0.28, -0.02)), up0) @ X0)
        # the bell
        off = 0.86
        if s < off:
            p.turn("head", x=14 * reel, y=-12 * hit + 20 * knee, z=8 * reel)
            kept["bell"] = (p.world("head")[1].copy(), p.world("head")[0].copy())
        else:
            lies = turn(y=104, z=-34)
            toss(p, "head", s, off, kept["bell"][0], (0.55, 1.55, 2.3), (0, 0, 0), 0.60, kept["bell"][1], lies)
            k = ease(s, (1.80, 0), (2.9, 1, "out"))
            if s > 1.80:                                                                  # it rolls on a little
                at = p.world("head")[1].copy()
                p.put("head", at + Vector((0.34 * k, 0.62 * k, 0)), Matrix.Rotation(math.radians(-96 * k), 3, Vector((0.8, -0.55, 0)).normalized()) @ lies)
        p.size("clap", ease(s, (0, 1), (0.86, 1.1), (1.6, 1.3), (1.75, 0.7), (1.95, 1.0), (2.9, 0.8), (3.1, 0.3), (3.2, 0.6), (3.9, 0.001)))
        p.size("cord", 1)
        swell(p, -0.6 * lie)

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 7.2, idle, True, after(True, (-0.3, 0.2, 0)))
    m.clip("walk", 1.9, walk, True, after(True, (-2.0, 0, 0)))
    m.clip("attack", 1.55, attack, False, after(False), hit=0.62)
    m.clip("attack_air", 1.35, attack_air, False, after(False), hit=0.34)
    m.clip("act0", 3.75, slam, False, after(False), hit=2.0)
    m.clip("act1", 2.1, hurl, False, after(False), hit=1.30, throws=0.74)
    m.clip("death", 4.6, death, False, after(False, floor=0.06), fades=[3.2, 4.5])
