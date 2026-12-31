"""How the Thornblade moves: low and springy, the blade leading and everything of leaf coming after."""
import math

from mathutils import Matrix, Vector

from model import ease, frame, hang, settle, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def keys(t, *k):
    """A direction or place through (time, (x, y, z)[, how]) keys."""
    return Vector([ease(t, *[(q[0], q[1][i], *q[2:]) for q in k]) for i in range(3)])


def clips(m):
    import thornblade as T
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    fore_r = Vector(T.FORE * T.R)
    flat = Vector((0, 0, 1))
    leafs = [("tab", rest["tab"] + Vector((0.02, 0, -0.36))), ("tass.L", rest["tass.L"] + Vector((-0.02, 0.10, -0.34))), ("tass.R", rest["tass.R"] + Vector((-0.02, -0.10, -0.34)))]
    tails = []
    for s, q in (("", 0), (".L", 1), (".R", -1)):
        p = [rest[f"tail{i}{s}"] for i in (1, 2, 3)] + [Vector(T.TAIL[3]) if not s else Vector(m.side(3) * (1, q, 1))]
        tails += [(f"tail{i + 1}{s}", p[i + 1]) for i in range(3)]

    def trail(loop, wind=(0, 0, 0), heavy=1.0, floor=0.03):
        def after(poses, seconds):
            hang(poses, seconds, tails, loop, stiff=70 * heavy, damp=6.5 * heavy, weight=2.5, wind=wind, limit=65, floor=floor)
            hang(poses, seconds, leafs, loop, stiff=95, damp=7, weight=3, wind=[w * 0.6 for w in wind], limit=55, floor=floor)
            hang(poses, seconds, [(f"pad.{s}", rest[f"pad.{s}"] + Vector((0, q * 0.33, 0.0))) for s, q in (("L", 1), ("R", -1))], loop, stiff=330, damp=13, weight=0, limit=16)
        return after

    def feet(p, spots):
        for s, (x, y, z, pitch, yaw) in spots.items():
            q = 1 if s == "L" else -1
            p.reach(f"thigh.{s}", f"shin.{s}", f"foot.{s}", (x, y, rest[f"foot.{s}"].z + z), (1, q * 0.25, 0.15))
            p.to(f"foot.{s}", turn(y=pitch, z=yaw))

    def sword(p, at, way, face, pole=(-0.5, -1, -0.5)):
        """The fist at a place, the blade pointing `way`, its flat looking to `face`."""
        p.reach("arm.R", "fore.R", "hand.R", at, pole)
        p.to("hand.R", frame(Vector(way), Vector(face)) @ frame(fore_r, flat).transposed())

    def claw(p, at, pole=(-0.6, 1, -0.4), curl=(0, 0, 0)):
        p.reach("arm.L", "fore.L", "hand.L", at, pole)
        p.turn("hand.L", *curl)

    def lift(p, k=0.3):
        for s in "LR":
            q = p.r[f"arm.{s}"].to_quaternion()
            p.r[f"pad.{s}"] = Matrix.Identity(3).to_quaternion().slerp(q, k).to_matrix()

    guard = {"at": (0.27, -0.40, 0.80), "way": (0.72, -0.42, 0.42), "face": (-0.25, 0.35, 1.0)}

    def idle(p, t):
        b, s = wave(t, 2), wave(t, 1, 0.1)
        look = ease(t, (0, 0), (0.1, 0), (0.2, 28), (0.42, 32), (0.52, -22), (0.74, -24), (0.86, 0), (1, 0))
        p.move("hips", 0.006 * s, 0.014 * s, -0.052 - 0.006 * b)
        p.turn("hips", y=3, z=14)
        p.turn("chest", x=-2 * s, y=6 - 2.2 * b, z=-6 + 0.2 * look)
        p.move("chest", 0, 0, 0.005 * b)
        p.to("head", turn(x=1.5 * s, y=4 + 1.5 * b, z=0.9 * look))
        feet(p, {"L": (0.16, 0.19, 0, 0, 16), "R": (-0.20, -0.20, 0, 0, -30)})
        sway = 0.012 * wave(t, 2, -0.1)
        sword(p, Vector(guard["at"]) + Vector((0.01 * s, 0, sway)), Vector(guard["way"]) + Vector((0, 0.03 * s, 2.2 * sway)), guard["face"])
        claw(p, Vector((0.17, 0.36, 0.78 + sway)), curl=(0, 14 + 8 * wave(t, 1, 0.3), 0))
        lift(p)

    stride, ground = 1.26, 0.36

    def foot(t, stride=stride, ground=ground, high=0.24):
        t %= 1.0
        front = 0.24
        if t < ground:
            s = t / ground
            return front - stride * ground * s, 0.13 * max(0, s - 0.6) ** 1.3, ease(s, (0, -10), (0.2, 0), (0.6, 3), (1, 42))
        s = (t - ground) / (1 - ground)
        return ease(s, (0, front - stride * ground), (0.8, front + 0.08), (1, front)), ease(s, (0, 0.039), (0.4, high), (0.8, 0.10), (1, 0.0)), ease(s, (0, 42), (0.35, 66), (0.8, -16), (1, -10))

    def run(p, t, lean, low, blade, far=1.0):
        bob = math.cos(4 * math.pi * (t - ground / 2))
        swing = math.cos(2 * math.pi * (t - 0.02))
        p.move("hips", 0.012 * bob, 0.012 * math.sin(2 * math.pi * (t + 0.08)), -low - 0.036 * bob)
        p.turn("hips", x=-4 * math.sin(2 * math.pi * (t + 0.08)), y=lean * 0.55, z=-12 * swing)
        p.turn("chest", x=3 * math.sin(2 * math.pi * (t + 0.02)), y=lean * 0.55 + 2.5 * bob, z=20 * math.cos(2 * math.pi * (t - 0.07)) - 5)
        p.to("head", turn(x=2 * swing, y=6 + lean * 0.12 + 2.5 * math.cos(4 * math.pi * (t - 0.3)), z=2 * swing))
        spots = {}
        for s, ph, q in (("L", 0, 1), ("R", 0.5, -1)):
            x, z, pitch = foot(t + ph, stride * far)
            spots[s] = (x, q * 0.12, z, pitch, q * 5)
        feet(p, spots)
        late = math.cos(2 * math.pi * (t - 0.09))
        sword(p, *blade(late, bob))
        at = p.point("chest", rest["arm.L"] + Vector((0.08 - 0.19 * late, 0.16, -0.27 + 0.07 * abs(late))))
        claw(p, at, curl=(0, 20 * late, 0))
        lift(p, 0.25)

    def walk(p, t):
        # the blade trails low at his side, its point behind
        run(p, t, 22, 0.075, lambda late, bob: (p.point("chest", rest["arm.R"] + Vector((-0.05 + 0.09 * late, -0.17, -0.33 + 0.012 * bob))), (-0.80, -0.38, 0.10 + 0.05 * late), (-0.1, 0.25, 1)))

    def charge(p, t):
        # and in the charge it points where he is going
        run(p, t, 40, 0.12, lambda late, bob: (p.point("chest", rest["arm.R"] + Vector((0.15 + 0.03 * late, -0.12, -0.06 + 0.012 * bob))), (1.0, 0.10, 0.02 + 0.03 * bob), (0, -0.55, 1)), 1.35)

    def attack(p, t):
        s = t * 0.85
        a, b = 0.22, 0.48
        # one: down from the right shoulder to the left hip. two: back up and across, with the whole body turning
        wind1, cut1 = ease(s, (0, 0), (0.13, 1, "out"), (0.20, 1), (0.24, 0, "in")), ease(s, (0.13, 0), (a, 0.75, "in"), (0.30, 1, "out"))
        wind2, cut2 = ease(s, (0.27, 0), (0.38, 1), (0.48, 0, "in")), ease(s, (0.37, 0), (b, 0.72, "in"), (0.58, 1, "out"))
        back = ease(s, (0.62, 0), (0.85, 1))
        go = 1 - back
        yaw = -34 * wind1 + 40 * cut1 * go + 10 * wind2 - 78 * cut2 * go
        crouch = 0.05 + (0.03 * wind1 + 0.075 * cut1 - 0.03 * cut2) * go
        p.move("hips", (-0.05 * wind1 + 0.13 * cut1 + 0.05 * cut2) * go, 0.0, -crouch)
        p.turn("hips", y=3 + (-5 * wind1 + 11 * cut1 - 6 * cut2) * go, z=14 * back + yaw * 0.42)
        p.turn("chest", x=(7 * wind1 - 9 * cut1 + 16 * cut2) * go, y=6 * back + (-10 * wind1 + 20 * cut1 - 14 * cut2) * go, z=-6 * back + yaw * 0.62)
        p.to("head", turn(x=(-4 * cut1 + 7 * cut2) * go, y=5 + 5 * cut1 * go, z=yaw * 0.16))
        step_ = ease(s, (0.08, 0), (0.22, 1), (0.62, 1), (0.84, 0))
        hop = 0.07 * math.sin(math.pi * ease(s, (0.08, 0), (0.22, 1, "line"))) + 0.05 * math.sin(math.pi * ease(s, (0.64, 0), (0.84, 1, "line")))
        drag = ease(s, (0.36, 0), (0.48, 1), (0.66, 1), (0.85, 0))
        feet(p, {"L": (0.16 + 0.20 * step_, 0.19, hop, -10 * hop / 0.07, 16), "R": (-0.20 + 0.06 * drag, -0.20 - 0.03 * drag, 0, 18 * drag, -30 - 14 * drag)})
        c = lambda x, y, z: Vector((x, y, z))
        at = keys(s, (0, guard["at"]), (0.13, (0.02, -0.40, 1.27), "out"), (0.17, (0.06, -0.38, 1.25)), (a, (0.50, -0.10, 0.93), "in"), (0.30, (0.34, 0.26, 0.70), "out"), (0.385, (0.26, 0.30, 0.76)),
                  (b, (0.55, -0.10, 0.99), "in"), (0.58, (0.20, -0.52, 1.18), "out"), (0.66, (0.16, -0.52, 1.15)), (0.85, guard["at"]))
        way = keys(s, (0, guard["way"]), (0.13, (-0.62, -0.25, 0.80), "out"), (0.17, (-0.60, -0.2, 0.82)), (a, (0.95, 0.10, 0.10), "in"), (0.30, (0.15, 0.95, -0.32), "out"), (0.385, (-0.25, 0.95, -0.14)),
                   (0.445, (0.55, 0.80, 0.02), "in"), (b, (1.0, 0.0, 0.12), "line"), (0.58, (-0.10, -0.95, 0.42), "out"), (0.66, (-0.14, -0.93, 0.42)), (0.85, guard["way"]))
        face = keys(s, (0, guard["face"]), (0.13, (-0.4, -0.6, -0.6)), (0.17, (0.3, -0.7, 0.4)), (a, (0.0, -0.75, 0.75)), (0.30, (0.3, 0.2, 1)), (b, (0, 0.35, 1)), (0.58, (0.3, 0.2, 1)), (0.85, guard["face"]))
        if way.length < 0.2:
            way = Vector((0, 0, 1))
        sword(p, at, way, face)
        claw(p, c(0.17, 0.36, 0.78) + Vector((-0.20 * cut1 + 0.05 * wind1, 0.12 * cut1 + 0.05 * cut2, 0.12 * cut1 + 0.18 * cut2)) * go, curl=(0, 14, 0))
        lift(p, 0.38)

    def stick(p, s, start, hit, to, way, face):
        """The blade leaves the fist, falls and stays."""
        if s <= start:
            stick.at, stick.R = p.world("blade")[1], p.world("blade")[0]
            return
        a, b = ease(s, (start, 0), (hit, 1, "in")), ease(s, (start, 0), (hit, 1, "line"))
        R1 = frame(Vector(way), Vector(face)) @ frame(fore_r, flat).transposed()
        x = stick.at.lerp(Vector(to), b)
        shake = settle(s, hit, 3, 9, 9)
        p.put("blade", (x.x, x.y, stick.at.z + (to[2] - stick.at.z) * a + 0.16 * math.sin(math.pi * b)), turn(y=shake) @ stick.R.to_quaternion().slerp(R1.to_quaternion(), b).to_matrix())

    def wither(p, t):
        """The light goes out of him: sinks on one knee, leans on his blade, and dries where he kneels."""
        s = t * 1.7
        a = ease(s, (0.05, 0), (0.48, 1, "in"))
        b = ease(s, (0.75, 0), (1.35, 1))
        jolt = settle(s, 0.48, 1, 4, 8)
        hit = ease(s, (0, 0), (0.08, 1, "out"), (0.32, 0))
        p.move("hips", -0.05 * hit - 0.05 * a, 0, -0.05 - 0.33 * a - 0.05 * b + 0.012 * jolt)
        p.turn("hips", x=3 * b, y=-8 * hit + 12 * a + 5 * b, z=10)
        p.turn("chest", x=6 * b, y=-12 * hit + 12 * a + 13 * b + 5 * jolt, z=-6 - 10 * b)
        p.to("head", turn(x=10 * b, y=-14 * hit + 20 * a + 30 * b + 7 * jolt, z=12 * b))
        # right knee down, left foot stands
        feet(p, {"L": (0.24, 0.17, 0, 0, 14), "R": (-0.36 - 0.05 * a, -0.17, 0.02 * a, 62 * a, -10)})
        plant = ease(s, (0.10, 0), (0.44, 1, "in"))
        grip = Vector(guard["at"]).lerp(Vector((0.46, -0.30, 0.82)), plant) + Vector((-0.02, 0, -0.06 * b))
        way = Vector(guard["way"]).normalized().lerp(Vector((0.55, -0.1, 0.55)), math.sin(math.pi * plant) * 0.4).slerp(Vector((0.12, -0.10, -1)), plant) if plant < 1 else Vector((0.12, -0.10, -1))
        sword(p, grip, way, Vector((-0.25, 0.35, 1.0)).lerp(Vector((1, 0.4, 0)), plant))
        p.move("blade", *(fore_r * (-0.42 * plant)))
        claw(p, Vector((0.17, 0.36, 0.78)).lerp(Vector((0.18, 0.26, 0.36)), a) + Vector((0, 0, -0.08 * b)), curl=(0, 40 * b, 0))
        lift(p, 0.3)
        for q, side in ((1, "L"), (-1, "R")):
            p.turn(f"pad.{side}", x=-q * 26 * b)

    def shatter(p, t):
        """Broken: thrown back, the helm off, the limbs apart, the blade point down in the ground."""
        s = t * 1.2
        fly = ease(s, (0, 0), (0.46, 1, "line"))
        fall = lambda z, up, end=0.46: up * 4 * fly * (1 - fly) - z * fly * fly
        hop = settle(s, 0.46, 1, 4, 9)
        p.move("hips", -0.42 * fly, 0.03 * fly, fall(0.58, 0.10) + 0.02 * max(hop, 0))
        p.turn("hips", x=-12 * fly, y=-78 * ease(s, (0, 0), (0.46, 1, "in")) - 3 * hop, z=16 * fly)
        p.turn("chest", x=10 * fly, y=-16 * ease(s, (0, 0), (0.1, 1, "out"), (0.46, 0.2)), z=-18 * fly)
        # the helm flies on its own
        g = ease(s, (0.02, 0), (0.62, 1, "line"))
        roll = ease(s, (0.02, 0), (0.62, 0.8, "line"), (1.0, 1, "out"))
        if s > 0.02:
            at = Vector((0, 0, 1.12)) + Vector((-0.62 * roll, 0.52 * roll, 0))
            p.put("head", (at.x, at.y, 1.12 + 0.35 * 4 * g * (1 - g) * 0.6 - 0.98 * g * g), turn(x=-70 * roll, y=-215 * roll, z=60 * roll))
        for side, q, k in (("L", 1, 1.0), ("R", -1, 0.8)):
            p.turn(f"thigh.{side}", x=q * 20 * fly, y=(-34 * math.sin(math.pi * fly) - 6 * fly) * k)
            p.turn(f"shin.{side}", y=(40 * math.sin(math.pi * fly) + 26 * fly) * k)
            p.turn(f"foot.{side}", y=20 * fly, x=q * 25 * fly)
            p.turn(f"arm.{side}", x=q * 52 * fly, y=-52 * fly * (1.2 - k))
            p.turn(f"fore.{side}", x=q * -10 * fly, y=-22 * fly)
        # one arm of roots breaks off
        if s > 0.03:
            g2 = ease(s, (0.03, 0), (0.55, 1, "line"))
            sh = Vector(rest["arm.L"]).lerp(Vector((-0.10, 0.92, 0.07)), ease(s, (0.03, 0), (0.55, 0.9, "line"), (0.8, 1, "out")))
            p.put("fore.L", (sh.x, sh.y, rest["fore.L"].z + 0.5 * g2 * (1 - g2) * 2 - (rest["fore.L"].z - 0.075) * g2 * g2), turn(x=-160 * g2, y=70 * g2, z=-70 * g2))
        for q, side in ((1, "L"), (-1, "R")):
            p.turn(f"pad.{side}", x=q * 28 * ease(s, (0, 0), (0.1, 1, "out"), (0.5, 0.2)))
        stick(p, s, 0.04, 0.50, (0.42, -0.42, 0.92), (0.22, -0.10, -1), (1, 0.3, 0.2))

    m.info["stride"] = stride
    m.clip("idle", 5.0, idle, True, trail(True, (-0.8, 0.5, 0)))
    m.clip("walk", 0.4, walk, True, trail(True, (-14, 0, 0)))
    m.clip("charge", 0.32, charge, True, trail(True, (-26, 0, 0)), stride=round(stride * 1.35, 2))
    m.clip("attack", 0.85, attack, False, trail(False), hit=0.22, hit2=0.48)
    m.clip("death", 1.7, wither, False, trail(False, heavy=0.8), fades=[0.3, 1.5])
    m.clip("death2", 1.2, shatter, False, trail(False, heavy=1.5))
