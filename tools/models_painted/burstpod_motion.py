"""How the Burstpod moves: it trots under its load like somebody with a full basket, the head quiet before it. To throw the burr it
ducks and bucks; then it pulls its head in, folds its leaves over itself and waits for the bang, looks out, and a new burr swells."""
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
    L = [b for b in m.bones if b.startswith("lobe")]
    F = [b for b in m.bones if b.startswith("leaf")]
    hinge = {k: Vector(v) for k, v in m.hinges.items()}

    def trail(loop, wind=(0, 0, 0), limit=40):
        def after(poses, seconds):
            hang(poses, seconds, [(f, rest[f] + Vector((hinge[f].y * 0.55, -hinge[f].x * 0.55, 0.22))) for f in F], loop, stiff=130, damp=6, weight=0, wind=wind, limit=limit)
            hang(poses, seconds, [("stalk", rest["stalk"] + Vector((-0.16, 0, 0.15)))], loop, stiff=300, damp=7, weight=0, limit=50)
        return after

    def open_(p, deg, lag=lambda k: 0.0, names=L):
        """+ closes over the burr, - opens."""
        for k, n in enumerate(names):
            p.r[n] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, hinge[n])

    def feet(p, at=None):
        for q, s in SIDES:
            x, y, z, pitch = (at or {}).get(s, (0, 0, 0, 0))
            reach(p, f"thigh.{s}", f"shin.{s}", f"foot.{s}", rest[f"foot.{s}"] + Vector((x, y * q, z)), (-1.0, 0.35 * q, 0.1))
            p.to(f"foot.{s}", turn(y=pitch))

    def idle(p, t):
        b = wave(t, 3)
        # it shifts its load: a hop of the back, and the burr turns in its bed
        hitch = ease(t, (0.40, 0), (0.45, 1), (0.48, -1.0, "out"), (0.53, 0.3), (0.58, 0))
        look = ease(t, (0.02, 0), (0.08, 30), (0.24, 30), (0.31, 0)) + ease(t, (0.64, 0), (0.70, -42), (0.88, -42), (0.95, 0))
        up = ease(t, (0.64, 0), (0.72, 1), (0.88, 1), (0.95, 0))
        sway = wave(t, 1, 0.1)
        p.move("hips", 0, 0.025 * sway, -0.020 - 0.012 * b - 0.05 * max(hitch, 0))
        p.turn("hips", x=-2.5 * sway, y=1.2 * b + 5 * hitch)
        p.turn("cup", x=1.5 * wave(t, 1, 0.3), y=-4 * hitch)
        p.move("seed", 0, 0, 0.11 * max(-hitch, 0) + 0.008 * b)
        p.turn("seed", z=58 * ease(t, (0, 0), (0.44, 0), (0.52, 1), (0.60, 1), (1, 0)), x=3 * sway)
        k = 1 + 0.022 * wave(t, 6)
        p.size("seed", k)
        open_(p, 3 + 3 * b - 7 * max(-hitch, 0), lambda n: 2 * wave(t, 3, n * 0.2))
        open_(p, 3 * wave(t, 3, -0.15), names=F)
        p.turn("neck", z=0.45 * look, y=2 * b - 6 * up)
        p.turn("head", z=0.55 * look, y=-3 * b - 6 * up, x=12 * up)
        feet(p)

    STRIDE, STAND = 1.5, 0.36

    def walk(p, t):
        spots = {}
        for q, s in SIDES:
            x, z, pitch = stride_foot(t + (0.5 if q < 0 else 0), STRIDE, STAND, 0.20, 0.52, (-14, 34), 34)
            spots[s] = (x, -0.07, z, pitch)
        bob = math.cos(4 * math.pi * (t - 0.18 - 0.02))
        sway = math.sin(2 * math.pi * (t + 0.07))
        p.move("hips", 0, 0.035 * sway, -0.055 - 0.045 * bob)
        p.turn("hips", x=-4.5 * sway, y=7 + 2.5 * math.sin(4 * math.pi * (t - 0.10)), z=6 * math.cos(2 * math.pi * (t + 0.02)))
        late = math.cos(4 * math.pi * (t - 0.20 - 0.09))
        p.turn("cup", x=6 * math.sin(2 * math.pi * (t - 0.02)), y=-3 - 3.5 * late)
        p.move("seed", 0, 0, 0.012 - 0.028 * late)
        p.turn("seed", x=7 * math.sin(2 * math.pi * (t - 0.06)), y=4 * late)
        open_(p, 2 + 5 * late)
        open_(p, 4 + 9 * math.cos(4 * math.pi * (t - 0.36)), names=F)
        # the head hangs quiet in the air
        p.turn("neck", x=-2 * sway, y=-4 + 5 * bob, z=-4 * math.cos(2 * math.pi * (t + 0.02)))
        p.turn("head", x=1.5 * sway, y=-3 - 4 * bob, z=-2 * math.cos(2 * math.pi * (t + 0.02)))
        feet(p, spots)

    HIT, LONG, BANG = 0.15, 3.5, 2.0

    def nova(p, t):
        s = t * LONG
        duck = ease(s, (0, 0), (0.09, 1, "out"), (0.17, 0))
        buck = ease(s, (0.08, 0), (0.18, 1, "out"), (0.32, 0.55), (0.55, 0))
        hide = ease(s, (0.55, 0), (0.85, 1), (BANG + 0.25, 1), (BANG + 0.65, 0))
        shock = ease(s, (BANG, 0), (BANG + 0.06, 1, "out"), (BANG + 0.45, 0))
        shiver = hide * (1 - 0.0 * shock) * math.sin(s * 62) * ease(s, (0.9, 0), (1.9, 1), (2.1, 0))
        peek = ease(s, (BANG + 0.35, 0), (BANG + 0.65, 1), (3.1, 1), (3.45, 0))
        new = ease(s, (2.35, 0), (3.05, 1.10), (3.25, 0.97), (3.4, 1))
        p.move("hips", -0.05 * duck + 0.13 * buck - 0.05 * hide - 0.05 * shock, 0, -0.14 * duck + 0.05 * buck - 0.17 * hide - 0.05 * shock - 0.02)
        p.turn("hips", y=-14 * duck + 34 * buck - 4 * hide - 7 * shock, x=1.2 * shiver)
        p.turn("cup", y=-16 * duck + 20 * buck + 4 * settle(s, 0.30, 1, 3, 5))
        gone = s >= HIT
        p.move("seed", 0.30 * ease(s, (0.08, 0), (HIT, 1)), 0, 0.10 * ease(s, (0.08, 0), (HIT, 1)) - 0.16 * (1 - new) * gone)
        p.size("seed", 1 if not gone else max(0.001, new))
        p.turn("seed", z=-90 * (1 - new) * gone)
        open_(p, 10 * duck - 42 * buck + 46 * hide + 8 * shock + 3 + 5 * math.sin(math.pi * new) * (s < 3.3), lambda k: 2.5 * shiver * (-1) ** k)
        open_(p, -18 * buck + 62 * hide + 6 * shock, lambda k: 2 * shiver * (-1) ** k, F)
        p.turn("neck", y=10 * duck + 12 * buck + 16 * hide - 12 * peek)
        p.move("neck", -0.16 * hide + 0.04 * buck, 0, -0.03 * hide)
        p.turn("head", y=12 * duck - 26 * buck + 10 * hide - 8 * peek + 10 * shock, z=24 * peek * math.sin((s - 2.5) * 5.2), x=1.5 * shiver)
        feet(p, {"R": (-0.05 * hide, 0, 0, 0), "L": (0.05 * hide, 0, 0, 0)})

    def butt(p, t):
        """It has no weapon; the contract wants a blow of everybody: a butt with the nut."""
        s = t * 0.9
        back = ease(s, (0, 0), (0.14, 1), (0.22, -1.2, "out"), (0.36, -0.8), (0.9, 0))
        p.move("hips", -0.10 * back, 0, -0.03 - 0.04 * abs(back))
        p.turn("hips", y=-9 * back)
        p.turn("neck", y=-22 * back)
        p.turn("head", y=-20 * back)
        open_(p, 3 + 8 * back)
        feet(p)

    def grow(p, t):
        """A burr lies there closed; it rocks, the legs come out and push it up, the head pops out, the leaves open."""
        rise = ease(t, (0.34, 0), (0.58, 1.06), (0.66, 0.97), (0.72, 1))
        pop = ease(t, (0.55, 0), (0.63, 1.12, "out"), (0.70, 1))
        shut = ease(t, (0.64, 1), (0.84, -0.15), (0.94, 0))
        rock = math.sin(t * 46) * ease(t, (0.06, 0), (0.14, 1), (0.20, 0.1), (0.25, 1), (0.34, 0.3), (0.40, 0))
        p.move("hips", 0, 0, -0.40 * (1 - rise) - 0.02)
        p.turn("hips", x=8 * rock + 5 * settle(t * 3.6, 2.1, 1, 2.5, 4), y=3 * rock)
        open_(p, 3 + 48 * shut, lambda k: 3 * rock * (-1) ** k)
        open_(p, 78 * shut, lambda k: 4 * rock, F)
        p.size("seed", 0.60 + 0.40 * (1 - max(shut, 0)))
        for n in ("neck",):
            p.size(n, max(0.01, pop))
        p.move("neck", -0.26 * (1 - pop), 0, 0)
        p.turn("head", y=-14 * ease(t, (0.60, 0), (0.66, 1), (0.76, 0)), z=22 * math.sin((t - 0.70) * 30) * ease(t, (0.70, 0), (0.76, 1), (0.88, 0)))
        k = ease(t, (0.30, 0.01), (0.46, 1))
        for q, s in SIDES:
            p.size(f"thigh.{s}", max(0.01, k))
        feet(p, {s: (0, -0.08 * (1 - rise), 0, 0) for s in "LR"})

    def wither(p, t):
        """The light goes out of the burr; the legs give way one after the other, it sits, leans, and the burr rolls out."""
        s = t * 2.6
        a, b = ease(s, (0.15, 0), (0.60, 1, "in")), ease(s, (0.55, 0), (1.0, 1, "in"))
        lean = ease(s, (0.85, 0), (1.45, 1))
        jolt = settle(s, 1.0, 1, 3.5, 6)
        p.move("hips", 0.06 * a, 0.05 * b, -0.18 * a - 0.20 * b + 0.02 * jolt)
        p.turn("hips", y=12 * a - 4 * b, x=10 * a - 20 * b - 12 * lean + 2 * jolt)
        roll = ease(s, (1.15, 0), (1.95, 1, "in"), (2.3, 1))
        open_(p, 3, lambda k: -30 * ease(s, (1.0 + 0.06 * k, 0), (1.7 + 0.06 * k, 1)))
        open_(p, 0, lambda k: -34 * ease(s, (0.5 + 0.1 * k, 0), (1.5 + 0.1 * k, 1)), F)
        p.turn("neck", y=24 * b - 6 * a, z=10 * lean)
        p.turn("head", y=-16 * a + 30 * lean, x=-26 * lean)
        R, P = p.world("cup")
        c = P + R @ (rest["seed"] - rest["cup"])
        land = Vector((0.16, -0.80, 0.42))
        at = c.lerp(land, roll)
        at.z = c.z + (land.z - c.z) * roll ** 2.2 + 0.05 * abs(settle(s, 1.95, 1, 3, 6))
        p.put("seed", at, Matrix.Rotation(math.radians(130 * roll), 3, Vector((1, 0.2, 0)).normalized()) @ R)
        feet(p, {"L": (0.05 * b, 0.06 * b, 0, 0), "R": (0.16 * a, 0.10 * a, 0, -12 * a)})

    torn = {}

    def shatter(p, t):
        """Its own burr goes off on its back."""
        s = t * 2.0
        boom = ease(s, (0, 0), (0.06, 1, "out"))
        down = ease(s, (0.04, 0), (0.34, 1, "in"))
        jolt = settle(s, 0.34, 1, 4, 7)
        p.move("hips", 0.05 * boom, 0, -0.42 * down + 0.02 * jolt)
        p.turn("hips", y=12 * down + 2 * jolt)
        p.size("seed", max(0.001, (1 + 0.9 * boom) * (1 - ease(s, (0.05, 0), (0.14, 1)))))
        open_(p, -58 * boom)
        open_(p, -40 * boom, names=F)
        p.turn("neck", y=34 * down)
        feet(p, {"L": (-0.10 * down, 0.22 * down, 0, 0), "R": (0.16 * down, 0.20 * down, 0, 0)})
        tear(p, s, torn, [("lobe0", (1.6, 1.3, 4.2), (300, -260, 120), 0.10, turn(y=80)), ("lobe2", (-1.9, 0.3, 3.8), (-200, 320, 60), 0.10, turn(y=-80)), ("lobe3", (-0.6, -1.9, 4.0), (360, 120, -100), 0.10, turn(x=80)),
                          ("leaf0", (0.5, 1.9, 4.2), (-240, 200, 200), 0.06, turn(x=-20)), ("leaf3", (1.0, -1.7, 3.6), (260, 60, -160), 0.06, turn(x=24)), ("head", (2.2, 0.4, 3.2), (120, 420, 90), 0.20, turn(x=70, z=50))])

    def burn(p, t):
        """It runs on the spot with its back alight, lies down and rolls up, and bakes like a chestnut: the husk cracks open."""
        s = t * 2.5
        fire = ease(s, (0, 0), (0.1, 1), (0.95, 1), (1.3, 0))
        down = ease(s, (0.75, 0), (1.15, 1, "in"))
        jolt = settle(s, 1.15, 1, 4, 7)
        late = ease(s, (0.9, 0), (2.3, 1))
        crack = ease(s, (1.65, 0), (1.72, 1, "out"))
        p.move("hips", 0.05 * math.sin(s * 9) * fire, 0.05 * math.sin(s * 11) * fire, -0.05 * fire * abs(math.sin(s * 16)) - 0.42 * down + 0.02 * jolt + 0.05 * math.sin(math.pi * min(max((s - 1.65) / 0.2, 0), 1)))
        p.turn("hips", x=8 * math.sin(s * 16) * fire - 12 * down, y=8 * fire, z=150 * ease(s, (0, 0), (0.9, 1)))
        open_(p, 3 + 30 * ease(s, (0.2, 0), (1.0, 1)) - 62 * crack, lambda k: 7 * math.sin(s * 21 + 2 * k) * fire + 9 * math.sin(2.4 * k) * crack)
        open_(p, 60 * ease(s, (0.1, 0), (1.0, 1)), lambda k: 8 * math.sin(s * 19 + 2 * k) * fire, F)
        for n in F:
            p.size(n, 1 - 0.55 * late)
        p.size("seed", 1 - 0.35 * late + 0.12 * crack * (1 - late))
        p.turn("neck", y=26 * down, z=14 * math.sin(s * 14) * fire)
        p.turn("head", y=-20 * fire + 16 * down)
        z = ease(s, (0, 0), (0.9, 1)) * math.radians(150)
        out = {}
        for q, n in SIDES:
            f = rest[f"foot.{n}"]
            c = Matrix.Rotation(z, 3, "Z") @ Vector((f.x, f.y, 0)) - Vector((f.x, f.y, 0))
            lift = max(0, math.sin(s * 16 + (0 if q > 0 else math.pi))) * fire
            out[n] = (c.x, c.y * q + 0.10 * down, 0.17 * lift, 20 * lift)
        for q, n in SIDES:
            x, y, zz, pitch = out[n]
            reach(p, f"thigh.{n}", f"shin.{n}", f"foot.{n}", rest[f"foot.{n}"] + Vector((x, y * q, zz)), Matrix.Rotation(z, 3, "Z") @ Vector((-1.0, 0.35 * q, 0.1)))
            p.to(f"foot.{n}", turn(z=math.degrees(z)) @ turn(y=pitch))

    m.info["stride"] = STRIDE
    m.info["look"] = {"neck": 0.35, "head": 0.55}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", STRIDE / 3.15, walk, True, trail(True, (-5, 0, 0)))
    m.clip("nova_ball", LONG, nova, False, trail(False), hit=HIT, upper="cup")
    m.clip("attack", 0.9, butt, False, trail(False), hit=0.22)
    m.clip("grow", 3.6, grow, False, trail(False))
    m.clip("death", 2.6, wither, False, trail(False, limit=60), fades=[0.1, 2.2])
    m.clip("death2", 2.0, shatter, False)
    m.clip("death3", 2.5, burn, False, trail(False))
