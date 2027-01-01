"""How the Bulb Ward moves: he trips along in small steps under a swinging robe and looks about him at every noise. To shelter others he
opens the robe over himself like a parasol; for a mirage he whirls a skin off himself; for a wall he drives his hands into the
earth and heaves."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, stride_foot, tear, wave
from plants_moves import reach

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    hinge = {k: Vector(v) for k, v in m.hinges.items()}
    N = len(hinge)
    lean = [(0, 0.1), (75, 0.55), (150, 0.75), (215, 0.75), (288, 0.55)]
    ends = [Vector((math.cos(math.radians(a)) * l, math.sin(math.radians(a)) * l, 1)).normalized() * 0.4 for a, l in lean]
    HOME = {s: rest[f"hand.{s}"] for _, s in SIDES}

    def trail(loop, wind=(0, 0, 0), robe=True, tuft=1.0):
        def after(poses, seconds):
            if robe:
                hang(poses, seconds, [(f"skin{k}", rest[f"skinb{k}"]) for k in range(N)], loop, stiff=170, damp=9, weight=0, wind=wind, limit=30)
                hang(poses, seconds, [(f"skinb{k}", rest[f"skinb{k}"] + Vector((0, 0, -0.4))) for k in range(N)], loop, stiff=80, damp=6, weight=3, wind=wind, limit=40)
            hang(poses, seconds, [(f"tuft{k}", rest[f"tuft{k}"] + ends[k]) for k in range(5)], loop, stiff=230 / tuft, damp=7, weight=0, wind=(wind[0] * 1.5, 0, 0), limit=40)
        return after

    def robe(p, deg, low=0.0, lag=lambda k: 0.0):
        """Lifts the skins off the body: deg at the neck, low at the knee of each (+ outward)."""
        for k in range(N):
            n = hinge[f"skin{k}"]
            p.r[f"skin{k}"] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, n)
            p.r[f"skinb{k}"] = Matrix.Rotation(math.radians(-low), 3, n)

    def hands(p, at=None, curl=None):
        R, P = p.world("body")
        for q, s in SIDES:
            d = Vector((at or {}).get(s, (0, 0, 0)))
            t = P + R @ (HOME[s] + Vector((d.x, d.y * q, d.z)) - rest["body"])
            reach(p, f"arm.{s}", f"fore.{s}", f"hand.{s}", t, R @ Vector((-0.5, 0.9 * q, -0.3)))
            c = (curl or {}).get(s, (0, 0, 0))
            p.turn(f"hand.{s}", x=c[0] * q, y=c[1], z=c[2] * q)

    def feet(p, at=None):
        for q, s in SIDES:
            x, y, z, pitch = (at or {}).get(s, (0, 0, 0, 0))
            reach(p, f"leg.{s}", f"shin.{s}", f"foot.{s}", rest[f"foot.{s}"] + Vector((x, y * q, z)), (1.0, 0.3 * q, 0.1))
            p.to(f"foot.{s}", turn(y=pitch))

    def idle(p, t):
        """A noise: he draws his head in, the robe closes; one eye, then the other; then he breathes out."""
        b = wave(t, 3)
        hide = ease(t, (0.42, 0), (0.45, 1, "out"), (0.60, 1), (0.66, 0.45), (0.74, 0.45), (0.82, 0))
        look = ease(t, (0.05, 0), (0.10, 34), (0.22, 34), (0.28, -30), (0.38, -30), (0.42, 0)) + ease(t, (0.62, 0), (0.66, 38), (0.69, 38), (0.72, -38), (0.77, -38), (0.82, 0))
        shiver = math.sin(t * 2 * math.pi * 62) * ease(t, (0.44, 0), (0.47, 1), (0.60, 0.7), (0.66, 0))
        p.move("hips", 0, 0.010 * wave(t, 1), -0.008 - 0.008 * b - 0.075 * hide)
        p.turn("body", y=1.5 * b + 4 * hide, x=1.2 * shiver + 1.5 * wave(t, 1, 0.2))
        p.move("head", 0, 0, 0.006 * b - 0.075 * hide)
        p.turn("head", z=look, y=-2 * b, x=0.10 * look)
        robe(p, 2 + 2 * b - 9 * hide, -6 * hide)
        for k in range(5):
            p.turn(f"tuft{k}", x=1.5 * shiver)
        hands(p, {s: (0.005 * b - 0.10 * hide, 0.0, 0.010 * b - 0.05 * hide) for s in "LR"})
        c = 0.015 * wave(t, 3, 0.1)
        p.move("clove", -0.10 * hide, 0, c - 0.05 * hide)
        p.turn("clove", z=360 * t)
        p.size("clove", 1 + 0.05 * b - 0.25 * hide)
        feet(p)

    STRIDE, STAND = 1.05, 0.44

    def walk(p, t):
        spots = {}
        for q, s in SIDES:
            x, z, pitch = stride_foot(t + (0.5 if q < 0 else 0), STRIDE, STAND, 0.13, 0.5, (-14, 30), 26)
            spots[s] = (x * 0.82, -0.03, z, pitch)
        w = 2 * math.pi
        bob = math.cos(2 * w * (t - 0.22))
        sway = math.sin(w * (t + 0.05))
        p.move("hips", 0, 0.020 * sway, -0.028 - 0.024 * bob)
        p.turn("hips", x=-4 * sway, z=6 * math.cos(w * t))
        p.turn("body", y=8 + 2 * math.sin(2 * w * (t - 0.1)), x=7 * math.sin(w * (t - 0.03)), z=-3 * math.cos(w * t))
        p.turn("head", y=-7 + 3 * bob, x=-5 * math.sin(w * (t - 0.02)), z=-3 * math.cos(w * t))
        robe(p, 6 + 4 * math.cos(2 * w * (t - 0.30)), 5, lambda k: 5 * math.sin(w * (t - 0.05)) * math.sin(math.tau * (k + 0.5) / N))
        hands(p, {s: (-0.02 + 0.015 * bob, 0, 0.03 + 0.015 * bob) for s in "LR"})
        p.move("clove", -0.01, 0.012 * sway, 0.035 - 0.020 * bob)
        p.turn("clove", z=90 * sway)
        feet(p, spots)

    def attack(p, t):
        """He holds the clove out with both hands and looks past it, half turned away."""
        w = 2 * math.pi
        k = math.sin(2 * w * t)
        p.move("hips", -0.04 + 0.01 * k, 0, -0.045)
        p.turn("hips", z=6)
        p.turn("body", y=-6 + 1.5 * k, x=1.5 * math.sin(w * t))
        p.turn("head", y=5, z=-10, x=4)
        robe(p, 13 + 4 * k, 8, lambda i: 3 * math.sin(w * (2 * t + i / N)))
        hands(p, {s: (0.085 + 0.01 * k, 0.015, 0.13 + 0.01 * k) for s in "LR"}, {s: (0, -14, 0) for s in "LR"})
        p.move("clove", 0.12 + 0.01 * k, 0, 0.14 + 0.01 * k)
        p.turn("clove", z=360 * t, y=20)
        p.size("clove", 1.30 + 0.14 * k)
        feet(p, {"L": (0.06, 0.02, 0, 0), "R": (-0.07, 0.03, 0, 0)})

    HIT = 0.24

    def ward(p, t):
        """The robe flies up and stands over him like a parasol, the clove burns in the middle of it."""
        s = t * 2.2
        duck = ease(s, (0, 0), (0.12, 1, "out"), (HIT, 0))
        up = ease(s, (0.10, 0), (HIT + 0.02, 1.12, "out"), (0.42, 0.97), (0.55, 1), (1.55, 1), (2.05, 0))
        sh = settle(s, HIT, 1, 3.2, 4)
        p.move("hips", 0, 0, -0.085 * duck + 0.03 * up - 0.02)
        p.turn("body", y=6 * duck - 5 * up)
        p.turn("head", y=-16 * up)
        robe(p, -8 * duck + 104 * up + 5 * sh, -58 * up, lambda k: 3.5 * up * wave(s / 2.2, 5, k / N))
        hands(p, {q: (-0.16 * up, 0.04 * up, 0.62 * up - 0.12 * duck) for q in "LR"}, {q: (0, -50 * up, 0) for q in "LR"})
        p.move("clove", -0.46 * up, 0, 0.98 * up - 0.12 * duck + 0.02 * sh)
        p.turn("clove", z=520 * ease(s, (0.1, 0), (2.1, 1)))
        p.size("clove", 1 + 1.1 * up + 0.2 * sh)
        feet(p, {"L": (0, 0.05 * up, 0, 0), "R": (0, 0.05 * up, 0, 0)})

    def wall(p, t):
        """Hands into the ground to the wrists, and up with it."""
        s = t * 1.6
        down = ease(s, (0, 0), (0.15, 1, "in"), (HIT, 0.9), (HIT + 0.16, 0, "out"))
        heave = ease(s, (HIT - 0.02, 0), (HIT + 0.20, 1.06, "out"), (0.60, 1), (1.00, 0.95), (1.45, 0))
        shake = math.sin(s * 70) * ease(s, (HIT, 0), (HIT + 0.08, 1), (0.95, 0.5), (1.15, 0))
        p.move("hips", -0.03 * heave + 0.05 * down, 0, -0.12 * down - 0.05 * heave + 0.06 * ease(s, (HIT, 0), (HIT + 0.2, 1), (0.7, 0)))
        p.turn("body", y=40 * down - 16 * heave, x=1.2 * shake)
        p.turn("head", y=-22 * down - 6 * heave, x=1.5 * shake)
        robe(p, 10 * down + 22 * heave, 12 * heave, lambda k: 2 * shake)
        hands(p, {q: (0.06 * down - 0.02 * heave, 0.10 * heave + 0.05 * down, -0.30 * down + 0.44 * heave + 0.006 * shake) for q in "LR"}, {q: (0, 40 * down - 60 * heave, 0) for q in "LR"})
        p.move("clove", -0.02, 0, -0.14 * down + 0.10 * heave)
        p.turn("clove", z=200 * heave)
        p.size("clove", 1 - 0.35 * down + 0.5 * heave)
        feet(p, {"L": (0.05, 0.05 * (down + heave), 0, 0), "R": (-0.05, 0.05 * (down + heave), 0, 0)})

    def mirage(p, t):
        """Round on his heel twice, the skins stand out flat, and one layer stays behind in the air."""
        s = t * 1.7
        wind = ease(s, (0, 0), (0.11, 1, "out"), (HIT, 0))
        spin = ease(s, (0.10, 0), (0.80, 1, "out"))
        out = ease(s, (0.10, 0), (HIT + 0.03, 1, "out"), (0.60, 0.7), (1.05, -0.08), (1.35, 0))
        sh = settle(s, 0.85, 1, 2.4, 4)
        p.move("hips", 0, 0, -0.05 * wind + 0.07 * out - 0.01)
        p.turn("hips", z=-34 * wind + 720 * spin)
        p.turn("body", x=4 * sh, y=3 * sh)
        p.turn("head", z=20 * wind - 26 * out, y=-4 * out)
        robe(p, 64 * out - 6 * wind, 22 * out, lambda k: 10 * out * math.sin(k * 2.3))
        for k in (1, 4):
            p.size(f"skin{k}", 1 + 0.28 * out)
        hands(p, {q: (-0.10 * out, 0.26 * out, 0.10 * out - 0.04 * wind) for q in "LR"}, {q: (0, 0, 20 * out) for q in "LR"})
        p.move("clove", -0.30 * out, 0, 0.66 * out)
        p.turn("clove", z=-900 * spin)
        p.size("clove", 1 + 0.5 * out)
        a = math.radians(720 * spin - 34 * wind)
        k = ease(s, (0.10, 0), (0.18, 1), (0.74, 1), (0.84, 0))
        feet(p, {"L": (0.10 * k * math.sin(a), 0.03 * k, 0.07 * k * abs(math.sin(a)), 20 * k), "R": (-0.10 * k * math.sin(a), 0.03 * k, 0.07 * k * abs(math.cos(a)), 20 * k)})

    def grow(p, t):
        """A bulb on the ground; a green tip comes out of it, then the eyes, then he stands up in his robe."""
        rise = ease(t, (0.46, 0), (0.68, 1.06), (0.76, 0.98), (0.82, 1))
        sh = math.sin(t * 66) * ease(t, (0.10, 0), (0.15, 1), (0.21, 0), (0.26, 0), (0.32, 1), (0.40, 0))
        p.move("hips", 0, 0, -0.27 * (1 - rise))
        p.turn("hips", x=5 * sh, z=-60 * (1 - ease(t, (0, 0), (0.8, 1))))
        p.size("body", 0.74 + 0.26 * rise)
        h = ease(t, (0.34, 0), (0.56, 1.05), (0.64, 1))
        p.move("head", 0, 0, -0.26 * (1 - h))
        p.size("head", 0.62 + 0.38 * min(h, 1))
        p.turn("head", z=26 * math.sin((t - 0.60) * 32) * ease(t, (0.60, 0), (0.64, 1), (0.80, 0)))
        for k in range(5):
            p.size(f"tuft{k}", max(0.02, ease(t, (0.14 + 0.06 * k, 0), (0.44 + 0.06 * k, 1.1), (0.56 + 0.06 * k, 1))))
        robe(p, -10 * (1 - min(rise, 1)) + 9 * ease(t, (0.62, 0), (0.72, 1), (0.86, 0)), -10 * (1 - min(rise, 1)))
        k = ease(t, (0.62, 0), (0.78, 1))
        for _, s in SIDES:
            p.size(f"arm.{s}", max(0.03, k))
            p.size(f"leg.{s}", 0.35 + 0.65 * min(rise, 1))
        hands(p, {s: (-0.20 * (1 - k), 0, 0) for s in "LR"})
        p.size("clove", max(0.001, ease(t, (0.76, 0), (0.88, 1.35), (0.96, 1))))
        p.turn("clove", z=400 * t)
        if rise > 0.5:
            feet(p)

    def wither(p, t):
        """The light in his hands goes out; he kneels, and the skins fall open round him one after the other."""
        s = t * 2.5
        down = ease(s, (0.25, 0), (0.95, 1, "in"))
        jolt = settle(s, 0.95, 1, 3.5, 6)
        bow = ease(s, (0.9, 0), (1.7, 1))
        p.move("hips", 0, 0, -0.24 * down + 0.015 * jolt)
        p.turn("body", y=5 * down + 12 * bow, x=6 * bow + 1.5 * jolt)
        p.turn("head", y=-12 * ease(s, (0, 0), (0.3, 1), (0.9, 0)) + 36 * bow, z=14 * bow, x=8 * bow)
        p.move("head", 0, 0, -0.03 * bow)
        for k in range(N):
            f = ease(s, (0.95 + 0.11 * ((k * 3) % N), 0), (1.35 + 0.11 * ((k * 3) % N), 1, "in"))
            n = hinge[f"skin{k}"]
            p.r[f"skin{k}"] = Matrix.Rotation(math.radians(-(6 * down + 34 * f)), 3, n)
            p.r[f"skinb{k}"] = Matrix.Rotation(math.radians(-(30 * f)), 3, n)
        for k in range(5):
            p.turn(f"tuft{k}", y=30 * bow * (1 if k % 2 else -0.4))
        drop = ease(s, (0.55, 0), (0.95, 1, "in"))
        hands(p, {q: (0.02 * down, 0.02 * down, 0.05 * ease(s, (0, 0), (0.3, 1), (0.7, 0)) - 0.13 * down - 0.10 * bow) for q in "LR"}, {q: (0, 40 * bow, 0) for q in "LR"})
        p.move("clove", 0.06 * drop + 0.06 * bow, 0, 0.05 * ease(s, (0, 0), (0.3, 1), (0.6, 0)) - 0.34 * drop)
        p.turn("clove", y=80 * drop, z=90 * bow)
        p.size("clove", max(0.01, 1 - 0.9 * ease(s, (0.1, 0), (1.5, 1))))
        feet(p, {"L": (0.02, 0.08 * down, 0, 0), "R": (-0.02, 0.08 * down, 0, 0)})

    torn = {}

    def shatter(p, t):
        """Skins in all directions; what is left is a naked clove that looks surprised."""
        s = t * 2.0
        boom = ease(s, (0, 0), (0.06, 1, "out"))
        down = ease(s, (0.20, 0), (0.50, 1, "in"))
        jolt = settle(s, 0.50, 1, 4, 7)
        p.move("hips", -0.10 * ease(s, (0, 0), (0.5, 1, "out")), 0, 0.10 * math.sin(math.pi * min(s / 0.5, 1)) - 0.17 * down)
        p.turn("hips", y=-26 * boom - 50 * down + 3 * jolt)
        p.turn("head", y=-10 * boom + 24 * down)
        robe(p, 90 * boom, 20 * boom)
        hands(p, {q: (-0.20 * boom, 0.20 * boom, 0.16 * boom - 0.10 * down) for q in "LR"})
        p.size("clove", max(0.001, (1 + 1.5 * boom) * (1 - ease(s, (0.06, 0), (0.2, 1)))))
        if s < 0.5:
            feet(p)
        else:
            feet(p, {"L": (0.14, 0.06, 0.10, -40), "R": (0.12, 0.08, 0.06, -40)})
        V3 = [(2.2, 0.9), (0.6, 2.2), (-1.5, 1.8), (-2.3, 0.1), (-1.4, -1.8), (0.7, -2.1), (2.1, -0.9)]
        tear(p, s, torn, [(f"skin{k}", (V3[k][0] * 0.85, V3[k][1] * 0.85, 2.8 + 0.6 * (k % 3)), (200 * math.sin(k * 2), 260 * math.cos(k * 1.3), 160), 0.05, turn(x=70 * math.sin(k), y=80 * math.cos(k), z=50 * k)) for k in range(N)]
             + [("tuft2", (-0.9, 0.8, 3.6), (300, 200, 90), 0.04, turn(y=80, z=30))])

    def burn(p, t):
        """Dry paper: the robe is gone in a breath; he runs in a ring and falls on his face as a roast clove."""
        s = t * 2.3
        fire = ease(s, (0, 0), (0.08, 1), (1.0, 0.9), (1.3, 0))
        gone = ease(s, (0.10, 0), (0.95, 1))
        down = ease(s, (0.95, 0), (1.25, 1, "in"))
        jolt = settle(s, 1.25, 1, 4, 7)
        late = ease(s, (0.6, 0), (2.1, 1))
        z = 380 * ease(s, (0, 0), (1.1, 1))
        a = math.radians(z)
        p.move("hips", 0.22 * math.sin(a) * (1 - down), 0.22 * (math.cos(a) - 1) * (1 - down), 0.03 * abs(math.sin(s * 19)) * fire - 0.16 * down + 0.015 * jolt)
        p.turn("hips", z=z, y=10 * fire + 74 * down)
        p.turn("head", y=-18 * fire - 20 * down)
        robe(p, 34 * fire + 20 * gone, 20 * fire, lambda k: 12 * math.sin(s * 23 + k * 2) * fire)
        for k in range(N):
            p.size(f"skin{k}", max(0.03, 1 - 0.95 * ease(s, (0.10 + 0.05 * k, 0), (0.75 + 0.05 * k, 1))))
        for k in range(5):
            p.size(f"tuft{k}", 1 - 0.55 * late)
            p.turn(f"tuft{k}", x=14 * math.sin(s * 25 + k) * fire)
        hands(p, {q: (-0.10 * fire, 0.16 * fire, (0.42 + 0.06 * math.sin(s * 24)) * fire) for q in "LR"})
        p.size("clove", max(0.001, 1 - ease(s, (0.05, 0), (0.4, 1))))
        for i, (q, n) in enumerate(SIDES):
            free = math.sin(s * 19 + i * math.pi) * fire
            p.turn(f"leg.{n}", y=-38 * free)
            p.turn(f"shin.{n}", y=30 * max(free, 0))

    m.info["stride"] = STRIDE * 0.82
    m.info["look"] = {"head": 0.7}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", STRIDE * 0.82 / 3.15, walk, True, trail(True, (-4, 0, 0)))
    m.clip("attack", 1.42, attack, True, trail(True), hit=0.0)
    m.clip("ward", 2.2, ward, False, trail(False, robe=False), hit=HIT, upper="body")
    m.clip("wall_in", 1.6, wall, False, trail(False), hit=HIT, upper="body")
    m.clip("mirage", 1.7, mirage, False, trail(False, robe=False), hit=HIT, upper="body")
    m.clip("grow", 3.2, grow, False, trail(False))
    m.clip("death", 2.5, wither, False, None, fades=[0.4, 2.1])
    m.clip("death2", 2.0, shatter, False)
    m.clip("death3", 2.3, burn, False)
