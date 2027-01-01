"""How the Sporecaller moves: an old man who shuffles on his staff, and is no longer old when he calls. For the storm he plants the
staff, throws up his arms, and the cap opens over him like a sail and shakes its spores out. To turn a foe's strength against him
he reaches out, closes the fist, and tears it back."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave
from plants_moves import reach

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    HOLD, FREE = rest["staff"], rest["hand.L"]

    def trail(loop, wind=(0, 0, 0), loose=1.0, censer=True):
        def after(poses, seconds):
            if censer:
                hang(poses, seconds, [("censer", rest["censer"] + Vector((0, 0, -0.24)))], loop, stiff=6, damp=1.3, weight=11, wind=wind, limit=100)
            hang(poses, seconds, [("beard", rest["beard"] + Vector((0.07, 0, -0.38)))], loop, stiff=45, damp=5, weight=7, wind=wind, limit=60)
            hang(poses, seconds, [(f"stole.{s}", rest[f"stole.{s}"] + Vector((0.12, 0, -0.57))) for _, s in SIDES], loop, stiff=40, damp=5, weight=8, wind=wind, limit=60)
            hang(poses, seconds, [("hem", Vector((0, 0, 0.02)))], loop, stiff=150, damp=8, weight=0, wind=wind, limit=22)
        return after

    def hand(p, s, at, pole=None):
        q = 1 if s == "L" else -1
        R, P = p.world("bust")
        t = P + R @ (Vector(at) - rest["bust"])
        reach(p, f"arm.{s}", f"fore.{s}", f"hand.{s}", t, R @ Vector(pole or (-0.4, q * 1.0, -0.5)))

    def staff(p, ground=None, at=HOLD, x=0, y=0, z=0):
        """ground: where its foot stands on the earth; the fist goes with it. Else it is carried, at a place of the breast."""
        if ground is None:
            at = Vector(at)
            p.move("staff", *(at - HOLD))
            p.turn("staff", x=x, y=y, z=z)
            hand(p, "R", at)
            return
        lean = turn(x=x, y=y, z=z)
        foot = Vector((rest["staff"].x + ground[0], rest["staff"].y + ground[1], ground[2] if len(ground) > 2 else 0.0))
        place = foot + lean @ Vector((0, 0, HOLD.z))
        p.put("staff", place, lean)
        R, P = p.world("bust")
        hand(p, "R", rest["bust"] + R.transposed() @ (place - P))

    def foot(p, s, x=0, y=0, z=0, pitch=0):
        p.move(f"foot.{s}", x, y, z)
        p.turn(f"foot.{s}", y=pitch)

    def idle(p, t):
        b = wave(t, 2)
        nod = ease(t, (0.30, 0), (0.42, 1), (0.52, 1), (0.545, -0.35, "out"), (0.60, 0))      # he dozes off, and starts up
        look = ease(t, (0.56, 0), (0.62, 1), (0.70, 1), (0.78, -1), (0.88, -1), (0.96, 0))
        p.move("hips", 0.006 * wave(t, 1), 0.010 * wave(t, 1, 0.2), -0.008 - 0.010 * b - 0.020 * nod)
        p.turn("hips", x=1.5 * wave(t, 1, 0.2), y=1.0 * b)
        p.turn("bust", y=2 + 1.5 * b + 9 * nod, z=look * 5)
        p.turn("head", y=1.5 * b + 20 * nod, z=look * 24)
        p.turn("cap", y=3 * wave(t, 2, -0.10) + 6 * nod, x=2.5 * wave(t, 1, 0.1))
        k = 1 + 0.018 * wave(t, 2, -0.1)
        p.size("cap", (k, k, 2 - k))
        staff(p, (0.0, 0.0), y=2 * wave(t, 1), x=1.5 * wave(t, 1, 0.3))
        hand(p, "L", FREE + Vector((0.01, 0.01 * b, 0.015 * b - 0.05 * nod)))

    stride = 0.92

    def walk(p, t):
        """He sets the staff, and draws one foot and then the other after it, rolling from side to side."""
        sway = math.sin(2 * math.pi * (t + 0.02))
        p.move("hips", 0.018 * math.sin(4 * math.pi * t), 0.030 * sway, 0.004 + 0.018 * abs(math.cos(2 * math.pi * t)))
        p.turn("hips", x=6.5 * sway, y=5 + 2 * math.cos(4 * math.pi * t), z=7 * math.cos(2 * math.pi * t))
        p.turn("bust", x=-3.5 * sway, y=7, z=-8 * math.cos(2 * math.pi * t))
        p.turn("head", x=-3 * sway, y=-7)
        p.turn("cap", x=-7 * math.sin(2 * math.pi * (t - 0.06)), y=4 * math.cos(4 * math.pi * (t - 0.12)))
        for q, s, ph in ((1, "L", 0.0), (-1, "R", 0.5)):
            u = (t + ph) % 1.0
            half = stride * 0.5 / 2
            if u < 0.5:
                foot(p, s, half - 2 * half * u / 0.5, 0, 0, ease(u, (0.38, 0), (0.5, 18)))
            else:
                k = (u - 0.5) / 0.5
                foot(p, s, -half + 2 * half * k * k * (3 - 2 * k), 0, 0.075 * math.sin(math.pi * k), ease(k, (0, 18), (0.6, -14), (1, 0)))
        # the staff stands while his left foot does
        u = (t + 0.06) % 1.0
        half = stride * 0.56 / 2
        if u < 0.56:
            x, z = half - 2 * half * u / 0.56, 0.0
        else:
            k = (u - 0.56) / 0.44
            x, z = -half + 2 * half * k * k * (3 - 2 * k), 0.10 * math.sin(math.pi * k)
        staff(p, (x * 0.8 + 0.05, 0.0, z), y=-16 * x / half * 0.9)
        hand(p, "L", FREE + Vector((0.02 - 0.05 * math.cos(2 * math.pi * t), 0.0, 0.02 * sway)))

    HIT = 0.30

    def attack(p, t):
        """He flings the censer out on its thread, and a puff flies from it."""
        s = t * 1.0
        back, go = ease(s, (0, 0), (0.18, 1), (HIT - 0.02, 0, "in")), ease(s, (0.18, 0), (HIT, 1, "in"), (0.42, 0.9), (0.85, 0))
        p.move("hips", -0.03 * back + 0.05 * go, 0, -0.01 - 0.02 * go)
        p.turn("hips", y=-3 * back + 5 * go)
        p.turn("bust", y=-10 * back + 14 * go, z=-16 * back + 15 * go)
        p.turn("head", y=5 * back - 9 * go, z=12 * back - 11 * go)
        p.turn("cap", y=-5 * back + 8 * settle(s, HIT, 1, 3.5, 6))
        staff(p, None, HOLD + Vector((-0.07 * back + 0.10 * go, 0.02 * go, 0.05 * back + 0.07 * go)), y=-24 * back + 34 * go, x=6 * back)
        p.turn("censer", y=30 * back - 84 * ease(s, (0.20, 0), (HIT, 1, "in"), (0.40, 0.95), (0.62, -0.35), (0.80, 0.15), (1.0, 0)))
        hand(p, "L", FREE + Vector((-0.06 * go, 0.02, 0.06 * back - 0.02 * go)))

    STORM = 0.45

    def storm(p, t):
        """Both arms up: the cap opens, its gills blaze, it shakes, and bows as the spores are gone."""
        s = t * 1.5
        crouch = ease(s, (0, 0), (0.24, 1), (STORM, 0, "in"))
        up = ease(s, (0.22, 0), (STORM, 1, "out"), (1.00, 1), (1.40, 0))
        shake = math.sin(2 * math.pi * 9 * s) * ease(s, (STORM - 0.05, 0), (STORM, 1), (0.95, 0.5), (1.05, 0))
        p.move("hips", 0, 0, -0.085 * crouch + 0.055 * up)
        p.turn("hips", y=5 * crouch - 4 * up, z=5 * shake)
        p.turn("bust", y=17 * crouch - 13 * up, x=2.5 * shake)
        p.turn("head", y=15 * crouch - 13 * up)
        p.turn("cap", y=8 * crouch - 6 * up, z=12 * shake, x=5 * shake)
        k = 1 - 0.14 * crouch + 0.24 * up + 0.04 * shake
        p.size("cap", (k, k, 1 + 0.16 * crouch - 0.20 * up))
        p.size("gills", (1, 1, 1 + 0.9 * up))
        p.move("cap", 0, 0, -0.02 * crouch + 0.07 * up)
        p.size("veil", 1 + 0.20 * up)
        staff(p, None, HOLD + Vector((-0.06 * crouch - 0.08 * up, 0.04 * crouch - 0.10 * up, -0.05 * crouch + 0.36 * up)), y=10 * crouch - 14 * up, x=14 * up)
        hand(p, "L", FREE + Vector((-0.04 * crouch - 0.16 * up, -0.12 * crouch + 0.12 * up, -0.02 * crouch + 0.50 * up)), (-0.6, 1.0, 0.1))

    def backfire(p, t):
        """The open hand goes out, closes, and is torn back; he sways after it."""
        s = t * 1.1
        out = ease(s, (0, 0), (0.20, 1, "out"), (0.34, 1.05), (0.42, -0.7, "in"), (0.62, -0.5), (1.05, 0))
        o, b = max(out, 0), max(-out, 0) / 0.7
        grip = ease(s, (0.20, 0), (0.33, 1), (0.60, 1), (0.9, 0))
        p.move("hips", 0.05 * o - 0.07 * b, 0, -0.03 * b)
        p.turn("hips", y=4 * o - 6 * b, z=-6 * o + 8 * b)
        p.turn("bust", y=10 * o - 15 * b, z=-26 * o + 30 * b)
        p.turn("head", y=-7 * o + 10 * b, z=24 * o - 26 * b)
        p.turn("cap", y=7 * settle(s, 0.42, 1, 3, 5), x=4 * grip * math.sin(s * 40) * (s < 0.42))
        k = 1 - 0.10 * grip
        p.size("cap", (k, k, 1 + 0.10 * grip))
        hand(p, "L", FREE + Vector((0.13 * o - 0.20 * b, -0.10 * o + 0.06 * b, 0.20 * o + 0.10 * b)))
        staff(p, (0.0, 0.0), y=3 * o - 9 * b)

    def grow(p, t):
        """A button of a mushroom pushes up, the veil tears, and the cap spreads over an old man who yawns."""
        rise = ease(t, (0.05, 0), (0.50, 0.85), (0.66, 1.06), (0.78, 1))
        cap = ease(t, (0.45, 0), (0.72, 1.16), (0.84, 1))
        arm = ease(t, (0.58, 0), (0.80, 1.05), (0.90, 1))
        shake = math.sin(2 * math.pi * 11 * t) * ease(t, (0.82, 0), (0.86, 1), (0.96, 0))
        p.move("hips", 0, 0, -0.34 * (1 - rise))
        k = 0.62 + 0.38 * min(rise, 1)
        p.size("hips", (k + 0.12 * (1 - rise), k + 0.12 * (1 - rise), k))
        p.turn("bust", y=10 * (1 - arm) - 8 * math.sin(math.pi * ease(t, (0.66, 0), (0.90, 1))))
        p.turn("head", y=16 * (1 - cap))
        p.turn("cap", y=20 * (1 - cap), x=6 * shake, z=8 * shake)
        c = 0.42 + 0.58 * cap
        p.size("cap", (c, c, 1 + 0.5 * (1 - min(cap, 1))))
        p.size("veil", 0.5 + 0.5 * min(cap, 1.05))
        for q, s in SIDES:
            foot(p, s, -0.10 * (1 - rise), -q * 0.08 * (1 - rise), -0.03 * (1 - rise))
            p.size(f"foot.{s}", 0.4 + 0.6 * min(rise, 1))
        staff(p, None, HOLD + Vector((-0.12 * (1 - arm), 0.22 * (1 - arm), 0.0)), y=-10 * (1 - arm))
        k = max(0.05, arm)
        p.size("staff", k)
        hand(p, "L", FREE + Vector((-0.14 * (1 - arm), -0.22 * (1 - arm), 0.02)))

    def sink(p, k, y=0.0):
        for q, s in SIDES:
            foot(p, s, 0.05 * k, q * 0.05 * k, 0)

    def wither(p, t):
        """He sinks down along his staff, bows, and the cap comes down over him like a lid."""
        s = t * 2.3
        reel = ease(s, (0, 0), (0.25, 1, "out"), (0.7, 0))
        down = ease(s, (0.25, 0), (1.15, 1))
        lid = ease(s, (0.95, 0), (1.55, 1, "in"))
        jolt = settle(s, 1.55, 1, 3.5, 6)
        p.move("hips", -0.05 * reel, 0.03 * down, -0.24 * down)
        p.size("hips", (1 + 0.16 * down, 1 + 0.16 * down, 1 - 0.34 * down))
        p.turn("hips", y=-9 * reel + 5 * down, x=5 * down)
        p.turn("bust", y=-10 * reel + 22 * down)
        p.turn("head", y=-10 * reel + 20 * down + 14 * lid, x=6 * lid)
        p.turn("cap", y=16 * lid + 4 * jolt, x=8 * lid)
        p.move("cap", 0.04 * lid, 0, -0.10 * lid)
        p.size("cap", (1 + 0.10 * lid, 1 + 0.10 * lid, 1 - 0.28 * lid))
        sink(p, down)
        fall = ease(s, (1.0, 0), (1.55, 1, "in"))
        staff(p, (0.0, 0.0), x=-82 * fall + 3 * jolt, y=6 * reel)
        hand(p, "L", FREE + Vector((-0.04 * reel, -0.10 * down, 0.10 * reel - 0.04 * down)))

    torn = {}

    def shatter(p, t):
        """The cap sails off like a hat in the wind."""
        s = t * 1.7
        g = min(s / 0.5, 1)
        far = ease(s, (0, 0), (0.5, 1, "line"), (0.8, 1.15, "out"))
        jolt = settle(s, 0.5, 1, 5, 8)
        p.move("hips", -0.42 * far, 0.06 * far, 0.36 * 4 * g * (1 - g) - 0.20 * g * g + 0.02 * max(jolt, 0))
        p.turn("hips", y=-88 * ease(s, (0, 0), (0.48, 1, "line")) + 4 * jolt, z=18 * far)
        p.turn("bust", y=-10 * math.sin(math.pi * g))
        p.turn("head", y=-16 * math.sin(math.pi * g), z=20 * g)
        p.turn("arm.L", x=60 * g, y=-30 * g)
        p.turn("arm.R", x=-70 * g, y=-20 * g)
        for q, side in SIDES:
            p.move(f"foot.{side}", -0.42 * far + 0.28 * g, q * 0.06 * g, 0.36 * 4 * g * (1 - g) + 0.16 * g)
            p.turn(f"foot.{side}", y=-80 * g)
        tear(p, s, torn, [("cap", (-0.5, 1.5, 5.2), (160, 60, 260), 0.10, turn(x=14, y=30, z=40)), ("staff", (1.4, -1.2, 3.6), (300, 200, 60), 0.05, turn(x=-88, z=30)), ("veil", (-1.3, -1.0, 2.2), (90, 120, 200), 0.06, turn(y=10))])

    def burn(p, t):
        """He beats at his robe, whirls once, and folds up under a cap that shrivels."""
        s = t * 2.2
        fire = ease(s, (0, 0), (0.12, 1), (1.0, 0.8), (1.35, 0))
        beat = math.sin(2 * math.pi * 3.2 * s) * fire
        spin = ease(s, (0.25, 0), (1.15, 400))
        down = ease(s, (0.90, 0), (1.45, 1, "in"))
        late = ease(s, (0.4, 0), (2.0, 1))
        p.move("hips", 0.07 * math.sin(math.radians(spin)) * fire, 0.07 * math.cos(math.radians(spin)) * fire, 0.03 * abs(beat) - 0.20 * down)
        p.r["hips"] = Matrix.Rotation(math.radians(spin), 3, "Z") @ p.r["hips"]
        p.turn("hips", x=52 * down)
        p.size("hips", (1, 1, 1 - 0.20 * down))
        p.turn("bust", y=12 * beat + 18 * down, x=8 * math.sin(s * 13) * fire)
        p.turn("head", y=-16 * fire + 18 * down, z=16 * math.sin(s * 11) * fire)
        p.turn("cap", y=10 * math.sin(s * 17) * fire, x=8 * math.cos(s * 15) * fire)
        c = 1 - 0.42 * late
        p.size("cap", (c, c, 1 - 0.15 * late))
        hand(p, "L", FREE + Vector((-0.06 * fire, -0.12 * fire, 0.10 * beat - 0.10 * fire)))
        drop = ease(s, (0.10, 0), (0.55, 1, "in"))
        staff(p, None, HOLD + Vector((-0.02 * fire, 0.02, -0.10 * beat)), x=-20 * fire - 30 * down)
        for q, side in SIDES:
            a = math.radians(spin)
            r = rest[f"foot.{side}"]
            p.move(f"foot.{side}", r.x * math.cos(a) - r.y * math.sin(a) - r.x, r.x * math.sin(a) + r.y * math.cos(a) - r.y, 0.06 * max(0, q * beat))
            p.turn(f"foot.{side}", z=spin)

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 7.0, idle, True, trail(True))
    m.clip("walk", 0.6667, walk, True, trail(True, (-2, 0, 0)))
    m.clip("attack", 1.0, attack, False, trail(False, censer=False), hit=HIT)
    m.clip("storm", 1.5, storm, False, trail(False), hit=STORM, upper="bust")
    m.clip("backfire", 1.1, backfire, False, trail(False), hit=0.42, upper="bust")
    m.clip("grow", 3.6, grow, False, trail(False))
    m.clip("death", 2.3, wither, False, trail(False), fades=[0.6, 2.0])
    m.clip("death2", 1.7, shatter, False)
    m.clip("death3", 2.2, burn, False, trail(False))
