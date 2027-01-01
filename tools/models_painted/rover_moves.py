"""How the Rover moves: two great wheels, a hull that rocks between them like a cart, a falcon that looks about by itself."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, hang, settle, tear, wave


def clips(m, flag):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def wheels(p, turns):
        for s in "LR":
            p.turn(f"wheel.{s}", y=360 * turns)
        p.turn("tail", y=720 * turns)

    def trailing(loop, wind):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=3.0, weight=2.0, wind=wind, limit=75)
        return after

    def falcon(p, out=0.0, lift=0.0, yaw=0.0, nod=0.0, tilt=0.0):
        """out: how far he stretches; lift: how far the hood has flown open."""
        p.move("neck", 0.02 * out, 0, 0.05 * out)
        p.turn("neck", y=10 * out)
        p.move("eye", 0.10 * out, 0, 0.02 * out)
        p.turn("eye", x=tilt, y=nod - 10 * out, z=yaw)
        p.turn("hood", y=9 - 84 * lift)
        p.move("hood", -0.03 * lift, 0, 0.02 * lift)

    def idle(p, t):
        """He looks about in jerks, as birds do; once he shakes his plume."""
        p.move("hull", 0, 0, 0.006 * wave(t, 2))
        yaw = ease(t, (0.08, 0), (0.12, 32, "out"), (0.34, 32), (0.38, -26, "out"), (0.60, -26), (0.64, 0, "out"))
        tilt = ease(t, (0.18, 0), (0.22, 16, "out"), (0.30, 16), (0.35, 0), (0.46, 0), (0.50, -14, "out"), (0.58, 0))
        shake = math.sin(t * 190) * ease(t, (0.74, 0), (0.78, 1), (0.86, 0))
        falcon(p, 0.08 * wave(t, 2, 0.2), 0.10 * ease(t, (0.1, 0), (0.14, 1), (0.6, 1), (0.66, 0)), yaw, -4 + 3 * wave(t, 1), tilt + 9 * shake)
        for s in "LR":
            p.turn(f"quiver.{s}", y=1.2 * wave(t, 2, 0.1))

    def ride(p, t, hard=1.0):
        wheels(p, t)
        b = wave(t, 2)
        p.move("hull", 0, 0, 0.022 * b * hard + 0.010 * wave(t, 5) * hard)
        p.turn("hull", x=1.6 * wave(t, 1) * hard, y=1.7 * wave(t, 2, 0.20) * hard - 1.0)
        p.turn("fork", z=5 * wave(t, 1, 0.3), y=-2.0 * wave(t, 2, 0.20))
        p.turn("lance", y=-7 + 4 * wave(t, 2, 0.1), x=3 * wave(t, 1, 0.2))
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"quiver.{s}", y=2.0 * wave(t, 2, 0.35), x=q * 1.5 * wave(t, 2, 0.1))
        p.move("neck", 0, 0, -0.016 * wave(t, 2, -0.05) * hard)       # his head stays level while the cart jolts

    def walk(p, t):
        ride(p, t)
        falcon(p, 0.25, 0.0, 0, -2 - 2 * wave(t, 2, 0.20))

    def locked(p, t):
        """He has his prey: the hood stays up, the eye trembles with holding on."""
        p.move("hull", 0, 0, 0.006 * wave(t, 2))
        falcon(p, 1.0 + 0.06 * wave(t, 2), 1.0 + 0.05 * wave(t, 3), 1.2 * wave(t, 5), 2, 0)
        k = 1.0 + 0.03 * wave(t, 4)
        p.size("eye", k)

    def hunt(p, t):
        ride(p, t)
        falcon(p, 1.0 + 0.05 * wave(t, 2), 1.0 + 0.06 * wave(t, 4), 0, 2 - 2 * wave(t, 2, 0.20))

    def attack(p, t):
        """Both quivers jump back in turn, the left one first; the falcon ducks under the smoke."""
        s = t * 0.6
        hit = 0.04
        for side, q, late in (("L", 1, 0.0), ("R", -1, 0.05)):
            k = ease(s, (0, 0), (hit + late, 0), (hit + late + 0.03, 1, "out"), (0.50, 0))
            j = settle(s, hit + late + 0.03, 0.25, 5, 9)
            p.move(f"quiver.{side}", -0.15 * k, 0, 0.02 * k).turn(f"quiver.{side}", y=-12 * k - 5 * j, x=-4 * q * k)
        k = ease(s, (0, 0), (hit, 0.25), (hit + 0.05, 1, "out"), (0.55, 0))
        p.move("hull", -0.03 * k, 0, 0.0).turn("hull", y=-3.5 * k)
        falcon(p, 0.2 - 0.9 * k, 0.12 * k, 0, 8 * k)
        p.turn("lance", y=8 * k)

    def lock_on(p, t):
        """A jerk, the hood flies up, he stretches, the eye flares."""
        s = t * 0.7
        up = ease(s, (0.0, 0), (0.07, -0.12), (0.16, 1.18, "out"), (0.26, 0.95), (0.36, 1))
        out = ease(s, (0.0, 0), (0.08, -0.7), (0.20, 1.35, "out"), (0.34, 1))
        falcon(p, out, up, 0, 2 * up, 10 * ease(s, (0.05, 0), (0.12, 1), (0.25, 0)))
        p.size("eye", 1 + 0.20 * ease(s, (0.10, 0), (0.18, 1, "out"), (0.40, 0)))
        for side in "LR":
            p.turn(f"quiver.{side}", y=-10 * ease(s, (0.05, 0), (0.16, 1, "out"), (0.45, 0)))

    def strike(p, t):
        """The same with the eye fast on its prey: only the quivers kick, shot upon shot."""
        locked(p, 0)
        s = t * 0.4
        for side, q, late in (("L", 1, 0.0), ("R", -1, 0.05)):
            k = ease(s, (0, 0), (0.02 + late, 0), (0.05 + late, 1, "out"), (0.38, 0))
            p.move(f"quiver.{side}", -0.13 * k, 0, 0.02 * k).turn(f"quiver.{side}", y=-11 * k, x=-4 * q * k)
        k = ease(s, (0, 0), (0.06, 1, "out"), (0.36, 0))
        p.move("hull", -0.02 * k, 0, 0).turn("hull", y=-2 * k)
        p.turn("eye", y=-8 + 5 * k).turn("neck", y=10 - 9 * k)
    wreck = {}

    def death(p, t):
        """The left wheel leaves and rolls on alone; the hull drops on its axle and the falcon's head sinks."""
        s = t * 1.7
        drop = ease(s, (0.05, 0), (0.30, 1, "in"))
        j = settle(s, 0.30, 1, 5, 8)
        p.turn("hull", x=-27 * drop + 5 * j, y=6 * drop, z=14 * ease(s, (0.05, 0), (0.45, 1, "out")))
        p.move("hull", 0.10 * ease(s, (0, 0), (0.5, 1, "out")), 0.05 * drop, -0.20 * drop - 0.02 * j)
        go = ease(s, (0.05, 0), (1.25, 1, "out"))
        fall = ease(s, (0.75, 0), (1.25, 1, "in"))
        k = settle(s, 1.25, 1, 6, 9)
        p.put("wheel.L", rest["wheel.L"] + Vector((1.15 * go, 0.45 * go * go + 0.32 * fall, -(rest["wheel.L"].z - 0.07) * fall)), turn(z=30 * go) @ turn(x=-88 * fall + 7 * k) @ turn(y=360 * 1.15 * go / 3.14))
        p.turn("wheel.R", y=40 * go, x=-9 * drop).move("wheel.R", 0.06 * go, 0.03, 0)
        p.turn("fork", z=35 * drop)
        falcon(p, -0.9 * ease(s, (0.3, 0), (1.1, 1)), -0.1, 24 * ease(s, (0.4, 0), (1.1, 1)), 38 * ease(s, (0.4, 0), (0.95, 1, "in")) - 6 * settle(s, 0.95, 1, 5, 7), 14 * drop)
        p.turn("house", z=-30 * ease(s, (0.1, 0), (0.9, 1)))
        p.turn("quiver.L", y=30 * drop + 8 * j).turn("quiver.R", y=-14 * drop)
        p.turn("lance", x=-18 * drop + 10 * j, y=-20 * drop)

    def burst(p, t):
        """The rockets go off in their quivers."""
        s = t * 1.6
        tear(p, s, wreck, [("hull", (0.1, 0.2, 2.2), (30, -40, 60), 0.30, turn(x=12, y=8, z=40)), ("wheel.L", (0.9, 2.1, 3.4), (260, 420, 60), 0.07, turn(x=86)), ("wheel.R", (-0.6, -2.3, 3.0), (-240, 380, 90), 0.07, turn(x=-87)),
                           ("quiver.L", (1.3, 1.6, 4.0), (380, 400, 100), 0.13, turn(z=60)), ("quiver.R", (-1.5, -1.0, 4.4), (-300, 460, 100), 0.13, turn(z=-130)), ("eye", (1.5, -0.5, 4.8), (200, 500, 150), 0.15, turn(x=70, z=-20)),
                           ("hood", (0.2, 1.1, 5.2), (300, 320, 200), 0.10, turn(x=170)), ("tail", (-1.9, 0.5, 2.8), (200, 500, 0), 0.05, turn(x=86)), ("lance", (-1.1, 0.9, 3.6), (300, 200, 90), 0.03, turn(y=-88, z=70))])

    def burnt(p, t):
        """The spokes burn through: he settles between his wheels, the falcon cries out and bows."""
        s = t * 1.9
        k = ease(s, (0.25, 0), (1.05, 1, "in"))
        j = settle(s, 1.05, 1, 5, 8)
        shiver = math.sin(s * 42) * ease(s, (0, 0), (0.1, 1), (0.9, 0.5), (1.1, 0))
        p.move("hull", 0, 0, -0.235 * k + 0.02 * j)
        p.turn("hull", x=1.6 * shiver, y=-7 * k + 2 * j)
        for side, q in (("L", 1), ("R", -1)):                       # the wheels lean out from the hull as the axle sags
            fall = ease(s, (0.6, 0), (1.15, 1, "in"))
            p.turn(f"wheel.{side}", x=-q * (24 * k + 5 * j)).move(f"wheel.{side}", 0, q * 0.10 * k, -0.035 * k)
            p.turn(f"quiver.{side}", y=-22 * ease(s, (0.1, 0), (0.3, 1)) + 52 * k, x=3 * shiver)
        up = ease(s, (0.05, 0), (0.22, 1, "out"), (0.7, 1), (1.2, 0))
        falcon(p, 1.2 * up - 1.0 * (1 - up) * k, 0.9 * up, 30 * math.sin(s * 9) * up, -30 * up + 36 * k, 6 * shiver)
        p.turn("lance", y=-34 * k, x=14 * k)
    m.clip("idle", 5.0, idle, True, trailing(True, (-2.2, 0.3, 0.4)))
    m.clip("walk", 0.9, walk, True, trailing(True, (-9, 0, 1.0)))
    m.clip("attack", 0.6, attack, False, trailing(False, (-2.2, 0.3, 0.4)), hit=0.05, upper="house")
    m.clip("lock_on", 0.7, lock_on, False, trailing(False, (-2.2, 0.3, 0.4)), hit=0.16, upper="house")
    m.clip("l_idle", 1.6, locked, True, trailing(True, (-2.2, 0.3, 0.4)))
    m.clip("l_attack", 0.4, strike, False, trailing(False, (-2.2, 0.3, 0.4)), hit=0.03, upper="house")
    m.clip("l_walk", 0.9, hunt, True, trailing(True, (-9, 0, 1.0)))
    m.clip("death", 1.7, death, False, trailing(False, (-1, 0.3, 0)))
    m.clip("death2", 1.6, burst, False)
    m.clip("death3", 1.9, burnt, False, trailing(False, (-1, 0.3, 0)))
