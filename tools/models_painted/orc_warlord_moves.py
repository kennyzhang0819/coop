"""How the Hex Warlord moves: he does not hurry, his lights do. The wheel turns by itself and stops for nobody but him."""
from blight_moves import *


def clips(m):
    import orc_warlord as W
    rig = Rig(m)
    rest = rig.rest
    stand = {"L": (0.08, 0.31, 0, 0, 12), "R": (-0.18, -0.31, 0, 0, -22)}

    def arm(p, s, at, pole=(-0.8, 0.7, -0.1)):
        q = 1 if s == "L" else -1
        rig.arm(p, s, at, (pole[0], pole[1] * q, pole[2]))

    def low(p, s, b=0.0):
        """Where a hand hangs when it has nothing to do."""
        q = 1 if s == "L" else -1
        return p.point("chest", rest[f"arm.{s}"] + Vector((0.30, q * 0.36, -0.86 + b)))

    def after(loop, wind=(0, 0, 0), lights=10, cape=14):
        def do(poses, seconds):
            hang(poses, seconds, [("cape1", rest["cape2"]), ("cape2", rest["cape3"]), ("cape3", rest["cape3"] + Vector((-0.10, 0, -0.62)))], loop, stiff=cape, damp=4.2, weight=7, wind=wind, limit=48, floor=0.06)
            for b, dx in (("flap", 0.08), ("side.L", 0.0), ("side.R", 0.0)):
                hang(poses, seconds, [(b, rest[b] + Vector((dx, 0.10 * (b == "side.L") - 0.10 * (b == "side.R"), -0.85)))], loop, stiff=36, damp=5, weight=8, wind=wind, limit=50, floor=0.05)
            for i in range(6):
                b = f"light{i + 1}"
                hang(poses, seconds, [(b, rest[b] + Vector((0, 0, -W.LONG)))], loop, stiff=lights, damp=2.6, weight=14, wind=wind, limit=80)
        return do

    def idle(p, t):
        """Plays on his lights like on strings: the fingers never rest, one hand lifts, somewhere a dead man moves. Once he stops, and
        looks at you."""
        b = wave(t, 2)
        s = wave(t, 1, 0.1)
        lift = ease(t, (0.05, 0), (0.18, 1), (0.40, 1), (0.52, 0))
        other = ease(t, (0.34, 0), (0.46, 1), (0.60, 1), (0.70, 0))
        stare = ease(t, (0.70, 0), (0.74, 1, "out"), (0.90, 1), (0.98, 0))
        p.move("hips", 0, 0.025 * s, -0.045 - 0.008 * b)
        p.turn("hips", x=1.5 * s, y=1, z=4 * wave(t, 1, 0.3))
        p.turn("chest", x=-2 * s, y=4 - 1.8 * b + 5 * stare, z=6 * (lift - other))
        p.turn("head", x=-5 * (lift - other), y=2 + 1.5 * b + 9 * stare, z=14 * (lift - other))
        p.turn("jaw", y=3 + 3 * b + 9 * stare)
        p.turn("wheel", z=360 * t)
        p.turn("hold", y=1.2 * b)
        rig.feet(p, stand)
        for sd, q, k in (("L", 1, lift), ("R", -1, other)):
            up = p.point("chest", rest[f"arm.{sd}"] + Vector((0.58, q * 0.16, -0.06 + 0.05 * noisy(t, 4 + q, (3, 5, 7)))))
            arm(p, sd, low(p, sd, 0.02 * b).lerp(up, k))
            p.turn(f"hand.{sd}", y=-16 * k + 5 * noisy(t, 2 + q, (4, 6, 9)))
            p.turn(f"fingers.{sd}", y=10 + (10 + 14 * k) * noisy(t, 7 + q, (5, 8, 13)), z=6 * noisy(t, 1 + q, (6, 11, 4)))

    stride, ground = 2.1, 0.60

    def walk(p, t):
        """A procession of one: long even steps, the head as if carried, the cape a breath behind."""
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        p.move("hips", 0.02 * c(0.1, 2), 0.045 * c(0.29), -0.10 - 0.032 * c(0.11, 2))
        p.turn("hips", x=-4 * c(0.3), y=5, z=-8 * c(0.0))
        p.turn("chest", x=4.5 * c(0.34), y=3 + 1.6 * c(0.2, 2), z=9 * c(0.07))
        p.turn("head", x=-1 * c(0.34), y=-4 - 1.6 * c(0.24, 2), z=-2 * c(0.07))
        p.turn("jaw", y=4 + 2 * c(0.3, 2))
        p.turn("hold", x=-2.5 * c(0.40), y=2.0 * c(0.30, 2))
        for s, off in (("L", 0.0), ("R", 0.5)):
            q = 1 if s == "L" else -1
            x, z, a = stride_foot(t + off, stride, ground, 0.60, 0.20, -14, 34)
            rig.feet(p, {s: (x - 0.10, q * 0.26, z, a, q * 6)}, (1, 0.25, 0.1))
            sw = c(0.5 + off - 0.03)
            arm(p, s, p.point("chest", rest[f"arm.{s}"] + Vector((0.20 + 0.28 * sw, q * 0.34, -0.84 + 0.08 * abs(sw)))))
            p.turn(f"hand.{s}", y=-8 * sw)
            p.turn(f"fingers.{s}", y=12 + 6 * sw)

    def attack(p, t):
        """He has one in his hand already: it goes off over his shoulder, hand first. Then the wheel turns on by one, and he takes the
        next out of its place."""
        s = t * 1.5
        H = 0.22
        cock = ease(s, (0, 1), (0.07, 1.06), (H, 0, "in"), (1.02, 0), (1.34, 1))
        hit = ease(s, (0.06, 0), (H, 1, "in"), (0.42, 0.95), (0.95, 0))
        jar = settle(s, H, 1, 4, 6)
        stp = ease(s, (0.0, 0.35), (0.20, 1), (0.60, 1), (1.0, 0), (1.34, 0.35))
        p.move("hips", -0.10 * cock + 0.20 * hit, 0, -0.06 - 0.07 * hit - 0.01 * jar)
        p.turn("hips", y=1 - 3 * cock + 6 * hit, z=-12 * cock + 14 * hit)
        p.turn("chest", x=5 * cock - 5 * hit, y=4 - 9 * cock + 15 * hit + 2 * jar, z=-22 * cock + 26 * hit)
        p.turn("head", y=2 + 5 * cock - 9 * hit, z=24 * cock - 26 * hit)
        p.turn("jaw", y=3 + 10 * cock + 20 * hit * (s < 0.8))
        p.turn("hold", y=-3 * cock + 4 * hit + 1.5 * jar)
        rig.feet(p, {"L": (0.08 + 0.26 * stp, 0.31, 0.10 * math.sin(math.pi * min(max((s - 0.60) / 0.40, 0), 1)), 0, 12), "R": (-0.18, -0.31, 0, 18 * hit, -26)}, (1, 0.25, 0.1))
        p.turn("wheel", z=60 * ease(s, (0.34, 0), (0.86, 1.06), (1.0, 1)))
        # the light he throws is the one at his right temple: number six at the beginning, number five when the wheel has turned on
        up = p.world("wheel")
        place = lambda i, k: up[1] + up[0] @ (Vector(W.at_rim(i)) - rest["wheel"]) + Vector((0, 0, -W.LONG * k))
        back = p.point("chest", rest["arm.R"] + Vector((0.16, -0.30, 0.58)))
        take = place(4, 0.9).lerp(back, ease(s, (1.20, 0), (1.44, 1)))
        out = p.point("chest", rest["arm.R"] + Vector((0.92, 0.10, 0.10)))
        rest_ = low(p, "R")
        if s < H:
            at = back.lerp(out, hit) + Vector((0, 0, 0.22)) * math.sin(math.pi * hit)
        elif s < 0.95:
            at = out.lerp(rest_, ease(s, (0.40, 0), (0.95, 1)))
        else:
            at = rest_.lerp(take, ease(s, (0.95, 0), (1.20, 1)))
        arm(p, "R", at, (-0.5, 1.0, -0.1 + 0.3 * cock))
        p.turn("hand.R", y=-26 * cock + 22 * hit)
        p.turn("fingers.R", y=38 * cock - 30 * hit)
        arm(p, "L", low(p, "L").lerp(p.point("chest", rest["arm.L"] + Vector((0.70, 0.22, -0.06))), max(cock, 0) * 0.9) + Vector((-0.24, 0.10, 0.10)) * hit)
        p.turn("fingers.L", y=8 - 12 * cock)
        gone = ease(s, (0, 0.01), (0.55, 0.01), (0.90, 0.9), (1.0, 1.12, "out"), (1.12, 1))
        p.size("light6", gone)
        p.size("light5", ease(s, (0, 1), (1.18, 1), (1.22, 0.01)))

    def cast(p, t):
        """The hex: both arms rise, the wheel lifts off and whirls, the lights fly out flat and blaze; then he tears it all down."""
        s = t * 1.9
        H = 0.28                                                                       # the storm strikes from the first moment: his arms are down when its spikes stand
        up = ease(s, (0, 0), (0.17, 1, "out"), (H - 0.06, 1.05), (H + 0.08, 0, "in"))
        down = ease(s, (H - 0.05, 0), (H + 0.09, 1, "in"), (1.05, 0.9), (1.70, 0))
        jar = settle(s, H + 0.09, 1, 4, 5)
        whirl = ease(s, (0.0, 0), (0.34, 0.40, "in"), (1.60, 1, "out"))
        fling = ease(s, (0.04, 0), (0.26, 1), (0.80, 1), (1.45, 0))
        p.move("hips", -0.04 * up + 0.06 * down, 0, -0.05 + 0.06 * up - 0.20 * down - 0.02 * jar)
        p.turn("hips", y=1 - 4 * up + 7 * down)
        p.turn("chest", y=4 - 15 * up + 20 * down + 2 * jar)
        p.turn("head", y=2 - 20 * up + 4 * down + 4 * jar)
        p.turn("jaw", y=4 + 26 * up + 12 * down)
        p.move("wheel", 0.0, 0, 0.42 * up + 0.10 * fling - 0.10 * down)
        p.turn("wheel", z=720 * whirl)
        rig.feet(p, stand, (1, 0.4, 0.1))
        for sd, q in (("L", 1), ("R", -1)):
            hi = p.point("chest", rest[f"arm.{sd}"] + Vector((0.20, q * 0.52, 0.84)))
            dn = p.point("chest", rest[f"arm.{sd}"] + Vector((0.62, q * 0.20, -0.62)))
            side = Vector((0.30, q * 0.45, 0.0)) * (math.sin(math.pi * min(s / 0.17, 1)) * (s < 0.17) + math.sin(math.pi * min(max(down, 0), 1)) * (H - 0.05 < s < H + 0.09))
            arm(p, sd, low(p, sd).lerp(hi, min(up, 1)).lerp(dn, down) + side, (-0.7, 0.9, -0.2))
            p.turn(f"hand.{sd}", y=-34 * up + 26 * down)
            p.turn(f"fingers.{sd}", y=-18 * up + 46 * down + 6 * up * math.sin(s * 40 + q))
        for i in range(6):
            p.size(f"light{i + 1}", 1 + 0.55 * fling + 0.25 * max(jar, 0))

    def flung(poses, seconds):
        after(False, lights=18)(poses, seconds)
        n = len(poses) - 1
        for k, p in enumerate(poses):                                                  # whirled, they stand out from the wheel
            s = k / n * seconds
            out = ease(s, (0.05, 0), (0.28, 1), (0.85, 1), (1.45, 0))
            for i in range(6):
                a = math.radians(30 + 60 * i)
                axis = Vector((-math.sin(a), math.cos(a), 0))
                p.r[f"light{i + 1}"] = Matrix.Rotation(-math.radians(72 * out), 3, axis) @ p.r[f"light{i + 1}"].to_quaternion().slerp(Quaternion(), out).to_matrix()

    def wheel_falls(p, s, when, where, flat=0.10):
        """The crown comes off, strikes the ground on its edge and rings itself out like a coin."""
        if s <= when:
            wheel_falls.at, wheel_falls.R = p.world("wheel")[1].copy(), p.world("wheel")[0].copy()
            return
        k = ease(s, (when, 0), (when + 0.34, 1, "in"))
        spin = s - when - 0.34
        tilt = 46 * math.sin(math.pi * 0.5 * k) if spin < 0 else 46 * math.exp(-spin * 3.4)
        way = 7 * s if spin < 0 else 7 * (when + 0.34) + 24 * (1 - math.exp(-spin * 1.6))
        axis = Vector((math.cos(way), math.sin(way), 0))
        at = wheel_falls.at.lerp(Vector(where), ease(s, (when, 0), (when + 0.5, 1)))
        at.z = wheel_falls.at.z + (flat + W.RIM * math.sin(math.radians(tilt)) - wheel_falls.at.z) * k
        p.put("wheel", at, Matrix.Rotation(math.radians(tilt), 3, axis) @ wheel_falls.R)

    def lights_out(p, s, start, each=0.09):
        for i in range(6):
            a = start + each * ((i * 5) % 6)
            p.size(f"light{i + 1}", ease(s, (a - 0.04, 1), (a, 1.35), (a + 0.05, 0.30), (a + 0.4, 0.25)))

    def lie(poses, seconds):
        """Lights that lie about, each where the wheel drops it."""
        hang(poses, seconds, [("cape1", rest["cape2"]), ("cape2", rest["cape3"]), ("cape3", rest["cape3"] + Vector((-0.10, 0, -0.62)))], False, stiff=70, damp=17, weight=3, limit=40, floor=0.06)
        for b in ("flap", "side.L", "side.R"):
            hang(poses, seconds, [(b, rest[b] + Vector((0.03, 0, -0.85)))], False, stiff=36, damp=5, weight=8, limit=60, floor=0.05)
        for i in range(6):
            b = f"light{i + 1}"
            hang(poses, seconds, [(b, rest[b] + Vector((0, 0, -W.LONG)))], False, stiff=10, damp=3, weight=14, limit=100, floor=0.06)

    def topple(p, t):
        """His lights go out one by one; with each something of him lets go: an arm, the other, the knees. Last the crown falls."""
        s = t * 2.8
        lights_out(p, s, 0.10, 0.13)
        a1, a2 = ease(s, (0.20, 0), (0.50, 1, "in")), ease(s, (0.46, 0), (0.76, 1, "in"))
        a = ease(s, (0.74, 0), (1.12, 1, "in"))
        b = ease(s, (1.50, 0), (2.05, 1, "in"))
        j1, j2 = settle(s, 1.12, 1, 3.4, 6), settle(s, 2.05, 1, 3.2, 6)
        p.move("hips", -0.03 + 0.05 * a + 0.50 * b, 0.05 * b, -0.05 - 0.52 * a - 0.42 * b - 0.03 * j1 + 0.02 * max(j2, 0))
        p.turn("hips", x=3 * (a1 - a2) - 5 * b, y=1 + 4 * a + 74 * b - 2 * j2, z=5 * b)
        p.turn("chest", x=9 * (a2 - a1) * (1 - a), y=4 + 13 * a - 10 * b + 5 * j1 - 2 * j2, z=8 * (a1 - a2))
        p.turn("head", y=2 + 22 * a - 50 * b + 8 * j1 + 5 * j2, x=10 * a1 - 8 * a2, z=18 * b)
        p.turn("jaw", y=4 + 20 * a)
        for q, side, k in ((1, "L", a1), (-1, "R", a2)):
            x0 = stand[side][0]
            if b <= 0:
                foot = Vector((x0 - 0.52 * a, q * 0.31, rest[f"foot.{side}"].z + 0.02 * a))
                p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", foot, (1, 0.3 * q, 0.1))
                p.to(f"foot.{side}", turn(y=64 * a, z=q * 12))
                topple.keep = getattr(topple, "keep", {})
                topple.keep[side] = [p.world(f"{n}.{side}")[0].to_quaternion() for n in ("thigh", "shin", "foot")]
            else:
                for n, r, y in zip(("thigh", "shin", "foot"), topple.keep[side], (82, 94, 116)):
                    p.to(f"{n}.{side}", r.slerp(turn(y=y + 4 * q, z=9 * q).to_quaternion(), b).to_matrix())
            dead = p.point("chest", rest[f"arm.{side}"]) + Vector((0.10, q * 0.10, -1.02))
            hover = p.point("chest", rest[f"arm.{side}"] + Vector((0.46, q * 0.36, -0.36)))
            at = low(p, side).lerp(hover, ease(s, (0, 0), (0.18, 1))).lerp(dead, k)
            out = Vector((1.35 - 0.3 * (q > 0), q * 0.72, 0.16))
            at = at.lerp(out, b)
            at.z = max(at.z, 0.14)
            arm(p, side, at, (-0.6, 0.9, 0.4 * b))
            p.turn(f"hand.{side}", y=30 * k * (1 - b))
        p.turn("cape1", y=-16 * b)
        p.turn("cape2", y=-8 * b)
        wheel_falls(p, s, 1.30, (0.75, 0.0, 0.0))

    def burst(p, t):
        """Blown apart: the crown goes up like a plate, the head after it, both arms to the sides; the cape falls over what is left."""
        s = t * 2.0
        k = ease(s, (0, 0), (0.62, 1))
        over = ease(s, (0, 0), (0.62, 1, "line"))
        j = settle(s, 0.62, 1, 4, 8)
        p.move("hips", -0.75 * k, 0.1 * k, -0.05 + 0.25 * math.sin(math.pi * over) - 1.02 * ease(s, (0.12, 0), (0.62, 1, "in")) + 0.03 * max(j, 0))
        p.turn("hips", x=8 * over, y=-84 * over - 2 * j, z=16 * over)
        p.turn("chest", y=-18 * math.sin(math.pi * over), z=10 * over)
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{sd}", x=q * 14 * over, y=-44 * math.sin(math.pi * over) - 6 * q * over)
            p.turn(f"shin.{sd}", y=44 * math.sin(math.pi * over) + 12 * over)
        if s <= 0.034:
            burst.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in ("head", "arm.L", "arm.R", "wheel")}
        for b, v, spin, fl, end in (("head", (0.9, 0.6, 4.4), (120, -330, 60), 0.26, turn(x=96, z=30)), ("arm.L", (0.3, 2.3, 3.0), (200, 160, 80), 0.20, turn(x=-62, z=40)), ("arm.R", (0.6, -2.2, 3.3), (-220, 200, -60), 0.20, turn(x=62, z=-50)),
                                    ("wheel", (-0.5, 0.9, 5.2), (150, 210, 120), 0.10, Matrix.Identity(3))):
            at, R = burst.at[b]
            fly(p, b, s, 0.034, at, v, spin, fl, 9.0, R, end)
        for i in range(6):
            p.size(f"light{i + 1}", ease(s, (0, 1), (0.05, 1.5), (0.5 + 0.1 * i, 0.9), (0.9 + 0.1 * i, 0.25)))

    def burn(p, t):
        """Burnt: he reaches for his lights, one after the other, as if they could help; then folds up under the wheel, which comes
        down round him."""
        s = t * 2.6
        mad = ease(s, (0, 0), (0.2, 1), (1.0, 1), (1.5, 0))
        a = ease(s, (0.95, 0), (1.55, 1, "in"))
        b = ease(s, (1.55, 0), (2.1, 1))
        j = settle(s, 1.55, 1, 3.4, 6)
        sway = math.sin(s * 7.5) * mad
        p.move("hips", -0.08 * a, 0.08 * sway, -0.05 - 0.56 * a - 0.10 * b - 0.03 * j)
        p.turn("hips", x=4 * sway, y=1 + 6 * a + 10 * b, z=14 * math.sin(s * 4.2) * mad)
        p.turn("chest", x=6 * sway, y=4 - 14 * mad + 26 * a + 24 * b + 3 * j, z=22 * math.sin(s * 5.1 + 0.5) * mad)
        p.turn("head", y=2 - 26 * mad + 18 * a + 22 * b + 4 * j, z=22 * math.sin(s * 8.3) * mad)
        p.turn("jaw", y=6 + 26 * mad)
        p.turn("hold", x=6 * math.sin(s * 9) * mad)
        for q, side in ((1, "L"), (-1, "R")):
            x0 = stand[side][0]
            p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", (x0 - 0.52 * a, q * 0.31, rest[f"foot.{side}"].z + 0.02 * a + 0.08 * max(0, math.sin(s * 7.5 + 1.6 * q)) * mad * (1 - a)), (1, 0.3 * q, 0.1))
            p.to(f"foot.{side}", turn(y=64 * a, z=q * 12))
            grab = 0.5 + 0.5 * math.sin(s * 9 + 1.57 * q)
            hi = p.point("chest", rest[f"arm.{side}"] + Vector((0.46, q * (0.06 + 0.2 * grab), 0.20 + 0.42 * grab)))
            fold = p.point("chest", rest[f"arm.{side}"] + Vector((0.44, -q * 0.34, -0.32)))
            at = low(p, side).lerp(hi, mad).lerp(fold, max(a, 0))
            at.z = max(at.z, 0.14)
            arm(p, side, at, (-0.6, 1, -0.2))
            p.turn(f"fingers.{side}", y=40 * grab * mad)
        for i in range(6):
            p.size(f"light{i + 1}", 1 + 0.4 * mad * math.sin(s * 21 + i * 2) - 0.72 * ease(s, (0.9 + 0.1 * i, 0), (1.3 + 0.1 * i, 1)))
        wheel_falls(p, s, 1.45, (0.10, 0.0, 0.0), 0.16)

    def rise(p, t):
        """The ring of lights comes up out of the ground, level and turning, and he in the middle of it with his arms crossed, as he was
        laid. He hangs there a moment; then his eyes find you and he steps down."""
        s = t * 2.7
        dz = ease(s, (0, -3.75), (0.40, -2.60, "out"), (0.60, -2.45), (1.60, 0.24), (1.90, 0.22), (2.10, 0, "in"))
        folded = ease(s, (0, 1), (1.55, 1), (2.05, 0))
        air = ease(s, (0.8, 1), (1.90, 1), (2.10, 0))
        j = settle(s, 2.10, 1, 3.4, 6)
        p.move("hips", 0, 0, -0.045 + dz - 0.05 * max(j, 0))
        p.turn("chest", y=4 - 7 * folded + 4 * j)
        p.turn("head", y=2 + 20 * ease(s, (0, 1), (1.45, 1), (1.72, -0.25), (2.1, 0)) + 4 * j)
        p.turn("jaw", y=3 + 12 * ease(s, (1.6, 0), (1.8, 1), (2.3, 0)))
        p.turn("wheel", z=360 * ease(s, (0, 0), (2.7, 1)))
        for i in range(6):
            p.size(f"light{i + 1}", 1 + 0.45 * ease(s, (0.1, 1), (1.2, 1), (2.0, 0)))
        for sd, (x, y, _, _, yaw) in stand.items():
            hip = p.world(f"thigh.{sd}")[1]
            hung = Vector((hip.x - 0.04, hip.y * 0.8, hip.z - 0.96))
            k = ease(s, (1.86, 0), (2.10, 1, "in"))
            at = hung.lerp(Vector((x, y, rest[f"foot.{sd}"].z)), k)
            rig.feet(p, {sd: (at.x, at.y, at.z - rest[f"foot.{sd}"].z, 42 * air, yaw * k)})
        for sd, q in (("L", 1), ("R", -1)):
            cross = p.point("chest", Vector((0.50 + 0.07 * (q < 0), -q * 0.20, 2.02)))
            flare = Vector((0, q * 0.50, 0.30)) * math.sin(math.pi * ease(s, (1.55, 0), (2.05, 1)))
            arm(p, sd, low(p, sd).lerp(cross, folded) + flare, (-0.3, 1, -0.5))
            p.turn(f"fingers.{sd}", y=12 + 20 * folded)

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.7}
    m.clip("idle", 7.0, idle, True, after(True, (-0.5, 0.3, 0)))
    m.clip("walk", 0.9, walk, True, after(True, (-4.0, 0, 0)))
    m.clip("attack", 1.5, attack, False, after(False), hit=0.22)
    m.clip("cast", 1.9, cast, False, flung, hit=0.50)
    m.clip("rise", 2.7, rise, False, after(False, lights=16))
    m.clip("death", 2.8, topple, False, lie)
    m.clip("death2", 2.0, burst, False, lie)
    m.clip("death3", 2.6, burn, False, lie)
