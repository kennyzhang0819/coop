"""How the scarecrow lives: it hangs on its pole and turns in the wind after its light; at the sky it throws both arms up and spits thorns."""
from blight_moves import *


def clips(m):
    import blight_spore as T
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    DEEP = (Vector(T.STALK[3]) - Vector(T.LAMP)).length

    def flaps(loop, wind):
        def do(poses, s):
            hang(poses, s, [("bud", rest["bud"] + Vector((0, 0, -DEEP)))], loop, stiff=10, damp=2.2, weight=14, limit=80)
            hang(poses, s, [("scarfA", rest["scarfA"] + Vector((0.03, 0, -0.5))), ("scarfB", rest["scarfB"] + Vector((0.03, 0, -0.4)))], loop, stiff=10, damp=2.6, weight=9, wind=wind, limit=85)
            hang(poses, s, [("tails", rest["tails"] + Vector((0, 0, -0.5)))], loop, stiff=24, damp=3, weight=12, wind=(wind[0] * 0.3, wind[1] * 0.3, 0), limit=18)
        return do

    def crows(p, t, loop_turns, up=0.0):
        for i, n in enumerate(("crowA", "crowB", "crowC")):
            p.turn(n, z=24 * noisy(t, 3 + 2 * i, loop_turns), y=-5 * max(0, wave(t, loop_turns[1], 0.3 * i)))
            p.move(n, 0, 0, up * (0.07 + 0.03 * i))

    def idle(p, t):
        b = wave(t, 2)
        p.turn("coat", x=2.5 * wave(t, 1, 0.1), y=2.0 * wave(t, 2, 0.3) + 1, z=10 * wave(t, 1, 0.25))
        p.turn("armL", x=3.5 * wave(t, 2, 0.05) - 5, z=4 * wave(t, 1, 0.5))
        p.turn("armR", x=-3.5 * wave(t, 2, 0.25) + 9, z=4 * wave(t, 1, 0.15))
        look = ease(t, (0.20, 0), (0.25, 1), (0.42, 1), (0.48, -1), (0.68, -1), (0.74, 0))
        p.turn("gourd", z=30 * look, x=7 * look + 3 * wave(t, 1, 0.3), y=-30 - 6 * abs(look) + 2 * b)                    # it watches the sky
        p.turn("stalk", y=24 + 4 * wave(t, 2, 0.15), x=5 * wave(t, 1, 0.4))
        for n in ("handL", "handR"):
            p.size(n, 1 + 0.04 * b)
        crows(p, t, (2, 3, 5))

    def attack(p, t):
        """0.6 s, one volley from both sleeves at 0.05; the clip runs on into itself while it shoots."""
        s = t * 0.6
        kick = ease(s, (0, 0), (0.05, 0.25), (0.10, 1, "out"), (0.45, 0))
        j = settle(s, 0.10, 1, 6, 9) if s > 0.10 else 0
        p.turn("coat", y=-5 - 7 * kick, z=3 * j)
        for s_, n in ((1, "L"), (-1, "R")):
            p.turn(f"arm{n}", z=-s_ * (82 - 5 * kick), y=-(38 + 13 * kick))                 # forward and up, both
            p.size(f"hand{n}", (1, 0.55 + 0.45 * ease(s, (0.05, 1), (0.08, 0), (0.50, 1)), 1))     # the thorns are gone and grow again
        p.turn("gourd", y=-34 - 9 * kick, x=4 * j)
        p.turn("stalk", y=24 - 16 * kick)
        crows(p, t, (1, 2, 3), kick)

    def death(p, t):
        """The light bursts, the pole snaps, and it goes down on its face; the gourd rolls off. Two crows come down with it, one looks for another place."""
        s = t * 2.2
        flare = ease(s, (0, 0), (0.30, 1, "out"), (0.42, 0, "in"))
        p.size("bud", max(0.02, ease(s, (0, 1), (0.34, 1.7, "out"), (0.42, 0.02, "in"))))
        back = ease(s, (0.36, 0), (0.52, 1, "out"), (0.72, 1), (1.2, 0))
        fall = ease(s, (0.66, 0), (1.25, 1, "in"))
        j = settle(s, 1.25, 1, 3.4, 6)
        p.turn("head", y=-9 * back + 78 * fall - 4 * j, x=5 * fall)
        p.move("head", -0.42 * fall, 0, 0.16 * fall)
        p.turn("coat", y=6 * back + 8 * fall, z=8 * fall)
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"arm{n}", x=q * (26 * flare + 20 * back - 20 * fall), z=q * (16 * fall))
            p.size(f"hand{n}", 1 - 0.55 * fall)
        p.turn("stalk", y=24 - 20 * flare + 26 * fall)
        p.turn("gourd", y=-30 - 14 * back + 24 * fall)
        off = ease(s, (1.25, 0), (2.0, 1, "out"))
        p.turn("gourd", x=150 * off)
        p.move("gourd", 0, -0.34 * off, 0.0)
        for i, n in enumerate(("crowA", "crowB", "crowC")):
            p.turn(n, y=-20 * back)
        u = ease(s, (0.5, 0), (2.1, 1))
        if s > 0.5:
            at = Vector(rest["crowA"]) + Vector((-0.5 * u, 0.9 * u, 1.9 * u + 0.05 * math.sin(s * 30)))
            p.put("crowA", at, turn(y=-20, z=120 * ease(s, (0.5, 0), (0.8, 1)), x=14 * math.sin(s * 30)))
            p.size("crowA", max(0.02, ease(s, (1.5, 1), (2.1, 0.02))))

    m.clip("idle", 7.0, idle, True, flaps(True, (1.5, 3.5, 0)))
    m.clip("attack", 0.6, attack, False, flaps(False, (-3, 1, 0)), hit=0.05)
    m.clip("death", 2.2, death, False, flaps(False, (0, 0, 0)))
