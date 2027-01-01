"""The Pitcher breathes, its lid nods, the frog looks about. It spits with its whole body, and the frog ducks."""
import math

from model import ease, settle, wave


def clips(m):
    def breathe(p, t, n=2):
        k = wave(t, n)
        p.size("belly", (1 + 0.025 * k, 1 + 0.025 * k, 1 - 0.018 * k))
        p.turn("neck", x=1.6 * wave(t, n, -0.12), y=1.4 * wave(t, 1))
        for q, b in ((1, "leafL"), (-1, "leafR")):
            p.turn(b, y=q * 3 * wave(t, n, 0.2), x=1.5 * wave(t, 1, 0.1))
        p.turn("budL", y=4 * wave(t, 1, 0.3), x=3 * wave(t, n, 0.1))
        p.turn("budR", y=-4 * wave(t, 1, 0.1), x=3 * wave(t, n, 0.4))

    def sunk(p, k):
        """The frog goes down into the sap, and lets go."""
        p.move("frog", 0, 0.10 * k, -0.24 * k)
        p.size("frog", 1 - 0.12 * k)

    def idle(p, t):
        """He looks left, looks right, swallows; once a fly passes, and the lid claps at it."""
        breathe(p, t)
        look = ease(t, (0.05, 0), (0.09, 1), (0.25, 1), (0.30, -1), (0.45, -1), (0.50, 0))
        p.turn("frog", z=30 * look, y=-7 * look)
        gulp = ease(t, (0.52, 0), (0.55, 1), (0.60, 0)) + ease(t, (0.90, 0), (0.93, 0.6), (0.97, 0))
        p.move("frog", 0, 0, -0.045 * gulp)
        clap = ease(t, (0.66, 0), (0.70, -0.5), (0.74, 1, "in"), (0.78, 0.86), (0.90, 0))
        sunk(p, ease(t, (0.70, 0), (0.74, 1), (0.86, 1), (0.90, 0)) * 0.9) if 0.70 < t < 0.90 else None
        p.turn("lid", x=3 * wave(t, 2, 0.15) + 104 * clap)
        p.turn("neck", x=-5 * ease(t, (0.66, 0), (0.70, 1), (0.76, -0.8), (0.86, 0)))

    def attack(p, t):
        """It is already full as the clip begins: the spit, the whip back, a deep breath."""
        s = t * 0.8
        go = ease(s, (0, 1), (0.10, -0.55, "out"), (0.26, 0.20), (0.48, 0), (0.62, 0.3), (0.8, 1))
        full = ease(s, (0, 1), (0.05, 0, "out"), (0.45, 0), (0.8, 1))
        shake = settle(s, 0.06, 1, 7, 8)
        p.size("belly", (1 + 0.13 * full - 0.05 * shake, 1 + 0.13 * full - 0.05 * shake, 1 - 0.06 * full + 0.07 * shake))
        p.turn("neck", x=-13 * go)
        p.size("lip", (1 - 0.22 * full + 0.20 * shake, 1 - 0.22 * full + 0.20 * shake, 1 - 0.22 * full + 0.20 * shake))
        p.turn("lid", x=-46 * ease(s, (0, 0.2), (0.05, 1, "out"), (0.20, 0.3), (0.32, -0.35), (0.48, 0.1), (0.6, 0), (0.8, 0.2)))
        sunk(p, 0.85 * ease(s, (0, 1), (0.16, 1), (0.34, 0), (0.58, 0), (0.8, 1)))
        for q, b in ((1, "leafL"), (-1, "leafR")):
            p.turn(b, y=q * 9 * shake)
        p.turn("budL", x=-10 * shake).turn("budR", x=-10 * shake)

    def death(p, t):
        """It sags like a sack; the lid falls shut, flies open once more, and the frog leaps out and away."""
        s = t * 2.0
        sag = ease(s, (0.10, 0), (1.0, 1, "in"))
        j = settle(s, 1.0, 1, 3.5, 6)
        jolt = settle(s, 0, 1, 5, 5)
        p.size("belly", (1 + 0.16 * sag + 0.05 * j, 1 + 0.16 * sag + 0.05 * j, 1 - 0.52 * sag - 0.05 * j + 0.05 * jolt))
        p.turn("belly", x=16 * sag)
        p.turn("neck", x=52 * sag + 5 * j, y=16 * sag)
        p.size("neck", (1, 1, 1 - 0.15 * sag))
        p.turn("lid", x=ease(s, (0, 0), (0.14, 100, "in"), (0.24, 92), (0.38, -40, "out"), (1.1, 62, "in"), (1.3, 50)))
        up = ease(s, (0.30, 0), (1.35, 1, "line"))
        high = math.sin(math.pi * min(up * 1.0, 1)) * 1.1 if up > 0 else 0
        p.move("frog", 0.9 * up, -2.0 * up, high - 0.25 * up)
        p.turn("frog", x=-50 * math.sin(math.pi * up) + 20 * up, z=24 * up)
        p.size("frog", ease(s, (0, 1), (0.3, 0.9), (0.42, 1.15), (1.15, 1.1), (1.4, 0.001)))
        p.size("hands", ease(s, (0.25, 1), (0.34, 0.001)))
        for q, b in ((1, "leafL"), (-1, "leafR")):
            p.turn(b, y=-q * 22 * sag - q * 4 * j)
        p.turn("budL", x=58 * ease(s, (0.5, 0), (1.3, 1, "in"))).turn("budR", x=40 * ease(s, (0.6, 0), (1.4, 1, "in")), y=40 * sag)
        p.size("glow", max(1 - sag, 0.001))
    m.clip("idle", 6.4, idle, True)
    m.clip("attack", 0.8, attack, False, hit=0.0)
    m.clip("death", 2.0, death, False, fades=[0.4, 1.8])
