"""How the Bloater moves: a bag of light on two short legs. The belly is the master, everything else comes after it."""
from blight_moves import *


def clips(m):
    rig = Rig(m)
    rest = rig.rest
    stand = {"L": (0.0, 0.27, 0, 0, 14), "R": (-0.05, -0.27, 0, 0, -18)}

    def after(loop, wind=(0, 0, 0)):
        def do(poses, seconds):
            hang(poses, seconds, [("stalk1", rest["stalk2"])], loop, stiff=150, damp=7, weight=0, limit=14)
        return do

    def blow(p, k, side=0.0, tall=0.0):
        """The belly's size; tall stretches it upward and draws it in."""
        p.size("belly", (k * (1 - 0.5 * tall), k * (1 - 0.5 * tall + 0.12 * side), k * (1 + tall)))

    def arms(p, out, up, fore, lag=0.0):
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{s}", x=q * (up + lag), z=q * out)
            p.turn(f"fore.{s}", x=q * fore, z=q * out * 0.4)

    def idle(p, t):
        """Breathes like a bellows. Once a turn something in him comes up: he grips his belly with both hands, it jumps, and he
        gulps it down again."""
        b = wave(t, 2)
        hold = ease(t, (0.36, 0), (0.46, 1), (0.70, 1), (0.80, 0))
        up = ease(t, (0.48, 0), (0.52, 1, "out"), (0.55, 0.25), (0.585, 1.15, "out"), (0.64, 0, "in"))
        j = settle((t - 0.64) * 4, 0, 1, 2.4, 3.2) if t > 0.64 else 0
        p.move("hips", 0.01 * wave(t, 1), 0.02 * wave(t, 1, 0.25), -0.02 - 0.006 * b + 0.03 * up - 0.025 * abs(j))
        p.turn("hips", x=3 * wave(t, 1, 0.25), y=-2 + 2 * up)
        p.turn("chest", x=-3 * wave(t, 1, 0.25), y=-2 - 2.5 * b - 7 * up + 6 * j)
        p.turn("head", x=5 * wave(t, 1, 0.1), y=-4 - 2 * b - 10 * up + 9 * j, z=7 * wave(t, 1, 0.5))
        p.turn("jaw", y=6 + 3 * b + 13 * up - 10 * j)
        blow(p, 1 + 0.022 * b - 0.05 * up + 0.05 * j, j, 0.10 * up)
        rig.feet(p, stand)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{s}", x=q * (4 * b), y=3 * wave(t, 1, 0.3 * q))
            at = p.world(f"hand.{s}")[1].lerp(Vector((0.44, q * 0.38, 0.72 + 0.03 * up)), hold)
            rig.arm(p, s, at, (-0.3, q, 0.3))
            p.turn(f"hand.{s}", z=-q * 50 * hold, y=14 * hold)

    stride = 0.95

    def waddle(p, t, hot):
        """Rolls from one foot to the other; the belly arrives after him, and then again. hot: about to burst."""
        c = lambda a, n=1: math.cos(2 * math.pi * n * (t - a))
        p.move("hips", 0.02 * c(0.1, 2), 0.055 * c(0.28), -0.035 - 0.030 * c(0.10, 2) + 0.01 * hot)
        p.turn("hips", x=-9 * c(0.30), y=5 + 2 * c(0.05, 2) - 3 * hot, z=-10 * c(0.0))
        p.turn("belly", x=5 * c(0.42), y=5 * c(0.25, 2), z=5 * c(0.14))
        k = 1 + hot * (0.13 + 0.05 * wave(t, 2))
        blow(p, k, 0, 0.055 * c(0.32, 2))
        p.turn("chest", x=10 * c(0.34), y=3 - 3 * c(0.2, 2) - 8 * hot, z=9 * c(0.06))
        p.turn("head", x=-5 * c(0.4), y=-6 + 5 * c(0.28, 2) - 8 * hot, z=-6 * c(0.08) + 9 * hot * wave(t, 2, 0.2))
        p.turn("jaw", y=8 + 5 * c(0.3, 2) + 6 * hot)
        for s, off in (("L", 0.0), ("R", 0.5)):
            q = 1 if s == "L" else -1
            x, z, a = stride_foot(t + off, stride, 0.52, 0.27, 0.13, -16, 30)
            rig.feet(p, {s: (x - 0.03, q * 0.25, z, a, q * 12)})
            sw = c(0.5 + off)
            if hot:
                p.turn(f"arm.{s}", x=q * (46 + 12 * wave(t, 2, 0.1 * q)), y=-20 * sw)
                p.turn(f"fore.{s}", x=q * (34 + 18 * wave(t, 2, 0.25 + 0.2 * q)))
                p.turn(f"hand.{s}", x=q * 20 * wave(t, 2, 0.4))
            else:
                p.turn(f"arm.{s}", x=q * (10 + 6 * c(0.2, 2)), y=-30 * sw, z=q * 8 * sw)
                p.turn(f"fore.{s}", y=-16 * max(sw, -0.3), x=q * 8 * c(0.3, 2))

    def walk(p, t):
        waddle(p, t, 0.0)

    def close(p, t):
        waddle(p, t, 1.0)

    def attack(p, t):
        """One breath in, and that is one too many."""
        s = t * 0.5
        k = ease(s, (0, 0), (0.12, 1, "in"), (0.3, 1), (0.5, 0))
        p.move("hips", 0, 0, -0.03 + 0.03 * k)
        p.turn("chest", y=-12 * k)
        p.turn("head", y=-4 - 18 * k)
        p.turn("jaw", y=6 + 20 * k)
        blow(p, 1 + 0.24 * k)
        rig.feet(p, stand)
        arms(p, 0, 40 * k, 26 * k)

    def gone(p, s, T=0.03):
        """What is left of the belly after it went off: a rag round his hips."""
        k = ease(s, (0, 1.16), (T, 1.30), (T + 0.05, 0.42, "out"))
        fall = ease(s, (T + 0.1, 0), (0.6, 1))
        p.size("belly", (k * (1 - 0.2 * fall), k, k * (1 - 0.66 * ease(s, (T, 0), (T + 0.1, 1)))))
        p.move("belly", -0.12 * (s > T), 0, -0.26 * ease(s, (T, 0), (T + 0.12, 1)))

    def keep(store, p, s, names):
        if s <= 0.034:
            store.at = {b: (p.world(b)[1].copy(), p.world(b)[0].copy()) for b in names}

    def pop(p, t):
        """He goes off. Head and stalk fly up in one piece, the arms to both sides; the legs stand there a moment longer, then notice."""
        s = t * 1.8
        gone(p, s)
        knees = ease(s, (0.34, 0), (0.70, 1, "in"))
        tip = ease(s, (0.66, 0), (1.05, 1, "in"))
        j = settle(s, 1.05, 1, 4, 8)
        wob = math.sin(s * 19) * ease(s, (0.05, 0), (0.12, 1), (0.42, 0))
        p.move("hips", -0.05 * knees - 0.26 * tip, 0.02 * wob, -0.02 - 0.15 * knees - 0.13 * tip + 0.015 * max(j, 0))
        p.turn("hips", x=7 * wob, y=-14 * knees - 72 * tip)
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{sd}", y=-38 * knees + 20 * tip, x=q * 14 * tip)
            p.turn(f"shin.{sd}", y=64 * knees - 26 * tip)
            p.turn(f"foot.{sd}", y=-12 * knees)
        keep(pop, p, s, ("chest", "arm.L"))
        for b, v, spin, fl, end in (("chest", (-0.35, 0.25, 4.3), (30, -250, 40), 0.24, turn(x=70, y=-40, z=30)), ("arm.L", (0.5, 1.9, 2.7), (220, 200, 60), 0.09, turn(x=-10, y=10, z=60))):
            at, R = pop.at[b]
            fly(p, b, s, 0.034, at, v, spin, fl, 9.0, R, end)
        p.turn("jaw", y=26)

    def burst(p, t):
        """Blown apart by a shell: what is above his hoops goes one way, what is below the other."""
        s = t * 1.5
        gone(p, s)
        k = ease(s, (0.03, 0), (0.5, 1))
        over = ease(s, (0.03, 0), (0.5, 1, "line"))
        p.move("hips", -0.7 * k, 0.2 * k, 0.45 * math.sin(math.pi * over) - 0.30 * ease(s, (0.1, 0), (0.5, 1, "in")))
        p.turn("hips", x=70 * over, y=-170 * over, z=40 * over)
        names = ("chest", "arm.L")
        keep(burst, p, s, names)
        for b, v, spin, fl, end in (("chest", (1.0, -0.7, 4.0), (90, 330, 40), 0.24, turn(x=-80, y=30, z=-40)), ("arm.L", (-0.5, 2.2, 3.2), (300, 200, 60), 0.09, turn(z=80))):
            at, R = burst.at[b]
            fly(p, b, s, 0.034, at, v, spin, fl, 9.0, R, end)
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{sd}", x=q * 40 * k, y=-30 * k)
            p.turn(f"shin.{sd}", y=40 * k)

    def whistle(p, t):
        """Burnt: it does not burst but tears, and he is off like a balloon let go, round and round, until there is nothing in him."""
        s = t * 1.8
        air = ease(s, (0.05, 0), (1.05, 1))
        fly_ = ease(s, (0.05, 0), (0.20, 1), (0.85, 1), (1.10, 0))
        a = -2 * math.pi * 1.25 * ease(s, (0.05, 0), (1.05, 1))
        R = 0.75 * ease(s, (0.05, 0), (0.45, 1), (1.05, 0.45))
        down = ease(s, (0.95, 0), (1.22, 1, "in"))
        j = settle(s, 1.22, 1, 4, 8)
        p.size("belly", (1.16 - 0.66 * air + 0.05 * math.sin(s * 60) * fly_, 1.16 - 0.52 * air, 1.16 - 0.80 * air))
        p.move("belly", 0, 0, -0.16 * air)
        p.move("hips", R * math.sin(-a), R * (1 - math.cos(a)) - 0.4 * R, 0.55 * fly_ * math.sin(math.pi * min(s / 1.1, 1)) + 0.10 * math.sin(s * 31) * fly_ - 0.24 * down + 0.02 * max(j, 0))
        p.turn("hips", x=18 * math.sin(s * 23) * fly_, y=52 * fly_ + 74 * down, z=math.degrees(a) * 1.0)
        p.turn("chest", y=-12 * fly_ + 8 * down, x=10 * math.sin(s * 29) * fly_)
        p.turn("head", y=-26 * fly_ - 30 * down, z=20 * math.sin(s * 27) * fly_ + 24 * down)
        p.turn("jaw", y=30)
        for sd, q in (("L", 1), ("R", -1)):
            w = math.sin(s * 37 + 1.5 * q) * fly_
            p.turn(f"arm.{sd}", x=q * (30 * fly_ + 22 * w - 10 * down), y=46 * fly_ - 40 * down)
            p.turn(f"thigh.{sd}", y=34 * fly_ + 20 * w + 8 * down)
            p.turn(f"shin.{sd}", y=20 * fly_ - 14 * w)

    def rise(p, t):
        """The ground swells and glows; he sticks in it to the waist, heaves twice, and comes out like a cork."""
        s = t * 2.0
        G = -1.95
        dz = ease(s, (0, G), (0.45, -1.02, "out"), (0.62, -0.96), (0.76, -0.74), (0.86, -0.82), (1.04, -0.58), (1.12, -0.64), (1.30, 0.34, "out"), (1.52, 0, "in"))
        stuck = ease(s, (0.40, 0), (0.55, 1), (1.12, 1), (1.20, 0))
        push = ease(s, (0.60, 0), (0.76, 1), (0.88, 0)) + ease(s, (0.90, 0), (1.04, 1.2), (1.12, 0.6), (1.2, 0))
        air = ease(s, (1.14, 0), (1.26, 1), (1.46, 1), (1.54, 0))
        j = settle(s, 1.52, 1, 3, 4.5)
        p.move("hips", 0, 0.03 * math.sin(s * 15) * stuck, -0.02 + dz - 0.05 * max(j, 0))
        p.turn("hips", x=7 * math.sin(s * 15) * stuck, y=-2 + 4 * push)
        p.turn("chest", y=-2 - 6 * push + 8 * j)
        p.turn("head", y=-4 - 12 * stuck + 10 * j, z=10 * math.sin(s * 15) * stuck)
        p.turn("jaw", y=6 + 16 * push + 8 * air)
        blow(p, 1 + 0.07 * push + 0.07 * j, j, 0.16 * air - 0.08 * max(j, 0))
        rig.feet(p, {sd: (x, y, max(dz, 0) * 0.85 + min(dz, 0), 34 * air, yaw) for sd, (x, y, _, _, yaw) in stand.items()})
        for sd, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{sd}", x=q * 50 * air)
            p.turn(f"fore.{sd}", x=q * 30 * air)
            at = p.world(f"hand.{sd}")[1].lerp(Vector((0.18, q * 0.74, 0.10)), stuck)
            rig.arm(p, sd, at, (-0.4, q, 0.9))

    m.info["stride"] = stride
    m.info["look"] = {"chest": 0.2, "head": 0.4}
    m.clip("idle", 4.4, idle, True, after(True))
    m.clip("walk", 0.4, walk, True, after(True))
    m.clip("close", 0.4, close, True, after(True), stride=stride)
    m.clip("attack", 0.5, attack, False, after(False), hit=0.12)
    m.clip("rise", 2.0, rise, False, after(False))
    m.clip("death", 1.8, pop, False, None)
    m.clip("death2", 1.5, burst, False, None)
    m.clip("death3", 1.8, whistle, False, None)
