"""How the Gunship moves: it swims. The tail sways behind the hull in two joints, the screws lean where it wants to go, and the rider
goes with it, a little late."""
import math

from mathutils import Vector

from men import turn
from model import ease, hang, settle, tear, wave


def clips(m, scarf):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def spin(p, turns, lean=0.0, roll=0.0):
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"screw.{s}", z=q * 360 * turns)
            p.turn(f"arm.{s}", y=lean, x=roll)

    def hold(p):
        """Hands stay on the horns, whatever his back does."""
        for s, q in (("L", 1), ("R", -1)):
            p.reach(f"arm.up.{s}", f"fore.{s}", f"hand.{s}", p.point("hull", rest[f"hand.{s}"]), (-0.3, q, -0.5))

    def swim(p, t, wide=6.0, beats=1, late=0.0):
        p.turn("hull", z=-0.28 * wide * wave(t, beats, late))
        p.turn("tail1", z=wide * wave(t, beats, late - 0.13)).turn("tail2", z=1.9 * wide * wave(t, beats, late - 0.27))

    def sit(p, low=0.0, nod=0.0, yaw=0.0, up=0.0):
        p.turn("hips", y=4 * low)
        p.turn("chest", y=12 * low - 8 * up)
        p.turn("head", y=nod - 9 * low + 5 * up, z=yaw)
        hold(p)

    def trailing(loop, wind):
        def after(poses, s):
            hang(poses, s, scarf, loop, stiff=14, damp=3.2, weight=6.0, wind=wind, limit=85)
        return after

    def idle(p, t):
        """It hangs in the stream and works its jaw; he looks down to the left, to the right."""
        p.move("hull", 0, 0.012 * wave(t, 1, 0.3), 0.035 * wave(t, 1))
        swim(p, t, 5.0, 2)
        p.turn("hull", x=2.5 * wave(t, 1, 0.1), y=1.5 * wave(t, 1, 0.35))
        p.turn("jaw", y=3 + 4 * ease(t, (0.40, 0), (0.46, 1), (0.56, 0), (0.62, 0.8), (0.72, 0)))
        spin(p, 8, 2 * wave(t, 1, 0.2), 2 * wave(t, 1, 0.5))
        yaw = ease(t, (0.10, 0), (0.18, 38), (0.36, 38), (0.46, -36), (0.68, -36), (0.78, 0))
        sit(p, 0.15 * wave(t, 2), 10 * abs(yaw) / 38, yaw)

    def walk(p, t):
        p.move("hull", 0, 0, 0.018 * wave(t, 2))
        swim(p, t, 9.0, 1)
        p.turn("hull", y=9, x=2.5 * wave(t, 1, 0.2))
        p.turn("jaw", y=2)
        spin(p, 3, 15, 0)
        sit(p, 1.0 + 0.1 * wave(t, 2), -4)

    def attack(p, t):
        """The jaw snaps open, both tubes jump back, the whole fish is pushed along its own length."""
        s = t * 0.75
        hit = 0.05
        k = ease(s, (0, 0), (hit, 0.10), (hit + 0.03, 1, "out"), (0.60, 0))
        j = settle(s, hit + 0.03, 1, 4, 7)
        for side, late in (("L", 0.0), ("R", 0.045)):
            q = ease(s, (0, 0), (hit + late - 0.01, 0), (hit + late + 0.03, 1, "out"), (0.55, 0))
            p.move(f"tube.{side}", -0.17 * q, 0, 0.0).turn(f"tube.{side}", y=-5 * q)
        p.move("hull", -0.10 * k, 0, 0.03 * k).turn("hull", y=-7 * k - 1.5 * j)
        p.turn("jaw", y=24 * ease(s, (0, 0), (0.04, 1, "out"), (0.16, 0.8), (0.24, 0, "in")))
        p.turn("tail1", y=8 * k, z=5 * j).turn("tail2", y=10 * k, z=9 * j)
        spin(p, 2, -8 * k)
        sit(p, 0.5 * ease(s, (0, 0), (0.05, 1), (0.5, 0)), 9 * k)

    def cloak(p, t):
        """He ducks under his hood, the fish shakes itself from snout to tail and is gone; or is there again."""
        s = t * 0.8
        k = ease(s, (0, 0), (0.14, 1, "out"), (0.45, 1), (0.8, 0))
        run = lambda late: math.sin((s - late) * 34) * ease(s, (late, 0), (late + 0.08, 1), (late + 0.30, 0))
        p.turn("hull", x=10 * run(0.05)).move("hull", 0, 0, -0.05 * k)
        p.turn("tail1", z=14 * run(0.12), x=6 * run(0.12)).turn("tail2", z=26 * run(0.20))
        p.turn("jaw", y=8 * k)
        spin(p, 3, 0, 0)
        sit(p, 2.1 * k, 16 * k)

    def death(p, t):
        """One screw stops: it turns over round the other, slaps down on its side and beats once more with the tail."""
        s = t * 1.7
        fall = ease(s, (0.05, 0), (0.92, 1, "in"))
        j = settle(s, 0.92, 1, 5, 8)
        p.move("hull", 0.1 * math.sin(s * 6) * (1 - fall), -0.15 * fall, -0.27 * fall + 0.05 * abs(j))
        p.turn("hull", x=-112 * ease(s, (0.1, 0), (0.95, 1)) + 6 * j, z=210 * ease(s, (0, 0), (0.95, 1)), y=18 * math.sin(math.pi * min(s / 0.92, 1)))
        flap = ease(s, (1.05, 0), (1.18, 1, "out"), (1.32, 0, "in")) - 0.5 * ease(s, (1.36, 0), (1.45, 1), (1.56, 0))
        p.turn("tail1", z=16 * math.sin(s * 11) * (1 - fall) + 18 * flap).turn("tail2", z=26 * math.sin(s * 11 - 1) * (1 - fall) + 30 * flap)
        p.turn("jaw", y=20 * ease(s, (0.7, 0), (1.0, 1)))
        p.turn("screw.L", z=900 * ease(s, (0, 0), (1.0, 1, "out"))).turn("screw.R", z=-120 * ease(s, (0, 0), (0.4, 1, "out")))
        p.turn("arm.R", x=-38 * ease(s, (0.85, 0), (1.0, 1, "out"))).turn("arm.L", x=16 * ease(s, (0.9, 0), (1.05, 1, "out")))
        off = ease(s, (0.80, 0), (1.2, 1, "out"))
        p.turn("hips", x=14 * off).turn("chest", y=34 * off, x=10 * off).turn("head", y=26 * off, z=20 * off)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.up.{side}", y=-50 * off, x=q * 22 * off)
    torn = {}

    def burst(p, t):
        s = t * 1.6
        tear(p, s, torn, [("hull", (0.2, 0.3, 1.8), (150, 30, 70), 0.20, turn(x=168, z=35)), ("tail1", (-1.9, -0.5, 2.9), (200, 60, 200), 0.14, turn(x=84, z=-40)), ("jaw", (1.9, 0.5, 2.7), (90, 300, 60), 0.05, turn(x=176, z=20)),
                          ("screw.L", (0.5, 2.2, 3.9), (120, 60, 700), 0.05, turn(x=12)), ("screw.R", (-0.3, -2.3, 3.5), (-100, 60, -700), 0.05, turn(x=-168)), ("tube.L", (1.3, 1.1, 3.1), (100, 420, 60), 0.10, turn(z=70)),
                          ("tube.R", (-1.1, -1.2, 3.4), (100, -380, 60), 0.10, turn(z=-110)), ("hips", (-0.6, 0.8, 4.4), (60, -330, 50), 0.11, turn(y=80, z=150))])

    def burnt(p, t):
        """The sails burn off their masts; without them it sinks like a stone, nose first, the rider clinging on."""
        s = t * 1.8
        k = ease(s, (0.0, 0), (0.55, 1))
        fall = ease(s, (0.15, 0), (0.92, 1, "in"))
        j = settle(s, 0.92, 1, 5, 8)
        nose = ease(s, (0.1, 0), (0.75, 1), (0.92, 0.9), (1.25, 0.10, "in"))
        for side, q in (("L", 1), ("R", -1)):
            p.size(f"screw.{side}", (1 - 0.72 * k, 1 - 0.72 * k, 1)).turn(f"screw.{side}", z=q * 700 * ease(s, (0, 0), (0.9, 1, "out")))
            p.turn(f"arm.{side}", x=-q * 20 * ease(s, (0.9, 0), (1.05, 1, "out")))
        p.move("hull", 0, 0, -0.27 * fall + 0.15 * nose * fall)
        p.turn("hull", y=36 * nose + 2 * j, x=9 * math.sin(s * 23) * (1 - fall) + 9 * ease(s, (1.0, 0), (1.3, 1)))
        p.turn("tail1", y=-10 * nose, z=14 * math.sin(s * 26) * (1 - 0.8 * fall)).turn("tail2", z=22 * math.sin(s * 26 - 1) * (1 - 0.8 * fall))
        p.turn("jaw", y=26 * ease(s, (0.05, 0), (0.2, 1), (0.9, 0.8), (1.0, 0.3)))
        bow = ease(s, (1.1, 0), (1.6, 1))
        sit(p, 1.3 * k, 24 * bow + 8 * k, 14 * bow)
    m.clip("idle", 4.0, idle, True, trailing(True, (-2.0, 0.4, 0)))
    m.clip("walk", 1.0, walk, True, trailing(True, (-14, 0, 2)))
    m.clip("attack", 0.75, attack, False, trailing(False, (-2.0, 0.4, 0)), hit=0.06)
    m.clip("cloak_ship", 0.8, cloak, False, trailing(False, (-2.0, 0.4, 0)), hit=0.14, upper="hull")
    m.clip("death", 1.7, death, False, trailing(False, (0, 0, 4)))
    m.clip("death2", 1.6, burst, False)
    m.clip("death3", 1.8, burnt, False, trailing(False, (0, 0, 5)))
