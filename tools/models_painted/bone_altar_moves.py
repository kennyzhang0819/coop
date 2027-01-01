"""The mole at his stone: leans on it till it sings, holds the thing up to his lenses, tries it with a claw, wishes he had not."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def fire(p, t, k=1.0):
        for i, (n, ph) in enumerate(((7, 0.0), (9, 0.3), (8, 0.55), (11, 0.8))):
            w = wave(t, n, ph) + 0.5 * wave(t, n * 2 + 1, ph * 2)
            p.size(f"fire{i}", (k * (1 - 0.06 * w), k * (1 - 0.06 * w), k * (1 + 0.20 * w)))
            p.turn(f"fire{i}", x=7 * wave(t, n - 2, ph), y=6 * wave(t, n - 3, ph + 0.2))

    def idle(p, t):
        s = t * 9.0
        press = ease(s, (0, 1), (4.2, 1), (4.6, 0), (7.9, 0), (8.4, 1), (9, 1))
        hold = ease(s, (4.5, 0), (5.0, 1), (6.1, 1), (6.5, 0))
        test = ease(s, (6.3, 0), (6.6, 1), (6.9, 1), (7.0, 0))
        ouch = ease(s, (6.95, 0), (7.03, 1), (7.55, 0.9), (7.9, 0))
        sing = math.sin(s * 34) * press
        p.turn("wheel", y=-360 * 9 * t)
        p.turn("mole", x=5 * press - 5 * hold - 12 * ouch, z=3 * math.sin(s * 2.1) * press)
        p.move("mole", 0, 0.03 * ouch, 0.035 * max(0, math.sin(math.pi * min(max((s - 6.97) / 0.22, 0), 1))) + 0.002 * sing)
        p.turn("mhead", x=9 * press - 9 * hold + 8 * test - 16 * ouch, z=7 * math.sin(s * 2.1 + 0.5) * press + 16 * math.sin(s * 15) * ouch, y=14 * hold * math.sin((s - 4.5) * 2.4))
        p.turn("lens", x=-8 * hold)
        p.turn("armA", x=-3 * press - 42 * hold - 14 * test + 1.2 * sing + 16 * ouch, z=6 * math.sin(s * 2.1) * press)
        p.turn("armB", x=-2 * press - 8 * hold - 18 * test + 1.2 * sing - 78 * ouch, z=5 * math.sin(s * 2.1) * press - 16 * test + 26 * math.sin(s * 24) * ouch)
        p.turn("apron", x=2 * press - 4 * ouch)
        p.size("spark", (max(press, 0.001),) * 3)
        fire(p, t)
        p.move("strip.L", 0, 0, 0)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"strip.{q}", x=3 * wave(t, 3, 0.2 * d), y=4 * wave(t, 4, 0.3 * d))

    def work(p, t):
        """Somebody is waiting for it: he does not look up."""
        s = t * 3.0
        sway = wave(t, 2)
        sing = math.sin(s * 44)
        p.turn("wheel", y=-360 * 6 * t)
        p.turn("mole", x=9 + 2 * wave(t, 4), z=5 * sway)
        p.move("mole", 0, -0.02, 0.003 * sing + 0.008 * abs(wave(t, 2, 0.1)))
        p.turn("mhead", x=12 + 3 * wave(t, 4, 0.1), z=8 * wave(t, 2, 0.12))
        for a in "AB":
            p.turn(f"arm{a}", x=-4 + 1.5 * sing, z=8 * sway)
        p.turn("apron", x=3 * wave(t, 4, 0.2))
        p.size("spark", (1.3 + 0.3 * sway,) * 3)
        p.size("glow", (1.5, 1.5, 1.5))
        fire(p, t, 1.18)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"strip.{q}", x=4 * wave(t, 1, 0.2 * d), y=5 * wave(t, 2, 0.3 * d))

    def death(p, t):
        """The fire goes out of it, the skull sinks over the jaw. He is under his stone; nobody has ever hurt a mole."""
        s = t * 2.2
        jolt = settle(s, 0, 1, 9, 5)
        out = ease(s, (0, 1), (0.2, 1.3), (0.9, 0.05))
        k = ease(s, (0.35, 0), (1.05, 1, "in"), (1.15, 0.95), (1.28, 1))
        dig = ease(s, (0.10, 0), (0.25, -0.12), (0.75, 1, "in"))
        fire(p, t, max(out, 0.05))
        p.move("skull", 0.10 * k + 0.02 * jolt, 0, -0.62 * k)
        p.turn("skull", y=9 * k, x=11 * k + 2 * jolt)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"horn.{q}", x=-d * 26 * k if d > 0 else 34 * k)
        p.turn("jaw", x=-4 * k)
        p.move("mole", 0, 0, -0.95 * dig if dig > 0 else -0.5 * dig)
        p.turn("mole", x=20 * max(dig, 0), z=180 * max(dig, 0))
        p.size("spark", (0.001,) * 3)
        p.size("glow", (max(out, 0.001),) * 3)
        p.turn("wheel", y=-300 * ease(s, (0, 0), (1.6, 1, "out")))
        p.size("base", (1 + 0.03 * k, 1 + 0.03 * k, 1 - 0.18 * k))

    m.clip("idle", 9.0, idle, True)
    m.clip("work", 3.0, work, True)
    m.clip("death", 2.2, death)
