"""How the Dew Lens moves: it hangs like something in water; the wreath never rests, and in the beam it races."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    import plants_dew_lens as D
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    axis = Vector(D.TILT)
    step = 360 / D.THORNS * 3          # three thorns bear a bead each: only then it looks the same again
    roots = [(f"root{i}", rest[f"root{i}"] + Vector((-0.04, 0, -q[3]))) for i, q in enumerate(D.ROOTS)]
    fins = [(f"fin.{s}", rest[f"fin.{s}"] + Vector((-0.65, q * 0.5, 0.05))) for s, q in (("L", 1), ("R", -1))]

    def trail(loop, wind=(0, 0, 0), limit=55, tail=True):
        def after(poses, seconds):
            hang(poses, seconds, roots, loop, stiff=40, damp=4.5, weight=5, wind=wind, limit=limit)
            hang(poses, seconds, fins, loop, stiff=170, damp=9, weight=0, wind=wind, limit=20)
            if tail:
                hang(poses, seconds, [("tail", Vector((-1.2, 0, 0.95)))], loop, stiff=110, damp=8, weight=0, limit=24)
        return after

    def spin(p, deg):
        p.r["wreath"] = Matrix.Rotation(math.radians(deg), 3, axis) @ p.r["wreath"]

    def beads(p, t, turns):
        for i in range(3):
            p.r[f"bead{i}"] = Matrix.Rotation(2 * math.pi * turns * t * (-1 if i == 1 else 1), 3, Vector((0.2 * (i - 1), 0.25, 1)).normalized())

    def idle(p, t):
        b, s = wave(t, 1), wave(t, 1, 0.25)
        p.move("frame", 0.01 * s, 0.02 * wave(t, 1, 0.1), 0.05 * b)
        p.turn("frame", x=2.2 * wave(t, 1, 0.15), y=1.8 * s, z=2.5 * wave(t, 1, 0.4))
        p.move("drop", 0, 0, -0.022 * wave(t, 1, -0.08))
        k = 1 + 0.018 * wave(t, 3)
        p.size("drop", (1 / k ** 0.5, 1 / k ** 0.5, k))
        spin(p, step * t)
        beads(p, t, 1)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{side}", z=q * (1.5 + 1.5 * wave(t, 2)))
            p.turn(f"fin.{side}", x=q * 5 * wave(t, 2, -0.1))
        p.turn("tail", z=7 * wave(t, 1, -0.1), y=4 * wave(t, 2, 0.2))

    def walk(p, t):
        b = wave(t, 1)
        p.move("frame", 0, 0.012 * wave(t, 1, 0.2), 0.03 * b)
        p.turn("frame", x=1.6 * wave(t, 1, 0.2), y=11 + 1.6 * wave(t, 1, 0.3))
        p.move("drop", -0.045, 0, -0.012 * b)
        p.size("drop", (1.05, 0.98, 0.98))
        spin(p, step * t)
        beads(p, t, 1)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{side}", z=q * -5)
            p.turn(f"fin.{side}", x=q * (4 + 9 * wave(t, 1, 0.1)), z=q * 8)
        p.turn("tail", z=9 * wave(t, 1, 0.1), y=-6)

    def attack(p, t):
        """A loop under a steady beam: the claws close, the wreath races, the drop throbs toward them."""
        b = wave(t, 2)
        p.move("frame", -0.02 + 0.006 * wave(t, 4), 0, 0.008 * b)
        p.turn("frame", y=2.5)
        k = 1.05 + 0.045 * b
        p.size("drop", (k * 1.05, k, k))
        p.move("drop", 0.06 + 0.012 * b)
        spin(p, step * t)
        p.size("wreath", 0.93 + 0.02 * wave(t, 2, 0.25))
        beads(p, t, 2)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{side}", z=q * (-9 - 2.0 * b))
            p.turn(f"fin.{side}", x=q * (12 + 2.5 * wave(t, 4)))
        p.turn("tail", y=-8 + 2 * b)

    low = rest["frame"].z

    def wither(p, t):
        """The drop runs out of its setting, and the empty crescent spins down after it."""
        s = t * 1.4
        leak = ease(s, (0.05, 0), (0.45, 1, "in"))
        fall = ease(s, (0.1, 0), (0.95, 1, "in"))
        jolt = settle(s, 0.95, 1, 5, 9)
        p.move("frame", 0.05 * fall, 0, -(low - 0.26) * fall + 0.03 * max(jolt, 0))
        p.turn("frame", x=24 * math.sin(math.pi * min(s / 0.95, 1)) + 9 * fall + 3 * jolt, y=16 * math.sin(math.pi * min(s / 0.95, 1)) - 4 * fall, z=150 * ease(s, (0.05, 0), (0.95, 1, "in"), (1.35, 1.08, "out")))
        k = max(1 - leak, 0.001)
        p.move("drop", 0, 0, -0.55 * leak)
        p.size("drop", (k ** 0.6, k ** 0.6, k ** 0.6 * (1 + 0.9 * math.sin(math.pi * leak))))
        spin(p, step * 1.2 * ease(s, (0, 0), (0.95, 1, "out")))
        w = ease(s, (0.80, 0), (0.98, 1, "in"))
        p.move("wreath", 0.10 * w, 0, -0.20 * w)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{side}", z=q * 16 * leak, y=12 * w)
            p.turn(f"fin.{side}", x=q * (-26 * leak + 10 * jolt))
        p.turn("tail", y=-22 * w, z=16 * fall)

    def shatter(p, t):
        """The drop bursts: the wreath and both claws are thrown apart."""
        s = t * 1.2
        boom = ease(s, (0, 0), (0.07, 1, "out"))
        fall = ease(s, (0.0, 0), (0.12, -0.16, "out"), (0.8, 1, "in"))
        jolt = settle(s, 0.8, 1, 5, 9)
        p.move("frame", -0.35 * ease(s, (0, 0), (0.8, 1, "line")), 0, -(low - 0.30) * fall + 0.02 * max(jolt, 0))
        p.turn("frame", x=-34 * max(fall, 0) + 3 * jolt, y=-58 * boom * (1 - 0.72 * ease(s, (0.3, 0), (0.8, 1))), z=-40 * ease(s, (0, 0), (0.8, 1)))
        p.size("drop", (1 + 0.55 * boom) * max(1 - ease(s, (0.05, 0), (0.16, 1)), 0.001))
        for i in range(3):
            p.r[f"bead{i}"] = turn(z=120 * i)
        g = ease(s, (0.04, 0), (0.75, 1, "line"))
        r = rest["wreath"]
        if s > 0.03:
            far = ease(s, (0.04, 0), (0.75, 1, "line"), (1.15, 1.2, "out"))
            p.put("wreath", (r.x + 0.75 * far, r.y + 0.35 * far, r.z + 0.7 * 4 * g * (1 - g) - (r.z - 0.12) * g * g), turn(x=350 * g, y=23 + 180 * g * (1 - g), z=80 * far))
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{side}", z=q * (38 * boom - 10 * max(fall, 0)), y=16 * max(fall, 0) * q)
            p.turn(f"fin.{side}", x=q * (30 * boom - 44 * max(fall, 0)))
        p.turn("tail", z=-30 * boom + 14 * jolt)

    m.info["air"] = True
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", 1.4, walk, True, trail(True, (-7, 0, 0)))
    m.clip("attack", 0.7, attack, True, trail(True), hit=0.0)
    m.clip("death", 1.4, wither, False, trail(False))
    m.clip("death2", 1.2, shatter, False, trail(False, tail=False))
