"""How the Old Bell lives: one keeper is awake and one asleep, and they take turns. At the third of a stroke both are awake, and the bird is up."""
from blight_moves import *


def clips(m):
    import last_bell as T
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}

    def lid(p, n, open_):
        p.turn(f"lid{n}", x=96 * open_)

    def quiet(p):
        p.size("sound", 0.001)

    def light(p, t, k=(1, 1)):
        for n, a, z in (("D", 0.0, k[0]), ("N", 0.37, k[1])):
            f = 0.07 * noisy(t, 3 if n == "D" else 8, (3, 5, 8))
            p.size(f"light{n}", (z * (1 - 0.5 * f), z * (1 - 0.5 * f), z * (1 + f)))

    def perch(p, x=0.0, z=0.0):
        """The bird sits on the yoke, wherever that is."""
        p.put("bird", p.point("yoke", rest["bird"]) + Vector((x, 0, z)))

    def idle(p, t):
        """Fourteen seconds: the Day watches, nods, and the Night takes over; then back."""
        day = ease(t, (0, 1), (0.36, 1), (0.40, 0.45), (0.42, 0.75), (0.47, 0), (0.90, 0), (0.95, 1), (1, 1))
        night = ease(t, (0, 0), (0.44, 0), (0.50, 1), (0.84, 1), (0.88, 0.4), (0.90, 0.7), (0.96, 0), (1, 0))
        blink = lambda at: 1 - ease(t, (at - 0.008, 0), (at, 1), (at + 0.010, 0))
        lid(p, "D", day * blink(0.14) * blink(0.27))
        lid(p, "N", night * blink(0.60) * blink(0.75))
        b = wave(t, 4)
        for n, k, s in (("D", day, -1), ("N", night, 1)):
            p.size(f"body{n}", (1 + 0.006 * b, 1 + 0.010 * b, 1 + 0.004 * b))
            look = ease(t, *(((0.05, 0), (0.10, 1), (0.20, 1), (0.25, -0.7), (0.32, -0.7), (0.37, 0)) if n == "D" else ((0.53, 0), (0.58, 1), (0.66, 1), (0.71, -0.7), (0.79, -0.7), (0.84, 0))))
            p.turn(f"head{n}", x=15 * (1 - k) + 1.2 * b * (1 - k) - 2, y=s * 7 * (1 - k), z=s * -15 * look)     # asleep the head sinks
            p.turn(f"bib{n}", x=1.5 * wave(t, 3, 0.1 * s) - 1.5)
        shrug = ease(t, (0.46, 0), (0.49, 1, "out"), (0.53, 0))
        p.move("yoke", 0, 0, 0.012 * b + 0.05 * shrug)
        p.turn("yoke", y=1.6 * shrug)
        p.turn("bell", x=1.6 * wave(t, 4, 0.1))
        p.turn("clapper", x=2.4 * wave(t, 4, 0.0))
        quiet(p)
        light(p, t, (0.55 + 0.45 * day, 0.55 + 0.45 * night))
        hop = ease(t, (0.465, 0), (0.48, 1, "out"), (0.495, 0, "in"))
        perch(p, 0, 0.10 * hop)
        p.turn("bird", z=(26 * noisy(t, 5, (2, 5)) + 30), y=6 * abs(wave(t, 7)) * ease(t, (0.6, 0), (0.62, 1), (0.72, 1), (0.74, 0)))
        for n, q in (("l", 1), ("r", -1)):
            p.turn(f"wing{n}", x=q * 70 * hop)

    def ring(p, t):
        """Three strokes in three seconds, the first at a quarter of one."""
        s = t * 3.0
        f = ease(s, (0, 0), (0.22, 1), (2.3, 0.85), (2.95, 0))
        a = math.sin(2 * math.pi * (s / 1.0))
        p.turn("bell", x=-25 * f * a)
        p.turn("clapper", x=34 * f * math.sin(2 * math.pi * (s - 0.12)))
        p.turn("yoke", y=0.8 * f * math.sin(2 * math.pi * s + 1))
        p.move("yoke", 0, -0.02 * f * a, 0.02 * f * abs(a))
        wake = ease(s, (0.10, 0), (0.28, 1, "out"), (2.5, 1), (2.92, 0))
        for n, k, sg in (("D", 1 - 0 * wake, -1), ("N", wake, 1)):
            lid(p, n, k)
            p.size(f"body{n}", 1)
            p.turn(f"head{n}", x=(13 * (1 - k) if n == "N" else 0) - 2 - 9 * wake, y=sg * 7 * (1 - k), z=sg * -10 * wake + 1.6 * f * math.sin(2 * math.pi * s * 3))
            p.turn(f"bib{n}", x=-16 * f * max(0, a))
        strike = (s - 0.25) % 1.0
        on = 0.25 <= s < 2.95 and strike < 0.72
        if on:
            k = strike / 0.72
            g = 1 + 1.35 * (1 - (1 - k) ** 2)
            p.size("sound", (g, g, max(0.02, 1 - k)))
            p.move("sound", 0, 0, 0.10 * k)
        else:
            quiet(p)
        p.move("letters", 0, 0, 0.045 * ease(s, (0.18, 0), (0.28, 1, "out"), (2.4, 1), (2.85, 0)))
        light(p, t, (1 + 0.35 * f * max(0, a), 0.55 + 0.8 * wake * (0.6 + 0.4 * max(0, a))))
        # the bird is up at the first stroke, goes round once, and comes back
        up = ease(s, (0.20, 0), (0.60, 1, "out"), (2.35, 1), (2.90, 0))
        w = 2 * math.pi * ease(s, (0.20, 0), (2.90, 1))
        perch(p, 0, 0)
        p.move("bird", up * (0.9 * math.cos(w) - 0.3), up * 0.9 * math.sin(w), 0.95 * up + 0.05 * up * wave(s, 2))
        p.turn("bird", z=30 + math.degrees(w) * 1.0 + 60 * up, y=-12 * up)
        flap = math.sin(2 * math.pi * s * 5) * min(1, 3 * up)
        for n, q in (("l", 1), ("r", -1)):
            p.turn(f"wing{n}", x=q * (78 * min(1, 3 * up) + 36 * flap))

    def death(p, t):
        """The yoke breaks loose, the bell goes down through the steps and leans there; both look at it, and then their eyes close for good."""
        s = t * 2.8
        slip = ease(s, (0.10, 0), (0.40, 1, "in"))
        fall = ease(s, (0.40, 0), (0.72, 1, "in"))
        j = settle(s, 0.72, 1, 3.0, 5)
        tip = ease(s, (0.72, 0), (1.25, 1, "in"))
        k = settle(s, 1.25, 1, 3.0, 5)
        p.move("yoke", 0.06 * slip, -0.05 * slip, -0.12 * slip - 0.80 * fall + 0.05 * max(j, 0))
        p.turn("yoke", y=7 * slip + 9 * fall + 2 * j, x=-6 * slip)
        p.move("bell", 0, -0.10 * tip, -0.12 * tip)
        p.turn("bell", x=6 * slip - 30 * tip - 3 * k, y=-10 * fall)
        p.turn("clapper", x=-24 * tip + 14 * j)
        quiet(p)
        see = ease(s, (0.05, 0), (0.25, 1), (1.35, 1), (1.75, 0))
        lid(p, "D", max(see, 1 - ease(s, (0, 0), (0.2, 1))))
        lid(p, "N", see)
        bow = ease(s, (1.35, 0), (2.25, 1, "in"))
        z = settle(s, 2.25, 1, 3.0, 6)
        for n, sg in (("D", -1), ("N", 1)):
            p.turn(f"body{n}", x=13 * bow + 2 * z, y=sg * (-3 * fall - 15 * bow - 2 * z))
            p.move(f"body{n}", 0, 0, -0.16 * bow)
            p.turn(f"head{n}", x=-4 * see + 22 * bow, z=sg * -24 * see, y=sg * -8 * bow)
            p.turn(f"bib{n}", x=-14 * j - 6 * bow)
        out = ease(s, (1.55, 1), (1.95, 0.02))
        light(p, t, (out, out))
        up = ease(s, (0.12, 0), (2.6, 1))
        perch(p)
        p.move("bird", -1.6 * up, 0.9 * up, 2.4 * up + 0.30 * ease(s, (0.10, 0), (0.3, 1)) + 1.0 * fall)
        p.size("bird", max(0.02, ease(s, (1.6, 1), (2.5, 0.02))))
        p.turn("bird", z=150 * ease(s, (0.1, 0), (0.5, 1)), y=-16)
        for n, q in (("l", 1), ("r", -1)):
            p.turn(f"wing{n}", x=q * (78 + 36 * math.sin(2 * math.pi * s * 5)) * ease(s, (0.10, 0), (0.18, 1)))

    m.clip("idle", 14.0, idle, True)
    m.clip("ring", 3.0, ring, False, hit=0.25)
    m.clip("death", 2.8, death, False)
