"""How the Glaive Fern moves: on her toes, low, never quite still. She throws out of a whirl and goes round with it, her cloak
standing off, and is ready when the glaive comes back. To send her shade she gathers it before her breast and pushes it out."""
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
    out = []
    for k in range(5):
        d = rest[f"frondb{k}"] - rest[f"frond{k}"]
        out.append((Vector((d.x, d.y, 0)).normalized(), d))

    def trail(loop, wind=(0, 0, 0), loose=1.0, cloak=True):
        def after(poses, seconds):
            if cloak:
                hang(poses, seconds, [(f"frond{k}", rest[f"frondb{k}"]) for k in range(5)], loop, stiff=190 / loose, damp=8, weight=0, wind=wind, limit=46)
                hang(poses, seconds, [(f"frondb{k}", rest[f"frondb{k}"] + out[k][0] * 0.2 + Vector((0, 0, -0.36))) for k in range(5)], loop, stiff=95 / loose, damp=6, weight=2, wind=wind, limit=60)
            hang(poses, seconds, [("curl", rest["curl2"])], loop, stiff=360, damp=10, weight=0, limit=20)
            hang(poses, seconds, [("curl2", rest["curl2"] + Vector((0.16, 0.06, 0.12)))], loop, stiff=170, damp=6, weight=0, limit=34)
            hang(poses, seconds, [("tab", rest["tab"] + Vector((0.14, 0, -0.44)))], loop, stiff=60, damp=6, weight=8, wind=wind, limit=60)
        return after

    def feet(p, at=None, lead=0.0):
        for q, s in SIDES:
            x, y, z, pitch = (at or {}).get(s, (0, 0, 0, 0))
            f = rest[f"foot.{s}"] + Vector((x, y, z))
            reach(p, f"leg.{s}", f"shin.{s}", f"foot.{s}", f, (1.0, 0.45 * q, 0.15))
            p.to(f"foot.{s}", turn(y=pitch, z=q * 8))

    def hand(p, s, at, pole=None, held=None):
        """A hand to a place of the breast, which turns with it."""
        q = 1 if s == "L" else -1
        R, P = p.world("chest")
        t = P + R @ (Vector(at) - rest["chest"])
        reach(p, f"arm.{s}", f"fore.{s}", f"hand.{s}", t, R @ Vector(pole or (-0.5, q * 1.0, -0.5)))

    HOLD, FREE = rest["hand.R"], rest["hand.L"]

    def hold(p, at=HOLD, x=0, y=0, z=0, size=1.0):
        """The glaive and the fist on it, both in the breast's frame; x, y, z turn it in the fist."""
        at = Vector(at)
        p.move("glaive", *(at - HOLD))
        p.turn("glaive", x=x, y=y, z=z)
        p.size("glaive", size)
        hand(p, "R", at)

    def spread(p, deg, sides=1.0, back=0.0):
        """Lifts the fronds off: degrees."""
        for k in range(5):
            d = out[k][0]
            p.r[f"frond{k}"] = Matrix.Rotation(math.radians(deg * (sides if k > 2 else 1) + (back if k == 0 else 0)), 3, Vector((d.y, -d.x, 0)) * 1.0) @ p.r[f"frond{k}"]

    def idle(p, t):
        b, s = wave(t, 3), wave(t, 3, 0.2)
        shift = ease(t, (0.05, 0), (0.18, 1), (0.48, 1), (0.60, -0.4), (0.90, -0.4), (1, 0))
        look = ease(t, (0, 0), (0.08, 18), (0.24, 18), (0.34, -14), (0.44, -14), (0.52, 0))
        # once she lets the glaive go round in her fist
        flip = ease(t, (0.58, 0), (0.64, -25), (0.78, 385), (0.84, 352), (0.90, 360))
        toss = math.sin(math.pi * ease(t, (0.62, 0), (0.80, 1)))
        p.move("hips", 0.006 * s, 0.045 * shift, -0.018 - 0.014 * b)
        p.turn("hips", x=-3.5 * shift, z=5 * shift)
        p.turn("chest", x=2 * shift, y=2.0 * b - 3 * toss, z=-4 * shift + 3 * wave(t, 1))
        p.turn("head", z=look - 2 * shift, y=-2 * b + 5 * toss, x=3 * shift)
        spread(p, 3 + 3 * b)
        hold(p, HOLD + Vector((0.02 * toss, 0.01 * b, 0.020 * b + 0.11 * toss)), x=4 * s, y=-12 * toss, z=flip + 4 * wave(t, 3, 0.1))
        hand(p, "L", FREE + Vector((0.02 * s, 0.01 * b, 0.022 * b - 0.03 * toss)))
        feet(p, {"R": (0, 0, 0.035 * max(shift, 0), 14 * max(shift, 0))})

    stride, ground = 1.70, 0.34

    def walk(p, t):
        """A run on the toes, bent forward; the glaive is carried low behind the hip, the cloak streams."""
        spots = {}
        for q, s, ph in ((1, "L", 0.0), (-1, "R", 0.5)):
            u = (t + ph) % 1.0
            half = stride * ground / 2
            if u < ground:
                k = u / ground
                spots[s] = (half * 1.1 - 2 * half * k, -0.07 * q, 0, ease(k, (0, -6), (0.2, 4), (1, 46)))
            else:
                k = (u - ground) / (1 - ground)
                spots[s] = (ease(k, (0, -half * 0.9), (0.15, -half * 1.15), (0.85, half * 1.25), (1, half * 1.1)), -0.05 * q, 0.04 * (1 - k) + 0.30 * math.sin(math.pi * k ** 0.85), ease(k, (0, 46), (0.3, 74), (0.85, -16), (1, -6)))
        c, d = math.cos(2 * math.pi * (t - 0.06)), math.cos(4 * math.pi * (t - 0.10))
        p.move("hips", 0, 0.018 * math.sin(2 * math.pi * t), -0.05 - 0.040 * d)
        p.turn("hips", y=17, z=-9 * c, x=3 * math.sin(2 * math.pi * t))
        p.turn("chest", y=12 + 2.5 * d, z=17 * c)
        p.turn("head", y=-24 - 2 * d, z=-9 * c)
        spread(p, 14, 2.1)
        hold(p, HOLD + Vector((-0.13 - 0.04 * c, -0.12, -0.03 + 0.03 * d)), y=-16, z=-38 - 8 * c, x=14)
        hand(p, "L", FREE + Vector((-0.10 - 0.20 * c, -0.04, 0.02 + 0.06 * max(-c, 0))))
        feet(p, spots)

    SHOT = 0.27

    def attack(p, t):
        s = t * 1.25
        wind = ease(s, (0, 0), (0.15, 1), (0.20, 1), (SHOT, 0, "in"))
        # once round: the throw falls a little before she faces him again
        spin = ease(s, (0.17, 0), (SHOT, -30, "in"), (0.60, -330, "line"), (0.80, -366, "out"), (0.95, -360))
        go = ease(s, (SHOT - 0.05, 0), (SHOT + 0.02, 1, "out"), (0.55, 0.7), (0.80, 0))
        catch = ease(s, (0.74, 0), (0.86, 1, "out"), (0.96, 0.9), (1.20, 0))
        low = ease(s, (0, 0), (0.17, 1), (0.36, 0.3), (0.60, 0.6), (0.80, 1), (1.15, 0))
        hop = math.sin(math.pi * ease(s, (0.30, 0), (0.62, 1, "line")))
        p.move("hips", -0.05 * wind + 0.10 * go, 0, -0.02 - 0.085 * low + 0.09 * hop)
        p.turn("hips", z=34 * wind * 0.5 + spin, y=-4 * wind + 7 * go)
        p.turn("chest", z=44 * wind - 26 * go, y=-5 * wind + 9 * go, x=-7 * wind)
        p.turn("head", z=-50 * wind + 22 * go - 0.0 * spin, y=-4 * go)
        spread(p, 52 * ease(s, (0.20, 0), (0.42, 1), (0.60, 1), (0.95, 0)) - 6 * catch)
        gone = ease(s, (SHOT, 1), (SHOT + 0.015, 0.02, "line"), (0.78, 0.02), (0.84, 1, "out"))
        at = HOLD + Vector((-0.20 * wind + 0.36 * go - 0.06 * catch, -0.14 * wind + 0.10 * go - 0.04 * catch, 0.10 * wind + 0.12 * go + 0.24 * catch))
        hold(p, at, z=70 * wind - 60 * go + 540 * ease(s, (0.78, 0), (1.05, 1, "out")), y=10 * wind, size=gone)
        hand(p, "L", FREE + Vector((0.10 * wind - 0.20 * go, 0.02 * go, 0.10 * wind + 0.12 * go)))
        # she turns on one toe: the feet go round with the hips, a little late
        a = math.radians(spin)
        f = {}
        for q, side in SIDES:
            r = rest[f"foot.{side}"]
            w = 0.55 if 0.17 < s < 0.80 else 1.0
            k = 1 - 0.45 * hop
            x, y = (r.x * math.cos(a) - r.y * math.sin(a)) * k, (r.x * math.sin(a) + r.y * math.cos(a)) * k
            f[side] = (x - r.x + (0.10 * low * (1 if q > 0 else -1) if s < 0.2 or s > 0.8 else 0), y - r.y, 0.15 * hop if q > 0 else 0.05 * hop, 20 * hop)
        for q, side in SIDES:
            x, y, z, pitch = f[side]
            pole = Matrix.Rotation(a, 3, "Z") @ Vector((1.0, 0.45 * q, 0.15))
            reach(p, f"leg.{side}", f"shin.{side}", f"foot.{side}", rest[f"foot.{side}"] + Vector((x, y, z)), pole)
            p.to(f"foot.{side}", turn(z=spin + q * 8) @ turn(y=pitch))

    def shade(p, t):
        """Draws in, and pushes her own shape out of herself with both hands."""
        s = t * 0.9
        gather = ease(s, (0, 0), (0.20, 1), (0.26, 1), (0.34, 0))
        push = ease(s, (0.24, 0), (0.34, 1, "out"), (0.56, 0.9), (0.88, 0))
        p.turn("chest", y=-13 * gather + 15 * push, z=10 * gather)
        p.turn("head", y=17 * gather - 15 * push, z=-10 * gather)
        spread(p, -12 * gather + 40 * push)
        hold(p, HOLD + Vector((-0.10 * gather + 0.14 * push, 0.14 * gather - 0.06 * push, 0.12 * gather + 0.16 * push)), x=-62 * gather + 18 * push, z=24 * gather)
        hand(p, "L", FREE + Vector((-0.02 * gather + 0.30 * push, -0.30 * gather - 0.10 * push, 0.12 * gather + 0.20 * push)))
        if p.p["hips"].length < 1e-6:      # standing: the whole body goes with it
            p.move("hips", -0.06 * gather + 0.08 * push, 0, -0.02 - 0.07 * gather - 0.03 * push)
            p.turn("hips", y=-5 * gather + 6 * push)
        feet(p, {"L": (0.14 * push, 0, 0, 0)})

    def grow(p, t):
        """A rolled bud of fronds: it swells, she stands up in it, the cloak falls open and the curl unrolls."""
        rise = ease(t, (0.15, 0), (0.62, 0.9), (0.72, 1.06), (0.84, 1))
        open_ = ease(t, (0.48, 0), (0.76, 1.12), (0.88, 1))
        shake = math.sin(2 * math.pi * 11 * t) * ease(t, (0.80, 0), (0.84, 1), (0.95, 0))
        have = ease(t, (0.66, 0.02), (0.82, 1.1), (0.90, 1))
        p.move("hips", 0, 0, -0.02 - 0.34 * (1 - rise))
        p.turn("hips", z=-90 * (1 - ease(t, (0.1, 0), (0.80, 1))))
        p.turn("chest", y=34 * (1 - rise), x=3 * shake)
        p.turn("head", y=30 * (1 - open_), x=6 * shake, z=5 * shake)
        spread(p, 108 * (1 - min(open_, 1.1)) + 6 * shake, 1.0)
        for k in range(5):
            d = out[k][0]
            p.r[f"frondb{k}"] = Matrix.Rotation(math.radians(70 * (1 - min(open_, 1))), 3, Vector((d.y, -d.x, 0)))
        k = 0.45 + 0.55 * min(open_, 1)
        p.size("curl", k)
        hold(p, HOLD + Vector((-0.10 * (1 - rise), 0.20 * (1 - open_), 0.10 * (1 - open_))), z=300 * (1 - have), size=max(0.02, have))
        hand(p, "L", FREE + Vector((-0.10 * (1 - open_), -0.34 * (1 - open_), 0.12 * (1 - open_))))
        a = math.radians(-90 * (1 - ease(t, (0.1, 0), (0.80, 1))))
        f = {}
        for q, s in SIDES:
            r = rest[f"foot.{s}"]
            n = 0.45 + 0.55 * rise
            f[s] = ((r.x * math.cos(a) - r.y * math.sin(a)) * n - r.x, (r.x * math.sin(a) + r.y * math.cos(a)) * n - r.y, 0, 0)
            reach(p, f"leg.{s}", f"shin.{s}", f"foot.{s}", r + Vector(f[s][:3]), Matrix.Rotation(a, 3, "Z") @ Vector((1.0, 0.45 * q, 0.15)))
            p.to(f"foot.{s}", turn(z=math.degrees(a) + q * 8))

    def wither(p, t):
        """She turns away, sinks to her knees over the glaive, and the cloak closes over her."""
        s = t * 2.3
        reel = ease(s, (0, 0), (0.28, 1, "out"), (0.75, 0.3))
        knee = ease(s, (0.25, 0), (0.80, 1, "in"))
        fold = ease(s, (0.80, 0), (1.70, 1))
        jolt = settle(s, 0.80, 1, 4, 7)
        p.move("hips", -0.16 * reel - 0.04 * knee, 0.05 * reel, -0.02 - 0.31 * knee + 0.02 * jolt)
        p.turn("hips", y=-10 * reel + 12 * knee, z=24 * knee)
        p.turn("chest", y=-15 * reel + 20 * knee + 24 * fold + 4 * jolt, z=-18 * reel + 14 * knee)
        p.turn("head", y=-16 * reel + 22 * knee + 20 * fold + 6 * jolt, x=10 * fold)
        spread(p, 34 * reel * (1 - knee) - 10 * fold)
        for k in range(5):
            c = 1 - 0.20 * fold
            p.size(f"frondb{k}", (1, c, 1))
        drop = ease(s, (0.50, 0), (0.86, 1, "in"))
        hold(p, HOLD + Vector((0.06 * reel - 0.02 * drop, 0.05 * drop, 0.10 * reel - 0.10 * drop)), y=-20 * reel + 30 * drop, x=-24 * drop)
        hand(p, "L", FREE + Vector((-0.12 * reel + 0.04 * knee, -0.06 * reel - 0.16 * fold, 0.20 * reel - 0.20 * knee)))
        feet(p, {"L": (-0.18 * reel * 0 + 0.08 * knee, 0.03 * knee, 0, 0), "R": (-0.20 * ease(s, (0.05, 0), (0.25, 1)) - 0.14 * knee, 0, 0.02 * knee, 58 * knee)})

    torn = {}

    def shatter(p, t):
        s = t * 1.5
        g = min(s / 0.55, 1)
        far = ease(s, (0, 0), (0.55, 1, "line"), (0.85, 1.14, "out"))
        jolt = settle(s, 0.55, 1, 5, 8)
        p.move("hips", -0.62 * far, 0.10 * far, 0.50 * 4 * g * (1 - g) - 0.48 * g * g + 0.02 * max(jolt, 0))
        p.turn("hips", y=-96 * ease(s, (0, 0), (0.5, 1, "line")) + 4 * jolt, z=30 * far)
        p.turn("chest", y=-22 * math.sin(math.pi * g) + 8 * g, x=14 * g)
        p.turn("head", y=-24 * math.sin(math.pi * g), z=-26 * g)
        spread(p, 40 * math.sin(math.pi * g) - 20 * g)
        for q, side in SIDES:
            p.turn(f"leg.{side}", y=-44 * math.sin(math.pi * g) - (26 if q > 0 else 4) * g, x=q * 22 * g)
            p.turn(f"shin.{side}", y=52 * g)
            p.turn(f"arm.{side}", x=q * 70 * g, y=-40 * math.sin(math.pi * g))
        tear(p, s, torn, [("glaive", (1.3, -1.6, 4.2), (60, 90, 900), 0.06, turn(x=4, y=-3, z=60)), ("frond4", (0.2, -2.6, 3.4), (240, 40, -60), 0.05, turn(x=14, z=-50)), ("frond3", (0.5, 2.3, 2.8), (-260, 60, 120), 0.05, turn(x=-14, z=20)),
                          ("frond2", (-1.6, -1.8, 2.4), (160, -120, -90), 0.05, turn(x=12, y=-20, z=-20))])

    def burn(p, t):
        """The cloak is alight: she spins to throw the fire off, slower and slower, and folds up on her side."""
        s = t * 2.2
        spin = ease(s, (0.0, 0), (0.25, 110, "in"), (1.15, 660, "out"))
        fire = ease(s, (0, 0), (0.12, 1), (0.85, 0.8), (1.2, 0))
        fall = ease(s, (0.90, 0), (1.35, 1, "in"))
        jolt = settle(s, 1.35, 1, 4, 7)
        late = ease(s, (0.5, 0), (2.0, 1))
        a = math.radians(spin)
        p.move("hips", -0.10 * fall, 0.10 * math.sin(a) * (1 - fall) - 0.16 * fall, -0.05 - 0.40 * fall + 0.02 * max(jolt, 0) + 0.03 * abs(math.sin(s * 14)) * fire)
        p.turn("hips", x=74 * fall + 3 * jolt, y=8 * math.sin(a * 0.5) * fire)
        p.r["hips"] = Matrix.Rotation(a, 3, "Z") @ p.r["hips"]
        p.turn("chest", y=-12 * fire + 30 * fall, x=10 * math.sin(s * 13) * fire)
        p.turn("head", y=-22 * fire + 24 * fall, z=20 * math.sin(s * 11) * fire)
        spread(p, 58 * fire * (1 - fall) + 12 * late)
        for k in range(5):
            p.size(f"frondb{k}", 1 - 0.55 * late)
            p.size(f"frond{k}", 1 - 0.15 * late)
        drop = ease(s, (0.25, 0), (0.30, 1))
        hold(p, HOLD + Vector((0.14 * fire, -0.12 * fire, 0.16 * fire - 0.06 * fall)), z=60 * fire, x=-30 * fall)
        hand(p, "L", FREE + Vector((-0.06 * fire, 0.04 * fire - 0.2 * fall, 0.30 * fire - 0.05 * fall)))
        Rz = Matrix.Rotation(a, 3, "Z")
        for q, side in SIDES:
            r = Rz @ Vector((rest[f"foot.{side}"].x, rest[f"foot.{side}"].y, 0))
            r.z = rest[f"foot.{side}"].z + 0.16 * max(0, math.sin(s * 15 + (0 if q > 0 else math.pi))) * fire + (0.16 if q > 0 else 0.0) * fall
            r += Rz @ Vector((0.16 * fall, -0.34 * fall, 0))
            reach(p, f"leg.{side}", f"shin.{side}", f"foot.{side}", r, Rz @ Vector((1.0, 0.45 * q, 0.15)))

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.6}
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", 0.4667, walk, True, trail(True, (-9, 0, 0)))
    m.clip("attack", 1.25, attack, False, trail(False), hit=SHOT)
    m.clip("shade", 0.9, shade, False, trail(False), hit=0.3, upper="chest")
    m.clip("grow", 3.6, grow, False, trail(False, cloak=False))
    m.clip("death", 2.3, wither, False, trail(False, loose=1.3), fades=[0.6, 2.0])
    m.clip("death2", 1.5, shatter, False)
    m.clip("death3", 2.2, burn, False, trail(False))
